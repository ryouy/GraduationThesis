"""単一実行セッション用の厳格なrolling 60分制限。別Colabの並行実行は禁止。"""
import json
import os
import time
from pathlib import Path
from threading import RLock

class RateLimitError(RuntimeError):
    pass

class RateLimiter:
    def __init__(self, ledger, *, confirmed_idle=False, clock=time.time, sleep=time.sleep, limit=500, normal=450, window=3600):
        if not 0 < normal < limit <= 500 or window < 3600:
            raise ValueError("レート制限設定が不正")
        self.path = Path(ledger)
        self.clock, self.sleep = clock, sleep
        self.limit, self.normal, self.window = limit, normal, window
        self.lock = RLock()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        # ローカルファイルが失われたColab再起動時は安全側へ倒す。
        # confirmed_idle=True は過去60分に実験のAPI利用がなく他セッションも停止済みと確認した場合のみ。
        self.timestamps = []
        self.block_until = 0.0
        if self.path.exists():
            state = json.loads(self.path.read_text())
            self.timestamps = [float(t) for t in state["timestamps"]]
            self.block_until = float(state.get("block_until", 0))
        elif not confirmed_idle:
            self.block_until = self.clock() + window
        self._save()

    def _save(self):
        tmp = self.path.with_suffix(self.path.suffix + ".tmp")
        with tmp.open("w") as f:
            json.dump({"timestamps": self.timestamps, "block_until": self.block_until}, f)
            f.flush()
            os.fsync(f.fileno())
        tmp.replace(self.path)

    def _prune(self):
        now = self.clock()
        self.timestamps = sorted(t for t in self.timestamps if t > now - self.window)

    def snapshot(self):
        with self.lock:
            self._prune()
            used = len(self.timestamps)
            return {"used_last_hour": used, "limit": self.limit, "normal_limit": self.normal,
                    "remaining": max(0, self.limit-used), "normal_remaining": max(0, self.normal-used),
                    "blocked_until_epoch": self.block_until}

    def require_capacity(self, count=1, *, reserve=False):
        with self.lock:
            self._prune()
            ceiling = self.limit if reserve else self.normal
            if count < 1 or len(self.timestamps) + count > ceiling or self.clock() < self.block_until:
                raise RateLimitError("API枠不足。新規処理を停止し、保存枠を確認してから再開してください。")

    def acquire(self, *, reserve=False):
        with self.lock:
            self.require_capacity(reserve=reserve)
            # リクエスト送信前に永続化し、失敗した呼出しも計上する。
            self.timestamps.append(self.clock())
            self._save()

    def observe(self, headers):
        with self.lock:
            retry = headers.get("Retry-After")
            remaining = headers.get("X-RateLimit-Remaining")
            reset = headers.get("X-RateLimit-Reset")
            if remaining == "0" and reset:
                self.block_until = max(self.block_until, float(reset)+1)
            if retry:
                try:
                    self.block_until = max(self.block_until, self.clock()+float(retry))
                except ValueError:
                    # 日時形式も安全側に扱う。
                    from email.utils import parsedate_to_datetime
                    self.block_until = max(self.block_until, parsedate_to_datetime(retry).timestamp())
            self._save()

