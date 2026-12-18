"""Mandatory Phase 05 independent confirmation and BH finalization.

The independently generated 32 X + 32 Y sentences per pair are distinct from
the exploration/train texts and from all frozen cues. A separate AI audit and
signed sampled human review are mandatory. This module evaluates the frozen
exploration probes, never refits them. No skipped approval is called 'pass'.
"""
import csv
import hashlib
import io
import json
import math
import re
from collections import Counter
from pathlib import Path

from main_experiment.common.checkpoint import Checkpoint
from main_experiment.common.validation import json_bytes, sha256
from main_experiment import phase04_v0100 as p04


class _LazyModule:
    """Import a runtime-only phase module on first use (Colab), not at import time."""
    def __init__(self, name):
        self._name = name

    def __getattr__(self, attr):
        import importlib
        try:
            module = importlib.import_module(self._name)
        except ImportError as exc:
            raise AttributeError(f"{self._name} is unavailable: {exc}") from exc
        return getattr(module, attr)


p03 = _LazyModule("main_experiment.phase03_v0100")
p05 = _LazyModule("main_experiment.phase05_v0100")

STYLES = ("structure", "action", "situation", "function")
LABELS = ("X", "Y")
REQUIRED_GROUPS = {(label, style) for label in LABELS for style in STYLES}
STEP = "05_concept_selection"
MAX_OUT = 10500


def _as_json(storage, run, filename, ref):
    raw = storage.read_bytes(f"main_experiment/runs/{run}/{filename}", ref=ref)
    return json.loads(raw), sha256(raw)


def _csv_verified(storage, run, filename, manifest, ref):
    meta = manifest["files"][filename]
    if not isinstance(meta, dict) or not re.fullmatch(r"[a-f0-9]{64}", meta["sha256"]):
        raise RuntimeError(f"07 file hash missing: {filename}")
    path = meta.get("path") or f"main_experiment/runs/{run}/{filename}"
    raw = storage.read_bytes(path, ref=ref)
    if sha256(raw) != meta["sha256"]:
        raise RuntimeError(f"07 hash mismatch: {filename}")
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    return rows, meta["sha256"]


def verify_frozen_cues(storage, run, ref, pairs):
    manifest, hash_manifest = _as_json(storage, run, "manifest.json", ref)
    if (manifest.get("run_id", manifest.get("run")) != run
            or manifest.get("formal_adopted") is not True
            or manifest.get("input_frozen") is not True):
        raise RuntimeError("07 is not frozen and researcher-adopted")
    if (manifest.get("standard_protocol_audit_pass") is not True
            and manifest.get("researcher_exception_approved") is not True):
        raise RuntimeError("07 has neither standard audit pass nor documented exception")
    cues, hash_cues = _csv_verified(storage, run, "selected_cues.csv", manifest, ref)
    catalog, hash_pairs = _csv_verified(storage, run, "concept_pairs.csv", manifest, ref)
    by_id = {r["pair_id"]: r for r in catalog}
    if len(by_id) != len(catalog) or set(by_id) != set(pairs):
        raise RuntimeError("07 and 05 have different pair sets")
    for pid, src in pairs.items():
        record = by_id[pid]
        if src["x"]["name"] != record["x"] or src["y"]["name"] != record["y"]:
            raise RuntimeError("07 pair X/Y identity mismatch: " + pid)
    ids = set()
    counter = Counter()
    by_pair = {}
    for cue in cues:
        cid, pid = cue["id"], cue["pair_id"]
        if (cid in ids or pid not in pairs or not cue["text"].strip()
                or str(cue.get("formal_adopted")).lower() != "true"):
            raise RuntimeError("07 cue validity failed")
        ids.add(cid)
        counter[pid, cue["kind"], cue["style"]] += 1
        by_pair.setdefault(pid, []).append(cue)
    if len(cues) != 24 * len(pairs):
        raise RuntimeError("07 cue count mismatch")
    for pid in pairs:
        for style in STYLES:
            if counter[pid, "related", style] != 5 or counter[pid, "unrelated", style] != 1:
                raise RuntimeError("07 style quota mismatch")
    return {
        "manifest_sha256": hash_manifest, "cues_sha256": hash_cues,
        "pairs_sha256": hash_pairs, "run": run,
        "researcher_exception_approved": manifest.get("researcher_exception_approved") is True,
        "audit_waivers": manifest.get("audit_waivers"),
        "protocol_deviations": manifest.get("protocol_deviations", []),
    }, by_pair


