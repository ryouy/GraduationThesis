"""Append-only authorization to recover one confirmed production 02 server error.

This is a code migration, never an automatic API submission.
"""
import json
import re
import subprocess

from .validation import ROOT, config_digest, json_bytes, sha256
from .logging_utils import utc_now

RUN = "v0100-bg-main-001"
STEP = "02_probe_text_generation"
OLD = "98ca5564b31438bfbff59cce4d1b1427bdd0b056"
APPROVAL = "researcher-02-server-retry"
PARENT = "bg-41619b58fdea9a131782058e027bc8ed"
REQUEST = "pt-explore-c04-05-20-r0-dup-0027"
RESPONSE = "resp_0c55a86128764d7d006b23096d842c87d0ab1ca9427619496e"
EVENT = "transport-policy-server-retry-0001"
ALLOWED = {
    "main_experiment/run_v0100_phase1.py",
    "main_experiment/common/background_api.py",
    "main_experiment/common/phase1_runtime.py",
    "main_experiment/common/production_server_retry.py",
    "main_experiment/common/production_server_retry_migration.py",
    "main_experiment/tests/test_production_server_retry.py",
}

def require(condition, reason):
    if not condition:
        raise RuntimeError("02 server retry migration: " + reason)

def verify_code(target):
    repo = str(ROOT.parent)
    require(bool(re.fullmatch(r"[a-f0-9]{40}", target)) and target != OLD, "invalid target commit")
    subprocess.run(["git", "-C", repo, "merge-base", "--is-ancestor", OLD, target], check=True)
    changed = set(subprocess.check_output(
        ["git", "-C", repo, "diff", "--name-only", OLD, target, "--", "main_experiment"],
        text=True,
    ).splitlines())
    require(bool(changed) and changed <= ALLOWED,
            "unexpected research/config changes: " + str(sorted(changed - ALLOWED)))
    require({"main_experiment/common/production_server_retry.py",
             "main_experiment/common/production_server_retry_migration.py"} <= changed,
            "missing recovery implementation")

def migrate(phase, target, *, raw, original):
    cp = phase.cp
    manifest = cp.manifest
    storage = cp.storage
    verify_code(target)
    require(raw is not None and json.loads(raw) == manifest, "manifest has changed")
    require(manifest.get("run_id") == RUN and manifest.get("mode") == "main"
            and manifest.get("code_commit") == OLD
            and manifest.get("config_sha256") == config_digest()
            and original.get("api_budget_usd") == manifest.get("api_budget_usd") == 20,
            "run identity, config or budget mismatch")
    require(storage.claimed and storage.pending_count() == 0, "single writer or pending changes")
    require(storage._read_git(storage._get("base"), cp.path) == raw, "unsynced remote state")
    history = manifest.get("transport_history", [])
    require(history and history[-1].get("to_code") == OLD, "migration history mismatch")
    require(manifest.get("steps", {}).get("01_concept_candidates", {}).get("status") == "completed",
            "phase 01 not completed")
    jobs = manifest.get("api_jobs", {})
    require(PARENT in jobs, "target job missing")
    j = jobs[PARENT]
    require(j.get("step_id") == STEP and j.get("mode") == "background"
            and j.get("status") == "collected" and j.get("provider_terminal_status") == "failed"
            and j.get("response_id") == RESPONSE
            and j.get("request_ids") == [REQUEST]
            and j.get("retryable_ids") == [REQUEST]
            and j.get("unknown_ids") == [] and j.get("successful_ids") == [],
            "target failure changed")
    require(not any(k.get("parent_job") == PARENT for k in jobs.values()), "already retried")
    # Before allowing any new paid action, re-check the immutable failure evidence.
    from .production_server_retry import verify_server_error
    verify_server_error(phase.api, PARENT)
    for cid in (f"api-{PARENT}-{j['event']:04d}", "phase1-run-settings"):
        require(cp.verify(cid), "checkpoint verification " + cid)
    previous = json_bytes(manifest)
    event = {
        "sequence": history[-1]["sequence"] + 1, "step": STEP,
        "from_mode": "background", "to_mode": "background",
        "from_code": OLD, "to_code": target,
        "at": utc_now(), "approval": APPROVAL,
        "reason": "Definitive server_error retry; same intent, append-only lineage, no research changes",
        "parent_job": PARENT, "request_id": REQUEST, "response_id": RESPONSE,
        "jobs_before": len(jobs), "previous_manifest_sha256": sha256(previous),
        "api_jobs_sha256": sha256(json_bytes(jobs)),
        "config_sha256": config_digest(),
    }
    cp.save_batch([{"chunk_id": EVENT, "step_id": STEP,
                    "artifacts": {"data.json": json_bytes(event),
                                  "previous_manifest.json": previous},
                    "units": 0}], transport_event=event)
    storage.sync(force=True)
    require(storage.pending_count() == 0, "migration publication failed")
    print("02 server retry migration committed; no API submitted", flush=True)
    return True
