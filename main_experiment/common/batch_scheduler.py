"""単一Colab／単一GitHub writerから、複数OpenAI Batchを非同期に投入する。
tickは一巡で戻る。研究上の依存関係は検証済みチャンクを渡して明示する。
"""
import math
import time
from .batch_api_client import ACTIVE, TERMINAL, COLLECTED, make_request, _jsonl
from .rate_limit import RateLimitError
from .validation import safe_id

AMBIGUOUS={"creating","uploading","submitting"}

class BatchScheduler:
    def __init__(self, manager, *, queued_input_token_limit, max_active_batches=None,
                 external_queued_tokens=0, clock=time.monotonic):
        self.manager=manager
        self.cp=manager.cp
        settings=manager.settings["batch"]
        self.settings=settings
        p=settings["parallel"]
        self.max_active=p["max_active_batches"] if max_active_batches is None else max_active_batches
        if (not isinstance(self.max_active,int) or isinstance(self.max_active,bool)
                or not 1<=self.max_active<=10):
            raise ValueError("同時Batch数は1～10を指定（初期実装上限）")
        if (not isinstance(queued_input_token_limit,int) or isinstance(queued_input_token_limit,bool)
                or queued_input_token_limit<=0):
            raise ValueError("OpenAI管理画面で確認したモデルのqueued token上限を明示")
        if (not isinstance(external_queued_tokens,int) or isinstance(external_queued_tokens,bool)
                or external_queued_tokens<0):
            raise ValueError("外部の待機token数が不正")
        self.limit=queued_input_token_limit
        self.external=external_queued_tokens
        self.base_cap=math.floor(self.limit*p["headroom_fraction"])
        self.cap=max(0,self.base_cap-self.external)
        self.shard_target=min(self.base_cap,p["target_input_tokens_per_batch"])
        self.clock=clock
        self.last_poll={}
        self.p=p

    @staticmethod
    def _tokens(job):
        return sum(v["input"] for v in job["bounds"].values())

    def snapshot(self):
        jobs=list(self.manager.jobs.values())
        batch=[j for j in jobs if j["mode"]=="batch"]
        active=[j for j in batch if j["status"] in ACTIVE|{"creating"}]
        queued=[j for j in batch if j["status"] in {"prepared","uploaded"}]
        terminal=[j for j in batch if j["status"] in TERMINAL]
        unknown=[j for j in jobs if j["status"] in AMBIGUOUS]
        used=sum(self._tokens(j) for j in active)
        return {"active":len(active),"max_active":self.max_active,"queued":len(queued),
                "terminal_uncollected":len(terminal),"collected":sum(j["status"]==COLLECTED for j in batch),
                "ambiguous_ids":[j["job_id"] for j in unknown],
                "active_input_upper":used,"available_input_upper":max(0,self.cap-used),
                "configured_token_limit":self.limit,"local_token_cap":self.cap,
                "target_input_tokens_per_batch":self.shard_target,
                "external_queued_tokens":self.external}

    def _capacity(self, key, *, reserve=False):
        try:
            self.cp.storage.limiter.require_capacity(self.p[key],reserve=reserve)
            return True
        except RateLimitError:
            return False

    def enqueue(self, prefix, step_id, requests, *, required_chunks=()):
        """準備済みの独立リクエスト群を安定したIDで分割・保存する。
        prerequisitesはAPI成功ではなく、品質検査・採択・凍結等の保存済み研究成果物。
        未達なら何も送信・準備しない。prefixと入力順を再開時にも維持する。
        """
        safe_id(prefix)
        if len(prefix)>100:
            raise ValueError("prefixは100文字以内")
        deps=list(required_chunks)
        if len(deps)!=len(set(deps)):
            raise ValueError("重複依存ID")
        for cid in deps:
            safe_id(cid)
        missing=self.cp.pending(deps)
        if missing:
            return {"status":"waiting_dependencies","missing":missing,"job_ids":[]}
        req=[make_request(r["custom_id"],r["prompt"],max_output_tokens=r["max_output_tokens"],
                          input_token_upper_bound=r["input_upper"],structured=r.get("structured")) for r in requests]
        if not req or len({r["custom_id"] for r in req})!=len(req):
            raise ValueError("空・重複request ID")
        shards=[];current=[];tokens=0;size=0
        for r in req:
            row={"custom_id":r["custom_id"],"method":"POST","url":self.manager.settings["endpoint"],
                 "body":self.manager._body(r)}
            n=len(_jsonl([row]));t=r["input_upper"]
            if n>self.settings["max_input_bytes"] or t>self.base_cap:
                raise ValueError("単一リクエストがバッチ入力上限を超える")
            if current and (len(current)>=self.settings["max_requests"] or
                            size+n>self.settings["max_input_bytes"] or tokens+t>self.shard_target):
                shards.append(current);current=[];tokens=0;size=0
            current.append(r);tokens+=t;size+=n
        if current:
            shards.append(current)
        ids=[f"{prefix}-{i:04d}" for i in range(1,len(shards)+1)]
        # 再開時に分割規則を変えて既存jobを取り違えない。
        existing={j for j in self.manager.jobs if j.startswith(prefix+"-")}
        if existing-set(ids):
            raise RuntimeError("既存分割と不一致。prefix・入力順・設定を確認")
        prepared=[]
        for jid,shard in zip(ids,shards):
            if jid not in self.manager.jobs and not self._capacity("min_normal_github_requests_for_submit"):
                return {"status":"waiting_github_capacity","job_ids":prepared,"remaining":ids[len(prepared):]}
            self.manager.prepare(jid,step_id,shard,mode="batch")
            prepared.append(jid)
        return {"status":"queued","job_ids":prepared,"missing":[]}

    def tick(self, *, submit=True):
        """回収→状態確認→空き枠へ複数投入。完了待ちのsleepはしない。
        API通信の曖昧な失敗は既存管理器が保存し停止する。回収優先、保存は直列。
        """
        actions={"collected":[],"polled":[],"submitted":[],"blocked":[]}
        jobs=lambda: list(self.manager.jobs.values())
        # 完了済み結果を最優先で保全。通常枠を使い切っても予備枠で回収可能。
        def collect_terminal():
            for j in jobs():
                if j["mode"]!="batch" or j["status"] not in TERMINAL:
                    continue
                if not self._capacity("min_reserved_github_requests_for_collect",reserve=True):
                    actions["blocked"].append("github_collect_capacity")
                    return False
                self.manager.collect(j["job_id"])
                actions["collected"].append(j["job_id"])
            return True
        if not collect_terminal():
            return {**actions,"queue":self.snapshot()}
        for j in jobs():
            if j["mode"]!="batch" or j["status"] not in ACTIVE:
                continue
            jid=j["job_id"];now=self.clock()
            if jid in self.last_poll and now-self.last_poll[jid]<self.settings["poll_interval_seconds"]:
                continue
            if not self._capacity("min_normal_github_requests_for_poll"):
                actions["blocked"].append("github_poll_capacity")
                break
            self.manager.poll(jid)
            self.last_poll[jid]=now
            actions["polled"].append(jid)
        if not collect_terminal():
            return {**actions,"queue":self.snapshot()}
        if not submit:
            return {**actions,"queue":self.snapshot()}
        if self.snapshot()["ambiguous_ids"]:
            actions["blocked"].append("manual_reconciliation_required")
            return {**actions,"queue":self.snapshot()}
        # キューの先頭が大きすぎても、後方の入るジョブは先に投入する。
        for j in jobs():
            if j["mode"]!="batch" or j["status"] not in {"prepared","uploaded"}:
                continue
            state=self.snapshot()
            if state["active"]>=self.max_active:
                actions["blocked"].append("active_batch_limit")
                break
            if self._tokens(j)>state["available_input_upper"]:
                actions["blocked"].append("queued_token_capacity:"+j["job_id"])
                continue
            if not self._capacity("min_normal_github_requests_for_submit"):
                actions["blocked"].append("github_submit_capacity")
                break
            # 各submitは順次記録されるが、OpenAI側の処理は同時に進む。
            result=self.manager.submit(j["job_id"])
            actions["submitted"].append(j["job_id"])
            if result["status"] in ACTIVE:
                self.last_poll[j["job_id"]]=self.clock()
        return {**actions,"queue":self.snapshot()}
