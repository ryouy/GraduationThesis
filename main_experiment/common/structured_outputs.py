"""M018 structured output request metadata; provider body contains official fields only."""
from copy import deepcopy
from .response_validation import response_schema,validate_response,fail
from .validation import json_bytes,sha256

VERSION="v1"
KINDS=("concept_generation","concept_audit","probe_generation","probe_quality","duplicate_audit")
POLICY_KEY="structured-output-policy-v1"
POLICY={"enabled":True,"version":VERSION,"approval_id":"M018"}
def kind_for_id(cid):
    if cid.startswith(("xgen-","ygen-")): return "concept_generation"
    if cid.startswith(("xaudit-","yaudit-")): return "concept_audit"
    if cid.endswith("-gen"): return "probe_generation"
    if cid.endswith("-audit"): return "probe_quality"
    if "-dup-" in cid: return "duplicate_audit"
    fail("contract","unknown structured request ID")

def descriptor(kind,*,count=None,ids=None):
    schema=response_schema(kind,count=count,ids=ids)
    return {"name":kind+"_"+VERSION,"version":VERSION,"kind":kind,"count":count,
            "ids":list(ids) if ids is not None else None,"schema":schema,
            "sha256":sha256(json_bytes(schema))}

def checked_descriptor(meta):
    if not isinstance(meta,dict) or meta.get("kind") not in KINDS:
        fail("contract","invalid schema metadata")
    expected=descriptor(meta["kind"],count=meta.get("count"),ids=meta.get("ids"))
    if meta!=expected: fail("integrity","schema metadata/hash mismatch")
    return deepcopy(expected)

def from_prompt(cid,prompt):
    kind=kind_for_id(cid)
    from .response_audit import expected_from_request
    count,ids=expected_from_request(kind,prompt)
    return descriptor(kind,count=count,ids=ids)

def provider_text(meta):
    m=checked_descriptor(meta)
    return {"format":{"type":"json_schema","name":m["name"],"schema":m["schema"],"strict":True}}

def upper_bound(prompt,meta):
    # Conservative byte bound, not a provider billing guarantee.
    return len(prompt.encode("utf-8"))+len(json_bytes(provider_text(meta)))+512

def enable_new_run(phase,*,approval_id):
    """Explicit MASTER gate; no existing jobs or prior disabled decision may be changed."""
    if approval_id!="M018": fail("contract","structured outputs approval required")
    key=POLICY_KEY
    policy=POLICY.copy()
    old=phase.get(key)
    if old is not None:
        if old!=policy: fail("integrity","structured policy mismatch")
    else:
        if phase.api.jobs or any(k not in {"phase1-run-settings","transport-policy-0001"} for k in phase.cp.manifest["chunks"]):
            fail("contract","existing run cannot enable structured outputs")
        phase.put(key,policy);phase.flush()
    phase.structured_outputs=True

def check_policy(cp):
    """Read immutable checkpoint, not a mutable in-memory flag."""
    chunks=cp.manifest.get("chunks",{})
    if POLICY_KEY not in chunks: return False
    cp.verify(POLICY_KEY)
    refs=[a for a in chunks[POLICY_KEY]["artifacts"] if a["path"].endswith("/data.json")]
    if len(refs)!=1: fail("integrity","structured policy artifact mismatch")
    raw=cp.storage.read_bytes(refs[0]["path"],ref=cp.head)
    if raw!=json_bytes(POLICY) or sha256(raw)!=refs[0]["sha256"]:
        fail("integrity","structured policy mismatch")
    return True

def validate_intent(meta,body):
    if body.get("text")!=provider_text(meta): fail("integrity","saved intent schema mismatch")

def validate_structured_text(text,meta):
    m=checked_descriptor(meta)
    return validate_response(text,m["kind"],count=m["count"],ids=m["ids"])
