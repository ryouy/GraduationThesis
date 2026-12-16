"""ローカル/Colab長時間実行入口。固定commitのcheckoutから python -m main_experiment.run_v0100_phase1。"""
import argparse
import subprocess
from pathlib import Path
from .common.validation import config, ROOT, select_config_profile
select_config_profile("v0100")
from .common.execution_env import state_directory,get_secrets,single_writer
from .common.rate_limit import prepare_github_session
from .common.phase1_concepts import concept_tick
from .common.phase1_probe_texts import probe_tick
from .common.phase1_runtime import open_phase
from .common.auto_runner import run_automatic

def parser():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--step",choices=["01","02"],default="01")
    p.add_argument("--run-id",default="v0100-preparation-001")
    p.add_argument("--paid",action="store_true",help="明示的なAPI使用許可")
    p.add_argument("--budget",type=float,default=None)
    p.add_argument("--mode",choices=["background","batch"],default="batch",help="旧CLI既定はBatch。新版ローカルNotebookは明示的にbackground")
    p.add_argument("--main",action="store_true",help="正式データ準備を直接開始（研究者承認済み方針）")
    p.add_argument("--reviewed",action="store_true",help="別runの統合試験（1～2ペア、保存・復元・料金・枠）レビュー済み")
    p.add_argument("--integration-test",action="store_true",help="別runで2 X、予算最大1 USD、品質監査は省略しない")
    p.add_argument("--max-items",type=int,default=50)
    p.add_argument("--max-active",type=int,default=10)
    p.add_argument("--account-queue-limit",type=int,default=200000)
    p.add_argument("--external-tokens",type=int,default=40000)
    p.add_argument("--exclusive-standard",action="store_true")
    p.add_argument("--confirmed-idle",action="store_true")
    p.add_argument("--storage",choices=["local","github"],default="local")
    p.add_argument("--confirm-single-writer",action="store_true",help="他の実験writerを停止済み")
    p.add_argument("--server-retry-approval",choices=["researcher-02-server-retry"],help="正式02 server_error 1件の承認済み移行")
    p.add_argument("--resilience-upgrade",action="store_true",help="正式02専用の承認済み耐障害性コード更新")
    p.add_argument("--takeover",action="store_true",help="前端末が完全停止したことを確認し、GitHubから正式02を引き継ぐ")
    p.add_argument("--legacy-source-synced",action="store_true",help="旧版の場合だけ、前端末の全SQLite保存がGitHubと一致すると確認済み")
    p.add_argument("--allow-transport-upgrade",action="store_true")
    p.add_argument("--m013-approval",choices=["M013"],help="MASTER承認済み統合試験のみの一回限り移行")
    p.add_argument("--m014-approval",choices=["M014"],help="01完了・02未開始の承認済み統合試験移行")
    p.add_argument("--m015-approval",choices=["M015"],help="02実行途中の承認済み限定復旧")
    p.add_argument("--m019-approval",choices=["M019"])
    p.add_argument("--m019-target-sha")
    p.add_argument("--m020-execution-approval",choices=["M020-EXECUTE"],help="復旧後の別途MASTER実行承認")
    p.add_argument("--saved-only",action="store_true",help="保存済み応答のみ。API通信禁止")
    p.add_argument("--text-mode",choices=["explore","confirm"],default="explore")
    p.add_argument("--pair-window",type=int,default=40)
    p.add_argument("--once",action="store_true")
    p.add_argument("--notebook-progress",action="store_true")
    p.add_argument("--attach-background-job")
    p.add_argument("--attach-response-id")
    p.add_argument("--confirm-prices",action="store_true",help="実単価確認済み")
    p.add_argument("--allow-after-20h",action="store_true",help="旧互換オプション（M020以降は効果なし）")
    return p

