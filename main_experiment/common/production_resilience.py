"""Approved transport-only upgrade of the existing formal 02 run."""
import subprocess
from .validation import ROOT, config_digest, json_bytes, sha256
from .logging_utils import utc_now

RUN="v0100-bg-main-001"
OLD="086029dc043c1a5ff7b8e3e4b4d86e918899e213"
STEP="02_probe_text_generation"
APPROVAL="researcher-retrieval-handoff-20261216"
ALLOWED={
    "main_experiment/common/background_api.py",
    "main_experiment/common/local_storage.py",
    "main_experiment/common/phase1_runtime.py",
    "main_experiment/common/production_resilience.py",
    "main_experiment/common/auto_runner.py",
    "main_experiment/run_v0100_phase1.py",
    "main_experiment/tests/test_production_resilience.py",
}

def require(ok,message):
    if not ok:
        raise RuntimeError("resilience upgrade: "+message)

def verify_code(target):
    repo=str(ROOT.parent)
    subprocess.run(["git","-C",repo,"merge-base","--is-ancestor",OLD,target],check=True)
    paths=set(subprocess.check_output(["git","-C",repo,"diff","--name-only",OLD,target,"--","main_experiment"],text=True).splitlines())
    changed={p for p in paths if not p.startswith(("main_experiment/runs/","main_experiment/notebooks/")) and p!="main_experiment/V0100_START.md"}
    require(changed<=ALLOWED and "main_experiment/common/production_resilience.py" in changed,
            "unexpected science/config/code differences: "+str(sorted(changed-ALLOWED)))

def upgraded(manifest):
    return any(e.get("approval")==APPROVAL and e.get("from_code")==OLD and e.get("to_code")==manifest.get("code_commit")
               for e in manifest.get("transport_history",[]))

def migrate(cp,target):
    m=cp.manifest
    verify_code(target)
    require(m["run_id"]==RUN and m["mode"]=="main" and m["code_commit"]==OLD and
            m["config_sha256"]==config_digest() and m.get("api_budget_usd")==20,"identity/config/budget")
    require(m["steps"]["01_concept_candidates"]["status"]=="completed" and cp.storage.claimed,"phase/owner")
    # The old local writer may have unpushed data. Publish it intact first.
    cp.storage.sync(force=True)
    require(cp.storage.pending_count()==0,"unsynchronized state")
    require(m["transport_history"][-1]["to_code"]==OLD,"existing transport history")
    jobs=m.get("api_jobs",{})
    requests=set(); responses=set()
    for jid,j in jobs.items():
        require(j["job_id"]==jid and j["mode"]=="background" and len(j["request_ids"])==1,"job identity")
        key=(j["step_id"],j["request_ids"][0])
        require(key not in requests,"duplicate request")
        requests.add(key)
        rid=j.get("response_id")
        if rid:
            require(rid not in responses,"duplicate response")
            responses.add(rid)
        require(j["status"] in {"prepared","submitting","collected","queued","in_progress","completed","failed","incomplete","cancelled","expired"},"unknown job state")
        if j["status"] in {"queued","in_progress","completed","failed","incomplete","cancelled","expired"}:
            require(bool(rid),"missing stored response ID")
    for cid in m["chunks"]:
        require(cp.verify(cid),"checkpoint "+cid)
    previous=json_bytes(m)
    n=len(m["transport_history"])+1
    event={"sequence":n,"step":STEP,"from_mode":"background","to_mode":"background","from_code":OLD,
           "to_code":target,"at":utc_now(),"approval":APPROVAL,
           "reason":"GET-only backoff; durable submission boundary; explicit single-writer handoff",
           "jobs_before":len(jobs),"previous_manifest_sha256":sha256(previous),
           "api_jobs_sha256":sha256(json_bytes(jobs)),"config_sha256":m["config_sha256"]}
    cp.save_batch([{"chunk_id":f"transport-policy-{n:04d}","step_id":STEP,
                    "artifacts":{"data.json":json_bytes(event)},"units":0}],transport_event=event)
    cp.storage.sync(force=True)
    print("正式02の耐障害性アップグレード・GitHub同期完了",flush=True)
    return True
