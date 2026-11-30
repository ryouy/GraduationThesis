"""run manifestを唯一の進捗根拠とし、追記型チャンクと同時に保存する。"""
from copy import deepcopy
from .validation import safe_id, safe_path, sha256, json_bytes
from .logging_utils import utc_now

class Checkpoint:
    def __init__(self, storage, run_id, *, code_commit, config_sha256, mode="test"):
        self.storage=storage
        self.root="main_experiment/runs/"+safe_id(run_id)
        self.path=self.root+"/manifest.json"
        self.head=storage.head()
        self.manifest={"schema":1,"run_id":run_id,"mode":mode,"code_commit":code_commit,
                       "config_sha256":config_sha256,"created_at":utc_now(),"updated_at":None,
                       "chunks":{},"steps":{},"categories":{},"metrics":{}}
        raw=storage.read_bytes(self.path,ref=self.head,missing_ok=True)
        if raw is not None:
            import json
            previous=json.loads(raw)
            for k in ("schema","run_id","mode","code_commit","config_sha256"):
                if previous.get(k)!=self.manifest[k]:
                    raise RuntimeError("run identity mismatch: "+k)
            self.manifest=previous

    def verify(self, chunk_id):
        record=self.manifest["chunks"].get(chunk_id)
        if record is None:
            return False
        for a in record["artifacts"]:
            if a["kind"]=="git":
                data=self.storage.read_bytes(a["path"],ref=self.head)
            else:
                data=self.storage.download_asset(a["asset_id"])
            if len(data)!=a["bytes"] or sha256(data)!=a["sha256"]:
                raise RuntimeError("チェックポイント破損: "+chunk_id)
        return True

    def pending(self, ids):
        # 完了フラグだけを信用しない。照合できない場合は停止する。
        return [i for i in ids if not self.verify(i)]

    def save(self, chunk_id, step_id, artifacts, *, units=0, releases=None, progress=None):
        """artifacts: {相対パス: bytes}。releases: {ファイル名: (tag, bytes)}。
        同一chunkを再実行した場合は既存データを検証し、変更を拒否する。
        """
        safe_id(chunk_id); safe_id(step_id)
        if not isinstance(units,int) or units<0:
            raise ValueError("units must be nonnegative")
        releases=releases or {}
        if chunk_id in self.manifest["chunks"]:
            self.verify(chunk_id)
            old=self.manifest["chunks"][chunk_id]
            expected=sorted([sha256(v) for v in artifacts.values()]+[sha256(v[1]) for v in releases.values()])
            if old["step_id"]!=step_id or old["units"]!=units or sorted(a["sha256"] for a in old["artifacts"])!=expected:
                raise RuntimeError("不変チャンクへの変更は禁止")
            return self.head
        if not artifacts and not releases:
            raise ValueError("保存成果物なし")
        files={}; refs=[]
        for name,data in artifacts.items():
            # chunk単位の名前空間を持ち、過去の成果物を上書きしない。
            path=self.root+"/checkpoints/"+chunk_id+"/"+safe_path(name)
            files[path]=data
            refs.append({"kind":"git","path":path,"sha256":sha256(data),"bytes":len(data)})
        for name,(tag,data) in releases.items():
            refs.append(self.storage.upload_asset(tag,name,data))
        updated=deepcopy(self.manifest)
        updated["chunks"][chunk_id]={"step_id":step_id,"units":units,"artifacts":refs,"saved_at":utc_now()}
        if progress:
            self._apply_progress(updated,step_id,progress)
        updated["updated_at"]=utc_now()
        updated["metrics"]["github_api"]=self.storage.limiter.snapshot()
        files[self.path]=json_bytes(updated)
        commit=self.storage.commit_batch(files,expected_head=self.head,message=f"Checkpoint {self.manifest['run_id']} {chunk_id}")
        self.head,self.manifest=commit,updated
        return commit

    @staticmethod
    def _apply_progress(manifest,step_id,progress):
        allowed={"status","target","message","counts","links","resume_from","missing","errors"}
        if set(progress)-allowed:
            raise ValueError("unknown progress fields")
        status=progress.get("status")
        if status not in {None,"not_started","running","audit_wait","completed","error","paused","rejected"}:
            raise ValueError("unknown status")
        manifest["steps"].setdefault(step_id,{}).update(progress)

    def publish_progress(self, step_id, progress, *, categories=None, metrics=None):
        """保存済み結果以外は完了数に含めない。監査待ち・エラーなどの状態を公開する。"""
        updated=deepcopy(self.manifest)
        self._apply_progress(updated,safe_id(step_id),progress)
        if categories is not None:
            updated["categories"]=categories
        if metrics is not None:
            updated["metrics"].update(metrics)
        updated["metrics"]["github_api"]=self.storage.limiter.snapshot()
        updated["updated_at"]=utc_now()
        commit=self.storage.commit_batch({self.path:json_bytes(updated)},expected_head=self.head,
                                        message=f"Progress {updated['run_id']} {step_id}")
        self.head,self.manifest=commit,updated
        return commit

