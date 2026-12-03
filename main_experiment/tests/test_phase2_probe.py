import io
import json
import tempfile
import unittest
from pathlib import Path
import numpy as np
from sklearn.metrics import roc_auc_score
from main_experiment.common.validation import ROOT,config_digest,json_bytes,sha256,validate_notebook
from main_experiment.common.phase1_probe_texts import slots
from main_experiment.common.phase2_probe import (freeze_source,open_probe_run,extract_all,train_all,
    permutation_auc,fit_exploration,validate_rows,decode_features,npz_bytes,LAYERS,feature_key,
    read_chunk,HIDDEN,TRAIN)
from main_experiment.common.rate_limit import RateLimiter
from test_common import FakeStorage

PID="c02-01-20"
REF="a"*40
CODE="b"*40
SOURCE="phase1-tech-003"
RUN="phase2-tech-003"

def data():
    rows=[{**s,"id":s["slot_id"]+"-r0","text":"A unique synthetic example "+s["slot_id"],"quality_status":"pass"} for s in slots(PID,"explore")]
    return {"mode":"explore","pair_id":PID,"pair":{"pair_id":PID,"x":{"name":"dog"},"y":{"name":"tree"}},"rows":rows}

class ReleaseStorage(FakeStorage):
    def __init__(self,limiter):
        super().__init__(limiter)
        self.revision=REF
        self.assets={}
        self.uploads=0
    def upload_asset(self,tag,name,raw):
        key=sha256(raw)
        self.assets[key]=raw
        self.uploads+=1
        return {"kind":"release","tag":tag,"name":key+"-"+name,"asset_id":key,"sha256":key,"bytes":len(raw)}
    def download_asset(self,asset_id):
        return self.assets[asset_id]

class Phase2Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.s=ReleaseStorage(RateLimiter(Path(self.tmp.name)/"rate.json",confirmed_idle=True))
        self.approved=data()
        raw=json_bytes(self.approved)
        key="probe-approved-explore-"+PID
        path="main_experiment/runs/"+SOURCE+"/checkpoints/"+key+"/data.json"
        self.s.data[path]=raw
        self.manifestpath="main_experiment/runs/"+SOURCE+"/manifest.json"
        self.s.data[self.manifestpath]=json_bytes({"run_id":SOURCE,"config_sha256":config_digest(),"mode":"test","code_commit":CODE,
            "chunks":{key:{"step_id":"02_probe_text_generation","units":192,
                 "artifacts":[{"kind":"git","path":path,"bytes":len(raw),"sha256":sha256(raw)}]}}})
    def test_source_requires_approval_and_hash(self):
        d=freeze_source(self.s,SOURCE,REF)
        self.assertEqual(d["pairs"][0]["n"],192)
        m=json.loads(self.s.data[self.manifestpath])
        a=list(m["chunks"].values())[0]["artifacts"][0]
        self.s.data[a["path"]]=b"invalid"
        with self.assertRaises(RuntimeError): freeze_source(self.s,SOURCE,REF)
        m["chunks"]={}
        self.s.data[self.manifestpath]=json_bytes(m)
        with self.assertRaisesRegex(RuntimeError,"承認済み192文"): freeze_source(self.s,SOURCE,REF)
    def test_invalid_slots_and_unapproved(self):
        d=data();d["rows"][0]["quality_status"]="uncertain"
        with self.assertRaises(ValueError):validate_rows(d,PID)
        d=data();d["rows"].pop()
        with self.assertRaises(ValueError):validate_rows(d,PID)
    def test_permutation_rank_ties_and_reproducibility(self):
        y=np.array([0,1,0,1,0,1,0,1])
        styles=["a"]*4+["b"]*4
        scores=np.stack([y,np.ones(8),-y],axis=1)
        auc,p,c=permutation_auc(scores,y,styles,n=999,seed=42)
        np.testing.assert_allclose(auc,[1,.5,0])
        self.assertEqual(p[1],1)
        self.assertEqual(p[2],1)
        self.assertLess(p[0],.05)
        np.testing.assert_array_equal(c,permutation_auc(scores,y,styles,n=999,seed=42)[2])
        with self.assertRaises(ValueError):permutation_auc(scores,y,["a"]*3+["b"]*5,n=10)
    def test_pipeline_release_resume_and_training(self):
        cp,source=open_probe_run(self.s,RUN,CODE,SOURCE,REF,create=True)
        rng=np.random.default_rng(23)
        def fake_extract(m,t,text,device):
            v=rng.normal(0,.1,(24,896)).astype(np.float32)
            v[:,:64]+=1 if "-X-" in text else -1
            return v,{"input_ids":[10,11],"last_index":1,"last_token_id":11,"text_sha256":sha256(text.encode())}
        environment={"device":"cpu","synthetic":True}
        extract_all(cp,source,None,None,environment,extractor=fake_extract,emit=lambda _:None)
        self.assertEqual(cp.manifest["steps"][HIDDEN]["status"],"completed")
        self.assertEqual(self.s.uploads,2)
        cp,source=open_probe_run(self.s,RUN,CODE,SOURCE,create=False)
        extract_all(cp,source,None,None,environment,extractor=lambda *a:self.fail("re-extracted"),emit=lambda _:None)
        self.assertEqual(self.s.uploads,2)
        result=train_all(cp,source,emit=lambda _:None)[0]
        self.assertTrue(result["probe_pass"])
        self.assertGreaterEqual(result["L24_auc"],.8)
        self.assertLessEqual(result["L24_p_uncorrected"],.05)
        self.assertEqual(len(result["layers"]),24)
        self.assertIsNone(result["q_values"])
        self.assertFalse(result["formal_adopted"])
        self.assertEqual(self.s.uploads,3)
        rows=validate_rows(self.approved,PID)
        # Saved scaler comes only from train (not test).
        blocks=[decode_features(read_chunk(cp,feature_key(PID,s),"hidden.npz"),rows[s:s+128]) for s in (0,128)]
        X=np.concatenate(blocks)
        with np.load(io.BytesIO(read_chunk(cp,"probe-explore-"+PID,"probe.npz")),allow_pickle=False) as f:
            np.testing.assert_allclose(f["mean"],X[[r["split"]=="train" for r in rows]].astype(np.float64).mean(axis=0))
            z=(X[[r["split"]=="explore" for r in rows]]-f["mean"])/f["scale"]
            np.testing.assert_allclose(np.einsum("nld,ld->nl",z,f["coef"])+f["intercept"],f["eval_scores"],atol=1e-10)
        train_all(cp,source,emit=lambda _:None)
        self.assertEqual(self.s.uploads,3)
    def test_notebooks(self):
        for name in ("03_probe_hidden_states","04_probe_training"):
            n=json.loads((ROOT/"notebooks"/"phase_02_training"/(name+".ipynb")).read_text())
            self.assertEqual(validate_notebook(n),[])
            for i,c in enumerate(n["cells"]):
                if c["cell_type"]=="code": compile("".join(c["source"]),str(i),"exec")
            self.assertIn("DRY_RUN = True","".join(n["cells"][2]["source"]))
