"""Phase 1: SQLite FULL durable checkpoints; native Git snapshot publication.
One machine owns a run. No remote force push; explicit, fenced handoff only.
"""
import base64
import json
import os
import sqlite3
import subprocess
import tempfile
import time
import uuid
from pathlib import Path
from .validation import safe_id,safe_path,sha256,json_bytes
from .github_storage import git_blob_sha,HeadConflict
from .dashboard import progress_files

MAX_ARTIFACT_BYTES = 10_000_000
FORMAL_MANIFEST_MAX_BYTES = 80_000_000
FORMAL_RUN_ROOT = "main_experiment/runs/v0100-bg-main-001"

class SyncError(RuntimeError):
    pass

class LocalCapacity:
    """No REST requests are needed for local Phase 1 or native Git synchronization."""
    def __init__(self,ledger):
        self.ledger=ledger
    def snapshot(self):
        return self.ledger.snapshot()
    def require_capacity(self,count=1,*,reserve=False):
        pass
    def wait_seconds(self,count=1,*,reserve=False):
        return 0

class _RemoteView:
    def __init__(self,storage):
        self.storage=storage
    def read_bytes(self,path,*,ref=None,missing_ok=False,reserve=False):
        return self.storage._read_git(ref,path,missing_ok)

class LocalStorage:
    buffered=True
    def __init__(self,directory,repository,token,limiter,run_id,*,branch="main",remote=None,clock=time.time,takeover=False):
        self.root="main_experiment/runs/"+safe_id(run_id)
        self.guard=self.root+"/writer.json"
        self.manifest_path=self.root+"/manifest.json"
        self.directory=Path(directory)
        self.directory.mkdir(parents=True,exist_ok=True)
        self.git_dir=self.directory/"git"
        self.branch=branch
        self.remote=remote or "https://github.com/"+repository+".git"
        self.clock=clock
        self.takeover=takeover
        self.limiter=LocalCapacity(limiter)
        self.env=os.environ.copy()
        self.env.update(GIT_TERMINAL_PROMPT="0",GIT_CONFIG_NOSYSTEM="1",
                        GIT_CONFIG_GLOBAL=os.devnull,GIT_AUTHOR_NAME="Thesis experiment",
                        GIT_AUTHOR_EMAIL="thesis-experiment@users.noreply.github.com",
                        GIT_COMMITTER_NAME="Thesis experiment",
                        GIT_COMMITTER_EMAIL="thesis-experiment@users.noreply.github.com")
        # Authentication is process-local: no credential in remote URL, config, or logs.
        if token and self.remote.startswith("https://github.com/"):
            self.env.update(GIT_CONFIG_COUNT="1",GIT_CONFIG_KEY_0="http.https://github.com/.extraheader",
                            GIT_CONFIG_VALUE_0="Authorization: Basic "+base64.b64encode(("x-access-token:"+token).encode()).decode())
        else:
            self.env["GIT_CONFIG_COUNT"]="0"
        if not self.git_dir.exists():
            self.git_dir.mkdir()
            self._git("init","--bare")
        self.db=sqlite3.connect(self.directory/"state.sqlite3",timeout=10)
        self.db.execute("PRAGMA journal_mode=DELETE")
        self.db.execute("PRAGMA synchronous=FULL")
        self.db.executescript("CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY,v TEXT NOT NULL);"
                              "CREATE TABLE IF NOT EXISTS pending(path TEXT PRIMARY KEY,data BLOB NOT NULL);")
        if self._get("owner") is None:
            with self.db:
                self._set("owner",uuid.uuid4().hex)
                self._set("identity",self.root+"|"+self.remote+"|"+branch)
                self._set("revision","0")
        if self._get("identity")!=self.root+"|"+self.remote+"|"+branch:
            raise SyncError("ローカル保存先のrun・repository不一致")
        self.claimed=False
        self._refresh()
        self._reconcile()

    def close(self):
        self.db.close()

    def _get(self,key,default=None):
        row=self.db.execute("SELECT v FROM meta WHERE k=?",(key,)).fetchone()
        return row[0] if row else default
    def _set(self,key,value):
        self.db.execute("INSERT OR REPLACE INTO meta VALUES (?,?)",(key,str(value)))
    def _delete(self,key):
        self.db.execute("DELETE FROM meta WHERE k=?",(key,))
    def _pending(self):
        return dict(self.db.execute("SELECT path,data FROM pending"))
    def _git(self,*args,data=None,env=None,allow_missing=False):
        if args[0] in {"fetch","push"}:
            with self.db:
                key="git_"+args[0]+"_count"
                self._set(key,int(self._get(key,"0"))+1)
        try:
            p=subprocess.run(["git","--git-dir="+str(self.git_dir),*args],input=data,
                             stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env or self.env,timeout=180)
        except (OSError,subprocess.TimeoutExpired):
            raise SyncError("Git通信・処理に失敗。ローカル保存を保持し停止") from None
        if p.returncode:
            if allow_missing and p.returncode==1:
                return None
            raise SyncError("Git "+args[0]+" に失敗。詳細は認証・ネットワーク・remote権限を確認") from None
        return p.stdout
    def _refresh(self):
        self._git("fetch","--no-tags","--depth=1",self.remote,
                  "+refs/heads/"+self.branch+":refs/remotes/thesis/"+self.branch)
        self.remote_head=self._git("rev-parse","refs/remotes/thesis/"+self.branch).decode().strip()
    def _read_git(self,ref,path,missing_ok=False):
        path=safe_path(path)
        obj=ref+":"+path
        if missing_ok:
            entries=self._git("ls-tree","-z",ref,"--",path)
            if not entries:
                return None
        return self._git("cat-file","blob",obj)
    def _run_tree(self,ref):
        out=self._git("ls-tree","-r","-z",ref,"--",self.root+"/")
        return {p.decode():meta.split()[2].decode() for meta,p in
                (entry.split(b"\t",1) for entry in out.split(b"\0") if entry)}
    def _save_base(self,head,clear=False):
        # Keep base object reachable even across fetch of newer remote history.
        self._git("update-ref","refs/thesis/base",head)
        with self.db:
            self._set("base",head)
            if clear:
                self.db.execute("DELETE FROM pending")
                self._delete("inflight")
                self._set("last_sync",self.clock())
                self._set("synced_batches",int(self._get("synced_batches","0"))+1)
    def _reconcile(self):
        base=self._get("base")
        if base is None:
            self._save_base(self.remote_head)
            base=self.remote_head
        inflight=self._get("inflight")
        remote_tree=self._run_tree(self.remote_head)
        if inflight and remote_tree==self._run_tree(inflight):
            self._save_base(self.remote_head,clear=True)
        elif remote_tree==self._run_tree(base):
            self._save_base(self.remote_head)
            # Previous push definitely did not change run files, or had only identical content.
            with self.db:
                self._delete("inflight")
        elif self.takeover and not self.pending_count() and not inflight:
            # A returning Mac with a clean local cache may adopt the newer
            # published tree ONLY during explicit handoff. Never drop a local
            # unsynchronized journal.
            self._save_base(self.remote_head)
        else:
            raise SyncError("同一runのremote変更を検出。別writer/失われたローカルDBを確認。上書き禁止")

    def claim(self):
        raw=self.read_bytes(self.guard,missing_ok=True)
        owner=self._get("owner")
        takeover=self.takeover
        # After this point even a handoff writer must stop on a remote change.
        self.takeover=False
        if raw is not None:
            marker=json.loads(raw)
            remote_owner=marker.get("owner")
            if remote_owner!=owner:
                if not takeover or not remote_owner or self.pending_count():
                    raise SyncError("別端末が所有するrun。前端末の停止を確認して明示的に引き継ぐか、元のSQLite/Gitを保持して再開してください")
                owner=uuid.uuid4().hex
                # Retain the previous owner for recovery of an interrupted
                # ownership push. Local owner and intent are committed together.
                new_marker={"schema":1,"owner":owner,"previous_owner":remote_owner,
                            "handoff_at_epoch":self.clock()}
                self.claimed=True
                with self.db:
                    self._set("owner",owner)
                    self.db.execute("INSERT OR REPLACE INTO pending VALUES (?,?)",(self.guard,json_bytes(new_marker)))
                    self._set("revision",int(self._get("revision"))+1)
                self.sync(force=True)
                return
            self.claimed=True
            # A crash before the first claim push may leave only a local guard.
            published=self._read_git(self._get("base"),self.guard,True)
            if published is None:
                self.sync(force=True)
            elif json.loads(published).get("owner")!=owner:
                if (takeover and self._pending().get(self.guard)==raw and
                        marker.get("previous_owner")==json.loads(published).get("owner")):
                    self.sync(force=True)
                else:
                    raise SyncError("remote所有権不一致。中断した引き継ぎは再度明示的に実行してください")
            return
        if takeover:
            raise SyncError("引き継ぎ対象の既存runがありません")
        if self.read_bytes(self.manifest_path,missing_ok=True) is not None:
            raise SyncError("旧runを新版で引き継ぐことは禁止。新しいrun IDを使用")
        self.claimed=True
        self.commit_batch({self.guard:json_bytes({"schema":1,"owner":owner})},
                          expected_head=self.head(),message="Claim local run")
        self.sync(force=True)

    def head(self,*,reserve=False):
        return "local:"+self._get("revision","0")
    def read_bytes(self,path,*,ref=None,missing_ok=False,reserve=False):
        path=safe_path(path)
        if ref is not None and ref!=self.head():
            raise SyncError("ローカルsnapshotの参照が古い")
        row=self.db.execute("SELECT data FROM pending WHERE path=?",(path,)).fetchone()
        if row is not None:
            return row[0]
        return self._read_git(self._get("base"),path,missing_ok)
    def verify_git(self,artifact,ref):
        raw=self.read_bytes(artifact["path"],ref=ref,missing_ok=True)
        return raw is not None and len(raw)==artifact["bytes"] and sha256(raw)==artifact["sha256"]
    def commit_batch(self,files,*,expected_head,message,reserve=True):
        if not self.claimed:
            raise SyncError("run所有権の確立前は保存できません")
        if expected_head!=self.head():
            raise HeadConflict("ローカルsnapshot競合")
        for path,data in files.items():
            if not safe_path(path).startswith(self.root+"/") or not isinstance(data,bytes):
                raise ValueError("run外または不正な成果物")
            limit = (FORMAL_MANIFEST_MAX_BYTES if self.root == FORMAL_RUN_ROOT
                     and path == self.manifest_path else MAX_ARTIFACT_BYTES)
            if len(data) > limit:
                raise ValueError(f"成果物サイズ上限: {path} ({len(data)} > {limit} bytes)")
            if "/checkpoints/" in path:
                old=self.read_bytes(path,missing_ok=True)
                if old is not None and old!=data:
                    raise SyncError("不変成果物の変更禁止")
        with self.db:
            self.db.executemany("INSERT OR REPLACE INTO pending VALUES (?,?)",files.items())
            self._set("revision",int(self._get("revision"))+1)
        return self.head()
    def statistics(self):
        return {"native_git_fetches":int(self._get("git_fetch_count","0")),
                "native_git_pushes":int(self._get("git_push_count","0")),
                "synced_batches":int(self._get("synced_batches","0")),"rest_calls":0,
                "pending_files":self.pending_count()}
    def pending_count(self):
        return self.db.execute("SELECT count(*) FROM pending").fetchone()[0]
    def sync(self,*,force=False,interval=300):
        if not self.pending_count():
            return False
        if not force and self.clock()-float(self._get("last_sync","0"))<interval:
            return False
        for attempt in range(3):
            self._refresh()
            self._reconcile()
            files=self._pending()
            if not files:
                return True
            base=self._get("base")
            if self.manifest_path in files:
                manifest=json.loads(files[self.manifest_path])
                files.update(progress_files(_RemoteView(self),base,manifest))
            # Build a new tree from current remote, not from a user's working checkout.
            with tempfile.TemporaryDirectory(dir=self.directory) as d:
                env={**self.env,"GIT_INDEX_FILE":str(Path(d)/"index")}
                self._git("read-tree",base,env=env)
                rows=[]
                for path,data in sorted(files.items()):
                    oid=self._git("hash-object","-w","--stdin",data=data).decode().strip()
                    if oid!=git_blob_sha(data):
                        raise SyncError("Git blob hash不一致")
                    rows.append(("100644 "+oid+"\t"+safe_path(path)+"\0").encode())
                self._git("update-index","-z","--index-info",data=b"".join(rows),env=env)
                tree=self._git("write-tree",env=env).decode().strip()
            commit=self._git("commit-tree",tree,"-p",base,"-m","Sync "+self.root).decode().strip()
            self._git("update-ref","refs/thesis/inflight",commit)
            with self.db:
                self._set("inflight",commit)
            # Non-force fast-forward push. On a lost response, reconcile actual run tree.
            try:
                self._git("push",self.remote,commit+":refs/heads/"+self.branch)
            except SyncError:
                self._refresh()
                self._reconcile()
                if not self.pending_count():
                    return True
                if self.remote_head==base or attempt==2:
                    raise
                continue
            self._refresh()
            self._reconcile()
            if not self.pending_count():
                return True
        raise SyncError("GitHub同期の確定に失敗。SQLiteの未同期データを保持")
