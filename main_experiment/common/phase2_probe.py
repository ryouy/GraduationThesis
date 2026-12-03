"""v0.99 §3.2: approved exploration inputs, all-layer features, fixed Probes.
No OpenAI calls. Confirmation and formal BH families are deliberately separate.
"""
import csv
import io
import json
import re
import time
import warnings
from collections import Counter
from pathlib import Path
from .validation import config,config_digest,json_bytes,sha256,safe_id
from .checkpoint import Checkpoint
from .phase1_probe_texts import slots
from .logging_utils import utc_now

HIDDEN="03_probe_hidden_states"
TRAIN="04_probe_training"
SETTINGS="phase2-source"
SPEC=config("models")["models"]["0.5B"]
PARAMS=config("experiment")["probe"]
CHUNK=config("experiment")["chunks"]["probe_hidden"]
LAYERS=list(range(1,SPEC["layers"]+1))

def read_artifact(storage,artifact,ref):
    raw=(storage.read_bytes(artifact["path"],ref=ref) if artifact["kind"]=="git"
         else storage.download_asset(artifact["asset_id"]))
    if raw is None or len(raw)!=artifact["bytes"] or sha256(raw)!=artifact["sha256"]:
        raise RuntimeError("成果物SHA/サイズ不一致")
    return raw

def get_artifact(record,name):
    hits=[a for a in record["artifacts"] if a.get("path",a.get("name","")).endswith("/"+name)
          or a.get("name","").endswith("-"+name)]
    if len(hits)!=1:
        raise RuntimeError("成果物が一意でない: "+name)
    return hits[0]

def read_chunk(cp,key,name="data.json"):
    record=cp.manifest["chunks"][key]
    return read_artifact(cp.storage,get_artifact(record,name),cp.head)

def validate_rows(data,pid):
    if data.get("mode")!="explore" or data.get("pair_id")!=pid or data.get("pair",{}).get("pair_id")!=pid:
        raise ValueError("探索承認ペアのID/モード不一致")
    rows=data["rows"]
    expected={r["slot_id"]:r for r in slots(pid,"explore")}
    if len(rows)!=len(expected) or {r["slot_id"] for r in rows}!=set(expected):
        raise ValueError("192文の固定スロット不一致")
    if len({r["id"] for r in rows})!=len(rows):
        raise ValueError("刺激ID重複")
    for r in rows:
        if any(r[k]!=v for k,v in expected[r["slot_id"]].items()) or r.get("quality_status")!="pass":
            raise ValueError("未承認文またはラベル/タイプ不一致")
        if not isinstance(r.get("text"),str) or not r["text"].strip():
            raise ValueError("空説明文")
    if len({r["text"].strip().casefold() for r in rows})!=len(rows):
        raise ValueError("説明文の完全重複")
    return sorted(rows,key=lambda r:r["slot_id"])

def freeze_source(storage,source_run,source_ref):
    if not re.fullmatch(r"[0-9a-f]{40}",source_ref):
        raise ValueError("入力データは固定Git commitが必要")
    path="main_experiment/runs/"+safe_id(source_run)+"/manifest.json"
    raw=storage.read_bytes(path,ref=source_ref)
    m=json.loads(raw)
    if m.get("run_id")!=source_run or m.get("config_sha256")!=config_digest() or m.get("mode")!="test":
        raise RuntimeError("入力run/設定/技術試験モード不一致")
    entries=[]
    for key,record in sorted(m["chunks"].items()):
        if not key.startswith("probe-approved-explore-"):
            continue
        pid=safe_id(key.removeprefix("probe-approved-explore-"))
        a=get_artifact(record,"data.json")
        data=json.loads(read_artifact(storage,a,source_ref))
        rows=validate_rows(data,pid)
        if record["step_id"]!="02_probe_text_generation" or record["units"]!=len(rows):
            raise RuntimeError("02の承認記録不一致")
        entries.append({"pair_id":pid,"source_chunk":key,"artifact":a,
                        "rows_sha256":sha256(json_bytes(rows)),"n":len(rows),
                        "x":data["pair"]["x"]["name"],"y":data["pair"]["y"]["name"]})
    if not entries:
        raise RuntimeError("02で人手監査と再生成を終えた承認済み192文がまだありません")
    if len(entries)>2:
        raise RuntimeError("この実装は小規模技術試験の最大2ペア専用")
    return {"protocol":"0.99","source_run":source_run,"source_commit":source_ref,
            "source_manifest_sha256":sha256(raw),"source_code_commit":m["code_commit"],
            "pairs":entries,"model":SPEC,"layers":LAYERS,"chunk_size":CHUNK,"mode":"explore"}

