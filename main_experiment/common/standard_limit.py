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
            self.events.append([self.clock(),tokens]); self._save()
