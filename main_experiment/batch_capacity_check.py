"""Read-only analysis; optional explicit, limited official input-token count trial."""
import argparse
import json
import os
import subprocess
from pathlib import Path
from .common.batch_capacity import analyze,scenario,count_samples,exact_reservation
from .common.validation import safe_id
from .common.execution_env import state_directory,single_writer
from .common.standard_limit import StandardLimiter

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--ref",default="origin/main")
    p.add_argument("--run-id",default="phase1-tech-003")
    p.add_argument("--account-limit",type=int,default=200000)
    p.add_argument("--external",type=int,default=3000)
    p.add_argument("--count-sample",type=int,choices=range(7),default=0)
    p.add_argument("--confirm-count-api",action="store_true")
    a=p.parse_args()
    ref=subprocess.check_output(["git","rev-parse","--verify",a.ref+"^{commit}"],text=True).strip()
    def read(path):
        return subprocess.check_output(["git","show",ref+":"+path])
    m=json.loads(read("main_experiment/runs/"+safe_id(a.run_id)+"/manifest.json"))
    print(json.dumps({"source_commit":ref,"updated_at":m["updated_at"],"groups":analyze(m),
                      "simulation_only":scenario(m,a.account_limit,a.external)},ensure_ascii=False,indent=2))
    if not a.count_sample:
        return
    if not a.confirm_count_api:
        raise RuntimeError("トークン計数APIの呼出しを明示承認 (--confirm-count-api) してください")
    root=state_directory()
    # Do not interrupt or compete with the active Phase 1 writer.
    with single_writer(root):
        from dotenv import load_dotenv
        from openai import OpenAI
        load_dotenv(root/".env",override=False)
        client=OpenAI(api_key=os.environ["OPENAI_API_KEY"],max_retries=0)
        limiter=StandardLimiter(root/"openai-standard.json")
        rows=[]
        for s in count_samples(m,read,a.count_sample):
            b=s["body"]
            # Conservative normal-API accounting until count-endpoint limits are verified.
            limiter.acquire(s["legacy_bound"])
            count=client.responses.input_tokens.count(model=b["model"],input=b["input"],reasoning=b["reasoning"]).input_tokens
            result={k:v for k,v in s.items() if k!="body"}
            result.update(official_count=count,matches_historical_usage=count==s["actual_input"],
                          proposed_queue_reservation=exact_reservation(s["legacy_bound"],count))
            rows.append(result)
            print(json.dumps(result,ensure_ascii=False),flush=True)
        path=root/("batch-count-"+ref[:12]+".json")
        path.write_text(json.dumps({"source_commit":ref,"samples":rows},ensure_ascii=False,indent=2))
        print("計数結果:",path)
        print("試験結果のみ。稼働中のscheduler・研究条件・費用予約は変更していません。")

if __name__=="__main__":
    main()
