"""Read-only plan; optional separate, explicitly budgeted Batch experiment."""
import argparse
import json
import subprocess
import time
from pathlib import Path
from .common.validation import json_bytes,sha256,config_digest,config,safe_id
from .common.duplicate_efficiency import make_plan,decode_trial,evaluate
from .common.phase1_probe_texts import duplicate_results
from .common.phase1_runtime import Phase1,csv_bytes
from .common.batch_api_client import _rows,ManagedAPI
from .common.batch_scheduler import BatchScheduler
from .common.checkpoint import Checkpoint
from .common.local_storage import LocalStorage
from .common.rate_limit import RateLimiter
from .common.execution_env import state_directory,single_writer,get_secrets,is_colab

STEP="02_probe_text_generation"
KEY="pt-explore-c02-01-20-r0-duplicate-candidates"

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--ref",default="origin/main")
    p.add_argument("--source-run",default="phase1-tech-003")
    p.add_argument("--run-id",default="audit-efficiency-tech-001")
    p.add_argument("--execute",action="store_true")
    p.add_argument("--budget",type=float)
    p.add_argument("--external-tokens",type=int)
    p.add_argument("--source-writer-stopped",action="store_true")
    a=p.parse_args()
    source=safe_id(a.source_run)
    ref=subprocess.check_output(["git","rev-parse","--verify",a.ref+"^{commit}"],text=True).strip()
    def read(path):
        return subprocess.check_output(["git","show",ref+":"+path])
    m=json.loads(read("main_experiment/runs/"+source+"/manifest.json"))
    record=m["chunks"][KEY]
    art=next(x for x in record["artifacts"] if x["path"].endswith("/data.json"))
    raw=read(art["path"])
    if sha256(raw)!=art["sha256"]:raise RuntimeError("source SHA mismatch")
    edges=json.loads(raw)["edges"]
    plan=make_plan(edges)
    # Resolve original completed responses from the same frozen source snapshot.
    baseline={};missing=[]
    for idx in plan["selected_original_groups"]:
        cid=f"pt-explore-c02-01-20-r0-dup-{idx:04d}"
        js=[j for j in m["api_jobs"].values() if cid in j["request_ids"] and j["status"]=="collected" and cid in j["successful_ids"]]
        if len(js)!=1:
            missing.append(cid);continue
        j=js[0]
        rec=m["chunks"][f"api-{j['job_id']}-{j['event']:04d}"]
        parts=sorted((x for x in rec["artifacts"] if x["path"].split("/")[-1].startswith("normalized-")),key=lambda x:x["path"])
        buf=[]
        for x in parts:
            data=read(x["path"])
            if sha256(data)!=x["sha256"]:raise RuntimeError("baseline SHA mismatch")
            buf.append(data)
        match=[r for r in _rows(b"".join(buf)) if r["custom_id"]==cid and r["status"]=="success"]
        if len(match)!=1:raise RuntimeError("baseline ID mismatch")
        baseline.update(duplicate_results(match[0]["text"],edges[idx*12:idx*12+12]))
    print(json.dumps({"source_commit":ref,"source_edge_count":len(edges),"profile":plan["full_profile"],
                      "trial_comparisons":len(plan["sample"]),"trial_requests":len(plan["requests"]),
                      "missing_baseline":missing},ensure_ascii=False,indent=2))
    if not a.execute:return
    if missing:raise RuntimeError("元の12組監査の結果を回収してから比較試験")
    if not a.source_writer_stopped or a.external_tokens is None or a.budget is None:
        raise RuntimeError("単一writer確認・外部待機token数・費用上限を明示")
    if a.run_id==source or is_colab():raise RuntimeError("独立したローカル技術試験runが必要")
    if not 0<a.budget<=1 or not 0<=a.external_tokens<200000:raise ValueError("技術試験予算/外部枠")
    # Record the actually executed clean source version; never change the existing research run.
    code=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
    dirty=subprocess.check_output(["git","status","--porcelain","--untracked-files=no","--","main_experiment"],text=True)
    if dirty:raise RuntimeError("実行コードに未commit変更があります")
    root=state_directory()
    with single_writer(root):
        from openai import OpenAI
        secrets=get_secrets()
        spec=config("experiment")["storage"]
        storage=LocalStorage(root/"storage"/safe_id(a.run_id),spec["repository"],secrets["GITHUB_RESULTS_TOKEN"],
                             RateLimiter(root/"github.json"),a.run_id,branch=spec["branch"])
        try:
            storage.claim()
            cp=Checkpoint(storage,a.run_id,code_commit=code,config_sha256=config_digest(),mode="test")
            frozen={"source_commit":ref,"source_run":source,"plan":plan,"baseline":baseline,
                    "budget":a.budget,"external_tokens":a.external_tokens}
            cp.save("audit-efficiency-plan",STEP,{"data.json":json_bytes(frozen)})
            storage.sync(force=True)
            api=ManagedAPI(OpenAI(api_key=secrets["OPENAI_API_KEY"],max_retries=0),cp,budget_usd=a.budget)
            sch=BatchScheduler(api,queued_input_token_limit=200000,external_queued_tokens=a.external_tokens)
            phase=Phase1(cp,api,sch,STEP,"batch")
            while True:
                phase.start();responses={}
                for r in plan["requests"]:
                    result=phase.result(r["id"],r["prompt"],max_output=r["max_output"])
                    if result is not None:responses[r["id"]]=result
                if phase.blocked:raise RuntimeError(str(phase.blocked))
                if len(responses)==len(plan["requests"]):
                    report=evaluate(plan,baseline,decode_trial(plan,responses))
                    cp.save("audit-efficiency-report",STEP,{"data.json":json_bytes(report),
                            "blind_human_review.csv":csv_bytes(report["human_review"])},units=0)
                    storage.sync(force=True)
                    print(json.dumps(report["variants"],ensure_ascii=False,indent=2))
                    print("未採用。人手監査CSVを確認してください。")
                    break
                actions=phase.dispatch()
                storage.sync(force=True)
                print("trial responses",len(responses),"/",len(plan["requests"]),sch.snapshot(),flush=True)
                if sch.snapshot()["ambiguous_ids"]:raise RuntimeError("結果不明。再送禁止")
                if not sch.snapshot()["active"] and not actions.get("submitted") and sch.snapshot()["queued"]:
                    raise RuntimeError("外部Batch枠・キューを確認")
                time.sleep(300)
        finally:
            try:storage.sync(force=True)
            finally:storage.close()

if __name__=="__main__":main()
