"""Audited runtime migration and routing. Research inputs stay immutable."""
from .validation import ROOT,config_digest,json_bytes,sha256
from .github_storage import git_blob_sha
from .logging_utils import utc_now
from .batch_api_client import _rows,_cost,usage_summary,BudgetExceeded

LEGACY_CODE="0774828dbac07f4151c7443a9aa2761c7f6825e5"
PROTECTED_BLOBS={
    "common/batch_api_client.py": "592379747e2171b64366ecedba1a0fc6d74d4ab1",
    "common/batch_scheduler.py": "e145d850867f0aee08602f3e2cac3f30d6bae506",
    "common/model_loader.py": "7d8a027d1aabfd6e5763f75df973b0d044af54d9",
    "common/phase1_concepts.py": "4e311c4002c3081ab1d4eb77903c77750739c6c4",
    "common/phase1_probe_texts.py": "8386c410ffc2abee3088e43f1e6f277d18e614c7",
    "common/standard_limit.py": "91296faf9a6dbd0986ac3712e80f13bc040166e0",
    "common/validation.py": "aa7e62c5e859381e763f403dae17d7a427482e62",
    "config/analysis.json": "e193be3b246804cf2972b554f86cf2bcb1fc5ba0",
    "config/api.json": "73137af0e318f125b1ee83e35fa847d7a66e11b8",
    "config/experiment.json": "8d5818ce78a1b293018f8202e1506d8a46ef6233",
    "config/models.json": "e80415116f190b888251c72d64e6cd0f4acf13bf",
    "config/phases.json": "21e9c37347655251e6721ac0436e6538865e89ac",
    "config/prompts.json": "a426f6b98737b51ffb6ee3e4df77628439f4d85d"
}

def verify_legacy_science():
    if {str(p.relative_to(ROOT)) for p in (ROOT/"config").glob("*.json")}!={p for p in PROTECTED_BLOBS if p.startswith("config/")}:
        raise RuntimeError("研究configファイル集合が旧版と不一致")
    for path,expected in PROTECTED_BLOBS.items():
        if git_blob_sha((ROOT/path).read_bytes())!=expected:
            raise RuntimeError("研究条件・API本文のコードが旧版から変更: "+path)

def check_quiescent_for_upgrade(cp):
    for job in cp.manifest.get("api_jobs",{}).values():
        if job["status"] not in {"collected","prepared"}:
            raise RuntimeError("移行前に送信済み・結果不明ジョブを照合してください: "+job["job_id"])
        if job["status"]=="collected" and job.get("unknown_ids"):
            raise RuntimeError("結果不明custom_idの照合が必要: "+job["job_id"])
    for cid in cp.manifest["chunks"]:
        cp.verify(cid)

def record_transport(cp,*,step,mode,new_code,allow_upgrade=False,initial_mode):
    previous=cp.manifest["code_commit"]
    policies=cp.manifest.get("transport_policy",{})
    prior=policies.get(step,initial_mode)
    upgrade=previous!=new_code
    if upgrade:
        if not allow_upgrade or previous!=LEGACY_CODE or cp.manifest["mode"]!="test" or step!="02_probe_text_generation":
            raise RuntimeError("固定コード変更は禁止。承認済み旧版技術試験の02移行のみ許可")
        verify_legacy_science()
        check_quiescent_for_upgrade(cp)
    elif prior==mode and step in policies:
        return False
    elif prior==mode and not policies:
        # Even initial step policy is explicit for new runtimes.
        pass
    if mode not in {"standard","batch","auto","background"}:
        raise ValueError("transport mode")
    n=len(cp.manifest.get("transport_history",[]))+1
    event={"sequence":n,"step":step,"from_mode":prior,"to_mode":mode,
           "from_code":previous,"to_code":new_code,"at":utc_now(),
           "reason":"approved transport-only runtime upgrade" if upgrade else "explicit step transport selection",
           "jobs_before":len(cp.manifest.get("api_jobs",{})),
           "previous_manifest_sha256":sha256(json_bytes(cp.manifest))}
    cp.save_batch([{"chunk_id":f"transport-policy-{n:04d}","step_id":step,
                    "artifacts":{"data.json":json_bytes(event)},"units":0}],
                  transport_event=event)
    return True

def select_route(policy,standard_limiter,request_count):
    if policy!="auto":
        return policy
    if not request_count:
        return "batch"
    state=standard_limiter.snapshot()
    if request_count>state["rpd_remaining"] or state["blocked_until"]>standard_limiter.clock()+300:
        return "batch"
    return "standard"

def convert_unsent_standard(api,job_id):
    """Same custom IDs and payload; only never-submitted prepared jobs may switch."""
    job=api._job(job_id)
    if job["mode"]!="standard" or job["status"]!="prepared" or job["event"]!=1 or any(
        k in job for k in ("standard_intent_epoch","standard_reserved_tokens","file_id","batch_id")):
        raise RuntimeError("未送信のprepared通常ジョブのみBatchへ変更可能")
    payload=api._read_artifact(job["input_path"],job["input_sha256"])
    if [r["custom_id"] for r in _rows(payload)]!=job["request_ids"]:
        raise RuntimeError("prepared入力ID不一致")
    prices=api.settings["prices_per_million"]["batch"]
    reserve=sum(_cost(v["input"],v["output"],prices) for v in job["bounds"].values())
    summary=usage_summary(api.jobs)
    if sum(v["estimated_usd"]+v["reserved_usd"] for v in summary.values())-job["reserved_usd"]+reserve>api.budget+1e-12:
        raise BudgetExceeded("方式変更後のAPI予算不足")
    job.update(mode="batch",prices=prices,reserved_usd=reserve)
    return api._event(job,{"transport.json":json_bytes({"from":"standard","to":"batch","input_sha256":job["input_sha256"],"reason":"never submitted"})})
