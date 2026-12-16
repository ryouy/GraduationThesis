"""03+04 integration regression: synthetic features, real 03/04 serialization."""
import json
import hashlib
from types import SimpleNamespace
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
from main_experiment import phase03_v0100 as gpu, phase03_demo as demo, phase04_v0100 as cpu
from main_experiment import phase04_integrated as p
from main_experiment.common.validation import select_config_profile, sha256, json_bytes, ROOT, validate_notebook
from main_experiment.common.github_storage import HeadConflict

CODE="c"*40
ENV=dict(model=gpu.MODEL,model_revision=gpu.REV,tokenizer_revision=gpu.REV)

def synthetic(rows):
    a=np.stack([np.random.default_rng(int(sha256(r["id"].encode())[:16],16)).normal(size=(24,896)).astype(np.float32) for r in rows])
    a[np.array([r["label"]=="X" for r in rows]),:,:80]+=5
    tokens=[dict(input_ids=[1,2],last_index=1,last_token_id=2,text_sha256=sha256(r["text"].encode())) for r in rows]
    return a,tokens

class MockRemote:
    """In-memory Git/Release snapshots; no network or actual formal run writes."""
    buffered=True
    def __init__(self):
        self.ref="0"*40;self.versions={self.ref:{}};self.assets={}
        self.limiter=SimpleNamespace(snapshot=lambda:{})
    def head(self): return self.ref
    def read_bytes(self,path,*,ref=None,missing_ok=False):
        v=self.versions[ref or self.ref].get(path)
        if v is None and not missing_ok: raise FileNotFoundError(path)
        return v
    def commit_batch(self,files,*,expected_head,message):
        if self.ref!=expected_head: raise HeadConflict("stale")
        current=dict(self.versions[self.ref],**files)
        self.ref=hashlib.sha1(json_bytes([self.ref,sorted((k,sha256(v)) for k,v in files.items())])).hexdigest()
        self.versions[self.ref]=current
        return self.ref
    def upload_asset(self,tag,name,data):
        aid=len(self.assets)+1;self.assets[aid]=data
        return dict(kind="release",tag=tag,name=sha256(data)+"-"+name,asset_id=aid,bytes=len(data),sha256=sha256(data))
    def download_asset(self,aid): return self.assets[aid]
    def statistics(self): return {}