def _normalize(text):
    return " ".join(str(text).casefold().split())


def _safe_text(text, x, y, prior, labels):
    if not isinstance(text, str) or len(text.split()) < 7 or len(text.split()) > 90:
        raise RuntimeError("Independent sentence length invalid")
    if _normalize(text) in prior:
        raise RuntimeError("Independent sentence identical to prior text")
    clean = " " + re.sub(r"[^a-z0-9]+", " ", text.casefold()) + " "
    for name in labels:
        if len(name) > 2 and (" " + name + " ") in clean:
            raise RuntimeError("Independent sentence exposes concept/alias: " + name)
    if not text.rstrip().endswith((".", "!", "?")):
        raise RuntimeError("Independent text is not a complete sentence")
    return text.strip()


def _schema_groups():
    group = {
        "type": "object", "properties": {
            "label": {"type": "string", "enum": ["X", "Y"]},
            "style": {"type": "string", "enum": list(STYLES)},
            "texts": {"type": "array", "items": {"type": "string"}},
        }, "required": ["label", "style", "texts"], "additionalProperties": False,
    }
    return {
        "type": "object", "properties": {"groups": {"type": "array", "items": group}},
        "required": ["groups"], "additionalProperties": False,
    }


def _schema_audit():
    item = {
        "type": "object", "properties": {
            "id": {"type": "string"},
            "pass": {"type": "boolean"},
            "reason": {"type": "string"},
        }, "required": ["id", "pass", "reason"], "additionalProperties": False,
    }
    return {
        "type": "object", "properties": {"reviews": {"type": "array", "items": item}},
        "required": ["reviews"], "additionalProperties": False,
    }


def _response_body(reply):
    if not reply.get("id") or reply.get("status") != "completed":
        raise RuntimeError("OpenAI response not completed; recover by response ID manually")
    messages = []
    for unit in reply.get("output", []):
        for c in unit.get("content", []):
            if c.get("type") == "output_text":
                messages.append(c.get("text", ""))
    if not messages:
        raise RuntimeError("OpenAI response does not contain output_text")
    return json.loads("".join(messages))


def _request(cp, key, model, api_key, prompt, schema, budget, pricing):
    """Write intent BEFORE the paid POST. Ambiguous outcomes are never auto-retried."""
    import requests
    done = p05.get(cp, key)
    if done is not None:
        return done["body"]
    intent = key.replace("result-", "intent-")
    if p05.get(cp, intent) is not None:
        raise RuntimeError(f"Unresolved paid API intent: {intent}. Do not automatically retry.")
    if budget["remaining_calls"] <= 0:
        raise RuntimeError("MAX_CONFIRM_CALLS limit reached; resume later without changing run ID")
    max_out = MAX_OUT
    ceiling = (len(prompt) / 2.0 / 1e6) * pricing[0] + (max_out / 1e6) * pricing[1]
    if budget["spent_ceiling"] + ceiling > budget["max_usd"]:
        raise RuntimeError("Confirmation budget ceiling reached before POST")
    cp.save(intent, STEP, {"data.json": json_bytes({
        "request_key": key, "model": model, "prompt_sha256": sha256(prompt.encode()),
        "estimated_ceiling_usd": ceiling, "state": "posted_or_unknown",
    })})
    budget["remaining_calls"] -= 1
    body = {
        "model": model,
        "input": prompt,
        "max_output_tokens": max_out,
        "text": {"format": {
            "type": "json_schema", "name": "phase05_validation",
            "strict": True, "schema": schema,
        }},
    }
    try:
        r = requests.post("https://api.openai.com/v1/responses",
            headers={"Authorization": "Bearer " + api_key, "Content-Type": "application/json"},
            json=body, timeout=(15, 300))
        r.raise_for_status()
        reply = r.json()
        value = _response_body(reply)
    except BaseException:
        # Persisted intent prevents duplicate billing or a hidden retry.
        raise
    cp.save(key, STEP, {"data.json": json_bytes({
        "response_id": reply["id"], "model": model,
        "usage": reply.get("usage", {}), "body": value,
        "request_sha256": sha256(json_bytes(body)),
    })})
    budget["spent_ceiling"] += ceiling
    return value


