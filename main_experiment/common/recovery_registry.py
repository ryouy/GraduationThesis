"""M018 recovery registry: declarative, pinned, append-only, no provider calls."""
import re
from copy import deepcopy
from .validation import json_bytes,sha256,safe_id
from .response_validation import strict_json,validate_response,fail

RUN="v0100-bg-integration-001"
SNAPSHOT="90f010109e23a59f4f2499940dd56fc76a612223"
SUFFIX="</|fim_suffix|>"
def _entry(approval,rid,digest,kind,transform,job,**extra):
    return dict(approval_id=approval,rule_version=approval+"-v1",run_id=RUN,
        request_id=rid,raw_response_sha256=digest,kind=kind,transformation=transform,
        evidence=SNAPSHOT+":"+job,**extra)

INITIAL={"revision":1,"previous_sha256":None,"approval_id":"M018","entries":[
    _entry("M013","yaudit-c01-01","c3de946459acfff9b3f203357544090da4e775f1cf85719b36f0ac48b8f205b4","concept_audit","exclude_context_x","bg-6c033b969c438c75ace5e4c1188535af",context_id="c01-01"),
    _entry("M013","yaudit-c01-02","e6782b3345c185ac011c69183f5e71ed4cd482dfb5817d1446ab0ccf7e5d54b7","concept_audit","exclude_context_x","bg-9ef29406ee2124e5037d9e3a70f49105",context_id="c01-02"),
    _entry("M015","pt-explore-c01-02-10-r0-dup-0015","eb5ca2bd4863fec7d064efb7a5c518f40fbf1000c8741c753498d1067c887bbb","duplicate_audit","exact_suffix","bg-cd2300c7cac60dcc81212035cfcaccdb"),
    _entry("M017","pt-explore-c01-02-10-r0-dup-0021","ccee194dd36497dd2b4928b5a4a6f26a77328213db7a5a432f2b391de96f3661","duplicate_audit","id_keyed_object","bg-76abef1ad3fabf48c97b633b434d78ab")]}

def digest(registry):
    return sha256(json_bytes(registry))

def check_registry(registry):
    if not isinstance(registry,dict) or set(registry)!={"revision","previous_sha256","approval_id","entries"}:
        fail("registry","invalid registry fields")
    if type(registry["revision"]) is not int or registry["revision"]<1:
        fail("registry","invalid revision")
    if not re.fullmatch(r"M\d{3,}",registry["approval_id"]): fail("registry","approval ID")
    prev=registry["previous_sha256"]
    if (registry["revision"]==1 and prev is not None) or (registry["revision"]>1 and not re.fullmatch(r"[a-f0-9]{64}",prev or "")):
        fail("registry","previous digest")
    if not isinstance(registry["entries"],list): fail("registry","entries")
    seen=set()
    for e in registry["entries"]:
        if not isinstance(e,dict): fail("registry","entry type")
        t=e.get("transformation")
        fields={"approval_id","rule_version","run_id","request_id","raw_response_sha256","kind","transformation","evidence"}
        if t=="exclude_context_x": fields.add("context_id")
        if set(e)!=fields or any(not isinstance(v,str) or not v for v in e.values()):
            fail("registry","unknown/missing entry fields")
        if t not in {"exclude_context_x","exact_suffix","id_keyed_object"}: fail("registry","unknown transform")
        if e["kind"]!=("concept_audit" if t=="exclude_context_x" else "duplicate_audit"): fail("registry","kind")
        if not re.fullmatch(r"M\d{3,}",e["approval_id"]) or e["rule_version"]!=e["approval_id"]+"-v1":
            fail("registry","approval/version")
        if not re.fullmatch(r"[a-f0-9]{64}",e["raw_response_sha256"]): fail("registry","digest")
        safe_id(e["run_id"]);safe_id(e["request_id"])
        key=(e["run_id"],e["request_id"],e["raw_response_sha256"])
        if key in seen: fail("registry","duplicate rule")
        seen.add(key)
    return registry

