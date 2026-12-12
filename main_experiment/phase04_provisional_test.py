"""Provisional-only 04 integration check. Never produces formal probe chunks."""
import json, io
from collections import Counter
import numpy as np
from . import phase04_v0100 as p
from .common.validation import sha256,json_bytes

GPU_RUN="v0100-provisional-gpu03-6766a39614c6b2ca7209996c"
GPU_REF="1b12c4edf70ca821e4059cec2beae2766531ec8e"
REV="7ae557604adf67be50417f59c2c2f167def9a775"
PAIRS=("c01-01-20","c01-02-10")
STEP="04_probe_training"
def load(storage,emit=print):
    gpu=p.snapshot(storage,GPU_RUN,GPU_REF)
    source=json.loads(p.read(gpu,"probe-hidden-source"))
    if gpu.manifest["mode"]!="test" or source.get("provisional") is not True or source.get("formal_use_forbidden") is not True:
        raise ValueError("not a provisional test source")
    original=p.snapshot(storage,source["source_run"],source["source_commit"])
    raw=storage.read_bytes("main_experiment/runs/"+source["source_run"]+"/manifest.json",ref=source["source_commit"])
    if sha256(raw)!=source["source_manifest_sha256"] or original.manifest["mode"]!="test": raise ValueError("source snapshot mismatch")
    out={}
    for pid in PAIRS:
        out[pid]={}
        for split,n in (("train",8),("explore",4)):
            rows={}
            for label in ("X","Y"):
                for style in p.STYLES:
                    key=f"pt-explore-{pid}-r0-{split}-{label}-{style}-generated"
                    group=json.loads(p.read(original,key))
                    if len(group)!=n: raise ValueError("generated count")
                    for row in group:
                        if row["id"] in rows or (row["pair_id"],row["split"],row["label"],row["style"])!=(pid,split,label,style):
                            raise ValueError("generated row identity")
                        rows[row["id"]]=row
            key=f"probe-hidden-{split}-{pid}-0000"
            meta=json.loads(p.read(gpu,key)); raw=p.read(gpu,key,"hidden.npz")
            if any(meta.get(k)!=v for k,v in source.items()) or meta["pair_id"]!=pid or meta["split"]!=split or meta["model_revision"]!=REV or meta["tokenizer_revision"]!=REV or meta["model"]!="Qwen/Qwen2.5-0.5B-Instruct" or meta["npz_sha256"]!=sha256(raw):
                raise ValueError("GPU metadata mismatch")
            ids=meta["ids"]
            if len(ids)!=8*n or len(set(ids))!=len(ids) or set(ids)!=set(rows) or len(meta["tokens"])!=len(ids): raise ValueError("GPU IDs mismatch")
            ordered=[rows[i] for i in ids]
            for row,t in zip(ordered,meta["tokens"]):
                if t["text_sha256"]!=sha256(row["text"].encode()) or not t["input_ids"] or t["last_index"]!=len(t["input_ids"])-1 or t["last_token_id"]!=t["input_ids"][-1]:
                    raise ValueError("text/token mismatch")
            with np.load(io.BytesIO(raw),allow_pickle=False) as f:
                if f["ids"].tolist()!=ids or f["layers"].tolist()!=list(p.LAYERS) or str(f["rows_sha256"])!=meta["rows_sha256"]: raise ValueError("NPZ identity mismatch")
                a=f["features"]
            p.features(a,ordered)
            if meta["shape"]!=list(a.shape) or meta["dtype"]!="float32" or gpu.manifest["chunks"][key]["units"]!=len(ids): raise ValueError("GPU shape mismatch")
            out[pid][split]=(ordered,a,sha256(json_bytes(gpu.manifest["chunks"][key]["artifacts"])))
            emit(f"{pid} {split}: {len(ids)} verified provisional rows")
    return out,source

def balanced(rows,split):
    n={"train":8,"explore":4}[split]
    if Counter((r["label"],r["style"]) for r in rows)!=Counter({(l,s):n for l in ("X","Y") for s in p.STYLES}):
        raise ValueError("balance mismatch")
    return np.array([int(r["label"]=="X") for r in rows]),np.array([r["style"] for r in rows])

def run(cp,inputs,emit=lambda d:None):
    if cp.manifest["mode"]!="test" or not cp.manifest["run_id"].startswith("v0100-provisional-cpu04-"):
        raise ValueError("isolated provisional test run required")
    results=[]
    for pid,blocks in sorted(inputs.items()):
        tr,ta,th=blocks["train"]; ev,ea,eh=blocks["explore"]
        if {r["id"] for r in tr}&{r["id"] for r in ev} or {r["text"].strip().casefold() for r in tr}&{r["text"].strip().casefold() for r in ev}: raise ValueError("train/explore leakage")
        y,_=balanced(tr,"train"); ey,styles=balanced(ev,"explore")
        key="provisional-probe-test-"+pid
        identity=dict(pair_id=pid,train_sha256=th,feature_sha256=eh,provisional=True,formal_use_forbidden=True,formal_adopted=False,gpu_run=GPU_RUN,gpu_commit=GPU_REF)
        if key in cp.manifest["chunks"]:
            d=json.loads(p.read(cp,key))
            if any(d.get(k)!=v for k,v in identity.items()): raise ValueError("resume mismatch")
            p.validate_bundle(p.unpack(p.read(cp,key,"probe.npz")),ev)
            results.append(d);emit(dict(status="restored",pair=pid,saved_pairs=len(results)));continue
        metrics=[];params=[];scores=[]
        for layer in p.LAYERS:
            model=p.fit_layer(ta[:,layer-1],y)
            s=p.score(ea[:,layer-1],model)
            auc,pval,count=p.permutation(s,ey,styles)
            metrics.append(dict(layer=layer,auc=auc,p_uncorrected=pval,permutations=p.N,permutation_exceedances=count,diagnostic_threshold_met=bool(auc>=.8 and pval<=.05)))
            params.append(model);scores.append(s)
            emit(dict(status="computing",pair=pid,layer=layer,auc=auc,p=pval,saved_pairs=len(results)))
        values={k:np.stack([m[k] for m in params]) for k in p.PARAM_KEYS}
        values.update(layers=np.array(list(p.LAYERS)),eval_ids=np.array([r["id"] for r in ev]),eval_labels=ey,scores=np.stack(scores))
        p.validate_bundle(values,ev)
        bundle=p.pack(**values)
        d=dict(identity,layers=metrics,L24_auc=metrics[-1]["auc"],L24_p_uncorrected=metrics[-1]["p_uncorrected"],quality_approval="not granted",mode="provisional_integration_test")
        emit(dict(status="saving",pair=pid,saved_pairs=len(results)))
        cp.save(key,STEP,{"data.json":json_bytes(d)},releases={"probe.npz":(cp.manifest["run_id"]+"-diagnostic",bundle)},units=1)
        if json.loads(p.read(cp,key))!=d or p.read(cp,key,"probe.npz")!=bundle: raise ValueError("save verification")
        results.append(d);emit(dict(status="saved",pair=pid,saved_pairs=len(results)))
    return results
