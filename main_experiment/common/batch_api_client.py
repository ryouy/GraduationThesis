"""通常／Batch APIの共通ジョブ管理。課金を伴う操作は実行前にGitHubへ記録。
本番の文章生成・監査はこの入口を使う。実APIの接続試験は別途実施する。
"""
import json
import math
from copy import deepcopy
from .validation import config, safe_id, sha256, json_bytes
from .logging_utils import utc_now
from .api_client import BudgetExceeded
from .structured_outputs import checked_descriptor,provider_text,upper_bound,validate_intent,check_policy

TERMINAL = {"completed","failed","expired","cancelled"}
COLLECTED = "collected"
ACTIVE = {"validating","in_progress","finalizing","cancelling"}

def api_mode(step_id, override=None):
    defaults=config("api")["default_modes"]
    if step_id not in defaults:
        raise ValueError("この工程ではOpenAI APIを使用しない")
    mode=override or defaults[step_id]
    if mode not in {"standard","batch","background"} or (mode=="background" and config("experiment")["protocol"]!="0.100"):
        raise ValueError("API_MODE must be standard, batch or v0.100 background")
    return mode

def make_request(custom_id, prompt, *, max_output_tokens, input_token_upper_bound, structured=None):
    safe_id(custom_id)
    if not isinstance(prompt,str) or not prompt.strip():
        raise ValueError("空のプロンプト")
    if not isinstance(max_output_tokens,int) or isinstance(max_output_tokens,bool) or not 0<max_output_tokens<=128000:
        raise ValueError("不正な出力上限")
    if not isinstance(input_token_upper_bound,int) or isinstance(input_token_upper_bound,bool) or input_token_upper_bound<=0:
        raise ValueError("保守的な入力トークン上限が必要")
    # 短いテキスト専用。UTF-8バイト数＋余裕を下限とする見積りで、厳密な請求額ではない。
    upper=max(input_token_upper_bound,len(prompt.encode("utf-8"))+256)
    if structured is not None:
        structured=checked_descriptor(structured)
        upper=max(upper,upper_bound(prompt,structured))
    if upper>272000:
        raise ValueError("長文追加料金の対象となり得る入力は別途検証")
    out={"custom_id":custom_id,"prompt":prompt,"max_output_tokens":max_output_tokens,"input_upper":upper}
    if structured is not None: out["structured"]=structured
    return out

def _jsonl(rows):
    return b"".join((json.dumps(r,ensure_ascii=False,sort_keys=True,allow_nan=False,separators=(",",":"))+"\n").encode("utf-8") for r in rows)

def _rows(raw):
    return [json.loads(line) for line in raw.splitlines() if line.strip()]

def _dump(obj):
    if isinstance(obj,dict):
        return obj
    return obj.model_dump(mode="json")

def _usage(body):
    u=body.get("usage")
    if not isinstance(u,dict):
        return None
    values=[u.get("input_tokens"),u.get("output_tokens")]
    if any(not isinstance(v,int) or isinstance(v,bool) or v<0 for v in values):
        return None
    return {"input_tokens":values[0],"output_tokens":values[1]}

def _output_text(body):
    return "".join(c.get("text","") for item in body.get("output",[])
                   if item.get("type")=="message" for c in item.get("content",[]) if c.get("type")=="output_text")

def _cost(i,o,prices):
    return (i*prices["input"]+o*prices["output"])/1_000_000

def usage_summary(jobs):
    """成功・失敗の取得済みusageと未確定費用を分け、通常/Batchを合算する。"""
    out={m:{"input_tokens":0,"output_tokens":0,"estimated_usd":0.0,"reserved_usd":0.0,
            "requests":0,"jobs":0} for m in ("standard","batch")}
    for j in jobs.values():
        item=out.setdefault(j["mode"],{"input_tokens":0,"output_tokens":0,"estimated_usd":0.0,"reserved_usd":0.0,"requests":0,"jobs":0})
        item["jobs"]+=1
        item["requests"]+=len(j["request_ids"])
        for key in ("input_tokens","output_tokens","estimated_usd","reserved_usd"):
            item[key]+=j.get(key,0)
    return out

