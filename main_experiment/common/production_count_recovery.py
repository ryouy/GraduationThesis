"""Researcher-authorized, one-time recovery of the exact production xgen-c02 response.
No API submission, deletion, or rewrite of historical data during migration.
"""
import hashlib
import json
import re
from .validation import config_digest, json_bytes, sha256
from .logging_utils import utc_now
from .response_validation import strict_json
RUN="v0100-bg-main-001"
OLD="8f2471eb72116da7f276249131a96d60c17cb463"
STEP="01_concept_candidates"
CONFIG="ad5cb11cd0e89bd1fba2e7e8c0751b063ca8868b8399aa447774d4b1b1dfa52f"
MANIFEST_BLOBS={"d33d77f10de11c05b5093347bbba791895892991","703030200def35ae4bc5fe0ad6eb80a7cea7a772"}
RAW_HASH="7bf5466b8b8768fcd637e7cb2f29299361af7f3a865fdf7e964b953a984b2d3f"
QUARANTINE="quarantine-e4fef828e36d539c7a315d4e10166934"
JOB="bg-241ddad45be96d0d71730602e6de997b"
APPROVAL="researcher-01-count-recovery-20261215"

def require(ok, detail):
    if not ok:
        raise RuntimeError("01 count recovery: "+detail)

def migrate(phase,target,*,raw,original):
    from .phase1_concepts import candidates
    cp=phase.cp
    m=cp.manifest
    storage=cp.storage
    require(raw is not None and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest() in MANIFEST_BLOBS and json.loads(raw)==m,"exact stopped manifest required")
    require(m["run_id"]==RUN and m["mode"]=="main" and m["code_commit"]==OLD and m["config_sha256"]==CONFIG==config_digest() and m["api_budget_usd"]==20 and original["code_commit"]==OLD and original["api_budget_usd"]==20,"run identity/settings")
    require(re.fullmatch(r"[a-f0-9]{40}",target) and target!=OLD,"target commit")
    require(getattr(storage,"buffered",False) and storage.claimed and storage.pending_count()==0,"exclusive synchronized SQLite writer required")
    require(storage._read_git(storage._get("base"),cp.path)==raw,"remote manifest mismatch")
    owner=json.loads(storage.read_bytes(storage.guard,ref=cp.head))
    require(owner.get("owner")==storage._get("owner"),"writer mismatch")
    history=m["transport_history"]
    require(len(history)==1 and history[0]["from_code"]==history[0]["to_code"]==OLD and m["transport_policy"]=={STEP:"background"},"migration history")
    require("xraw-c02" not in m["chunks"] and all("xraw-"+cid in m["chunks"] for cid in ("c01","c03","c04","c05")),"candidate checkpoint boundary")
    for key in m["chunks"]:
        require(cp.verify(key),"artifact "+key)
    jobs=m["api_jobs"]
    require(len(jobs)==9 and all(j.get("response_id") and not j.get("unknown_ids") and not j.get("retryable_ids") and j["mode"]=="background" and j["step_id"]==STEP and j["status"] in {"queued","in_progress","completed","collected"} for j in jobs.values()),"job ledger")
    job=jobs[JOB]
    require(job["request_ids"]==["xgen-c02"] and job["status"]=="collected" and job["successful_ids"]==["xgen-c02"],"source response identity")
    q=phase.get(QUARANTINE)
    require(q["request_id"]=="xgen-c02" and q["classification"]=="count_mismatch" and q["raw_response_sha256"]==RAW_HASH,"quarantine identity")
    path=cp.root+"/checkpoints/"+QUARANTINE+"/raw_response.txt"
    response=storage.read_bytes(path,ref=cp.head)
    require(sha256(response)==RAW_HASH,"raw response hash")
    text=response.decode("utf-8")
    rows=phase.api.results(JOB)
    require(len(rows)==1 and rows[0]["custom_id"]=="xgen-c02" and rows[0]["status"]=="success" and rows[0]["text"]==text,"collected response mismatch")
    all_rows=candidates(text,21,"c02","海洋動物")
    require(all_rows[-1]["name"]=="manatee","unexpected excess candidate")
    obj=strict_json(text)
    processed=json_bytes({"candidates":obj["candidates"][:20]})
    accepted=candidates(processed.decode(),20,"c02","海洋動物")
    require(accepted==all_rows[:20],"rank changed")
    previous=json_bytes(m)
    event={"sequence":2,"step":STEP,"from_mode":"background","to_mode":"background","from_code":OLD,"to_code":target,"at":utc_now(),"reason":"Exact xgen-c02 excess candidate recovery; researcher authorized","approval":APPROVAL,"jobs_before":len(jobs),"previous_manifest_sha256":sha256(previous),"api_jobs_sha256":sha256(json_bytes(jobs)),"config_sha256":CONFIG}
    evidence={"approval":APPROVAL,"request_id":"xgen-c02","raw_response_sha256":RAW_HASH,"processed_response_sha256":sha256(processed),"expected_count":20,"actual_count":21,"excluded_generation_rank":21,"excluded_candidate":obj["candidates"][20],"reason":"pre-existing generation order; retain first 20; all normal audits still required"}
    cp.save_batch([
        {"chunk_id":"transport-policy-0002","step_id":STEP,"artifacts":{"data.json":json_bytes(event),"previous_manifest.json":previous},"units":0},
        {"chunk_id":"xraw-c02","step_id":STEP,"artifacts":{"data.json":json_bytes(accepted),"recovery.json":json_bytes(evidence),"processed_response.json":processed},"units":0}
    ],transport_event=event)
    storage.sync(force=True)
    print("01 count recovery: restored 20 X from saved 21; normal audit pending",flush=True)
    return True
