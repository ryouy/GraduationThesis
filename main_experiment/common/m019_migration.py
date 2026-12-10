"""M019 fixed-snapshot verification and atomic checkpoint migration.

No provider client is constructed here. The caller must use an exclusive,
claimed SQLite writer and an independently approved target commit.
"""
import hashlib
import json
import math
import re
from copy import deepcopy
from .validation import config_digest, json_bytes, sha256
from .logging_utils import utc_now
from .batch_api_client import usage_summary, _rows, _output_text, _usage
from .recovery_registry import INITIAL, RUN, digest, activate_registry, recover
from .response_audit import expected_from_request

SOURCE="eca78f721c8af6709ca52313a4a69b60d0ea3992"
MANIFEST_BLOB="79aa3077f909dc9b695b588ba5695a2d39a18589"
PREVIOUS="bfc1845ae58d6ffefdf29411f8c99af4ab89764c"
STEP="02_probe_text_generation"
EVENT="transport-policy-0005"
REGISTRY="recovery-registry-1"
ACTIVATION="m019-recovery-activation"
RECOVERY="m019-recovery-result"
EXECUTION="m020-execution-approval"
REPAIR_EVENT="transport-policy-0006"
REPAIR_SOURCE="9d9b0c625e55e0f03f596f301597088c6ca87de9"
REPAIR_BLOB="06fc4319e75766ff60bff1b066af5df63c500e30"
REPAIR_PREVIOUS="433ff02a9d8fb2f570901124378693c723ef4c13"
CONFIG="ad5cb11cd0e89bd1fba2e7e8c0751b063ca8868b8399aa447774d4b1b1dfa52f"

def require(ok, reason):
    if not ok:
        raise RuntimeError("M019: "+reason)

def baseline(raw):
    blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    require(blob==MANIFEST_BLOB,"unapproved snapshot")
    return json.loads(raw)

def read(cp,path):
    return cp.storage.read_bytes(path,ref=cp.head)

def parts(cp,chunk,prefix):
    refs=sorted((a for a in chunk["artifacts"] if a["path"].rsplit("/",1)[-1].startswith(prefix)),key=lambda a:a["path"])
    require(bool(refs),"missing "+prefix)
    return b"".join(read(cp,a["path"]) for a in refs)

