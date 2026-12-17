"""03 v0.100 GPU extraction; independent run, immutable input snapshots."""
import csv
import hashlib
import io
import json
import re
import time
from collections import Counter
import numpy as np
from .common.validation import json_bytes, sha256, safe_id
from .common.checkpoint import Checkpoint

STEP = "03_probe_hidden_states"
MODEL = "Qwen/Qwen2.5-0.5B-Instruct"
REV = "7ae557604adf67be50417f59c2c2f167def9a775"
LAYERS = list(range(1,25))
STYLES = ("structure","action","situation","function")

def require_revision(model_revision, tokenizer_revision):
    if (model_revision, tokenizer_revision) != (REV, REV):
        raise ValueError("固定revision不一致")

def artifact(storage, manifest, key, ref, name="data.json"):
    rec = manifest["chunks"][key]
    hits = [a for a in rec["artifacts"] if a.get("path","").endswith("/"+name) or a.get("name","").endswith("-"+name) or a.get("member","").endswith("/"+name)]
    if len(hits)!=1:
        raise ValueError("成果物参照不一致")
    a=hits[0]
    raw=storage.read_bytes(a["path"],ref=ref) if a["kind"]=="git" else (storage.download_artifact(a) if hasattr(storage,"download_artifact") else storage.download_asset(a["asset_id"]))
    if a["kind"]=="git" and a.get("git_blob_sha") is not None:
        blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
        if blob!=a["git_blob_sha"]: raise ValueError("Git blob hash不一致")
    if len(raw)!=a["bytes"] or sha256(raw)!=a["sha256"]:
        raise ValueError("成果物hash不一致")
    return raw

def validate_rows(data,pid,mode):
    if mode not in ("explore","confirm") or data["mode"]!=mode or data["pair_id"]!=pid or data["pair"]["pair_id"]!=pid:
        raise ValueError("ペア/モード不一致")
    counts={"train":8,"explore":4} if mode=="explore" else {"confirm":8}
    expected={f"{pid}-{s}-{l}-{t}-{i:02d}":(s,l,t) for s,n in counts.items() for l in ("X","Y") for t in STYLES for i in range(1,n+1)}
    rows=data["rows"]
    if len(rows)!=len(expected) or {r["slot_id"] for r in rows}!=set(expected):
        raise ValueError("スロット不一致")
    for r in rows:
        safe_id(r["id"])
        if r["pair_id"]!=pid or (r["split"],r["label"],r["style"])!=expected[r["slot_id"]] or r["quality_status"]!="pass" or not isinstance(r["text"],str) or not r["text"].strip():
            raise ValueError("承認済み文不一致")
    if len({r["id"] for r in rows})!=len(rows) or len({r["text"].strip().casefold() for r in rows})!=len(rows):
        raise ValueError("重複入力")
    return sorted(rows,key=lambda r:r["slot_id"])

