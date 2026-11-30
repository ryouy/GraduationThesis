"""run manifestを唯一の進捗根拠とし、追記型チャンクと同時に保存する。"""
from copy import deepcopy
import hashlib
from .validation import safe_id, safe_path, sha256, json_bytes
from .logging_utils import utc_now
from .dashboard import progress_files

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
            if a["kind"]=="git" and hasattr(self.storage,"verify_git"):
                ok=self.storage.verify_git(a,self.head)
            elif a["kind"]=="release" and hasattr(self.storage,"verify_release"):
                ok=self.storage.verify_release(a)
            else:
                data=self.storage.read_bytes(a["path"],ref=self.head) if a["kind"]=="git" else self.storage.download_asset(a["asset_id"])
                ok=data is not None and len(data)==a["bytes"] and sha256(data)==a["sha256"]
            if not ok:
                raise RuntimeError("チェックポイント破損: "+chunk_id)
        return True

    def pending(self, ids):
        # 完了フラグだけを信用しない。照合できない場合は停止する。
        return [i for i in ids if not self.verify(i)]

    def save(self, chunk_id, step_id, artifacts, *, units=0, releases=None, progress=None):
        """artifacts: {相対パス: bytes}。releases: {ファイル名: (tag, bytes)}。
        同一chunkを再実行した場合は既存データを検証し、変更を拒否する。
        """
        return self.save_batch([{"chunk_id":chunk_id,"step_id":step_id,"artifacts":artifacts,
                                 "units":units,"releases":releases or {},"progress":progress}])

    def save_batch(self, chunks):
        """複数の論理チャンクを一つのGit commitにまとめる。全て保存済みになるか、全て未確定のまま。"""
        updated=deepcopy(self.manifest)
        files={}
        seen=set()
        for chunk in chunks:
            chunk_id=safe_id(chunk["chunk_id"])
            step_id=safe_id(chunk["step_id"])
            units=chunk.get("units",0)
            artifacts=chunk.get("artifacts",{})
            releases=chunk.get("releases",{})
            if chunk_id in seen or not isinstance(units,int) or units<0:
                raise ValueError("重複chunk IDまたは不正units")
            seen.add(chunk_id)
            if chunk_id in self.manifest["chunks"]:
                self.verify(chunk_id)
                old=self.manifest["chunks"][chunk_id]
                expected=sorted([sha256(v) for v in artifacts.values()]+[sha256(v[1]) for v in releases.values()])
                if old["step_id"]!=step_id or old["units"]!=units or sorted(a["sha256"] for a in old["artifacts"])!=expected:
                    raise RuntimeError("不変チャンクへの変更は禁止")
                continue
            if not artifacts and not releases:
                raise ValueError("保存成果物なし")
            refs=[]
            for name,data in artifacts.items():
                path=self.root+"/checkpoints/"+chunk_id+"/"+safe_path(name)
                files[path]=data
                blob=hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
                refs.append({"kind":"git","path":path,"sha256":sha256(data),"git_blob_sha":blob,"bytes":len(data)})
            for name,(tag,data) in releases.items():
                refs.append(self.storage.upload_asset(tag,name,data))
            updated["chunks"][chunk_id]={"step_id":step_id,"units":units,"artifacts":refs,"saved_at":utc_now()}
            if chunk.get("progress"):
                self._apply_progress(updated,step_id,chunk["progress"])
        if updated==self.manifest:
            return self.head
        updated["updated_at"]=utc_now()
        updated["metrics"]["github_api"]=self.storage.limiter.snapshot()
        files[self.path]=json_bytes(updated)
        files.update(progress_files(self.storage,self.head,updated))
        commit=self.storage.commit_batch(files,expected_head=self.head,message=f"Checkpoint {self.manifest['run_id']} ({len(seen)} chunks)")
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
        files={self.path:json_bytes(updated)}
        files.update(progress_files(self.storage,self.head,updated))
        commit=self.storage.commit_batch(files,expected_head=self.head,
                                        message=f"Progress {updated['run_id']} {step_id}")
        self.head,self.manifest=commit,updated
        return commit

