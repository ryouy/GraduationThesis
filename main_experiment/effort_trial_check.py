"""Offline plan or explicitly budgeted standard API trial, isolated run per effort."""
import argparse,json,subprocess,time
from pathlib import Path
from .common.effort_trial import SOURCE,plan,compare
from .common.validation import config,config_digest,json_bytes
from .common.batch_api_client import ManagedAPI,make_request,_rows
from .common.checkpoint import Checkpoint
from .common.local_storage import LocalStorage
from .common.rate_limit import RateLimiter
from .common.standard_limit import StandardLimiter
from .common.execution_env import state_directory,single_writer,get_secrets,is_colab
from .common.dashboard import REGISTRY
from .common.phase1_runtime import csv_bytes
STEP="02_probe_text_generation"

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--effort",choices=["medium","low"])
    p.add_argument("--execute",action="store_true")
    p.add_argument("--budget",type=float)
    p.add_argument("--exclusive-standard",action="store_true")
    a=p.parse_args()
    def read(path):return subprocess.check_output(["git","show",SOURCE+":"+path])
    m=json.loads(read("main_experiment/runs/phase1-tech-003/manifest.json"))
    requests=plan(m,read)
    print(json.dumps({"source":SOURCE,"requests":[{"id":r["id"],"kind":r["kind"],"source_id":r["source_id"]} for r in requests],
                      "paid_calls_per_arm":len(requests),"total_paid_calls":2*len(requests)},ensure_ascii=False,indent=2))
    if not a.execute:return
    if not a.effort or not a.exclusive_standard or a.budget is None or not 0<a.budget<=.50 or is_colab():
        raise RuntimeError("local only; explicit effort, budget <= $0.50/arm, exclusive standard use required")
    code=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip()
    if subprocess.check_output(["git","status","--porcelain","--untracked-files=no","--","main_experiment"],text=True):
        raise RuntimeError("commit code first")
    root=state_directory()
    with single_writer(root):
        from openai import OpenAI
        secrets=get_secrets();spec=config("experiment")["storage"]
        run="effort-tech-001-"+a.effort
        storage=LocalStorage(root/"storage"/run,spec["repository"],secrets["GITHUB_RESULTS_TOKEN"],RateLimiter(root/"github.json"),run,branch=spec["branch"])
        try:
            storage.claim()
            cp=Checkpoint(storage,run,code_commit=code,config_sha256=config_digest(),mode="test")
            frozen={"source":SOURCE,"requests":requests,"effort":a.effort,"budget":a.budget}
            cp.save("effort-plan",STEP,{"data.json":json_bytes(frozen)})
            storage.sync(force=True)
            std=StandardLimiter(root/"openai-standard.json")
            raw=storage.read_bytes(REGISTRY,ref=cp.head,missing_ok=True)
            std.restore_registry(json.loads(raw) if raw else {"schema":1,"runs":{}},exclusive=True)
            settings=config("api");settings["reasoning_effort"]=a.effort
            api=ManagedAPI(OpenAI(api_key=secrets["OPENAI_API_KEY"],max_retries=0),cp,budget_usd=a.budget,settings=settings,standard_limiter=std)
            report={}
            for r in requests:
                cid=r["id"];body=r["body"];jid="trial-"+cid
                req=make_request(cid,body["input"],max_output_tokens=body["max_output_tokens"],input_token_upper_bound=r["bound"]["input"])
                j=api.prepare(jid,STEP,[req],mode="standard")
                storage.sync(force=True)
                timing="time-"+cid
                if j["status"]=="prepared":
                    delay=std.wait_seconds(req["input_upper"]+req["max_output_tokens"])
                    if delay>60:raise RuntimeError("通常API枠不足。日次制限が解除されてから同じコマンドで再開")
                    if delay:time.sleep(delay+.1)
                    started=time.monotonic()
                    j=api.submit(jid)
                    cp.save(timing,STEP,{"data.json":json_bytes({"seconds":time.monotonic()-started})})
                    storage.sync(force=True)
                if j["status"]!="collected" or j["successful_ids"]!=[cid]:
                    raise RuntimeError("結果未確定/失敗。自動再送禁止")
                res=api.results(jid)[0]
                rec=cp.manifest["chunks"][f"api-{jid}-{j['event']:04d}"]
                parts=sorted((x for x in rec["artifacts"] if x["path"].split("/")[-1].startswith("output-")),key=lambda x:x["path"])
                obj=_rows(b"".join(api._read_artifact(x["path"],x["sha256"]) for x in parts))[0]["response"]["body"]
                seconds=None
                if timing in cp.manifest["chunks"]:
                    art=cp.manifest["chunks"][timing]["artifacts"][0]
                    seconds=json.loads(api._read_artifact(art["path"],art["sha256"]))["seconds"]
                report[cid]={"text":res["text"],"input_tokens":j["input_tokens"],"output_tokens":j["output_tokens"],
                             "reasoning_tokens":obj.get("usage",{}).get("output_tokens_details",{}).get("reasoning_tokens"),
                             "seconds":seconds}
                print(cid,report[cid]["output_tokens"],seconds,flush=True)
            cp.save("effort-results",STEP,{"data.json":json_bytes(report)})
            storage.sync(force=True)
            path=root/("effort-tech-001-"+a.effort+".json")
            path.write_bytes(json_bytes(report))
            other=root/("effort-tech-001-"+("low" if a.effort=="medium" else "medium")+".json")
            if other.exists():
                arms={a.effort:report,("low" if a.effort=="medium" else "medium"):json.loads(other.read_bytes())}
                outcome=compare(requests,arms)
                cp.save("effort-comparison",STEP,{"data.json":json_bytes(outcome),"blind_human_review.csv":csv_bytes(outcome["human_review"])})
                storage.sync(force=True)
                (root/"effort-blind-review.csv").write_bytes(csv_bytes(outcome["human_review"]))
                print(json.dumps(outcome["rows"],ensure_ascii=False,indent=2))
                print("人手評価待ち。自動採用しない。")
        finally:
            try:storage.sync(force=True)
            finally:storage.close()
if __name__=="__main__":main()