def _source_pairs(storage, cpu_run, cpu_ref):
    cpu = p04.snapshot(storage, cpu_run, cpu_ref)
    meta = p05.get(cpu, "probe-cpu-source")
    if not meta or meta["mode"] != "explore":
        raise RuntimeError("04 exploration source missing")
    source_run = meta["source"]["source_run"]
    source_ref = meta["source"]["source_commit"]
    source = p04.snapshot(storage, source_run, source_ref)
    return cpu, source, source_run, source_ref


def _candidate_rows(raw, pid, pair, source, by_pair):
    groups = raw.get("groups", [])
    if len(groups) != 8 or {(g["label"], g["style"]) for g in groups} != REQUIRED_GROUPS:
        raise RuntimeError("The independent confirmation must have eight X/Y/style groups")
    old = p05.get(source, "probe-approved-explore-" + pid)
    if old is None or len(old["rows"]) != 96:
        raise RuntimeError("Prior independent train/explore texts are unavailable")
    prior = {_normalize(r["text"]) for r in old["rows"]}
    prior.update(_normalize(c["text"]) for c in by_pair[pid])
    labels = set()
    for concept in (pair["x"], pair["y"]):
        for word in [concept["name"], *(concept.get("aliases") or [])]:
            n = re.sub(r"[^a-z0-9]+", " ", word.casefold()).strip()
            if n:
                labels.add(n)
    rows = []
    for group in sorted(groups, key=lambda g: (g["label"], STYLES.index(g["style"]))):
        if len(group["texts"]) != 8:
            raise RuntimeError("32 per label; 8 sentences per style mandatory")
        for j, text in enumerate(group["texts"]):
            text = _safe_text(text, pair["x"], pair["y"], prior, labels)
            norm = _normalize(text)
            prior.add(norm)
            rows.append({
                "id": f"confirm-{pid}-{group['label']}-{group['style']}-{j:02d}",
                "pair_id": pid, "split": "confirm", "label": group["label"],
                "style": group["style"], "text": text, "quality_status": "pass",
            })
    p04.labels(rows, "confirm")
    return rows


def _review_sample(rows, pid):
    # 14 evenly spread X/Y and 4 styles, stable across reconnects.
    ordered = sorted(rows, key=lambda r: hashlib.sha256(r["id"].encode()).hexdigest())
    sample = []
    counts = Counter()
    for r in ordered:
        target = 2 if r["style"] in ("structure", "action", "situation") else 1
        if counts[r["label"], r["style"]] < target:
            sample.append(r)
            counts[r["label"], r["style"]] += 1
    if len(sample) != 14:
        raise RuntimeError("human audit 14 per pair")
    return sample


class HumanReviewPending(RuntimeError):
    """The verification run must stop until the researcher reviews real sentences."""

    def __init__(self, sampled, cp, destination):
        super().__init__("05の人手監査が未完了です。Colabの監査画面で評価してください。")
        self.sampled = sampled
        self.cp = cp
        self.destination = destination


def _human_review(path, sampled, cp):
    expected = {r["id"] for r in sampled}
    dest = Path(path or "/content/phase05_human_review_final.csv")
    if not dest.is_file():
        # After Colab restarts, a previously signed and GitHub-verified audit
        # remains valid without requiring the ephemeral local CSV again.
        if "05-human-audit" in cp.manifest["chunks"]:
            saved = p05.get(cp,"05-human-audit")
            rows = saved.get("rows", [])
            if (len(rows)==len(sampled)
                    and {r["id"] for r in rows}==expected
                    and all(r.get("decision","").lower()=="pass"
                            and r.get("reviewer","").strip()
                            and r.get("reason","").strip() for r in rows)
                    and sha256(json_bytes(rows))==saved.get("sha256")
                    and all(next(x for x in sampled if x["id"]==r["id"])["text"]==r.get("text")
                            for r in rows)):
                return rows
            raise RuntimeError("GitHub saved human review is incomplete or changed")
        raise HumanReviewPending(sampled, cp, dest)
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if {r["id"] for r in rows} != expected or len(rows) != len(expected):
        raise RuntimeError("Human review CSV IDs do not match deterministic 14/pair selection")
    for item in rows:
        if (item["decision"].strip().lower() != "pass"
                or not item["reviewer"].strip() or not item["reason"].strip()):
            raise RuntimeError("Human review must contain explicit pass, reviewer and reason")
        original = next(r for r in sampled if r["id"] == item["id"])
        if item["text"] != original["text"] or item["pair_id"] != original["pair_id"]:
            raise RuntimeError("Human review source mismatch")
    return rows



