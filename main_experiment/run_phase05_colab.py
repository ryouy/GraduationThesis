"""05 Colab: GitHub-only, source-immutable exploration and Cue handoff.

Read 02 and 04 from fixed remote commits. Write *only* to a separate 05 run.
No OpenAI API usage and no local SQLite owner assumption. A later formal freeze
requires 06/07 audited Cue decisions, which this module never fabricates.
"""
import json
import re
from .common.validation import json_bytes, sha256
from .common.checkpoint import Checkpoint
from .phase04_v0100 import snapshot
from . import phase05_v0100 as p05

SOURCE_RUN = "v0100-bg-main-001"
STEP = p05.STEP
# The initial 05 run identity and its immutable code_commit remain fixed.
# The refreshed-manifest fix is an operational reader correction, not a
# change to the ranked selection experiment or its checkpoint identity.
RUN_IDENTITY_CODE = "30a84a4485494b86ab71fbf3560c57e33c7f84e8"


def _saved_record(cp, key):
    """Resolve at call time: save_batch replaces cp.manifest with a new dict."""
    if cp is None or key not in cp.manifest["chunks"]:
        return None
    if not cp.verify(key):
        raise ValueError("05 saved artifact failed validation")
    return p05.get(cp, key)


def _snapshot(storage, run, ref):
    if not re.fullmatch(r"[a-f0-9]{40}", ref):
        raise ValueError("immutable SHA required")
    return snapshot(storage, run, ref)


def _cpu_source(storage, origin):
    record = p05.get(origin, "probe-cpu-source")
    if not record or record.get("mode") != "explore":
        raise ValueError("04探索source metadataなし")
    src = record.get("source", {})
    if src.get("source_run") != SOURCE_RUN:
        raise ValueError("04は正式02探索runに対応していません")
    source = _snapshot(storage, SOURCE_RUN, src["source_commit"])
    if source.manifest["mode"] != "main" or origin.manifest["mode"] != "main":
        raise ValueError("05正式処理にはmainの02/04が必要")
    raw = storage.read_bytes("main_experiment/runs/" + SOURCE_RUN +
                             "/manifest.json", ref=source.head)
    if sha256(raw) != src["source_manifest_sha256"]:
        raise ValueError("02 manifest snapshot mismatch")
    return source, src


