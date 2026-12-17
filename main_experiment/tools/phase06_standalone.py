"""Phase 06 standalone local Jupyter runner, protocol 0.100.

Runtime: Python 3.10+, requests. No git clone and no repository imports.
Read an immutable 05 cue handoff; produce 140 initial cue *candidates*
per pair in 24 prescribed groups. GitHub is the durable journal.
NO 07 quality/distance judgments or 05 formal adoption are made here.
"""
from __future__ import annotations

import base64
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
VERSION = "phase06-local-standalone-v1"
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
    def __init__(self, token, *, state_dir, confirmed_idle=False):
        if not token:
            raise ValueError("GITHUB_RESULTS_TOKEN が必要です")
        self.token = token
        self.s = requests.Session()
        self.base = "https://api.github.com/repos/" + REPO
        self.ledger = Path(state_dir) / "phase06_github_rate.json"
        self.ledger.parent.mkdir(parents=True, exist_ok=True)
        if self.ledger.exists():
            self.times = json.loads(self.ledger.read_text()).get("times", [])
            self.wait_until = 0
        else:
            self.times = []
            self.wait_until = 0 if confirmed_idle else time.time() + 3600

    def capacity(self):
        t = time.time()
        self.times = sorted(x for x in self.times if x > t - 3600)
        self.ledger.write_text(json.dumps({"times": self.times}))
        if t < self.wait_until:
            raise SafeStop("GitHub直近60分の使用履歴がないため安全待機中。"
                           "本日の初回実行で過去60分利用がなければ"
                           "GITHUB_IDLE_60M_CONFIRMED=Trueにしてください。")
        if len(self.times) >= 450:
            raise SafeStop("GitHub通常API枠450/60分に到達。60分の回復待ちが必要です。")

    def request(self, method, path, **kw):
        self.capacity()
        self.times.append(time.time())
        self.ledger.write_text(json.dumps({"times": self.times}))
        url = self.base + path
        try:
            res = self.s.request(method, url, headers={
                "Authorization": "Bearer " + self.token,
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
            }, timeout=(15, 180), allow_redirects=False, **kw)
        except requests.RequestException as exc:
            raise SafeStop("GitHub通信結果が不明です。結果を再確認してください。") from exc
        if res.status_code in (403, 429) or res.status_code >= 500:
            raise SafeStop("GitHub API一時停止: HTTP " + str(res.status_code))
        return res

    def get(self, path, *, ref=BRANCH, missing_ok=False):
        from urllib.parse import quote
        res = self.request("GET", "/contents/" + quote(path, safe="/"),
                           params={"ref": ref})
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
        from urllib.parse import quote
        prior = self.get(path, missing_ok=True)
        if prior is not None:
            if prior != raw:
                raise SafeStop("既存GitHubファイルと異なる内容の追記は禁止: " + path)
            return False
        res = self.request("PUT", "/contents/" + quote(path, safe="/"),
                           json={"message": "06 append immutable checkpoint " + path.rsplit("/", 1)[-1],
                                 "content": base64.b64encode(raw).decode("ascii"),
                                 "branch": BRANCH})
        if res.status_code not in (200, 201):
            # No second write. Check whether the first write succeeded.
            check = self.get(path, missing_ok=True)
            if check != raw:
                raise SafeStop("GitHub保存結果が不明。再POST禁止: " + path)
        saved = self.get(path)
        if saved != raw:
            raise SafeStop("GitHub保存後の読み戻し不一致: " + path)
        return True

    def usage(self):
        self.capacity()
        return {"used_last_hour": len(self.times), "normal_limit": 450}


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
        idle_confirmed=False, max_new_requests=2, pair_limit=None,
        model=MODEL_DEFAULT, recover_response_id=None,
        input_price_per_million=None, output_price_per_million=None,
        max_run_usd=20.0):
    if max_new_requests < 0 or max_new_requests > 100:
        raise ValueError("MAX_NEW_REQUESTS must be 0..100")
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
    pairs = load_handoff(gh)
    if pair_limit is not None:
        if type(pair_limit) is not int or not 1 <= pair_limit <= len(pairs):
            raise ValueError("pair_limit must be 1..38")
        pairs = pairs[:pair_limit]
    run_id = source_run_id(model)
    root = "main_experiment/runs/" + run_id
    print("06 run:", run_id, "| pairs:", len(pairs), "| initial candidates:", len(pairs)*140)
    print("source:", SOURCE_RUN, SOURCE_COMMIT, SOURCE_KEY)
    if dry_run:
        for pair in pairs[:2]:
            print("DRY_RUN:", pair["pair_id"], pair["x"]["name"], "/",
                  pair["y"]["name"], "groups:", len(groups(pair["pair_id"])))
        print("DRY_RUN: no GitHub writes, no paid OpenAI POST")
        return {"run_id": run_id, "dry_run": True, "pairs": len(pairs), "source": SOURCE_COMMIT}

    # Initial manifest is immutable, documents source, settings, and 07 handoff.
    manifest_path = root + "/manifest.json"
    config = {"schema": VERSION, "protocol": "0.100", "run_id": run_id,
              "mode": "main", "step": "06_cue_generation",
              "source_run": SOURCE_RUN, "source_commit": SOURCE_COMMIT,
              "source_chunk": SOURCE_KEY, "source_sha256": SOURCE_SHA256,
              "model": model, "reasoning_effort": REASONING,
              "initial_per_pair": 140, "groups_per_pair": 24, "round": 0,
              "candidates_are_not_07_approved": True,
              "source_pair_ids": [p["pair_id"] for p in load_handoff(gh)]}
    gh.append(manifest_path, stable_bytes(config))
    sent = 0
    completed = 0
    quarantined = 0
    blocked = []
    cumulative_estimate = 0.0
    # Pricing is user-supplied, deliberately not inferred from stale tables.
    for pair in pairs:
        previous = []
        for group in groups(pair["pair_id"]):
            intent_path, result_path = artifact_paths(run_id, group)
            existing_raw = gh.get(result_path, missing_ok=True)
            intent_raw = gh.get(intent_path, missing_ok=True)
            question = prompt(pair, group)
            fingerprint = sha256(question.encode("utf-8"))
            want_intent = {"schema": VERSION, "pair_id": pair["pair_id"],
                           "pair_sha256": sha256(stable_bytes(pair)),
                           "group": group, "prompt": question, "prompt_sha256": fingerprint,
                           "model": model, "reasoning_effort": REASONING,
                           "max_output_tokens": 4000,
                           "source_sha256": SOURCE_SHA256}
            if intent_raw is not None and json.loads(intent_raw) != want_intent:
                raise SafeStop("保存済み06要求の内容が不一致: " + group["key"])
            if existing_raw is not None:
                if intent_raw is None:
                    raise SafeStop("結果あり・送信intentなし: " + group["key"])
                record = json.loads(existing_raw)
                if (record.get("prompt_sha256") != fingerprint or
                        record.get("pair_id") != pair["pair_id"] or
                        record.get("group") != group or
                        record.get("source_sha256") != SOURCE_SHA256):
                    raise SafeStop("保存済み06成果物の固定条件不一致")
                old_usage = record.get("raw_response", {}).get("usage") or {}
                cumulative_estimate += (
                    old_usage.get("input_tokens", len(question.encode("utf-8")) + 256)
                    * input_price_per_million +
                    old_usage.get("output_tokens", 4000) * output_price_per_million
                ) / 1_000_000
                if record["status"] == "quarantined":
                    quarantined += 1
                    blocked.append(group["key"] + " quarantined")
                    break
                if len(record.get("rows", [])) != group["count"]:
                    raise SafeStop("06保存済み文数不一致")
                previous.extend(record["rows"])
                completed += 1
                continue
            if intent_raw is not None:
                # If a paid response is on local disk, only upload it;
                # otherwise require explicit recovery by provider response id.
                local = state_dir / "outbox" / (group["key"] + ".json")
                if local.exists():
                    response = json.loads(local.read_text(encoding="utf-8"))
                elif recover_response_id:
                    response = retrieve(api_key, recover_response_id)
                    if response.get("metadata", {}).get("group") != group["key"]:
                        raise SafeStop("回収responseのgroup ID不一致")
                    local.parent.mkdir(parents=True, exist_ok=True)
                    local.write_bytes(stable_bytes(response))
                else:
                    blocked.append(group["key"] + " intent without response")
                    # Cannot move to later groups of same pair: near-duplicate checks require prior.
                    break
            else:
                if sent >= max_new_requests:
                    break
                # Worst-case conservative reservation: UTF-8 bytes + margin
                # input tokens, full output token cap (includes reasoning).
                input_upper = len(question.encode("utf-8")) + 256
                reserved = (input_upper * input_price_per_million +
                            4000 * output_price_per_million) / 1_000_000
                # New runs only; this guard does not substitute for the global
                # shared $20 ledger from other stages and sessions.
                if cumulative_estimate + reserved > max_run_usd:
                    raise SafeStop("06設定予算を超える可能性。料金・他工程と合算して確認")
                gh.append(intent_path, stable_bytes(want_intent))
                response = send_once(api_key, want_intent, model=model)
                local = state_dir / "outbox" / (group["key"] + ".json")
                local.parent.mkdir(parents=True, exist_ok=True)
                temp = local.with_suffix(".tmp")
                with temp.open("wb") as f:
                    f.write(stable_bytes(response))
                    f.flush()
                    os.fsync(f.fileno())
                temp.replace(local)
                sent += 1
                usage = response.get("usage") or {}
                cumulative_estimate += ((usage.get("input_tokens", input_upper) *
                                         input_price_per_million +
                                         usage.get("output_tokens", 4000) *
                                         output_price_per_million) / 1_000_000)
            record = consume_response(pair, group, want_intent, response, previous)
            gh.append(result_path, stable_bytes(record))
            if record["status"] == "quarantined":
                quarantined += 1
                blocked.append(group["key"] + " quarantined")
                break
            completed += 1
            previous.extend(record["rows"])
            print("saved", pair["pair_id"], group["key"],
                  "%d/%d" % (len(previous), 140),
                  "GitHub:", result_path, flush=True)
        if sent >= max_new_requests or blocked:
            break
    report = {"run_id": run_id, "source_commit": SOURCE_COMMIT,
              "new_api_requests": sent, "saved_group_records_seen": completed,
              "quarantined": quarantined, "blocked": blocked,
              "local_cost_estimate_usd": round(cumulative_estimate, 6),
              "note": "07 quality/distance audit NOT performed; all rows are candidates"}
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return report
