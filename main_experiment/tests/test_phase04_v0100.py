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
        d=p.unpack(p.read(confirm,"probe-confirm-pair","probe.npz"))
        self.assertAlmostEqual(result[0]["layers"][0]["sigma"],d["scores"][0].std(ddof=0))
    def test_gate_and_leakage(self):
        with self.assertRaises(RuntimeError): p.run(CP(),{},"confirm")
        t=fixture("train");e=fixture("explore");e[0][0]["id"]=t[0][0]["id"]
        with self.assertRaises(ValueError): p.run(CP(),{"pair":{"train":t,"explore":e}},"explore")
    def test_frozen_reference(self):
        cp=CP(); data={"pair_id":"pair","probe_pass":True}
        cp.save("probe-explore-pair",p.STEP,{"data.json":p.json_bytes(data)})
        e={"pair_id":"pair","probe_chunk":"probe-explore-pair","probe_chunk_sha256":p.sha256(p.json_bytes(cp.manifest["chunks"]["probe-explore-pair"]["artifacts"]))}
        cp.save("phase2-confirmation-freeze","05",{"data.json":p.json_bytes(dict(protocol="0.100",complete=True,pairs=[e],pairs_sha256=p.sha256(p.json_bytes([e]))))})
        with patch.object(p,"snapshot",return_value=cp):
            self.assertEqual(p.load_frozen(cp.storage,{"source_run":"v0100-test","source_commit":"a"*40},{"pair":{}}),{"pair":(cp,"probe-explore-pair")})
            with self.assertRaises(ValueError):
                p.load_frozen(cp.storage,{"source_run":"v0100-test","source_commit":"a"*40},{"other":{}})
    def test_ready_pair_selection_and_03_npz(self):
        # Exercise actual 03 encoding/decoding when the pinned dependency is available.
        try:
            from main_experiment import phase03_v0100 as p03
        except ImportError:
            import subprocess, types
            ref="679177b5971edc188655eeb940664cbcaa6310f1"
            try:
                raw=subprocess.check_output(["git","show",ref+":main_experiment/phase03_v0100.py"])
            except subprocess.CalledProcessError:
                subprocess.check_call(["git","fetch","--depth=1","https://github.com/ryouy/GraduationThesis.git",ref])
                raw=subprocess.check_output(["git","show",ref+":main_experiment/phase03_v0100.py"])
            p03=types.ModuleType("main_experiment.phase03_v0100")
            p03.__package__="main_experiment"
            exec(compile(raw,"pinned_phase03_v0100.py","exec"),p03.__dict__)
        cp=CP(); source=dict(source_run="v0100-test",source_commit="a"*40,source_manifest_sha256="digest",code_commit="b"*40)
        cp.save("probe-hidden-source",p03.STEP,{"data.json":p.json_bytes(source)})
        groups=[]
        for pid in ("ready","waiting"):
            for split in ("train","explore"):
                rows,a,_=fixture(split)
                groups.append((pid,split,rows))
                if pid=="waiting" and split=="explore": continue
                raw=p03.encode(rows,a)
                tokens=[dict(input_ids=[1],last_index=0,last_token_id=1,text_sha256=p.sha256(r["text"].encode())) for r in rows]
                meta=dict(source,pair_id=pid,split=split,shape=list(a.shape),dtype="float32",model_revision=p03.REV,tokenizer_revision=p03.REV,ids=[r["id"] for r in rows],rows_sha256=p.sha256(p.json_bytes(rows)),npz_sha256=p.sha256(raw),tokens=tokens)
                cp.save(f"probe-hidden-{split}-{pid}-0000",p03.STEP,{"data.json":p.json_bytes(meta)},releases={"hidden.npz":("fixture",raw)},units=len(rows))
        with patch.object(p,"snapshot",return_value=cp),patch.object(p03,"load_source",return_value=(groups,"digest")):
            out,_=p.load_inputs(cp.storage,"v0100-gpu","c"*40,"explore",p03)
        self.assertEqual(set(out),{"ready"})
        self.assertEqual(out["ready"]["train"][1].shape,(64,24,896))
        result=p.run(CP(),out,"explore")
        self.assertEqual(len(result[0]["layers"]),24)
if __name__=="__main__": unittest.main()
