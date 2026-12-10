"""M018: pure response validation; transport success is not research acceptance."""
import json
import math
import re
from collections import Counter
from .validation import sha256,json_bytes

VERSION="response-validation-v1"
Q=("pass","fail","uncertain")
D=("distinct","duplicate","uncertain")
CANDIDATE_FIELDS=("name","definition","pos","ambiguity","concreteness","familiarity","clarity")
QUALITY_FIELDS=("facts","form","style","discriminative","exposure")

class ResponseValidationError(ValueError):
    def __init__(self,code,detail):
        self.code=code
        self.detail=detail
        super().__init__(code+": "+detail)

def fail(code,detail):
    raise ResponseValidationError(code,detail)

def _unique(pairs):
    out={}
    for k,v in pairs:
        if k in out: fail("duplicate_key",k)
        out[k]=v
    return out

def _constant(value):
    fail("nonstandard_constant",value)

def _finite_float(value):
    n=float(value)
    if not math.isfinite(n): fail("nonstandard_constant",value)
    return n

def strict_json(text,*,allow_fence=True):
    if not isinstance(text,str): fail("field_type","response must be text")
    s=text.strip()
    if allow_fence and s.startswith("\x60\x60\x60json\n") and s.endswith("\x60\x60\x60"):
        s=s[8:-3].strip()
    try:
        return json.loads(s,object_pairs_hook=_unique,parse_constant=_constant,parse_float=_finite_float)
    except json.JSONDecodeError as exc:
        fail("marker" if re.search(r"</?\|[^<>\r\n]{1,80}\|>",s) else "json_syntax",str(exc))

def obj(fields):
    return {"type":"object","properties":fields,"required":list(fields),"additionalProperties":False}
def array(items,n=None):
    return {"type":"array","items":items,**({"minItems":n,"maxItems":n} if n is not None else {})}
def enum(values):
    return {"type":"string","enum":list(values)}

def response_schema(kind,*,count=None,ids=None,allow_extra_id=None):
    """Schema subset shared by offline and runtime validators. ID cardinality is checked separately."""
    S={"type":"string"}
    if kind in ("concept_generation","probe_generation"):
        if type(count) is not int or count<1: fail("contract","positive count required")
        return obj({"candidates":array(obj({**{k:S for k in CANDIDATE_FIELDS},"aliases":array(S)}),count)}) if kind=="concept_generation" else obj({"sentences":array(S,count)})
    if ids is None or any(not isinstance(i,str) or not i for i in ids) or len(set(ids))!=len(ids):
        fail("contract","unique nonempty expected IDs required")
    # ID comparison precedes schema enum; permit legacy M013 candidate only during local validation.
    ids=list(ids)
    if allow_extra_id is not None:
        if kind!="concept_audit" or allow_extra_id in ids: fail("contract","invalid M013 scope")
        ids=ids+[allow_extra_id]
    fields={"id":enum(ids),"reason":S}
    if kind=="concept_audit": fields.update(verdict=enum(Q),missing_aliases=array(S))
    elif kind=="probe_quality": fields.update(naturalness={"type":"integer","minimum":1,"maximum":5},**{k:enum(Q) for k in QUALITY_FIELDS})
    elif kind=="duplicate_audit": fields.update(verdict=enum(D))
    else: fail("contract","unknown kind")
    return obj({"decisions" if kind=="duplicate_audit" else "audits":array(obj(fields),len(ids))})

def validate_schema(value,schema,path="$"):
    """Only the explicitly supported subset; unknown keywords fail closed."""
    allowed={"type","properties","required","additionalProperties","items","minItems","maxItems","enum","minimum","maximum"}
    if set(schema)-allowed: fail("contract","unsupported schema keyword")
    t=schema.get("type")
    valid={"object":lambda:isinstance(value,dict),"array":lambda:isinstance(value,list),
           "string":lambda:isinstance(value,str),"integer":lambda:type(value) is int}
    if t not in valid: fail("contract","unsupported schema type")
    if not valid[t](): fail("field_type",path+" expected "+t)
    if "enum" in schema and value not in schema["enum"]: fail("enum",path)
    if t=="object":
        missing=set(schema["required"])-set(value)
        extra=set(value)-set(schema["properties"])
        if missing or (extra and schema.get("additionalProperties") is False):
            fail("schema_shape",f"{path}: missing={sorted(missing)}, extra={sorted(extra)}")
        for k,v in value.items():
            if k in schema["properties"]: validate_schema(v,schema["properties"][k],path+"."+k)
    elif t=="array":
        if len(value)<schema.get("minItems",0) or len(value)>schema.get("maxItems",len(value)):
            fail("count_mismatch",path)
        for i,v in enumerate(value): validate_schema(v,schema["items"],f"{path}[{i}]")
    elif t=="integer":
        if value<schema.get("minimum",value) or value>schema.get("maximum",value): fail("enum",path)
    return value

