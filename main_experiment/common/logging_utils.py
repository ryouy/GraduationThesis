"""秘密を含まない構造化ログ。生のHTTP本文や例外全文は公開しない。"""
import json
from datetime import datetime, timezone
from pathlib import Path

def utc_now():
    return datetime.now(timezone.utc).isoformat()

class EventLog:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def emit(self, event, **fields):
        # 呼び出し側はID・件数・HTTP status等の非機密情報のみ渡す。
        forbidden = {"authorization", "token", "api_key", "secret", "password", "headers", "body"}
        if any(k.lower() in forbidden for k in fields):
            raise ValueError("機密フィールドはログに保存できない")
        record = {"time": utc_now(), "event": event, **fields}
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False, allow_nan=False) + "\n")
        return record