def load_source(storage,run,ref,mode,*,verify_csv=False):
    if not run.startswith("v0100-") or not re.fullmatch("[0-9a-f]{40}",ref):
        raise ValueError("固定新版入力が必要")
    raw=storage.read_bytes("main_experiment/runs/"+safe_id(run)+"/manifest.json",ref=ref)
    m=json.loads(raw)
    if m["run_id"]!=run or m.get("protocol")!="0.100" or m.get("contract_version")!="phase1-v0.1":
        raise ValueError("入力run契約不一致")
    if mode not in ("explore","confirm") or (verify_csv and (m.get("schema")!=1 or m.get("mode") not in ("main","test"))):
        raise ValueError("入力manifest mode/schema不一致")
    if m.get("synthetic_test_only") and (m["mode"]!="test" or not run.startswith("v0100-demo-03-")):
        raise ValueError("デモ入力の混入")
    if run=="v0100-bg-main-001" and m["mode"]!="main":
        raise ValueError("正式run mode不一致")
    prefix="probe-approved-"+mode+"-"
    allowed=None
    if mode=="confirm":
        f=json.loads(artifact(storage,m,"phase2-confirmation-freeze",ref))
        if f.get("protocol")!="0.100" or f.get("complete") is not True or not f.get("pairs") or f["pairs_sha256"]!=sha256(json_bytes(f["pairs"])):
            raise ValueError("05凍結不一致")
        allowed={e["pair_id"]:e for e in f["pairs"]}
        if len(allowed)!=len(f["pairs"]):
            raise ValueError("凍結ID重複")
    groups=[]
    for key,rec in sorted(m["chunks"].items()):
        if not key.startswith(prefix): continue
        pid=safe_id(key[len(prefix):])
        data=json.loads(artifact(storage,m,key,ref))
        rows=validate_rows(data,pid,mode)
        if verify_csv:
            table=list(csv.DictReader(io.StringIO(artifact(storage,m,key,ref,"probe_texts.csv").decode("utf-8"))))
            if len(table)!=len(rows) or len({r["id"] for r in table})!=len(rows):
                raise ValueError("02 CSV件数/ID不一致")
            by_id={r["id"]:r for r in table}
            for r in rows:
                c=by_id.get(r["id"],{})
                if any(c.get(k)!=str(r[k]) for k in ("id","slot_id","pair_id","split","label","style","text","quality_status")) or c.get("user_prompt")!=r["text"] or c.get("concept")!=data["pair"]["x" if r["label"]=="X" else "y"]["name"]:
                    raise ValueError("02 JSON/CSV不一致")
            artifact(storage,m,key,ref,"history.csv")
            if data.get("counts",{}).get("approved")!=len(rows):
                raise ValueError("承認件数不一致")
        if rec["step_id"]!="02_probe_text_generation" or rec["units"]!=len(rows):
            raise ValueError("02承認記録不一致")
        if allowed is not None:
            e=allowed[pid]
            old=json.loads(artifact(storage,m,"probe-approved-explore-"+pid,ref))
            if e["explore_sha256"]!=sha256(json_bytes(old)):
                raise ValueError("探索凍結不一致")
            decision=json.loads(artifact(storage,m,"explore-decision-"+pid,ref))
            if decision.get("decision")!="pass" or decision.get("probe_pass") is not True or decision.get("cue_pass") is not True:
                raise ValueError("探索/Cue未通過")
            for name in ("probe_chunk","cue_chunk"):
                k=e[name]
                if decision.get(name)!=k or e[name+"_sha256"]!=sha256(json_bytes(m["chunks"][k]["artifacts"])):
                    raise ValueError("凍結成果物不一致")
            cues=json.loads(artifact(storage,m,e["cue_chunk"],ref))["rows"]
            if len(cues)!=24 or any(r.get("quality_status")!="pass" for r in cues):
                raise ValueError("Cue未承認")
            prior={r["text"].strip().casefold() for r in old["rows"]+cues}
            if any(r["text"].strip().casefold() in prior for r in rows):
                raise ValueError("独立確認文重複")
        for split in ("train","explore","confirm"):
            block=[r for r in rows if r["split"]==split]
            if block: groups.append((pid,split,block))
    if not groups: raise RuntimeError("承認済み文なし。02の承認完了待ち")
    if len({r["id"] for _,_,rows in groups for r in rows})!=sum(len(rows) for _,_,rows in groups):
        raise ValueError("文ID重複")
    return groups,sha256(raw)

