"""設定・ハッシュ・データ識別子・ノートブックの共通検査。"""
import hashlib
import json
import re
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def json_bytes(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def safe_id(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,159}", value) or value in {".", ".."}:
        raise ValueError("不正なID")
    return value

def safe_path(value: str) -> str:
    path = PurePosixPath(value)
    if not value or "\\" in value or path.is_absolute() or any(x in {"", ".", ".."} for x in value.split("/")):
        raise ValueError("不正な保存パス")
    return str(path)

_CONFIG_PROFILE = "legacy"

def select_config_profile(profile):
    global _CONFIG_PROFILE
    if profile not in {"legacy", "v0100"}:
        raise ValueError("unknown config profile")
    _CONFIG_PROFILE = profile

def config_directory():
    return ROOT / ("config_v0100" if _CONFIG_PROFILE == "v0100" else "config")

def config(name):
    return json.loads((config_directory() / (safe_id(name) + ".json")).read_text(encoding="utf-8"))

def config_digest():
    data = {x.name: json.loads(x.read_text(encoding="utf-8")) for x in sorted(config_directory().glob("*.json"))}
    return sha256(json_bytes(data))

def validate_notebook(notebook):
    """各コードセル直前に空でない日本語Markdownがあるか検査する。説明の正確さは人手確認。"""
    cells = notebook["cells"]
    errors = []
    for i, cell in enumerate(cells):
        if cell.get("cell_type") != "code":
            continue
        prev = cells[i-1] if i else {}
        text = "".join(prev.get("source", []))
        if prev.get("cell_type") != "markdown" or not re.search(r"[\u3040-\u30ff\u3400-\u9fff]", text):
            errors.append(i)
    return errors

def require_production_gate(settings, freeze):
    if not settings["budget"]["production_enabled"] or settings["budget"]["api_usd"] is None or settings["budget"]["gpu_hours"] is None:
        raise RuntimeError("費用上限と本実験許可が未確定")
    if not freeze or freeze.get("protocol") != "1.0" or not freeze.get("dataset_sha256") or not freeze.get("code_commit"):
        raise RuntimeError("v1.0の凍結情報が必要")

