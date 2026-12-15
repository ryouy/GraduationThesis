"""Bounded semantic retries for production 02; immutable response evidence."""
import json
from pathlib import Path
from .validation import json_bytes,sha256,config_digest
from .logging_utils import utc_now
from .response_validation import ResponseValidationError
RUN="v0100-bg-main-001"
OLD="70d836e437e78ef9501985fc7355b0bc19cc2727"
STEP="02_probe_text_generation"
EVENT="transport-policy-0005"
APPROVAL="researcher-02-semantic-retry-20261215"
MAX_RETRIES=3
RETRYABLE={"marker","json_syntax","count_mismatch","duplicate_key","nonstandard_constant","field_type","enum","schema_shape","id_duplicate","id_missing","id_extra"}
class RetryExhausted(Exception):
    pass

def enabled(p):
    if p.step!=STEP or p.mode!="background" or getattr(p,"saved_only",False):
        return False
    run=p.cp.manifest.get("run_id")
    if run==RUN:
        return p.exists(EVENT) and p.get(EVENT).get("approval")==APPROVAL
    if run=="v0100-bg-main-002" and p.exists("home-restart-source-01"):
        source=p.get("home-restart-source-01")
        return source.get("approval")=="researcher-home-restart-20261215" and source.get("source_manifest_blob")=="bd41a92fc8ca905b1f8e9e37e3032d0b0fa83f6a"
    return False

def attempt_key(cid,n):
    return "semantic-retry-"+sha256(json_bytes([cid,n]))[:32]

def resolve(p,cid):
    if not enabled(p): return cid,0
    actual=cid
    for n in range(1,MAX_RETRIES+2):
        key=attempt_key(cid,n)
        if not p.exists(key): return actual,n-1
        rec=p.get(key)
        if rec["logical_id"]!=cid or rec["previous_id"]!=actual or rec["attempt"]!=n:
            raise RuntimeError("semantic retry chain mismatch")
        if rec["next_id"] is None:
            raise RetryExhausted(cid)
        actual=rec["next_id"]
    raise RuntimeError("semantic retry chain overflow")

def defer(p,cid,text,exc,kind):
    if not enabled(p) or not isinstance(exc,ResponseValidationError) or exc.code not in RETRYABLE:
        return False
    actual,attempt=resolve(p,cid)
    jobs=[j for j in p.api.jobs.values() if j["step_id"]==STEP and actual in j["request_ids"]]
    if len(jobs)!=1: raise RuntimeError("semantic retry job identity")
    job=jobs[0]
    if job["status"]!="collected" or job.get("successful_ids")!=[actual] or job.get("unknown_ids") or job.get("retryable_ids"):
        raise RuntimeError("semantic retry requires definitively collected response")
    results=p.api.results(job["job_id"])
    if len(results)!=1 or results[0]["text"]!=text or results[0]["status"]!="success":
        raise RuntimeError("semantic retry source response mismatch")
    n=attempt+1
    q=p.quarantine(actual,text,exc,kind=kind)
    marker="semantic quarantine: "+actual
    if marker in p.blocked: p.blocked.remove(marker)
    nxt="sem-"+sha256(json_bytes([cid,n]))[:40] if n<=MAX_RETRIES else None
    record={"logical_id":cid,"previous_id":actual,"previous_job_id":job["job_id"],"previous_input_sha256":job["input_sha256"],"attempt":n,"next_id":nxt,"quarantine":q,"raw_response_sha256":sha256(text.encode()),"classification":exc.code,"approval":APPROVAL}
    p.put(attempt_key(cid,n),record)
    p.flush()
    print("SEMANTIC_RETRY",cid,"attempt",n,"of",MAX_RETRIES,"scheduled" if nxt else "exhausted; pair held",flush=True)
    if nxt is None: raise RetryExhausted(cid)
    return True

def verify_retry_intent(p,cid,actual,attempt,req):
    if not attempt: return
    from .batch_api_client import _rows
    rec=p.get(attempt_key(cid,attempt))
    parent=p.api.jobs[rec["previous_job_id"]]
    raw=p.api._read_artifact(parent["input_path"],rec["previous_input_sha256"])
    old=_rows(raw)
    if len(old)!=1 or old[0]["custom_id"]!=rec["previous_id"] or old[0]["body"]!=p.api._request_body(req,p.mode):
        raise RuntimeError("semantic retry changed original request body")

def migrate(p,target,*,raw,original):
    cp=p.cp;m=cp.manifest;s=cp.storage
    def require(ok,msg):
        if not ok: raise RuntimeError("semantic retry migration: "+msg)
    require(raw is not None and json.loads(raw)==m and m["run_id"]==RUN and m["mode"]=="main" and m["code_commit"]==OLD and m["config_sha256"]==config_digest() and original["api_budget_usd"]==m["api_budget_usd"]==20,"identity")
    require(s.claimed and s.pending_count()==0 and s._read_git(s._get("base"),cp.path)==raw,"single writer synchronized")
    require(len(m["transport_history"])==4 and m["transport_history"][-1]["to_code"]==OLD and m["steps"]["01_concept_candidates"]["status"]=="completed","history")
    b=json.loads(Path(__file__).with_name("production_semantic_retry_baseline.json").read_text())
    jobs=m["api_jobs"]
    require(set(jobs)==set(b["jobs"]),"job set")
    for jid,(response,ih,event,status,ids,step) in b["jobs"].items():
        j=jobs[jid]
        require(j.get("response_id")==response and j["input_sha256"]==ih and j["event"]>=event and j["request_ids"]==ids and j["step_id"]==step and not j.get("unknown_ids") and not j.get("retryable_ids") and j["status"] in {"queued","in_progress","completed","collected"} and (status!="collected" or (j["status"]=="collected" and j["event"]==event)),"job "+jid)
    for k,hashes in b["chunks"].items():
        require(k in m["chunks"] and [a["sha256"] for a in m["chunks"][k]["artifacts"]]==hashes,"artifact identity "+k)
    for k in m["chunks"]:
        require(k in b["chunks"] or any(k.startswith("api-"+jid+"-") for jid in jobs),"new chunk "+k)
        require(cp.verify(k),"artifact "+k)
    previous=json_bytes(m)
    event={"sequence":5,"step":STEP,"from_mode":"background","to_mode":"background","from_code":OLD,"to_code":target,"at":utc_now(),"reason":"Bounded semantic retries; unchanged prompt, strict validation, immutable evidence","approval":APPROVAL,"jobs_before":len(jobs),"previous_manifest_sha256":sha256(previous),"api_jobs_sha256":sha256(json_bytes(jobs)),"config_sha256":config_digest()}
    cp.save_batch([{"chunk_id":EVENT,"step_id":STEP,"artifacts":{"data.json":json_bytes(event),"previous_manifest.json":previous},"units":0}],transport_event=event)
    s.sync(force=True)
    print("02 semantic retry: migration complete",flush=True)
    return True