def _drafts(cp):
    """Use the latest committed review state. No uncommitted click is called saved."""
    keys = [k for k in cp.manifest["chunks"] if k.startswith("05-human-review-draft-")]
    if not keys:
        return {}
    latest = max(keys, key=lambda k: int(k.rsplit("-", 1)[-1]))
    record = p05.get(cp, latest)
    if record.get("schema") != "05-human-review-draft-v1":
        raise RuntimeError("Unexpected saved human review schema")
    return dict(record["decisions"])


def _save_draft(cp, expected_ids, draft):
    if not set(draft).issubset(set(expected_ids)):
        raise RuntimeError("Human draft has unknown IDs")
    for item in draft.values():
        if item.get("decision") not in ("pass", "fail", ""):
            raise RuntimeError("Invalid human audit decision")
    keys = [k for k in cp.manifest["chunks"] if k.startswith("05-human-review-draft-")]
    seq = max((int(k.rsplit("-", 1)[-1]) for k in keys), default=0) + 1
    key = f"05-human-review-draft-{seq:05d}"
    cp.save(key, STEP, {"data.json": json_bytes({
        "schema":"05-human-review-draft-v1", "decisions":draft,
        "expected_count":len(expected_ids),
    })})
    rec = p05.get(cp,key)
    if rec["decisions"] != draft:
        raise RuntimeError("GitHub人手監査途中保存の読み戻し不一致")
    return key


