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
from .transport_policy import record_transport,select_route,convert_unsent_standard
from .response_validation import strict_json,quarantine_record,ResponseValidationError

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
    return strict_json(text)

from .structured_outputs import from_prompt,validate_intent,validate_structured_text

def request(cid,prompt,max_output=6000,structured=False):
    return make_request(cid,prompt,max_output_tokens=max_output,input_token_upper_bound=len(prompt.encode())+256,structured=from_prompt(cid,prompt) if structured else None)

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
        actions={} if getattr(self,"saved_only",False) else self.scheduler.tick(submit=False)
        self.refresh_index()
        return actions

    def refresh_index(self):
        self.index={}
        for jid,j in self.api.jobs.items():
            if j["step_id"]==self.step:
                for cid in j["request_ids"]:
                    self.index.setdefault(cid,[]).append(jid)

    def result(self,cid,prompt,max_output=6000):
        policy=self.get("structured-output-policy-v1") if "structured-output-policy-v1" in self.cp.manifest.get("chunks",{}) else None
        enabled=policy=={"enabled":True,"version":"v1","approval_id":"M018"}
        if policy is not None and not enabled: raise RuntimeError("structured policy mismatch")
        from .production_semantic_retry import resolve,verify_retry_intent
        logical=cid
        cid,attempt=resolve(self,cid)
        req=request(cid,prompt,max_output,structured=enabled)
        verify_retry_intent(self,logical,cid,attempt,req)
        jobs=self.index.get(cid,[])
        if not jobs:
            if getattr(self,"saved_only",False):
                self.blocked.append("M019 new response required: "+cid)
                return None
            self.wanted[cid]=req
            return None
        # 最新の再試行のみ評価。既存IDの条件変更はコードcommitと設定で禁止。
        leaves=[j for j in jobs if not any(self.api.jobs[k].get("parent_job")==j for k in jobs)]
        if len(leaves)!=1:
            raise RuntimeError("requestの再試行系統が不正")
        jid=leaves[0]
        j=self.api.jobs[jid]
        if getattr(self,"saved_only",False):
            from .batch_api_client import _rows
            saved=_rows(self.api._read_artifact(j["input_path"],j["input_sha256"]))
            if len(saved)!=1 or saved[0]["custom_id"]!=cid or saved[0]["body"]!=self.api._request_body(req,j["mode"]) or j["status"]!=COLLECTED or enabled or j.get("structured"):
                raise RuntimeError("M019 saved request intent mismatch")
        if enabled or j.get("structured"):
            if j.get("structured",{}).get(cid)!=req.get("structured") or not enabled:
                raise RuntimeError("saved schema intent mismatch")
            from .batch_api_client import _rows
            saved=[r for r in _rows(self.api._read_artifact(j["input_path"],j["input_sha256"])) if r["custom_id"]==cid]
            if len(saved)!=1 or saved[0]["body"]!=self.api._request_body(req,j["mode"]):
                raise RuntimeError("saved request intent mismatch")
            validate_intent(req["structured"],saved[0]["body"])
        if j["status"]!=COLLECTED:
            if j["status"] in {"creating","uploading","submitting"}:
                self.blocked.append("manual reconciliation: "+jid)
            return None
        if jid not in self.results_cache:
            self.results_cache[jid]={r["custom_id"]:r for r in self.api.results(jid)}
        row=self.results_cache[jid][cid]
        if row["status"]!="success":
            # Only an explicitly migrated formal run may prepare a retry.
            from .production_server_retry import prepare_server_retry
            if (self.cp.manifest.get("run_id")=="v0100-bg-main-001"
                    and self.step=="02_probe_text_generation" and self.mode=="background"
                    and not getattr(self,"saved_only",False)
                    and self.cp.manifest.get("transport_history",[])
                    and self.cp.manifest["transport_history"][-1].get("approval")=="researcher-02-server-retry"
                    and row["status"]=="failed"):
                try:
                    prepare_server_retry(self.api,jid)
                except (RuntimeError,ValueError) as exc:
                    self.blocked.append("server retry refused: "+str(exc))
                    return None
                self.refresh_index()
                return None
            self.blocked.append(row["status"]+": "+cid+" / "+jid)
            return None
        if enabled:
            try: validate_structured_text(row["text"],req["structured"])
            except (ValueError,TypeError,KeyError) as exc:
                self.quarantine(cid,row["text"],exc,kind=req["structured"]["kind"])
                raise
        return row["text"]

    def quarantine(self,cid,text,error,*,kind=None):
        """Append immutable diagnostic; do not queue or resend the request."""
        record=quarantine_record(cid,text,error,kind=kind)
        key="quarantine-"+sha256(json_bytes([cid,record["raw_response_sha256"],record["validation_version"]]))[:32]
        if not self.exists(key):
            self.put(key,record,extra={"raw_response.txt":text.encode("utf-8")})
        # Preserve staged valid results and the diagnostic before stopping.
        self.flush()
        self.blocked.append("semantic quarantine: "+cid)
        return key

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
        if getattr(self,"saved_only",False):
            return {"route":"saved_only","blocked":list(self.blocked),"submitted":[],"preparation_stopped":True}
        # 入力は保存済み依存成果物からのみ作成される。全件を一括投入せず空き枠を補充。
        reqs=[r for _,r in sorted(self.wanted.items()) if r["custom_id"] not in self.index]
        # M020: elapsed time is telemetry only; all other gates remain.
        if not submit or self.blocked:
            return {"blocked":list(self.blocked),"queue":self.scheduler.snapshot()}
        if self.scheduler.snapshot()["ambiguous_ids"]:
            return {"blocked":["API結果不明。管理画面との照合が必要"]}
        if self.mode=="background":
            return self.scheduler.fill(self.step,reqs)
        prepared=[(jid,j) for jid,j in self.api.jobs.items()
                  if j["step_id"]==self.step and j["mode"]=="standard" and j["status"]=="prepared"]
        route=select_route(self.mode,self.api.standard_limiter,len(reqs)+len(prepared))
        if route=="batch":
            for jid,_ in prepared:
                convert_unsent_standard(self.api,jid)
            if reqs or prepared:
                print(f"Batch投入準備: 未登録 {len(reqs)} 件 / 未送信方式変更 {len(prepared)} 件",flush=True)
        if route=="standard":
            actions={"standard_completed":[],"standard_wait_seconds":0,"route":route}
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
            return {**self.scheduler.tick(submit=not self.blocked),**actions}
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
        return {**self.scheduler.tick(submit=True),"route":route}

