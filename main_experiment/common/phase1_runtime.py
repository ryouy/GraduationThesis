"""Phase 1の単一writer・依存処理・保存済み結果の復元。"""
import csv
import io
import json
import re
import platform
import importlib.metadata
from pathlib import Path
from .validation import config, config_digest, json_bytes, sha256, safe_id
from .batch_api_client import ManagedAPI, make_request, COLLECTED
from .batch_scheduler import BatchScheduler
from .checkpoint import Checkpoint
from .github_storage import GitHubStorage
from .local_storage import LocalStorage
from .execution_env import is_colab
from .rate_limit import RateLimiter, RateLimitError
from .standard_limit import StandardLimiter, StandardLimitError

def csv_bytes(rows):
    rows=list(rows)
    keys=list(dict.fromkeys(k for row in rows for k in row))
    if not keys:
        return b""
    buf=io.StringIO()
    w=csv.DictWriter(buf,fieldnames=keys,lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k:json.dumps(v,ensure_ascii=False,sort_keys=True) if isinstance(v,(dict,list)) else v for k,v in r.items()})
    return buf.getvalue().encode("utf-8")

def parse_json(text):
    # コードフェンスのみ許容。説明文から恣意的にJSONを抽出しない。
    s=text.strip()
    if s.startswith("\x60\x60\x60json\n") and s.endswith("\x60\x60\x60"):
        s=s[8:-3].strip()
    return json.loads(s)

def request(cid,prompt,max_output=6000):
    return make_request(cid,prompt,max_output_tokens=max_output,input_token_upper_bound=len(prompt.encode())+256)

