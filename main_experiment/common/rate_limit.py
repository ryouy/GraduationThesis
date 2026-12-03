"""単一実行セッション用の厳格なrolling 60分制限。別Colabの並行実行は禁止。"""
import json
import os
import time
from pathlib import Path
from threading import RLock
from datetime import datetime, timezone, timedelta
import math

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
        self.block_until = 0.0  # GitHubが通知した停止のみ
        self.bootstrap_until = 0.0  # 利用履歴がない場合の初回安全停止
        if self.path.exists():
            state = json.loads(self.path.read_text())
            self.timestamps = [float(t) for t in state["timestamps"]]
            self.block_until = float(state.get("block_until", 0))
            if "bootstrap_until" in state:
                self.bootstrap_until = float(state["bootstrap_until"])
            elif not self.timestamps and 0 < self.block_until <= self.clock() + self.window:
                # 旧版で空の履歴に作成された初回停止。実際の送信履歴がある場合は解除しない。
                self.bootstrap_until, self.block_until = self.block_until, 0.0
        elif not confirmed_idle:
            self.bootstrap_until = self.clock() + window
        if confirmed_idle:
            self.confirm_idle()
        else:
            self._save()

    def confirm_idle(self):
        """利用者が過去60分未使用・他セッション停止を確認。初回停止のみ解除。"""
        with self.lock:
            self._prune()
            if self.timestamps:
                # 既存の利用記録と矛盾する確認で履歴や停止を解除しない。
                self._save()
                return False
            self.bootstrap_until = 0.0
            self._save()
            return True

    def _save(self):
        tmp = self.path.with_suffix(self.path.suffix + ".tmp")
        with tmp.open("w") as f:
            json.dump({"timestamps": self.timestamps, "block_until": self.block_until, "bootstrap_until": self.bootstrap_until}, f)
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
                    "blocked_until_epoch": max(self.block_until,self.bootstrap_until),
                    "bootstrap_until_epoch": self.bootstrap_until, "server_blocked_until_epoch": self.block_until}

    def wait_seconds(self, count=1, *, reserve=False):
        with self.lock:
            self._prune()
            ceiling=self.limit if reserve else self.normal
            if not isinstance(count,int) or not 1<=count<=ceiling:
                raise ValueError("要求件数が制限を超過")
            now=self.clock()
            n=len(self.timestamps)+count-ceiling
            deadline=max(self.block_until,self.bootstrap_until)
            if n>0:
                deadline=max(deadline,self.timestamps[n-1]+self.window)
            return max(0,deadline-now)

    def require_capacity(self, count=1, *, reserve=False):
        with self.lock:
            self._prune()
            ceiling = self.limit if reserve else self.normal
            now = self.clock()
            if not isinstance(count,int) or count < 1 or count > ceiling:
                raise RateLimitError(f"要求件数 {count} が不正、または1回の処理枠 {ceiling} 件を超過。")
            used=len(self.timestamps)
            reasons=[]
            deadlines=[]
            if now < self.bootstrap_until:
                reasons.append("初回の利用履歴未確認")
                deadlines.append(self.bootstrap_until)
            if now < self.block_until:
                reasons.append("GitHubからの制限通知")
                deadlines.append(self.block_until)
            if used+count > ceiling:
                reasons.append("過去60分のローカル利用枠不足")
                deadlines.append(self.timestamps[used+count-ceiling-1]+self.window)
            if reasons:
                until=max(deadlines)
                raise RateLimitError(f"GitHub API安全停止: {' / '.join(reasons)}。"
                                     f"過去60分 {used}/{ceiling} 件、要求 {count} 件。"
                                     f"再開可能時刻の目安: {format_jst(until)} "
                                     f"(残り約{math.ceil(max(0,until-now)/60)}分)。"
                                     "利用履歴は保持されています。")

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



def format_jst(epoch):
    return datetime.fromtimestamp(epoch,tz=timezone(timedelta(hours=9))).strftime("%Y-%m-%d %H:%M:%S JST")

def prepare_github_session(ledger, *, confirmed_idle=False, ask=input, clock=time.time, wait=False, sleep=time.sleep):
    """Colabの事前確認。API通信なしで履歴を読み、必要な場合だけ明示確認する。"""
    limiter=RateLimiter(ledger,confirmed_idle=confirmed_idle,clock=clock)
    state=limiter.snapshot()
    if state["bootstrap_until_epoch"] > clock() and state["used_last_hour"] == 0:
        answer=ask("GitHub APIの初回確認：過去60分間に実験用GitHub APIを利用せず、"
                   "他の実験Colabも停止していますか？ [y/N]: ").strip().lower()
        if answer in {"y","yes","はい"}:
            limiter.confirm_idle()
        else:
            print("確認できない場合は安全停止します。履歴は削除しません。")
    if wait:
        delay=limiter.wait_seconds(1)
        if delay:
            print("GitHub API安全停止。再開予定:",format_jst(clock()+delay),"（中断可能）")
            sleep(delay+1)
    limiter.require_capacity()
    return limiter.snapshot()