def verify(cp,raw):
    old=baseline(raw)
    m=cp.manifest
    require(m==old,"local manifest differs from approved snapshot")
    require(getattr(cp.storage,"buffered",False) and cp.storage.claimed,"exclusive SQLite writer required")
    require(cp.storage.pending_count()==0,"unapproved pending local files")
    require(cp.storage._read_git(cp.storage._get("base"),cp.path)==raw,"remote manifest mismatch")
    owner=json.loads(read(cp,cp.storage.guard))
    require(owner.get("owner")==cp.storage._get("owner"),"writer mismatch")
    require(m["run_id"]==RUN and m["protocol"]=="0.100" and m["contract_version"]=="phase1-v0.1" and m["mode"]=="test" and m["code_commit"]==PREVIOUS and m["config_sha256"]==CONFIG==config_digest(),"identity/config")
    require([h.get("approval") for h in m["transport_history"]]==[None,"M013","M014","M015"],"history")
    require(m["api_budget_usd"]==m["metrics"]["api_budget_usd"]==1,"budget")
    require(not any(k.startswith("recovery-registry-") or k=="structured-output-policy-v1" for k in m["chunks"]),"policy")
    for cid in m["chunks"]:
        require(cp.verify(cid),"artifact "+cid)
    jobs=m["api_jobs"]
    require(len(jobs)==123,"job count")
    ids=set(); responses=set(); evidence={}
    for jid,j in jobs.items():
        require(j["job_id"]==jid and j["mode"]=="background" and j["status"]=="collected" and not j.get("structured") and not j.get("parent_job") and not j["retryable_ids"] and not j["unknown_ids"] and j["reserved_usd"]==0,"job "+jid)
        require(len(j["request_ids"])==1 and j["successful_ids"]==j["request_ids"],"request IDs")
        cid=j["request_ids"][0]; rid=j["response_id"]
        require(cid not in ids and bool(rid) and rid not in responses,"duplicate ID")
        ids.add(cid); responses.add(rid)
        inp=read(cp,j["input_path"])
        require(sha256(inp)==j["input_sha256"],"input hash")
        req=_rows(inp)
        require(len(req)==1 and req[0]["custom_id"]==cid and "text" not in req[0]["body"],"request intent")
        key=f"api-{jid}-{j['event']:04d}"
        chunk=m["chunks"][key]
        require(json.loads(read(cp,cp.root+"/checkpoints/"+key+"/job.json"))==j,"job event")
        out=_rows(parts(cp,chunk,"output-")); norm=_rows(parts(cp,chunk,"normalized-"))
        require(len(out)==len(norm)==1 and out[0]["custom_id"]==norm[0]["custom_id"]==cid,"output IDs")
        body=out[0]["response"]["body"]
        require(body["id"]==norm[0]["response_id"]==rid and norm[0]["status"]=="success" and _output_text(body)==norm[0]["text"] and _usage(body)==norm[0]["usage"],"raw/normalized mismatch")
        require(body["metadata"]["job_id"]==jid and body["metadata"]["run_id"]==RUN and body["metadata"]["input_sha256"]==j["input_sha256"],"response metadata")
        evidence[cid]=(jid,req[0]["body"],norm[0]["text"])
    usage=usage_summary(jobs)
    metrics=m["metrics"]
    def same(a,b):
        return math.isclose(a,b,rel_tol=0,abs_tol=1e-12)
    require(set(usage)==set(metrics["api_usage_by_mode"]),"usage modes")
    for mode,values in usage.items():
        saved=metrics["api_usage_by_mode"][mode]
        require(set(saved)==set(values) and all(same(saved[k],v) if k.endswith("_usd") else saved[k]==v for k,v in values.items()),"usage ledger")
    require(same(metrics["api_usd"],sum(v["estimated_usd"] for v in usage.values())) and same(metrics["api_reserved_usd"],sum(v["reserved_usd"] for v in usage.values())) and metrics["api_tokens"]==sum(v["input_tokens"]+v["output_tokens"] for v in usage.values()),"budget ledger")
    require(metrics["api_usd"]+metrics["api_reserved_usd"]<=1,"budget exceeded")
    for e in INITIAL["entries"]:
        jid,body,text=evidence[e["request_id"]]
        require(e["evidence"].split(":")[1]==jid and sha256(text.encode())==e["raw_response_sha256"],"registry evidence")
        _,expected=expected_from_request(e["kind"],body["input"])
        recover(INITIAL,run_id=RUN,request_id=e["request_id"],text=text,kind=e["kind"],ids=expected)
    return {"jobs":len(jobs),"artifacts":sum(len(c["artifacts"]) for c in m["chunks"].values()),"registry_entries":len(INITIAL["entries"])}

def activation(target):
    return {"approval_id":"M019","target_code":target,"revision":1,"registry_sha256":digest(INITIAL),"registry_approval":"M018","structured_outputs":False,"saved_only":True,"elapsed_time_gate":"disabled-M020","source":SOURCE}

def resume(phase,target):
    cp=phase.cp
    m=cp.manifest
    require(m["run_id"]==RUN and m["code_commit"]==target and m["config_sha256"]==CONFIG==config_digest(),"resume identity")
    for key in (EVENT,REGISTRY,ACTIVATION):
        require(cp.verify(key),"missing migration checkpoint")
    h=m["transport_history"]
    require(len(h) in (5,6) and h[4]==phase.get(EVENT) and h[4]["approval"]=="M019" and h[4]["from_code"]==PREVIOUS,"migration history")
    initial_target=h[4]["to_code"]
    require(phase.get(ACTIVATION)==activation(initial_target) and phase.get(REGISTRY)==INITIAL,"activation changed")
    if len(h)==6:
        require(cp.verify(REPAIR_EVENT) and h[5]==phase.get(REPAIR_EVENT) and h[5]["approval"]=="M019-AUDIT-WAIT-FIX" and h[5]["from_code"]==initial_target==REPAIR_PREVIOUS and h[5]["to_code"]==target,"repair history")
    else:
        require(initial_target==target,"migration target")
    require("structured-output-policy-v1" not in m["chunks"] and not any(j.get("structured") for j in m["api_jobs"].values()),"structured outputs forbidden")
    activate_registry(phase,approved_revision=1,approved_sha256=digest(INITIAL),approval_id="M018")
    phase.saved_only=True

