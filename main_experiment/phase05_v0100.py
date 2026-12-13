"""Phase 05: immutable ranked exploration and confirmation statistics."""
import math
from collections import Counter
from .common.validation import json_bytes, sha256
from .phase04_v0100 import read, snapshot

STEP = "05_concept_selection"
def get(cp,key):
    return __import__("json").loads(read(cp,key)) if key in cp.manifest["chunks"] else None

def digest(cp,key):
    return sha256(json_bytes(cp.manifest["chunks"][key]["artifacts"]))

def bh(values):
    if any(type(p) not in (float,int) or not math.isfinite(p) or not 0<=p<=1 for p in values):
        raise ValueError("invalid p")
    out=[0.0]*len(values)
    q=1.0
    for i,j in reversed(list(enumerate(sorted(range(len(values)),key=lambda j:values[j]),1))):
        q=min(q,values[j]*len(values)/i)
        out[j]=q
    return out

def metrics(data,pid,mode):
    if data["pair_id"]!=pid or data["mode"]!=mode or data["formal_adopted"] is not False:
        raise ValueError("04 identity")
    layers=data["layers"]
    if [r["layer"] for r in layers]!=list(range(1,25)):
        raise ValueError("layer order")
    for r in layers:
        bh([r["auc"],r["p_uncorrected"]])
        if r["permutations"]!=9999: raise ValueError("permutation count")
    last=layers[-1]
    if (data["L24_auc"],data["L24_p_uncorrected"])!=(last["auc"],last["p_uncorrected"]):
        raise ValueError("L24 mismatch")
    return layers

def plan(xs,ranks,decisions,probe_ready=(),limit=8,strict=False):
    """Return first unresolved Y per X; reserve X only after initial exhaustion."""
    if len({x["id"] for x in xs})!=len(xs): raise ValueError("duplicate X")
    active=[]; passed=[]; missing=[]; exhausted=[]; complete=True
    categories=sorted({x["category"] for x in xs})
    for cat in categories:
        count=0
        group=sorted((x for x in xs if x["category"]==cat),key=lambda x:(x["generation_rank"],x["id"]))
        initial=[x for x in group if x["generation_rank"]<=10]
        reserve=[x for x in group if 10<x["generation_rank"]<=20]
        if strict and [x["generation_rank"] for x in group]!=list(range(1,21)): raise ValueError("incomplete X ranks")
        if len(group)>20 or any(not 1<=x["generation_rank"]<=20 for x in group): raise ValueError("X limit")
        unresolved_initial=False
        pending=0
        for x in initial+reserve:
            if count+pending>=limit: break
            if x in reserve and unresolved_initial: break
            if x["excluded_reasons"]: continue
            xid=x["id"]
            if xid not in ranks:
                missing.append(xid);complete=False;pending+=1
                if x in initial: unresolved_initial=True
                continue
            record=ranks[xid]
            if record["x"]!=x: raise ValueError("fixed X mismatch")
            ys=sorted((y for y in record["y_candidates"] if y["exploration_allowed"] is True),key=lambda y:y["rank"])
            if strict and (len(record["y_candidates"])!=20 or any(y["exploration_allowed"]!=(y["eligible"] and y["rank"]<=5) for y in record["y_candidates"])): raise ValueError("incomplete Y rank")
            if len(ys)>5 or len({y["pair_id"] for y in ys})!=len(ys) or [y["rank"] for y in ys]!=list(range(1,len(ys)+1)):
                raise ValueError("Y rank limit")
            for y in ys:
                pid=y["pair_id"]
                d=decisions.get(pid)
                pair=dict(pair_id=pid,x=x,y=y)
                if d is None:
                    complete=False
                    if x in initial: unresolved_initial=True
                    active.append(dict(pair,stage="cue" if pid in probe_ready else "probe"))
                    pending+=1
                    break
                if d["pair_id"]!=pid or d["decision"] not in ("pass","fail"): raise ValueError("decision")
                if d["decision"]=="pass":
                    if d.get("probe_pass") is not True or d.get("cue_pass") is not True: raise ValueError("pass evidence")
                    passed.append(pair);count+=1;break
            else: exhausted.append(xid)
    return dict(active=active,passed=passed,missing_rank=missing,exhausted=exhausted,complete=complete)

def save(cp,key,data):
    cp.save(key,STEP,{"data.json":json_bytes(data)})
    if not cp.verify(key): raise RuntimeError("save verification")

