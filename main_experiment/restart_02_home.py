"""One-time research-authorized restart of 02 on a different Mac.
No API requests; preserve the old run and verify imported 01 artifacts.
"""
import argparse
import json
import re
import subprocess
from .common.validation import ROOT, select_config_profile, config, config_digest, json_bytes, sha256
from .common.github_storage import git_blob_sha
from .common.execution_env import state_directory, get_secrets, single_writer
from .common.phase1_runtime import open_phase

SOURCE="v0100-bg-main-001"
DEST="v0100-bg-main-002"
SOURCE_BLOB="bd41a92fc8ca905b1f8e9e37e3032d0b0fa83f6a"
SOURCE_CODE="086029dc043c1a5ff7b8e3e4b4d86e918899e213"
IMPORT="home-restart-source-01"
APPROVAL="researcher-home-restart-20261215"

def need(ok, msg):
    if not ok:
        raise RuntimeError("Home restart: "+msg)

def main(argv=None):
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--confirm-restart",action="store_true")
    a.add_argument("--budget",type=float,default=18.0)
    a.add_argument("--account-queue-limit",type=int,default=200000)
    a.add_argument("--external-tokens",type=int,default=40000)
    args=a.parse_args(argv)
    need(args.confirm_restart and 0<args.budget<=18,"explicit approval and new budget <=18 required")
    need(0<args.account_queue_limit<=200000 and 0<=args.external_tokens<int(.9*args.account_queue_limit),"queue settings")
    select_config_profile("v0100")
    repo=ROOT.parent
    code=subprocess.check_output(["git","-C",str(repo),"rev-parse","HEAD"],text=True).strip()
    need(not subprocess.check_output(["git","-C",str(repo),"status","--porcelain","--untracked-files=no"],text=True).strip(),"dirty checkout")
    root=state_directory()
    scope={"categories":[[f"c{i:02d}",cat,20] for i,cat in enumerate(config("experiment")["categories"],1)],"target_concepts":25}
    with single_writer(root):
        keys=get_secrets(repo,require_openai=False)
        p=open_phase(run_id=DEST,code_commit=code,step="01_concept_candidates",mode="background",model_size="0.5B",
            resume=None,scope=scope,api_budget=args.budget,max_active_batches=10,queue_limit=args.account_queue_limit,
            external_tokens=args.external_tokens,confirmed_idle=False,ledger_dir=root,github_token=keys["GITHUB_RESULTS_TOKEN"],
            api_key="no-api-requests-import-only",run_mode="main",storage_mode="sqlite-git-v1",confirm_single_writer=True)
        cp=p.cp
        s=cp.storage
        try:
            if p.exists(IMPORT):
                need(cp.verify(IMPORT) and p.get(IMPORT)["source_manifest_blob"]==SOURCE_BLOB,"import provenance")
                need(cp.manifest["steps"]["01_concept_candidates"]["status"]=="completed","import incomplete")
                print("01 already imported; 02 can resume.",flush=True)
                return
            need(set(cp.manifest["chunks"])=={"phase1-run-settings","transport-policy-0001"} and not cp.manifest.get("api_jobs"),"destination is not empty")
            base=s._get("base")
            prefix="main_experiment/runs/"+SOURCE+"/"
            raw=s._read_git(base,prefix+"manifest.json")
            need(git_blob_sha(raw)==SOURCE_BLOB,"source changed; do not import until reviewed")
            old=json.loads(raw)
            need(old["run_id"]==SOURCE and old["code_commit"]==SOURCE_CODE and old["config_sha256"]==config_digest() and old["mode"]=="main","source identity")
            progress=old["steps"]["01_concept_candidates"]
            counts=progress["counts"]
            need(progress["status"]=="completed" and (counts["x_generated"],counts["x_ranked"],counts["y_ranked"],counts["y_eligible"])==(100,50,1000,767),"01 not complete")
            chunks=[]
            for k,v in sorted(old["chunks"].items()):
                if v["step_id"]!="01_concept_candidates" or k=="phase1-run-settings" or k.startswith(("api-","transport-policy-")):
                    continue
                artifacts={}
                start=prefix+"checkpoints/"+k+"/"
                for art in v["artifacts"]:
                    need(art["kind"]=="git" and art["path"].startswith(start),"source artifact path")
                    data=s._read_git(base,art["path"])
                    need(len(data)==art["bytes"] and sha256(data)==art["sha256"] and git_blob_sha(data)==art["git_blob_sha"],"source artifact hash "+k)
                    artifacts[art["path"][len(start):]]=data
                chunks.append({"chunk_id":k,"step_id":v["step_id"],"artifacts":artifacts,"units":v["units"]})
            ids={c["chunk_id"] for c in chunks}
            expected={f"rank-c{i:02d}-{j:02d}" for i in range(1,6) for j in range(1,11)}
            need("x-fixed" in ids and {k for k in ids if re.fullmatch(r"rank-c\d\d-\d\d",k)}==expected,"rank set")
            provenance={"approval":APPROVAL,"source_run":SOURCE,"source_manifest_blob":SOURCE_BLOB,
                "source_manifest_sha256":sha256(raw),"source_code":SOURCE_CODE,"source_git_commit":base,
                "source_01_counts":counts,"imported_chunks":sorted(ids),"discarded_02":True,
                "source_cost_estimate":old.get("metrics",{}).get("api_usd"),
                "source_reserved_estimate":old.get("metrics",{}).get("api_reserved_usd"),
                "new_budget_usd":args.budget}
            chunks.append({"chunk_id":IMPORT,"step_id":"01_concept_candidates","units":0,
                "artifacts":{"data.json":json_bytes(provenance),"source_manifest.json":raw},"progress":progress})
            cp.save_batch(chunks)
            s.sync(force=True)
            print("01 imported:",len(ids),"chunks; source preserved; no API calls.",flush=True)
        finally:
            s.close()

if __name__=="__main__":
    main()
