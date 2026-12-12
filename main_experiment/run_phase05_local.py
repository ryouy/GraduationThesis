"""Local Jupyter adapter; uses original owner DB, never migrates source identity."""
import json
import re
from pathlib import Path
from .common.validation import select_config_profile,config
from .common.execution_env import state_directory,single_writer,get_secrets,is_colab
from .common.local_storage import LocalStorage
from .common.github_storage import GitHubStorage
from .common.rate_limit import RateLimiter,prepare_github_session
from .common.checkpoint import Checkpoint
from .phase05_v0100 import run,snapshot

def execute(source_run,source_code,execution_code,*,probe_snapshots=(),cue_snapshot=None,
            confirm_snapshots=(),provisional=True,freeze=False,writer_stopped=False,
            confirmed_idle=False,emit=print):
    if is_colab() or not writer_stopped: raise RuntimeError("元のローカルPC・単一writer確認が必要")
    if not all(re.fullmatch(r"[0-9a-f]{40}",v) for v in (source_code,execution_code)):
        raise ValueError("固定SHAが必要")
    import subprocess
    root=Path(__file__).resolve().parents[1]
    if subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()!=execution_code or subprocess.check_output(["git","-C",str(root),"status","--porcelain","--untracked-files=no"],text=True).strip():
        raise RuntimeError("05固定コード不一致")
    select_config_profile("v0100")
    state=state_directory()
    from .common.validation import safe_id
    directory=state/"storage"/safe_id(source_run)
    if not (directory/"state.sqlite3").is_file() or not (directory/"git").is_dir():
        raise RuntimeError("元のSQLite/Git保存領域が必要")
    token=get_secrets(root,require_openai=False)["GITHUB_RESULTS_TOKEN"]
    spec=config("experiment")["storage"]
    with single_writer(state):
        prepare_github_session(state/"github.json",confirmed_idle=confirmed_idle,wait=True)
        limiter=RateLimiter(state/"github.json")
        local=LocalStorage(directory,spec["repository"],token,limiter,source_run,branch=spec["branch"])
        try:
            raw=local.read_bytes(local.manifest_path,missing_ok=True)
            if raw is None or local.read_bytes(local.guard,missing_ok=True) is None:
                raise RuntimeError("既存run/ownerが必要")
            original=json.loads(raw)
            if original["code_commit"]!=source_code or original["mode"]!=("test" if provisional else "main"):
                raise RuntimeError("source固定SHA/mode不一致")
            local.claim()
            cp=Checkpoint(local,source_run,code_commit=source_code,config_sha256=original["config_sha256"],mode=original["mode"])
            remote=GitHubStorage(spec["repository"],token,limiter,branch=spec["branch"])
            origins=[snapshot(remote,*v) for v in probe_snapshots]
            cue=snapshot(remote,*cue_snapshot) if cue_snapshot else None
            confirms=[snapshot(remote,*v) for v in confirm_snapshots]
            def progress(d):
                local.sync(interval=300)
                emit(dict(d,storage=local.statistics()))
            result=run(cp,origins,remote_storage=remote,cue_origin=cue,freeze=freeze,
                       confirm_origins=confirms,provisional=provisional,emit=progress)
            local.sync(force=True)
            emit(dict(status="synced",commit=local.remote_head,storage=local.statistics()))
            return result
        except BaseException:
            emit(dict(status="stopped; SQLite retained",storage=local.statistics()))
            raise
        finally:
            local.close()