def verify_origin(remote,origin,meta,source_run,mode):
    record=get(origin,"probe-cpu-source")
    source=record["source"]
    snap=meta["input_snapshot"]
    if record["mode"]!=mode or source["source_run"]!=source_run or record["gpu_run"]!=snap["gpu_run"] or any(source[k]!=snap[k] for k in ("source_commit","source_manifest_sha256")):
        raise ValueError("04 source metadata mismatch")
    gpu=snapshot(remote,snap["gpu_run"],snap["gpu_commit"])
    if gpu.manifest["mode"]!=origin.manifest["mode"] or get(gpu,"probe-hidden-source")!=source:
        raise ValueError("03 source mismatch")
    cp=snapshot(remote,source_run,source["source_commit"])
    raw=remote.read_bytes("main_experiment/runs/"+source_run+"/manifest.json",ref=source["source_commit"])
    if sha256(raw)!=source["source_manifest_sha256"] or cp.manifest["mode"]!=origin.manifest["mode"]:
        raise ValueError("02 source manifest mismatch")
    return cp

def external_probe(cp,origin,pid):
    if origin.manifest["mode"]!=cp.manifest["mode"]: raise ValueError("run mode mismatch")
    key="probe-explore-"+pid
    data=get(origin,key)
    layers=metrics(data,pid,"explore")
    passed=layers[-1]["auc"]>=.8 and layers[-1]["p_uncorrected"]<=.05
    if data["probe_pass"] is not passed: raise ValueError("probe pass mismatch")
    ref=dict(pair_id=pid,probe_run=origin.manifest["run_id"],probe_commit=origin.head,
             probe_key=key,probe_artifacts_sha256=digest(origin,key),probe_pass=passed)
    return ref

def validate_cue_slots(cue):
    # 07 must publish explicit actual band/type and human audit records.
    rows=cue["rows"]
    types={r["type"] for r in rows}
    if len(types)!=4: raise ValueError("cue types")
    expected={(b,t) for b in (1,2,3,4,5,"unrelated") for t in types}
    if {(r["band"],r["type"]) for r in rows}!=expected: raise ValueError("cue slot coverage")
    by_id={r["id"]:r for r in rows}
    audits=cue["human_audit"]
    covered=set()
    for a in audits:
        if a["id"] not in by_id or a["decision"]!="pass" or not a["reviewer"] or not a["reason"] or type(a["seed"])!=int or not a["timestamp"]:
            raise ValueError("cue audit evidence")
        covered.add(by_id[a["id"]]["band"])
    if covered!=set((1,2,3,4,5,"unrelated")): raise ValueError("cue audit coverage")

def finalize(entries,results):
    ids=[e["pair_id"] for e in entries]
    if not ids or len(set(ids))!=len(ids) or set(ids)!=set(results): raise ValueError("incomplete confirmation family")
    layers=[metrics(results[pid],pid,"confirm") for pid in ids]
    q24=bh([r[-1]["p_uncorrected"] for r in layers])
    qother=bh([v["p_uncorrected"] for r in layers for v in r[:-1]])
    count=Counter();out=[]
    for i,e in enumerate(entries):
        diagnostic=[]
        for j,r in enumerate(layers[i]):
            q=q24[i] if j==23 else qother[i*23+j]
            diagnostic.append(dict(r,q=q,pass_bh=r["auc"]>=.8 and q<=.05))
        cat=e["category"]
        passed=diagnostic[-1]["pass_bh"]
        selected=passed and count[cat]<5
        if selected: count[cat]+=1
        out.append(dict(pair_id=ids[i],category=cat,layers=diagnostic,selected=selected))
    return out