def migrate(phase,target,*,approval,approved_target,raw):
    cp=phase.cp
    require(approval=="M019" and target==approved_target and re.fullmatch(r"[a-f0-9]{40}",target) and target!=PREVIOUS,"target approval")
    if EVENT in cp.manifest["chunks"]:
        resume(phase,target)
        return False
    verify(cp,raw)
    previous=json_bytes(cp.manifest)
    event={"sequence":5,"step":STEP,"from_mode":"background","to_mode":"background","from_code":PREVIOUS,"to_code":target,"at":utc_now(),"reason":"M019 integrated saved-response recovery","approval":"M019","approved_snapshot_commit":SOURCE,"jobs_before":123,"previous_manifest_sha256":sha256(previous),"api_jobs_sha256":sha256(json_bytes(cp.manifest["api_jobs"])),"config_sha256":CONFIG}
    chunks=[{"chunk_id":key,"step_id":STEP,"artifacts":artifacts,"units":0} for key,artifacts in ((EVENT,{"data.json":json_bytes(event),"previous_manifest.json":previous}),(REGISTRY,{"data.json":json_bytes(INITIAL)}),(ACTIVATION,{"data.json":json_bytes(activation(target))}))]
    cp.save_batch(chunks,transport_event=event)
    resume(phase,target)
    return True

class SavedOnlyClient:
    """No provider transport or credential; all provider operations fail closed."""
    def with_options(self, **kwargs):
        return self

    def __getattr__(self, name):
        raise RuntimeError("M019 provider access forbidden: "+name)

def record_recovery(phase,result):
    """Record a successful offline tick at the new-request boundary, not a blanket approval."""
    cp=phase.cp
    require(phase.saved_only and phase.api.saved_only,"offline recovery required")
    require(not phase.staged and not phase.wanted,"uncommitted recovery")
    blocked=list(phase.blocked)
    progress=result["progress"]
    status=progress["status"]
    require(all(x.startswith("M019 new response required: ") for x in blocked),"unexpected recovery error")
    require(result.get("api",{}).get("submitted")==[],"unexpected submission")
    require(progress.get("errors",[])==blocked,"progress error mismatch")
    if status=="running" and blocked:
        boundary="new_request"
    elif status=="audit_wait" and not blocked:
        require(progress.get("counts",{}).get("human_wait",0)>0,"missing human audit tasks")
        require(progress==cp.manifest["steps"][STEP],"uncommitted audit status")
        pairs=progress["counts"]["pair_counts"]
        require(bool(pairs) and all(v["status"] in ("audit_wait","approved","rejected") for v in pairs.values()),"unfinished pair")
        boundary="human_audit"
    else:
        raise RuntimeError("M019: not a clean recovery boundary")
    require(not any(k.startswith("quarantine-") and k not in json.loads(phase.cp.storage.read_bytes(cp.root+"/checkpoints/"+EVENT+"/previous_manifest.json",ref=cp.head))["chunks"] for k in cp.manifest["chunks"]),"new quarantine requires review")
    require(sha256(json_bytes(cp.manifest["api_jobs"]))==cp.manifest["transport_history"][4]["api_jobs_sha256"],"jobs changed during recovery")
    data={"boundary":boundary,"human_wait":progress.get("counts",{}).get("human_wait",0),"target_code":cp.manifest["code_commit"],"registry_sha256":digest(INITIAL),
          "api_jobs_sha256":sha256(json_bytes(cp.manifest["api_jobs"])),
          "created_at":cp.manifest["created_at"],"new_requests":sorted(set(blocked)),
          "api_submissions":0}
    if phase.exists(RECOVERY):
        require(phase.get(RECOVERY)==data,"recovery boundary changed")
    else:
        phase.put(RECOVERY,data);phase.flush()
    return data