def render_human_review_ui(pending):
    """Interactive Colab-only audit: 14 genuine sentences per pair, GitHub resume.

    Every sentence must receive an explicit pass/fail, reviewer and reason.
    There is no approve-all button. Saved decisions are not inferred or defaulted.
    """
    import html
    import ipywidgets as w
    from IPython.display import display

    cp = pending.cp
    sample = pending.sampled
    destination = Path(pending.destination)
    by_id = {r["id"]:r for r in sample}
    if len(by_id) != len(sample):
        raise RuntimeError("Sampled review IDs are not unique")
    pairs = sorted({r["pair_id"] for r in sample})
    draft = _drafts(cp)
    if not set(draft).issubset(by_id):
        raise RuntimeError("Saved draft does not match frozen audit sample")
    # A recovered draft is only pre-filled with decisions that were truly saved.
    known_reviewer = next((d.get("reviewer","") for d in draft.values()
                           if d.get("reviewer","").strip()), "")
    reviewer = w.Text(value=known_reviewer,description="監査者名",style={"description_width":"initial"},
                      placeholder="実際に監査した人の名前")
    pair_picker = w.Dropdown(options=[(f"{i+1:02d}/{len(pairs)} {pid}",pid)
                                      for i,pid in enumerate(pairs)],
                             description="確認ペア",style={"description_width":"initial"})
    previous = w.Button(description="前のペア",button_style="")
    next_button = w.Button(description="次のペア",button_style="")
    save = w.Button(description="GitHubへ途中保存",button_style="info")
    finish = w.Button(description="全件判定を確定・CSV保存",button_style="success")
    status = w.HTML()
    content = w.VBox()
    callbacks_suspended = [False]

    def pair_rows():
        return [r for r in sample if r["pair_id"]==pair_picker.value]

    def snapshot_controls():
        if callbacks_suspended[0]:
            return
        for r in pair_rows():
            controls = widgets_by_id.get(r["id"])
            if not controls:
                continue
            good, bad, reason = controls
            d = "pass" if good.value else "fail" if bad.value else ""
            draft[r["id"]] = {"decision":d, "reviewer":reviewer.value.strip(),
                              "reason":reason.value.strip()}
        refresh_status()

    def refresh_status(message=""):
        evaluated = sum(v.get("decision") in ("pass","fail") and
                        bool(v.get("reviewer","").strip()) and
                        bool(v.get("reason","").strip()) for v in draft.values())
        failed = sum(v.get("decision")=="fail" for v in draft.values())
        status.value = ("<b>人手監査：</b>"
                        +f"{evaluated}/{len(sample)} 件（不合格 {failed} 件）"
                        +"　チェック操作だけではGitHubに書き込まれません。"
                        +("<p>"+html.escape(message)+"</p>" if message else ""))

    widgets_by_id = {}

    def show_pair(change=None):
        callbacks_suspended[0]=True
        try:
            widgets_by_id.clear()
            blocks = []
            for i, r in enumerate(pair_rows(), 1):
                saved = draft.get(r["id"], {})
                previous_decision = saved.get("decision","")
                good = w.Checkbox(value=previous_decision=="pass",description="合格",indent=False,
                                  layout=w.Layout(width="100px"))
                bad = w.Checkbox(value=previous_decision=="fail",description="不合格",indent=False,
                                 layout=w.Layout(width="110px"))
                reason = w.Textarea(value=saved.get("reason",""),description="判断理由",
                                    placeholder="文章の妥当性・違和感など",
                                    layout=w.Layout(width="95%",height="52px"),
                                    style={"description_width":"initial"})
                widgets_by_id[r["id"]] = (good,bad,reason)
                # Checkbox mutual exclusion; no implicit approval of unreviewed items.
                def changed_good(change, row=r, opposite=bad):
                    if change["new"] and opposite.value:
                        opposite.value=False
                    draft[row["id"]]={"decision":"pass" if change["new"] else
                                     ("fail" if opposite.value else ""),
                                     "reviewer":reviewer.value.strip(),
                                     "reason":widgets_by_id[row["id"]][2].value.strip()}
                    refresh_status()
                def changed_bad(change, row=r, opposite=good):
                    if change["new"] and opposite.value:
                        opposite.value=False
                    draft[row["id"]]={"decision":"fail" if change["new"] else
                                     ("pass" if opposite.value else ""),
                                     "reviewer":reviewer.value.strip(),
                                     "reason":widgets_by_id[row["id"]][2].value.strip()}
                    refresh_status()
                def changed_reason(change, row=r):
                    previous = draft.get(row["id"],{})
                    draft[row["id"]]={"decision":previous.get("decision",""),
                                     "reviewer":reviewer.value.strip(),
                                     "reason":change["new"].strip()}
                    refresh_status()
                good.observe(changed_good,names="value")
                bad.observe(changed_bad,names="value")
                reason.observe(changed_reason,names="value")
                label = (f"<b>{i}. {html.escape(r['id'])}</b>　"
                         f"正解ラベル：{html.escape(r['label'])}／"
                         f"意味タイプ：{html.escape(r['style'])}<br/>"
                         f"{html.escape(r['text'])}")
                blocks.append(w.VBox([w.HTML(value=label),w.HBox([good,bad]),reason],
                                     layout=w.Layout(border="1px solid #aaa",padding="8px")))
            content.children=tuple(blocks)
        finally:
            callbacks_suspended[0]=False
        refresh_status()

    def navigate(offset):
        choices=pairs
        idx=choices.index(pair_picker.value)
        if 0<=idx+offset<len(choices):
            pair_picker.value=choices[idx+offset]

    def save_progress(_):
        snapshot_controls()
        try:
            key = _save_draft(cp, by_id, draft)
            refresh_status("GitHubへ途中保存しました："+key)
        except Exception as error:
            refresh_status("途中保存に失敗しました："+str(error))
            raise

    def finalize(_):
        snapshot_controls()
        if len(draft)!=len(by_id):
            refresh_status("未判定の文章があります。全件を確認してください。")
            return
        if any(not d.get("reviewer","").strip() or
               not d.get("reason","").strip() or
               d.get("decision") not in ("pass","fail") for d in draft.values()):
            refresh_status("各文章の判定・監査者名・判断理由が必要です。")
            return
        if any(d["decision"]=="fail" for d in draft.values()):
            refresh_status("不合格があります。正式確認には不合格文の再生成・再監査が必要です。"
                           "不合格を合格として扱わないでください。")
            save_progress(None)
            return
        # Save remotely before producing the final CSV.
        save_progress(None)
        destination.parent.mkdir(parents=True, exist_ok=True)
        cols=("id","pair_id","label","style","text","decision","reviewer","reason")
        with destination.open("w",encoding="utf-8",newline="") as fp:
            writer=csv.DictWriter(fp,fieldnames=cols)
            writer.writeheader()
            for row in sample:
                writer.writerow({**{k:row[k] for k in cols[:5]},
                                 **draft[row["id"]]})
        refresh_status("全件の監査CSVを確定しました："+str(destination)+
                       "。次の「独立確認を再開」セルを実行してください。")

    pair_picker.observe(show_pair,names="value")
    previous.on_click(lambda _:navigate(-1))
    next_button.on_click(lambda _:navigate(1))
    save.on_click(save_progress)
    finish.on_click(finalize)
    reviewer.observe(lambda change: snapshot_controls(),names="value")
    show_pair()
    display(w.VBox([w.HTML("<h3>05後半：人手文章監査（Colab画面）</h3>"
                           "<p>各ペア14文を表示。合格/不合格と理由を手動で記録します。"
                           "監査者名も必須です。未判定・不合格を自動承認しません。</p>"),
                    reviewer,w.HBox([previous,pair_picker,next_button]),
                    status,content,w.HBox([save,finish])]))
    return {"destination":str(destination),"count":len(sample)}