class TestIntegrated(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.path=Path(cls.tmp.name)
        cls.fixture=cls.path/"fixture"
        subprocess.check_call([sys.executable,str(ROOT/"tools/make_03_demo_fixture.py"),"--repo",str(ROOT.parent),
                               "--output",str(cls.fixture),"--offline-test-token-count"])
    @classmethod
    def tearDownClass(cls): cls.tmp.cleanup()
    def setUp(self):
        select_config_profile("v0100")
        self.db=self.path/(self._testMethodName+".sqlite")
        self.storage=demo.DemoStorage(self.fixture,self.db)
        self.count=0;self.events=[]
    def tearDown(self):
        self.storage.close()
        select_config_profile("legacy")
    def factory(self):
        def extract(rows):
            self.count+=len(rows)
            return synthetic(rows)
        return ENV,extract,MemoryError,lambda:None
    def go(self,stage,action="03+04",**kw):
        return p.run_stage(self.storage,stage,action,CODE,is_demo=True,variant="synthetic",
                           emit=lambda phase,d:self.events.append((phase,d)),**kw)
    def reopen(self):
        self.storage.close()
        self.storage=demo.DemoStorage(self.fixture,self.db)
    def test_combined_320_and_fixed_confirmation_resume(self):
        with patch.object(cpu,"fit_layer",wraps=cpu.fit_layer) as fit:
            explore=self.go("explore",gpu_factory=self.factory)
            self.assertEqual(fit.call_count,48)
        self.assertEqual(self.count,192)
        self.assertEqual(len(explore["results"]),2)
        self.assertTrue(all(x["probe_pass"] for x in explore["results"]))
        self.reopen()
        with patch.object(cpu,"fit_layer",side_effect=AssertionError("duplicate fit")),patch.object(cpu,"permutation",side_effect=AssertionError("duplicate evaluate")):
            again=self.go("explore","resume",gpu_factory=lambda:self.fail("duplicate GPU load"))
            only=self.go("explore","04 only")
        self.assertEqual(again["results"],explore["results"])
        self.assertEqual(only["results"],explore["results"])
        self.assertEqual(self.count,192)
        with patch.object(cpu,"fit_layer",side_effect=AssertionError("confirm refit")):
            confirm=self.go("confirm",gpu_factory=self.factory)
        self.assertEqual(self.count,320)
        self.assertEqual(len(confirm["pairs"]),2)
        self.assertEqual(explore["mode"],"test")
        self.assertNotEqual(explore["GPU_RUN"],explore["CPU_RUN"])
        self.assertNotEqual(explore["CPU_RUN"],confirm["CPU_RUN"])
        src=cpu.snapshot(self.storage,explore["CPU_RUN"],explore["CPU_COMMIT"])
        dst=cpu.snapshot(self.storage,confirm["CPU_RUN"],confirm["CPU_COMMIT"])
        freeze=json.loads(cpu.read(dst,"probe-demo-confirmation-freeze"))
        self.assertTrue(freeze["synthetic_test_only"])
        for r in confirm["results"]:
            pid=r["pair_id"]
            old=cpu.unpack(cpu.read(src,"probe-explore-"+pid,"probe.npz"))
            new=cpu.unpack(cpu.read(dst,"probe-confirm-"+pid,"probe.npz"))
            for k in cpu.PARAM_KEYS: np.testing.assert_array_equal(old[k],new[k])
            self.assertFalse(r["formal_adopted"])
            self.assertEqual(r["frozen_probe_sha256"],next(e["probe_artifacts_sha256"] for e in freeze["pairs"] if e["pair_id"]==pid))
            self.assertFalse(set(old["eval_ids"])&set(new["eval_ids"]))
            self.assertEqual(len(new["eval_ids"]),64)
            for i,metric in enumerate(r["layers"]):
                self.assertAlmostEqual(metric["mu"],new["scores"][i].mean())
                self.assertAlmostEqual(metric["sigma"],new["scores"][i].std(ddof=0))
                self.assertEqual(metric["permutations"],9999)
        self.reopen()
        with patch.object(cpu,"fit_layer",side_effect=AssertionError("duplicate fit")),patch.object(cpu,"permutation",side_effect=AssertionError("duplicate evaluate")):
            result=self.go("confirm","04 only")
        self.assertEqual(result["results"],confirm["results"])
        self.assertEqual(self.count,320)
        print("integrated rows=320 probes=48 confirmation evaluations=48; resumed without recomputation")
    def test_03_only_then_04_only_and_no_missing_write(self):
        initial=self.storage.head()
        with self.assertRaisesRegex(RuntimeError,"保存済み03"):
            self.go("explore","04 only")
        self.assertEqual(self.storage.head(),initial)
        result=self.go("explore","03 only",gpu_factory=self.factory)
        self.assertNotIn("CPU_RUN",result)
        self.assertEqual(self.count,192)
        self.reopen()
        with patch.object(cpu,"fit_layer",wraps=cpu.fit_layer) as fit:
            result04=self.go("explore","04 only",gpu_run=result["GPU_RUN"],gpu_commit=result["GPU_COMMIT"])
            self.assertEqual(fit.call_count,48)
        self.assertEqual(result04["GPU_RUN"],result["GPU_RUN"])
        self.assertEqual(self.count,192)
    def test_partial_cpu_saved_and_reopen_old_writer(self):
        result=self.go("explore","03 only",gpu_factory=self.factory)
        original=cpu.fit_layer; count=0
        def interrupt(a,y):
            nonlocal count
            count+=1
            if count==25: raise KeyboardInterrupt
            return original(a,y)
        with patch.object(cpu,"fit_layer",side_effect=interrupt):
            with self.assertRaises(KeyboardInterrupt):
                self.go("explore","04 only")
        self.assertTrue(any(phase=="04" and event["status"]=="stopped" and event["saved"]==24 for phase,event in self.events))
        stale=self.storage.head()
        self.reopen()
        with patch.object(cpu,"fit_layer",wraps=cpu.fit_layer) as fit:
            result=self.go("explore","resume",gpu_factory=lambda:self.fail("duplicate GPU load"))
            self.assertEqual(fit.call_count,24)
        self.assertEqual(len(result["results"]),2)
        with self.assertRaises(HeadConflict):
            self.storage.commit_batch({},expected_head=stale,message="stale writer")
    def test_demo_gate_and_corruption(self):
        result=self.go("explore","03 only",gpu_factory=self.factory)
        with self.assertRaises(ValueError):
            p.run_stage(self.storage,"explore","04 only",CODE,is_demo=False)
        snap=cpu.snapshot(self.storage,result["GPU_RUN"],result["GPU_COMMIT"])
        key=next(k for k in snap.manifest["chunks"] if k.startswith("probe-hidden-train"))
        aid=next(a["asset_id"] for a in snap.manifest["chunks"][key]["artifacts"] if a["kind"]=="release")
        with self.storage.db: self.storage.db.execute("UPDATE assets SET data=? WHERE id=?",(b"corrupt",aid))
        with self.assertRaises(ValueError):
            self.go("explore","04 only")
    def test_formal_freeze_rejects_provisional(self):
        from types import SimpleNamespace
        fake=SimpleNamespace(manifest={"mode":"main"})
        for provisional in (True,None):
            freeze=dict(protocol="0.100",complete=True,provisional=provisional,pairs=[{"pair_id":"p"}])
            freeze["pairs_sha256"]=sha256(json_bytes(freeze["pairs"]))
            with patch.object(cpu,"snapshot",return_value=fake),patch.object(cpu,"read",return_value=json_bytes(freeze)):
                with self.assertRaisesRegex(ValueError,"formal 05 freeze"):
                    cpu.load_frozen(None,{"source_run":"r","source_commit":"c"},{"p":{}})
    def test_demo_failed_explore_never_formally_confirmed(self):
        self.go("explore","03 only",gpu_factory=self.factory)
        original=cpu.evaluate
        def fail(a,rows,params,split,emit=lambda n:None):
            d,s=original(a,rows,params,split,emit)
            if split=="explore": d.update(auc=.5,p_uncorrected=1.,threshold_pass=False)
            return d,s
        with patch.object(cpu,"evaluate",side_effect=fail):
            self.go("explore","04 only")
        with patch.object(cpu,"fit_layer",side_effect=AssertionError("refit")):
            confirm=self.go("confirm",gpu_factory=self.factory)
        self.assertEqual(confirm["results"],[])
        self.assertEqual(len(confirm["excluded_explore_failed"]),2)
    def test_production_path_with_mock_remote(self):
        root="main_experiment/runs/"+p.FORMAL_RUN
        remote=MockRemote()
        def source(stage,explore=None,provisional=False):
            oldroot=self.fixture/stage/"main_experiment/runs"/demo.RUN
            m=json.loads((oldroot/"manifest.json").read_bytes())
            m.update(run_id=p.FORMAL_RUN,mode="main",synthetic_test_only=False)
            files={}
            def replace(rec,raw):
                rec.update(bytes=len(raw),sha256=sha256(raw),git_blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
                files[rec["path"]]=raw
            for key,chunk in m["chunks"].items():
                for rec in chunk["artifacts"]:
                    path=rec["path"]
                    raw=(self.fixture/stage/path).read_bytes()
                    rec["path"]=path.replace(demo.RUN,p.FORMAL_RUN)
                    replace(rec,raw)
            if stage=="confirm":
                for key in m["chunks"]:
                    if not key.startswith("demo-frozen-probe-"): continue
                    pid=key.removeprefix("demo-frozen-probe-")
                    ready=next(x for x in explore["pairs"] if x["pair_id"]==pid)
                    ref=dict(probe_run=explore["CPU_RUN"],probe_commit=explore["CPU_COMMIT"],
                             probe_key=ready["probe_key"],probe_artifacts_sha256=ready["probe_artifacts_sha256"])
                    replace(m["chunks"][key]["artifacts"][0],json_bytes(ref))
                rec=m["chunks"]["phase2-confirmation-freeze"]["artifacts"][0]
                freeze=json.loads(files[rec["path"]])
                freeze.update(synthetic_test_only=False,provisional=provisional)
                for e in freeze["pairs"]:
                    for name in ("probe_chunk","cue_chunk"):
                        e[name+"_sha256"]=sha256(json_bytes(m["chunks"][e[name]]["artifacts"]))
                freeze["pairs_sha256"]=sha256(json_bytes(freeze["pairs"]))
                replace(rec,json_bytes(freeze))
            files[root+"/manifest.json"]=json_bytes(m)
            remote.commit_batch(files,expected_head=remote.head(),message="mock test input only")
        source("explore")
        result=p.run_stage(remote,"explore","03+04",CODE,is_demo=False,gpu_factory=self.factory)
        self.assertEqual(result["source_run"],p.FORMAL_RUN)
        self.assertTrue(result["CPU_RUN"].startswith("v0100-cpu04-"))
        self.assertEqual(len(result["results"]),2)
        source("confirm",result,provisional=True)
        before=remote.head()
        with self.assertRaisesRegex(ValueError,"正式05凍結"):
            p.run_stage(remote,"confirm","03+04",CODE,is_demo=False,gpu_factory=self.factory)
        self.assertEqual(before,remote.head())
        source("confirm",result,provisional=False)
        with patch.object(cpu,"fit_layer",side_effect=AssertionError("refit")):
            result2=p.run_stage(remote,"confirm","03+04",CODE,is_demo=False,gpu_factory=self.factory)
        self.assertEqual(len(result2["results"]),2)
        self.assertTrue(all(not r["formal_adopted"] for r in result2["results"]))
        with patch.object(cpu,"fit_layer",side_effect=AssertionError("refit")):
            result3=p.run_stage(remote,"confirm","resume",CODE,is_demo=False,gpu_factory=lambda:self.fail("duplicate GPU"))
        self.assertEqual(result2["results"],result3["results"])
        self.assertEqual(self.count,320)

    def test_notebooks(self):
        for name in ("03_04_probe_integrated_v0100.ipynb","03_04_probe_integrated_v0100_production.ipynb"):
            path=ROOT/"notebooks/phase_02_training"/name
            if not path.exists():
                # The fixed execution commit precedes the notebook pin commit.
                continue
            nb=json.loads(path.read_text())
            self.assertEqual(validate_notebook(nb),[])
            for c in nb["cells"]:
                if c["cell_type"]=="code": compile("".join(c["source"]),name,"exec")
if __name__=="__main__": unittest.main()
