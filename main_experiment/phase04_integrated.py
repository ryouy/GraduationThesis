"""03/04 coordinator. No changes to the fixed 03 code or to the 02 run.
The two original modules retain their own immutable checkpoints and contracts.
"""
import json
import re
import time
from . import phase03_v0100 as gpu, phase03_demo as demo, phase04_v0100 as cpu
from .common.checkpoint import Checkpoint
from .common.validation import config_digest, json_bytes, sha256

PIN03 = "bd5c8b11aceaadf60b2eaf21408de5165fc3124e"
FORMAL_RUN = "v0100-bg-main-001"
ACTIONS = ("03+04", "03 only", "04 only", "resume")

def _read_manifest(storage, run, ref):
    return storage.read_bytes(f"main_experiment/runs/{run}/manifest.json", ref=ref, missing_ok=True)

def _source(storage, stage, *, is_demo, ref=None):
    run = demo.RUN if is_demo else FORMAL_RUN
    ref = storage.sources[stage][0] if is_demo else (ref or storage.head())
    groups, digest = gpu.load_source(storage, run, ref, stage, verify_csv=True)
    manifest = cpu.snapshot(storage, run, ref).manifest
    if is_demo:
        if manifest["mode"] != "test" or manifest.get("synthetic_test_only") is not True:
            raise ValueError("demo source required")
    elif manifest["mode"] != "main" or manifest.get("synthetic_test_only"):
        raise ValueError("official source required")
    if stage == "confirm" and not is_demo:
        frozen = json.loads(gpu.artifact(storage, manifest, "phase2-confirmation-freeze", ref))
        # PR #33 explicitly marks provisional versus formal freeze.
        if frozen.get("provisional") is not False or frozen.get("synthetic_test_only"):
            raise ValueError("正式05凍結が必要（暫定・模擬凍結は不可）")
    return groups, dict(source_run=run, source_commit=ref,
                        source_manifest_sha256=digest, code_commit=PIN03)

def _gpu_id(groups, source, stage, is_demo, variant):
    if is_demo:
        digest = sha256(json_bytes([PIN03, source["source_manifest_sha256"]]))
        return f"v0100-demo-03-{variant}-{stage}-{digest[:12]}"
    digest = sha256(json_bytes([FORMAL_RUN, stage, groups, PIN03, config_digest()]))
    return "v0100-gpu03-" + digest[:24]

def _cpu_id(gpu_run, source, stage, code04, is_demo):
    identity = sha256(json_bytes([gpu_run, source, stage, code04, PIN03]))
    # The unmodified DemoStorage accepts only this test-only namespace.
    return ("v0100-demo-03-cpu04-" if is_demo else "v0100-cpu04-") + identity[:24]

def _blocks(groups):
    return [(f"probe-hidden-{split}-{pid}-{start:04d}", pid, split, rows[start:start+128])
            for pid, split, rows in groups for start in range(0,len(rows),128)]

def _validate_gpu(storage, run, ref, stage, is_demo, variant):
    snap = cpu.snapshot(storage, run, ref)
    source = json.loads(cpu.read(snap, "probe-hidden-source"))
    if snap.manifest["code_commit"] != PIN03 or source["code_commit"] != PIN03:
        raise ValueError("03 fixed code mismatch")
    if snap.manifest["mode"] != ("test" if is_demo else "main"):
        raise ValueError("03 run mode mismatch")
    if is_demo and source["source_commit"] != storage.sources[stage][0]:
        raise ValueError("demo fixture snapshot mismatch")
    groups, expected = _source(storage, stage, is_demo=is_demo, ref=source["source_commit"])
    if source != expected or run != _gpu_id(groups, source, stage, is_demo, variant):
        raise ValueError("03 source identity mismatch")
    if snap.manifest["config_sha256"] != config_digest():
        raise ValueError("03 config hash mismatch")
    return snap, groups, source

