"""Explicit, single-request recovery for a saved background server_error.

Preparation only: no submission or polling here. Call from an approved,
single-writer runtime after code migration.
"""
from .validation import sha256, json_bytes
from .batch_api_client import _rows

STEP = "02_probe_text_generation"
RUN = "v0100-bg-main-001"

def unresolved(jobs):
    """Return unresolved failure/unknown IDs, preserving parent evidence."""
    covered = {(j.get("parent_job"), cid) for j in jobs.values()
               for cid in j["request_ids"] if j.get("parent_job")}
    return [(jid, cid) for jid, j in jobs.items()
            for cid in j.get("unknown_ids", [])] + [
        (jid, cid) for jid, j in jobs.items()
        for cid in j.get("retryable_ids", []) if (jid, cid) not in covered]

def verify_server_error(api, parent_id):
    """Return the request ID only for a verified empty failed response."""
    if api.cp.manifest.get("run_id") != RUN:
        raise RuntimeError("recovery not authorized for this run")
    j = api.jobs[parent_id]
    if (j["step_id"] != STEP or j["mode"] != "background"
            or j["status"] != "collected" or j.get("provider_terminal_status") != "failed"
            or len(j["request_ids"]) != 1 or j.get("retryable_ids") != j["request_ids"]
            or j.get("unknown_ids") or j.get("successful_ids") or not j.get("response_id")):
        raise RuntimeError("not a definitive single-request failure")
    cid = j["request_ids"][0]
    chunk = api.cp.manifest["chunks"][f"api-{parent_id}-{j['event']:04d}"]
    parts = sorted((a for a in chunk["artifacts"]
                    if a["path"].split("/")[-1].startswith("output-")), key=lambda a: a["path"])
    if not parts:
        raise RuntimeError("missing failure evidence")
    rows = _rows(b"".join(api._read_artifact(a["path"], a["sha256"]) for a in parts))
    if len(rows) != 1 or rows[0].get("custom_id") != cid or rows[0].get("error"):
        raise RuntimeError("saved failure identity mismatch")
    body = (rows[0].get("response") or {}).get("body") or {}
    if ((rows[0].get("response") or {}).get("status_code") != 200
            or body.get("id") != j["response_id"] or body.get("status") != "failed"
            or (body.get("error") or {}).get("code") != "server_error" or body.get("output") != []):
        raise RuntimeError("not an empty server_error response")
    return cid

def prepare_server_retry(api, parent_id):
    if getattr(api, "saved_only", False):
        raise RuntimeError("saved-only run cannot retry")
    history = api.cp.manifest.get("transport_history", [])
    if not history or history[-1].get("approval") != "researcher-02-server-retry":
        raise RuntimeError("approved server retry migration required")
    cid = verify_server_error(api, parent_id)
    child = "bg-retry-" + sha256(json_bytes([parent_id, cid]))[:32]
    children = [k for k,v in api.jobs.items() if v.get("parent_job") == parent_id]
    if children:
        if children != [child] or api.jobs[child]["request_ids"] != [cid]:
            raise RuntimeError("unexpected retry lineage")
        return api.jobs[child]
    return api.retry_failed(parent_id, child, ids=[cid], mode="background")
