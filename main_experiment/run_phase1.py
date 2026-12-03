"""ローカル長時間実行入口。固定commitのcheckoutから python -m main_experiment.run_phase1。"""
import argparse
import subprocess
from pathlib import Path
from .common.validation import config, ROOT
from .common.execution_env import state_directory,get_secrets,single_writer
from .common.rate_limit import prepare_github_session
from .common.phase1_concepts import scope_plan,concept_tick
from .common.phase1_probe_texts import probe_tick
from .common.phase1_runtime import open_phase
from .common.auto_runner import run_automatic

def parser():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--step",choices=["01","02"],default="01")
    p.add_argument("--run-id",default="phase1-tech-003")
    p.add_argument("--paid",action="store_true",help="明示的なAPI使用許可")
    p.add_argument("--budget",type=float,default=None)
    p.add_argument("--mode",choices=["batch","standard","auto"],default=None,help="既定は技術試験standard、本番batch")
    p.add_argument("--main",action="store_true")
    p.add_argument("--reviewed",action="store_true",help="技術試験のレビューと全候補準備を許可")
    p.add_argument("--max-items",type=int,default=2)
    p.add_argument("--max-active",type=int,default=10)
    p.add_argument("--account-queue-limit",type=int,default=200000)
    p.add_argument("--external-tokens",type=int,default=0)
    p.add_argument("--exclusive-standard",action="store_true")
    p.add_argument("--confirmed-idle",action="store_true")
    p.add_argument("--allow-transport-upgrade",action="store_true")
    p.add_argument("--text-mode",choices=["explore","confirm"],default="explore")
    p.add_argument("--pair-window",type=int,default=2)
    p.add_argument("--once",action="store_true")
    return p

def main(argv=None):
    a=parser().parse_args(argv)
    a.mode=a.mode or ("batch" if a.main else "standard")
    scope={"categories":[list(v) for v in scope_plan(a.max_items,100)],"target_concepts":100}
    repo=ROOT.parent
    sha=subprocess.check_output(["git","-C",str(repo),"rev-parse","HEAD"],text=True).strip()
    if subprocess.check_output(["git","-C",str(repo),"status","--porcelain","--untracked-files=no"],text=True).strip():
        raise RuntimeError("固定checkoutに未commitの変更があります。保存済みコードから実行してください")
    print("固定CODE_COMMIT:",sha,"scope:",scope)
    if not a.paid:
        print("DRY_RUN: API送信・保存なし")
        return
    if a.budget is None or not a.budget>0:
        raise ValueError("--budget でUSD上限を指定してください")
    if a.main and not (a.reviewed and a.max_items==200):
        raise ValueError("全候補準備には --main --reviewed --max-items 200 が必要")
    if not a.main and a.max_items>2:
        raise ValueError("技術試験は最大2 X")
    if a.mode in {"standard","auto"} and not a.exclusive_standard:
        raise ValueError("通常APIは外部利用なしを確認して --exclusive-standard")
    if not 1<=a.pair_window<=150:
        raise ValueError("pair-windowは1～150")
    from transformers import AutoTokenizer
    import torch
    from .common.model_loader import load_embedding
    root=state_directory()
    with single_writer(root):
        secrets=get_secrets(repo)
        spec=config("models")["models"]["0.5B"]
        tokenizer=AutoTokenizer.from_pretrained(spec["id"],revision=spec["revision"],trust_remote_code=False)
        embedding=load_embedding(device="cuda" if torch.cuda.is_available() else "cpu")
        phase=open_phase(run_id=a.run_id,code_commit=sha,step="01_concept_candidates" if a.step=="01" else "02_probe_text_generation",
                        mode=a.mode,model_size="0.5B",resume=None if a.step=="01" else True,
                        scope=scope,api_budget=a.budget,max_active_batches=a.max_active,queue_limit=a.account_queue_limit,
                        external_tokens=a.external_tokens,confirmed_idle=a.confirmed_idle,ledger_dir=root,
                        github_token=secrets["GITHUB_RESULTS_TOKEN"],api_key=secrets["OPENAI_API_KEY"],
                        run_mode="main" if a.main else "test",exclusive_standard=a.exclusive_standard,allow_transport_upgrade=a.allow_transport_upgrade)
        folder=root/a.run_id/"human_audit"
        tick=(lambda:concept_tick(phase,scope,embedding,tokenizer)) if a.step=="01" else (lambda:probe_tick(phase,a.text_mode,embedding,tokenizer,folder,a.pair_window))
        result=run_automatic(phase,tick,automatic=not a.once,emit=lambda s:print(s,flush=True))
        if a.step=="02":
            print("監査CSV:",folder)
        return result

if __name__=="__main__":
    main()
