import unittest
import json
from collections import Counter
from main_experiment.common.validation import select_config_profile
select_config_profile("v0100")
from main_experiment.common.phase06_v0100 import fixture_pair,plan,consume,tick,STEP

class MockPhase:
    step=STEP
    def __init__(self):
        self.saved={}; self.index={}; self.requests=[]
    def start(self): pass
    def exists(self,k): return k in self.saved
    def get(self,k): return self.saved[k]
    def result(self,rid,prompt,max_output):
        self.requests.append(rid)
        n=int(prompt.split()[2])
        return json.dumps({"sentences":["Several people gather quietly near the entrance before the event begins."]*n})
    def put(self,k,value,**kwargs): self.saved[k]=value
    def flush(self,progress=None): pass
    def dispatch(self,submit=False):
        assert not submit
        return {}

class CueTests(unittest.TestCase):
    def setUp(self): self.p=fixture_pair()
    def test_initial(self):
        groups=plan(self.p,fixture=True)
        self.assertEqual(len(groups),24)
        self.assertEqual(sum(g["count"] for g in groups),140)
        self.assertEqual(sum(g["count"] for g in groups if g["kind"]=="related"),120)
        self.assertEqual(len({i for g in groups for i in g["ids"]}),140)
    def test_gate(self):
        for key in ("probe_pass","selected","human_approved"):
            with self.subTest(key=key):
                with self.assertRaises(ValueError): plan(dict(self.p,**{key:False}),fixture=True)
        with self.assertRaises(RuntimeError): tick(MockPhase(),[self.p])
    def test_extra(self):
        d=dict(pair_id=self.p["pair_id"],round=1,complete=False,groups=[dict(kind="related",band=1,style="action",count=40,reason="missing_band")])
        self.assertEqual(sum(g["count"] for g in plan(self.p,1,d,fixture=True)),40)
        d["groups"][0]["count"]=41
        with self.assertRaises(ValueError): plan(self.p,1,d,fixture=True)
        with self.assertRaises(ValueError): plan(self.p,3,d,fixture=True)
    def test_machine(self):
        g=plan(self.p,fixture=True)[0]
        text="Several people gather quietly near the entrance before the event begins."
        s=[text,text,"The pianos make a loud noise during the entire concert.", "Too short.", "Do you know what instrument makes the sound in this room?",text]
        rows=consume(self.p,g,json.dumps({"sentences":s}),[],request_id=g["key"]+"-gen")
        self.assertEqual([r["exclusion_reason"] for r in rows],[None,"exact_duplicate","name_or_alias_exposure","word_count","sentence_format","exact_duplicate"])
        with self.assertRaises(ValueError): consume(self.p,g,json.dumps({"sentences":s}),[],request_id="wrong")
        with self.assertRaises(ValueError): consume(self.p,g,'{"sentences":[]}',[],request_id=g["key"]+"-gen")
    def test_resume(self):
        p=MockPhase()
        self.assertEqual(tick(p,[self.p],fixture=True)["progress"]["counts"]["generated"],140)
        self.assertEqual(len(p.requests),24)
        self.assertEqual(tick(p,[self.p],fixture=True)["progress"]["counts"]["generated"],140)
        self.assertEqual(len(p.requests),24)
        self.assertEqual(sum(len(x["rows"]) for x in p.saved.values()),140)
        with self.assertRaises(RuntimeError): tick(p,[self.p],fixture=True,submit=True)
    def test_complete(self):
        p=MockPhase()
        d={"pair_id":self.p["pair_id"],"round":1,"complete":True}
        tick(p,[self.p],[d],fixture=True)
        self.assertEqual(len(p.requests),24)

if __name__=="__main__": unittest.main()
