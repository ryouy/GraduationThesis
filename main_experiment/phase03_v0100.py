"""03 v0.100 GPU extraction; independent run, immutable input snapshots."""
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
    hits = [a for a in rec["artifacts"] if a.get("path","").endswith("/"+name) or a.get("name","").endswith("-"+name)]
    if len(hits)!=1:
        raise ValueError("成果物参照不一致")
    a=hits[0]
    raw=storage.read_bytes(a["path"],ref=ref) if a["kind"]=="git" else storage.download_asset(a["asset_id"])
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

def load_source(storage,run,ref,mode):
    if not run.startswith("v0100-") or not re.fullmatch("[0-9a-f]{40}",ref):
        raise ValueError("固定新版入力が必要")
    raw=storage.read_bytes("main_experiment/runs/"+safe_id(run)+"/manifest.json",ref=ref)
    m=json.loads(raw)
    if m["run_id"]!=run or m.get("protocol")!="0.100" or m.get("contract_version")!="phase1-v0.1":
        raise ValueError("入力run契約不一致")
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
    if not torch.cuda.is_available(): raise RuntimeError("Colab GPUが必要")
    torch.backends.cuda.matmul.allow_tf32=False
    torch.backends.cudnn.allow_tf32=False
    t=AutoTokenizer.from_pretrained(MODEL,revision=REV,use_fast=True,trust_remote_code=False)
    m=AutoModelForCausalLM.from_pretrained(MODEL,revision=REV,torch_dtype=torch.float32,attn_implementation="eager",trust_remote_code=False).cuda().eval()
    require_revision(m.config._commit_hash,t.init_kwargs.get("_commit_hash",REV))
    if (m.config.num_hidden_layers,m.config.hidden_size)!=(24,896): raise ValueError("モデル形状不一致")
    env={"model":MODEL,"model_revision":REV,"tokenizer_revision":REV,"chat_template_sha256":sha256(json_bytes(t.chat_template)),"dtype":"float32","attention":"eager","torch":torch.__version__,"transformers":transformers.__version__}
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
        self.emit(dict(status=status,saved=len(self.done),total=sum(self.total.values()),splits={s:(self.count[s],self.total[s]) for s in ("train","explore","confirm")},elapsed=round(elapsed,1),speed=speed,eta=remaining/speed if speed and status not in ("error","stopped") else None,last_save=self.last_save,**extra))

def run(cp,groups,source,env,extract,emit,*,batch_size=16,oom_type=MemoryError,cleanup=lambda:None):
    require_revision(env["model_revision"],env["tokenizer_revision"])
    if not 1<=batch_size<=128: raise ValueError("batch size")
    p=Progress(groups,emit)
    blocks=[(f"probe-hidden-{split}-{pid}-{start:04d}",pid,split,rows[start:start+128]) for pid,split,rows in groups for start in range(0,len(rows),128)]
    try:
        p.show("restoring")
        for key,pid,split,rows in blocks:
            if key in cp.manifest["chunks"]:
                read_features(cp,key,rows)
                p.saved(split,rows,True)
                p.show("restoring",pair=pid,split=split)
        for key,pid,split,rows in blocks:
            if key in cp.manifest["chunks"]: continue
            values=[]; tokens=[]; i=0
            while i<len(rows):
                n=min(batch_size,len(rows)-i)
                p.show("extracting",pair=pid,split=split,batch_size=n,batch_done=i,chunk_total=len(rows))
                try:
                    a,t=extract(rows[i:i+n])
                except oom_type:
                    if batch_size==1: raise
                    batch_size=max(1,batch_size//2)
                    cleanup()
                    p.show("OOM: shrinking",batch_size=batch_size)
                    continue
                encode(rows[i:i+n],a)
                values.append(a);tokens.extend(t);i+=n
                p.show("batch complete (unsaved)",pair=pid,split=split,batch_size=n,batch_done=i,chunk_total=len(rows))
            raw=encode(rows,np.concatenate(values))
            meta={**source,**env,"pair_id":pid,"split":split,"ids":[r["id"] for r in rows],"tokens":tokens,"rows_sha256":sha256(json_bytes(rows)),"npz_sha256":sha256(raw),"shape":[len(rows),24,896],"dtype":"float32"}
            p.show("saving / syncing",pair=pid,split=split,batch_done=i,chunk_total=len(rows))
            cp.save(key,STEP,{"data.json":json_bytes(meta)},releases={"hidden.npz":(cp.manifest["run_id"]+"-probe-hidden",raw)},units=len(rows))
            p.show("verifying",pair=pid,split=split)
            read_features(cp,key,rows)
            p.saved(split,rows)
            p.show("saved / synced",pair=pid,split=split)
        p.show("completed")
    except BaseException as exc:
        p.show("stopped" if isinstance(exc,KeyboardInterrupt) else "error",error=type(exc).__name__)
        raise
