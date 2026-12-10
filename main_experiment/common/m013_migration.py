"""One-time, explicitly approved recovery of the M013 integration run only."""
import re
from .validation import config_digest,json_bytes,sha256
from .logging_utils import utc_now

RUN="v0100-bg-integration-001"
OLD="39c18be410369d2aa29a5599a079e1d06f811d6f"
STEP="01_concept_candidates"
REQUESTS={"xgen-c01","xaudit-c01","ygen-c01-01","ygen-c01-02","yaudit-c01-01","yaudit-c01-02"}
DECISION="M013"

def migrate(cp,new_code,*,approval,original):
    """Atomic append-only migration; caller holds single-writer lock and validates frozen settings."""
    m=cp.manifest
    if (approval!=DECISION or m["run_id"]!=RUN or m["mode"]!="test" or
        m.get("protocol")!="0.100" or m.get("contract_version")!="phase1-v0.1" or
        m["code_commit"]!=OLD or original.get("code_commit")!=OLD or
        not re.fullmatch(r"[a-f0-9]{40}",new_code) or new_code==OLD or
        not getattr(cp.storage,"buffered",False) or not cp.storage.claimed or
        m["config_sha256"]!=config_digest() or m.get("api_budget_usd")!=1 or
        original.get("api_budget_usd")!=1 or original.get("api_mode")!="background" or
        original.get("storage_mode")!="sqlite-git-v1"):
        raise RuntimeError("M013移行対象・承認・保存条件不一致")
    history=m.get("transport_history",[])
    if (len(history)!=1 or history[0]["from_code"]!=OLD or history[0]["to_code"]!=OLD or
        m.get("transport_policy")!={STEP:"background"}):
        raise RuntimeError("M013移行前履歴不一致")
    required={"phase1-run-settings","transport-policy-0001","x-fixed","xaudit-c01","xfixed-c01","xraw-c01","yraw-c01-01","yraw-c01-02"}
    chunks=m["chunks"]
    if {k for k in chunks if not k.startswith("api-")}!=required:
        raise RuntimeError("M013移行対象の成果物段階が不一致")
    jobs=m.get("api_jobs",{})
    ids=[]
    response_ids=[]
    for jid,j in jobs.items():
        if (j["job_id"]!=jid or j["step_id"]!=STEP or j["mode"]!="background" or
            len(j["request_ids"])!=1 or j.get("parent_job") is not None or
            not j.get("response_id") or j.get("retryable_ids") or j.get("unknown_ids")):
            raise RuntimeError("M013ジョブ同一性・未確定状態不一致")
        cid=j["request_ids"][0]
        ids.append(cid);response_ids.append(j["response_id"])
        allowed={"queued","in_progress","completed","collected"} if cid=="yaudit-c01-01" else {"collected"}
        if j["status"] not in allowed or (j["status"]=="collected" and j.get("successful_ids")!=[cid]):
            raise RuntimeError("M013ジョブ状態不一致: "+cid)
        if sha256(cp.storage.read_bytes(j["input_path"],ref=cp.head))!=j["input_sha256"]:
            raise RuntimeError("M013保存済み入力ハッシュ不一致")
    if len(ids)!=len(REQUESTS) or set(ids)!=REQUESTS or len(set(response_ids))!=len(ids):
        raise RuntimeError("M013ジョブ集合不一致")
    for cid in chunks:
        cp.verify(cid)
    previous=json_bytes(m)
    event={"sequence":2,"step":STEP,"from_mode":"background","to_mode":"background",
           "from_code":OLD,"to_code":new_code,"at":utc_now(),"reason":"M013 approved integration recovery",
           "approval":DECISION,"jobs_before":len(jobs),"previous_manifest_sha256":sha256(previous),
           "api_jobs_sha256":sha256(json_bytes(jobs)),"config_sha256":m["config_sha256"]}
    cp.save_batch([{"chunk_id":"transport-policy-0002","step_id":STEP,
                    "artifacts":{"data.json":json_bytes(event),"previous_manifest.json":previous},"units":0}],
                  transport_event=event)
    cp.storage.sync(force=True)
    return True
