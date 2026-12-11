import unittest
from unittest.mock import patch
import numpy as np
from main_experiment import phase04_v0100 as p

class MemoryStorage:
    def __init__(self): self.files={}; self.assets={}
    def read_bytes(self,path,ref=None): return self.files[path]
    def download_asset(self,aid): return self.assets[aid]

class CP:
    def __init__(self):
        self.storage=MemoryStorage();self.head="fixture";self.manifest={"run_id":"synthetic","chunks":{}}
    def save(self,key,step,artifacts,units=0,releases=None):
        refs=[]
        for n,b in artifacts.items():
            path=key+"/"+n;self.storage.files[path]=b
            refs.append(dict(kind="git",path=path,bytes=len(b),sha256=p.sha256(b)))
        for n,(_,b) in (releases or {}).items():
            aid=len(self.storage.assets);self.storage.assets[aid]=b
            refs.append(dict(kind="release",name=key+"-"+n,asset_id=aid,bytes=len(b),sha256=p.sha256(b)))
        self.manifest["chunks"][key]=dict(artifacts=refs,step_id=step,units=units)

def fixture(split):
    n={"train":8,"explore":4,"confirm":8}[split]
    rows=[dict(id=f"{split}-{l}-{s}-{i}",text=f"{split}-{l}-{s}-{i}",split=split,label=l,style=s,quality_status="pass") for l in ("X","Y") for s in p.STYLES for i in range(n)]
    a=np.random.default_rng(123).normal(size=(len(rows),24,896)).astype(np.float32)
    a[:4*n,:,0:20]+=5
    return rows,a,split

class Test04(unittest.TestCase):
    def test_scaler_and_direction(self):
        r,a,_=fixture("train"); y,_=p.labels(r,"train")
        model=p.fit_layer(a[:,0],y)
        np.testing.assert_allclose(model["mean"],a[:,0].astype(float).mean(axis=0))
        self.assertGreater(p.score(a[:,0],model)[y==1].mean(),p.score(a[:,0],model)[y==0].mean())
    def test_permutation_ties(self):
        r,a,_=fixture("explore");y,s=p.labels(r,"explore")
        self.assertEqual(p.permutation(np.zeros(len(r)),y,s),(.5,1.,9999))
        v=p.permutation(y,y,s)
        self.assertEqual(v,p.permutation(y,y,s))
        self.assertEqual(v[0],1.)
        self.assertEqual(v[1],(1+v[2])/10000)
    def test_resume_and_confirmation(self):
        cp=CP();inputs={"pair":{"train":fixture("train"),"explore":fixture("explore")}}
        out=p.run(cp,inputs,"explore")
        self.assertTrue(out[0]["probe_pass"])
        with patch.object(p,"fit_layer",side_effect=AssertionError("refit")),patch.object(p,"permutation",side_effect=AssertionError("retest")):
            self.assertEqual(p.run(cp,inputs,"explore"),out)
        confirm=CP()
        with patch.object(p,"fit_layer",side_effect=AssertionError("refit")):
            result=p.run(confirm,{"pair":{"confirm":fixture("confirm")}},"confirm",frozen={"pair":(cp,"probe-explore-pair")})
        self.assertEqual(len(result[0]["layers"]),24)
        d=p.unpack(p.read(confirm,"probe-confirm-pair-L01","probe.npz"))
        self.assertAlmostEqual(result[0]["layers"][0]["sigma"],d["scores"].std(ddof=0))
    def test_gate_and_leakage(self):
        with self.assertRaises(RuntimeError): p.run(CP(),{},"confirm")
        t=fixture("train");e=fixture("explore");e[0][0]["id"]=t[0][0]["id"]
        with self.assertRaises(ValueError): p.run(CP(),{"pair":{"train":t,"explore":e}},"explore")
if __name__=="__main__": unittest.main()
