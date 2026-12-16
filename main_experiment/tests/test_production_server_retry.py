"""Offline regression tests: no OpenAI calls, no GitHub writes."""
import json
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from main_experiment.common.production_server_retry import (
    unresolved, verify_server_error, prepare_server_retry, RUN, STEP,
)

PARENT = "bg-41619b58fdea9a131782058e027bc8ed"
CID = "pt-explore-c04-05-20-r0-dup-0027"
RESPONSE = "resp_0c55a86128764d7d006b23096d842c87d0ab1ca9427619496e"


def fixture(*, error="server_error", status="failed", result="failed"):
    job = {
        "job_id": PARENT, "step_id": STEP, "mode": "background",
        "status": "collected", "provider_terminal_status": "failed",
        "event": 5, "response_id": RESPONSE, "request_ids": [CID],
        "retryable_ids": [CID] if result == "failed" else [],
        "unknown_ids": [CID] if result == "unknown" else [],
        "successful_ids": [],
    }
    record = {
        "custom_id": CID, "error": None,
        "response": {"status_code": 200, "body": {
            "id": RESPONSE, "status": status, "error": {"code": error},
            "output": [],
        }},
    }
    cp = SimpleNamespace(manifest={
        "run_id": RUN,
        "transport_history": [{"approval": "researcher-02-server-retry"}],
        "chunks": {
            f"api-{PARENT}-0005": {
                "artifacts": [{"path": "evidence/output-0000.jsonl.part", "sha256": "valid"}]
            }
        },
    })
    api = SimpleNamespace(
        cp=cp, jobs={PARENT: job}, saved_only=False,
        _read_artifact=Mock(return_value=(json.dumps(record) + "\n").encode()),
        retry_failed=Mock(return_value={"status": "prepared", "parent_job": PARENT}),
    )
    return api


class ServerRetryTest(unittest.TestCase):
    def test_verifies_saved_server_error(self):
        self.assertEqual(verify_server_error(fixture(), PARENT), CID)

    def test_prepares_one_child_and_does_not_submit(self):
        api = fixture()
        item = prepare_server_retry(api, PARENT)
        self.assertEqual(item["status"], "prepared")
        api.retry_failed.assert_called_once()
        args, kwargs = api.retry_failed.call_args
        self.assertEqual(args[0], PARENT)
        self.assertTrue(args[1].startswith("bg-retry-"))
        self.assertEqual(kwargs, {"ids": [CID], "mode": "background"})

    def test_existing_child_is_idempotent(self):
        api = fixture()
        child = "bg-retry-" + __import__(
            "main_experiment.common.production_server_retry", fromlist=["sha256"]
        ).sha256(__import__(
            "main_experiment.common.production_server_retry", fromlist=["json_bytes"]
        ).json_bytes([PARENT, CID]))[:32]
        api.jobs[child] = {"parent_job": PARENT, "request_ids": [CID], "status": "prepared"}
        self.assertIs(prepare_server_retry(api, PARENT), api.jobs[child])
        api.retry_failed.assert_not_called()

    def test_unknown_never_retries(self):
        api = fixture(result="unknown")
        with self.assertRaises(RuntimeError):
            prepare_server_retry(api, PARENT)
        api.retry_failed.assert_not_called()

    def test_non_server_error_never_retries(self):
        api = fixture(error="invalid_request_error")
        with self.assertRaises(RuntimeError):
            prepare_server_retry(api, PARENT)
        api.retry_failed.assert_not_called()

    def test_missing_evidence_never_retries(self):
        api = fixture()
        api.cp.manifest["chunks"][f"api-{PARENT}-0005"]["artifacts"] = []
        with self.assertRaises(RuntimeError):
            prepare_server_retry(api, PARENT)
        api.retry_failed.assert_not_called()

    def test_no_migration_approval_never_retries(self):
        api = fixture()
        api.cp.manifest["transport_history"] = []
        with self.assertRaises(RuntimeError):
            prepare_server_retry(api, PARENT)
        api.retry_failed.assert_not_called()

    def test_saved_only_never_retries(self):
        api = fixture()
        api.saved_only = True
        with self.assertRaises(RuntimeError):
            prepare_server_retry(api, PARENT)

    def test_resolved_parent_is_not_blocker(self):
        api = fixture()
        self.assertEqual(unresolved(api.jobs), [(PARENT, CID)])
        api.jobs["child"] = {"parent_job": PARENT, "request_ids": [CID],
                             "retryable_ids": [], "unknown_ids": []}
        self.assertEqual(unresolved(api.jobs), [])

    def test_child_failure_remains_blocking(self):
        api = fixture()
        api.jobs["child"] = {"parent_job": PARENT, "request_ids": [CID],
                             "retryable_ids": [CID], "unknown_ids": []}
        self.assertEqual(unresolved(api.jobs), [("child", CID)])

    def test_unknown_is_never_covered_by_child(self):
        api = fixture(result="unknown")
        api.jobs["child"] = {"parent_job": PARENT, "request_ids": [CID],
                             "retryable_ids": [], "unknown_ids": []}
        self.assertEqual(unresolved(api.jobs), [(PARENT, CID)])


if __name__ == "__main__":
    unittest.main()