def run_confirmation(*, storage, cpu_run, cpu_ref, seven_run, confirm_run,
                     model, api_key, max_calls, max_usd, input_price, output_price,
                     human_csv, batch_size, publish, implementation_revision):
    """Mandatory 05後半. No mode to bypass independent confirmation or BH."""
    if not publish:
        raise RuntimeError("05後半は保存必須です。ALLOW_GITHUB_WRITE=True を指定してください")
    if not re.fullmatch(r"v0100-[a-z0-9-]{8,}", confirm_run):
        raise RuntimeError("Invalid independent-confirmation run ID")
    if not 1 <= batch_size <= 32 or not (0 < max_usd <= 100):
        raise RuntimeError("Invalid GPU batch / budget")
    if min(input_price, output_price) <= 0:
        raise RuntimeError("Current model prices must be explicitly confirmed")
    if max_calls < 0:
        raise RuntimeError("MAX_CONFIRM_CALLS must be nonnegative")
    cpu, source, source_run, source_ref = _source_pairs(storage, cpu_run, cpu_ref)
    # 05前半の source and frozen 04 exploration evidence must match precisely.
    if cpu.manifest["mode"] != "main" or source.manifest["mode"] != "main":
        raise RuntimeError("Only formal source runs may be used")
    pairs = {}
    for key in cpu.manifest["chunks"]:
        if key.startswith("probe-explore-"):
            pid = key[len("probe-explore-"):]
            data = p05.get(cpu, key)
            if data["probe_pass"] is True:
                approved = p05.get(source, "probe-approved-explore-" + pid)
                if approved is None or len(approved["rows"]) != 96:
                    raise RuntimeError("Missing independent train/explore provenance: "+pid)
                pairs[pid] = approved["pair"]
    if not pairs:
        raise RuntimeError("No verified exploratory probes")
    ref = storage.head()
    freeze, cues = verify_frozen_cues(storage, seven_run, ref, pairs)
    cp = Checkpoint(storage, confirm_run, code_commit=cpu.manifest["code_commit"],
                    config_sha256=cpu.manifest["config_sha256"], mode="main")
    source_meta = {"cpu_run": cpu_run, "cpu_ref": cpu_ref,
        "source_run": source_run, "source_ref": source_ref, "cue_freeze": freeze,
        "model": model, "implementation_revision": implementation_revision,
        "method": "fixed-exploration-probe/independent-32-per-label/v1"}
    if "05-confirm-source" in cp.manifest["chunks"]:
        if p05.get(cp, "05-confirm-source") != source_meta:
            raise RuntimeError("Continuation source or experiment condition changed")
    else:
        cp.save("05-confirm-source", STEP, {"data.json": json_bytes(source_meta)})
    budget = {"remaining_calls": max_calls, "max_usd": float(max_usd), "spent_ceiling": sum(
        p05.get(cp, key)["estimated_ceiling_usd"]
        for key in cp.manifest["chunks"] if key.startswith("intent-confirm-")
    )}
    rows_by_pair = {}
    audit_sample = []
    for pid, pair in sorted(pairs.items()):
        key = "result-confirm-text-" + pid
        prior = p05.get(cp, key)
        if prior is None:
            if not api_key:
                raise RuntimeError("OPENAI_API_KEY required to create NEW independent confirmations")
            x, y = pair["x"], pair["y"]
            prompt = (
                "Create a NEW independent confirmation set for a concept probe. "
                "Output precisely 8 groups (X/Y crossed with structure/action/situation/function). "
                "Each group must contain 8 DIFFERENT short factual English sentences (64 total). "
                "These sentences must not explicitly name either concept or its aliases. "
                "They must independently evoke X or Y using neutral descriptions, and avoid "
                "references to earlier probe examples or the selected cues. No list markers. "
                f"X definition: {x['definition']} ; Y definition: {y['definition']}. "
                "Groups must have label, style and texts. Return only the JSON schema."
            )
            raw = _request(cp, key, model, api_key, prompt, _schema_groups(),
                           budget, (input_price, output_price))
        else:
            raw = prior["body"]
        rows = _candidate_rows(raw, pid, pair, source, cues)
        ak = "result-confirm-audit-" + pid
        prior_audit = p05.get(cp, ak)
        if prior_audit is None:
            if not api_key:
                raise RuntimeError("OPENAI_API_KEY required for independent quality audit")
            prompt = (
                "Independently audit every one of these 64 English probe confirmation sentences. "
                "Check grammatical naturalness, plausibility, assigned X/Y sense and semantic style; "
                "reject explicit X or Y names, paraphrase repetition and ill-formed sentences. "
                "Return exactly one decision for each row id; no fabricated IDs. "
                "Concepts: " + json.dumps({"X": pair["x"], "Y": pair["y"]}, ensure_ascii=False) +
                "\nPreviously used texts (reject paraphrases of these): " +
                json.dumps([r["text"] for r in p05.get(source, "probe-approved-explore-" + pid)["rows"]] +
                           [r["text"] for r in cues[pid]], ensure_ascii=False) +
                "\nNew rows: " + json.dumps(rows, ensure_ascii=False)
            )
            audit = _request(cp, ak, model, api_key, prompt, _schema_audit(),
                             budget, (input_price, output_price))
        else:
            audit = prior_audit["body"]
        reviews = audit.get("reviews", [])
        if len(reviews) != len(rows) or {a["id"] for a in reviews} != {r["id"] for r in rows}:
            raise RuntimeError("Incomplete independent AI audit for "+pid)
        if any(a["pass"] is not True for a in reviews):
            raise RuntimeError("AI audit rejected one or more rows for "+pid+
                               "; do not classify rejected rows as approved")
        rows_by_pair[pid] = rows
        audit_sample.extend(_review_sample(rows, pid))
    # A human may review only AFTER all AI-audited rows and sample IDs are stable.
    signed = _human_review(human_csv, audit_sample, cp)
    human_hash = sha256(json_bytes(signed))
    if "05-human-audit" in cp.manifest["chunks"]:
        rec = p05.get(cp, "05-human-audit")
        if rec["sha256"] != human_hash:
            raise RuntimeError("Signed human audit changed on resume")
    else:
        cp.save("05-human-audit", STEP, {"data.json": json_bytes({
            "sha256": human_hash, "rows": signed, "reviewed_count": len(signed),
        })})
    # GPU model is loaded only after text quality + human review pass.
    import numpy as np
    if not __import__("torch").cuda.is_available():
        raise RuntimeError("Colab GPU required for independent 24-layer evaluation")
    from main_experiment import phase05_v0100 as p05mod
    from main_experiment import phase04_v0100 as p04mod
    all_results = {}
    model_gpu = tokenizer = None
    try:
        for index, (pid, rows) in enumerate(sorted(rows_by_pair.items()), 1):
            key = "05-confirm-metrics-" + pid
            text_hash = sha256(json_bytes(rows))
            prior = p05.get(cp, key)
            if prior:
                if prior.get("confirm_text_sha256") != text_hash:
                    raise RuntimeError("Saved confirmation rows changed")
                p05mod.metrics(prior, pid, "confirm")
                all_results[pid] = prior
                print(f"05後半 {index}/{len(rows_by_pair)} restored: {pid}")
                continue
            if model_gpu is None:
                model_gpu, tokenizer, env = p03.load_model()
            arrays = []
            for start in range(0, len(rows), batch_size):
                a, tokens = p03.extract_batch(model_gpu, tokenizer, rows[start:start+batch_size])
                arrays.append(a)
            states = np.concatenate(arrays, axis=0)
            p04mod.features(states, rows)
            old = p05mod.get(cpu, "probe-explore-" + pid)
            npz = p04mod.validate_bundle(
                p04mod.unpack(p04mod.read(cpu, "probe-explore-" + pid, "probe.npz")))
            if old["probe_pass"] is not True:
                raise RuntimeError("Unpassed exploration Probe cannot enter confirmation")
            results = []
            for layer in range(24):
                params = {k: npz[k][layer] for k in p04mod.PARAM_KEYS}
                stats, _ = p04mod.evaluate(states[:,layer,:], rows, params, "confirm")
                results.append({"layer":layer+1, **stats})
            rec = {
                "pair_id": pid, "mode": "confirm", "formal_adopted": False,
                "layers": results, "L24_auc": results[-1]["auc"],
                "L24_p_uncorrected": results[-1]["p_uncorrected"],
                "confirm_text_sha256": text_hash,
                "frozen_probe_artifacts_sha256": p05mod.digest(cpu, "probe-explore-"+pid),
                "gpu_environment": env,
                "evaluation_text_count": 64, "evaluation_seed": 42,
                "probe_pass": results[-1]["threshold_pass"],
            }
            p05mod.metrics(rec, pid, "confirm")
            cp.save(key, STEP, {"data.json": json_bytes(rec)})
            if p05mod.get(cp, key) != rec:
                raise RuntimeError("Post-save confirmation readback mismatch")
            all_results[pid] = rec
            print(f"05後半 {index}/{len(rows_by_pair)} saved: {pid}")
    finally:
        if model_gpu is not None:
            del model_gpu, tokenizer
            __import__("torch").cuda.empty_cache()
    if set(all_results) != set(pairs):
        raise RuntimeError("Never BH-correct incomplete confirmation family")
    entries = [{"pair_id":pid, "category":pair["x"]["category"]} for pid,pair in sorted(pairs.items())]
    # Uses the pinned 05 implementation; L24 BH and 1–23 BH are distinct families.
    final = p05mod.finalize(entries, all_results)
    selected = [r["pair_id"] for r in final if r["selected"]]
    frozen = {
        "schema":"phase05-independent-confirmation-v1", "formal_adopted": True,
        "confirmation_complete": True, "n_pairs":len(pairs),
        "n_independent_sentences":len(pairs)*64,
        "permutation_iterations":9999, "bh_correction":"L24 family + L1-L23 family",
        "category_cap":5, "source":source_meta,
        "human_audit_sha256":human_hash, "results":final,
        "selected_pairs":selected, "selected_count":len(selected),
        "source_cue_exception_retained":freeze["researcher_exception_approved"],
    }
    final_key = "05-formal-selection"
    if final_key in cp.manifest["chunks"]:
        if p05mod.get(cp,final_key) != frozen:
            raise RuntimeError("Existing final selection differs from recalculation")
    else:
        cp.save(final_key, STEP, {"data.json":json_bytes(frozen)})
        if p05mod.get(cp,final_key) != frozen:
            raise RuntimeError("Final selection readback mismatch")
    print("05後半 正式独立確認・BH完了:",len(selected),"selected /",len(pairs),
          "candidates. Run:", confirm_run)
    return frozen