class Phase1:
    def __init__(self, cp, api, scheduler, step, mode):
        self.cp=cp
        self.api=api
        self.scheduler=scheduler
        self.step=step
        self.mode=mode
        self.cache={}
        self.results_cache={}
        self.wanted={}
        self.staged={}
        self.blocked=[]
        self.index={}
        self.cache_dir=None

    def start(self):
        self.wanted={}
        self.staged={}
        self.blocked=[]
        actions=self.scheduler.tick(submit=False)
        self.refresh_index()
        return actions

    def refresh_index(self):
        self.index={}
        for jid,j in self.api.jobs.items():
            if j["step_id"]==self.step:
                for cid in j["request_ids"]:
                    self.index.setdefault(cid,[]).append(jid)

    def result(self,cid,prompt,max_output=6000):
        req=request(cid,prompt,max_output)
        jobs=self.index.get(cid,[])
        if not jobs:
            self.wanted[cid]=req
            return None
        # 最新の再試行のみ評価。既存IDの条件変更はコードcommitと設定で禁止。
        leaves=[j for j in jobs if not any(self.api.jobs[k].get("parent_job")==j for k in jobs)]
        if len(leaves)!=1:
            raise RuntimeError("requestの再試行系統が不正")
        jid=leaves[0]
        j=self.api.jobs[jid]
        if j["status"]!=COLLECTED:
            if j["status"] in {"creating","uploading","submitting"}:
                self.blocked.append("manual reconciliation: "+jid)
            return None
        if jid not in self.results_cache:
            self.results_cache[jid]={r["custom_id"]:r for r in self.api.results(jid)}
        row=self.results_cache[jid][cid]
        if row["status"]!="success":
            self.blocked.append(row["status"]+": "+cid+" / "+jid)
            return None
        return row["text"]

    def get(self,cid,name="data.json"):
        key=(cid,name)
        if cid in self.staged:
            data=self.staged[cid]["artifacts"].get(name)
            return json.loads(data) if data is not None else None
        record=self.cp.manifest["chunks"].get(cid)
        if record is None:
            return None
        if key not in self.cache:
            matches=[a for a in record["artifacts"] if a["kind"]=="git" and a["path"].endswith("/"+name)]
            if len(matches)!=1:
                raise RuntimeError("成果物のパスが一意でない: "+cid+"/"+name)
            a=matches[0]
            cached=self.cache_dir/a["sha256"] if self.cache_dir is not None else None
            raw=cached.read_bytes() if cached is not None and cached.exists() else None
            if raw is None or sha256(raw)!=a["sha256"]:
                raw=self.cp.storage.read_bytes(a["path"],ref=self.cp.head)
                if cached is not None and sha256(raw)==a["sha256"]:
                    tmp=cached.with_suffix(".tmp")
                    tmp.write_bytes(raw);tmp.replace(cached)
            if len(raw)!=a["bytes"] or sha256(raw)!=a["sha256"]:
                raise RuntimeError("成果物SHA不一致: "+cid)
            self.cache[key]=json.loads(raw)
        return self.cache[key]

    def put(self,cid,data,*,extra=None,units=0):
        safe_id(cid)
        if cid in self.cp.manifest["chunks"]:
            if self.get(cid)!=data:
                raise RuntimeError("既存研究成果物の変更は禁止: "+cid)
            return
        if cid in self.staged:
            raise RuntimeError("同一tickの重複チャンク")
        self.staged[cid]={"chunk_id":cid,"step_id":self.step,
                          "artifacts":{"data.json":json_bytes(data),**(extra or {})},
                          "units":units}

    def exists(self,cid):
        return cid in self.staged or cid in self.cp.manifest["chunks"]

    def flush(self,progress=None):
        if not self.staged:
            if progress and self.cp.manifest.get("steps",{}).get(self.step)!=progress:
                self.cp.publish_progress(self.step,progress)
            return
        chunks=list(self.staged.values())
        if progress:
            chunks[-1]["progress"]=progress
        self.cp.save_batch(chunks)
        for cid,c in self.staged.items():
            raw=c["artifacts"]["data.json"]
            self.cache[(cid,"data.json")]=json.loads(raw)
            if self.cache_dir is not None:
                dest=self.cache_dir/sha256(raw)
                tmp=dest.with_suffix(".tmp");tmp.write_bytes(raw);tmp.replace(dest)
        self.staged={}

    def dispatch(self, *, submit=True):
        # 入力は保存済み依存成果物からのみ作成される。全件を一括投入せず空き枠を補充。
        reqs=[r for _,r in sorted(self.wanted.items()) if r["custom_id"] not in self.index]
        if not submit or self.blocked:
            return {"blocked":list(self.blocked),"queue":self.scheduler.snapshot()}
        if self.scheduler.snapshot()["ambiguous_ids"]:
            return {"blocked":["API結果不明。管理画面との照合が必要"]}
        if self.mode=="standard":
            # まず既存preparedを処理。日次枠/分枠を超えて送信しない。
            actions={"standard_completed":[],"standard_wait_seconds":0}
            prepared=[(jid,j) for jid,j in self.api.jobs.items()
                      if j["step_id"]==self.step and j["mode"]=="standard" and j["status"]=="prepared"]
            items=[(jid,sum(v["input"]+v["output"] for v in j["bounds"].values()),None)
                   for jid,j in prepared]
            items.extend(("std-"+sha256(r["custom_id"].encode())[:24],
                          r["input_upper"]+r["max_output_tokens"],r) for r in reqs)
            for jid,tokens,r in items[:10]:
                delay=max(self.cp.storage.limiter.wait_seconds(60),self.api.standard_limiter.wait_seconds(tokens))
                if delay:
                    actions["standard_wait_seconds"]=delay
                    break
                try:
                    self.cp.storage.limiter.require_capacity(60)
                    self.api.standard_limiter.require_capacity(tokens)
                    if r is not None:
                        self.api.prepare(jid,self.step,[r],mode="standard")
                    job=self.api.submit(jid)
                except (RateLimitError,StandardLimitError):
                    actions["standard_wait_seconds"]=max(1,self.cp.storage.limiter.wait_seconds(60),
                                                           self.api.standard_limiter.wait_seconds(tokens))
                    break
                if job["status"]!=COLLECTED or not job.get("successful_ids"):
                    self.blocked.append("通常APIの明示的失敗または未確定: "+jid)
                    break
                actions["standard_completed"].append(jid)
            return {**self.scheduler.tick(submit=False),**actions}
        if reqs:
            state=self.scheduler.snapshot()
            allowance=max(0,self.scheduler.max_active-state["queued"])
            if allowance:
                chosen=[];tokens=0
                budget=allowance*self.scheduler.shard_target
                for r in reqs:
                    if chosen and tokens+r["input_upper"]>budget:
                        break
                    chosen.append(r);tokens+=r["input_upper"]
                digest=sha256(json_bytes([r["custom_id"] for r in chosen]))[:20]
                self.scheduler.enqueue("p1-"+digest,self.step,chosen)
        return self.scheduler.tick(submit=True)

