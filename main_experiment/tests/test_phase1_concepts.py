import unittest
from main_experiment.common.phase1_concepts import scope_plan,rank_key,candidates,audits,norm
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
