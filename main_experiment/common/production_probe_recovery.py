"""Append-only production 02 recovery; no changes to research verdicts."""
import json
import re
from pathlib import Path
from .validation import config_digest,json_bytes,sha256
from .logging_utils import utc_now
from .response_validation import ResponseValidationError
RUN="v0100-bg-main-001"
OLD="9fa2e4b2c009ea7148a2212d12ee838c9650ab5c"
STEP="02_probe_text_generation"
CONFIG="ad5cb11cd0e89bd1fba2e7e8c0751b063ca8868b8399aa447774d4b1b1dfa52f"
APPROVAL="researcher-02-marker-recovery-20261215"
QUARANTINE="quarantine-60e76428ebac4d609dbca25b32b970dd"
RID="pt-explore-c01-01-20-r0-explore-Y-situation-audit"
RAW_HASH="6e7ae9bc079e036df6b0806c4a65af83e261a73994daa5dee7aa78a8e3fabaff"
SUFFIX="</|fim_suffix|>"
EVENT="transport-policy-0004"

def require(ok,message):
    if not ok:
        raise RuntimeError("02 marker recovery: "+message)

def recover_audit(phase,request_id,text,parser,rows):
    if phase.cp.manifest.get("run_id")!=RUN or not phase.exists(EVENT):
        return text,None
    if phase.get(EVENT).get("approval")!=APPROVAL:
        return text,None
    try:
        parser(text,rows)
        return text,None
    except ResponseValidationError as exc:
        if exc.code!="marker" or not text.endswith(SUFFIX) or text.count(SUFFIX)!=1:
            raise
    processed=text[:-len(SUFFIX)]
    parser(processed,rows)
    return processed,{"rule_version":"02-exact-terminal-marker-v1","approval":APPROVAL,"request_id":request_id,"removed_suffix":SUFFIX,"raw_response_sha256":sha256(text.encode()),"processed_response_sha256":sha256(processed.encode()),"reason":"remove one exact terminal non-JSON marker; unchanged audit IDs and values"}

def migrate(phase,target,*,raw,original):
    cp=phase.cp
    m=cp.manifest
    storage=cp.storage
    require(raw is not None and json.loads(raw)==m,"local manifest mismatch")
    require(m["run_id"]==RUN and m["mode"]=="main" and m["code_commit"]==OLD and m["config_sha256"]==CONFIG==config_digest() and m["api_budget_usd"]==20 and original["api_budget_usd"]==20,"identity/settings")
    require(re.fullmatch(r"[a-f0-9]{40}",target) and target!=OLD,"target")
    require(storage.claimed and storage.pending_count()==0 and storage._read_git(storage._get("base"),cp.path)==raw,"exclusive synchronized writer required")
    require(m["steps"]["01_concept_candidates"]["status"]=="completed" and len(m["transport_history"])==3 and m["transport_history"][-1]["to_code"]==OLD,"01 completion/history")
    baseline=json.loads(Path(__file__).with_name("production_probe_recovery_baseline.json").read_text(encoding="utf-8"))
    jobs=m["api_jobs"]
    require(set(jobs)==set(baseline["jobs"]),"job set changed; review required")
    for jid,(response,input_hash,event,status,ids,step) in baseline["jobs"].items():
        j=jobs[jid]
        require(j.get("response_id")==response and j["input_sha256"]==input_hash and j["event"]>=event and j["request_ids"]==ids and j["step_id"]==step and not j.get("unknown_ids") and not j.get("retryable_ids"),"job identity "+jid)
        require(j["status"] in {"queued","in_progress","completed","collected"} and (status!="collected" or (j["status"]=="collected" and j["event"]==event)),"job state "+jid)
    for key,hashes in baseline["chunks"].items():
        require(key in m["chunks"] and [a["sha256"] for a in m["chunks"][key]["artifacts"]]==hashes,"original artifact identity "+key)
    for key in m["chunks"]:
        if key not in baseline["chunks"]:
            require(any(key.startswith("api-"+jid+"-") for jid in jobs),"unexpected new research chunk "+key)
        require(cp.verify(key),"artifact "+key)
    q=phase.get(QUARANTINE)
    require(q["request_id"]==RID and q["raw_response_sha256"]==RAW_HASH and q["classification"]=="marker","quarantine identity")
    text=storage.read_bytes(cp.root+"/checkpoints/"+QUARANTINE+"/raw_response.txt",ref=cp.head).decode()
    require(sha256(text.encode())==RAW_HASH and text.endswith(SUFFIX) and text.count(SUFFIX)==1,"exact marker")
    from .phase1_probe_texts import audit_results
    generated=phase.get(RID[:-len("-audit")]+"-generated")
    rows=[r for r in generated if not r["machine_reason"]]
    audit_results(text[:-len(SUFFIX)],rows)
    previous=json_bytes(m)
    event={"sequence":4,"step":STEP,"from_mode":"background","to_mode":"background","from_code":OLD,"to_code":target,"at":utc_now(),"reason":"Exact terminal marker removal with full strict validation and append-only evidence","approval":APPROVAL,"jobs_before":len(jobs),"previous_manifest_sha256":sha256(previous),"api_jobs_sha256":sha256(json_bytes(jobs)),"config_sha256":CONFIG}
    cp.save_batch([{"chunk_id":EVENT,"step_id":STEP,"artifacts":{"data.json":json_bytes(event),"previous_manifest.json":previous},"units":0}],transport_event=event)
    storage.sync(force=True)
    print("02 marker recovery: migration complete; strict audit validation preserved",flush=True)
    return True
