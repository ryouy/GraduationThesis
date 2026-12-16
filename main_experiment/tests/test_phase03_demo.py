"""No GPU/API/network: exercise real 02 serialization and 03/04 checkpoint reads."""
import collections
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
import numpy as np
from main_experiment.common.validation import select_config_profile, config_digest, sha256, json_bytes
from main_experiment import phase03_v0100 as p, phase03_demo as demo, phase04_v0100 as p04

ROOT=pathlib.Path(__file__).resolve().parents[2]
CODE="b"*40
ENV=dict(model_revision=p.REV,tokenizer_revision=p.REV,model=p.MODEL,synthetic_test_only=True)

def synthetic(rows):
    arrays=[np.random.default_rng(int(sha256(r["id"].encode())[:16],16)).normal(size=(24,896)).astype(np.float32) for r in rows]
    return np.stack(arrays),[dict(input_ids=[1,2],last_index=1,last_token_id=2,text_sha256=sha256(r["text"].encode())) for r in rows]

class TestDemo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        select_config_profile("v0100")
        cls.tmp=tempfile.TemporaryDirectory()
        cls.root=pathlib.Path(cls.tmp.name)
        cls.fixture=cls.root/"fixture"
        subprocess.check_call([sys.executable,str(ROOT/"main_experiment/tools/make_03_demo_fixture.py"),"--repo",str(ROOT),"--output",str(cls.fixture),"--offline-test-token-count"])
    @classmethod
    def tearDownClass(cls): cls.tmp.cleanup()
    def setUp(self):
        select_config_profile("v0100")
        self.db=self.root/(self._testMethodName+".sqlite")
        self.st=demo.DemoStorage(self.fixture,self.db)
    def tearDown(self):
        self.st.close()
        select_config_profile("legacy")
    def prep(self,stage):
        return demo.prepare(self.st,stage,CODE,config_digest(),variant="synthetic")
    def test_all_320_resume_and04(self):
        count=collections.Counter()
        for stage in ("explore","confirm"):
            cp,groups,source=self.prep(stage)
            for pid,split,rows in groups: count[split]+=len(rows)
            if stage=="explore":
                calls=[]
                def interrupted(rows):
                    calls.append(len(rows))
                    if len(calls)>1: raise KeyboardInterrupt
                    return synthetic(rows)
                with self.assertRaises(KeyboardInterrupt):
                    p.run(cp,groups,source,ENV,interrupted,lambda d:None,batch_size=64)
                saved=sum(c["units"] for c in cp.manifest["chunks"].values())
                self.assertEqual(saved,64)
                self.st.close()
                self.st=demo.DemoStorage(self.fixture,self.db)
                cp,groups,source=self.prep(stage)
            calls=[]
            def extract(rows):
                calls.append(len(rows))
                if len(rows)>8: raise MemoryError("simulated OOM")
                return synthetic(rows)
            events=[]
            p.run(cp,groups,source,ENV,extract,events.append,batch_size=32)
            self.assertIn(8,calls)
            self.assertTrue(any("OOM" in e["status"] for e in events))
            self.assertEqual(events[-1]["saved"],sum(len(r) for _,_,r in groups))
            cp2,groups2,source2=self.prep(stage)
            p.run(cp2,groups2,source2,ENV,lambda _:self.fail("duplicate work"),lambda d:None)
            inputs,src=p04.load_inputs(self.st,cp.manifest["run_id"],cp.head,stage,p)
            self.assertEqual(len(inputs),2)
            self.assertEqual(src,source)
            for pid,split,rows in groups:
                actual=inputs[pid][split][1]
                expected,_=synthetic(rows)
                np.testing.assert_array_equal(actual,expected)
            print(stage,"rows",events[-1]["saved"],"artifact bytes",demo.payload_size(cp))
        self.assertEqual(count,{"train":128,"explore":64,"confirm":128})
    def test_confirm_requires_freeze(self):
        ref=self.st.sources["explore"][0]
        with self.assertRaises((KeyError,ValueError,RuntimeError)):
            p.load_source(self.st,demo.RUN,ref,"confirm",verify_csv=True)
    def test_csv_missing_corrupt_and_mismatch(self):
        path="main_experiment/runs/"+demo.RUN+"/manifest.json"
        for case in ("missing","corrupt","mismatch"):
            dest=self.root/("copy-"+case)
            shutil.copytree(self.fixture,dest)
            folder=dest/"explore"; m=json.loads((folder/path).read_bytes())
            rec=next(iter(m["chunks"].values()))
            a=next(a for a in rec["artifacts"] if a["path"].endswith("probe_texts.csv"))
            csv=folder/a["path"]
            if case=="missing": csv.unlink()
            else:
                raw=csv.read_bytes().replace(b"quality_status",b"altered_status",1);csv.write_bytes(raw)
                if case=="mismatch":
                    import hashlib
                    a.update(bytes=len(raw),sha256=sha256(raw),git_blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
                    (folder/path).write_bytes(json_bytes(m))
            st=demo.DemoStorage(dest,self.root/(case+".sqlite"))
            try:
                with self.assertRaises((ValueError,FileNotFoundError)):
                    p.load_source(st,demo.RUN,st.sources["explore"][0],"explore",verify_csv=True)
            finally: st.close()
    def test_npz_corruption_and_stale_writer(self):
        cp,groups,source=self.prep("explore")
        p.run(cp,groups[:1],source,ENV,synthetic,lambda d:None)
        old=cp.head
        cp2,_,_=self.prep("confirm")
        from main_experiment.common.github_storage import HeadConflict
        with self.assertRaises(HeadConflict):
            self.st.commit_batch({},expected_head=old,message="stale writer")
        key=next(k for k in cp.manifest["chunks"] if k.startswith("probe-hidden-train"))
        aid=cp.manifest["chunks"][key]["artifacts"][1]["asset_id"]
        with self.st.db: self.st.db.execute("UPDATE assets SET data=? WHERE id=?",(b"broken",aid))
        with self.assertRaises(ValueError): p.read_features(cp,key,groups[0][2])
    def test_duplicate_or_incomplete_approved_slots(self):
        ref=self.st.sources["explore"][0]
        m=json.loads(self.st.read_bytes("main_experiment/runs/"+demo.RUN+"/manifest.json",ref=ref))
        key=next(iter(m["chunks"]))
        data=json.loads(p.artifact(self.st,m,key,ref))
        data["rows"][1]["id"]=data["rows"][0]["id"]
        with self.assertRaises(ValueError): p.validate_rows(data,data["pair_id"],"explore")
        data["rows"].pop()
        with self.assertRaises(ValueError): p.validate_rows(data,data["pair_id"],"explore")

if __name__=="__main__": unittest.main()
