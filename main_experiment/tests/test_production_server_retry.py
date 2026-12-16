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


class MigrationTest(unittest.TestCase):
    def setup_migration(self):
        from main_experiment.common.production_server_retry_migration import OLD, PARENT
        from main_experiment.common.validation import json_bytes
        api = fixture()
        manifest = {
            "run_id": RUN, "mode": "main", "code_commit": OLD,
            "config_sha256": "test-config", "api_budget_usd": 20,
            "transport_history": [{"sequence": 7, "to_code": OLD}],
            "steps": {"01_concept_candidates": {"status": "completed"}},
            "api_jobs": api.jobs,
            "chunks": api.cp.manifest["chunks"],
        }
        manifest["chunks"]["phase1-run-settings"] = {"artifacts": []}
        storage = SimpleNamespace(
            claimed=True, pending_count=Mock(return_value=0),
            _get=Mock(return_value="base"),
            _read_git=Mock(return_value=json_bytes(manifest)),
            sync=Mock(),
        )
        cp = SimpleNamespace(
            manifest=manifest, storage=storage, path="run/manifest.json",
            verify=Mock(return_value=True), save_batch=Mock(),
        )
        api.cp = cp
        phase = SimpleNamespace(cp=cp, api=api)
        return phase, json_bytes(manifest)

    def test_migration_preserves_existing_manifest_and_jobs(self):
        from unittest.mock import patch
        from main_experiment.common import production_server_retry_migration as migration
        phase, raw = self.setup_migration()
        initial_jobs = json.dumps(phase.api.jobs, sort_keys=True)
        target = "a" * 40
        with patch.object(migration, "verify_code"), patch.object(
            migration, "config_digest", return_value="test-config"
        ):
            changed = migration.migrate(
                phase, target, raw=raw, original={"api_budget_usd": 20}
            )
        self.assertTrue(changed)
        phase.cp.save_batch.assert_called_once()
        args, kwargs = phase.cp.save_batch.call_args
        self.assertEqual(kwargs["transport_event"]["from_code"], migration.OLD)
        self.assertEqual(kwargs["transport_event"]["to_code"], target)
        self.assertEqual(kwargs["transport_event"]["sequence"], 8)
        self.assertEqual(kwargs["transport_event"]["approval"], migration.APPROVAL)
        self.assertEqual(json.dumps(phase.api.jobs, sort_keys=True), initial_jobs)
        phase.cp.storage.sync.assert_called_once_with(force=True)

    def test_migration_refuses_pending_writes(self):
        from unittest.mock import patch
        from main_experiment.common import production_server_retry_migration as migration
        phase, raw = self.setup_migration()
        phase.cp.storage.pending_count.return_value = 1
        with patch.object(migration, "verify_code"), patch.object(
            migration, "config_digest", return_value="test-config"
        ), self.assertRaises(RuntimeError):
            migration.migrate(
                phase, "a" * 40, raw=raw, original={"api_budget_usd": 20}
            )
        phase.cp.save_batch.assert_not_called()
        phase.cp.storage.sync.assert_not_called()

    def test_migration_refuses_changed_failure_identity(self):
        from unittest.mock import patch
        from main_experiment.common import production_server_retry_migration as migration
        phase, raw = self.setup_migration()
        phase.api.jobs[PARENT]["response_id"] = "wrong"
        with patch.object(migration, "verify_code"), patch.object(
            migration, "config_digest", return_value="test-config"
        ), self.assertRaises(RuntimeError):
            migration.migrate(
                phase, "a" * 40, raw=raw, original={"api_budget_usd": 20}
            )
        phase.cp.save_batch.assert_not_called()


if __name__ == "__main__":
    unittest.main()