def main(argv=None):
    a=parser().parse_args(argv)
    if a.server_retry_approval:
        if (not a.main or a.integration_test or a.run_id!="v0100-bg-main-001" or
                a.step!="02" or a.mode!="background" or a.storage!="local" or
                not a.confirm_single_writer or a.budget!=20 or not a.paid or
                not a.confirm_prices or a.resilience_upgrade or a.takeover or
                a.legacy_source_synced or a.saved_only or a.allow_transport_upgrade or
                any((a.m013_approval,a.m014_approval,a.m015_approval,a.m019_approval,
                     a.m020_execution_approval,a.attach_background_job,a.attach_response_id))):
            raise ValueError("正式02 server_error 復旧承認の条件が不一致")
    if a.resilience_upgrade or a.takeover or a.legacy_source_synced:
        if (not a.resilience_upgrade or not a.main or a.integration_test or a.run_id!="v0100-bg-main-001" or
                a.step!="02" or a.mode!="background" or a.storage!="local" or not a.confirm_single_writer or
                a.budget!=20 or (a.legacy_source_synced and not a.takeover)):
            raise ValueError("正式02・20 USD・単一writer確認付きのみの耐障害性更新/引継ぎ")
    if not a.run_id.startswith("v0100-") or a.max_items!=50 or a.text_mode!="explore" or a.allow_transport_upgrade:
        raise ValueError("v0100 new run, 50 initial X, exploration only; no migration")
    if a.m013_approval and (not a.integration_test or a.run_id!="v0100-bg-integration-001" or a.step!="01" or a.mode!="background" or a.storage!="local" or not a.confirm_single_writer):
        raise ValueError("M013承認対象外")
    if a.m014_approval and (not a.integration_test or a.run_id!="v0100-bg-integration-001" or a.step!="02" or a.mode!="background" or a.storage!="local" or not a.confirm_single_writer or a.m013_approval):
        raise ValueError("M014承認対象外")
    if a.m015_approval and (not a.integration_test or a.run_id!="v0100-bg-integration-001" or a.step!="02" or a.mode!="background" or a.storage!="local" or not a.confirm_single_writer or a.m013_approval or a.m014_approval):
        raise ValueError("M015承認対象外")
    if a.saved_only or a.m019_approval or a.m019_target_sha or a.m020_execution_approval:
        if (a.saved_only==bool(a.m020_execution_approval) or a.m019_approval!="M019" or not a.m019_target_sha or
            a.paid==a.saved_only or not a.integration_test or a.main or a.run_id!="v0100-bg-integration-001" or
            a.step!="02" or a.mode!="background" or a.storage!="local" or not a.confirm_single_writer or
            a.budget!=1 or a.attach_background_job or a.attach_response_id or a.allow_after_20h or
            any((a.m013_approval,a.m014_approval,a.m015_approval))):
            raise ValueError("M019 saved-only approval mismatch")
        if a.saved_only:
            a.once=True
    scope={"categories":[[f"c{i:02d}",cat,20] for i,cat in enumerate(config("experiment")["categories"],1)],"target_concepts":25}
    if a.main and a.integration_test:
        raise ValueError("正式準備と試験モードは併用不可")
    if a.integration_test:
        if a.mode!="background" or not a.run_id.startswith("v0100-bg-integration-"):
            raise ValueError("統合試験は専用Background run IDが必要")
        scope={"categories":[["c01",config("experiment")["categories"][0],2]],"target_concepts":2}
    elif a.run_id.startswith("v0100-bg-integration-"):
        raise ValueError("統合試験runを本準備に使わない")
    repo=ROOT.parent
    sha=subprocess.check_output(["git","-C",str(repo),"rev-parse","HEAD"],text=True).strip()
    if subprocess.check_output(["git","-C",str(repo),"status","--porcelain","--untracked-files=no"],text=True).strip():
        raise RuntimeError("固定checkoutに未commitの変更があります。保存済みコードから実行してください")
    print("固定CODE_COMMIT:",sha,"scope:",scope)
    if (a.saved_only or a.m020_execution_approval) and a.m019_target_sha!=sha:
        raise RuntimeError("M019 target SHA must match checkout")
    if not a.paid and not a.saved_only:
        print("DRY_RUN: API送信・保存なし")
        return
    if a.mode=="background" and (a.storage!="local" or not a.confirm_single_writer or not a.run_id.startswith("v0100-bg-")):
        raise ValueError("Backgroundは新規v0100-bg- run、ローカル保存、他writer停止確認が必要")
    if bool(a.attach_background_job)!=bool(a.attach_response_id) or (a.attach_background_job and a.mode!="background"):
        raise ValueError("復旧にはBackground job/response IDの両方が必要")
    if a.budget is None or not 0<a.budget<=20 or (not a.confirm_prices and not a.saved_only):
        raise ValueError("paid: --budget (<=20), --confirm-prices required")
    if a.mode=="background" and not a.integration_test and not (a.main or a.reviewed):
        raise RuntimeError("正式準備は --main を指定してください")
    if a.integration_test and a.budget>1:
        raise ValueError("統合試験予算は1 USD以下")
    if not 0<a.account_queue_limit<=200000 or a.external_tokens<0:
        raise ValueError("queue limit")
    if a.mode in {"standard","auto"} and not a.exclusive_standard:
        raise ValueError("通常APIは外部利用なしを確認して --exclusive-standard")
    if not 1<=a.pair_window<=150:
        raise ValueError("pair-windowは1～150")
    from transformers import AutoTokenizer
    import torch
    from .common.model_loader import load_embedding
    root=state_directory()
    with single_writer(root):
        if a.storage=="github":
            if not a.confirm_single_writer:
                raise RuntimeError("他writer停止の確認が必要")
            prepare_github_session(root/"github.json",confirmed_idle=a.confirmed_idle,ask=lambda _: "n",wait=True)
        secrets=get_secrets(repo,require_openai=not a.saved_only) if a.saved_only else get_secrets(repo)
        spec=config("models")["models"]["0.5B"]
        tokenizer=AutoTokenizer.from_pretrained(spec["id"],revision=spec["revision"],trust_remote_code=False)
        embedding=load_embedding(device="cuda" if torch.cuda.is_available() else "cpu")
        phase=open_phase(run_id=a.run_id,code_commit=sha,step="01_concept_candidates" if a.step=="01" else "02_probe_text_generation",
                        mode=a.mode,model_size="0.5B",resume=None if a.step=="01" else True,
                        scope=scope,api_budget=a.budget,max_active_batches=a.max_active,queue_limit=a.account_queue_limit,
                        external_tokens=a.external_tokens,confirmed_idle=a.confirmed_idle,ledger_dir=root,
                        github_token=secrets["GITHUB_RESULTS_TOKEN"],api_key=None if a.saved_only else secrets["OPENAI_API_KEY"],
                        run_mode="test" if a.integration_test else "main",exclusive_standard=a.exclusive_standard,allow_transport_upgrade=a.allow_transport_upgrade,
                        storage_mode="github-checkpoint-v1" if a.storage=="github" else "sqlite-git-v1",
                        confirm_single_writer=a.confirm_single_writer,m013_approval=a.m013_approval,m014_approval=a.m014_approval,m015_approval=a.m015_approval,m019_approval=a.m019_approval,m019_target=a.m019_target_sha,saved_only=a.saved_only,m020_execution_approval=a.m020_execution_approval,
                        resilience_upgrade=a.resilience_upgrade,takeover=a.takeover,legacy_source_synced=a.legacy_source_synced,
                        server_retry_approval=a.server_retry_approval)
        folder=root/a.run_id/"human_audit"
        tick=(lambda:concept_tick(phase,scope,embedding,tokenizer)) if a.step=="01" else (lambda:probe_tick(phase,a.text_mode,embedding,tokenizer,folder,a.pair_window))
        phase.notebook_progress=a.notebook_progress
        if a.attach_background_job:
            phase.api.attach_response(a.attach_background_job,a.attach_response_id)
            if getattr(phase.cp.storage,"buffered",False): phase.cp.storage.sync(force=True)
        if a.saved_only:
            from .common.m019_migration import record_recovery
            try:
                result=tick()
                recovery=record_recovery(phase,result)
                print("M019 offline recovery boundary:",recovery["boundary"],"; no API calls",flush=True)
                if recovery["boundary"]=="human_audit":
                    print("人手監査待ち:",recovery["human_wait"],"件 / CSV:",folder,flush=True)
                return result
            finally:
                phase.cp.storage.sync(force=True)
        result=run_automatic(phase,tick,automatic=not a.once,interval=30 if a.mode=="background" else 300,emit=lambda s:print(s,flush=True))
        if a.step=="02":
            print("監査CSV:",folder)
        return result

if __name__=="__main__":
    main()