def open_phase(*,run_id,code_commit,step,mode,model_size,resume,scope,api_budget,
               max_active_batches,queue_limit,external_tokens,confirmed_idle,ledger_dir,
               github_token,api_key,run_mode="test",exclusive_standard=False):
    from openai import OpenAI
    root=Path(ledger_dir)
    if not re.fullmatch(r"[a-f0-9]{40}",code_commit):
        raise ValueError("固定コードcommitが必要")
    if mode not in {"batch","standard"} or run_mode not in {"test","main"}:
        raise ValueError("mode")
    if model_size!="0.5B":
        raise ValueError("Phase 1は固定revisionの0.5Bのみ")
    limiter=RateLimiter(root/"github.json",confirmed_idle=confirmed_idle)
    std=StandardLimiter(root/"openai-standard.json",confirmed_idle=confirmed_idle)
    s=config("experiment")["storage"]
    if is_colab():
        raise RuntimeError("新版Phase 1のSQLiteは永続ディスクが必要。VS Code/ローカルで実行。旧runは旧SHAを使用")
    print("ローカル保存を復元・GitHub同期状態を確認中",flush=True)
    storage=LocalStorage(root/"storage"/safe_id(run_id),s["repository"],github_token,limiter,run_id,branch=s["branch"])
    cp=Checkpoint(storage,run_id,code_commit=code_commit,config_sha256=config_digest(),mode=run_mode)
    if mode=="standard":
        if not exclusive_standard:
            raise RuntimeError("通常APIは他run/外部サービスの同モデル利用がないことを明示確認")
        from .dashboard import REGISTRY
        raw=storage.read_bytes(REGISTRY,ref=cp.head,missing_ok=True)
        std.restore_registry(json.loads(raw) if raw else {"schema":1,"runs":{}},exclusive=True)
    existing=cp.manifest["chunks"].get("phase1-run-settings")
    if resume is not None and bool(existing)!=bool(resume):
        raise RuntimeError("RESUMEと保存済みrunの有無が不一致")
    storage.claim()
    api=ManagedAPI(OpenAI(api_key=api_key,max_retries=0),cp,budget_usd=api_budget,standard_limiter=std)
    scheduler=BatchScheduler(api,queued_input_token_limit=queue_limit,max_active_batches=max_active_batches,
                             external_queued_tokens=external_tokens)
    p=Phase1(cp,api,scheduler,step,mode)
    p.cache_dir=root/"cache"/safe_id(run_id)
    p.cache_dir.mkdir(parents=True,exist_ok=True)
    frozen={"scope":scope,"model_size":model_size,"models":config("models"),"code_commit":code_commit,
            "api_budget_usd":api_budget,"queue_limit":queue_limit,"config_sha256":config_digest(),"api_mode":mode,"storage_mode":"sqlite-git-v1"}
    if existing:
        if p.get("phase1-run-settings")!=frozen:
            raise RuntimeError("run設定の変更は禁止")
    else:
        env={"python":platform.python_version(),"packages":{}}
        for name in ("openai","requests","torch","transformers","sentence-transformers","numpy","pandas"):
            try: env["packages"][name]=importlib.metadata.version(name)
            except importlib.metadata.PackageNotFoundError: pass
        cp.save("phase1-run-settings","01_concept_candidates",{"data.json":json_bytes(frozen),"environment.json":json_bytes(env)})
    print("保存先:",storage.directory,flush=True)
    return p
