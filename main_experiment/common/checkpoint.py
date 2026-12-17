"""run manifestを唯一の進捗根拠とし、追記型チャンクと同時に保存する。"""
from copy import deepcopy
import hashlib
from .validation import safe_id, safe_path, sha256, json_bytes
from .logging_utils import utc_now
from .dashboard import progress_files
from .github_storage import HeadConflict

class Checkpoint:
    def __init__(self, storage, run_id, *, code_commit, config_sha256, mode="test"):
        self.storage=storage
        self.root="main_experiment/runs/"+safe_id(run_id)
        self.path=self.root+"/manifest.json"
        self.head=storage.head()
        self.manifest={"schema":1,"run_id":run_id,"mode":mode,"code_commit":code_commit,
                       "config_sha256":config_sha256,"created_at":utc_now(),"updated_at":None,
                       "chunks":{},"steps":{},"categories":{},"metrics":{}}
        if run_id.startswith("v0100-"):
            from .validation import config
            if config("experiment")["protocol"]!="0.100":
                raise RuntimeError("v0.100 config required")
            self.manifest.update(protocol="0.100",contract_version="phase1-v0.1")
        raw=storage.read_bytes(self.path,ref=self.head,missing_ok=True)
        if raw is not None:
            import json
            previous=json.loads(raw)
            for k in ("schema","run_id","mode","code_commit","config_sha256"):
                if previous.get(k)!=self.manifest[k]:
                    raise RuntimeError("run identity mismatch: "+k)
            if run_id.startswith("v0100-") and (previous.get("protocol"),previous.get("contract_version"))!=("0.100","phase1-v0.1"):
                raise RuntimeError("new run contract mismatch")
            self.manifest=previous

    def _commit_with_rebase(self, files, updated, message):
        if getattr(self.storage,"buffered",False):
            # SQLiteに原データとmanifestを同じtransactionで永続化。
            # 公開用README等はremote同期時に最新HEADから作る。
            return self.storage.commit_batch(files,expected_head=self.head,message=message)
        # 同一runのファイルが一切変わっていない場合だけHEADに追従。
        # API intent保存の途中でも同じイベントを保持し、OpenAIへ再送しない。
        for attempt in range(4):
            combined={**files,**progress_files(self.storage,self.head,updated)}
            try:
                return self.storage.commit_batch(combined,expected_head=self.head,message=message)
            except HeadConflict:
                if attempt==3:
                    raise
                latest=self.storage.head()
                if latest==self.head:
                    raise
                if not hasattr(self.storage,"tree_blobs"):
                    raise RuntimeError("競合の安全性を確認できない。停止")
                old=self.storage.tree_blobs(self.head)
                new=self.storage.tree_blobs(latest)
                if old is None or new is None:
                    raise RuntimeError("競合時のGit tree照合が不完全。停止")
                prefix=self.root+"/"
                if {k:v for k,v in old.items() if k.startswith(prefix)} != {k:v for k,v in new.items() if k.startswith(prefix)}:
                    raise RuntimeError("同一runの成果物が外部更新されたため停止。別writerを終了しmanifestを照合してください")
                self.head=latest
        raise AssertionError("unreachable")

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
                data=self.storage.read_bytes(a["path"],ref=self.head) if a["kind"]=="git" else (self.storage.download_artifact(a) if hasattr(self.storage,"download_artifact") else self.storage.download_asset(a["asset_id"]))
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

    def save_batch(self, chunks, *, api_job=None, api_budget_usd=None, transport_event=None):
        """複数の論理チャンクを一つのGit commitにまとめる。全て保存済みになるか、全て未確定のまま。"""
        updated=deepcopy(self.manifest)
        files={}
        seen=set()
        # Bundle multiple release artifacts into one immutable ZIP per tag.
        # Existing single-asset checkpoint entries remain fully readable.
        import io, zipfile
        release_groups={}
        for chunk in chunks:
            if chunk["chunk_id"] in self.manifest["chunks"]:
                continue
            for name,(tag,data) in chunk.get("releases",{}).items():
                member=safe_id(chunk["chunk_id"])+"/"+safe_path(name)
                release_groups.setdefault(tag,[]).append((member,data))
        archives={}
        for tag,items in release_groups.items():
            if len(items)<2:
                continue
            if len({member for member,_ in items})!=len(items):
                raise ValueError("archive member ID collision")
            stream=io.BytesIO()
            with zipfile.ZipFile(stream,"w",compression=zipfile.ZIP_STORED) as z:
                for member,data in sorted(items):
                    z.writestr(member,data)
            raw_archive=stream.getvalue()
            if len(raw_archive)>950_000_000:
                raise ValueError("archive exceeds maximum size")
            archives[tag]=self.storage.upload_asset(tag,"checkpoint-batch.zip",raw_archive)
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
                if tag in archives:
                    archive=archives[tag]
                    member=chunk_id+"/"+safe_path(name)
                    refs.append({**archive, "member":member,
                                 "archive_sha256":archive["sha256"],
                                 "archive_bytes":archive["bytes"],
                                 "sha256":sha256(data), "bytes":len(data)})
                else:
                    refs.append(self.storage.upload_asset(tag,name,data))
            updated["chunks"][chunk_id]={"step_id":step_id,"units":units,"artifacts":refs,"saved_at":utc_now()}
            if chunk.get("progress"):
                self._apply_progress(updated,step_id,chunk["progress"])
        if api_job is not None:
            from .batch_api_client import usage_summary
            previous=updated.get("api_budget_usd")
            if previous is not None and previous!=api_budget_usd:
                raise RuntimeError("API予算が不一致")
            updated["api_budget_usd"]=api_budget_usd
            updated.setdefault("api_jobs",{})[api_job["job_id"]]=api_job
            usage=usage_summary(updated["api_jobs"])
            updated["metrics"]["api_usage_by_mode"]=usage
            updated["metrics"]["api_tokens"]=sum(v["input_tokens"]+v["output_tokens"] for v in usage.values())
            updated["metrics"]["api_usd"]=sum(v["estimated_usd"] for v in usage.values())
            updated["metrics"]["api_reserved_usd"]=sum(v["reserved_usd"] for v in usage.values())
            updated["metrics"]["api_budget_usd"]=api_budget_usd
        if transport_event is not None:
            if transport_event["from_code"]!=updated["code_commit"] or transport_event["sequence"]!=len(updated.get("transport_history",[]))+1:
                raise RuntimeError("transport migration sequence mismatch")
            updated.setdefault("transport_history",[]).append(transport_event)
            updated.setdefault("transport_policy",{})[transport_event["step"]]=transport_event["to_mode"]
            updated["code_commit"]=transport_event["to_code"]
        if updated==self.manifest:
            return self.head
        updated["updated_at"]=utc_now()
        updated["metrics"]["github_api"]=self.storage.limiter.snapshot()
        if getattr(self.storage,"buffered",False):
            updated["metrics"]["local_storage"]=self.storage.statistics()
        files[self.path]=json_bytes(updated)
        commit=self._commit_with_rebase(files,updated,f"Checkpoint {self.manifest['run_id']} ({len(seen)} chunks)")
        self.head,self.manifest=commit,updated
        return commit

    def record_api_job(self,job,artifacts,*,budget_usd):
        """送信前のintent、Batch ID、状態、usage、原結果を一括保存（研究件数は0）。"""
        jid=safe_id(job["job_id"])
        event=job["event"]
        old=self.manifest.get("api_jobs",{}).get(jid,{})
        if event!=old.get("event",0)+1:
            raise RuntimeError("APIイベント順序の不一致")
        chunk_id=f"api-{jid}-{event:04d}"
        data={**artifacts,"job.json":json_bytes(job)}
        return self.save_batch([{"chunk_id":chunk_id,"step_id":job["step_id"],"units":0,
                                 "artifacts":data}],api_job=job,api_budget_usd=budget_usd)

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
        if getattr(self.storage,"buffered",False):
            updated["metrics"]["local_storage"]=self.storage.statistics()
        updated["updated_at"]=utc_now()
        files={self.path:json_bytes(updated)}
        commit=self._commit_with_rebase(files,updated,f"Progress {updated['run_id']} {step_id}")
        self.head,self.manifest=commit,updated
        return commit

