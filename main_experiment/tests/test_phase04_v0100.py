import json
import subprocess
import types
import unittest
from unittest.mock import patch
import numpy as np
from main_experiment import phase04_v0100 as p
from main_experiment.common.validation import ROOT, validate_notebook

PIN03="679177b5971edc188655eeb940664cbcaa6310f1"

class MemoryStorage:
    def __init__(self):
        self.files={};self.assets={};self.snapshots={}
    def read_bytes(self,path,ref=None):
        if (ref,path) in self.snapshots: return self.snapshots[ref,path]
        return self.files[path]
    def download_asset(self,aid): return self.assets[aid]

class CP:
    def __init__(self,storage=None,run_id="synthetic"):
        self.storage=storage or MemoryStorage();self.head="fixture"
        self.manifest=dict(run_id=run_id,chunks={},protocol="0.100",contract_version="phase1-v0.1",mode="test")
        self.fail=False
    def save(self,key,step,artifacts,units=0,releases=None):
        if self.fail: raise RuntimeError("synthetic save failure")
        refs=[]
        for n,b in artifacts.items():
            path=self.manifest["run_id"]+"/"+key+"/"+n;self.storage.files[path]=b
            refs.append(dict(kind="git",path=path,bytes=len(b),sha256=p.sha256(b)))
        for n,(_,b) in (releases or {}).items():
            aid=len(self.storage.assets);self.storage.assets[aid]=b
            refs.append(dict(kind="release",name=key+"-"+n,asset_id=aid,bytes=len(b),sha256=p.sha256(b)))
        self.manifest["chunks"][key]=dict(artifacts=refs,step_id=step,units=units)
    def publish(self,ref):
        path="main_experiment/runs/"+self.manifest["run_id"]+"/manifest.json"
        raw=p.json_bytes(self.manifest)
        self.storage.files[path]=raw;self.storage.snapshots[ref,path]=raw
        self.head=ref

def fixture(split,pid=None):
    n={"train":8,"explore":4,"confirm":8}[split]
    rows=[]
    for l in ("X","Y"):
        for s in p.STYLES:
            for i in range(n):
                slot=f"{pid+'-' if pid else ''}{split}-{l}-{s}-{i+1:02d}"
                rows.append(dict(id=slot+"-r0",slot_id=slot,pair_id=pid,text="synthetic "+slot,
                                 split=split,label=l,style=s,quality_status="pass"))
    return rows,synthetic_features(rows),split

def synthetic_features(rows):
    seed=123+sum(ord(c) for c in rows[0]["id"])
    a=np.random.default_rng(seed).normal(size=(len(rows),24,896)).astype(np.float32)
    a[np.array([r["label"]=="X" for r in rows]),:,0:80]+=5
    return a

def pinned03():
    try:
        from main_experiment import phase03_v0100 as p03
        return p03
    except ImportError:
        try:
            raw=subprocess.check_output(["git","show",PIN03+":main_experiment/phase03_v0100.py"])
        except subprocess.CalledProcessError:
            subprocess.check_call(["git","fetch","--depth=1","https://github.com/ryouy/GraduationThesis.git",PIN03])
            raw=subprocess.check_output(["git","show",PIN03+":main_experiment/phase03_v0100.py"])
        p03=types.ModuleType("main_experiment.phase03_v0100")
        p03.__package__="main_experiment"
        exec(compile(raw,"pinned_phase03_v0100.py","exec"),p03.__dict__)
        return p03