def execute(storage, cpu_run, cpu_commit, code_commit, *, dry_run=False,
            expected_source_commit=None, emit=print):
    """Safe idempotent continuation. dry_run never commits.

    The 05 run ID is derived solely from fixed 02/04 snapshots and code.
    If 04 is partial, missing pairs are reported rather than treated as
    unsuccessful. A verified failed probe can advance the ranked Y frontier.
    """
    if not re.fullmatch(r"[a-f0-9]{40}", code_commit):
        raise ValueError("05 fixed code SHA required")
    if not cpu_run.startswith("v0100-cpu04-"):
        raise ValueError("formal CPU04 run ID required")
    if not re.fullmatch(r"[a-f0-9]{40}", cpu_commit):
        raise ValueError("immutable CPU04 commit required")

    origin = _snapshot(storage, cpu_run, cpu_commit)
    source, source_info = _cpu_source(storage, origin)
    if expected_source_commit and source.head != expected_source_commit:
        raise ValueError("02 fixed commit mismatch")
    xs = p05.get(source, "x-fixed")
    if not xs or len(xs) != 100 or len({x["category"] for x in xs}) != 5:
        raise ValueError("固定100 X/5カテゴリが必要")
    ranks = {x["id"]: rank for x in xs
             if (rank := p05.get(source, "rank-" + x["id"])) is not None}
    # Missing reserve ranks are an explicit WAITING state, not permission to
    # invent Y candidates or advance beyond the fixed frontier.
    decisions = {}
    for x in xs:
        for y in ranks.get(x["id"],{}).get("y_candidates",[]):
            pid = y["pair_id"]
            decision = p05.get(source, "explore-decision-" + pid)
            if decision:
                decisions[pid] = decision

    # A later 04 commit may add pairs without changing the existing immutable
    # pair artifacts. Keep one 05 run identity across all such append-only 04
    # snapshots, while each saved 05 probe ref pins its exact origin commit.
    identity = sha256(json_bytes([SOURCE_RUN, source.head, cpu_run,
                                  RUN_IDENTITY_CODE, "05-github-only-v1"]))
    run_id = "v0100-phase05-colab-" + identity[:24]
    if dry_run:
        cp = None
        saved_keys = {}
    else:
        cp = Checkpoint(storage, run_id, code_commit=RUN_IDENTITY_CODE,
                        config_sha256=origin.manifest["config_sha256"], mode="main")
        # Checkpoint.save_batch replaces the entire manifest object after commit.
        # A saved reference must always resolve against the *current* manifest.
        saved_keys = cp.manifest["chunks"]
        for key in saved_keys:
            if not key.startswith(("05-probe-", "05-decision-", "05-cue-targets-")):
                raise ValueError("unexpected 05 run chunk " + key)

    def saved(key):
        return _saved_record(cp, key)

    probe_ready = set()
    for key in list(saved_keys):
        if key.startswith("05-decision-"):
            row=saved(key)
            decisions[row["pair_id"]]=row
        if key.startswith("05-probe-") and saved(key)["probe_pass"]:
            probe_ready.add(key.removeprefix("05-probe-"))

    processed = []
    missing_probes = set()
    for _ in range(400):
        state=p05.plan(xs,ranks,decisions,probe_ready,strict=True)
        pending=[]
        changed=False
        for pair in state["active"]:
            pid=pair["pair_id"]
            if pair["stage"]=="cue":
                continue
            key="probe-explore-"+pid
            if key not in origin.manifest["chunks"]:
                missing_probes.add(pid)
                continue
            ref_key="05-probe-"+pid
            ref=saved(ref_key)
            if ref is None:
                ref=p05.external_probe(source,origin,pid)
                approved=p05.get(source,"probe-approved-explore-"+pid)
                if not approved or len(approved["rows"])!=96 or not source.storage.verify_git(
                        next(a for a in source.manifest["chunks"]["probe-approved-explore-"+pid]["artifacts"]
                             if a["kind"]=="git"), source.head):
                    raise ValueError("02 approved input missing or altered: "+pid)
                meta=p05.get(origin,key)
                if (set(meta["train_ids"])!={r["id"] for r in approved["rows"] if r["split"]=="train"}
                    or set(meta["eval_ids"])!={r["id"] for r in approved["rows"] if r["split"]=="explore"}):
                    raise ValueError("02/04 row identity mismatch: "+pid)
                confirmed=p05.verify_origin(storage,origin,meta,SOURCE_RUN,"explore")
                if p05.get(confirmed,"probe-approved-explore-"+pid)!=approved:
                    raise ValueError("02/04 approved row mismatch: "+pid)
                pending.append(dict(chunk_id=ref_key,step_id=STEP,
                                    artifacts={"data.json":json_bytes(ref)},units=0))
            if ref["probe_pass"]:
                probe_ready.add(pid)
                processed.append((pid,"probe_pass"))
            else:
                decision=dict(pair_id=pid,decision="fail",probe_chunk=ref_key,
                              probe_pass=False,reason="probe_threshold")
                decisions[pid]=decision
                pending.append(dict(chunk_id="05-decision-"+pid,step_id=STEP,
                                    artifacts={"data.json":json_bytes(decision)},units=0))
                processed.append((pid,"probe_failed"))
            changed=True
        if not changed:
            break
        if not dry_run and pending:
            cp.save_batch(pending)
            emit(dict(status="05 saved",added=len(pending),processed=len(processed),
                      commit=cp.head))
    else:
        raise RuntimeError("05 rank frontier iteration exceeded")

    state=p05.plan(xs,ranks,decisions,probe_ready,strict=True)
    handoff=[]
    for pair in state["active"]:
        if pair["stage"]!="cue":
            continue
        pid=pair["pair_id"]
        ref=saved("05-probe-"+pid)
        if ref is None:
            # In dry run the reference was validated during this invocation.
            if dry_run:
                ref=p05.external_probe(source,origin,pid)
            else:
                raise RuntimeError("05 probe missing: "+pid)
        handoff.append(dict(pair_id=pid,x=pair["x"],y=pair["y"],
                            category=pair["x"]["category"],stage="cue",
                            probe_pass=True,probe_chunk="05-probe-"+pid,
                            probe_chunk_sha256=(p05.digest(cp,"05-probe-"+pid)
                                                if cp is not None else None),
                            explore_chunk="probe-approved-explore-"+pid,
                            explore_chunk_sha256=p05.digest(source,"probe-approved-explore-"+pid),
                            probe_origin=ref,source_commit=source.head))
    payload=dict(protocol="0.100",source_run=SOURCE_RUN,source_commit=source.head,
                 provisional=False,formal_adopted=False,
                 target_run=run_id,cpu_run=cpu_run,cpu_commit=cpu_commit,
                 targets=handoff,missing_rank=state["missing_rank"],
                 missing_probes=sorted(missing_probes),
                 waiting_for_07=True)
    handoff_key="05-cue-targets-"+sha256(json_bytes(payload))[:24]
    if not dry_run and handoff_key not in cp.manifest["chunks"]:
        cp.save(handoff_key,STEP,{"data.json":json_bytes(payload)})
        cp.verify(handoff_key)
    result=dict(status="awaiting 04/06/07",
                run_id=run_id,commit=cp.head if cp else None,
                execution_code=code_commit,run_identity_code=RUN_IDENTITY_CODE,
                source_commit=source.head,cpu_run=cpu_run,cpu_commit=cpu_commit,
                handoff_chunk=handoff_key,
                cue_targets=len(handoff),missing_probes=sorted(missing_probes),
                processed=processed,formal_adopted=False,
                frozen=False,needs_cue_07=True)
    emit(result)
    return result
