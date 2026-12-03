import json
import unittest
from main_experiment.common.duplicate_efficiency import compact_prompt,profile,make_plan,evaluate,decode_trial,SIZES
from main_experiment.common.phase1_probe_texts import duplicate_prompt

def fixture(n=120):
    return [{"id":f"e{i:03d}","earlier":"a","later":f"b{i}","a":"The same reused sentence.","b":f"Unique sentence {i}."} for i in range(n)]
def verdicts(edges):
    return {e["id"]:{"id":e["id"],"verdict":"distinct","reason":"test"} for e in edges}
class EfficiencyTests(unittest.TestCase):
    def test_dictionary_preserves_exact_edges(self):
        edges=fixture(12)
        body=json.loads(compact_prompt(edges).split("independently. ",1)[1])
        rebuilt=[(i,body["sentences"][a],body["sentences"][b]) for i,a,b in body["pairs"]]
        self.assertEqual(rebuilt,[(e["id"],e["a"],e["b"]) for e in edges])
        self.assertEqual(len(body["sentences"]),13)
        edges[1]["a"]="changed"
        with self.assertRaises(ValueError):compact_prompt(edges)
    def test_profile_and_frozen_sample(self):
        edges=fixture()
        p=make_plan(edges)
        self.assertEqual(p,make_plan(edges))
        self.assertEqual(len(p["sample"]),96)
        self.assertEqual(len(p["requests"]),14)
        for n in SIZES:
            ids=[i for r in p["requests"] if r["group_size"]==n for i in r["edge_ids"]]
            self.assertEqual(ids,[e["id"] for e in p["sample"]])
        self.assertTrue(all(r["edge_count"]==120 for r in profile(edges)))
    def test_report_blind_and_conservative(self):
        p=make_plan(fixture())
        base=verdicts(p["sample"])
        variants={n:verdicts(p["sample"]) for n in SIZES}
        first=p["sample"][0]["id"]
        base[first]["verdict"]="duplicate"
        variants[12][first]["verdict"]="duplicate"
        report=evaluate(p,base,variants)
        self.assertTrue(report["variants"][0]["provisional_screen"])
        self.assertFalse(report["variants"][1]["provisional_screen"])
        self.assertEqual(report["variants"][1]["baseline_duplicate_or_uncertain_to_distinct"],1)
        self.assertFalse(report["adopted"])
        self.assertEqual(len(report["human_review"]),13)
        self.assertTrue(all(not r["verdict"] for r in report["human_review"]))
    def test_decode_no_missing_ids(self):
        p=make_plan(fixture())
        responses={r["id"]:json.dumps({"decisions":[{"id":i,"verdict":"distinct","reason":"test"} for i in r["edge_ids"]]}) for r in p["requests"]}
        d=decode_trial(p,responses)
        self.assertTrue(all(len(d[n])==96 for n in SIZES))
        responses.pop(p["requests"][0]["id"])
        with self.assertRaises(ValueError):decode_trial(p,responses)
