"""Offline regression tests: fake Responses API, real SQLite and native Git."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock
from types import SimpleNamespace

from main_experiment.common.validation import config_digest, select_config_profile
from main_experiment.common.checkpoint import Checkpoint
from main_experiment.common.local_storage import LocalStorage, SyncError
from main_experiment.common.background_api import BackgroundAPI, BackgroundScheduler, MAIN_RUN
from main_experiment.common.batch_api_client import make_request
from main_experiment.common.production_resilience import OLD, APPROVAL, CAPACITY_OLD, CAPACITY_APPROVAL, migrate, upgraded
from main_experiment.common.phase1_runtime import is_m019_migrated, open_phase

STEP="02_probe_text_generation"
CODE="a"*40

class HTTPError(Exception):
    def __init__(self,status):
        self.status_code=status

class Client:
    def __init__(self,remote_manifest):
        self.responses=self
        self.remote_manifest=remote_manifest
        self.create_calls=0
        self.retrieve_calls=[]
        self.objects={}
        self.failures={}
        self.lost_response=False

    def with_options(self,**kwargs):
        return self

    def create(self,*,metadata,**kwargs):
        self.create_calls+=1
        remote=self.remote_manifest()["api_jobs"][metadata["job_id"]]
        assert remote["status"]=="submitting" and remote["input_sha256"]==metadata["input_sha256"]
        assert remote["reserved_usd"]>0
        rid="resp_"+metadata["job_id"]
        result={"id":rid,"metadata":metadata,"status":"queued"}
        self.objects[rid]=result
        if self.lost_response:
            raise OSError("lost reply after accepted POST")
        return result.copy()

    def retrieve(self,rid):
        self.retrieve_calls.append(rid)
        failures=self.failures.get(rid,[])
        if failures:
            raise HTTPError(failures.pop(0))
        return {**self.objects[rid],"status":"completed","service_tier":"default",
                "usage":{"input_tokens":5,"output_tokens":5},
                "output":[{"type":"message","content":[{"type":"output_text","text":"ok"}]}]}

class ResilienceTest(unittest.TestCase):
    def setUp(self):
        select_config_profile("v0100")
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir=Path(self.tmp.name)
        self.remote=self.dir/"remote.git"
        seed=self.dir/"seed"
        subprocess.run(["git","init","--bare",str(self.remote)],check=True,capture_output=True)
        subprocess.run(["git","init","-b","main",str(seed)],check=True,capture_output=True)
        (seed/"README.md").write_text("test\n")
        for command in (["add","README.md"],["-c","user.name=Test","-c","user.email=test@example.invalid","commit","-m","seed"],["push",str(self.remote),"main"]):
            subprocess.run(["git","-C",str(seed),*command],check=True,capture_output=True)
        p=patch("main_experiment.common.local_storage.progress_files",return_value={})
        p.start();self.addCleanup(p.stop)
        self.school=self.storage("school")
        self.school.claim()
        self.cp=self.checkpoint(self.school)
        self.client=Client(self.remote_manifest)
        self.api=BackgroundAPI(self.client,self.cp,budget_usd=20)

    def storage(self,name,takeover=False):
        s=LocalStorage(self.dir/name,"test/repo",None,SimpleNamespace(snapshot=lambda:{}),
                       MAIN_RUN,remote=str(self.remote),takeover=takeover)
        self.addCleanup(s.close)
        return s

    def checkpoint(self,s):
        return Checkpoint(s,MAIN_RUN,code_commit=CODE,config_sha256=config_digest(),mode="main")

    def remote_manifest(self):
        raw=subprocess.check_output(["git","--git-dir="+str(self.remote),"show","main:"+self.cp.path])
        return json.loads(raw)

    def prepare(self,jid):
        self.api.prepare(jid,STEP,[make_request("req-"+jid,"test",max_output_tokens=100,input_token_upper_bound=300)],mode="background")

    def submit(self,jid):
        self.prepare(jid)
        return self.api.submit(jid)

    def test_get_failure_backoff_does_not_block_other_job(self):
        a=self.submit("a");b=self.submit("b")
        self.client.failures[a["response_id"]]=[503,500]
        now=[1000.]
        with patch("main_experiment.common.background_api.time.time",side_effect=lambda:now[0]):
            scheduler=BackgroundScheduler(self.api,queued_input_token_limit=200000,clock=lambda:now[0],wall_clock=lambda:now[0])
            result=scheduler.tick()
            self.assertEqual(result["collected"],["b"])
            saved=self.api.jobs["a"]
            self.assertEqual(saved["status"],"queued")
            self.assertEqual(saved["response_id"],a["response_id"])
            self.assertEqual(saved["reserved_usd"],a["reserved_usd"])
            self.assertEqual(saved["retrieve_retry_at"],1030)
            self.assertEqual(result["queue"]["retrieve_deferred"],1)
            now[0]=1010;scheduler.tick()
            self.assertEqual(self.client.retrieve_calls.count(a["response_id"]),1)
            now[0]=1030;scheduler.tick()
            self.assertEqual(self.api.jobs["a"]["retrieve_retry_at"],1090)
            now[0]=1090;scheduler.tick()
            self.assertEqual(self.api.jobs["a"]["status"],"collected")
            self.assertNotIn("retrieve_retry_at",self.api.jobs["a"])
        self.assertEqual(self.client.create_calls,2)

    def test_remote_handoff_retains_id_budget_and_fences_old_writer(self):
        a=self.submit("a")
        blocked=self.storage("not-owner")
        with self.assertRaises(SyncError):
            blocked.claim()
        home=self.storage("home",takeover=True)
        home.claim()
        cp=self.checkpoint(home)
        self.assertEqual(cp.manifest,self.remote_manifest())
        self.assertEqual(cp.manifest["api_jobs"]["a"]["response_id"],a["response_id"])
        self.assertEqual(cp.manifest["api_jobs"]["a"]["reserved_usd"],a["reserved_usd"])
        home_api=BackgroundAPI(self.client,cp,budget_usd=20)
        home_api.poll("a")
        self.assertEqual(home_api.jobs["a"]["status"],"collected")
        home.sync(force=True)
        self.prepare("b")
        with self.assertRaises(SyncError):
            self.api.submit("b")
        self.assertEqual(self.client.create_calls,1)
        # Stale writer still has local pending evidence; never discard it.
        with self.assertRaises(SyncError):
            self.storage("school",takeover=True)
        self.assertGreater(self.school.pending_count(),0)

    def test_accepted_post_missing_id_never_recreated_on_home_mac(self):
        self.prepare("a");self.client.lost_response=True
        with self.assertRaisesRegex(RuntimeError,"自動再送しない"):
            self.api.submit("a")
        self.assertEqual(self.remote_manifest()["api_jobs"]["a"]["status"],"submitting")
        home=self.storage("home",takeover=True);home.claim()
        other=BackgroundAPI(self.client,self.checkpoint(home),budget_usd=20)
        with self.assertRaises(RuntimeError):
            other.submit("a")
        result=BackgroundScheduler(other,queued_input_token_limit=200000).fill(STEP,[])
        self.assertIn("manual_reconciliation_required",result["blocked"])
        self.assertEqual(self.client.create_calls,1)
        # Recovery only with the original Response ID and verified metadata.
        other.attach_response("a","resp_a")
        self.assertEqual(other.jobs["a"]["status"],"collected")
        self.assertEqual(self.client.create_calls,1)

    def test_sync_failure_prevents_paid_post(self):
        self.prepare("a")
        with patch.object(self.school,"sync",side_effect=SyncError("offline")):
            with self.assertRaises(SyncError):
                self.api.submit("a")
        self.assertEqual(self.client.create_calls,0)

    def test_clean_previous_mac_can_take_over_again(self):
        self.submit("a")
        home=self.storage("home",takeover=True);home.claim()
        home_api=BackgroundAPI(self.client,self.checkpoint(home),budget_usd=20)
        home_api.poll("a");home.sync(force=True)
        returning=self.storage("school",takeover=True);returning.claim()
        self.assertEqual(self.checkpoint(returning).manifest["api_jobs"]["a"]["status"],"collected")
        self.assertEqual(self.client.create_calls,1)

    def test_404_preserves_id_and_auth_failure_stops(self):
        a=self.submit("a")
        rid=a["response_id"]
        self.client.failures[rid]=[404,401]
        with patch("main_experiment.common.background_api.time.time",return_value=1000):
            pending=self.api.poll("a")
        self.assertEqual(pending["retrieve_retry_at"],1900)
        self.assertEqual(pending["response_id"],rid)
        with patch("main_experiment.common.background_api.time.time",return_value=1900):
            with self.assertRaises(HTTPError): self.api.poll("a")
        self.assertEqual(self.client.create_calls,1)

    def test_deferred_get_survives_takeover(self):
        a=self.submit("a")
        rid=a["response_id"]
        self.client.failures[rid]=[503]
        with patch("main_experiment.common.background_api.time.time",return_value=1000):
            self.api.poll("a")
        self.school.sync(force=True)
        home=self.storage("home",takeover=True);home.claim()
        other=BackgroundAPI(self.client,self.checkpoint(home),budget_usd=20)
        self.assertEqual(other.jobs["a"]["retrieve_retry_at"],1030)
        with patch("main_experiment.common.background_api.time.time",return_value=1010):
            other.poll("a")
        self.assertEqual(self.client.retrieve_calls,[rid])
        with patch("main_experiment.common.background_api.time.time",return_value=1030):
            other.poll("a")
        self.assertEqual(other.jobs["a"]["status"],"collected")
        self.assertEqual(self.client.create_calls,1)

    def test_transport_migration_preserves_jobs_and_chunks(self):
        self.cp=Checkpoint(self.school,MAIN_RUN,code_commit=OLD,config_sha256=config_digest(),mode="main")
        self.api=BackgroundAPI(self.client,self.cp,budget_usd=20)
        self.cp.publish_progress("01_concept_candidates",{"status":"completed"})
        event={"sequence":1,"step":STEP,"from_code":OLD,"to_code":OLD,"to_mode":"background"}
        self.cp.save_batch([],transport_event=event)
        self.submit("a")
        before=json.loads(json.dumps(self.cp.manifest))
        with patch("main_experiment.common.production_resilience.verify_code"):
            migrate(self.cp,CODE)
        after=self.remote_manifest()
        self.assertTrue(upgraded(after))
        self.assertEqual(after["api_jobs"],before["api_jobs"])
        self.assertEqual(after["api_budget_usd"],before["api_budget_usd"])
        self.assertEqual({k:after["chunks"][k] for k in before["chunks"]},before["chunks"])
        self.assertEqual(after["code_commit"],CODE)
        self.assertEqual(self.client.create_calls,1)

    def test_large_manifest_poll_resume_handoff_and_ordinary_artifact_limit(self):
        job=self.submit("large")
        self.cp.manifest["metrics"]["synthetic_padding"]="x"*10_000_000
        self.api.poll("large")
        self.school.sync(force=True)
        raw=subprocess.check_output(["git","--git-dir="+str(self.remote),"show","main:"+self.cp.path])
        self.assertGreater(len(raw),10_000_000)
        self.assertEqual(self.remote_manifest()["api_jobs"]["large"]["status"],"collected")
        same=self.storage("school")
        same.claim()
        self.assertEqual(self.checkpoint(same).manifest,self.remote_manifest())
        home=self.storage("home",takeover=True)
        home.claim()
        other=self.checkpoint(home)
        self.assertEqual(other.manifest["api_jobs"]["large"]["response_id"],job["response_id"])
        self.assertEqual(self.client.create_calls,1)
        before=home.pending_count()
        with self.assertRaisesRegex(ValueError,"成果物サイズ上限"):
            home.commit_batch({home.root+"/checkpoints/too-large/data.bin":b"x"*10_000_001},
                              expected_head=home.head(),message="reject")
        self.assertEqual(home.pending_count(),before)
        with patch("main_experiment.common.local_storage.FORMAL_MANIFEST_MAX_BYTES",10):
            with self.assertRaisesRegex(ValueError,"成果物サイズ上限"):
                home.commit_batch({home.manifest_path:b"x"*11},expected_head=home.head(),message="reject")
        self.assertEqual(home.pending_count(),before)

    def test_capacity_migration_preserves_large_manifest_and_api_ids(self):
        self.cp=Checkpoint(self.school,MAIN_RUN,code_commit=OLD,config_sha256=config_digest(),mode="main")
        self.api=BackgroundAPI(self.client,self.cp,budget_usd=20)
        self.cp.publish_progress("01_concept_candidates",{"status":"completed"})
        self.cp.save_batch([],transport_event={"sequence":1,"step":STEP,"from_code":OLD,
                           "to_code":CAPACITY_OLD,"to_mode":"background","approval":APPROVAL})
        job=self.submit("capacity")
        self.cp.manifest["metrics"]["synthetic_padding"]="x"*10_000_000
        self.cp.publish_progress(STEP,{"status":"running"})
        before=json.loads(json.dumps(self.cp.manifest))
        with patch("main_experiment.common.production_resilience.verify_code"), patch("main_experiment.common.production_resilience.verify_capacity_code"):
            migrate(self.cp,CODE)
        after=self.remote_manifest()
        self.assertTrue(upgraded(after))
        self.assertEqual(after["transport_history"][-1]["approval"],CAPACITY_APPROVAL)
        self.assertEqual(after["api_jobs"],before["api_jobs"])
        self.assertEqual({k:after["chunks"][k] for k in before["chunks"]},before["chunks"])
        self.assertEqual(after["api_budget_usd"],20)
        self.api.poll("capacity")
        self.assertEqual(self.api.jobs["capacity"]["response_id"],job["response_id"])
        self.assertEqual(self.client.create_calls,1)

class StartupGuardTest(unittest.TestCase):
    def setUp(self):
        select_config_profile("v0100")
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    @staticmethod
    def snapshot(run,mode,code):
        return {"run_id":run,"mode":mode,"code_commit":code,
                "chunks":{"phase1-run-settings":{"step_id":"01_concept_candidates"},"transport-policy-0005":{}},
                "transport_history":[{"sequence":5,"approval":"researcher-02-semantic-retry-20261215"}]}

    def start(self,stored,*,resilience=False):
        storage=Mock()
        storage.read_bytes.return_value=json.dumps(stored).encode()
        storage.claim.side_effect=RuntimeError("CLAIM_REACHED")
        with patch("main_experiment.common.phase1_runtime.LocalStorage",return_value=storage), patch("main_experiment.common.production_resilience.verify_code"):
            return open_phase(run_id=stored["run_id"],code_commit=CODE,step=STEP,mode="background",
                              model_size="0.5B",resume=True,scope={},api_budget=20 if resilience else 1,
                              max_active_batches=10,queue_limit=200000,external_tokens=40000,
                              confirmed_idle=False,ledger_dir=self.tmp.name,github_token="dummy",api_key="dummy",
                              run_mode=stored["mode"],confirm_single_writer=True,resilience_upgrade=resilience)

    def test_formal_sequence_five_does_not_trigger_test_recovery_gate(self):
        formal=self.snapshot(MAIN_RUN,"main",OLD)
        self.assertFalse(is_m019_migrated(formal))
        with self.assertRaisesRegex(RuntimeError,"CLAIM_REACHED"):
            self.start(formal,resilience=True)

    def test_capacity_upgrade_reaches_claim_only_for_approved_old_revision(self):
        formal=self.snapshot(MAIN_RUN,"main",CAPACITY_OLD)
        formal["transport_history"]=[{"approval":APPROVAL,"from_code":OLD,"to_code":CAPACITY_OLD}]
        with patch("main_experiment.common.production_resilience.verify_capacity_code"):
            with self.assertRaisesRegex(RuntimeError,"CLAIM_REACHED"):
                self.start(formal,resilience=True)
        formal["transport_history"]=[]
        with self.assertRaisesRegex(RuntimeError,"元コード・移行履歴"):
            self.start(formal,resilience=True)

    def test_integration_sequence_five_still_requires_saved_only(self):
        integration=self.snapshot("v0100-bg-integration-001","test",CODE)
        self.assertTrue(is_m019_migrated(integration))
        with self.assertRaisesRegex(RuntimeError,"M019 migrated run requires saved-only recovery"):
            self.start(integration)

if __name__=="__main__":
    unittest.main()