def gpu_chunk(p03,cp,source,pid,split,rows):
    a=synthetic_features(rows)
    raw=p03.encode(rows,a)
    tokens=[dict(input_ids=[1],last_index=0,last_token_id=1,text_sha256=p.sha256(r["text"].encode())) for r in rows]
    meta=dict(source,pair_id=pid,split=split,shape=list(a.shape),dtype="float32",
              model_revision=p03.REV,tokenizer_revision=p03.REV,ids=[r["id"] for r in rows],
              rows_sha256=p.sha256(p.json_bytes(rows)),npz_sha256=p.sha256(raw),tokens=tokens)
    cp.save(f"probe-hidden-{split}-{pid}-0000",p03.STEP,{"data.json":p.json_bytes(meta)},
            releases={"hidden.npz":("fixture",raw)},units=len(rows))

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
    def test_sigma_diagnostics(self):
        r,a,_=fixture("confirm")
        model=dict(mean=np.zeros(896),scale=np.ones(896),coef=np.zeros(896),intercept=0.)
        d,_=p.evaluate(a[:,0],r,model,"confirm")
        self.assertFalse(d["standardization_valid"]);self.assertEqual(d["sigma"],0.)
        self.assertIsNotNone(d["missing_reason"])
        model["coef"][0]=1e-12
        d,_=p.evaluate(a[:,0],r,model,"confirm")
        self.assertTrue(d["standardization_valid"]);self.assertGreater(d["sigma"],0)
        self.assertIsNotNone(d["sigma_warning"]);self.assertIsNone(d["missing_reason"])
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
    def test_failed_save_not_counted(self):
        cp=CP();cp.fail=True;events=[]
        with self.assertRaisesRegex(RuntimeError,"synthetic save failure"):
            p.run(cp,{"pair":{"train":fixture("train"),"explore":fixture("explore")}},"explore",events.append)
        self.assertEqual(events[-1]["saved"],0);self.assertEqual(events[-1]["status"],"error")
        self.assertEqual(cp.manifest["chunks"],{})
    def test_notebook(self):
        nb=json.loads((ROOT/"notebooks/phase_02_training/04_probe_training_v0100.ipynb").read_text())
        self.assertEqual(validate_notebook(nb),[])
        for c in nb["cells"]:
            if c["cell_type"]=="code": compile("".join(c["source"]),"04 notebook","exec")
        self.assertIn("DRY_RUN = True","".join(nb["cells"][1]["source"]))
    def test_02_03_04_05_frozen_roundtrip(self):
        # Actual pinned 03 load_source/encode/read_features with in-memory storage only.
        p03=pinned03();storage=MemoryStorage()
        source=CP(storage,"v0100-source");gpu=CP(storage,"v0100-gpu");cpu=CP(storage,"v0100-cpu04")
        source_ref="a"*40;gpu_ref="b"*40;cpu_ref="c"*40;confirm_ref="d"*40;confirm_gpu_ref="e"*40
        for pid in ("ready","waiting"):
            rows=fixture("train",pid)[0]+fixture("explore",pid)[0]
            data=dict(mode="explore",pair_id=pid,pair=dict(pair_id=pid),rows=rows)
            source.save("probe-approved-explore-"+pid,"02_probe_text_generation",{"data.json":p.json_bytes(data)},units=len(rows))
        source.publish(source_ref)
        groups,digest=p03.load_source(storage,"v0100-source",source_ref,"explore")
        src=dict(source_run="v0100-source",source_commit=source_ref,source_manifest_sha256=digest,code_commit=PIN03)
        gpu.save("probe-hidden-source",p03.STEP,{"data.json":p.json_bytes(src)})
        for pid,split,rows in groups:
            if pid=="waiting" and split=="explore": continue
            gpu_chunk(p03,gpu,src,pid,split,rows)
        gpu.publish(gpu_ref)
        out,_=p.load_inputs(storage,"v0100-gpu",gpu_ref,"explore",p03)
        self.assertEqual(set(out),{"ready"})
        self.assertEqual(out["ready"]["train"][1].shape,(64,24,896))
        result=p.run(cpu,out,"explore")
        self.assertTrue(result[0]["probe_pass"])
        # Same CPU run, newer GPU snapshot: only new pair fitted.
        for pid,split,rows in groups:
            if pid=="waiting" and split=="explore": gpu_chunk(p03,gpu,src,pid,split,rows)
        gpu.publish("f"*40)
        out,_=p.load_inputs(storage,"v0100-gpu","f"*40,"explore",p03)
        with patch.object(p,"fit_layer",wraps=p.fit_layer) as fit:
            both=p.run(cpu,out,"explore")
        self.assertEqual(fit.call_count,24);self.assertEqual(len(both),2)
        cpu.publish(cpu_ref)
        # 05 producer is not yet present; emulate its existing freeze contract and 04 external reference.
        pid="ready";probe_key="probe-explore-ready";ref_key="probe-ref-ready";cue_key="cue-ready"
        ref_data=dict(probe_run="v0100-cpu04",probe_commit=cpu_ref,probe_key=probe_key,
                      probe_artifacts_sha256=p.sha256(p.json_bytes(cpu.manifest["chunks"][probe_key]["artifacts"])))
        source.save(ref_key,"05",{"data.json":p.json_bytes(ref_data)})
        cues=[dict(text=f"synthetic cue {i}",quality_status="pass") for i in range(24)]
        source.save(cue_key,"07",{"data.json":p.json_bytes(dict(rows=cues))})
        decision=dict(pair_id=pid,decision="pass",probe_pass=True,cue_pass=True,probe_chunk=ref_key,cue_chunk=cue_key)
        source.save("explore-decision-"+pid,"05",{"data.json":p.json_bytes(decision)})
        old=json.loads(p.read(source,"probe-approved-explore-"+pid))
        entry=dict(pair_id=pid,x_id="x-ready",probe_chunk=ref_key,cue_chunk=cue_key,
                   explore_sha256=p.sha256(p.json_bytes(old)),
                   probe_chunk_sha256=p.sha256(p.json_bytes(source.manifest["chunks"][ref_key]["artifacts"])),
                   cue_chunk_sha256=p.sha256(p.json_bytes(source.manifest["chunks"][cue_key]["artifacts"])))
        source.save("phase2-confirmation-freeze","05",{"data.json":p.json_bytes(dict(protocol="0.100",complete=True,pairs=[entry],pairs_sha256=p.sha256(p.json_bytes([entry]))))})
        rows=fixture("confirm",pid)[0]
        source.save("probe-approved-confirm-"+pid,"02_probe_text_generation",{"data.json":p.json_bytes(dict(mode="confirm",pair_id=pid,pair=dict(pair_id=pid),rows=rows))},units=len(rows))
        source.publish(confirm_ref)
        groups,digest=p03.load_source(storage,"v0100-source",confirm_ref,"confirm")
        src2=dict(source_run="v0100-source",source_commit=confirm_ref,source_manifest_sha256=digest,code_commit=PIN03)
        gpu2=CP(storage,"v0100-gpu-confirm")
        gpu2.save("probe-hidden-source",p03.STEP,{"data.json":p.json_bytes(src2)})
        for pair,split,rows in groups: gpu_chunk(p03,gpu2,src2,pair,split,rows)
        gpu2.publish(confirm_gpu_ref)
        inputs,source_meta=p.load_inputs(storage,"v0100-gpu-confirm",confirm_gpu_ref,"confirm",p03)
        frozen=p.load_frozen(storage,source_meta,inputs)
        result_cp=CP(storage,"v0100-cpu-confirm")
        with patch.object(p,"fit_layer",side_effect=AssertionError("refit")):
            confirm=p.run(result_cp,inputs,"confirm",frozen=frozen)
        self.assertEqual(len(confirm[0]["layers"]),24)
        self.assertEqual(confirm[0]["frozen_probe_sha256"],ref_data["probe_artifacts_sha256"])
        self.assertIn("L24_p_uncorrected",confirm[0])
        self.assertFalse(confirm[0]["formal_adopted"])
        with self.assertRaises(ValueError): p.load_frozen(storage,source_meta,{"not-frozen":{}})

if __name__=="__main__": unittest.main()