def pin_registry(phase,registry,*,approved_revision,approved_sha256,approval_id):
    """Called only by MASTER migration/activation, not automatically by a run."""
    check_registry(registry)
    if (registry["revision"],digest(registry),registry["approval_id"])!=(approved_revision,approved_sha256,approval_id):
        fail("registry","unapproved revision or hash")
    run=phase.cp.manifest["run_id"]
    if not any(e["run_id"]==run for e in registry["entries"]): fail("registry","run not approved")
    prefix="recovery-registry-"
    existing=sorted(int(k[len(prefix):]) for k in phase.cp.manifest["chunks"] if k.startswith(prefix))
    key=prefix+str(approved_revision)
    if existing and existing!=list(range(1,existing[-1]+1)): fail("registry","revision gap")
    if phase.exists(key):
        if not existing or approved_revision!=existing[-1] or phase.get(key)!=registry: fail("registry","revision mismatch")
        return key
    if approved_revision!=(existing[-1]+1 if existing else 1): fail("registry","revision sequence")
    if existing:
        old=phase.get(prefix+str(existing[-1]))
        if registry["previous_sha256"]!=digest(old) or registry["entries"][:len(old["entries"])]!=old["entries"]:
            fail("registry","not append-only")
    elif registry!=INITIAL: fail("registry","initial registry mismatch")
    phase.put(key,deepcopy(registry));phase.flush()
    return key

def load_registry(phase,*,approved_revision,approved_sha256,approval_id):
    key="recovery-registry-"+str(approved_revision)
    revisions=[int(k.split("-")[-1]) for k in phase.cp.manifest["chunks"] if k.startswith("recovery-registry-")]
    if not revisions or max(revisions)!=approved_revision: fail("registry","unapproved revision")
    registry=phase.get(key)
    check_registry(registry)
    if (registry["revision"],digest(registry),registry["approval_id"])!=(approved_revision,approved_sha256,approval_id):
        fail("registry","unapproved revision or hash")
    return deepcopy(registry)

def recover(registry,*,run_id,request_id,text,kind,ids,already_processed=False):
    check_registry(registry)
    if already_processed: fail("registry","double transformation")
    raw_hash=sha256(text.encode("utf-8"))
    matches=[e for e in registry["entries"] if (e["run_id"],e["request_id"],e["raw_response_sha256"],e["kind"])==(run_id,request_id,raw_hash,kind)]
    if len(matches)!=1: fail("registry","unapproved raw response")
    e=matches[0];t=e["transformation"]
    if t=="exact_suffix":
        if not text.endswith(SUFFIX) or text.count(SUFFIX)!=1: fail("registry","suffix mismatch")
        processed=text[:-len(SUFFIX)]
    elif t=="id_keyed_object":
        obj=strict_json(text,allow_fence=False)
        if not isinstance(obj,dict) or set(obj)!=set(ids) or any(not isinstance(v,dict) or set(v)!={"verdict","reason"} for v in obj.values()):
            fail("registry","map shape mismatch")
        processed=json_bytes({"decisions":[{"id":k,**v} for k,v in obj.items()]}).decode()
    else:
        obj,excluded=validate_response(text,kind,ids=ids,allow_extra_id=e["context_id"])
        if excluded!=[e["context_id"]]: fail("registry","context exclusion mismatch")
        processed=json_bytes(obj).decode()
    validate_response(processed,kind,ids=ids)
    history={**e,"registry_revision":registry["revision"],"registry_sha256":digest(registry),
        "processed_response_sha256":sha256(processed.encode()),"reason":"approved_"+t}
    return processed,history

def recover_for_phase(phase,request_id,text,kind,ids):
    """No automatic activation: explicit pinned registry supplied by MASTER."""
    registry=getattr(phase,"recovery_registry",None)
    if registry is None: fail("registry","no approved registry loaded")
    pin=getattr(phase,"recovery_registry_pin",None)
    if pin!=(registry["revision"],digest(registry),registry["approval_id"]):
        fail("registry","active registry differs from approved pin")
    if load_registry(phase,approved_revision=pin[0],approved_sha256=pin[1],approval_id=pin[2])!=registry:
        fail("registry","checkpoint registry mismatch")
    return recover(registry,run_id=phase.cp.manifest["run_id"],request_id=request_id,text=text,kind=kind,ids=ids)

def activate_registry(phase,*,approved_revision,approved_sha256,approval_id):
    phase.recovery_registry=load_registry(phase,approved_revision=approved_revision,
        approved_sha256=approved_sha256,approval_id=approval_id)
    phase.recovery_registry_pin=(approved_revision,approved_sha256,approval_id)
