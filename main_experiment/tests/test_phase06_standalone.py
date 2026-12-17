"""Offline regression tests for the no-clone Phase06 standalone runner."""
import json
import tempfile
from pathlib import Path
import hashlib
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

    def test_local_journal_zip_sync_restore_csv_and_conflict(self):
        class FakeGH:
            def __init__(self):
                self.objects={}
                self.calls=[]
            def files(self,path):
                self.calls.append(("LIST",path))
                base=path+"/"
                return {p[len(base):]:{"sha":hashlib.sha1(
                    b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()}
                    for p,raw in self.objects.items() if p.startswith(base)}
            def append_archive(self,path,raw,listed=None):
                self.calls.append(("PUT",path))
                if path in self.objects:
                    self_test.assertEqual(self.objects[path],raw)
                else:
                    self.objects[path]=raw
                return True
            def get(self,path,**kw):
                self.calls.append(("GET",path))
                return self.objects[path]

        self_test=self
        with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
            run=s.source_run_id(s.MODEL_DEFAULT)
            remote="main_experiment/runs/"+run
            journal=s.LocalJournal(d1,run)
            key=s.groups(PAIR["pair_id"])[0]["key"]
            intent=s.stable_bytes({"key":key,"status":"intent"})
            result=s.stable_bytes({"key":key,"status":"generated","rows":[
                {"id":"cue-1","pair_id":PAIR["pair_id"],"category":"乗り物",
                 "kind":"related","intended_band":1,"style":"structure",
                 "round":0,"text":"This is an original sample sentence of adequate length.",
                 "machine_status":"pass","exclusion_reason":None,
                 "quality_status":"pending","request_id":"req"}]})
            journal.save("intents",key,intent)
            journal.save("results",key,result)
            gh=FakeGH()
            self.assertEqual(journal.flush(gh,remote,batch_files=24),2)
            self.assertEqual(len([x for x in gh.calls if x[0]=="PUT"]),1)
            self.assertEqual(journal.flush(gh,remote),0)
            self.assertEqual(journal.export_csv(),1)
            self.assertIn("quality_status", (journal.root/"cue_candidates.csv").read_text())
            restored=s.LocalJournal(d2,run)
            self.assertEqual(restored.restore(gh,remote),1)
            self.assertEqual(restored.read("intents",key),intent)
            self.assertEqual(restored.read("results",key),result)
            self.assertEqual(restored.flush(gh,remote),0)
            with self.assertRaises(s.SafeStop):
                restored.save("results",key,b"modified")

    def test_server_quota_reserve_and_persistent_ledger(self):
        with tempfile.TemporaryDirectory() as d:
            gh=s.GitHub("fake",state_dir=d,confirmed_idle=True)
            gh.server_remaining=50
            gh.server_reset=s.time.time()+2000
            gh._save()
            with self.assertRaisesRegex(s.SafeStop,"50回以下"):
                gh.capacity()
            second=s.GitHub("fake",state_dir=d)
            with self.assertRaises(s.SafeStop):
                second.capacity()

    def test_invalid_remote_archive_prevents_restoration(self):
        with tempfile.TemporaryDirectory() as d:
            j=s.LocalJournal(d,s.source_run_id(s.MODEL_DEFAULT))
            class GH:
                def files(self,path):
                    return {"batch-000001-aaaaaaaaaaaa.zip":{"sha":"bad"}}
                def get(self,path):
                    return b"not a zip"
            with self.assertRaisesRegex(s.SafeStop,"SHA不一致"):
                j.restore(GH(),"main_experiment/runs/"+j.run)

    def test_saved_run_path_isolated(self):
        r=s.source_run_id(s.MODEL_DEFAULT)
        self.assertTrue(r.startswith("v0100-cue06-local-"))
        self.assertNotEqual(r,s.SOURCE_RUN)
        intent,result=s.artifact_paths(r,s.groups(PAIR["pair_id"])[0])
        self.assertIn("/intents/",intent)
        self.assertIn("/checkpoints/",result)

if __name__=="__main__":
    unittest.main()
