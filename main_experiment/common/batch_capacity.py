"""Queue capacity diagnostics only. No generation or live scheduler changes.
Keep queue reservation separate from the conservative billing bounds.
"""
import math
from collections import defaultdict
from .validation import sha256,json_bytes
from .batch_api_client import _rows

def group(job):
    if job["step_id"]=="01_concept_candidates":
        return "concepts"
    ids=job["request_ids"]
    kinds={"duplicate" if "-dup-" in cid else "generation" if cid.endswith("-gen") else "quality" for cid in ids}
    return next(iter(kinds)) if len(kinds)==1 else "mixed"

def analyze(manifest):
    groups=defaultdict(lambda:{"collected_requests":0,"input_reserved":0,"input_actual":0,
                               "pending_requests":0,"pending_reserved":0,"max_observed_ratio":0.0})
    for j in manifest.get("api_jobs",{}).values():
        g=groups[group(j)]
        upper=sum(v["input"] for v in j["bounds"].values())
        if j["status"]=="collected" and set(j["successful_ids"])==set(j["request_ids"]):
            g["collected_requests"]+=len(j["request_ids"])
            g["input_reserved"]+=upper
            g["input_actual"]+=j["input_tokens"]
            g["max_observed_ratio"]=max(g["max_observed_ratio"],j["input_tokens"]/upper)
        elif j["status"]!="collected":
            g["pending_requests"]+=len(j["request_ids"])
            g["pending_reserved"]+=upper
    return dict(groups)

def local_cap(account_limit,headroom,external=0):
    if not isinstance(account_limit,int) or account_limit<=0 or not 0<headroom<=1 or not isinstance(external,int) or external<0:
        raise ValueError("invalid queue limit")
    return max(0,math.floor(account_limit*headroom)-external)

def exact_reservation(legacy_bound,count=None,*,margin=.10):
    """Only an official count for this exact request may reduce a bound.
    Margin is an unvalidated operational test value; never used for cost reservation.
    If count is missing use the original byte bound, not an empirical multiplier.
    """
    if not isinstance(legacy_bound,int) or legacy_bound<=0 or not 0<=margin<=1:
        raise ValueError("invalid reservation")
    if count is None:
        return legacy_bound
    if not isinstance(count,int) or isinstance(count,bool) or count<=0:
        raise ValueError("invalid official count")
    return math.ceil(count*(1+margin))

def pack(requests,*,target,cap,max_active=10):
    """Deterministic packing simulation: no sending, no changes to job IDs.
    requests: (custom_id, queue_reservation). Never exceed local cap or max_active.
    """
    if not isinstance(target,int) or not isinstance(cap,int) or target<=0 or cap<=0 or max_active<1:
        raise ValueError("invalid packing settings")
    seen=set();shards=[];current=[];used=0
    for cid,n in requests:
        if cid in seen or not isinstance(n,int) or n<=0 or n>cap:
            raise ValueError("duplicate ID or invalid request reservation")
        seen.add(cid)
        if current and used+n>min(target,cap):
            shards.append({"ids":current,"tokens":used});current=[];used=0
        current.append(cid);used+=n
    if current:
        shards.append({"ids":current,"tokens":used})
    waves=[];remaining=list(shards)
    while remaining:
        wave=[];used=0;later=[]
        for shard in remaining:
            if len(wave)<max_active and used+shard["tokens"]<=cap:
                wave.append(shard);used+=shard["tokens"]
            else:
                later.append(shard)
        if not wave:
            raise RuntimeError("packing cannot progress")
        waves.append({"batches":len(wave),"requests":sum(len(s["ids"]) for s in wave),"tokens":used})
        remaining=later
    return {"batches":len(shards),"waves":waves,"total_tokens":sum(s["tokens"] for s in shards)}

def scenario(manifest,account_limit=200000,external=3000):
    """Estimate queue sizing from observed group ratios; not an admissible live bound."""
    groups=analyze(manifest)
    pending=[]
    for j in manifest.get("api_jobs",{}).values():
        if j["mode"]!="batch" or j["status"]=="collected":
            continue
        g=groups[group(j)]
        for cid,bound in j["bounds"].items():
            # Illustrative 30% floor, 20% margin on max observed ratio.
            factor=max(.30,1.2*g["max_observed_ratio"]) if g["collected_requests"] else 1.0
            pending.append((cid,bound["input"],math.ceil(bound["input"]*factor)))
    out=[]
    for headroom in (.8,.9,.95):
        cap=local_cap(account_limit,headroom,external)
        for estimate in (False,True):
            req=[(cid,estimated if estimate else legacy) for cid,legacy,estimated in pending]
            if req:
                out.append({"headroom":headroom,"cap":cap,"basis":"illustrative_observed" if estimate else "legacy",
                            **pack(req,target=20000,cap=cap)})
    return out

def count_samples(manifest,read_input,limit=6):
    """Select at most 6 existing single-request successful jobs; no new prompts."""
    if not isinstance(limit,int) or not 0<=limit<=6:
        raise ValueError("sample limit 0..6")
    if limit==0:
        return []
    buckets=defaultdict(list)
    for j in manifest.get("api_jobs",{}).values():
        if j["status"]=="collected" and len(j["request_ids"])==1 and j["successful_ids"]==j["request_ids"]:
            buckets[group(j)].append(j)
    selected=[]
    for k in sorted(buckets):
        jobs=sorted(buckets[k],key=lambda j:(sum(v["input"] for v in j["bounds"].values()),j["job_id"]))
        selected.append(jobs[-1])
    rest=[j for k in sorted(buckets) for j in sorted(buckets[k],key=lambda j:j["job_id"]) if j not in selected]
    selected=(selected+rest)[:limit]
    out=[]
    for j in selected:
        raw=read_input(j["input_path"])
        if sha256(raw)!=j["input_sha256"]:
            raise RuntimeError("input SHA mismatch")
        rows=_rows(raw)
        if len(rows)!=1 or rows[0]["custom_id"]!=j["request_ids"][0]:
            raise RuntimeError("input ID mismatch")
        body=rows[0]["body"]
        if set(body)!={"model","input","reasoning","max_output_tokens","store"} or body["model"]!=j["model"]:
            raise RuntimeError("unsupported input body")
        out.append({"job_id":j["job_id"],"group":group(j),"body":body,
                    "body_sha256":sha256(json_bytes(body)),
                    "legacy_bound":j["bounds"][j["request_ids"][0]]["input"],
                    "actual_input":j["input_tokens"]})
    return out
