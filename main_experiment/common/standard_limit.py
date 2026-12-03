"""通常APIの送信前制御。run横断・単一writerの永続ledger。"""
import json
import os
import time
from pathlib import Path
from threading import RLock
from .validation import config

class StandardLimitError(RuntimeError):
    pass

class StandardLimiter:
    def __init__(self,path,*,confirmed_idle=False,clock=time.time,limits=None):
        self.path=Path(path)
        self.path.parent.mkdir(parents=True,exist_ok=True)
        self.clock=clock
        self.lock=RLock()
        limits=limits or config("api")["standard_limits_observed"]
        self.rpm=min(10,limits["rpm"]); self.rpd=min(50,limits["rpd"]); self.tpm=min(60000,limits["tpm"])
        if self.path.exists():
            state=json.loads(self.path.read_text())
            self.events=state["events"]; self.block_until=state["block_until"]
        else:
            self.events=[]; self.block_until=0 if confirmed_idle else self.clock()+86400
        self._save()

    def _save(self):
        tmp=self.path.with_suffix(".tmp")
        with tmp.open("w") as f:
            json.dump({"events":self.events,"block_until":self.block_until},f)
            f.flush(); os.fsync(f.fileno())
        tmp.replace(self.path)

    def _counts(self):
        now=self.clock()
        self.events=[e for e in self.events if e[0]>now-86400]
        minute=[e for e in self.events if e[0]>now-60]
        return len(minute),len(self.events),sum(e[1] for e in minute)

    def snapshot(self):
        with self.lock:
            m,d,t=self._counts()
            return {"minute_requests":m,"day_requests":d,"minute_reserved_tokens":t,
                    "rpm_remaining":max(0,self.rpm-m),"rpd_remaining":max(0,self.rpd-d),
                    "tpm_remaining":max(0,self.tpm-t),"blocked_until":self.block_until}

    def wait_seconds(self,tokens):
        with self.lock:
            if not isinstance(tokens,int) or tokens<=0 or tokens>self.tpm:
                raise StandardLimitError("通常APIの単独token予約上限超過。Batchを使用")
            self._counts()
            now=self.clock()
            events=sorted(self.events)
            minute=[e for e in events if e[0]>now-60]
            deadline=self.block_until
            if len(events)>=self.rpd:
                deadline=max(deadline,events[len(events)-self.rpd][0]+86400)
            if len(minute)>=self.rpm:
                deadline=max(deadline,minute[len(minute)-self.rpm][0]+60)
            total=sum(e[1] for e in minute)
            for t,n in minute:
                if total+tokens<=self.tpm:
                    break
                total-=n
                deadline=max(deadline,t+60)
            return max(0,deadline-now)

    def require_capacity(self,tokens):
        with self.lock:
            m,d,t=self._counts()
            if not isinstance(tokens,int) or tokens<=0 or tokens>self.tpm:
                raise StandardLimitError("通常APIの単独token予約上限超過。Batchを使用")
            if self.clock()<self.block_until or m>=self.rpm or d>=self.rpd or t+tokens>self.tpm:
                raise StandardLimitError("通常APIのrolling RPM/RPD/TPM枠不足。再開待ち")

    def acquire(self,tokens):
        with self.lock:
            self.require_capacity(tokens)
            stamp=self.clock()
            self.events.append([stamp,tokens]); self._save()
            return stamp

    def restore_registry(self, registry, *, exclusive=False):
        """全runのGitHub保存済み送信intentを復元。外部利用は別途利用者が確認する。"""
        if not exclusive:
            return
        if registry.get("schema")!=1 or not isinstance(registry.get("runs"),dict):
            raise RuntimeError("通常API使用履歴の索引不正")
        from datetime import datetime
        with self.lock:
            now=self.clock()
            history={float(t):int(n) for t,n in self.events}
            for run in registry["runs"].values():
                for j in run.get("api_jobs",[]):
                    if j.get("mode")!="standard" or j.get("status")=="prepared":
                        continue
                    if j.get("status")=="submitting":
                        raise StandardLimitError("他のrunを含む通常API結果不明intentの照合が必要")
                    t=j.get("standard_intent_epoch")
                    n=j.get("standard_reserved_tokens")
                    if t is None or n is None:
                        # 旧版はtoken予約が不明。更新時点・最大TPMで安全側に計上。
                        stamp=j.get("updated_at")
                        if not stamp:
                            raise RuntimeError("旧通常APIの送信時刻不明")
                        t=datetime.fromisoformat(stamp.replace("Z","+00:00")).timestamp()
                        n=self.tpm
                    if not isinstance(t,(int,float)) or not isinstance(n,int) or n<=0:
                        raise RuntimeError("通常API履歴不正")
                    if t>now-86400:
                        history[t]=max(n,history.get(t,0))
            self.events=[[t,n] for t,n in sorted(history.items())]
            self.block_until=0
            self._save()
