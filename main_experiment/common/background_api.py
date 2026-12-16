"""v0.100 2h Background Responses transport. Durable single-writer checkpoints."""
import math
import time
from .batch_api_client import ManagedAPI, _rows, _dump, _jsonl, COLLECTED, BudgetExceeded
from .validation import sha256, json_bytes
from .structured_outputs import provider_text,validate_intent

ACTIVE={"queued","in_progress"}
TERMINAL={"completed","failed","incomplete","cancelled","expired"}
AMBIGUOUS={"submitting","creating","uploading"}
MAIN_RUN="v0100-bg-main-001"
RETRY_BASE_SECONDS=30
RETRY_MAX_SECONDS=900

def retrieval_error(exc):
    """Only failed GET operations are retryable. Never retry a paid POST."""
    from openai import APIConnectionError
    status=getattr(exc,"status_code",None)
    if isinstance(exc,APIConnectionError) or status in {404,408,409,429} or (
            isinstance(status,int) and 500<=status<=599):
        return {"type":type(exc).__name__,"http_status":status}
    return None

class BackgroundAPI(ManagedAPI):
    def _publish_submission_boundary(self):
        # This run can be resumed on another Mac. A paid POST is prohibited
        # until its input, reservation and submitting state are remote-durable.
        if self.cp.manifest["run_id"]==MAIN_RUN and self.cp.manifest["mode"]=="main":
            storage=self.cp.storage
            if not getattr(storage,"buffered",False):
                raise RuntimeError("formal Background run requires SQLite/Git")
            storage.sync(force=True)

    def prepare_one(self,job_id,step,request):
        if getattr(self,"saved_only",False) is True:
            raise RuntimeError("M019 saved-only: API operation forbidden")
        r=dict(request)
        # Official count is attempted for identical model/input. Until verified
        # against actual provider usage, retain the larger conservative bound.
        try:
            kwargs={"model":self.settings["model"],"input":r["prompt"]}
            if r.get("structured") is not None: kwargs["text"]=provider_text(r["structured"])
            n=self.client.responses.input_tokens.count(**kwargs).input_tokens
            if isinstance(n,bool) or not isinstance(n,int) or n<=0:
                raise ValueError("invalid input count")
            r["official_input_tokens"]=n
            r["input_upper"]=max(n,r["input_upper"])
        except Exception as exc:
            print("入力計数は保守的上限にフォールバック:",type(exc).__name__,flush=True)
            r["official_input_tokens"]=None
        return self.prepare(job_id,step,[r],mode="background")

    def _meta(self,job):
        return {"job_id":job["job_id"],"run_id":self.cp.manifest["run_id"],"input_sha256":job["input_sha256"]}

    def _check_response(self,job,obj):
        if not isinstance(obj.get("id"),str) or not obj["id"]:
            raise RuntimeError("Background response IDなし")
        if job.get("response_id") and job["response_id"]!=obj["id"]:
            raise RuntimeError("Background response ID不一致")
        if any((obj.get("metadata") or {}).get(k)!=v for k,v in self._meta(job).items()):
            raise RuntimeError("Background metadata不一致。自動再送禁止")
        if obj.get("status") not in ACTIVE|TERMINAL:
            raise RuntimeError("未知のBackground状態。自動再送禁止")

    def _attach(self,job,obj):
        self._check_response(job,obj)
        recovering="retrieve_retry_at" in job
        if recovering:
            for key in ("retrieve_retry_at","retrieve_failures","retrieve_error"):
                job.pop(key,None)
        if recovering or job.get("response_id")!=obj["id"] or job["status"]!=obj["status"]:
            job.update(response_id=obj["id"],status=obj["status"])
            job=self._event(job,{"response.json":json_bytes(obj)})
        if job["status"] in TERMINAL:
            return self._finish_response(job,obj)
        return job

    def _finish_response(self,job,obj):
        self._check_response(job,obj)
        cid=job["request_ids"][0]
        raw=_jsonl([{"custom_id":cid,"response":{"status_code":200,"body":obj},"error":None}])
        done=self._finish(job,raw,b"")
        # Detect violation only after durable collection; no further paid sends.
        u=obj.get("usage") or {}
        b=job["bounds"][cid]
        if u.get("input_tokens",0)>b["input"] or u.get("output_tokens",0)>b["output"]:
            raise RuntimeError("実使用量が予約上限を超過。保存済み結果・予算を確認")
        return done

    def submit(self,job_id):
        if getattr(self,"saved_only",False) is True:
            raise RuntimeError("M019 saved-only: API operation forbidden")
        job=self._job(job_id)
        if job["mode"]!="background" or job["status"]!="prepared":
            raise RuntimeError("未送信Background以外は送信しない")
        self._ensure_capacity()
        row=_rows(self._read_artifact(job["input_path"],job["input_sha256"]))[0]
        body=dict(row["body"])
        self._check_saved_schema(job,row)
        # SDK compatibility: use extra_body for recently introduced field.
        options=body.pop("background_options")
        job["status"]="submitting"
        job=self._event(job)
        self._publish_submission_boundary()
        try:
            obj=_dump(self.client.responses.create(**body,metadata=self._meta(job),extra_body={"background_options":options}))
        except Exception as exc:
            if getattr(exc,"status_code",None) in {400,401,403,404,422,429}:
                # HTTP rejection is definitive, but no automatic retry or silent fallback.
                errors=_jsonl([{"custom_id":row["custom_id"],"response":None,"error":{"code":"http_rejected","status_code":exc.status_code}}])
                self._finish(job,b"",errors)
                self._publish_submission_boundary()
                raise RuntimeError("Background API拒否 HTTP "+str(exc.status_code)+"。枠・権限・設定を確認") from None
            raise RuntimeError("Background送信結果不明。管理画面のresponse IDを照合。自動再送しない") from None
        result=self._attach(job,obj)
        self._publish_submission_boundary()
        return result

    def poll(self,job_id):
        if getattr(self,"saved_only",False) is True:
            raise RuntimeError("M019 saved-only: API operation forbidden")
        job=self._job(job_id)
        if job["status"]==COLLECTED: return job
        if job["status"] not in ACTIVE|TERMINAL or not job.get("response_id"):
            raise RuntimeError("保存済みresponse IDなし。手動照合が必要")
        # GET is safe to repeat with the exact stored Response ID. Do not
        # release its reservation, mark it failed, or enqueue a new request.
        now=time.time()
        if job.get("retrieve_retry_at",0)>now:
            return job
        try:
            obj=_dump(self.client.with_options(timeout=20,max_retries=0).responses.retrieve(job["response_id"]))
        except Exception as exc:
            error=retrieval_error(exc)
            if error is None:
                raise
            failures=job.get("retrieve_failures",0)+1
            delay=min(RETRY_MAX_SECONDS,RETRY_BASE_SECONDS*2**min(failures-1,5))
            if error["http_status"]==404:
                # The ID may be unavailable/expired or from another project.
                # Keep it reserved; no automatic recreation even after 404s.
                delay=RETRY_MAX_SECONDS
            headers=getattr(getattr(exc,"response",None),"headers",{})
            try:
                retry_after=float(headers.get("retry-after",0))
                if math.isfinite(retry_after):
                    delay=max(delay,retry_after)
            except (AttributeError,TypeError,ValueError):
                pass
            job.update(retrieve_failures=failures,retrieve_retry_at=time.time()+delay,retrieve_error=error)
            saved=self._event(job)
            print(f"Background GET保留: {job_id} / {error['type']} / {delay}s後に同一ID再確認（{failures}回目）",flush=True)
            return saved
        return self._attach(job,obj)

    def collect(self,job_id):
        if getattr(self,"saved_only",False) is True:
            raise RuntimeError("M019 saved-only: API operation forbidden")
        return self.poll(job_id)

    def attach_response(self,job_id,response_id):
        if getattr(self,"saved_only",False) is True:
            raise RuntimeError("M019 saved-only: API operation forbidden")
        job=self._job(job_id)
        if job["mode"]!="background" or job["status"]!="submitting" or job.get("response_id"):
            raise RuntimeError("送信結果不明のBackgroundジョブのみ復旧可能")
        obj=_dump(self.client.responses.retrieve(response_id))
        if obj.get("id")!=response_id:
            raise RuntimeError("response ID不一致")
        result=self._attach(job,obj)
        self._publish_submission_boundary()
        return result

