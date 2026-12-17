"""Phase 06 standalone local Jupyter runner, protocol 0.100.

Runtime: Python 3.10+, requests. No git clone and no repository imports.
Read an immutable 05 cue handoff; produce 140 initial cue *candidates*
per pair in 24 prescribed groups. GitHub is the durable journal.
NO 07 quality/distance judgments or 05 formal adoption are made here.
"""
from __future__ import annotations

import base64
import csv
import io
import zipfile
import hashlib
import json
import os
import re
import time
import uuid
from datetime import datetime, timezone
from difflib import SequenceMatcher
from pathlib import Path

import requests

REPO = "ryouy/GraduationThesis"
BRANCH = "main"
SOURCE_RUN = "v0100-phase05-colab-0ec6e7f9a0f508f7ede8ff4e"
SOURCE_COMMIT = "ce3fc4f5fe3dd7735cc2ed2e710bda6aff0ce17d"
SOURCE_KEY = "05-cue-targets-ee7d0c2f0ef16928971bac33"
SOURCE_DIR = "main_experiment/runs/" + SOURCE_RUN
SOURCE_PATH = SOURCE_DIR + "/checkpoints/" + SOURCE_KEY + "/data.json"
SOURCE_SHA256 = "ee7d0c2f0ef16928971bac331178219a42b4687862283f6226db430f7946e80f"
MODEL_DEFAULT = "gpt-6-luna"
REASONING = "medium"
VERSION = "phase06-local-standalone-v2"
STYLES = {
    "structure": "Concrete physical appearance, observable components, composition and construction.",
    "action": "Characteristic motion, behaviour or operation in real life.",
    "situation": "A concrete location, environment, interaction or typical situation.",
    "function": "Its purpose, role, practical utility or natural consequence.",
}


