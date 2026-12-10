"""M019 regression: fixed Git snapshot, temporary SQLite, no provider calls."""
import json
import sqlite3
import subprocess
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import Mock, patch
from main_experiment.common import m019_migration as m
from main_experiment.common.checkpoint import Checkpoint
from main_experiment.common.phase1_runtime import Phase1
from main_experiment.common.background_api import BackgroundAPI
from main_experiment.common.validation import sha256, json_bytes
from main_experiment.common.phase1_probe_texts import collect_audit, duplicate_results
from main_experiment.common.response_audit import expected_from_request

TARGET="a"*40
ROOT=Path(__file__).resolve().parents[2]

class SnapshotStorage:
    buffered=True
    claimed=True
    def __init__(self, folder):
        self.db=sqlite3.connect(str(Path(folder)/"test.sqlite3"))
        self.db.executescript("CREATE TABLE files(path TEXT PRIMARY KEY,data BLOB); CREATE TABLE revision(n INTEGER); INSERT INTO revision VALUES(0);")
        self.root="main_experiment/runs/"+m.RUN
        self.guard=self.root+"/writer.json"
        self.limiter=Mock()
        self.limiter.snapshot.return_value={}
        self.fail=False
        self.tamper={}
    def head(self):
        return str(self.db.execute("SELECT n FROM revision").fetchone()[0])
    def _get(self,k):
        return {"base":m.SOURCE,"owner":json.loads(self._read_git(m.SOURCE,self.guard))["owner"]}[k]
    def pending_count(self):
        return self.db.execute("SELECT count(*) FROM files").fetchone()[0]
    def _read_git(self,ref,path):
        return subprocess.check_output(["git","-C",str(ROOT),"show",ref+":"+path])
    def read_bytes(self,path,**kwargs):
        if path in self.tamper: return self.tamper[path]
        row=self.db.execute("SELECT data FROM files WHERE path=?",(path,)).fetchone()
        return row[0] if row else self._read_git(m.SOURCE,path)
    def verify_git(self,a,ref):
        raw=self.read_bytes(a["path"])
        return len(raw)==a["bytes"] and sha256(raw)==a["sha256"]
    def statistics(self):
        return {}
    def commit_batch(self,files,*,expected_head,message):
        if expected_head!=self.head(): raise RuntimeError("head conflict")
        with self.db:
            self.db.executemany("INSERT OR REPLACE INTO files VALUES(?,?)",files.items())
            if self.fail: raise RuntimeError("interruption")
            self.db.execute("UPDATE revision SET n=n+1")
        return self.head()