def load_model():
    import torch, transformers
    from transformers import AutoTokenizer,AutoModelForCausalLM
    from huggingface_hub import snapshot_download
    from pathlib import Path
    if not torch.cuda.is_available(): raise RuntimeError("Colab GPUが必要")
    torch.backends.cuda.matmul.allow_tf32=False
    torch.backends.cudnn.allow_tf32=False
    snapshot=Path(snapshot_download(repo_id=MODEL,revision=REV,allow_patterns=["*.json","*.safetensors","*.txt","*.model","*.jinja"])).resolve()
    require_revision(snapshot.name,snapshot.name)
    t=AutoTokenizer.from_pretrained(str(snapshot),use_fast=True,local_files_only=True,trust_remote_code=False)
    m=AutoModelForCausalLM.from_pretrained(str(snapshot),torch_dtype=torch.float32,attn_implementation="eager",local_files_only=True,trust_remote_code=False).cuda().eval()
    if (m.config.num_hidden_layers,m.config.hidden_size)!=(24,896): raise ValueError("モデル形状不一致")
    env={"model":MODEL,"model_revision":REV,"tokenizer_revision":REV,"chat_template_sha256":sha256(json_bytes(t.chat_template)),"dtype":"float32","attention":"eager","torch":torch.__version__,"transformers":transformers.__version__,"gpu":torch.cuda.get_device_name(0),"cuda":torch.version.cuda}
    return m,t,env

def extract_batch(model,tokenizer,rows):
    import torch
    ids=[tokenizer.apply_chat_template([{"role":"user","content":r["text"]}],tokenize=True,add_generation_prompt=True) for r in rows]
    if any(not x for x in ids): raise ValueError("空token")
    lengths=torch.tensor([len(x) for x in ids],device="cuda")
    width=max(map(len,ids))
    pad=tokenizer.pad_token_id
    if pad is None: pad=tokenizer.eos_token_id
    x=torch.full((len(ids),width),pad,dtype=torch.long,device="cuda")
    for i,t in enumerate(ids): x[i,:len(t)]=torch.tensor(t,device="cuda")
    mask=torch.arange(width,device="cuda")[None,:]<lengths[:,None]
    with torch.inference_mode():
        hs=model.model(input_ids=x,attention_mask=mask.long(),output_hidden_states=True,use_cache=False).hidden_states
        if len(hs)!=25: raise ValueError("層数不一致")
        a=torch.stack([h[torch.arange(len(ids),device="cuda"),lengths-1] for h in hs[1:]],dim=1).float().cpu().numpy()
    tokens=[{"input_ids":t,"last_index":len(t)-1,"last_token_id":t[-1],"text_sha256":sha256(r["text"].encode())} for r,t in zip(rows,ids)]
    return a,tokens

def encode(rows,a):
    if a.shape!=(len(rows),24,896) or a.dtype!=np.float32 or not np.isfinite(a).all(): raise ValueError("特徴量形状/型/有限性")
    f=io.BytesIO()
    np.savez_compressed(f,features=a,ids=np.array([r["id"] for r in rows]),layers=np.array(LAYERS),rows_sha256=np.array(sha256(json_bytes(rows))))
    return f.getvalue()

def decode(raw,rows):
    with np.load(io.BytesIO(raw),allow_pickle=False) as f:
        a=f["features"]
        if f["ids"].tolist()!=[r["id"] for r in rows] or f["layers"].tolist()!=LAYERS or str(f["rows_sha256"])!=sha256(json_bytes(rows)):
            raise ValueError("ID/層/hash不一致")
    if a.shape!=(len(rows),24,896) or a.dtype!=np.float32 or not np.isfinite(a).all(): raise ValueError("特徴量不正")
    return a

def read_features(cp,key,rows):
    meta=json.loads(artifact(cp.storage,cp.manifest,key,cp.head))
    raw=artifact(cp.storage,cp.manifest,key,cp.head,"hidden.npz")
    require_revision(meta["model_revision"],meta["tokenizer_revision"])
    if meta["npz_sha256"]!=sha256(raw) or meta["ids"]!=[r["id"] for r in rows] or meta["rows_sha256"]!=sha256(json_bytes(rows)):
        raise ValueError("特徴量メタデータ不一致")
    if len(meta["tokens"])!=len(rows): raise ValueError("token欠損")
    for r,t in zip(rows,meta["tokens"]):
        if not t["input_ids"] or t["last_index"]!=len(t["input_ids"])-1 or t["last_token_id"]!=t["input_ids"][-1] or t["text_sha256"]!=sha256(r["text"].encode()):
            raise ValueError("token位置不一致")
    return decode(raw,rows)

