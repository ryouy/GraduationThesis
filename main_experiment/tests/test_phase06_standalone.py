"""Offline regression tests for the no-clone Phase06 standalone runner."""
import json
import unittest
from unittest.mock import patch
from main_experiment.tools import phase06_standalone as s

PAIR = {
    "pair_id": "c01-01-20", "category": "乗り物",
    "x": {"id": "c01-01", "name": "car", "definition": "An engine-powered road vehicle.", "aliases": ["automobile"]},
    "y": {"id": "c01-01-y-20", "name": "fuel", "definition": "A material that releases energy.", "aliases": []},
}

class Standalone06Tests(unittest.TestCase):
    def test_initial_round_24_groups_140_sentences(self):
        g=s.groups(PAIR["pair_id"])
        self.assertEqual(len(g),24)
        self.assertEqual(sum(x["count"] for x in g),140)
        self.assertEqual(sum(x["count"] for x in g if x["kind"]=="related"),120)
        self.assertEqual(sum(x["count"] for x in g if x["kind"]=="unrelated"),20)
        self.assertEqual(len(set(x["key"] for x in g)),24)
        self.assertEqual(len({(x["intended_band"],x["style"]) for x in g}),24)

    def test_machine_marks_lexical_exposure_for_07(self):
        g=s.groups(PAIR["pair_id"])[0]
        text="A car can be driven down a road on sunny days."
        response=json.dumps({"sentences":[text]*6})
        rows=s.validate_rows(PAIR,g,response,[])
        self.assertEqual(len(rows),6)
        self.assertEqual(rows[0]["machine_status"],"fail")
        self.assertEqual(rows[0]["exclusion_reason"],"name_or_alias_exposure")
        self.assertTrue(all(x["quality_status"]=="pending" for x in rows))

    def test_response_quarantine_no_refire(self):
        g=s.groups(PAIR["pair_id"])[0]
        intent={"prompt_sha256":"a"*64}
        response={"id":"resp_test","status":"completed","model":"test",
                  "output":[{"type":"message","content":[{"type":"output_text","text":"garbled"}]}]}
        rec=s.consume_response(PAIR,g,intent,response,[])
        self.assertEqual(rec["status"],"quarantined")
        self.assertEqual(rec["rows"],[])
        self.assertIn("JSONDecodeError",rec["validation_error"])
        self.assertEqual(rec["raw_response"],response)

    def test_requires_explicit_paid_gate(self):
        with self.assertRaisesRegex(RuntimeError,"ALLOW_PAID"):
            s.run(github_token="x",state_dir="/tmp/ignored-06-test",dry_run=False,
                  allow_paid=False,other_writers_stopped=False)

    def test_saved_run_path_isolated(self):
        r=s.source_run_id(s.MODEL_DEFAULT)
        self.assertTrue(r.startswith("v0100-cue06-local-"))
        self.assertNotEqual(r,s.SOURCE_RUN)
        intent,result=s.artifact_paths(r,s.groups(PAIR["pair_id"])[0])
        self.assertIn("/intents/",intent)
        self.assertIn("/checkpoints/",result)

if __name__=="__main__":
    unittest.main()