class M019Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=subprocess.check_output(["git","-C",str(ROOT),"show",m.SOURCE+":main_experiment/runs/"+m.RUN+"/manifest.json"])
        cls.old=m.baseline(cls.raw)
    def setUp(self):
        folder=tempfile.TemporaryDirectory();self.addCleanup(folder.cleanup)
        self.storage=SnapshotStorage(folder.name);self.addCleanup(self.storage.db.close)
        self.config=patch.object(m,"config_digest",return_value=m.CONFIG);self.config.start();self.addCleanup(self.config.stop)
        self.cp=Checkpoint.__new__(Checkpoint)
        self.cp.storage=self.storage;self.cp.root=self.storage.root
        self.cp.path=self.cp.root+"/manifest.json";self.cp.head=self.storage.head()
        self.cp.manifest=deepcopy(self.old)
        self.api=BackgroundAPI(m.SavedOnlyClient(),self.cp,budget_usd=1,settings={"model":"gpt-6-luna","reasoning_effort":"medium"})
        self.api.saved_only=True
        self.p=Phase1(self.cp,self.api,Mock(),m.STEP,"background")
    def migrate(self):
        return m.migrate(self.p,TARGET,approval="M019",approved_target=TARGET,raw=self.raw)
    def test_snapshot_migration_resume_and_saved_response(self):
        self.assertTrue(self.migrate())
        after=self.cp.manifest
        self.assertEqual(after["api_jobs"],self.old["api_jobs"])
        self.assertEqual(after["created_at"],self.old["created_at"])
        self.assertEqual(after["metrics"]["api_usd"],self.old["metrics"]["api_usd"])
        self.assertEqual(after["metrics"]["api_reserved_usd"],self.old["metrics"]["api_reserved_usd"])
        self.assertEqual(after["api_budget_usd"],1)
        self.assertNotIn("structured-output-policy-v1",after["chunks"])
        self.assertEqual(len(after["chunks"]),len(self.old["chunks"])+3)
        self.assertEqual(after["code_commit"],TARGET)
        self.assertEqual(self.p.get(m.ACTIVATION),m.activation(TARGET))
        # Recreate the phase and checkpoint from the persisted SQLite state.
        self.cp.manifest=json.loads(self.storage.read_bytes(self.cp.path))
        p=Phase1(self.cp,self.api,Mock(),m.STEP,"background")
        self.assertFalse(m.migrate(p,TARGET,approval="M019",approved_target=TARGET,raw=self.raw))
        self.assertTrue(p.saved_only)
        p.start()
        entry=next(e for e in m.INITIAL["entries"] if e["approval_id"]=="M017")
        jid=entry["evidence"].split(":")[1]
        j=after["api_jobs"][jid]
        body=json.loads(self.storage.read_bytes(j["input_path"]))["body"]
        _,ids=expected_from_request(entry["kind"],body["input"])
        rows=[{"id":i} for i in ids]
        result=collect_audit(p,"m019-test-result",entry["request_id"],body["input"],duplicate_results,rows,body["max_output_tokens"])
        p.flush()
        self.assertEqual(collect_audit(p,"m019-test-result",entry["request_id"],body["input"],duplicate_results,rows,body["max_output_tokens"]),result)
        self.assertIsNone(p.result("new-request","new input"))
        self.assertFalse(p.wanted)
        self.assertEqual(p.dispatch()["submitted"],[])
        p.scheduler.tick.assert_not_called()
    def test_fixed_sha_mismatch(self):
        self.cp.manifest["code_commit"]="b"*40
        with self.assertRaises(RuntimeError): self.migrate()
    def test_unapproved_job(self):
        self.cp.manifest["api_jobs"]["foreign"]={}
        with self.assertRaises(RuntimeError): self.migrate()
    def test_budget_mismatch(self):
        self.cp.manifest["metrics"]["api_usd"]=0
        with self.assertRaises(RuntimeError): self.migrate()
    def test_raw_tamper(self):
        j=next(iter(self.old["api_jobs"].values()))
        c=self.old["chunks"][f"api-{j['job_id']}-{j['event']:04d}"]
        path=next(a["path"] for a in c["artifacts"] if "/output-" in a["path"])
        self.storage.tamper[path]=b"changed"
        with self.assertRaises(RuntimeError): self.migrate()
    def test_pending_diff(self):
        self.storage.db.execute("INSERT INTO files VALUES('unexpected',X'00')")
        with self.assertRaises(RuntimeError): self.migrate()
    def test_provider_disabled(self):
        for method,args in [("prepare_one",("j","s",{})),("prepare",("j","s",[])),("submit",("j",)),("poll",("j",)),("collect",("j",)),("retry_failed",("j","k")),("attach_response",("j","r"))]:
            with self.subTest(method=method),self.assertRaises(RuntimeError):
                getattr(self.api,method)(*args)
        with self.assertRaises(RuntimeError): self.api.client.responses
    def test_interruption_and_registry_tamper(self):
        self.storage.fail=True
        with self.assertRaises(RuntimeError): self.migrate()
        self.assertEqual(self.storage.pending_count(),0)
        self.assertEqual(self.cp.manifest,self.old)
        self.storage.fail=False
        self.assertTrue(self.migrate())
        path=self.cp.root+"/checkpoints/"+m.REGISTRY+"/data.json"
        self.storage.tamper[path]=b"{}"
        with self.assertRaises(RuntimeError): m.resume(self.p,TARGET)

    def test_m020_requires_offline_result_and_explicit_approval(self):
        self.assertTrue(self.migrate())
        with self.assertRaises(RuntimeError):
            m.authorize_execution(self.p,TARGET,approval="M020-EXECUTE")
        self.p.start()
        self.p.result("new-request","new input")
        result={"api":self.p.dispatch(),"progress":{"status":"running","errors":list(self.p.blocked)}}
        m.record_recovery(self.p,result)
        with self.assertRaises(RuntimeError):
            m.authorize_execution(self.p,TARGET,approval="M020")
        self.assertEqual(m.authorize_execution(self.p,TARGET,approval="M020-EXECUTE")["approval_id"],"M020-EXECUTE")
        self.assertTrue(self.api.saved_only)
        self.assertEqual(self.cp.manifest["created_at"],self.old["created_at"])
        self.assertEqual(self.cp.manifest["api_jobs"],self.old["api_jobs"])

    def test_m020_elapsed_time_not_a_gate(self):
        from datetime import datetime, timedelta, timezone
        p=Phase1(self.cp,self.api,Mock(),m.STEP,"background")
        p.scheduler.snapshot.return_value={"ambiguous_ids":[]}
        p.scheduler.fill.return_value={"submitted":[]}
        for hours in (19,20,24,48):
            with self.subTest(hours=hours):
                self.cp.manifest["created_at"]=(datetime.now(timezone.utc)-timedelta(hours=hours)).isoformat()
                p.saved_only=False
                p.dispatch()
                p.scheduler.fill.assert_called_with(m.STEP,[])
                p.scheduler.fill.reset_mock()
                p.saved_only=True
                self.assertEqual(p.dispatch()["submitted"],[])
                p.scheduler.fill.assert_not_called()
        p.saved_only=False
        p.blocked=["quality stop"]
        p.dispatch()
        p.scheduler.fill.assert_not_called()

    def test_human_audit_boundary_from_actual_post_recovery_snapshot(self):
        raw=self.storage._read_git(m.REPAIR_SOURCE,self.cp.path)
        old=json.loads(raw)
        # Same temporary transactional adapter; read baseline artifacts from the
        # actual post-recovery Git snapshot rather than the pre-M019 snapshot.
        original_read=self.storage._read_git
        self.storage._read_git=lambda ref,path: original_read(m.REPAIR_SOURCE,path)
        self.cp.manifest=deepcopy(old)
        self.assertTrue(m.repair_migrated_run(self.p,TARGET,approved_target=TARGET,raw=raw))
        self.assertEqual(self.cp.manifest["api_jobs"],old["api_jobs"])
        self.assertEqual(self.cp.manifest["created_at"],old["created_at"])
        self.assertTrue(all(self.cp.manifest["chunks"][k]==v for k,v in old["chunks"].items()))
        self.assertEqual(len(self.cp.manifest["transport_history"]),6)
        self.assertFalse(m.repair_migrated_run(self.p,TARGET,approved_target=TARGET,raw=raw))
        self.p.start()
        progress=deepcopy(old["steps"][m.STEP])
        result={"api":self.p.dispatch(),"progress":progress}
        rec=m.record_recovery(self.p,result)
        self.assertEqual(rec["boundary"],"human_audit")
        self.assertEqual(rec["human_wait"],13)
        self.assertEqual(rec["new_requests"],[])
        self.assertEqual(m.record_recovery(self.p,result),rec)
        self.assertEqual(m.authorize_execution(self.p,TARGET,approval="M020-EXECUTE")["approval_id"],"M020-EXECUTE")
        self.assertTrue(self.api.saved_only)
        self.p.scheduler.tick.assert_not_called()

    def test_human_audit_boundary_rejects_error_or_uncommitted_progress(self):
        self.assertTrue(self.migrate())
        self.p.start()
        progress={"status":"audit_wait","counts":{"human_wait":1,"pair_counts":{"p":{"status":"audit_wait"}}},"errors":[]}
        result={"api":self.p.dispatch(),"progress":progress}
        with self.assertRaises(RuntimeError):
            m.record_recovery(self.p,result)
        self.cp.manifest["steps"][m.STEP]=progress
        self.p.blocked=["semantic quarantine: unexpected"]
        progress["errors"]=list(self.p.blocked)
        with self.assertRaises(RuntimeError):
            m.record_recovery(self.p,result)
        self.assertNotIn(m.RECOVERY,self.cp.manifest["chunks"])
