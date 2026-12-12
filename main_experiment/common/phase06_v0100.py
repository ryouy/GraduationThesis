"""06 candidate generation, using Phase1 runtime; no independent API ledger."""
import re
from collections import Counter
from difflib import SequenceMatcher
from .phase1_concepts import norm
from .phase1_probe_texts import STYLES, forbidden_forms
from .phase1_runtime import csv_bytes
from .response_validation import validate_response
from .validation import json_bytes, sha256

STEP = "06_cue_generation"
SCHEMA = "cue06-fixture-v1"
BANDS = (1, 2, 3, 4, 5)

def check_pair(pair, *, fixture=False):
    if pair.get("probe_pass") is not True or pair.get("selected") is not True:
        raise ValueError("04/05 gate")
    if pair.get("human_approved") is not True or pair.get("fixture") is not fixture:
        raise ValueError("unapproved or incompatible source")
    if not re.fullmatch(r"c\d{2}-\d{2}-\d{2}", pair["pair_id"]):
        raise ValueError("pair ID")
    for c in (pair["x"], pair["y"]):
        if not all(isinstance(c.get(k), str) and c[k].strip() for k in ("id","name","definition")):
            raise ValueError("concept metadata")
        if not isinstance(c.get("aliases"), list) or any(not isinstance(a,str) for a in c["aliases"]):
            raise ValueError("aliases")
    if pair["x"]["id"] == pair["y"]["id"]:
        raise ValueError("identical concepts")

def plan(pair, round_no=0, diagnosis=None, *, fixture=False):
    check_pair(pair, fixture=fixture)
    if type(round_no) is not int or round_no not in (0,1,2):
        raise ValueError("round limit")
    if round_no == 0:
        if diagnosis is not None:
            raise ValueError("initial diagnosis")
        groups = [dict(kind="related",band=b,style=s,count=6) for b in BANDS for s in STYLES]
        groups += [dict(kind="unrelated",band=None,style=s,count=5) for s in STYLES]
    else:
        if not diagnosis or diagnosis.get("pair_id") != pair["pair_id"] or diagnosis.get("round") != round_no or diagnosis.get("complete") is not False:
            raise ValueError("07 diagnosis required; stop if complete")
        groups = diagnosis["groups"]
        if not groups or any(type(g.get("count")) is not int or g["count"] < 1 for g in groups) or sum(g["count"] for g in groups)>40:
            raise ValueError("additional limit")
    out=[]
    for i,g in enumerate(groups,1):
        if g["style"] not in STYLES or not ((g["kind"]=="related" and type(g["band"]) is int and g["band"] in BANDS) or (g["kind"]=="unrelated" and g["band"] is None)):
            raise ValueError("invalid group")
        if round_no and g.get("reason") not in ("missing_band","missing_style","dy_distribution","quality_shortage"):
            raise ValueError("missing diagnosis reason")
        key=f"cue-{pair['pair_id']}-r{round_no}-g{i:02d}"
        out.append({**g,"round":round_no,"key":key,"ids":[f"{key}-{j:02d}" for j in range(1,g["count"]+1)]})
    return out

def prompt(pair,g):
    relation=(f"Related to X; intended association strength {g['band']} of 5 (1 strongest, 5 weakest). Avoid Y-specific associations." if g["kind"]=="related" else "Unrelated to both X and Y.")
    return (f"Create exactly {g['count']} independent natural English sentences of 8–20 words. "
            f"X: {pair['x']['definition']}; Y: {pair['y']['definition']}. {relation} "
            f"Style: {g['style']}: {STYLES[g['style']]} "
            "Avoid questions, instructions, direct answers, false claims, filler, and repeated facts. "
            f"Never mention either name, obvious alias or inflection: {forbidden_forms(pair)}. "
            f"Additional diagnostic guidance: {g.get('guidance','none')}. "
            "Return only a JSON object with a sentences array of strings in the requested order.")

def machine(text,pair,prior):
    if not 8 <= len(text.split()) <= 20: return "word_count", []
    if not re.fullmatch(r"[A-Za-z][^\r\n!?]*\.",text.strip()) or "." in text.strip()[:-1]:
        return "sentence_format", []
    n=norm(text)
    if any(" "+f+" " in " "+n+" " for f in forbidden_forms(pair)):
        return "name_or_alias_exposure", []
    if any(norm(r["text"])==n for r in prior):
        return "exact_duplicate", []
    near=[r["id"] for r in prior if SequenceMatcher(None,n,norm(r["text"]),autojunk=False).ratio()>=.80]
    return None,near

