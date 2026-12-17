"""Offline regression: batched release archive remains immutable and resumable."""
import io
import json
import unittest
import zipfile
from unittest.mock import patch
from main_experiment.common.validation import select_config_profile, sha256

select_config_profile("v0100")
from main_experiment.common.checkpoint import Checkpoint
from main_experiment.common.github_storage import GitHubStorage

class MemoryStorage:
    def __init__(self):
        self.commit = "a" * 40
        self.files = {}
        self.assets = {}
        self.uploads = 0
        self.limiter = type("Limiter", (), {"snapshot": lambda self: {}})()
    def head(self):
        return self.commit
    def read_bytes(self, path, *, ref=None, missing_ok=False):
        value = self.files.get(path)
        if value is None and not missing_ok:
            raise FileNotFoundError(path)
        return value
    def upload_asset(self, tag, name, data):
        self.uploads += 1
        asset_id = self.uploads
        self.assets[asset_id] = data
        return {"kind":"release","tag":tag,"asset_id":asset_id,"name":name,
                "sha256":sha256(data),"bytes":len(data)}
    def download_artifact(self, artifact):
        original = self.assets[artifact["asset_id"]]
        if "member" in artifact:
            assert sha256(original) == artifact["archive_sha256"]
            assert len(original) == artifact["archive_bytes"]
            with zipfile.ZipFile(io.BytesIO(original)) as archive:
                original = archive.read(artifact["member"])
        assert len(original) == artifact["bytes"]
        assert sha256(original) == artifact["sha256"]
        return original
    def verify_release(self, artifact):
        self.download_artifact(artifact)
        return True
    def commit_batch(self, files, *, expected_head, message):
        assert self.commit == expected_head
        self.files.update(files)
        self.commit = format(int(self.commit,16)+1, "040x")
        return self.commit
    def verify_git(self, artifact, ref):
        return sha256(self.files[artifact["path"]]) == artifact["sha256"]

class ArchiveTests(unittest.TestCase):
    def test_many_chunks_one_upload(self):
        storage = MemoryStorage()
        with patch("main_experiment.common.checkpoint.progress_files",return_value={}):
            cp = Checkpoint(storage,"v0100-test-archive",code_commit="c"*40,
                            config_sha256="d"*64,mode="test")
            chunks = [
                {"chunk_id":f"chunk-{i:02d}", "step_id":"03_probe_hidden_states",
                 "artifacts":{"data.json":json.dumps({"index":i}).encode()},
                 "releases":{"hidden.npz":("group-tag",bytes([i])*1000)}, "units":1}
                for i in range(5)]
            cp.save_batch(chunks)
        self.assertEqual(storage.uploads,1)
        self.assertEqual(len(cp.manifest["chunks"]),5)
        assets = [v["artifacts"][-1] for v in cp.manifest["chunks"].values()]
        self.assertEqual(len({a["asset_id"] for a in assets}),1)
        self.assertEqual(len({a["member"] for a in assets}),5)
        for i,a in enumerate(assets):
            self.assertEqual(storage.download_artifact(a),bytes([i])*1000)
        for i in range(5):
            self.assertTrue(cp.verify(f"chunk-{i:02d}"))
        with patch("main_experiment.common.checkpoint.progress_files",return_value={}):
            again=Checkpoint(storage,"v0100-test-archive",code_commit="c"*40,
                             config_sha256="d"*64,mode="test")
            again.save_batch(chunks)
        self.assertEqual(storage.uploads,1)

    def test_stage_readers_resolve_zip_member_and_legacy(self):
        from types import SimpleNamespace
        from main_experiment.phase03_v0100 import artifact as read03
        from main_experiment.phase04_v0100 import read as read04
        storage=MemoryStorage()
        data=b'{"message":"checked"}'
        archive=io.BytesIO()
        with zipfile.ZipFile(archive,"w",compression=zipfile.ZIP_STORED) as z:
            z.writestr("sample-01/hidden.npz",data)
            z.writestr("sample-01/probe.npz",data)
        raw=archive.getvalue()
        storage.assets[11]=raw
        for name in ("hidden.npz","probe.npz"):
            rec={"kind":"release","tag":"t","asset_id":11,
                 "name":"SHA-checkpoint-batch.zip",
                 "member":"sample-01/"+name,
                 "archive_sha256":sha256(raw),"archive_bytes":len(raw),
                 "sha256":sha256(data),"bytes":len(data)}
            obj=SimpleNamespace(storage=storage,head="a"*40,
                                manifest={"chunks":{"sample-01":{"artifacts":[rec]}}})
            if name=="hidden.npz":
                self.assertEqual(read03(storage,obj.manifest,"sample-01",obj.head,name),data)
            else:
                self.assertEqual(read04(obj,"sample-01",name),data)
            legacy={**rec,"name":"SHA-"+name}
            for field in ("member","archive_sha256","archive_bytes"):
                legacy.pop(field)
            storage.assets[12]=data
            legacy["asset_id"]=12
            obj.manifest["chunks"]["sample-01"]["artifacts"]=[legacy]
            if name=="hidden.npz":
                self.assertEqual(read03(storage,obj.manifest,"sample-01",obj.head,name),data)
            else:
                self.assertEqual(read04(obj,"sample-01",name),data)

    def test_git_storage_archive_reader(self):
        storage = GitHubStorage.__new__(GitHubStorage)
        raw1=b"first"; raw2=b"second"
        output=io.BytesIO()
        with zipfile.ZipFile(output,"w",compression=zipfile.ZIP_STORED) as z:
            z.writestr("x/a",raw1)
            z.writestr("y/b",raw2)
        raw=output.getvalue()
        storage.download_asset=lambda asset_id:raw
        a={"kind":"release","asset_id":1,"member":"y/b",
           "archive_sha256":sha256(raw),"archive_bytes":len(raw),
           "sha256":sha256(raw2),"bytes":len(raw2)}
        self.assertEqual(storage.download_artifact(a),raw2)
        with self.assertRaises(RuntimeError):
            storage.download_artifact({**a,"sha256":"0"*64})
        legacy={"kind":"release","asset_id":1,"sha256":sha256(raw),"bytes":len(raw)}
        self.assertEqual(storage.download_artifact(legacy),raw)

if __name__ == "__main__":
    unittest.main()
