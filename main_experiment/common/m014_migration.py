"""M014: one-time code migration after completed 01, before any 02 work."""
import re
from .validation import config_digest,json_bytes,sha256
from .logging_utils import utc_now
from .m013_migration import RUN,OLD,STEP as STEP01,REQUESTS

PREVIOUS="acd719e9e380a566301e59ce70166c1a8d6a0ac6"
STEP="02_probe_text_generation"
DECISION="M014"

def migrate(cp,new_code,*,approval,original):
    m=cp.manifest
    if (approval!=DECISION or m["run_id"]!=RUN or m["mode"]!="test" or
        m.get("protocol")!="0.100" or m.get("contract_version")!="phase1-v0.1" or
        m["code_commit"]!=PREVIOUS or original.get("code_commit")!=OLD or
        not re.fullmatch(r"[a-f0-9]{40}",new_code) or new_code in {OLD,PREVIOUS} or
        not getattr(cp.storage,"buffered",False) or not cp.storage.claimed or
        m["config_sha256"]!=config_digest() or m.get("api_budget_usd")!=1 or
        original.get("api_budget_usd")!=1 or original.get("api_mode")!="background" or
        original.get("storage_mode")!="sqlite-git-v1"):
        raise RuntimeError("M014移行対象・承認・保存条件不一致")
    h=m.get("transport_history",[])
    if (len(h)!=2 or h[0]["from_code"]!=OLD or h[0]["to_code"]!=OLD or
        h[1].get("approval")!="M013" or h[1]["from_code"]!=OLD or h[1]["to_code"]!=PREVIOUS or
        m.get("transport_policy")!={STEP01:"background"}):
        raise RuntimeError("M014移行前履歴不一致")
    steps=m.get("steps",{})
    counts=steps.get(STEP01,{}).get("counts",{})
    if (set(steps)!={STEP01} or steps[STEP01].get("status")!="completed" or
        counts.get("x_ranked")!=2 or counts.get("y_ranked")!=40 or counts.get("formal_adopted")!=0):
        raise RuntimeError("M014は01完了・02未開始のみ")
    chunks=m["chunks"]
    required={"phase1-run-settings","transport-policy-0001","transport-policy-0002","x-fixed","xaudit-c01","xfixed-c01","xraw-c01","yraw-c01-01","yraw-c01-02","yaudit-c01-01","yaudit-c01-02","rank-c01-01","rank-c01-02"}
    if {k for k in chunks if not k.startswith(("api-","concept-summary-"))}!=required:
        raise RuntimeError("M014成果物段階不一致")
    jobs=m.get("api_jobs",{})
    ids=[];responses=[]
    for jid,j in jobs.items():
        if (j["job_id"]!=jid or j["step_id"]!=STEP01 or j["mode"]!="background" or
            len(j["request_ids"])!=1 or j.get("parent_job") is not None or
            j["status"]!="collected" or not j.get("response_id") or
            j.get("retryable_ids") or j.get("unknown_ids") or
            j.get("successful_ids")!=j["request_ids"] or j.get("reserved_usd")!=0):
            raise RuntimeError("M014未回収・不明・失敗ジョブあり")
        ids.extend(j["request_ids"]);responses.append(j["response_id"])
        if sha256(cp.storage.read_bytes(j["input_path"],ref=cp.head))!=j["input_sha256"]:
            raise RuntimeError("M014保存済み入力ハッシュ不一致")
    if len(ids)!=len(REQUESTS) or set(ids)!=REQUESTS or len(set(responses))!=len(ids):
        raise RuntimeError("M014ジョブ集合不一致")
    for cid in chunks:
        cp.verify(cid)
    previous=json_bytes(m)
    event={"sequence":3,"step":STEP,"from_mode":"background","to_mode":"background",
           "from_code":PREVIOUS,"to_code":new_code,"at":utc_now(),
           "reason":"M014 approved 02 pre-start hardening","approval":DECISION,
           "jobs_before":len(jobs),"previous_manifest_sha256":sha256(previous),
           "api_jobs_sha256":sha256(json_bytes(jobs)),"config_sha256":m["config_sha256"]}
    cp.save_batch([{"chunk_id":"transport-policy-0003","step_id":STEP,
                    "artifacts":{"data.json":json_bytes(event),"previous_manifest.json":previous},"units":0}],
                  transport_event=event)
    cp.storage.sync(force=True)
    return True