class ManagedAPI:
    """一つのrun/Checkpointに紐づくAPI管理。異なるColabから同時に書かない。
    budget_usdは利用者が事前に明示したrun全体の上限（保守的な推定）。
    """
    def __init__(self, client, checkpoint, *, budget_usd, settings=None, standard_limiter=None):
        self.client=client.with_options(max_retries=0)
        self.cp=checkpoint
        self.standard_limiter=standard_limiter
        self.settings=deepcopy(settings or config("api"))
        if not isinstance(budget_usd,(int,float)) or isinstance(budget_usd,bool) or not math.isfinite(budget_usd) or budget_usd<=0:
            raise ValueError("runのAPI予算をUSDで明示してください")
        self.budget=float(budget_usd)
        previous=self.cp.manifest.get("api_budget_usd")
        if previous is not None and previous!=self.budget:
            raise RuntimeError("既存runのAPI予算が不一致。変更は別途監査・承認")
    @property
    def jobs(self):
        return self.cp.manifest.get("api_jobs",{})

    def _job(self, job_id):
        return deepcopy(self.cp.manifest["api_jobs"][safe_id(job_id)])

    def _body(self,r):
        body={"model":self.settings["model"],"input":r["prompt"],
                "reasoning":{"effort":self.settings["reasoning_effort"]},
                "max_output_tokens":r["max_output_tokens"],"store":False}
        if r.get("structured") is not None: body["text"]=provider_text(r["structured"])
        return body

    def _event(self, job, artifacts=None):
        if getattr(self,"saved_only",False) is True:
            raise RuntimeError("M019 saved-only: API mutation forbidden")
        job=deepcopy(job)
        job["event"]=job.get("event",0)+1
        job["updated_at"]=utc_now()
        self.cp.record_api_job(job,artifacts or {},budget_usd=self.budget)
        return self._job(job["job_id"])

    def _read_artifact(self, path, digest):
        data=self.cp.storage.read_bytes(path,ref=self.cp.head)
        if data is None or sha256(data)!=digest:
            raise RuntimeError("APIジョブ成果物のハッシュ不一致")
        return data

    def _check_saved_schema(self,job,row):
        meta=job.get("structured",{}).get(row["custom_id"])
        if meta is not None:
            if not check_policy(self.cp): raise RuntimeError("structured policy not pinned")
            validate_intent(meta,row["body"])
        elif "text" in row["body"] or check_policy(self.cp):
            raise RuntimeError("saved schema intent missing")

    def _request_body(self,r,mode):
        body=self._body(r)
        if mode=="background":
            body.update(background=True,background_options={"completion_window":"2h"},service_tier="default",stream=False,store=True)
        return body

    def prepare(self, job_id, step_id, requests, *, mode=None, parent_job=None):
        if getattr(self,"saved_only",False) is True:
            raise RuntimeError("M019 saved-only: API mutation forbidden")
        safe_id(job_id);safe_id(step_id)
        if len(job_id)>110:
            raise ValueError("job_idは110文字以内")
        mode=api_mode(step_id,mode)
        req=[make_request(r["custom_id"],r["prompt"],max_output_tokens=r["max_output_tokens"],
                          input_token_upper_bound=r["input_upper"],structured=r.get("structured")) for r in requests]
        ids=[r["custom_id"] for r in req]
        if not ids or len(ids)!=len(set(ids)) or len(ids)>self.settings["batch"]["max_requests"]:
            raise ValueError("空・重複ID・バッチ件数上限超過")
        if mode in {"standard","background"} and len(ids)!=1:
            raise ValueError("通常/Background APIジョブは1リクエスト単位")
        payload=_jsonl([{"custom_id":r["custom_id"],"method":"POST","url":self.settings["endpoint"],"body":self._request_body(r,mode)} for r in req])
        if len(payload)>self.settings["batch"]["max_input_bytes"]:
            raise ValueError("バッチ入力を分割してください")
        input_sha=sha256(payload)
        prices=self.settings["prices_per_million"][mode]
        bounds={r["custom_id"]:{"input":r["input_upper"],"output":r["max_output_tokens"]} for r in req}
        structured={r["custom_id"]:r["structured"] for r in req if "structured" in r}
        if structured and len(structured)!=len(req): raise RuntimeError("mixed schema intent")
        if structured and not check_policy(self.cp):
            raise RuntimeError("structured output policy not pinned")
        if not structured and check_policy(self.cp):
            raise RuntimeError("structured output policy requires schema")
        existing=self.cp.manifest.get("api_jobs",{}).get(job_id)
        if existing:
            if existing.get("structured",{})!=structured: raise RuntimeError("schema intent changed")
            if (existing["input_sha256"],existing["mode"],existing["step_id"],existing["parent_job"],existing["bounds"],existing["prices"])!=(input_sha,mode,step_id,parent_job,bounds,prices):
                raise RuntimeError("既存job_idの入力・条件変更は禁止")
            return deepcopy(existing)
        parent=self._job(parent_job) if parent_job else None
        if parent:
            if parent["status"]!=COLLECTED or parent["step_id"]!=step_id or not set(ids)<=set(parent["retryable_ids"]):
                raise RuntimeError("再処理は取得済みの明示的失敗IDのみ")
            old={r["custom_id"]:r["body"] for r in _rows(self._read_artifact(parent["input_path"],parent["input_sha256"]))}
            if any(old[r["custom_id"]]!=r["body"] for r in _rows(payload)):
                raise RuntimeError("再試行でプロンプト・モデル・パラメータを変更しない")
        for cid in ids:
            matches=[j for j in self.jobs.values() if j["step_id"]==step_id and cid in j["request_ids"]]
            if matches and (not parent or not any(j["job_id"]==parent_job for j in matches) or any(j["parent_job"]==parent_job for j in matches)):
                raise RuntimeError("同一request IDの重複送信は禁止")
            if len(matches)>=self.settings["batch"]["max_attempts_per_request"]:
                raise RuntimeError("API試行回数上限")
        reserve_prices=self.settings["prices_per_million"]["standard"] if mode=="background" else prices
        reserve=sum(_cost(v["input"],v["output"],reserve_prices) for v in bounds.values())
        summary=usage_summary(self.jobs)
        committed=sum(v["estimated_usd"]+v["reserved_usd"] for v in summary.values())
        if self.cp.manifest.get("api_budget_usd",self.budget)!=self.budget:
            raise RuntimeError("API予算が不一致")
        if committed+reserve>self.budget+1e-12:
            raise BudgetExceeded("通常／Batch合算のAPI予算不足")
        path=self.cp.root+"/checkpoints/api-"+job_id+"-0001/input.jsonl"
        job={"job_id":job_id,"step_id":step_id,"mode":mode,"parent_job":parent_job,
             "status":"prepared","event":0,"request_ids":ids,"bounds":bounds,
             "input_path":path,"input_sha256":input_sha,"prices":prices,
             "model":self.settings["model"],"reasoning_effort":self.settings["reasoning_effort"],
             "endpoint":self.settings["endpoint"],"pricing_as_of":self.settings["background"]["pricing_verified_on"] if mode=="background" else self.settings["pricing_as_of"],
             "reserved_usd":reserve,"estimated_usd":0.0,"input_tokens":0,"output_tokens":0,
             "retryable_ids":[],"unknown_ids":[],"successful_ids":[]}
        if structured: job["structured"]=structured
        if mode=="background":
            job["reserve_prices"]=reserve_prices
            job["input_count_details"]={r["custom_id"]:{"official":r.get("official_input_tokens"),"reservation_upper":bounds[r["custom_id"]]["input"]} for r in requests}
        return self._event(job,{"input.jsonl":payload})

    def _ensure_capacity(self):
        # 通常枠に余裕がない時は新規の有料処理を開始しない。
        self.cp.storage.limiter.require_capacity(30,reserve=False)

    def submit(self, job_id):
        if getattr(self,"saved_only",False) is True:
            raise RuntimeError("M019 saved-only: API mutation forbidden")
        job=self._job(job_id)
        if job["status"]==COLLECTED:
            return job
        if job["mode"]=="standard":
            return self._standard(job)
        if job["status"]=="creating":
            return self.recover_submission(job_id)
        if job["status"]=="uploading":
            # Files upload自体は推論を開始しないが、応答喪失時は人手確認。
            raise RuntimeError("upload結果不明。OpenAIのFiles一覧で確認してattach_fileを実行")
        if job["status"] in ACTIVE|TERMINAL:
            return job
        if job["status"]=="prepared":
            self._ensure_capacity()
            payload=self._read_artifact(job["input_path"],job["input_sha256"])
            for row in _rows(payload):
                self._check_saved_schema(job,row)
            job["status"]="uploading"
            job=self._event(job)
            try:
                file=self.client.files.create(file=(f"{job['job_id']}.jsonl",payload,"application/jsonl"),purpose="batch")
            except Exception:
                raise RuntimeError("入力fileの作成結果不明。自動再送しない") from None
            job["file_id"]=file.id
            job["status"]="uploaded"
            job=self._event(job)
        if job["status"]!="uploaded":
            raise RuntimeError("未対応ジョブ状態")
        self._ensure_capacity()
        job["status"]="creating"
        job=self._event(job)
        try:
            obj=self.client.batches.create(input_file_id=job["file_id"],endpoint=job["endpoint"],
                    completion_window=self.settings["batch"]["completion_window"],
                    metadata={"job_id":job["job_id"],"run_id":self.cp.manifest["run_id"],"input_sha256":job["input_sha256"]})
        except Exception:
            raise RuntimeError("Batch作成結果不明。recover_submissionで確認し、自動再送しない") from None
        return self._attach_batch(job,_dump(obj))

    def attach_file(self,job_id,file_id):
        if getattr(self,"saved_only",False) is True:
            raise RuntimeError("M019 saved-only: API mutation forbidden")
        """upload応答喪失時のみ、人手で確認したfile IDを内容照合して復旧。"""
        job=self._job(job_id)
        if job["status"]!="uploading":
            raise RuntimeError("uploading状態のみ復旧可能")
        raw=self.client.files.content(file_id).content
        if sha256(raw)!=job["input_sha256"]:
            raise RuntimeError("file内容不一致")
        job.update(file_id=file_id,status="uploaded")
        return self._event(job)

    def _attach_batch(self,job,obj):
        meta=obj.get("metadata") or {}
        if obj.get("input_file_id")!=job["file_id"] or obj.get("endpoint")!=job["endpoint"] or meta.get("job_id")!=job["job_id"] or meta.get("run_id")!=self.cp.manifest["run_id"] or meta.get("input_sha256")!=job["input_sha256"]:
            raise RuntimeError("Batchの識別情報が一致しない")
        status=obj["status"]
        if status not in ACTIVE|TERMINAL:
            raise RuntimeError("未知のBatch状態")
        job.update(batch_id=obj["id"],status=status,provider_counts=obj.get("request_counts") or {},
                   output_file_id=obj.get("output_file_id"),error_file_id=obj.get("error_file_id"))
        return self._event(job)

    def recover_submission(self,job_id,batch_id=None):
        if getattr(self,"saved_only",False) is True:
            raise RuntimeError("M019 saved-only: API mutation forbidden")
        """同じメタデータの既存Batchを復旧。見つからない場合も新規作成しない。"""
        job=self._job(job_id)
        if job["status"]!="creating":
            return job
        if batch_id:
            return self._attach_batch(job,_dump(self.client.batches.retrieve(batch_id)))
        matches=[]
        page=self.client.batches.list(limit=100)
        for obj in page:  # SDKの自動ページング
            d=_dump(obj)
            meta=d.get("metadata") or {}
            if meta.get("job_id")==job_id and meta.get("run_id")==self.cp.manifest["run_id"] and meta.get("input_sha256")==job["input_sha256"]:
                matches.append(d)
        if len(matches)!=1:
            raise RuntimeError("既存Batchを一意に確認できない。管理画面で確認。再送禁止")
        return self._attach_batch(job,matches[0])

    def poll(self,job_id):
        if getattr(self,"saved_only",False) is True:
            raise RuntimeError("M019 saved-only: API mutation forbidden")
        job=self._job(job_id)
        if job["status"]==COLLECTED or job["status"] in TERMINAL:
            return job
        if job["status"]=="creating":
            return self.recover_submission(job_id)
        if job["status"] not in ACTIVE:
            raise RuntimeError("未送信")
        obj=_dump(self.client.batches.retrieve(job["batch_id"]))
        if (obj["status"],obj.get("request_counts") or {},obj.get("output_file_id"),obj.get("error_file_id"))==(job["status"],job.get("provider_counts"),job.get("output_file_id"),job.get("error_file_id")):
            return job  # 状態変化なしならGitHubに書き込まない
        return self._attach_batch(job,obj)

    def _standard(self,job):
        if getattr(self,"saved_only",False) is True:
            raise RuntimeError("M019 saved-only: API mutation forbidden")
        if job["status"]==COLLECTED:
            return job
        if job["status"]!="prepared":
            raise RuntimeError("通常API応答の確定状況が不明。自動再送しない")
        self._ensure_capacity()
        row=_rows(self._read_artifact(job["input_path"],job["input_sha256"]))[0]
        if row["custom_id"] in job.get("structured",{}): validate_intent(job["structured"][row["custom_id"]],row["body"])
        # 送信前の永続記録。失敗・中断時も予約を保持する。
        if self.standard_limiter is None:
            raise RuntimeError("通常APIには永続StandardLimiterが必要")
        bound=job["bounds"][row["custom_id"]]
        job["standard_reserved_tokens"]=bound["input"]+bound["output"]
        job["standard_intent_epoch"]=self.standard_limiter.acquire(job["standard_reserved_tokens"])
        job["status"]="submitting"
        job=self._event(job)
        print("通常API送信:",job["job_id"],flush=True)
        try:
            obj=_dump(self.client.responses.create(**row["body"]))
        except Exception as exc:
            # 429は明示的拒否として記録。通信切断・5xxなど処理済みの可能性がある場合は保留。
            if getattr(exc,"status_code",None)==429:
                raw=_jsonl([{"custom_id":row["custom_id"],"response":None,"error":{"code":"rate_limit_rejected"}}])
                return self._finish(job,b"",raw)
            raise RuntimeError("通常APIの結果・課金を確認するまで停止。自動再送しない") from None
        raw=_jsonl([{"custom_id":row["custom_id"],"response":{"status_code":200,"body":obj},"error":None}])
        return self._finish(job,raw,b"")

    def collect(self,job_id):
        if getattr(self,"saved_only",False) is True:
            raise RuntimeError("M019 saved-only: API mutation forbidden")
        job=self._job(job_id)
        if job["status"]==COLLECTED:
            return job
        if job["mode"]!="batch" or job["status"] not in TERMINAL:
            raise RuntimeError("Batchが終端状態ではない")
        raw=self.client.files.content(job["output_file_id"]).content if job.get("output_file_id") else b""
        errors=self.client.files.content(job["error_file_id"]).content if job.get("error_file_id") else b""
        return self._finish(job,raw,errors)

    def _finish(self,job,raw,errors):
        received={}
        for row in _rows(raw)+_rows(errors):
            cid=row.get("custom_id")
            if cid not in job["bounds"] or cid in received:
                raise RuntimeError("結果の未知・重複custom_id。確定せず停止")
            received[cid]=row
        success=[];retryable=[];unknown=[];normalized=[]
        it=ot=0;reserve=0.0
        for cid in job["request_ids"]:
            row=received.get(cid)
            bounds=job["bounds"][cid]
            response=(row or {}).get("response") or {}
            body=response.get("body") or {}
            usage=_usage(body)
            if usage is not None:
                it+=usage["input_tokens"];ot+=usage["output_tokens"]
            else:
                # 不明な課金は最大見積りを保持し、再処理でも二重に予算を使わない扱いにはしない。
                reserve+=_cost(bounds["input"],bounds["output"],job.get("reserve_prices",job["prices"]))
            refusal=any(c.get("type")=="refusal" for item in body.get("output",[]) if item.get("type")=="message" for c in item.get("content",[]))
            ok=bool((not refusal or cid not in job.get("structured",{})) and row and not row.get("error") and response.get("status_code")==200 and body.get("status")=="completed" and usage is not None and _output_text(body))
            if ok:
                success.append(cid)
            elif cid in job.get("structured",{}):
                unknown.append(cid)
            elif row and (row.get("error") or response.get("status_code",0)>=400 or body.get("status") in {"incomplete","failed"}):
                retryable.append(cid)
            else:
                unknown.append(cid)
            normalized.append({"custom_id":cid,"status":"success" if ok else "failed" if cid in retryable else "unknown",
                               "text":_output_text(body) if ok else None,"usage":usage,
                               "response_id":body.get("id"),"model":body.get("model")})
        effective_prices=job["prices"]
        if job["mode"]=="background" and any((r.get("response") or {}).get("body",{}).get("service_tier")!="default" for r in received.values()):
            effective_prices=job["reserve_prices"]
        job.update(status=COLLECTED,provider_terminal_status=job["status"],
                   successful_ids=success,retryable_ids=retryable,unknown_ids=unknown,
                   input_tokens=it,output_tokens=ot,estimated_usd=_cost(it,ot,effective_prices),reserved_usd=reserve)
        # 生結果・エラー・正規化済み結果を保存。10MBのGit制限に備えて4MBに分割。
        artifacts={}
        for name,data in (("output",raw),("errors",errors),("normalized",_jsonl(normalized))):
            for i in range(0,max(1,len(data)),4_000_000):
                artifacts[f"{name}-{i//4_000_000:04d}.jsonl.part"]=data[i:i+4_000_000]
        return self._event(job,artifacts)

    def results(self,job_id):
        """保存済み正規化結果をSHA-256照合して取得。OpenAIへ再問い合わせしない。"""
        job=self._job(job_id)
        if job["status"]!=COLLECTED:
            raise RuntimeError("先にcollectして保存")
        chunk=self.cp.manifest["chunks"][f"api-{job_id}-{job['event']:04d}"]
        parts=sorted((a for a in chunk["artifacts"] if a.get("path","").split("/")[-1].startswith("normalized-")),key=lambda a:a["path"])
        if not parts:
            raise RuntimeError("正規化結果なし")
        raw=b"".join(self._read_artifact(a["path"],a["sha256"]) for a in parts)
        rows=_rows(raw)
        if [r["custom_id"] for r in rows]!=job["request_ids"]:
            raise RuntimeError("結果ID不一致")
        return rows

    def retry_failed(self,parent_job,new_job_id,*,ids=None,mode=None):
        if getattr(self,"saved_only",False) is True:
            raise RuntimeError("M019 saved-only: API mutation forbidden")
        parent=self._job(parent_job)
        if parent["status"]!=COLLECTED:
            raise RuntimeError("先に結果を保存")
        chosen=set(parent["retryable_ids"] if ids is None else ids)
        if not chosen or not chosen<=set(parent["retryable_ids"]):
            raise ValueError("失敗が確定したIDのみ指定")
        req=[]
        for row in _rows(self._read_artifact(parent["input_path"],parent["input_sha256"])):
            cid=row["custom_id"]
            if cid in chosen:
                req.append(make_request(cid,row["body"]["input"],max_output_tokens=row["body"]["max_output_tokens"],
                                        input_token_upper_bound=parent["bounds"][cid]["input"],structured=parent.get("structured",{}).get(cid)))
        return self.prepare(new_job_id,parent["step_id"],req,mode=mode or parent["mode"],parent_job=parent_job)

