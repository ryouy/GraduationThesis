"""Phase 1の同期自動巡回。中断時に送信済みジョブは再送しない。"""
import time
from .rate_limit import RateLimitError,format_jst
from .standard_limit import StandardLimitError
from .batch_api_client import BudgetExceeded
from .github_storage import HeadConflict,GitHubError
from .local_storage import SyncError

def report(phase,result,emit=print):
    progress=result["progress"]
    counts=progress.get("counts",{})
    target=progress.get("target")
    done=counts.get("x_ranked",counts.get("approved",0))
    bar=""
    if target:
        n=min(20,int(20*done/target))
        bar="["+"="*n+"."*(20-n)+f"] {done}/{target} "
    q=phase.scheduler.snapshot()
    m=phase.cp.manifest.get("metrics",{})
    r=phase.cp.storage.limiter.snapshot()
    emit(f"{bar}{progress['status']} | X生成 {counts.get('x_generated','-')} / Y順位 {counts.get('y_ranked','-')} / 承認文 {counts.get('approved','-')} | API稼働 {q['active']} 待機 {q['queued']} 回収 {q['collected']} | GitHub REST（全run直近60分） {r['used_last_hour']}/500 | 費用 ${m.get('api_usd',0):.5f} + 予約 ${m.get('api_reserved_usd',0):.5f} USD")
    if getattr(phase.cp.storage,"buffered",False):
        emit("保存通信: "+str(phase.cp.storage.statistics()))
    if result.get("api",{}).get("route"):
        emit("API方式: "+result["api"]["route"])
    if getattr(phase,"notebook_progress",False):
        import json
        from datetime import datetime, timezone
        jobs=[j for j in phase.api.jobs.values() if j["step_id"]==phase.step]
        elapsed=(datetime.now(timezone.utc)-datetime.fromisoformat(phase.cp.manifest["created_at"].replace("Z","+00:00"))).total_seconds()
        settings=phase.get("phase1-run-settings")["scope"]
        data={"step":phase.step,"status":progress["status"],"counts":counts,"target":target,"queue":q,"elapsed":elapsed,
              "scope":settings,"unregistered":sum(cid not in phase.index and not any(cid in j["request_ids"] for j in jobs) for cid in phase.wanted),
              "api_success":sum(len(j.get("successful_ids",[])) for j in jobs),"api_failed":sum(len(j.get("retryable_ids",[])) for j in jobs),"api_unknown":sum(len(j.get("unknown_ids",[])) for j in jobs),
              "spent":m.get("api_usd",0),"reserved":m.get("api_reserved_usd",0),"budget":phase.api.budget,
              "storage":phase.cp.storage.statistics() if getattr(phase.cp.storage,"buffered",False) else {},
              "errors":progress.get("errors",[]),"api_blocked":result.get("api",{}).get("blocked",[])}
        emit("NOTEBOOK_PROGRESS "+json.dumps(data,ensure_ascii=False))
    if counts.get("human_wait"):
        emit(f"人手監査待ち: {counts['human_wait']} 件")
    if q.get("retrieve_deferred"):
        emit(f"API取得保留: {q['retrieve_deferred']} 件（同じResponse IDで再確認、予約保持）")

def stop_reason(phase,result):
    p=result["progress"]
    q=phase.scheduler.snapshot()
    if q["ambiguous_ids"]:
        return "API結果不明。管理画面との照合が必要。自動再送しません。"
    if p.get("errors") or phase.blocked:
        if getattr(phase,"mode","batch")=="background" and (q["active"] or q["terminal_uncollected"]):
            return None
        return "API失敗・未確定結果。保存済みIDとエラーを確認してください: "+str(p.get("errors") or phase.blocked)
    if getattr(phase,"mode","batch")=="background" and (q["active"] or q["terminal_uncollected"]):
        return None
    if p["status"] in {"completed","paused","audit_wait","error","rejected"}:
        return {"completed":"工程完了","paused":"品質上の停止。監査結果を確認","audit_wait":"人手監査CSVを編集後、再実行","error":"エラーを確認","rejected":"不合格"}[p["status"]]
    pairs=result.get("pairs")
    if pairs is not None and not any(v["status"]=="running" for v in pairs.values()):
        return "現時点の説明文処理完了。Phase 2の探索判定または候補の準備が必要。"
    if getattr(phase,"mode","batch")!="background" and q["queued"] and not q["active"] and not any(
            phase.scheduler._tokens(j)<=q["available_input_upper"]
            for j in phase.api.jobs.values() if j["mode"]=="batch" and j["status"] in {"prepared","uploaded"}):
        return "外部Batchの使用枠を確認してから再実行"
    return None