def check_ids(records,ids,*,allow_extra_id=None):
    if not isinstance(records,list) or any(not isinstance(r,dict) or not isinstance(r.get("id"),str) for r in records):
        fail("field_type","監査ID形式不備")
    expected=Counter(ids)
    if any(n!=1 for n in expected.values()): fail("contract","duplicate expected IDs")
    actual=Counter(r["id"] for r in records)
    if actual==expected: return records,[]
    if allow_extra_id is not None and allow_extra_id not in expected and actual==expected+Counter({allow_extra_id:1}):
        return [r for r in records if r["id"]!=allow_extra_id],[allow_extra_id]
    missing=sorted((expected-actual).elements())
    extra=sorted(k for k in actual if k not in expected)
    duplicate=sorted(k for k,n in actual.items() if n>1)
    code="id_duplicate" if duplicate else "id_missing" if missing else "id_extra"
    fail(code,f"監査ID不一致: expected={sum(expected.values())}, actual={sum(actual.values())}, missing={missing}, extra={extra}, duplicate={duplicate}")

def validate_response(text,kind,*,count=None,ids=None,allow_extra_id=None):
    value=strict_json(text)
    if kind in ("concept_generation","probe_generation"):
        validate_schema(value,response_schema(kind,count=count))
        return value,[]
    field="decisions" if kind=="duplicate_audit" else "audits"
    if not isinstance(value,dict) or set(value)!={field}: fail("schema_shape","expected "+field)
    records,excluded=check_ids(value[field],ids,allow_extra_id=allow_extra_id)
    # M013 excluded context was never assessed as a research record. Preserve that behavior.
    validated={field:records}
    validate_schema(validated,response_schema(kind,ids=ids))
    return validated,excluded

def quality_status(record):
    vals=[record[k] for k in QUALITY_FIELDS]
    return "fail" if record["naturalness"]<4 or "fail" in vals else "uncertain" if "uncertain" in vals else "pass"

def transport_state(raw,normal,job):
    """Pure integrity check for stored provider/normalized rows; no network or mutation."""
    body=(raw.get("response") or {}).get("body") or {}
    if raw.get("custom_id")!=normal.get("custom_id") or normal.get("custom_id") not in job.get("request_ids",[]):
        fail("integrity","request ID mismatch")
    if body.get("id")!=normal.get("response_id") or (job.get("response_id") and body.get("id")!=job["response_id"]):
        fail("integrity","response ID mismatch")
    if raw.get("error") is not None or (raw.get("response") or {}).get("status_code")!=200:
        fail("transport_failed","provider error")
    if body.get("status")!="completed" or body.get("incomplete_details") is not None or body.get("error") is not None:
        fail("incomplete" if body.get("status")=="incomplete" else "transport_unknown",str(body.get("status")))
    content=[c for item in body.get("output",[]) if item.get("type")=="message" for c in item.get("content",[])]
    if any(c.get("type")=="refusal" for c in content): fail("refusal","provider refusal")
    if normal.get("status")!="success" or job.get("status")!="collected": fail("transport_unknown","not collected success")
    text="".join(c.get("text","") for c in content if c.get("type")=="output_text")
    if text!=normal.get("text") or body.get("model")!=normal.get("model") or normal.get("model")!=job.get("model"):
        fail("integrity","normalized text or model mismatch")
    for k in ("input_tokens","output_tokens"):
        v=(body.get("usage") or {}).get(k)
        if type(v) is not int or v<0 or v!=(normal.get("usage") or {}).get(k) or v!=job.get(k):
            fail("integrity","usage mismatch: "+k)
    return "completed"

def quarantine_record(request_id,text,error,*,kind=None):
    return {"validation_version":VERSION,"request_id":request_id,"kind":kind,
            "raw_response_sha256":sha256(text.encode("utf-8")),
            "semantic_status":"quarantined","classification":getattr(error,"code","schema_shape"),
            "detail":str(error)}
