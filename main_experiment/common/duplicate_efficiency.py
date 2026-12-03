"""Independent audit-packing trial. Existing Phase 1 decision rules are untouched."""
import json
import random
from collections import Counter
from .phase1_probe_texts import duplicate_prompt,duplicate_results
from .validation import json_bytes,sha256

SIZES=(12,24,48)
SEED=42
SAMPLE_GROUPS=8
RULE=("Judge whether each pair of English sentences expresses substantively the same information, fact, function, context or explanation merely rephrased. "
      "General knowledge about a shared topic alone is not duplication. Return JSON object decisions, exactly one per id with id, verdict (duplicate/distinct/uncertain), reason. "
      "No extra prose. ")
VERDICTS=("duplicate","distinct","uncertain")

def compact_prompt(edges):
    texts={};aliases={};original={};pairs=[];seen=set()
    for e in edges:
        if e["id"] in seen: raise ValueError("duplicate edge ID")
        seen.add(e["id"])
        names=[]
        for idkey,textkey in (("earlier","a"),("later","b")):
            sid,tx=e[idkey],e[textkey]
            if sid in original and original[sid]!=tx:
                raise ValueError("sentence ID maps to different texts")
            if sid not in aliases:
                key=f"s{len(aliases):03d}"
                aliases[sid]=key;texts[key]=tx;original[sid]=tx
            names.append(aliases[sid])
        pairs.append([e["id"],*names])
    return RULE+" Resolve each [id,a,b] through the sentence dictionary; judge each pair independently. "+json.dumps(
        {"sentences":texts,"pairs":pairs},ensure_ascii=False,separators=(",",":"))

def groups(edges,n):
    return [edges[i:i+n] for i in range(0,len(edges),n)]

def profile(edges):
    rows=[]
    for n in SIZES:
        for label,fn in (("original",duplicate_prompt),("compact",compact_prompt)):
            chunks=groups(edges,n)
            rows.append({"format":label,"group_size":n,"requests":len(chunks),
                         "input_byte_bound":sum(len(fn(g).encode())+256 for g in chunks),
                         "edge_count":sum(len(g) for g in chunks)})
    return rows

def make_plan(edges):
    """Choose original complete 12-edge groups, before seeing their decisions."""
    if len({e["id"] for e in edges})!=len(edges):
        raise ValueError("edge IDs not unique")
    original=groups(edges,12)
    valid=[i for i,g in enumerate(original) if len(g)==12]
    if len(valid)<SAMPLE_GROUPS:
        raise ValueError("at least 96 comparisons required")
    selected=sorted(random.Random(SEED).sample(valid,SAMPLE_GROUPS))
    sample=[e for i in selected for e in original[i]]
    requests=[]
    for n in SIZES:
        for i,g in enumerate(groups(sample,n)):
            requests.append({"id":f"compact-{n}-{i:03d}","group_size":n,
                             "edge_ids":[e["id"] for e in g],
                             "prompt":compact_prompt(g),"max_output":4000*n//12})
    return {"schema":1,"seed":SEED,"source_edges_sha256":sha256(json_bytes(edges)),
            "selected_original_groups":selected,"sample":sample,"requests":requests,
            "full_profile":profile(edges)}

def validate_decisions(decisions,edges):
    if set(decisions)!={e["id"] for e in edges}:
        raise ValueError("missing or unknown decisions")
    for k,v in decisions.items():
        if v.get("id")!=k or v.get("verdict") not in VERDICTS or not isinstance(v.get("reason"),str):
            raise ValueError("invalid decision")

def evaluate(plan,baseline,variants):
    """Agreement is diagnostic, not ground truth. Disagreements require blind human review."""
    edges=plan["sample"]
    validate_decisions(baseline,edges)
    if set(variants)!=set(SIZES): raise ValueError("missing variant")
    for d in variants.values():validate_decisions(d,edges)
    report=[]
    for n in SIZES:
        d=variants[n]
        matrix={a:{b:0 for b in VERDICTS} for a in VERDICTS}
        for k,v in baseline.items():matrix[v["verdict"]][d[k]["verdict"]]+=1
        matches=sum(matrix[v][v] for v in VERDICTS)
        lost=sum(matrix[a]["distinct"] for a in ("duplicate","uncertain"))
        report.append({"size":n,"n":len(edges),"agreement":matches/len(edges),
                       "baseline_duplicate_or_uncertain_to_distinct":lost,"confusion":matrix,
                       "provisional_screen":matches/len(edges)>=.95 and lost==0})
    review=[{"edge_id":e["id"],"a":e["a"],"b":e["b"],"verdict":"","reason":"","reviewer":""}
            for e in edges if len({baseline[e["id"]]["verdict"],*(d[e["id"]]["verdict"] for d in variants.values())})>1]
    # Also audit 12 randomly chosen agreements, to detect shared errors.
    agree=[e for e in edges if e["id"] not in {r["edge_id"] for r in review}]
    for e in random.Random(SEED+1).sample(agree,min(12,len(agree))):
        review.append({"edge_id":e["id"],"a":e["a"],"b":e["b"],"verdict":"","reason":"","reviewer":""})
    random.Random(SEED+2).shuffle(review)
    return {"variants":report,"human_review":review,"adopted":False}

def decode_trial(plan,responses):
    if set(responses)!={r["id"] for r in plan["requests"]}:
        raise ValueError("trial results incomplete")
    edges={e["id"]:e for e in plan["sample"]}
    out={n:{} for n in SIZES}
    for r in plan["requests"]:
        g=[edges[i] for i in r["edge_ids"]]
        d=duplicate_results(responses[r["id"]],g)
        if set(out[r["group_size"]])&set(d):raise ValueError("duplicate comparison")
        out[r["group_size"]].update(d)
    return out