def sync_phase(phase,*,force=False,emit=print):
    storage=phase.cp.storage
    if getattr(storage,"buffered",False):
        if storage.sync(force=force):
            emit("GitHub同期完了（native Git）: "+str(storage.statistics()))
        elif storage.pending_count():
            emit(f"ローカル保存済み・未同期ファイル {storage.pending_count()}")

def _run_automatic(phase,tick,*,automatic=True,interval=300,sleep=time.sleep,emit=print,max_cycles=None):
    minimum=30 if getattr(phase,"mode","batch")=="background" else 300
    if interval<minimum:
        raise ValueError("照会間隔が短すぎます")
    last=None; cycles=0
    while True:
        try:
            emit("処理中：API応答・ローカル保存・候補処理")
            last=tick()
            cycles+=1
            report(phase,last,emit)
            # Publish every completed formal-02 tick as well as paid-submit
            # boundaries, so a second Mac recovers audit decisions and outputs
            # promptly. Other runs retain their existing sync interval.
            formal=phase.cp.manifest.get("run_id")=="v0100-bg-main-001" and getattr(phase,"mode",None)=="background"
            sync_phase(phase,force=formal,emit=emit)
            reason=stop_reason(phase,last)
            if reason:
                sync_phase(phase,force=True,emit=emit)
                emit(reason)
                return last
            if not automatic or (max_cycles is not None and cycles>=max_cycles):
                return last
            # schedulerによる枠不足は次巡回で再確認。予備枠は温存。
            if getattr(phase,"mode","batch") in {"standard","auto"}:
                api=last.get("api",{})
                # 通常APIは結果回収済みなら次の依存処理へ直ちに進む。
                if api.get("standard_completed"):
                    continue
                delay=max(1,api.get("standard_wait_seconds",0),phase.cp.storage.limiter.wait_seconds(60))
                q=phase.scheduler.snapshot()
                if not api.get("standard_wait_seconds") and delay==1:
                    delay=interval if q["active"] or q["queued"] else 5
                if getattr(phase,"mode","batch")=="auto" and delay>interval:
                    delay=interval
            else:
                delay=max(interval,phase.cp.storage.limiter.wait_seconds(60))
            emit(f"次回確認: {format_jst(time.time()+delay)}")
            if delay>=300:
                sync_phase(phase,force=True,emit=emit)
            sleep(delay)
        except RateLimitError as exc:
            emit(str(exc))
            if not automatic or "安全停止" not in str(exc):
                raise
            delay=max(interval,phase.cp.storage.limiter.wait_seconds(60))
            sleep(delay)
        except StandardLimitError as exc:
            emit(str(exc))
            if not automatic or "枠不足" not in str(exc):
                raise
            sync_phase(phase,force=True,emit=emit)
            sleep(interval)
        except KeyboardInterrupt:
            emit("停止しました。保存済みチェックポイントから再開してください。結果不明の送信は再送しません。")
            return last
        except BudgetExceeded:
            emit("予算枠に達しました。未送信の処理を停止。既存runの予算は勝手に変更しないでください。")
            raise
        except (HeadConflict,GitHubError,SyncError):
            emit("GitHub保存を確認できません。同じrunの保存済みmanifestを照合して再開してください。結果不明のAPIは自動再送しません。")
            raise
        except (ValueError,KeyError,TypeError):
            emit("生成結果・監査形式または設定が不正。原応答は保存済みの場合があります。確認前に同一リクエストを再送しないでください。")
            raise
        except RuntimeError:
            emit("安全停止。保存済みmanifestとエラー内容を確認してください。結果不明の送信は自動再送しません。")
            raise

def run_automatic(phase,tick,*,automatic=True,interval=300,sleep=time.sleep,emit=print,max_cycles=None):
    try:
        result=_run_automatic(phase,tick,automatic=automatic,interval=interval,sleep=sleep,emit=emit,max_cycles=max_cycles)
    except BaseException:
        try:
            sync_phase(phase,force=True,emit=emit)
        except Exception:
            emit("GitHub未同期。SQLiteを削除せず同じrunで再開してください。")
        raise
    sync_phase(phase,force=True,emit=emit)
    return result
