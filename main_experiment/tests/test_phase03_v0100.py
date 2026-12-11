import unittest
import numpy as np
from main_experiment import phase03_v0100 as p
from main_experiment.common.validation import sha256,json_bytes

class MemoryStorage:
    def __init__(self):
        self.files={};self.assets={}
    def read_bytes(self,path,ref=None): return self.files[path]
    def download_asset(self,aid): return self.assets[aid]

class MemoryCheckpoint:
    def __init__(self):
        self.storage=MemoryStorage();self.head="synthetic";self.manifest={"run_id":"synthetic","chunks":{}}
        self.fail=False
    def save(self,key,step,artifacts,releases,units):
        if self.fail: raise OSError("synthetic failure")
        refs=[]
        for name,raw in artifacts.items():
            path=key+"/"+name;self.storage.files[path]=raw
            refs.append(dict(kind="git",path=path,bytes=len(raw),sha256=sha256(raw)))
        for name,(_,raw) in releases.items():
            aid=len(self.storage.assets)+1;self.storage.assets[aid]=raw
            refs.append(dict(kind="release",name=key+"-"+name,asset_id=aid,bytes=len(raw),sha256=sha256(raw)))
        self.manifest["chunks"][key]={"artifacts":refs,"units":units,"step_id":step}

def fixture():
    return [{"id":"id-"+str(i),"text":"synthetic "+str(i)} for i in range(4)]

def extract(rows):
    return np.zeros((len(rows),24,896),dtype=np.float32),[dict(input_ids=[1,2],last_index=1,last_token_id=2,text_sha256=sha256(r["text"].encode())) for r in rows]

class Test03(unittest.TestCase):
    def test_shape_id(self):
        rows=fixture();a,_=extract(rows);raw=p.encode(rows,a)
        self.assertEqual(p.decode(raw,rows).shape,(4,24,896))
        with self.assertRaises(ValueError): p.decode(raw,rows[::-1])
        with self.assertRaises(ValueError): p.encode(rows,a.astype(np.float64))
    def test_revision(self):
        p.require_revision(p.REV,p.REV)
        with self.assertRaises(ValueError): p.require_revision("bad",p.REV)
    def test_oom_resume_and_04(self):
        cp=MemoryCheckpoint();rows=fixture();events=[];sizes=[]
        def oom(rs):
            sizes.append(len(rs))
            if len(rs)>2: raise MemoryError()
            return extract(rs)
        env=dict(model_revision=p.REV,tokenizer_revision=p.REV)
        p.run(cp,[("p","train",rows)],{},env,oom,events.append,batch_size=4)
        self.assertEqual(sizes,[4,2,2])
        self.assertEqual(events[-1]["saved"],4)
        self.assertEqual(p.read_features(cp,"probe-hidden-train-p-0000",rows).shape,(4,24,896))
        p.run(cp,[("p","train",rows)],{},env,lambda _:self.fail("re-extracted"),events.append)
        self.assertEqual(events[-1]["saved"],4)
    def test_save_failure(self):
        cp=MemoryCheckpoint();cp.fail=True;events=[]
        with self.assertRaises(OSError):
            p.run(cp,[("p","train",fixture())],{},dict(model_revision=p.REV,tokenizer_revision=p.REV),extract,events.append)
        self.assertEqual(events[-1]["saved"],0)
        self.assertEqual(events[-1]["status"],"error")
    def test_approved_slots(self):
        pid="pair";rows=[]
        for split,n in (("train",8),("explore",4)):
            for label in ("X","Y"):
                for style in p.STYLES:
                    for i in range(1,n+1):
                        slot=f"{pid}-{split}-{label}-{style}-{i:02d}"
                        rows.append(dict(slot_id=slot,id=slot+"-r0",pair_id=pid,split=split,label=label,style=style,quality_status="pass",text=slot))
        data=dict(mode="explore",pair_id=pid,pair=dict(pair_id=pid),rows=rows)
        self.assertEqual(len(p.validate_rows(data,pid,"explore")),96)
        rows[0]["quality_status"]="fail"
        with self.assertRaises(ValueError): p.validate_rows(data,pid,"explore")

if __name__=="__main__": unittest.main()