def _extract(storage, stage, is_demo, variant, source_ref, action, gpu_factory, emit, batch_size):
    groups, source = _source(storage, stage, is_demo=is_demo, ref=source_ref)
    run = _gpu_id(groups, source, stage, is_demo, variant)
    exists = _read_manifest(storage, run, storage.head()) is not None
    if action == "04 only":
        if not exists:
            raise RuntimeError("保存済み03がありません。03+04または03 onlyを選択")
        return _validate_gpu(storage, run, storage.head(), stage, is_demo, variant)
    if is_demo:
        cp, groups, source = demo.prepare(storage, stage, PIN03, config_digest(), variant=variant)
    else:
        cp, groups, source = gpu.prepare_production(storage, stage, PIN03, config_digest(),
                                                   source_ref=source["source_commit"])
    if cp.manifest["run_id"] != run:
        raise ValueError("GPU run identity")
    blocks = _blocks(groups)
    completed = all(k in cp.manifest["chunks"] for k,_,_,_ in blocks)
    if completed:
        # Crucially: do not load/download a model, or even require CUDA, on a complete resume.
        # The fixed 03 reader still checks every persisted feature and token.
        def forbidden(rows):
            raise AssertionError("complete 03 must not extract")
        env = json.loads(cpu.read(cp, blocks[0][0]))
        gpu.run(cp, groups, source, env, forbidden, emit, batch_size=batch_size)
    else:
        if gpu_factory is None:
            raise RuntimeError("未抽出03入力があります。GPUランタイムで再開してください")
        emit(dict(status="loading fixed model",saved=0,total=sum(len(r) for _,_,r in groups)))
        env, extractor, oom_type, cleanup = gpu_factory()
        if is_demo:
            env = dict(env, synthetic_test_only=True)
        gpu.run(cp, groups, source, env, extractor, emit, batch_size=batch_size,
                oom_type=oom_type, cleanup=cleanup)
    return _validate_gpu(storage, run, cp.head, stage, is_demo, variant)

def _cpu_source(storage, snap, source, stage, code04, is_demo):
    run = _cpu_id(snap.manifest["run_id"], source, stage, code04, is_demo)
    cp = Checkpoint(storage, run, code_commit=code04, config_sha256=config_digest(),
                    mode="test" if is_demo else "main")
    record = dict(gpu_run=snap.manifest["run_id"], source=source, mode=stage, code03=PIN03)
    if "probe-cpu-source" in cp.manifest["chunks"]:
        if json.loads(cpu.read(cp,"probe-cpu-source")) != record:
            raise ValueError("CPU source mismatch")
    else:
        cp.save("probe-cpu-source",cpu.STEP,{"data.json":json_bytes(record)})
    return cp

def _demo_freeze(storage, confirm_cp, inputs, code04, variant):
    """Mock 05 only in local DemoStorage. Bind the *actual* exploration weights.
    Never interpret the fixture's placeholder probe chunk as trained parameters.
    Failed exploration pairs stay in the exploration output and are not confirmed.
    """
    if not isinstance(storage,demo.DemoStorage) or confirm_cp.manifest["mode"]!="test":
        raise ValueError("mock freeze is local/demo only")
    groups, source = _source(storage,"explore",is_demo=True)
    run = _cpu_id(_gpu_id(groups,source,"explore",True,variant),source,"explore",code04,True)
    if _read_manifest(storage,run,storage.head()) is None:
        raise RuntimeError("模擬確認前にデモ探索04を実行してください")
    prior = cpu.snapshot(storage,run,storage.head())
    if prior.manifest["mode"]!="test" or prior.manifest["code_commit"]!=code04:
        raise ValueError("demo exploration provenance")
    pids = sorted(inputs)
    # A partial exploration must not silently alter the mock candidate set.
    if any("probe-explore-"+pid not in prior.manifest["chunks"] for pid in pids):
        raise RuntimeError("デモ探索04が未完了です")
    entries=[]; excluded=[]
    for pid in pids:
        key="probe-explore-"+pid
        old=json.loads(cpu.read(prior,key))
        cpu.validate_bundle(cpu.unpack(cpu.read(prior,key,"probe.npz")))
        if old["probe_pass"] is not True:
            excluded.append(pid)
            continue
        entries.append(dict(pair_id=pid,probe_run=run,probe_key=key,
                            probe_artifacts_sha256=sha256(json_bytes(prior.manifest["chunks"][key]["artifacts"]))))
    record=dict(synthetic_test_only=True,provisional=True,formal_adopted=False,
                protocol="0.100",pairs=entries,pairs_sha256=sha256(json_bytes(entries)),
                excluded_explore_failed=excluded)
    key="probe-demo-confirmation-freeze"
    if key in confirm_cp.manifest["chunks"]:
        saved=json.loads(cpu.read(confirm_cp,key))
        ref=saved.pop("probe_commit")
        if saved!=record: raise ValueError("mock freeze changed")
        prior=cpu.snapshot(storage,run,ref)
    else:
        ref=prior.head
        confirm_cp.save(key,cpu.STEP,{"data.json":json_bytes(dict(record,probe_commit=ref))})
        prior=cpu.snapshot(storage,run,ref)
    frozen={}
    for e in entries:
        k=e["probe_key"]
        if sha256(json_bytes(prior.manifest["chunks"][k]["artifacts"]))!=e["probe_artifacts_sha256"]:
            raise ValueError("mock frozen hash mismatch")
        frozen[e["pair_id"]]=(prior,k)
    return frozen, excluded

