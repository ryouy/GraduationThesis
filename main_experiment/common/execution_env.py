"""ローカル/Colab共通の秘密・永続履歴・単一writer管理。"""
import os
import sys
from pathlib import Path
from contextlib import contextmanager

def is_colab():
    return "google.colab" in sys.modules or bool(os.environ.get("COLAB_RELEASE_TAG")) or bool(os.environ.get("COLAB_BACKEND_VERSION"))

def state_directory():
    override=os.environ.get("THESIS_STATE_DIR")
    if override:
        return Path(override).expanduser().resolve()
    if is_colab():
        return Path("/content/GraduationThesis_phase1_local")
    return Path.home()/".graduation_thesis"

def get_secrets(project_dir=None,*,require_openai=True):
    """環境変数 > ローカル.env、Colabでは環境変数 > Secrets。値を表示しない。"""
    names=("OPENAI_API_KEY","GITHUB_RESULTS_TOKEN") if require_openai else ("GITHUB_RESULTS_TOKEN",)
    if not is_colab():
        from dotenv import load_dotenv
        load_dotenv(state_directory()/".env",override=False)
        if project_dir:
            load_dotenv(Path(project_dir)/".env",override=False)
    result={}
    for name in names:
        value=os.environ.get(name)
        if not value and is_colab():
            from google.colab import userdata
            value=userdata.get(name)
        if not value:
            raise RuntimeError(f"{name} が未設定。ローカルは環境変数/.env、ColabはSecretsを確認")
        result[name]=value
    return result

def writer_lock(root):
    from filelock import FileLock
    root=Path(root)
    root.mkdir(parents=True,exist_ok=True)
    return FileLock(str(root/"writer.lock"),timeout=0)

@contextmanager
def single_writer(root):
    from filelock import Timeout
    lock=writer_lock(root)
    try:
        with lock:
            yield
    except Timeout as exc:
        raise RuntimeError("同じPCの別実験が実行中です。先に停止してください") from exc
