"""Local-only persistent fixture storage for 03; never uses network or real run paths."""
import hashlib
import json
import sqlite3
from pathlib import Path
from types import SimpleNamespace

from .common.validation import sha256, safe_path, json_bytes
from .common.github_storage import HeadConflict
from .common.checkpoint import Checkpoint
from . import phase03_v0100 as p

RUN = "v0100-demo-03-001"

class DemoStorage:
    """Immutable source snapshots and transactional local checkpoint/Release substitute."""
    buffered = True
    def __init__(self, fixture, database):
        self.fixture = Path(fixture).resolve()
        self.sources = {}
        for stage in ("explore","confirm"):
            folder=self.fixture/stage
            path=folder/"main_experiment"/"runs"/RUN/"manifest.json"
            raw=path.read_bytes()
            manifest=json.loads(raw)
            if not (folder/"DEMO_ONLY.txt").is_file() or manifest.get("mode")!="test" or manifest.get("run_id")!=RUN or manifest.get("synthetic_test_only") is not True:
                raise ValueError("デモ専用fixtureが必要")
            ref=hashlib.sha1(raw).hexdigest()
            self.sources[stage]=(ref,folder)
        database=Path(database)
        database.parent.mkdir(parents=True,exist_ok=True)
        self.db=sqlite3.connect(database)
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS commits (seq INTEGER PRIMARY KEY, ref TEXT UNIQUE);
            CREATE TABLE IF NOT EXISTS files (seq INTEGER, path TEXT, data BLOB, PRIMARY KEY(seq,path));
            CREATE TABLE IF NOT EXISTS assets (id INTEGER PRIMARY KEY, tag TEXT, name TEXT, data BLOB, UNIQUE(tag,name));
        """)
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO commits VALUES (0,?)",("0"*40,))
        self.limiter=SimpleNamespace(snapshot=lambda:{"local_only":True})
    def close(self): self.db.close()
    def head(self):
        return self.db.execute("SELECT ref FROM commits ORDER BY seq DESC LIMIT 1").fetchone()[0]
    def read_bytes(self,path,*,ref=None,missing_ok=False):
        path=safe_path(path)
        for _,(source_ref,folder) in self.sources.items():
            if ref==source_ref:
                f=folder/path
                if f.is_file(): return f.read_bytes()
                if missing_ok: return None
                raise FileNotFoundError(path)
        revision=self.db.execute("SELECT seq FROM commits WHERE ref=?",(ref or self.head(),)).fetchone()
        if revision is None: raise ValueError("unknown snapshot")
        row=self.db.execute("SELECT data FROM files WHERE path=? AND seq<=? ORDER BY seq DESC LIMIT 1",(path,revision[0])).fetchone()
        if row is None:
            if missing_ok: return None
            raise FileNotFoundError(path)
        return row[0]
    def commit_batch(self,files,*,expected_head,message):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            if self.head()!=expected_head: raise HeadConflict("demo head conflict")
            seq=self.db.execute("SELECT max(seq)+1 FROM commits").fetchone()[0]
            for path,raw in files.items():
                if not safe_path(path).startswith("main_experiment/runs/v0100-demo-03-"):
                    raise ValueError("demo writes only")
                if "/checkpoints/" in path:
                    previous=self.read_bytes(path,missing_ok=True)
                    if previous is not None and previous!=raw: raise ValueError("immutable demo chunk")
                self.db.execute("INSERT INTO files VALUES (?,?,?)",(seq,path,raw))
            ref=hashlib.sha1(json_bytes([expected_head,seq,sorted((k,sha256(v)) for k,v in files.items())])).hexdigest()
            self.db.execute("INSERT INTO commits VALUES (?,?)",(seq,ref))
        return ref
    def upload_asset(self,tag,name,data):
        if not tag.startswith("v0100-demo-03-"): raise ValueError("demo Release only")
        name=sha256(data)+"-"+Path(name).name
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO assets(tag,name,data) VALUES (?,?,?)",(tag,name,data))
            aid,raw=self.db.execute("SELECT id,data FROM assets WHERE tag=? AND name=?",(tag,name)).fetchone()
        if raw!=data: raise ValueError("asset mismatch")
        return dict(kind="release",tag=tag,asset_id=aid,name=name,bytes=len(data),sha256=sha256(data))
    def download_asset(self,aid):
        row=self.db.execute("SELECT data FROM assets WHERE id=?",(aid,)).fetchone()
        if row is None: raise FileNotFoundError(aid)
        return row[0]
    def statistics(self):
        return {"local_only":True,"assets":self.db.execute("SELECT count(*) FROM assets").fetchone()[0]}

def prepare(storage,stage,code_commit,config_sha256,*,variant="qwen"):
    ref,_=storage.sources[stage]
    groups,digest=p.load_source(storage,RUN,ref,stage,verify_csv=True)
    run_id=f"v0100-demo-03-{variant}-{stage}-"+sha256(json_bytes([code_commit,digest]))[:12]
    cp=Checkpoint(storage,run_id,code_commit=code_commit,config_sha256=config_sha256,mode="test")
    source=dict(source_run=RUN,source_commit=ref,source_manifest_sha256=digest,code_commit=code_commit)
    if "probe-hidden-source" in cp.manifest["chunks"]:
        if json.loads(p.artifact(storage,cp.manifest,"probe-hidden-source",cp.head))!=source: raise ValueError("demo source mismatch")
    else: cp.save("probe-hidden-source",p.STEP,{"data.json":json_bytes(source)})
    return cp,groups,source

def payload_size(cp):
    return sum(a["bytes"] for c in cp.manifest["chunks"].values() for a in c["artifacts"])