class Progress:
    def __init__(self,groups,emit):
        self.total=Counter(s for _,s,rows in groups for r in rows)
        self.done=set(); self.count=Counter(); self.emit=emit
        self.begin=time.monotonic(); self.new=0; self.last_save=None
    def saved(self,split,rows,restored=False):
        for r in rows:
            if r["id"] not in self.done:
                self.done.add(r["id"]); self.count[split]+=1
                if not restored: self.new+=1
        self.last_save=time.strftime("%H:%M:%S")
    def show(self,status,**extra):
        elapsed=time.monotonic()-self.begin
        speed=self.new/elapsed if elapsed and self.new else None
        remaining=sum(self.total.values())-len(self.done)
        self.emit(dict(status=status,saved=len(self.done),total=sum(self.total.values()),splits={s:(self.count[s],self.total[s]) for s in ("train","explore","confirm")},elapsed=round(elapsed,1),speed=speed,eta=remaining/speed if speed and status not in ("error","stopped") else None,last_save=self.last_save,updated=time.strftime("%H:%M:%S"),**extra))

def run(cp,groups,source,env,extract,emit,*,batch_size=16,oom_type=MemoryError,cleanup=lambda:None):
    require_revision(env["model_revision"],env["tokenizer_revision"])
    if not 1<=batch_size<=128: raise ValueError("batch size")
    p=Progress(groups,emit)
    blocks=[(f"probe-hidden-{split}-{pid}-{start:04d}",pid,split,rows[start:start+128]) for pid,split,rows in groups for start in range(0,len(rows),128)]
    try:
        p.show("restoring")
        for key,pid,split,rows in blocks:
            if key in cp.manifest["chunks"]:
                meta=json.loads(artifact(cp.storage,cp.manifest,key,cp.head))
                if any(meta.get(k)!=v for k,v in source.items()) or meta.get("pair_id")!=pid or meta.get("split")!=split or cp.manifest["chunks"][key]["units"]!=len(rows):
                    raise ValueError("復元済みチャンクの出典不一致")
                # A changed model/template/compute configuration cannot silently mix features.
                for k in ("model","model_revision","tokenizer_revision","chat_template_sha256","dtype","attention","torch","transformers"):
                    if k in env and meta.get(k)!=env[k]: raise ValueError("復元時の抽出環境不一致: "+k)
                read_features(cp,key,rows)
                p.saved(split,rows,True)
                p.show("restoring",pair=pid,split=split)
        # Commit multiple independently-addressed chunks as one atomic checkpoint.
        # Existing chunks keep their original IDs/metadata and are never rewritten.
        # Maximum 24 blocks (~768–1536 sentences in explore); old code committed
        # every 32–64 sentences, consuming one Git commit per block.
        SAVE_EVERY_BLOCKS = 24
        pending = []

        def flush_pending():
            if not pending:
                return
            p.show("saving / syncing",pending_blocks=len(pending),
                   pending_sentences=sum(len(item[4]) for item in pending))
            cp.save_batch([dict(chunk_id=key,step_id=STEP,
                                artifacts={"data.json":json_bytes(meta)},
                                releases={"hidden.npz":(cp.manifest["run_id"]+"-probe-hidden",raw)},
                                units=len(rows))
                           for key,pid,split,meta,rows,raw in pending])
            # Only confirmed, readable checkpoints count as saved progress.
            p.show("verifying",pending_blocks=len(pending))
            for key,pid,split,meta,rows,raw in pending:
                read_features(cp,key,rows)
                p.saved(split,rows)
            pending.clear()
            p.show("saved / synced")
        for key,pid,split,rows in blocks:
            if key in cp.manifest["chunks"]: continue
            values=[]; tokens=[]; i=0
            while i<len(rows):
                n=min(batch_size,len(rows)-i)
                p.show("extracting",pair=pid,split=split,batch_size=n,batch_done=i,chunk_total=len(rows),
                       pending_blocks=len(pending))
                try:
                    a,t=extract(rows[i:i+n])
                except oom_type:
                    if n==1: raise
                    a=t=None
                if a is None:
                    batch_size=max(1,n//2)
                    cleanup()
                    p.show("OOM: shrinking",batch_size=batch_size)
                    continue
                encode(rows[i:i+n],a)
                values.append(a);tokens.extend(t);i+=n
                p.show("batch complete (unsaved)",pair=pid,split=split,batch_size=n,batch_done=i,
                       chunk_total=len(rows),pending_blocks=len(pending))
            if len(tokens)!=len(rows) or any(not t.get("input_ids") or t.get("last_index")!=len(t["input_ids"])-1 or t.get("last_token_id")!=t["input_ids"][-1] or t.get("text_sha256")!=sha256(r["text"].encode()) for r,t in zip(rows,tokens)):
                raise ValueError("保存前token/ID不一致")
            raw=encode(rows,np.concatenate(values))
            meta={**source,**env,"pair_id":pid,"split":split,"ids":[r["id"] for r in rows],"tokens":tokens,"rows_sha256":sha256(json_bytes(rows)),"npz_sha256":sha256(raw),"shape":[len(rows),24,896],"dtype":"float32"}
            pending.append((key,pid,split,meta,rows,raw))
            if len(pending)>=SAVE_EVERY_BLOCKS:
                flush_pending()
        flush_pending()
        p.show("completed")
    except BaseException as exc:
        p.show("stopped" if isinstance(exc,KeyboardInterrupt) else "error",error=type(exc).__name__)
        raise

def prepare_production(storage, mode, code_commit, config_sha256, *, source_ref=None):
    """Only the current official 02 run; never writes into it."""
    source_run="v0100-bg-main-001"
    ref=source_ref or storage.head()
    groups,digest=load_source(storage,source_run,ref,mode,verify_csv=True)
    source_manifest=json.loads(storage.read_bytes("main_experiment/runs/"+source_run+"/manifest.json",ref=ref))
    if source_manifest.get("mode")!="main" or source_manifest.get("synthetic_test_only"):
        raise ValueError("正式入力ではありません")
    # Stable while approved row set stays the same, even if unrelated commits appear.
    identity=sha256(json_bytes([source_run,mode,groups,code_commit,config_sha256]))
    run_id="v0100-gpu03-"+identity[:24]
    cp=Checkpoint(storage,run_id,code_commit=code_commit,config_sha256=config_sha256,mode=source_manifest["mode"])
    key="probe-hidden-source"
    if key in cp.manifest["chunks"]:
        source=json.loads(artifact(storage,cp.manifest,key,cp.head))
        if source.get("source_run")!=source_run or source.get("code_commit")!=code_commit:
            raise ValueError("保存済み入力の識別子不一致")
        old,old_digest=load_source(storage,source_run,source["source_commit"],mode,verify_csv=True)
        if old_digest!=source["source_manifest_sha256"] or old!=groups:
            raise ValueError("保存済み固定入力不一致")
        groups=old
    else:
        source=dict(source_run=source_run,source_commit=ref,source_manifest_sha256=digest,code_commit=code_commit)
        cp.save(key,STEP,{"data.json":json_bytes(source)})
    return cp,groups,source

def compare_batch(model,tokenizer,rows,*,rtol=1e-3,atol=1e-4):
    """Technical validation tolerance, not an adoption/quality threshold."""
    a,t=extract_batch(model,tokenizer,rows)
    singles=[extract_batch(model,tokenizer,[r]) for r in rows]
    b=np.concatenate([x[0] for x in singles])
    if t!=[x[1][0] for x in singles]: raise ValueError("単独・バッチtoken不一致")
    np.testing.assert_allclose(a,b,rtol=rtol,atol=atol)
    return {"rows":len(rows),"max_abs":float(np.max(np.abs(a-b))),"rtol":rtol,"atol":atol,"min":float(a.min()),"max":float(a.max())}