def run(cp,origins,*,remote_storage=None,cue_origin=None,freeze=False,confirm_origins=(),provisional=True,emit=print):
    """Only a new test run may use provisional mode. Source writer must be stopped."""
    remote_storage=remote_storage or cp.storage
    mode=cp.manifest["mode"]
    if mode not in ("main","test") or provisional!=(mode=="test"):
        raise ValueError("provisional/main separation")
    if "provisional" in cp.manifest["run_id"] and not provisional: raise ValueError("provisional source")
    xs=get(cp,"x-fixed")
    if not xs: raise ValueError("missing x-fixed")
    if not provisional and (len(xs)!=100 or len({x["category"] for x in xs})!=5):
        raise ValueError("incomplete fixed X scope")
    ranks={}
    for x in xs:
        rank=get(cp,"rank-"+x["id"])
        if rank is not None: ranks[x["id"]]=rank
    decisions={}
    ready=set()
    frozen=get(cp,"phase2-confirmation-freeze")
    if not frozen:
        for x in xs:
            for y in ranks.get(x["id"],{}).get("y_candidates",[]):
                pid=y["pair_id"]
                d=get(cp,"explore-decision-"+pid)
                if d:
                    for k in ("probe_chunk","cue_chunk"):
                        if d.get(k) and not cp.verify(d[k]): raise ValueError("decision evidence")
                    decisions[pid]=d
                ref=get(cp,"05-probe-"+pid)
                if ref and ref["probe_pass"] is True: ready.add(pid)
        while True:
            state=plan(xs,ranks,decisions,ready,strict=not provisional)
            changed=False
            for pair in state["active"]:
                pid=pair["pair_id"];key="05-probe-"+pid
                d=dict(pair_id=pid,decision="fail")
                if get(cp,"probe-rejected-explore-"+pid):
                    if not cp.verify("probe-rejected-explore-"+pid): raise ValueError("text rejection")
                    d.update(text_fail=True,reason="probe_text_rejected")
                else:
                    ref=get(cp,key)
                    if ref is None:
                        hits=[o for o in origins if "probe-explore-"+pid in o.manifest["chunks"]]
                        if not hits: continue
                        ref=external_probe(cp,hits[0],pid)
                        if any(external_probe(cp,o,pid)["probe_artifacts_sha256"]!=ref["probe_artifacts_sha256"] for o in hits[1:]):
                            raise ValueError("conflicting probe results")
                        approved=get(cp,"probe-approved-explore-"+pid)
                        if not approved or len(approved["rows"])!=96 or not cp.verify("probe-approved-explore-"+pid): raise ValueError("missing approved text")
                        meta=get(hits[0],ref["probe_key"])
                        if set(meta["train_ids"])!={r["id"] for r in approved["rows"] if r["split"]=="train"} or set(meta["eval_ids"])!={r["id"] for r in approved["rows"] if r["split"]=="explore"}: raise ValueError("04 text identity")
                        source_cp=verify_origin(remote_storage,hits[0],meta,cp.manifest["run_id"],"explore")
                        if get(source_cp,"probe-approved-explore-"+pid)!=approved: raise ValueError("explore source mismatch")
                        save(cp,key,ref)
                        if ref["probe_pass"]: ready.add(pid)
                        changed=True
                    if not cp.verify(key): raise ValueError("probe reference")
                    d.update(probe_chunk=key,probe_pass=ref["probe_pass"])
                    if not ref["probe_pass"]: d["reason"]="probe_threshold"
                    else:
                        # Proposed 07 contract: explicit terminal status, full rows and diagnostics.
                        if cue_origin is None: continue
                        if cue_origin.manifest["mode"]!=mode: raise ValueError("cue mode")
                        ck="cue-selection-"+pid
                        cue=get(cue_origin,ck)
                        if cue is None: continue
                        if cue["pair_id"]!=pid or cue["status"] not in ("pass","exhausted"): raise ValueError("cue contract")
                        passed=cue["status"]=="pass"
                        if passed:
                            rows=cue["rows"]
                            if len(rows)!=24 or len({r["id"] for r in rows})!=24 or not all(r["quality_status"]=="pass" for r in rows) or not (abs(cue["spearman"])<=.30 and cue["spread"]<=.05) or cue["human_audit_pass"] is not True:
                                raise ValueError("cue quality")
                            validate_cue_slots(cue)
                        elif cue.get("generation_exhausted") is not True: raise ValueError("cue not terminal")
                        local="05-cue-"+pid
                        save(cp,local,dict(cue,source_run=cue_origin.manifest["run_id"],source_commit=cue_origin.head,source_artifacts_sha256=digest(cue_origin,ck)))
                        d.update(cue_chunk=local,cue_pass=passed,decision="pass" if passed else "fail",reason="all_pass" if passed else "cue_exhausted")
                save(cp,"explore-decision-"+pid,d);decisions[pid]=d;changed=True
                emit(dict(status="saved",pair_id=pid,decision=d["decision"],head=cp.head))
            if not changed: break
        state=plan(xs,ranks,decisions,ready,strict=not provisional)
        handoff=[]
        for p in state["active"]:
            if p["stage"]!="cue": continue
            pid=p["pair_id"];key="05-probe-"+pid
            ref=get(cp,key)
            if not cp.verify(key) or ref["probe_pass"] is not True: raise ValueError("handoff probe evidence")
            handoff.append(dict(pair_id=pid,x=p["x"],y=p["y"],category=p["x"]["category"],stage="cue",
                probe_pass=True,probe_chunk=key,probe_chunk_sha256=digest(cp,key),
                explore_chunk="probe-approved-explore-"+pid,
                explore_chunk_sha256=digest(cp,"probe-approved-explore-"+pid),
                probe_origin=ref))
        payload=dict(protocol="0.100",source_run=cp.manifest["run_id"],provisional=provisional,targets=handoff,missing_rank=state["missing_rank"])
        save(cp,"05-cue-targets-"+sha256(json_bytes(payload))[:24],payload)
        state["cue_targets"]=handoff
        state["cue_targets_chunk"]="05-cue-targets-"+sha256(json_bytes(payload))[:24]
        emit(dict(status="waiting" if not state["complete"] else "ready",**state))
        if not freeze: return state
        if not state["complete"] or not state["passed"]: raise ValueError("exploration incomplete")
        entries=[]
        for pair in state["passed"]:
            pid=pair["pair_id"];d=decisions[pid]
            e=dict(pair_id=pid,x_id=pair["x"]["id"],category=pair["x"]["category"],explore_sha256=sha256(json_bytes(get(cp,"probe-approved-explore-"+pid))))
            for k in ("probe_chunk","cue_chunk"):
                e[k]=d[k];e[k+"_sha256"]=digest(cp,d[k])
            entries.append(e)
        frozen=dict(protocol="0.100",complete=True,pairs=entries,pairs_sha256=sha256(json_bytes(entries)),provisional=provisional)
        save(cp,"phase2-confirmation-freeze",frozen)
    if not confirm_origins: return frozen
    if frozen["pairs_sha256"]!=sha256(json_bytes(frozen["pairs"])) or frozen["provisional"]!=provisional: raise ValueError("freeze integrity")
    results={}
    for e in frozen["pairs"]:
        pid=e["pair_id"]
        ref=get(cp,e["probe_chunk"])
        origin=snapshot(remote_storage,ref["probe_run"],ref["probe_commit"])
        if digest(origin,ref["probe_key"])!=ref["probe_artifacts_sha256"]: raise ValueError("frozen origin mismatch")
        read(origin,ref["probe_key"],"probe.npz")
        for o in confirm_origins:
            if o.manifest["mode"]!=mode: raise ValueError("confirm mode")
            r=get(o,"probe-confirm-"+pid)
            if r is None: continue
            if r["frozen_probe_sha256"]!=ref["probe_artifacts_sha256"]: raise ValueError("frozen probe mismatch")
            approved=get(cp,"probe-approved-confirm-"+pid)
            if not approved or len(approved["rows"])!=64 or not cp.verify("probe-approved-confirm-"+pid): raise ValueError("confirm texts not approved")
            ids=[v["id"] for v in approved["rows"]]
            if len(set(ids))!=64 or set(r["eval_ids"])!=set(ids): raise ValueError("confirm IDs mismatch")
            source_cp=verify_origin(remote_storage,o,r,cp.manifest["run_id"],"confirm")
            if get(source_cp,"phase2-confirmation-freeze")!=frozen or get(source_cp,"probe-approved-confirm-"+pid)!=approved: raise ValueError("confirmation source freeze/text mismatch")
            if pid in results and results[pid]!=r: raise ValueError("conflicting confirmation")
            results[pid]=r
    if len(results)!=len(frozen["pairs"]):
        emit(dict(status="confirmation_wait",saved=len(results),total=len(frozen["pairs"])))
        return frozen
    rows=finalize(frozen["pairs"],results)
    out=dict(provisional=provisional,formal_adopted=not provisional,rows=rows,
             selected=[r["pair_id"] for r in rows if r["selected"]],target=25,shortfall=25-sum(r["selected"] for r in rows),freeze_sha256=frozen["pairs_sha256"])
    save(cp,"05-provisional-selection" if provisional else "05-formal-selection",out)
    return out
