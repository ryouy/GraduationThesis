"""M015: one-time migration of the reviewed in-flight 02 integration run."""
import json
import math
import re
from pathlib import Path
from .validation import config_digest,json_bytes,sha256
from .logging_utils import utc_now
from .m013_migration import RUN,OLD,STEP as STEP01
from .m014_migration import PREVIOUS as M013_CODE,STEP
from .phase1_probe_texts import M015_REQUEST_ID,M015_RAW_SHA256,M015_SUFFIX

PREVIOUS="71416993cffa6882e25bb405d4b88624cc259082"
DECISION="M015"
APPROVAL_FILE=Path(__file__).with_name("m015_approved_snapshot.json")

def approved_snapshot():
    return json.loads(APPROVAL_FILE.read_text(encoding="utf-8"))

def migrate(cp,new_code,*,approval,original):
    m=cp.manifest
    if (approval!=DECISION or m["run_id"]!=RUN or m["mode"]!="test" or
        m.get("protocol")!="0.100" or m.get("contract_version")!="phase1-v0.1" or
        m["code_commit"]!=PREVIOUS or original.get("code_commit")!=OLD or
        not re.fullmatch(r"[a-f0-9]{40}",new_code) or new_code in {OLD,M013_CODE,PREVIOUS} or
        not getattr(cp.storage,"buffered",False) or not cp.storage.claimed or
        m["config_sha256"]!=config_digest() or m.get("api_budget_usd")!=1 or
        original.get("api_budget_usd")!=1 or original.get("api_mode")!="background" or
        original.get("storage_mode")!="sqlite-git-v1"):
        raise RuntimeError("M015移行対象・承認・保存条件不一致")
    h=m.get("transport_history",[])
    if (len(h)!=3 or h[0]["from_code"]!=OLD or h[0]["to_code"]!=OLD or
        h[1].get("approval")!="M013" or h[1]["from_code"]!=OLD or h[1]["to_code"]!=M013_CODE or
        h[2].get("approval")!="M014" or h[2]["from_code"]!=M013_CODE or h[2]["to_code"]!=PREVIOUS or
        m.get("transport_policy")!={STEP01:"background",STEP:"background"}):
        raise RuntimeError("M015移行前履歴不一致")
    steps=m.get("steps",{})
    if (set(steps)!={STEP01,STEP} or steps[STEP01].get("status")!="completed" or
        steps[STEP].get("status") not in {"running","paused","error"} or
        steps[STEP].get("counts",{}).get("mode")!="explore"):
        raise RuntimeError("M015工程状態不一致")
    baseline=approved_snapshot()
    jobs=m.get("api_jobs",{})
    chunks=m["chunks"]
    if set(jobs)!=set(baseline["jobs"]) or not set(baseline["chunks"])<=set(chunks):
        raise RuntimeError("M015承認済みジョブ・成果物集合不一致")
    if M015_REQUEST_ID+"-quality" in chunks:
        raise RuntimeError("M015対象は未処理であること")
    for cid,expected in baseline["chunks"].items():
        if [[a["path"],a["sha256"]] for a in chunks[cid]["artifacts"]]!=expected:
            raise RuntimeError("M015既存成果物参照変更: "+cid)
    # Local unpushed checkpoint may only extend the reviewed run with known job events
    # or 02 artifacts. Never permit additional requests or unreviewed other steps.
    for cid,c in chunks.items():
        if cid not in baseline["chunks"] and c["step_id"]!=STEP:
            raise RuntimeError("M015未承認の追加工程成果物")
        if not cp.verify(cid):
            raise RuntimeError("M015成果物検証失敗: "+cid)
    ids=[];responses=[];target=None
    immutable=("request_ids","response_id","input_sha256","step_id")
    transitions={"queued":{"queued","in_progress","completed","collected"},
                 "in_progress":{"in_progress","completed","collected"},
                 "collected":{"collected"}}
    for jid,j in jobs.items():
        old=baseline["jobs"][jid]
        if (j["job_id"]!=jid or any(j[k]!=old[k] for k in immutable) or
            j["mode"]!="background" or len(j["request_ids"])!=1 or
            j.get("parent_job") is not None or not j.get("response_id") or
            j.get("retryable_ids") or j.get("unknown_ids") or
            j["status"] not in transitions.get(old["status"],set()) or
            j["event"]<old["event"] or
            (old["status"]=="collected" and j["event"]!=old["event"])):
            raise RuntimeError("M015ジョブ同一性・状態不一致: "+jid)
        if j["status"]=="collected" and (j.get("successful_ids")!=j["request_ids"] or j.get("reserved_usd")!=0):
            raise RuntimeError("M015回収済みジョブ不一致")
        ids.extend(j["request_ids"]);responses.append(j["response_id"])
        if sha256(cp.storage.read_bytes(j["input_path"],ref=cp.head))!=j["input_sha256"]:
            raise RuntimeError("M015保存済み入力ハッシュ不一致")
        latest="api-"+jid+"-"+str(j["event"]).zfill(4)
        if not cp.verify(latest):
            raise RuntimeError("M015最新ジョブイベントなし")
        jobdata=cp.storage.read_bytes(cp.root+"/checkpoints/"+latest+"/job.json",ref=cp.head)
        if json.loads(jobdata)!=j:
            raise RuntimeError("M015ジョブ台帳・イベント不一致")
        if j["request_ids"]==[M015_REQUEST_ID]:
            target=j
    if len(set(ids))!=len(ids) or len(set(responses))!=len(responses):
        raise RuntimeError("M015重複request/response ID")
    if target is None or target["status"]!="collected":
        raise RuntimeError("M015対象応答未回収")
    from .batch_api_client import usage_summary
    usage=usage_summary(jobs)
    # JSON key sorting may change the addition order of binary floats on reopen.
    # Only roundoff at 1e-12 USD is tolerated; the original ledger is not rewritten.
    def same_cost(a,b):
        return isinstance(a,(int,float)) and not isinstance(a,bool) and math.isclose(a,b,rel_tol=0,abs_tol=1e-12)
    saved=m["metrics"].get("api_usage_by_mode",{})
    if set(saved)!=set(usage):
        raise RuntimeError("M015予算台帳mode不一致")
    for mode,values in usage.items():
        if set(saved[mode])!=set(values) or any(
            not same_cost(saved[mode][k],v) if k in {"estimated_usd","reserved_usd"} else saved[mode][k]!=v
            for k,v in values.items()):
            raise RuntimeError("M015予算台帳mode集計不一致")
    for key,value in (("api_usd",sum(v["estimated_usd"] for v in usage.values())),
                      ("api_reserved_usd",sum(v["reserved_usd"] for v in usage.values()))):
        if not same_cost(m["metrics"].get(key),value):
            raise RuntimeError("M015予算台帳不一致: "+key)
    if m["metrics"].get("api_tokens")!=sum(v["input_tokens"]+v["output_tokens"] for v in usage.values()):
        raise RuntimeError("M015 token台帳不一致")
    if m["metrics"]["api_usd"]+m["metrics"]["api_reserved_usd"]>1:
        raise RuntimeError("M015共有予算超過")
    latest="api-"+target["job_id"]+"-"+str(target["event"]).zfill(4)
    normalized=[a for a in chunks[latest]["artifacts"] if "/normalized-" in a["path"]]
    if len(normalized)!=1:
        raise RuntimeError("M015対象正規化応答不一致")
    records=[json.loads(line) for line in cp.storage.read_bytes(normalized[0]["path"],ref=cp.head).splitlines() if line.strip()]
    if (len(records)!=1 or records[0]["custom_id"]!=M015_REQUEST_ID or
        records[0]["response_id"]!=target["response_id"] or records[0]["status"]!="success" or
        sha256(records[0]["text"].encode("utf-8"))!=M015_RAW_SHA256 or
        not records[0]["text"].endswith(M015_SUFFIX) or records[0]["text"].count(M015_SUFFIX)!=1):
        raise RuntimeError("M015対象応答ハッシュ不一致")
    previous=json_bytes(m)
    event={"sequence":4,"step":STEP,"from_mode":"background","to_mode":"background",
           "from_code":PREVIOUS,"to_code":new_code,"at":utc_now(),
           "reason":"M015 exact saved duplicate audit recovery","approval":DECISION,
           "approved_snapshot_commit":baseline["source_commit"],"jobs_before":len(jobs),
           "previous_manifest_sha256":sha256(previous),
           "api_jobs_sha256":sha256(json_bytes(jobs)),"config_sha256":m["config_sha256"]}
    cp.save_batch([{"chunk_id":"transport-policy-0004","step_id":STEP,
                    "artifacts":{"data.json":json_bytes(event),"previous_manifest.json":previous},"units":0}],
                  transport_event=event)
    cp.storage.sync(force=True)
    return True
