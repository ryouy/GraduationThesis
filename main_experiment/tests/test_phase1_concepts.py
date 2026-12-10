import unittest
import json
import hashlib
from unittest.mock import Mock
from main_experiment.common.phase1_concepts import scope_plan,rank_key,candidates,audits,norm,with_audit,audit_prompt,concept_tick
from main_experiment.common.validation import config

class ConceptTests(unittest.TestCase):
    def test_scope(self):
        self.assertEqual(sum(n for _,_,n in scope_plan(200,100)),200)
        self.assertEqual(len(scope_plan(2,100)),2)
        self.assertEqual(sum(n for _,_,n in scope_plan(2,100)),2)
    def test_priority_not_cutoff(self):
        rows=[dict(id="a",dxy=.59,token_diff=0),dict(id="b",dxy=.60,token_diff=1),
              dict(id="c",dxy=.61,token_diff=0),dict(id="d",dxy=.61,token_diff=0)]
        self.assertEqual([r["id"] for r in sorted(rows,key=rank_key)],["c","d","b","a"])
    def test_bad_ids(self):
        with self.assertRaises(ValueError): audits('{"audits":[]}',[{"id":"x"}])
    def test_normalization(self):
        self.assertEqual(norm("PIANO!"),"piano")

class M013AuditTests(unittest.TestCase):
    def setUp(self):
        self.xid="c01-02"
        self.rows=[{"id":f"{self.xid}-y-{i:02d}"} for i in range(1,21)]
        self.good=[dict(id=r["id"],verdict="pass",reason="clear",missing_aliases=[]) for r in self.rows]
        self.extra=dict(id=self.xid,verdict="pass",reason="context",missing_aliases=[])

    def check(self, data):
        history={}
        raw=json.dumps({"audits":data})
        result=audits(raw,self.rows,x_id=self.xid,history=history)
        return result,history,raw

    def test_exact_20(self):
        out,h,_=self.check(self.good)
        self.assertEqual(len(out),20)
        self.assertEqual(h["excluded_ids"],[])

    def test_extra_x_and_evidence(self):
        out,h,raw=self.check([self.extra]+self.good)
        self.assertEqual(out,{r["id"]:r for r in self.good})
        self.assertEqual(h,dict(rule_version="M013-v1",excluded_ids=[self.xid],
            reason="X_context_only",raw_response_sha256=hashlib.sha256(raw.encode()).hexdigest()))
        self.assertEqual(len(json.loads(raw)["audits"]),21)

    def test_missing_y(self):
        with self.assertRaises(ValueError): self.check(self.good[:-1]+[self.extra])

    def test_duplicate_y(self):
        with self.assertRaises(ValueError): self.check(self.good+[self.good[0]])

    def test_unknown_id(self):
        with self.assertRaises(ValueError): self.check(self.good+[dict(self.extra,id="unknown")])

    def test_multiple_x(self):
        with self.assertRaises(ValueError): self.check(self.good+[self.extra,self.extra])

    def test_x_exception_not_implicit(self):
        raw=json.dumps({"audits":self.good+[self.extra]})
        with self.assertRaises(ValueError): audits(raw,self.rows)
        with self.assertRaises(ValueError): audits(raw,self.rows,x_id=self.xid)

    def test_invalid_fields(self):
        for field,value in [("verdict","maybe"),("reason",None),("missing_aliases","bad"),("missing_aliases",["!"])]:
            with self.subTest(field=field,value=value):
                with self.assertRaises(ValueError):
                    self.check([dict(self.good[0],**{field:value})]+self.good[1:]+[self.extra])

    def test_fail_and_uncertain(self):
        out,_,_=self.check([dict(self.good[0],verdict="fail"),dict(self.good[1],verdict="uncertain")]+self.good[2:]+[self.extra])
        for i,verdict in enumerate(("fail","uncertain")):
            self.assertEqual(with_audit(dict(self.rows[i],aliases=[]),out[self.rows[i]["id"]])["excluded_reasons"],["concept_audit_"+verdict])

    def test_prompt_context_only(self):
        self.assertIn("never audit X",audit_prompt(self.rows,{"id":self.xid}))
        self.assertNotIn("never audit X",audit_prompt(self.rows))

    def test_saved_response_reuse_and_artifacts(self):
        from unittest.mock import patch
        x=dict(id=self.xid,category="vehicles",generation_rank=1,name="bicycle",aliases=[])
        ys=[dict(r,aliases=[]) for r in self.rows]
        raw=json.dumps({"audits":[self.extra]+self.good})
        stored={"xraw-c01":[x],"xaudit-c01":{},"xfixed-c01":[x],
                "x-fixed":[x],"yraw-"+self.xid:ys}
        p=Mock()
        p.blocked=[]
        p.get.side_effect=lambda key:stored.get(key)
        p.exists.side_effect=lambda key:key in stored
        p.result.return_value=raw
        extras={}
        def put(key,data,**kwargs):
            stored[key]=data
            extras[key]=kwargs.get("extra",{})
        p.put.side_effect=put
        with patch("main_experiment.common.phase1_concepts.rank_pairs",return_value=[]):
            concept_tick(p,{"categories":[("c01","vehicles",1)]},None,None)
            p.result.assert_called_once()
            self.assertEqual(p.result.call_args.args[0],"yaudit-"+self.xid)
            evidence=extras["yaudit-"+self.xid]
            self.assertEqual(evidence["audit_response.txt"],raw.encode())
            self.assertEqual(json.loads(evidence["audit_processing.json"])["raw_response_sha256"],hashlib.sha256(raw.encode()).hexdigest())
            self.assertEqual(json.loads(evidence["audit_processing.json"])["excluded_ids"],[self.xid])
            p.result.reset_mock()
            concept_tick(p,{"categories":[("c01","vehicles",1)]},None,None)
            p.result.assert_not_called()
            self.assertEqual(len(stored["yaudit-"+self.xid]),20)