def source_rows(cp,source,entry):
    data=json.loads(read_artifact(cp.storage,entry["artifact"],source["source_commit"]))
    rows=validate_rows(data,entry["pair_id"])
    if sha256(json_bytes(rows))!=entry["rows_sha256"] or len(rows)!=entry["n"]:
        raise RuntimeError("入力行ハッシュ不一致")
    return rows

def open_probe_run(storage,run_id,code_commit,source_run,source_commit=None,*,create=False):
    if run_id==source_run or not re.fullmatch(r"[0-9a-f]{40}",code_commit):
        raise ValueError("独立phase2 run IDと固定コードSHAが必要")
    cp=Checkpoint(storage,run_id,code_commit=code_commit,config_sha256=config_digest(),mode="test")
    if SETTINGS in cp.manifest["chunks"]:
        source=json.loads(read_chunk(cp,SETTINGS))
        if source["source_run"]!=source_run or (source_commit and source["source_commit"]!=source_commit):
            raise RuntimeError("固定入力の変更は禁止")
        if source!=freeze_source(storage,source_run,source["source_commit"]):
            raise RuntimeError("固定入力の再照合失敗")
    else:
        if not create:
            raise RuntimeError("03の保存済みrunが必要")
        # cp.head is an actual Git SHA with GitHubStorage.
        source=freeze_source(storage,source_run,source_commit or cp.head)
        cp.save(SETTINGS,HIDDEN,{"data.json":json_bytes(source)})
    return cp,source

def load_feature_model(device="cuda"):
    import torch
    import transformers
    from transformers import AutoTokenizer,AutoModelForCausalLM
    if device=="cuda" and not torch.cuda.is_available():
        raise RuntimeError("ColabでGPUランタイムを選択してください")
    if device not in {"cuda","cpu"}:
        raise ValueError("技術試験はCUDAまたはCPUのみ")
    if device=="cuda":
        torch.backends.cuda.matmul.allow_tf32=False
        torch.backends.cudnn.allow_tf32=False
    tokenizer=AutoTokenizer.from_pretrained(SPEC["id"],revision=SPEC["revision"],use_fast=True,trust_remote_code=False)
    model=AutoModelForCausalLM.from_pretrained(SPEC["id"],revision=SPEC["revision"],torch_dtype=torch.float32,
        attn_implementation="eager",trust_remote_code=False).to(device).eval()
    if (model.config.num_hidden_layers,model.config.hidden_size)!=(24,896):
        raise RuntimeError("固定モデル形状不一致")
    metadata={"model":SPEC["id"],"model_revision":SPEC["revision"],"tokenizer_revision":SPEC["revision"],
        "chat_template_sha256":sha256(json_bytes(tokenizer.chat_template)),"dtype":"float32",
        "attention":"eager","device":device,"torch":torch.__version__,"transformers":transformers.__version__,
        "gpu":torch.cuda.get_device_name(0) if device=="cuda" else None,
        "gpu_memory_bytes":torch.cuda.get_device_properties(0).total_memory if device=="cuda" else None}
    return model,tokenizer,metadata

