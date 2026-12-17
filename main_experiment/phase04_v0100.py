"""04 v0.100: CPU-only frozen linear probes, immutable layer checkpoints."""
import io
import json
import time
import warnings
from collections import Counter
from types import SimpleNamespace
import numpy as np
from scipy.stats import rankdata
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.exceptions import ConvergenceWarning
from sklearn.metrics import roc_auc_score
from .common.validation import sha256, json_bytes, safe_id

STEP = "04_probe_training"
N = 9999
LAYERS = range(1,25)
STYLES = ("structure","action","situation","function")

def pack(**kw):
    f=io.BytesIO()
    np.savez_compressed(f,**kw)
    return f.getvalue()

def unpack(raw):
    with np.load(io.BytesIO(raw),allow_pickle=False) as f:
        return {k:f[k] for k in f.files}

def labels(rows,split):
    n={"train":8,"explore":4,"confirm":8}[split]
    if Counter((r["label"],r["style"]) for r in rows)!=Counter({(l,s):n for l in ("X","Y") for s in STYLES}):
        raise ValueError("label/style balance")
    if any(r["split"]!=split or r["quality_status"]!="pass" for r in rows) or len({r["id"] for r in rows})!=len(rows):
        raise ValueError("split/approval/ID mismatch")
    return np.array([int(r["label"]=="X") for r in rows]),np.array([r["style"] for r in rows])

def features(a,rows):
    if a.shape!=(len(rows),24,896) or a.dtype!=np.float32 or not np.isfinite(a).all():
        raise ValueError("feature shape/dtype/finite")
    return a

def fit_layer(a,y):
    scaler=StandardScaler().fit(a.astype(np.float64))
    with warnings.catch_warnings():
        warnings.simplefilter("error",ConvergenceWarning)
        clf=LogisticRegression(C=.1,solver="liblinear",random_state=42,max_iter=2000).fit(scaler.transform(a.astype(np.float64)),y)
    if clf.classes_.tolist()!=[0,1]: raise ValueError("class direction")
    return dict(mean=scaler.mean_,scale=scaler.scale_,variance=scaler.var_,coef=clf.coef_[0],intercept=clf.intercept_[0],classes=clf.classes_,n_iter=clf.n_iter_[0])

def score(a,p):
    return ((a.astype(np.float64)-p["mean"])/p["scale"])@p["coef"]+p["intercept"]