def authorize_execution(phase,target,*,approval):
    """Separate MASTER decision, only after durable offline recovery evidence."""
    require(approval=="M020-EXECUTE","execution approval required")
    resume(phase,target)
    cp=phase.cp
    require(cp.verify(RECOVERY),"offline recovery not recorded")
    rec=phase.get(RECOVERY)
    require(rec["target_code"]==target and rec["registry_sha256"]==digest(INITIAL) and rec["created_at"]==cp.manifest["created_at"] and rec["api_submissions"]==0 and ((rec.get("boundary","new_request")=="new_request" and bool(rec["new_requests"])) or (rec.get("boundary")=="human_audit" and not rec["new_requests"] and rec.get("human_wait",0)>0)),"recovery evidence mismatch")
    data={"approval_id":approval,"target_code":target,"recovery_sha256":sha256(json_bytes(rec)),"elapsed_time_gate":"disabled-M020"}
    if phase.exists(EXECUTION):
        require(cp.verify(EXECUTION) and phase.get(EXECUTION)==data,"execution approval mismatch")
    else:
        require(rec["api_jobs_sha256"]==sha256(json_bytes(cp.manifest["api_jobs"])),"job ledger changed before execution")
        phase.put(EXECUTION,data);phase.flush()
    return data

def repair_migrated_run(phase,target,*,approved_target,raw):
    """Owner-approved one-time repair, only from the exact post-recovery snapshot.
    No historical artifacts or activation records are rewritten.
    """
    cp=phase.cp
    require(target==approved_target and re.fullmatch(r"[a-f0-9]{40}",target) and target!=REPAIR_PREVIOUS,"repair target")
    if REPAIR_EVENT in cp.manifest["chunks"]:
        resume(phase,target)
        return False
    require(phase.api.saved_only,"repair must be offline")
    blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    require(blob==REPAIR_BLOB and cp.manifest==json.loads(raw),"unapproved post-recovery snapshot")
    storage=cp.storage
    require(getattr(storage,"buffered",False) and storage.claimed and storage.pending_count()==0,"exclusive clean SQLite writer required")
    require(storage._read_git(storage._get("base"),cp.path)==raw,"remote manifest mismatch")
    owner=json.loads(read(cp,storage.guard))
    require(owner.get("owner")==storage._get("owner"),"writer mismatch")
    resume(phase,REPAIR_PREVIOUS)
    m=cp.manifest
    require(RECOVERY not in m["chunks"] and EXECUTION not in m["chunks"],"recovery/execution already recorded")
    require(m["steps"][STEP]["status"]=="audit_wait" and m["steps"][STEP]["counts"]["human_wait"]==13 and not m["steps"][STEP]["errors"],"unexpected recovery state")
    for key in m["chunks"]:
        require(cp.verify(key),"artifact "+key)
    require(sha256(json_bytes(m["api_jobs"]))==m["transport_history"][4]["api_jobs_sha256"] and len(m["api_jobs"])==123,"job ledger changed")
    previous=json_bytes(m)
    event={"sequence":6,"step":STEP,"from_mode":"background","to_mode":"background","from_code":REPAIR_PREVIOUS,"to_code":target,"at":utc_now(),"reason":"Researcher-approved M019 human audit boundary repair","approval":"M019-AUDIT-WAIT-FIX","approved_snapshot_commit":REPAIR_SOURCE,"jobs_before":123,"previous_manifest_sha256":sha256(previous),"api_jobs_sha256":sha256(json_bytes(m["api_jobs"])),"config_sha256":CONFIG}
    cp.save_batch([{"chunk_id":REPAIR_EVENT,"step_id":STEP,"artifacts":{"data.json":json_bytes(event),"previous_manifest.json":previous},"units":0}],transport_event=event)
    resume(phase,target)
    return True