def extract_one(model,tokenizer,text,device):
    import torch
    import numpy as np
    ids=tokenizer.apply_chat_template([{"role":"user","content":text}],tokenize=True,
        add_generation_prompt=True,return_tensors="pt")
    if ids.ndim!=2 or ids.shape[0]!=1 or ids.shape[1]<1:
        raise RuntimeError("入力トークン形状不一致")
    token_ids=ids[0].tolist()
    with torch.inference_mode():
        hs=model(input_ids=ids.to(device),output_hidden_states=True,use_cache=False).hidden_states
        if len(hs)!=25:
            raise RuntimeError("全24層+embeddingの形状不一致")
        # Same indexing as v5: L24 is the model's final normalized hidden state.
        a=np.stack([hs[l][0,-1].float().cpu().numpy() for l in LAYERS])
    if a.shape!=(24,896) or a.dtype!=np.float32 or not np.isfinite(a).all():
        raise RuntimeError("hidden state shape/dtype/finite mismatch")
    return a,{"input_ids":token_ids,"last_index":len(token_ids)-1,
              "last_token_id":token_ids[-1],"text_sha256":sha256(text.encode())}

def npz_bytes(**arrays):
    import numpy as np
    f=io.BytesIO()
    np.savez_compressed(f,**arrays)
    return f.getvalue()

def feature_key(pid,start):
    return "probe-hidden-explore-"+safe_id(pid)+f"-{start:04d}"

def decode_features(raw,rows):
    import numpy as np
    with np.load(io.BytesIO(raw),allow_pickle=False) as f:
        a=f["features"]
        if f["ids"].tolist()!=[r["id"] for r in rows] or f["layers"].tolist()!=LAYERS:
            raise RuntimeError("特徴量ID・層不一致")
        if str(f["rows_sha256"])!=sha256(json_bytes(rows)):
            raise RuntimeError("特徴量の入力ハッシュ不一致")
    if a.shape!=(len(rows),24,896) or a.dtype!=np.float32 or not np.isfinite(a).all():
        raise RuntimeError("特徴量形状/精度/有限性不一致")
    return a

def feature_metadata(cp,key,rows):
    import numpy as np
    meta=json.loads(read_chunk(cp,key))
    if meta["ids"]!=[r["id"] for r in rows] or meta["rows_sha256"]!=sha256(json_bytes(rows)):
        raise RuntimeError("特徴量メタデータ不一致")
    if len(meta["tokens"])!=len(rows):
        raise RuntimeError("トークン情報欠損")
    for r,t in zip(rows,meta["tokens"]):
        if not t["input_ids"] or t["last_index"]!=len(t["input_ids"])-1 or t["last_token_id"]!=t["input_ids"][-1] or t["text_sha256"]!=sha256(r["text"].encode()):
            raise RuntimeError("トークン位置/本文不一致")
    return meta

def verify_feature_chunk(cp,key,rows):
    meta=feature_metadata(cp,key,rows)
    raw=read_chunk(cp,key,"hidden.npz")
    if sha256(raw)!=meta["npz_sha256"]:
        raise RuntimeError("NPZハッシュ不一致")
    return decode_features(raw,rows)

def extract_all(cp,source,model,tokenizer,environment,*,extractor=extract_one,emit=print):
    import numpy as np
    saved=0
    target=sum(e["n"] for e in source["pairs"])
    envkey="probe-hidden-environment"
    if envkey in cp.manifest["chunks"]:
        if json.loads(read_chunk(cp,envkey))!=environment:
            raise RuntimeError("抽出環境が変更されています。別runで再抽出してください")
    else:
        cp.save(envkey,HIDDEN,{"data.json":json_bytes(environment)})
    for entry in source["pairs"]:
        pid=entry["pair_id"];rows=source_rows(cp,source,entry)
        for start in range(0,len(rows),CHUNK):
            block=rows[start:start+CHUNK]
            key=feature_key(pid,start)
            if key in cp.manifest["chunks"]:
                verify_feature_chunk(cp,key,block)
            else:
                cp.storage.limiter.require_capacity(40)
                begin=time.monotonic()
                values=[];tokens=[]
                for r in block:
                    a,t=extractor(model,tokenizer,r["text"],environment["device"])
                    values.append(a);tokens.append(t)
                raw=npz_bytes(features=np.stack(values),ids=np.array([r["id"] for r in block]),
                              layers=np.array(LAYERS),rows_sha256=np.array(sha256(json_bytes(block))))
                decode_features(raw,block)
                meta={"pair_id":pid,"start":start,"ids":[r["id"] for r in block],"tokens":tokens,
                      "rows_sha256":sha256(json_bytes(block)),"npz_sha256":sha256(raw),
                      "shape":[len(block),24,896],"dtype":"float32","seconds":time.monotonic()-begin,
                      "source_commit":source["source_commit"]}
                tag=cp.manifest["run_id"]+"-probe-hidden"
                progress={"status":"running","target":target,"counts":{"saved":saved+len(block)}}
                cp.save(key,HIDDEN,{"data.json":json_bytes(meta)},releases={"hidden.npz":(tag,raw)},
                        units=len(block),progress=progress)
                # Verify the actual remote artifact after publication.
                verify_feature_chunk(cp,key,block)
            saved+=len(block)
            emit(f"{pid}: 特徴量保存・照合済み {saved}/{target}")
    cp.publish_progress(HIDDEN,{"status":"completed","target":target,"counts":{"saved":saved}})