def p_mode_mismatch(cp,mode):
    return any(j["mode"]!=mode for j in cp.manifest.get("api_jobs",{}).values()) or any(v!=mode for v in cp.manifest.get("transport_policy",{}).values())

def is_m019_migrated(stored):
    # Transport chunk IDs are sequence numbers within each run, not globally
    # unique migration identifiers. The formal run also has policy-0005.
    from .m019_migration import RUN, EVENT
    return bool(stored and stored.get("run_id")==RUN and stored.get("mode")=="test" and EVENT in stored.get("chunks",{}))

def open_phase(*,run_id,code_commit,step,mode,model_size,resume,scope,api_budget,
               max_active_batches,queue_limit,external_tokens,confirmed_idle,ledger_dir,
               github_token,api_key,run_mode="test",exclusive_standard=False,allow_transport_upgrade=False,
               storage_mode="sqlite-git-v1",confirm_single_writer=False,m013_approval=None,m014_approval=None,m015_approval=None,m019_approval=None,m019_target=None,saved_only=False,m020_execution_approval=None,
               resilience_upgrade=False,takeover=False,legacy_source_synced=False,server_retry_approval=None):
    from .production_server_retry_migration import APPROVAL as SERVER_RETRY_APPROVAL, OLD as SERVER_RETRY_OLD, migrate as migrate_server_retry
    if server_retry_approval is not None and server_retry_approval != SERVER_RETRY_APPROVAL:
        raise RuntimeError("server retry approval mismatch")
    from .production_resilience import (RUN as RES_RUN, OLD as RES_OLD, CAPACITY_OLD as RES_CAPACITY_OLD,
                                        CAPACITY_APPROVAL, STEP as RES_STEP, upgraded, verify_code,
                                        verify_capacity_code, migrate as migrate_resilience)
    if resilience_upgrade or takeover or legacy_source_synced:
        if (not resilience_upgrade or run_id!=RES_RUN or step!=RES_STEP or mode!="background" or
                run_mode!="main" or storage_mode!="sqlite-git-v1" or not confirm_single_writer or
                resume is not True or api_budget!=20 or allow_transport_upgrade or saved_only or
                any(v is not None for v in (m013_approval,m014_approval,m015_approval,m019_approval,m020_execution_approval)) or
                (legacy_source_synced and not takeover)):
            raise RuntimeError("正式02の耐障害性更新・引継ぎ設定が不一致")
    from .m019_migration import RUN as M019_RUN, STEP as M019_STEP, EVENT as M019_EVENT
    if m019_approval is not None or saved_only or m020_execution_approval is not None:
        if (m019_approval!="M019" or m019_target!=code_commit or (saved_only==(m020_execution_approval is not None)) or
            (m020_execution_approval is not None and m020_execution_approval!="M020-EXECUTE") or
            run_id!=M019_RUN or step!=M019_STEP or mode!="background" or run_mode!="test" or
            storage_mode!="sqlite-git-v1" or not confirm_single_writer or resume is not True or
            allow_transport_upgrade or any(x is not None for x in (m013_approval,m014_approval,m015_approval)) or api_budget!=1):
            raise RuntimeError("M019 approval/recovery settings mismatch")
    from openai import OpenAI
    root=Path(ledger_dir)
    if not re.fullmatch(r"[a-f0-9]{40}",code_commit):
        raise ValueError("固定コードcommitが必要")
    if mode not in {"batch","standard","auto","background"} or run_mode not in {"test","main"}:
        raise ValueError("mode")
    if model_size!="0.5B":
        raise ValueError("Phase 1は固定revisionの0.5Bのみ")
    limiter=RateLimiter(root/"github.json",confirmed_idle=confirmed_idle)
    std=StandardLimiter(root/"openai-standard.json",confirmed_idle=confirmed_idle)
    s=config("experiment")["storage"]
    if storage_mode=="github-checkpoint-v1":
        if config("experiment")["protocol"]!="0.100" or not run_id.startswith("v0100-") or mode!="batch" or allow_transport_upgrade:
            raise RuntimeError("GitHub直接保存はv0.100の新規Batch run専用")
        if not confirm_single_writer:
            raise RuntimeError("前のColab/ローカル実行を停止したことを確認してください")
        print("GitHubの永続チェックポイントを確認中",flush=True)
        storage=GitHubStorage(s["repository"],github_token,limiter,branch=s["branch"])
        run_root="main_experiment/runs/"+safe_id(run_id)
        head=storage.head()
        raw_manifest=storage.read_bytes(run_root+"/manifest.json",ref=head,missing_ok=True)
        guard_path=run_root+"/writer.json"
        guard=storage.read_bytes(guard_path,ref=head,missing_ok=True)
        marker={"schema":1,"storage_mode":"github-checkpoint-v1"}
        if guard is None:
            if raw_manifest is not None or resume is True:
                raise RuntimeError("既存runの保存方式を変更できません。01から新しいrun IDを使ってください")
            storage.commit_batch({guard_path:json_bytes(marker)},expected_head=head,message="Claim GitHub checkpoint run "+run_id)
        elif json.loads(guard)!=marker:
            raise RuntimeError("旧ローカルrunのwriterが存在します。別run IDを使用してください")
    elif storage_mode=="sqlite-git-v1":
        if is_colab():
            raise RuntimeError("SQLite方式には永続ディスクが必要です。Colabでは --storage github を使用")
        print("ローカル保存を復元・GitHub同期状態を確認中",flush=True)
        storage=LocalStorage(root/"storage"/safe_id(run_id),s["repository"],github_token,limiter,run_id,branch=s["branch"],takeover=takeover)
        raw_manifest=storage.read_bytes(storage.manifest_path,missing_ok=True)
    else:
        raise ValueError("unknown storage mode")
    stored=json.loads(raw_manifest) if raw_manifest is not None else None
    prior_code=stored["code_commit"] if stored else code_commit
    capacity_migration=bool(resilience_upgrade and stored and prior_code==RES_CAPACITY_OLD
                            and code_commit!=prior_code and upgraded(stored))
    resilience_migration=bool(resilience_upgrade and stored and
                              ((prior_code==RES_OLD and code_commit!=RES_OLD) or capacity_migration))
    if resilience_upgrade:
        if not stored or (not resilience_migration and (prior_code!=code_commit or not upgraded(stored))):
            raise RuntimeError("正式02の元コード・移行履歴が不一致")
        verify_code(code_commit)
        if capacity_migration or any(e.get("approval")==CAPACITY_APPROVAL for e in stored.get("transport_history",[])):
            verify_capacity_code(code_commit)
    if takeover and not upgraded(stored) and not legacy_source_synced:
        raise RuntimeError("旧版は送信がGitHub未同期の可能性があります。前端末で新版を開始するか、前端末の全保存を確認してから引き継いでください")
    if is_m019_migrated(stored) and not saved_only and m020_execution_approval is None:
        raise RuntimeError("M019 migrated run requires saved-only recovery")
    if m020_execution_approval is not None and not is_m019_migrated(stored):
        raise RuntimeError("M020 execution requires completed M019 migration")
    if saved_only and stored is None:
        raise RuntimeError("M019 existing run required")
    if m013_approval is not None:
        from .m013_migration import RUN, DECISION
        if (m013_approval!=DECISION or run_id!=RUN or mode!="background" or run_mode!="test" or
            step!="01_concept_candidates" or storage_mode!="sqlite-git-v1" or not confirm_single_writer or
            allow_transport_upgrade or stored is None):
            raise RuntimeError("M013承認対象外")
    if m014_approval is not None:
        from .m014_migration import RUN, DECISION, STEP
        if (m014_approval!=DECISION or run_id!=RUN or mode!="background" or run_mode!="test" or
            step!=STEP or storage_mode!="sqlite-git-v1" or not confirm_single_writer or
            allow_transport_upgrade or m013_approval is not None or stored is None):
            raise RuntimeError("M014承認対象外")
    if m015_approval is not None:
        from .m015_migration import RUN, DECISION, STEP
        if (m015_approval!=DECISION or run_id!=RUN or mode!="background" or run_mode!="test" or
            step!=STEP or storage_mode!="sqlite-git-v1" or not confirm_single_writer or
            allow_transport_upgrade or m013_approval is not None or m014_approval is not None or stored is None):
            raise RuntimeError("M015承認対象外")
    from .production_count_recovery import RUN as COUNT_RUN, OLD as COUNT_OLD, migrate as migrate_count
    count_migration = (run_id==COUNT_RUN and prior_code==COUNT_OLD and prior_code!=code_commit and step=="01_concept_candidates" and mode=="background" and run_mode=="main" and storage_mode=="sqlite-git-v1" and confirm_single_writer and api_budget==20 and not saved_only and not allow_transport_upgrade and all(v is None for v in (m013_approval,m014_approval,m015_approval,m019_approval,m020_execution_approval)))
    from .production_probe_recovery import OLD as PROBE_OLD, migrate as migrate_probe
    probe_migration = (run_id==COUNT_RUN and prior_code==PROBE_OLD and prior_code!=code_commit and step=="02_probe_text_generation" and mode=="background" and run_mode=="main" and storage_mode=="sqlite-git-v1" and confirm_single_writer and api_budget==20 and not saved_only and not allow_transport_upgrade and all(v is None for v in (m013_approval,m014_approval,m015_approval,m019_approval,m020_execution_approval)))
    from .production_semantic_retry import OLD as SEMANTIC_OLD, migrate as migrate_semantic
    semantic_migration = (run_id==COUNT_RUN and prior_code==SEMANTIC_OLD and prior_code!=code_commit and step=="02_probe_text_generation" and mode=="background" and run_mode=="main" and storage_mode=="sqlite-git-v1" and confirm_single_writer and api_budget==20 and not saved_only and not allow_transport_upgrade and all(v is None for v in (m013_approval,m014_approval,m015_approval,m019_approval,m020_execution_approval)))
    server_retry_migration = (
        server_retry_approval == SERVER_RETRY_APPROVAL
        and prior_code == SERVER_RETRY_OLD and prior_code != code_commit
        and run_id == "v0100-bg-main-001" and step == "02_probe_text_generation"
        and mode == "background" and run_mode == "main"
        and storage_mode == "sqlite-git-v1" and confirm_single_writer
        and resume is True and api_budget == 20 and not saved_only
        and not allow_transport_upgrade and not resilience_upgrade
        and all(v is None for v in (m013_approval,m014_approval,m015_approval,m019_approval,m020_execution_approval))
    )
    if server_retry_approval is not None and not (server_retry_migration or
            (prior_code == code_commit and run_id == "v0100-bg-main-001")):
        raise RuntimeError("server retry only supports approved migration or exact-code resume")
    if prior_code!=code_commit and not server_retry_migration and not resilience_migration and not count_migration and not probe_migration and not semantic_migration and not allow_transport_upgrade and m013_approval is None and m014_approval is None and m015_approval is None and m019_approval is None:
        raise RuntimeError("固定コードcommitが不一致。承認済み移行設定を確認")
    # Validate resume intent before claiming; claim may advance the local revision.
    has_settings=bool(stored and stored.get("chunks",{}).get("phase1-run-settings"))
    if resume is not None and has_settings!=bool(resume):
        raise RuntimeError("RESUMEと保存済みrunの有無が不一致")
    if storage_mode=="sqlite-git-v1":
        storage.claim()
    cp=Checkpoint(storage,run_id,code_commit=prior_code,config_sha256=config_digest(),mode=run_mode)
    if mode in {"standard","auto"}:
        if not exclusive_standard:
            raise RuntimeError("通常APIは他run/外部サービスの同モデル利用がないことを明示確認")
        from .dashboard import REGISTRY
        raw=storage.read_bytes(REGISTRY,ref=cp.head,missing_ok=True)
        std.restore_registry(json.loads(raw) if raw else {"schema":1,"runs":{}},exclusive=True)
    existing=cp.manifest["chunks"].get("phase1-run-settings")
    if resume is not None and bool(existing)!=bool(resume):
        raise RuntimeError("RESUMEと保存済みrunの有無が不一致")
    if (storage_mode=="github-checkpoint-v1" or mode=="background") and step=="02_probe_text_generation" and cp.manifest.get("steps",{}).get("01_concept_candidates",{}).get("status")!="completed":
        raise RuntimeError("01の完了・GitHub保存が必要")
    if mode=="background":
        if config("experiment")["protocol"]!="0.100" or storage_mode!="sqlite-git-v1" or allow_transport_upgrade:
            raise RuntimeError("Backgroundは新版・ローカル・新run専用")
        if existing and p_mode_mismatch(cp,mode):
            raise RuntimeError("既存runの方式変更禁止")
        from .background_api import BackgroundAPI, BackgroundScheduler
        if saved_only or m020_execution_approval is not None:
            from .m019_migration import SavedOnlyClient
            client=SavedOnlyClient()
        else:
            client=OpenAI(api_key=api_key,max_retries=0,timeout=60)
        api=BackgroundAPI(client,cp,budget_usd=api_budget,standard_limiter=std)
        api.saved_only=saved_only or m020_execution_approval is not None
        scheduler=BackgroundScheduler(api,queued_input_token_limit=queue_limit,external_queued_tokens=external_tokens)
    else:
        api=ManagedAPI(OpenAI(api_key=api_key,max_retries=0),cp,budget_usd=api_budget,standard_limiter=std)
        scheduler=BatchScheduler(api,queued_input_token_limit=queue_limit,max_active_batches=max_active_batches,
                                 external_queued_tokens=external_tokens)
    p=Phase1(cp,api,scheduler,step,mode)
    p.cache_dir=root/"cache"/safe_id(run_id)
    p.cache_dir.mkdir(parents=True,exist_ok=True)
    frozen={"scope":scope,"model_size":model_size,"models":config("models"),"code_commit":code_commit,
            "api_budget_usd":api_budget,"queue_limit":queue_limit,"config_sha256":config_digest(),"api_mode":mode,"storage_mode":storage_mode}
    if existing:
        cp.verify("phase1-run-settings")
        original=p.get("phase1-run-settings")
        # Immutable original settings preserve initial code/API mode. Only transport has a separate history.
        expected={**frozen,"code_commit":original["code_commit"],"api_mode":original["api_mode"]}
        if original!=expected or (mode=="background" and original["api_mode"]!=mode) or (original["api_mode"]=="background" and mode!=original["api_mode"]):
            raise RuntimeError("研究条件・予算等のrun設定の変更は禁止")
        if prior_code!=original["code_commit"]:
            history=cp.manifest.get("transport_history",[])
            if not history or history[0]["from_code"]!=original["code_commit"] or history[-1]["to_code"]!=prior_code:
                raise RuntimeError("コード移行履歴の不一致")
        if server_retry_migration:
            changed=migrate_server_retry(p,code_commit,raw=raw_manifest,original=original)
        elif resilience_migration:
            changed=migrate_resilience(cp,code_commit)
        elif count_migration:
            changed=migrate_count(p,code_commit,raw=raw_manifest,original=original)
        elif probe_migration:
            changed=migrate_probe(p,code_commit,raw=raw_manifest,original=original)
        elif semantic_migration:
            changed=migrate_semantic(p,code_commit,raw=raw_manifest,original=original)
        elif m020_execution_approval is not None:
            from .m019_migration import authorize_execution
            authorize_execution(p,code_commit,approval=m020_execution_approval)
            storage.sync(force=True)
            api.client=OpenAI(api_key=api_key,max_retries=0,timeout=60)
            api.saved_only=False
            p.saved_only=False
            changed=False
        elif saved_only:
            from .m019_migration import migrate, resume as resume_m019, repair_migrated_run
            if M019_EVENT in cp.manifest["chunks"]:
                if prior_code!=code_commit:
                    changed=repair_migrated_run(p,code_commit,approved_target=m019_target,raw=raw_manifest)
                else:
                    resume_m019(p,code_commit)
                    changed=False
            else:
                changed=migrate(p,code_commit,approval=m019_approval,approved_target=m019_target,raw=raw_manifest)
            storage.sync(force=True)
        elif m013_approval is not None and prior_code!=code_commit:
            from .m013_migration import migrate
            changed=migrate(cp,code_commit,approval=m013_approval,original=original)
        elif m014_approval is not None and prior_code!=code_commit:
            from .m014_migration import migrate
            changed=migrate(cp,code_commit,approval=m014_approval,original=original)
        elif m015_approval is not None and prior_code!=code_commit:
            from .m015_migration import migrate
            changed=migrate(cp,code_commit,approval=m015_approval,original=original)
        else:
            if m015_approval is not None:
                h=cp.manifest.get("transport_history",[])
                if len(h)!=4 or h[3].get("approval")!="M015" or h[3]["to_code"]!=code_commit:
                    raise RuntimeError("M015移行済み履歴不一致")
            if m014_approval is not None:
                h=cp.manifest.get("transport_history",[])
                if len(h)<3 or h[2].get("approval")!="M014" or h[2]["to_code"]!=code_commit:
                    raise RuntimeError("M014移行済み履歴不一致")
            if m013_approval is not None:
                h=cp.manifest.get("transport_history",[])
                if len(h)!=2 or h[-1].get("approval")!="M013" or h[-1]["to_code"]!=code_commit:
                    raise RuntimeError("M013移行済み履歴不一致")
            changed=record_transport(cp,step=step,mode=mode,new_code=code_commit,
                                     allow_upgrade=allow_transport_upgrade,initial_mode=original["api_mode"])
        if (m013_approval is not None or m014_approval is not None or m015_approval is not None) and getattr(storage,"buffered",False):
            storage.sync(force=True)
        if changed:
            if getattr(storage,"buffered",False): storage.sync(force=True)
            print("API方式の選択を記録・同期:",mode,flush=True)
    else:
        env={"python":platform.python_version(),"packages":{}}
        for name in ("openai","requests","torch","transformers","sentence-transformers","numpy","pandas"):
            try: env["packages"][name]=importlib.metadata.version(name)
            except importlib.metadata.PackageNotFoundError: pass
        cp.save("phase1-run-settings","01_concept_candidates",{"data.json":json_bytes(frozen),"environment.json":json_bytes(env)})
        record_transport(cp,step=step,mode=mode,new_code=code_commit,initial_mode=mode)
        if getattr(storage,"buffered",False): storage.sync(force=True)
    print("保存先:",storage.directory if getattr(storage,"buffered",False) else "GitHub "+cp.root,flush=True)
    return p
