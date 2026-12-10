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
    return {"approval_id":"M019","target_code":target,"revision":1,"registry_sha256":digest(INITIAL),"registry_approval":"M018","structured_outputs":False,"saved_only":True,"source":SOURCE}

def resume(phase,target):
    cp=phase.cp
    m=cp.manifest
    require(m["run_id"]==RUN and m["code_commit"]==target and m["config_sha256"]==CONFIG==config_digest(),"resume identity")
    for key in (EVENT,REGISTRY,ACTIVATION):
        require(cp.verify(key),"missing migration checkpoint")
    require(phase.get(ACTIVATION)==activation(target) and phase.get(REGISTRY)==INITIAL,"activation changed")
    h=m["transport_history"]
    require(len(h)==5 and h[-1]==phase.get(EVENT) and h[-1]["approval"]=="M019" and h[-1]["from_code"]==PREVIOUS and h[-1]["to_code"]==target,"migration history")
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