def run_stage(storage, stage, action, code04, *, is_demo, gpu_factory=None, batch_size=16,
              gpu_run=None, gpu_commit=None, source_ref=None, variant="qwen", emit=lambda phase,d:None):
    """Run/restore a stage; return immutable GPU and CPU references for handoff.
    Explicit GPU references are optional and only accepted in 04-only mode.
    """
    if not re.fullmatch("[a-f0-9]{40}",code04) or action not in ACTIONS or stage not in ("explore","confirm"):
        raise ValueError("code/action/stage")
    if is_demo != isinstance(storage,demo.DemoStorage):
        raise ValueError("demo and production storage must remain separate")
    if variant!="qwen" and not is_demo:
        raise ValueError("non-Qwen variant is demo only")
    if (gpu_run or gpu_commit) and (action!="04 only" or not gpu_run or source_ref):
        raise ValueError("explicit GPU_RUN/COMMIT is for 04 only")
    if is_demo and source_ref:
        raise ValueError("demo source ref is determined by fixture")
    report=lambda d:emit("03",dict(stage=stage,**d))
    start=time.monotonic()
    if gpu_run:
        snap, groups, source = _validate_gpu(storage,gpu_run,gpu_commit or storage.head(),stage,is_demo,variant)
    else:
        snap, groups, source = _extract(storage,stage,is_demo,variant,source_ref,action,gpu_factory,report,batch_size)
    expected=_blocks(groups)
    if action=="04 only":
        n=0
        for key,pid,split,rows in expected:
            if key in snap.manifest["chunks"]:
                gpu.read_features(snap,key,rows)
                n+=len(rows)
        report(dict(status="saved features verified",saved=n,total=sum(len(r) for _,_,_,r in expected),
                    elapsed=time.monotonic()-start,speed=None,eta=None))
    gpu_ref=snap.head
    out=dict(stage=stage,mode="test" if is_demo else "main",synthetic_test_only=is_demo,
             GPU_RUN=snap.manifest["run_id"],GPU_COMMIT=gpu_ref,source_run=source["source_run"],
             source_commit=source["source_commit"],source_manifest_sha256=source["source_manifest_sha256"],
             code03=PIN03,code04=code04)
    if action=="03 only":
        return dict(out,results=[])
    report04=lambda d:emit("04",dict(d,stage=stage))
    selection={}
    report04(dict(status="loading verified 03",saved=0,total=None))
    inputs,loaded=cpu.load_inputs(storage,out["GPU_RUN"],gpu_ref,stage,gpu,report=selection.update)
    if loaded!=source: raise ValueError("03/04 source mismatch")
    # Formal freeze must resolve against the immutable 05 snapshot before creating 04 results.
    frozen=None
    if stage=="confirm" and not is_demo:
        frozen=cpu.load_frozen(storage,source,inputs)
    cp=_cpu_source(storage,snap,source,stage,code04,is_demo)
    excluded=[]
    if stage=="confirm" and is_demo:
        if set(inputs)!={pid for pid,_,_ in groups}:
            raise RuntimeError("デモ確認の03を全ペア完了してください")
        frozen,excluded=_demo_freeze(storage,cp,inputs,code04,variant)
        inputs={pid:inputs[pid] for pid in frozen}
    meta=dict(gpu_run=out["GPU_RUN"],gpu_commit=gpu_ref,source_commit=source["source_commit"],
              source_manifest_sha256=source["source_manifest_sha256"],model=gpu.MODEL,
              model_revision=gpu.REV,tokenizer_revision=gpu.REV,synthetic_test_only=is_demo)
    if inputs:
        results=cpu.run(cp,inputs,stage,lambda d:report04(dict(selection,**d)),
                        frozen=frozen,input_snapshot=meta)
    else:
        results=[]
        report04(dict(status="no exploration pass; mock confirmation skipped",saved=0,total=0,**selection))
    pairs=[]
    for r in results:
        key=f"probe-{stage}-{r['pair_id']}"
        pairs.append(dict(pair_id=r["pair_id"],probe_key=key,
                          probe_artifacts_sha256=sha256(json_bytes(cp.manifest["chunks"][key]["artifacts"])),
                          L24_auc=r["L24_auc"],L24_p_uncorrected=r["L24_p_uncorrected"],
                          probe_pass=r["probe_pass"],formal_adopted=False))
    return dict(out,CPU_RUN=cp.manifest["run_id"],CPU_COMMIT=cp.head,pairs=pairs,
                excluded_explore_failed=excluded,selection=selection,results=results)