def permutation_auc(scores,labels,styles,*,n=PARAMS["permutations"],seed=PARAMS["random_state"]):
    """Fixed-score, within-style balanced labels; average ranks for ties, plus-one p."""
    import numpy as np
    from scipy.stats import rankdata
    from sklearn.metrics import roc_auc_score
    a=np.asarray(scores,dtype=np.float64)
    y=np.asarray(labels,dtype=int);styles=np.asarray(styles)
    if a.ndim!=2 or len(a)!=len(y) or not np.isfinite(a).all() or set(y)!={0,1} or not 1<=n:
        raise ValueError("置換入力不正")
    if len(styles)!=len(y):
        raise ValueError("style長不一致")
    ranks=rankdata(a,axis=0,method="average")
    k=int(y.sum());m=len(y)-k
    groups=[np.flatnonzero(styles==s) for s in sorted(set(styles))]
    if any(len(ix)%2 or y[ix].sum()!=len(ix)//2 for ix in groups):
        raise ValueError("タイプ内のラベル均衡が崩れています")
    observed=np.array([roc_auc_score(y,a[:,i]) for i in range(a.shape[1])])
    rng=np.random.default_rng(seed)
    counts=np.zeros(a.shape[1],dtype=np.int64)
    # Chunked label permutations preserve group counts. No model refitting.
    for start in range(0,n,256):
        size=min(256,n-start)
        perm=np.zeros((size,len(y)),dtype=np.float64)
        for ix in groups:
            for row in range(size):
                perm[row,rng.choice(ix,len(ix)//2,replace=False)]=1
        null=(perm@ranks-k*(k+1)/2)/(k*m)
        counts+=(null>=observed[None,:]-1e-12).sum(axis=0)
    return observed,(1+counts)/(n+1),counts

def fit_exploration(features,rows):
    import numpy as np
    import sklearn
    from sklearn.preprocessing import StandardScaler
    from sklearn.linear_model import LogisticRegression
    from sklearn.exceptions import ConvergenceWarning
    if features.shape!=(len(rows),24,896) or not np.isfinite(features).all():
        raise ValueError("特徴量不正")
    train=np.array([r["split"]=="train" for r in rows])
    test=np.array([r["split"]=="explore" for r in rows])
    y=np.array([int(r["label"]=="X") for r in rows])
    if train.sum()!=128 or test.sum()!=64 or not (train|test).all() or y[train].sum()!=64 or y[test].sum()!=32:
        raise ValueError("学習・評価の分離または件数不正")
    scores=[];means=[];scales=[];variances=[];coef=[];intercepts=[];iterations=[]
    for l in range(24):
        scaler=StandardScaler().fit(features[train,l].astype(np.float64))
        clf=LogisticRegression(C=PARAMS["C"],solver=PARAMS["solver"],
            random_state=PARAMS["random_state"],max_iter=PARAMS["max_iter"])
        with warnings.catch_warnings():
            warnings.simplefilter("error",ConvergenceWarning)
            clf.fit(scaler.transform(features[train,l].astype(np.float64)),y[train])
        if clf.classes_.tolist()!=[0,1]:
            raise RuntimeError("X正例の方向不一致")
        scores.append(clf.decision_function(scaler.transform(features[test,l].astype(np.float64))))
        means.append(scaler.mean_);scales.append(scaler.scale_);variances.append(scaler.var_)
        coef.append(clf.coef_[0]);intercepts.append(clf.intercept_[0]);iterations.append(int(clf.n_iter_[0]))
    scores=np.stack(scores,axis=1)
    auc,p,counts=permutation_auc(scores,y[test],[r["style"] for r in rows if r["split"]=="explore"])
    stats=[{"layer":l,"auc":float(auc[i]),"p_uncorrected":float(p[i]),
            "permutation_exceedances":int(counts[i]),"explore_threshold_pass":bool(auc[i]>=PARAMS["auc_min"] and p[i]<=PARAMS["p_max"]),
            "n_iter":iterations[i]} for i,l in enumerate(LAYERS)]
    params={"mean":np.stack(means),"scale":np.stack(scales),"variance":np.stack(variances),
            "coef":np.stack(coef),"intercept":np.array(intercepts),"layers":np.array(LAYERS),
            "classes":np.array([0,1]),"eval_scores":scores,"eval_ids":np.array([r["id"] for r in rows if r["split"]=="explore"])}
    return stats,params,{"sklearn":sklearn.__version__,"numpy":np.__version__}

def train_all(cp,source,emit=print):
    import numpy as np
    if cp.manifest.get("steps",{}).get(HIDDEN,{}).get("status")!="completed":
        raise RuntimeError("03の全特徴量保存・照合を先に完了してください")
    results=[]
    for entry in source["pairs"]:
        pid=entry["pair_id"];rows=source_rows(cp,source,entry)
        keys=[feature_key(pid,start) for start in range(0,len(rows),CHUNK)]
        key="probe-explore-"+pid
        blocks=[verify_feature_chunk(cp,k,rows[start:start+CHUNK]) for k,start in zip(keys,range(0,len(rows),CHUNK))]
        if key in cp.manifest["chunks"]:
            cp.verify(key)
            data=json.loads(read_chunk(cp,key))
        else:
            cp.storage.limiter.require_capacity(40)
            begin=time.monotonic()
            stats,params,env=fit_exploration(np.concatenate(blocks),rows)
            raw=npz_bytes(**params)
            data={"pair_id":pid,"mode":"explore","probe_pass":stats[-1]["explore_threshold_pass"],
                  "L24_auc":stats[-1]["auc"],"L24_p_uncorrected":stats[-1]["p_uncorrected"],
                  "layers":stats,"settings":PARAMS,"environment":env,"feature_chunks":keys,
                  "rows_sha256":entry["rows_sha256"],"source_commit":source["source_commit"],
                  "npz_sha256":sha256(raw),"seconds":time.monotonic()-begin,
                  "formal_adopted":False,"q_values":None,"standardization":None}
            csvbuf=io.StringIO();w=csv.DictWriter(csvbuf,fieldnames=list(stats[0]));w.writeheader();w.writerows(stats)
            cp.save(key,TRAIN,{"data.json":json_bytes(data),"layer_metrics.csv":csvbuf.getvalue().encode()},
                    releases={"probe.npz":(cp.manifest["run_id"]+"-probe-models",raw)},units=1)
            cp.verify(key)
        results.append(data)
        emit(f"{pid}: L24 AUC={data['L24_auc']:.4f}, p={data['L24_p_uncorrected']:.4f}, Probe探索通過={data['probe_pass']}")
    cp.publish_progress(TRAIN,{"status":"completed","target":len(source["pairs"]),
        "counts":{"evaluated":len(results),"probe_passed":sum(r["probe_pass"] for r in results)},
        "message":"探索評価のみ。Cue・独立確認・正式採択は未実施"})
    return results