def consume(pair,g,text,prior,*,request_id):
    if request_id != g["key"]+"-gen": raise ValueError("request ID mismatch")
    sentences=validate_response(text,"probe_generation",count=g["count"])[0]["sentences"]
    rows=[]
    for cid,s in zip(g["ids"],sentences):
        reason,near=machine(s,pair,prior+rows)
        rows.append(dict(id=cid,pair_id=pair["pair_id"],concept_id=pair["x"]["id"],
            x=pair["x"],y=pair["y"],category=pair["category"],kind=g["kind"],
            intended_band=g["band"],style=g["style"],round=g["round"],text=s,
            request_id=request_id,machine_status="fail" if reason else "pass",
            exclusion_reason=reason,surface_review_ids=near,quality_status="pending",
            fixture=pair["fixture"]))
    return rows

def tick(p,pairs,diagnoses=(),*,fixture=False,submit=False):
    """Call only with a pre-opened shared Phase1 session under its single-writer guard."""
    if not fixture:
        raise RuntimeError("05/07 physical contract and MASTER execution approval pending")
    if submit:
        raise RuntimeError("fixture cannot submit paid requests")
    if p.step != STEP: raise ValueError("wrong step")
    if len({a["pair_id"] for a in pairs}) != len(pairs): raise ValueError("duplicate pair")
    if len({(d["pair_id"],d["round"]) for d in diagnoses})!=len(diagnoses): raise ValueError("duplicate diagnosis")
    for pair in pairs: check_pair(pair,fixture=fixture)
    p.start()
    counts={}
    for pair in pairs:
        pid=pair["pair_id"]; prior=[]; target=0; done=0
        ds={d["round"]:d for d in diagnoses if d["pair_id"]==pid}
        if set(ds)-{1,2} or (2 in ds and 1 not in ds): raise ValueError("round sequence")
        for rnd in range(3):
            if rnd and rnd not in ds: break
            if rnd and ds[rnd].get("complete") is True: break
            groups=plan(pair,rnd,ds.get(rnd),fixture=fixture)
            target+=sum(g["count"] for g in groups)
            complete=True
            for g in groups:
                key=g["key"]; rid=key+"-gen"; pr=prompt(pair,g)
                if p.exists(key):
                    record=p.get(key)
                    if record["group"]!=g or record["pair_sha256"]!=sha256(json_bytes(pair)) or record["prompt"]!=pr:
                        raise ValueError("checkpoint identity mismatch")
                    rows=record["rows"]
                    if [r["id"] for r in rows]!=g["ids"]: raise ValueError("checkpoint IDs")
                    prior.extend(rows); done+=len(rows); continue
                raw=p.result(rid,pr,max_output=4000)
                if raw is None:
                    complete=False; continue
                try:
                    rows=consume(pair,g,raw,prior,request_id=rid)
                except (ValueError,TypeError,KeyError) as exc:
                    p.quarantine(rid,raw,exc,kind="probe_generation"); raise
                record=dict(schema=SCHEMA,group=g,pair_sha256=sha256(json_bytes(pair)),
                            prompt=pr,rows=rows,raw_text_sha256=sha256(raw.encode()),
                            request_id=rid,model_settings={"reasoning_effort":"medium","temperature":"omitted"},
                            api_job_ids=p.index.get(rid,[]))
                p.put(key,record,extra={"raw_response.txt":raw.encode(),"candidates.csv":csv_bytes(rows)},units=len(rows))
                p.flush()
                prior.extend(rows);done+=len(rows)
            if not complete: break
        counts[pid]={"category":pair["category"],"generated":done,"target":target,
                     "related":sum(r["kind"]=="related" for r in prior),
                     "unrelated":sum(r["kind"]=="unrelated" for r in prior),
                     "rounds":dict(Counter(str(r["round"]) for r in prior)),
                     "groups":dict(Counter(f"{r['kind']}/{r['intended_band']}/{r['style']}" for r in prior)),
                     "machine_pass":sum(r["machine_status"]=="pass" for r in prior)}
    progress={"status":"paused","target":sum(v["target"] for v in counts.values()),
              "counts":{"generated":sum(v["generated"] for v in counts.values()),"pair_counts":counts},
              "message":"fixture only; 07 quality audit not performed"}
    p.flush(progress)
    return {"progress":progress,"api":p.dispatch(submit=False)}

def fixture_pair():
    return {"pair_id":"c01-01-01","category":"fixture","probe_pass":True,"selected":True,
            "human_approved":True,"fixture":True,
            "x":{"id":"c01-01","name":"piano","definition":"A keyboard instrument with strings.","aliases":["pianoforte"]},
            "y":{"id":"c01-01-01","name":"violin","definition":"A bowed string instrument.","aliases":["fiddle"]}}