def permutation(scores,y,styles,emit=lambda n:None):
    """Uniform independent within-style label assignments, average-rank ties."""
    scores=np.asarray(scores,dtype=np.float64)
    if scores.ndim!=1 or not np.isfinite(scores).all(): raise ValueError("invalid scores")
    ranks=rankdata(scores,method="average")
    # Doubled ranks are exact integers, including ties.
    ranks=np.rint(2*ranks).astype(np.int64)
    observed=int(ranks[y==1].sum())
    k=int(y.sum()); m=len(y)-k
    groups=[np.flatnonzero(styles==s) for s in STYLES]
    if sum(map(len,groups))!=len(y) or any(len(g)==0 or len(g)%2 or y[g].sum()!=len(g)//2 for g in groups):
        raise ValueError("unbalanced permutation")
    rng=np.random.default_rng(42)
    exceed=0
    for start in range(0,N,512):
        b=min(512,N-start)
        sums=np.zeros(b,dtype=np.int64)
        for g in groups:
            chosen=np.argsort(rng.random((b,len(g))),axis=1)[:,:len(g)//2]
            sums+=ranks[g][chosen].sum(axis=1)
        exceed+=int(np.count_nonzero(sums>=observed))
        emit(start+b)
    auc=(observed-k*(k+1))/(2*k*m)
    return float(auc), (1+exceed)/(N+1),exceed

def evaluate(a,rows,p,split,emit=lambda n:None):
    y,styles=labels(rows,split)
    s=score(a,p)
    auc,pval,count=permutation(s,y,styles,emit)
    if abs(auc-roc_auc_score(y,s))>1e-12: raise ValueError("AUC mismatch")
    result=dict(auc=auc,p_uncorrected=pval,permutation_exceedances=count,permutations=N,
                threshold_pass=bool(auc>=.8 and pval<=.05))
    if split=="confirm":
        mu=float(s.mean()); sigma=float(s.std(ddof=0))
        result.update(mu=mu if np.isfinite(mu) else None,sigma=sigma if np.isfinite(sigma) else None,
                      standardization_valid=bool(np.isfinite(mu) and np.isfinite(sigma) and sigma>0),
                      sigma_warning="very small positive sigma" if 0<sigma<1e-8 else None,
                      missing_reason=None if np.isfinite(mu) and np.isfinite(sigma) and sigma>0 else "nonfinite or zero sigma")
    return result,dict(ids=np.array([r["id"] for r in rows]),labels=y,scores=s)

def read(cp,key,name="data.json"):
    rec=cp.manifest["chunks"][key]
    hits=[a for a in rec["artifacts"] if a.get("path","").endswith("/"+name) or a.get("name","").endswith("-"+name) or a.get("member","").endswith("/"+name)]
    if len(hits)!=1: raise ValueError("artifact not unique")
    a=hits[0]
    raw=cp.storage.read_bytes(a["path"],ref=cp.head) if a["kind"]=="git" else (cp.storage.download_artifact(a) if hasattr(cp.storage,"download_artifact") else cp.storage.download_asset(a["asset_id"]))
    if len(raw)!=a["bytes"] or sha256(raw)!=a["sha256"]: raise ValueError("artifact integrity")
    return raw

def snapshot(storage,run,ref):
    import re
    if not run.startswith("v0100-") or not re.fullmatch("[a-f0-9]{40}",ref): raise ValueError("fixed v0100 snapshot required")
    raw=storage.read_bytes("main_experiment/runs/"+safe_id(run)+"/manifest.json",ref=ref)
    manifest=json.loads(raw)
    if manifest.get("run_id")!=run or manifest.get("protocol")!="0.100" or manifest.get("contract_version")!="phase1-v0.1": raise ValueError("manifest mismatch")
    return SimpleNamespace(storage=storage,head=ref,manifest=manifest)

def load_inputs(storage,gpu_run,gpu_ref,mode,p03,*,report=lambda d:None):
    gpu=snapshot(storage,gpu_run,gpu_ref)
    source=json.loads(read(gpu,"probe-hidden-source"))
    groups,digest=p03.load_source(storage,source["source_run"],source["source_commit"],mode)
    if digest!=source["source_manifest_sha256"]: raise ValueError("02 snapshot hash")
    out={}
    # Source snapshot is fixed; only complete pairs enter computation.
    available={k for k in gpu.manifest["chunks"]}
    required={"train","explore"} if mode=="explore" else {"confirm"}
    all_pairs={pid for pid,_,_ in groups}
    ready={pid for pid in all_pairs if all(f"probe-hidden-{split}-{pid}-0000" in available for split in required)}
    report(dict(source_pairs=len(all_pairs),ready_pairs=len(ready),waiting_pairs=len(all_pairs-ready)))
    for pid,split,rows in groups:
        if pid not in ready: continue
        key=f"probe-hidden-{split}-{pid}-0000"
        if key not in gpu.manifest["chunks"]: continue
        rec=gpu.manifest["chunks"][key]
        meta=json.loads(read(gpu,key))
        if rec["step_id"]!=p03.STEP or rec["units"]!=len(rows) or any(meta.get(k)!=v for k,v in source.items()) or meta.get("pair_id")!=pid or meta.get("split")!=split or meta.get("shape")!=[len(rows),24,896] or meta.get("dtype")!="float32":
            raise ValueError("03 provenance mismatch")
        labels(rows,split)
        out.setdefault(pid,{})[split]=(rows,p03.read_features(gpu,key,rows),sha256(json_bytes(rec["artifacts"])))
    required={"train","explore"} if mode=="explore" else {"confirm"}
    out={pid:v for pid,v in out.items() if set(v)==required}
    if not out: raise RuntimeError("03: no complete pair in snapshot")
    return out,source

def load_frozen(storage,source,inputs):
    """Resolve only immutable references from 05's frozen source manifest."""
    prior=snapshot(storage,source["source_run"],source["source_commit"])
    freeze=json.loads(read(prior,"phase2-confirmation-freeze"))
    entries=freeze.get("pairs")
    if prior.manifest.get("mode")=="main" and (freeze.get("provisional") is not False or freeze.get("synthetic_test_only")):
        raise ValueError("formal 05 freeze required; provisional or synthetic freeze rejected")
    if freeze.get("protocol")!="0.100" or freeze.get("complete") is not True or not entries or freeze.get("pairs_sha256")!=sha256(json_bytes(entries)):
        raise ValueError("05 freeze missing or invalid")
    if len({e["pair_id"] for e in entries})!=len(entries): raise ValueError("duplicate frozen pair")
    out={}
    for e in entries:
        pid=e["pair_id"]
        if pid not in inputs: continue
        key=e["probe_chunk"]
        rec=prior.manifest["chunks"][key]
        if e["probe_chunk_sha256"]!=sha256(json_bytes(rec["artifacts"])):
            raise ValueError("05 frozen probe reference mismatch")
        # The 05 source manifest may reference a copied aggregate with explicit external immutable origin.
        data=json.loads(read(prior,key))
        if any(k in data for k in ("probe_run","probe_commit","probe_artifacts_sha256")):
            if not all(k in data for k in ("probe_run","probe_commit","probe_artifacts_sha256")):
                raise ValueError("incomplete external freeze reference")
            origin=snapshot(storage,data["probe_run"],data["probe_commit"])
            key=data.get("probe_key","probe-explore-"+pid)
            if origin.manifest.get("mode")!=prior.manifest.get("mode"): raise ValueError("frozen run mode mismatch")
            if data.get("probe_artifacts_sha256")!=sha256(json_bytes(origin.manifest["chunks"][key]["artifacts"])):
                raise ValueError("external frozen probe mismatch")
            out[pid]=(origin,key)
        else:
            out[pid]=(prior,key)
    if set(out)!=set(inputs): raise ValueError("confirmation pair outside freeze")
    return out

PARAM_KEYS=("mean","scale","variance","coef","intercept","classes","n_iter")

def validate_bundle(bundle,rows=None):
    """Check a frozen or restored pair without fitting any parameters."""
    n=len(bundle["eval_ids"])
    shapes={"mean":(24,896),"scale":(24,896),"variance":(24,896),"coef":(24,896),
            "intercept":(24,),"classes":(24,2),"n_iter":(24,),"scores":(24,n),
            "eval_ids":(n,),"eval_labels":(n,),"layers":(24,)}
    if any(bundle[k].shape!=shape for k,shape in shapes.items()):
        raise ValueError("pair bundle shape")
    if bundle["layers"].tolist()!=list(LAYERS) or not np.all(bundle["classes"]==[0,1]):
        raise ValueError("pair bundle layer/class order")
    if any(not np.isfinite(bundle[k]).all() for k in PARAM_KEYS+("scores",)) or np.any(bundle["scale"]<=0) or np.any(bundle["variance"]<0):
        raise ValueError("pair bundle parameters")
    if bundle["eval_ids"].dtype.kind!="U" or len(set(bundle["eval_ids"].tolist()))!=n or set(bundle["eval_labels"].tolist())!={0,1}:
        raise ValueError("pair bundle eval IDs/labels")
    if rows is not None and (bundle["eval_ids"].tolist()!=[r["id"] for r in rows] or bundle["eval_labels"].tolist()!=[int(r["label"]=="X") for r in rows]):
        raise ValueError("pair bundle eval rows")
    return bundle

def run(cp,inputs,mode,emit=lambda d:None,*,frozen=None,input_snapshot=None):
    if mode not in ("explore","confirm"): raise ValueError("mode")
    if mode=="confirm" and frozen is None: raise RuntimeError("05 freeze required")
    if not inputs: raise ValueError("no complete input pair")
    total=len(inputs)*24; done=0; new=0; passed=0; begin=time.monotonic(); last_save=None
    def show(status,**extra):
        elapsed=time.monotonic()-begin
        speed=new/elapsed if new and elapsed else None
        emit(dict(status=status,saved=done,total=total,passed=passed,elapsed=elapsed,speed=speed,
                  eta=(total-done)/speed if speed and status not in ("error","stopped") else None,
                  last_save=last_save,updated=time.strftime("%H:%M:%S"),**extra))
    summaries=[]; prepared=[]
    # Existing per-pair checkpoint keys are unchanged. Commit up to sixteen
    # independent pair outputs at once, reducing Git commit calls by ~16x.
    pending_pairs=[]
    SAVE_EVERY_PAIRS=16
    def flush_pairs():
        nonlocal done, new, passed, last_save
        if not pending_pairs:
            return
        show("saving / syncing pairs",pending_pairs=len(pending_pairs))
        cp.save_batch([{"chunk_id":key,"step_id":STEP,
                        "artifacts":{"data.json":json_bytes(result),
                                     "layer_metrics.csv":csv_raw},
                        "releases":{"probe.npz":(cp.manifest["run_id"]+"-probe-models",bundle)},
                        "units":1}
                       for pid,key,result,csv_raw,bundle in pending_pairs])
        for pid,key,result,csv_raw,bundle in pending_pairs:
            if (json.loads(read(cp,key)) != result or
                read(cp,key,"probe.npz") != bundle or
                read(cp,key,"layer_metrics.csv") != csv_raw):
                raise ValueError("pair checkpoint mismatch")
            done+=24; new+=24; last_save=time.strftime("%H:%M:%S")
            passed+=int(result["layers"][-1]["threshold_pass"])
            summaries.append(result)
        pending_pairs.clear()
        show("pairs saved / verified")
    try:
        show("restoring")
        # Restore and verify all completed pairs before beginning any new training.
        for pid,blocks in sorted(inputs.items()):
            safe_id(pid)
            rows,a,feature_hash=blocks[mode]; features(a,rows); labels(rows,mode)
            tr=ta=y=frozen_arrays=None
            if mode=="explore":
                tr,ta,train_hash=blocks["train"]; features(ta,tr); y,_=labels(tr,"train")
                if {r["id"] for r in tr}&{r["id"] for r in rows} or {r["text"].strip().casefold() for r in tr}&{r["text"].strip().casefold() for r in rows}:
                    raise ValueError("train/eval leakage")
            else:
                if pid not in frozen: raise ValueError("pair not frozen")
                prior,aggregate_key=frozen[pid]
                old=json.loads(read(prior,aggregate_key))
                if (old["probe_pass"] is not True or old["pair_id"]!=pid or old["mode"]!="explore"
                        or old["L24_auc"]<.8 or old["L24_p_uncorrected"]>.05):
                    raise ValueError("unpassed frozen probe")
                train_hash=sha256(json_bytes(prior.manifest["chunks"][aggregate_key]["artifacts"]))
                frozen_arrays=validate_bundle(unpack(read(prior,aggregate_key,"probe.npz")))
                if old["eval_ids"]!=frozen_arrays["eval_ids"].tolist() or len(old["train_ids"])!=64 or len(old["eval_ids"])!=32 or len(old["text_sha256"])!=96:
                    raise ValueError("frozen training/evaluation provenance")
                if set(old["train_ids"]+old["eval_ids"])&{r["id"] for r in rows}:
                    raise ValueError("confirm ID leakage")
                if set(old["text_sha256"])&{sha256(r["text"].strip().casefold().encode()) for r in rows}:
                    raise ValueError("confirm text leakage")
            key=f"probe-{mode}-{pid}"
            if key in cp.manifest["chunks"]:
                result=json.loads(read(cp,key))
                validate_bundle(unpack(read(cp,key,"probe.npz")),rows)
                read(cp,key,"layer_metrics.csv")
                if result["pair_id"]!=pid or result["mode"]!=mode or result["feature_sha256"]!=feature_hash or result["train_sha256"]!=train_hash or [v["layer"] for v in result["layers"]]!=list(LAYERS):
                    raise ValueError("resume aggregate mismatch")
                done+=24; passed+=int(result["layers"][-1]["threshold_pass"]); summaries.append(result)
                last_save=cp.manifest["chunks"][key].get("saved_at",last_save)
                show("restored pair",pair=pid,stage=mode,auc=result["L24_auc"])
            else:
                prepared.append((pid,key,rows,a,feature_hash,tr,ta,y,train_hash,frozen_arrays))
        for pid,key,rows,a,feature_hash,tr,ta,y,train_hash,frozen_arrays in prepared:
            metrics=[]; arrays=[]
            for layer in LAYERS:
                show("training" if mode=="explore" else "frozen probe",pair=pid,layer=layer,stage=mode,unsaved_layers=len(metrics))
                p=fit_layer(ta[:,layer-1],y) if mode=="explore" else {k:frozen_arrays[k][layer-1] for k in PARAM_KEYS}
                stats,sc=evaluate(a[:,layer-1],rows,p,mode,
                                  lambda n:show("permutation",pair=pid,layer=layer,stage=mode,permutations=f"{n}/{N}",unsaved_layers=len(metrics)))
                metrics.append(dict(layer=layer,**stats)); arrays.append(dict(**p,**sc))
                show("computed / unsaved",pair=pid,layer=layer,stage=mode,auc=stats["auc"],unsaved_layers=len(metrics))
            last=metrics[-1]
            result=dict(pair_id=pid,mode=mode,layers=metrics,layer_keys=[f"{key}-L{l:02d}" for l in LAYERS],
                        L24_auc=last["auc"],L24_p_uncorrected=last["p_uncorrected"],formal_adopted=False,
                        feature_sha256=feature_hash,train_sha256=train_hash,
                        environment=dict(numpy=np.__version__,sklearn=__import__("sklearn").__version__,scipy=__import__("scipy").__version__,python=__import__("platform").python_version()),
                        settings=dict(C=.1,solver="liblinear",random_state=42,max_iter=2000,permutations=N),
                        input_snapshot=input_snapshot)
            if mode=="explore":
                result.update(probe_pass=last["threshold_pass"],train_ids=[r["id"] for r in tr],eval_ids=[r["id"] for r in rows],
                              text_sha256=[sha256(r["text"].strip().casefold().encode()) for r in tr+rows])
            else:
                result.update(probe_pass=True,eval_ids=[r["id"] for r in rows],frozen_probe_sha256=train_hash)
            import csv
            buf=io.StringIO(); w=csv.DictWriter(buf,fieldnames=list(metrics[0])); w.writeheader(); w.writerows(metrics)
            values={k:np.stack([v[k] for v in arrays]) for k in PARAM_KEYS+("scores",)}
            values.update(layers=np.array(list(LAYERS)),eval_ids=arrays[0]["ids"],eval_labels=arrays[0]["labels"])
            validate_bundle(values,rows)
            bundle=pack(**values)
            # Unpublished pairs are not counted as saved until the batch
            # commit succeeds and each original artifact passes verification.
            pending_pairs.append((pid,key,result,buf.getvalue().encode(),bundle))
            show("pair computed / unsaved",pair=pid,stage=mode,pending_pairs=len(pending_pairs))
            if len(pending_pairs)>=SAVE_EVERY_PAIRS:
                flush_pairs()
        flush_pairs()
        show("completed")
    except BaseException as exc:
        show("stopped" if isinstance(exc,KeyboardInterrupt) else "error",error=type(exc).__name__)
        raise
    return sorted(summaries,key=lambda v:v["pair_id"])