def stable_bytes(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")


def sha256(b):
    return hashlib.sha256(b).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


class SafeStop(RuntimeError):
    """Incomplete or uncertain request; never auto-resend a paid POST."""


class GitHub:
    """Bounded GitHub REST writer and immutable raw-Git reader.

    The rolling local ledger is a conservative backstop; server-side remaining,
    reset, retry-after and secondary abuse responses always take precedence.
    Other writers must be stopped before this journal uploads new archives.
    """
    def __init__(self, token, *, state_dir, confirmed_idle=False):
        if not token:
            raise ValueError("GITHUB_RESULTS_TOKEN が必要です")
        self.token = token
        self.s = requests.Session()
        self.base = "https://api.github.com/repos/" + REPO
        self.ledger = Path(state_dir) / "phase06_github_rate.json"
        self.ledger.parent.mkdir(parents=True, exist_ok=True)
        if self.ledger.exists():
            data = json.loads(self.ledger.read_text())
            self.times = data.get("times", [])
            self.wait_until = float(data.get("wait_until", 0))
            self.server_remaining = data.get("server_remaining")
            self.server_reset = float(data.get("server_reset", 0))
        else:
            self.times = []
            self.wait_until = 0 if confirmed_idle else time.time() + 3600
            self.server_remaining = None
            self.server_reset = 0
        self._save()

    def _save(self):
        raw = stable_bytes({"times": self.times, "wait_until": self.wait_until,
                            "server_remaining": self.server_remaining,
                            "server_reset": self.server_reset})
        atomic_write(self.ledger, raw)

    def capacity(self):
        t = time.time()
        self.times = sorted(x for x in self.times if x > t - 3600)
        if self.server_reset < t:
            self.server_remaining = None
        self._save()
        if t < self.wait_until:
            raise SafeStop("GitHubの確認待機／API停止はあと約%d秒です。" % int(self.wait_until-t))
        if len(self.times) >= 450:
            remaining = int(self.times[0] + 3600 - t) if self.times else 3600
            raise SafeStop("GitHubローカル通常枠450/60分を消費済み。約%d秒後に再開。" % max(0, remaining))
        if self.server_remaining is not None and self.server_remaining <= 50:
            raise SafeStop("GitHubサーバー表示のAPI残数が保存予備50回以下です。回復待ち。")

    def request(self, method, path, **kw):
        self.capacity()
        self.times.append(time.time())
        self._save()
        try:
            res = self.s.request(method, self.base + path,
                                 headers={"Authorization": "Bearer " + self.token,
                                          "Accept": "application/vnd.github+json",
                                          "X-GitHub-Api-Version": "2022-11-28"},
                                 timeout=(15, 180), allow_redirects=False, **kw)
        except requests.RequestException as exc:
            raise SafeStop("GitHub通信結果が不明です。自動再書込せず再開時に照合してください。") from exc
        if res.headers.get("X-RateLimit-Remaining", "").isdigit():
            self.server_remaining = int(res.headers["X-RateLimit-Remaining"])
        if res.headers.get("X-RateLimit-Reset", "").isdigit():
            self.server_reset = int(res.headers["X-RateLimit-Reset"])
        if res.status_code in (403, 429) or res.status_code >= 500:
            retry = res.headers.get("Retry-After", "")
            if retry.isdigit():
                self.wait_until = max(self.wait_until, time.time()+int(retry))
            elif res.status_code in (403,429) and self.server_reset > time.time():
                self.wait_until = max(self.wait_until, self.server_reset)
            self._save()
            raise SafeStop("GitHub API停止: HTTP %d。保存済みローカル記録を保持。" % res.status_code)
        self._save()
        return res

    def get(self, path, *, ref=BRANCH, missing_ok=False):
        from urllib.parse import quote
        # Fixed SHA fetches from raw CDN do not spend REST quota.
        if re.fullmatch(r"[a-f0-9]{40}", ref):
            raw_url = "https://raw.githubusercontent.com/" + REPO + "/" + ref + "/" + quote(path, safe="/")
            try:
                x = requests.get(raw_url, timeout=(15, 180), allow_redirects=False)
                if x.status_code == 200:
                    return x.content
            except requests.RequestException:
                pass
        res = self.request("GET", "/contents/" + quote(path, safe="/"), params={"ref": ref})
        if missing_ok and res.status_code == 404:
            return None
        if res.status_code != 200:
            raise RuntimeError("GitHub read HTTP %d: %s" % (res.status_code, path))
        obj = res.json()
        if obj.get("type") != "file" or obj.get("encoding") != "base64":
            raise RuntimeError("GitHub content format mismatch: " + path)
        return base64.b64decode(obj["content"])

    def files(self, path):
        from urllib.parse import quote
        res = self.request("GET", "/contents/" + quote(path, safe="/"),
                           params={"ref": BRANCH})
        if res.status_code == 404:
            return {}
        if res.status_code != 200:
            raise RuntimeError("GitHub directory HTTP %d: %s" % (res.status_code, path))
        return {obj["name"]: obj for obj in res.json() if obj["type"] == "file"}

    def append(self, path, raw):
        """Original manifest-only writer. Never overwrite existing content."""
        from urllib.parse import quote
        prior = self.get(path, missing_ok=True)
        if prior is not None:
            if prior != raw:
                raise SafeStop("既存GitHubファイルと異なる内容の追記は禁止: " + path)
            return False
        res = self.request("PUT", "/contents/" + quote(path, safe="/"),
                           json={"message": "06 immutable run manifest",
                                 "content": base64.b64encode(raw).decode("ascii"),
                                 "branch": BRANCH})
        if res.status_code not in (200, 201):
            check = self.get(path, missing_ok=True)
            if check != raw:
                raise SafeStop("GitHub保存結果が不明: " + path)
        if self.get(path) != raw:
            raise SafeStop("GitHub保存後の読み戻し不一致: " + path)
        return True

    def append_archive(self, path, raw, listed=None):
        """One PUT and one verified GET for a whole group of checkpoints.

        No GET 404 probe is needed after the initial directory listing.
        """
        from urllib.parse import quote
        blob_sha = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        if listed is not None:
            if listed.get("sha") != blob_sha:
                raise SafeStop("GitHub archive name conflict: " + path)
            return False
        res = self.request("PUT", "/contents/" + quote(path, safe="/"),
                           json={"message": "06 batch immutable Cue checkpoints",
                                 "content": base64.b64encode(raw).decode("ascii"),
                                 "branch": BRANCH})
        if res.status_code not in (200, 201):
            remote = self.get(path, missing_ok=True)
            if remote != raw:
                raise SafeStop("ZIPチェックポイント送信結果不明。ローカル記録を保持: " + path)
        else:
            if res.json().get("content", {}).get("sha") != blob_sha:
                raise SafeStop("GitHub ZIP blob SHA mismatch: " + path)
        if self.get(path) != raw:
            raise SafeStop("ZIP書込後の内容照合に失敗: " + path)
        return True

    def usage(self):
        # Reporting must not fail after a successful final synchronized save
        # simply because the next request would consume the reserve.
        t=time.time()
        recent=[x for x in self.times if x>t-3600]
        return {"local_used_last_hour": len(recent), "normal_limit": 450,
                "server_remaining": self.server_remaining,
                "server_reset": self.server_reset,
                "next_request_blocked": t<self.wait_until or len(recent)>=450
                   or (self.server_remaining is not None
                       and self.server_reset>t and self.server_remaining<=50)}


def atomic_write(path, data):
    """Durable local journal before every paid send or remote synchronization."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp-" + uuid.uuid4().hex)
    with temp.open("wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(temp, path)


class LocalJournal:
    """On-disk JSON and human-readable CSV; append-only SHA-consistent entries."""
    def __init__(self, base, run):
        self.root = Path(base) / run
        self.root.mkdir(parents=True, exist_ok=True)
        self.run = run
        self.remote_names = {}
        self.synced = set()

    def entry_path(self, kind, key):
        if kind not in ("intents", "results") or not re.fullmatch(r"cue-c\d{2}-\d{2}-\d{2}-r0-g\d{2}", key):
            raise ValueError("unsafe 06 journal name")
        return self.root / kind / (key + ".json")

    def read(self, kind, key):
        p = self.entry_path(kind, key)
        return p.read_bytes() if p.exists() else None

    def save(self, kind, key, raw):
        path = self.entry_path(kind, key)
        old = self.read(kind, key)
        if old is not None:
            if old != raw:
                raise SafeStop("ローカル06成果物の上書きを拒否: " + kind + "/" + key)
            return False
        atomic_write(path, raw)
        return True

    def all_entries(self):
        for kind in ("intents", "results"):
            for p in sorted((self.root / kind).glob("*.json")):
                key = p.stem
                self.entry_path(kind, key)
                yield kind, key, p.read_bytes()

    def restore(self, gh, remote_root):
        self.remote_names = gh.files(remote_root + "/batches")
        for name, entry in sorted(self.remote_names.items()):
            if not re.fullmatch(r"batch-\d{6}-[a-f0-9]{12}\.zip", name):
                raise SafeStop("未知の06遠隔batch: " + name)
            cache = self.root / "synced_archives" / name
            if cache.exists():
                data = cache.read_bytes()
            else:
                data = gh.get(remote_root + "/batches/" + name)
            blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
            if entry.get("sha") != blob:
                raise SafeStop("ZIPのGit blob SHA不一致: " + name)
            atomic_write(cache, data)
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                members = z.namelist()
                if len(members) != len(set(members)) or not members or "index.json" not in members:
                    raise SafeStop("ZIPの一覧契約が不正")
                idx = json.loads(z.read("index.json"))
                if idx.get("run_id") != self.run or idx.get("schema") != VERSION:
                    raise SafeStop("ZIPのrun/schema不一致")
                hashes = idx.get("entries")
                if not isinstance(hashes, dict) or set(members)-{"index.json"} != set(hashes):
                    raise SafeStop("ZIPのエントリ一覧が不一致")
                for member, h in hashes.items():
                    match = re.fullmatch(r"(intents|results)/(cue-c\d{2}-\d{2}-\d{2}-r0-g\d{2})\.json", member)
                    if not match:
                        raise SafeStop("ZIP内の不正パス")
                    raw = z.read(member)
                    if sha256(raw) != h:
                        raise SafeStop("ZIP内成果物SHA256不一致")
                    kind,key = match.groups()
                    self.save(kind,key,raw)
                    self.synced.add((kind,key))
        return len(self.remote_names)

    def flush(self, gh, remote_root, *, batch_files=24):
        pending = [(kind,key,raw) for kind,key,raw in self.all_entries()
                   if (kind,key) not in self.synced]
        total = 0
        while pending:
            chunk = pending[:batch_files]
            hashes = {kind+"/"+key+".json": sha256(raw) for kind,key,raw in chunk}
            idx = {"schema": VERSION, "run_id": self.run, "entries": hashes}
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED,
                                 compresslevel=6) as z:
                z.writestr("index.json", stable_bytes(idx))
                for kind,key,raw in chunk:
                    z.writestr(kind+"/"+key+".json",raw)
            zipped = buf.getvalue()
            if len(zipped) > 9_000_000:
                raise SafeStop("単一GitHub ZIPが9MBを超過。バッチ単位を小さくしてください")
            digest = sha256(zipped)[:12]
            index = len(self.remote_names) + 1
            name = "batch-%06d-%s.zip" % (index, digest)
            remote_path = remote_root + "/batches/" + name
            # Preserve a local backup even if the GitHub API call fails.
            atomic_write(self.root / "synced_archives" / name, zipped)
            gh.append_archive(remote_path, zipped, self.remote_names.get(name))
            self.remote_names[name] = {
                "name": name, "sha": hashlib.sha1(
                    b"blob "+str(len(zipped)).encode()+b"\0"+zipped).hexdigest()}
            self.synced.update((kind,key) for kind,key,_ in chunk)
            total += len(chunk)
            pending = pending[len(chunk):]
        return total

    def export_csv(self):
        """Local human-readable mirror; 07 source of truth remains JSON."""
        rows = []
        for kind,key,raw in self.all_entries():
            if kind != "results":
                continue
            record = json.loads(raw)
            for r in record.get("rows", []):
                rows.append({k:r.get(k) for k in
                             ("id","pair_id","category","kind","intended_band",
                              "style","round","text","machine_status",
                              "exclusion_reason","quality_status","request_id")})
        fieldnames = ("id","pair_id","category","kind","intended_band","style",
                      "round","text","machine_status","exclusion_reason",
                      "quality_status","request_id")
        output = io.StringIO()
        w = csv.DictWriter(output, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
        atomic_write(self.root / "cue_candidates.csv", output.getvalue().encode("utf-8"))
        return len(rows)


def load_handoff(github):
    manifest_path = SOURCE_DIR + "/manifest.json"
    manifest_raw = github.get(manifest_path, ref=SOURCE_COMMIT)
    manifest = json.loads(manifest_raw)
    if (manifest.get("run_id") != SOURCE_RUN or manifest.get("mode") != "main"
            or SOURCE_KEY not in manifest.get("chunks", {})):
        raise ValueError("05固定manifestのID・mode・chunk不一致")
    record = manifest["chunks"][SOURCE_KEY]
    artifacts = record["artifacts"]
    if (len(artifacts) != 1 or artifacts[0]["kind"] != "git" or
            artifacts[0]["path"] != SOURCE_PATH or
            artifacts[0]["sha256"] != SOURCE_SHA256):
        raise ValueError("05固定artifactのパス・ハッシュ不一致")
    raw = github.get(SOURCE_PATH, ref=SOURCE_COMMIT)
    if sha256(raw) != SOURCE_SHA256 or len(raw) != artifacts[0]["bytes"]:
        raise ValueError("05候補データSHA256不一致")
    data = json.loads(raw)
    pairs = data.get("targets", [])
    if (data.get("protocol") != "0.100" or data.get("formal_adopted") is not False or
            data.get("source_run") != "v0100-bg-main-001" or
            data.get("cpu_commit") != "5dfb2d16c1b6914d1a75d852de986c6e8d5ae883" or
            len(pairs) != 38 or len({p["pair_id"] for p in pairs}) != 38 or
            data.get("missing_probes") != []):
        raise ValueError("05 Cue引き継ぎ契約不一致")
    for p in pairs:
        if (p.get("stage") != "cue" or p.get("probe_pass") is not True or
                p.get("probe_origin", {}).get("probe_pass") is not True or
                not re.fullmatch(r"c\d{2}-\d{2}-\d{2}", p["pair_id"])):
            raise ValueError("Cue対象のProbe参照不正")
        for key in ("x", "y"):
            c = p[key]
            if not isinstance(c.get("name"), str) or not c["name"].strip():
                raise ValueError("概念名なし")
            if not isinstance(c.get("definition"), str) or not c["definition"].strip():
                raise ValueError("概念定義なし")
            if not isinstance(c.get("aliases"), list):
                raise ValueError("aliases不一致")
    return pairs


def groups(pair_id):
    g = []
    for band in range(1, 6):
        for style in STYLES:
            g.append({"key": "cue-" + pair_id + "-r0-g%02d" % (len(g)+1),
                      "round": 0, "kind": "related", "intended_band": band,
                      "style": style, "count": 6})
    for style in STYLES:
        g.append({"key": "cue-" + pair_id + "-r0-g%02d" % (len(g)+1),
                  "round": 0, "kind": "unrelated", "intended_band": None,
                  "style": style, "count": 5})
    assert len(g) == 24 and sum(x["count"] for x in g) == 140
    return g


def aliases(pair):
    out = set()
    for c in (pair["x"], pair["y"]):
        for word in [c["name"], *c["aliases"]]:
            word = " ".join(re.findall(r"[a-z0-9]+", word.casefold()))
            if word:
                out.add(word)
                if word.endswith("y"):
                    out.add(word[:-1] + "ies")
                else:
                    out.add(word + "s")
                out.add(word + "es")
    return sorted(out)


def prompt(pair, group):
    relation = ("Related to X; intended association strength %s of 5 "
                "(1 strongest, 5 weakest). Avoid Y-specific associations."
                % group["intended_band"]) if group["kind"] == "related" else (
                "Unrelated to both X and Y.")
    return ("Create exactly %d independent natural English sentences of 8–20 words. "
            "X: %s; Y: %s. %s Style: %s: %s "
            "Avoid questions, instructions, direct answers, false claims, filler, "
            "and repeated facts. Never mention either concept name, any obvious "
            "alias or inflection: %s. "
            "Return only a JSON object with a sentences array of strings "
            "in the requested order. Do not add any other keys."
            % (group["count"], pair["x"]["definition"], pair["y"]["definition"],
               relation, group["style"], STYLES[group["style"]], aliases(pair)))


def normalize(text):
    return " ".join(re.findall(r"[a-z0-9]+", text.casefold()))


def validate_rows(pair, group, text, prior):
    # Strict structure, tolerant substantive quality: audit occurs in 07.
    obj = json.loads(text, parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))
    if not isinstance(obj, dict) or set(obj) != {"sentences"}:
        raise ValueError("06 JSON schema")
    sentences = obj["sentences"]
    if not isinstance(sentences, list) or len(sentences) != group["count"]:
        raise ValueError("06 expected sentence count")
    rows = []
    for idx, sentence in enumerate(sentences, 1):
        if not isinstance(sentence, str):
            raise ValueError("06 sentence type")
        norm = normalize(sentence)
        reason = None
        if not 8 <= len(sentence.split()) <= 20:
            reason = "word_count"
        elif not re.fullmatch(r"[A-Za-z][^\r\n!?]*\.", sentence.strip()) or "." in sentence.strip()[:-1]:
            reason = "sentence_format"
        elif any((" " + v + " ") in (" " + norm + " ") for v in aliases(pair)):
            reason = "name_or_alias_exposure"
        elif any(normalize(r["text"]) == norm for r in [*prior, *rows]):
            reason = "exact_duplicate"
        near = [r["id"] for r in [*prior, *rows] if
                SequenceMatcher(None, norm, normalize(r["text"]), autojunk=False).ratio() >= .80]
        rows.append({"id": group["key"] + "-%02d" % idx,
                     "pair_id": pair["pair_id"], "concept_id": pair["x"]["id"],
                     "x": pair["x"], "y": pair["y"], "category": pair["category"],
                     "kind": group["kind"], "intended_band": group["intended_band"],
                     "style": group["style"], "round": 0, "text": sentence,
                     "request_id": group["key"] + "-gen",
                     "machine_status": "fail" if reason else "pass",
                     "exclusion_reason": reason, "surface_review_ids": near,
                     "quality_status": "pending", "fixture": False})
    return rows


def output_text(response):
    parts = []
    for obj in response.get("output", []):
        if obj.get("type") != "message":
            continue
        for block in obj.get("content", []):
            if block.get("type") == "output_text":
                parts.append(block.get("text", ""))
    return "".join(parts)


def send_once(api_key, intent, *, model):
    # No automatic HTTP retry for any POST, including network timeouts.
    body = {"model": model, "reasoning": {"effort": REASONING},
            "input": intent["prompt"], "max_output_tokens": 4000,
            "store": True, "metadata": {
                "phase": "06", "pair": intent["pair_id"], "group": intent["group"]["key"]}}
    try:
        res = requests.post("https://api.openai.com/v1/responses", json=body,
                            headers={"Authorization": "Bearer " + api_key,
                                     "Content-Type": "application/json"},
                            timeout=(20, 300))
    except requests.RequestException as exc:
        raise SafeStop("OpenAI送信結果不明。intentはGitHubに保存済み。自動再送禁止。") from exc
    if res.status_code != 200:
        raise SafeStop("OpenAI HTTP %d。intentは保存済み。送信状態を確認するまで自動再送禁止: %s"
                       % (res.status_code, res.text[:300]))
    return res.json()


def retrieve(api_key, response_id):
    if not re.fullmatch(r"resp_[A-Za-z0-9_-]+", response_id):
        raise ValueError("OPENAI_RECOVER_RESPONSE_ID の形式不正")
    res = requests.get("https://api.openai.com/v1/responses/" + response_id,
                       headers={"Authorization": "Bearer " + api_key},
                       timeout=(20, 180))
    if res.status_code != 200:
        raise SafeStop("OpenAI response取得失敗: HTTP " + str(res.status_code))
    return res.json()


def source_run_id(model):
    suffix = sha256(stable_bytes([SOURCE_RUN, SOURCE_COMMIT, SOURCE_KEY,
                                  SOURCE_SHA256, VERSION, model]))[:24]
    return "v0100-cue06-local-" + suffix


def artifact_paths(run, group):
    root = "main_experiment/runs/" + run
    key = group["key"]
    return root + "/intents/" + key + ".json", root + "/checkpoints/" + key + "/data.json"


def consume_response(pair, group, intent, response, previous):
    text = output_text(response)
    # Always quarantine and persist the received provider response, including
    # incomplete/empty/malformed responses. Never rePOST the same intent.
    if response.get("status") != "completed":
        rows = []
        issue = "provider_status: " + str(response.get("status"))
    elif not text:
        rows = []
        issue = "empty_response_text"
    else:
        try:
            rows = validate_rows(pair, group, text, previous)
            issue = None
        except Exception as exc:
            rows = []
            issue = type(exc).__name__ + ": " + str(exc)
    return {"schema": VERSION, "pair_id": pair["pair_id"], "group": group,
            "source_sha256": SOURCE_SHA256, "prompt_sha256": intent["prompt_sha256"],
            "request_id": group["key"] + "-gen", "response_id": response.get("id"),
            "model": response.get("model"), "status": "quarantined" if issue else "generated",
            "validation_error": issue, "rows": rows,
            "raw_response": response, "created_at": now()}


def run(*, github_token, api_key=None, state_dir,
        dry_run=True, allow_paid=False, other_writers_stopped=False,
        idle_confirmed=False, max_new_requests=24, pair_limit=None,
        model=MODEL_DEFAULT, recover_response_id=None,
        input_price_per_million=None, output_price_per_million=None,
        max_run_usd=20.0, sync_every=12):
    """Local-authoritative append-only work, batched verified GitHub backups.

    A committed local intent is never resent automatically, even if GitHub was
    unavailable when the API request was made. An authoritative response, when
    received, is atomically retained on disk before attempting synchronization.
    """
    if type(max_new_requests) is not int or not 0 <= max_new_requests <= 100:
        raise ValueError("MAX_NEW_REQUESTS must be 0..100")
    if type(sync_every) is not int or not 1 <= sync_every <= 40:
        raise ValueError("SYNC_EVERY must be 1..40")
    if not dry_run and not (allow_paid and other_writers_stopped):
        raise RuntimeError("有料本番はALLOW_PAIDとOTHER_WRITERS_STOPPEDをTrue")
    if not dry_run and (not input_price_per_million or not output_price_per_million):
        raise RuntimeError("OpenAI APIの最新価格（USD/百万token）を二つとも設定してください")
    if not dry_run and (max_run_usd <= 0 or input_price_per_million < 0 or output_price_per_million < 0):
        raise ValueError("06予算・API単価は正値で指定してください")
    if not dry_run and not api_key:
        raise RuntimeError("OPENAI_API_KEY が必要です")
    state_dir = Path(state_dir).expanduser().resolve()
    state_dir.mkdir(parents=True, exist_ok=True)
    gh = GitHub(github_token, state_dir=state_dir, confirmed_idle=idle_confirmed)
    all_pairs = load_handoff(gh)
    pairs = all_pairs
    if pair_limit is not None:
        if type(pair_limit) is not int or not 1 <= pair_limit <= len(all_pairs):
            raise ValueError("pair_limit must be 1..38")
        pairs = all_pairs[:pair_limit]
    run_id = source_run_id(model)
    root = "main_experiment/runs/" + run_id
    local = LocalJournal(state_dir, run_id)
    print("06 run:", run_id, "| pairs:", len(pairs), "| initial candidates:", len(pairs)*140)
    print("Source fixed:", SOURCE_RUN, SOURCE_COMMIT, SOURCE_KEY)
    print("Local journal:", local.root)
    if dry_run:
        for pair in pairs[:2]:
            print("DRY_RUN:",pair["pair_id"],pair["x"]["name"],"/",
                  pair["y"]["name"],"groups:",len(groups(pair["pair_id"])))
        print("DRY_RUN: no paid OpenAI POST, no GitHub writes")
        return {"run_id":run_id,"dry_run":True,"pairs":len(pairs),
                "local_dir":str(local.root),"github_writes":0}

    manifest = {"schema":VERSION, "protocol":"0.100", "run_id":run_id,
                "mode":"main", "step":"06_cue_generation",
                "source_run":SOURCE_RUN, "source_commit":SOURCE_COMMIT,
                "source_chunk":SOURCE_KEY, "source_sha256":SOURCE_SHA256,
                "model":model, "reasoning_effort":REASONING,
                "initial_per_pair":140, "groups_per_pair":24, "round":0,
                "storage":"local-atomic-json+csv--github-immutable-batch-zip",
                "candidates_are_not_07_approved":True,
                "source_pair_ids":[p["pair_id"] for p in all_pairs]}
    local_manifest = local.root/"manifest.json"
    if local_manifest.exists() and local_manifest.read_bytes()!=stable_bytes(manifest):
        raise SafeStop("06ローカルrun manifestが固定条件と不一致")
    atomic_write(local_manifest,stable_bytes(manifest))
    gh.append(root+"/manifest.json",stable_bytes(manifest))
    restored = local.restore(gh,root)
    print("GitHub ZIP checkpoints:",restored,"| local groups:",
          sum(kind=="results" for kind,_,_ in local.all_entries()))

    sent=0
    completed=0
    quarantined=0
    blocked=[]
    cost=0.0
    synced_entries=0
    sync_files = sync_every * 2

    try:
        for pair in pairs:
            previous=[]
            for group in groups(pair["pair_id"]):
                key=group["key"]
                question=prompt(pair,group)
                fingerprint=sha256(question.encode("utf-8"))
                want={"schema":VERSION,"pair_id":pair["pair_id"],
                      "pair_sha256":sha256(stable_bytes(pair)),
                      "group":group,"prompt":question,"prompt_sha256":fingerprint,
                      "model":model,"reasoning_effort":REASONING,
                      "max_output_tokens":4000,"source_sha256":SOURCE_SHA256}
                expected=stable_bytes(want)
                prior_intent=local.read("intents",key)
                prior_result=local.read("results",key)
                if prior_intent is not None and prior_intent != expected:
                    raise SafeStop("固定06リクエストが既存intentと不一致: "+key)
                if prior_result is not None:
                    if prior_intent is None:
                        raise SafeStop("06結果は存在するが送信intentがありません: "+key)
                    record=json.loads(prior_result)
                    if (record.get("schema")!=VERSION or
                        record.get("group")!=group or
                        record.get("prompt_sha256")!=fingerprint or
                        record.get("source_sha256")!=SOURCE_SHA256):
                        raise SafeStop("保存済み06チェックポイント契約不一致: "+key)
                    usage=record.get("raw_response",{}).get("usage") or {}
                    cost+=(usage.get("input_tokens",len(question.encode("utf-8"))+256)*
                           input_price_per_million+
                           usage.get("output_tokens",4000)*
                           output_price_per_million)/1_000_000
                    if record["status"]=="quarantined":
                        quarantined+=1
                        blocked.append(key+" quarantined")
                        break
                    if record["status"]!="generated" or len(record.get("rows",[]))!=group["count"]:
                        raise SafeStop("保存済み06結果の文数不一致: "+key)
                    previous.extend(record["rows"])
                    completed+=1
                    continue

                outbox=state_dir/"outbox"/(key+".json")
                if prior_intent is not None:
                    # Never submit again. Resolve from outbox or explicit Response ID.
                    if outbox.exists():
                        response=json.loads(outbox.read_text(encoding="utf-8"))
                    elif recover_response_id:
                        response=retrieve(api_key,recover_response_id)
                        if response.get("metadata",{}).get("group") != key:
                            raise SafeStop("回収Responseのgroup ID不一致: "+key)
                        atomic_write(outbox,stable_bytes(response))
                    else:
                        blocked.append(key+" intent without response: manual recovery required")
                        break
                else:
                    if sent>=max_new_requests:
                        break
                    input_upper=len(question.encode("utf-8"))+256
                    reserved=(input_upper*input_price_per_million+
                              4000*output_price_per_million)/1_000_000
                    if cost+reserved>max_run_usd:
                        raise SafeStop("06の費用予約上限超過。既存費用と単価を再確認")
                    # Local intent fsync MUST precede any billable network POST.
                    local.save("intents",key,expected)
                    response=send_once(api_key,want,model=model)
                    atomic_write(outbox,stable_bytes(response))
                    sent+=1
                    usage=response.get("usage") or {}
                    cost+=(usage.get("input_tokens",input_upper)*input_price_per_million+
                           usage.get("output_tokens",4000)*output_price_per_million)/1_000_000

                if response.get("metadata",{}).get("group") not in (None,key):
                    raise SafeStop("OpenAI応答metadataのgroup不一致: "+key)
                record=consume_response(pair,group,want,response,previous)
                local.save("results",key,stable_bytes(record))
                if record["status"]=="quarantined":
                    quarantined+=1
                    blocked.append(key+" quarantined; 07/手動診断待ち")
                    break
                completed+=1
                previous.extend(record["rows"])
                print("locally saved",key,"%d/%d"%(len(previous),140),flush=True)
                unsynced=sum((kind,key) not in local.synced
                             for kind,key,_ in local.all_entries())
                if unsynced>=sync_files:
                    synced_entries+=local.flush(gh,root,batch_files=sync_files)
                    print("GitHub batched ZIP sync:",synced_entries,"journal entries")
            if sent>=max_new_requests or blocked:
                break
    finally:
        # Keep CSV and JSON on disk even when GitHub rate limits are exhausted.
        csv_count=local.export_csv()
        print("Local CSV rows:",csv_count,"|",local.root/"cue_candidates.csv")
        try:
            synced_entries+=local.flush(gh,root,batch_files=sync_files)
            print("GitHub sync complete, entries this session:",synced_entries)
        except SafeStop as exc:
            print("GitHub sync pending. Local journal is durable; keep this folder:",str(exc))
            raise

    report={"run_id":run_id,"source_commit":SOURCE_COMMIT,
            "new_api_requests":sent,"saved_group_records_seen":completed,
            "quarantined":quarantined,"blocked":blocked,
            "local_candidates_csv":str(local.root/"cue_candidates.csv"),
            "local_group_rows":csv_count,
            "github_zip_archives":len(local.remote_names),
            "github_usage":gh.usage(),
            "local_cost_estimate_usd":round(cost,6),
            "note":"07 quality/distance audit NOT performed; quality_status=pending"}
    print(json.dumps(report,indent=2,ensure_ascii=False))
    return report