class BackgroundScheduler:
    def __init__(self,manager,*,queued_input_token_limit,external_queued_tokens=0,clock=time.monotonic,wall_clock=time.time):
        self.manager=manager
        self.cp=manager.cp
        self.settings=manager.settings["background"]
        self.limit=int(queued_input_token_limit)
        self.external=int(external_queued_tokens)
        if not 0<self.limit<=200000 or not 0<=self.external<self.limit:
            raise ValueError("待機枠設定が不正")
        self.cap=max(0,min(self.settings["max_local_input_tokens"],math.floor(self.limit*self.settings["headroom_fraction"]))-self.external)
        if self.cap<=0: raise ValueError("使用可能待機枠がない")
        self.clock=clock
        self.wall_clock=wall_clock
        self.last_poll={}
        self.max_active=None
        self.poll_cursor=0

    @staticmethod
    def _tokens(job):
        return sum(v["input"] for v in job["bounds"].values())

    def snapshot(self):
        jobs=list(self.manager.jobs.values())
        bg=[j for j in jobs if j["mode"]=="background"]
        active=[j for j in bg if j["status"] in ACTIVE|AMBIGUOUS]
        prepared=[j for j in bg if j["status"]=="prepared"]
        terminal=[j for j in bg if j["status"] in TERMINAL]
        used=sum(self._tokens(j) for j in active)
        return {"active":len(active),"max_active":None,"queued":len(prepared),"terminal_uncollected":len(terminal),
                "provider_queued":sum(j["status"]=="queued" for j in bg),"provider_running":sum(j["status"]=="in_progress" for j in bg),
                "collected":sum(j["status"]==COLLECTED for j in bg),
                "retrieve_deferred":sum("retrieve_retry_at" in j for j in active+terminal),
                "ambiguous_ids":[j["job_id"] for j in jobs if j["status"] in AMBIGUOUS],
                "active_input_upper":used,"available_input_upper":max(0,self.cap-used),
                "configured_token_limit":self.limit,"local_token_cap":self.cap,"external_queued_tokens":self.external}

    def tick(self,*,submit=False):
        actions={"route":"background","collected":[],"polled":[],"submitted":[],"blocked":[]}
        now=self.clock()
        wall_now=self.wall_clock()
        eligible=[j for j in self.manager.jobs.values() if j["mode"]=="background" and j["status"] in ACTIVE|TERMINAL
                  and j.get("retrieve_retry_at",0)<=wall_now
                  and (j["status"] in TERMINAL or now-self.last_poll.get(j["job_id"],-1e12)>=self.settings["poll_interval_seconds"])]
        # Poll oldest/never-checked first; no starvation when active jobs exceed the per-tick cap.
        eligible.sort(key=lambda j:(j["status"] not in TERMINAL,self.last_poll.get(j["job_id"],-1),j["job_id"]))
        for j in eligible[:self.settings["max_polls_per_tick"]]:
            jid=j["job_id"]
            done=self.manager.poll(jid)
            self.last_poll[jid]=self.clock()
            actions["polled"].append(jid)
            if done["status"]==COLLECTED: actions["collected"].append(jid)
        return {**actions,"queue":self.snapshot()}

    def _unresolved_failures(self):
        from .production_server_retry import unresolved
        return unresolved(self.manager.jobs)

    def fill(self,step,requests):
        actions={"route":"background","submitted":[],"blocked":[]}
        if self.snapshot()["ambiguous_ids"]:
            return {**actions,"blocked":["manual_reconciliation_required"],"queue":self.snapshot()}
        if self._unresolved_failures():
            if not self.snapshot()["active"] and not self.snapshot()["terminal_uncollected"]:
                raise RuntimeError("保存済みの失敗・結果不明ジョブを確認してください")
            return {**actions,"blocked":["failed_or_unknown_result"],"queue":self.snapshot()}
        prepared=[j for j in self.manager.jobs.values() if j["mode"]=="background" and j["status"]=="prepared" and j["step_id"]==step]
        items=[(j["job_id"],None,self._tokens(j)) for j in prepared]
        items.extend(("bg-"+sha256((step+"|"+r["custom_id"]).encode())[:32],r,r["input_upper"]) for r in requests)
        attempted=0
        for jid,r,tokens in items:
            if attempted>=self.settings["max_submits_per_tick"]: break
            if tokens>self.cap:
                raise RuntimeError("単一入力が待機枠を超過")
            if tokens>self.snapshot()["available_input_upper"]: continue
            attempted+=1
            try:
                if r is not None:
                    j=self.manager.prepare_one(jid,step,r)
                    tokens=self._tokens(j)
                    if tokens>self.cap:
                        raise RuntimeError("計数後の単一入力が待機枠を超過")
                    if tokens>self.snapshot()["available_input_upper"]: continue
                result=self.manager.submit(jid)
            except BudgetExceeded:
                actions["blocked"].append("budget")
                if not self.snapshot()["active"] and not self.snapshot()["terminal_uncollected"]:
                    raise
                break
            actions["submitted"].append(jid)
            self.last_poll[jid]=self.clock()
            if result.get("retryable_ids") or result.get("unknown_ids"): break
        return {**actions,"queue":self.snapshot()}
