import copy
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from main_experiment.common.checkpoint import Checkpoint
from main_experiment.common.batch_api_client import ManagedAPI,make_request
from main_experiment.common.batch_scheduler import BatchScheduler
from main_experiment.common.phase1_runtime import Phase1
from main_experiment.common.rate_limit import RateLimiter
from main_experiment.common.standard_limit import StandardLimiter
from main_experiment.common.transport_policy import (LEGACY_CODE,verify_legacy_science,
    record_transport,convert_unsent_standard,select_route)
from test_common import FakeStorage
from test_batch_api import FakeAPI

STEP="02_probe_text_generation"
NEW="1"*40

class TransportTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root=Path(self.tmp.name)
        self.storage=FakeStorage(RateLimiter(root/"github",confirmed_idle=True))
        self.cp=Checkpoint(self.storage,"tech",code_commit=LEGACY_CODE,config_sha256="config")
        self.std=StandardLimiter(root/"std",confirmed_idle=True)
        self.provider=FakeAPI()
        self.api=ManagedAPI(self.provider,self.cp,budget_usd=1,standard_limiter=self.std)
    def req(self,cid):
        return make_request(cid,"Test",max_output_tokens=100,input_token_upper_bound=100)
    def test_science_blobs_protect_legacy_runs_on_new_main(self):
        # New v0.100 source deliberately differs. Do not update legacy hashes.
        # Legacy upgrades remain forbidden on this checkout.
        with self.assertRaisesRegex(RuntimeError,"旧版から変更|旧版と不一致"):
            verify_legacy_science()
        with self.assertRaisesRegex(RuntimeError,"旧版から変更|旧版と不一致"):
            record_transport(self.cp,step=STEP,mode="batch",new_code=NEW,initial_mode="standard",allow_upgrade=True)
        self.assertEqual(self.cp.manifest["code_commit"],LEGACY_CODE)
    def test_migration_preserves_results_and_rejects_old_code(self):
        self.api.prepare("old",STEP,[self.req("a")],mode="standard")
        self.api.submit("old")
        old=copy.deepcopy(self.cp.manifest)
        with self.assertRaises(RuntimeError):
            record_transport(self.cp,step=STEP,mode="batch",new_code=NEW,initial_mode="standard")
        # Test historical migration mechanics only, with a simulated verified legacy checkout.
        with patch("main_experiment.common.transport_policy.verify_legacy_science"):
            self.assertTrue(record_transport(self.cp,step=STEP,mode="batch",new_code=NEW,initial_mode="standard",allow_upgrade=True))
        self.assertEqual(self.cp.manifest["api_jobs"],old["api_jobs"])
        for k,v in old["chunks"].items():
            self.assertEqual(self.cp.manifest["chunks"][k],v)
        self.assertEqual(self.cp.manifest["code_commit"],NEW)
        self.assertTrue(self.cp.verify("transport-policy-0001"))
        self.assertEqual(self.cp.manifest["transport_policy"][STEP],"batch")
        with self.assertRaisesRegex(RuntimeError,"identity mismatch"):
            Checkpoint(self.storage,"tech",code_commit=LEGACY_CODE,config_sha256="config")
        reopened=Checkpoint(self.storage,"tech",code_commit=NEW,config_sha256="config")
        self.assertFalse(record_transport(reopened,step=STEP,mode="batch",new_code=NEW,initial_mode="standard"))
        self.assertEqual(self.api.results("old")[0]["text"],"result")
    def test_wrong_step_and_unknown_job_refuse_upgrade(self):
        with self.assertRaises(RuntimeError):
            record_transport(self.cp,step="01_concept_candidates",mode="batch",new_code=NEW,initial_mode="standard",allow_upgrade=True)
        self.api.prepare("old",STEP,[self.req("a")],mode="standard")
        self.provider.responses.create=lambda **kw: (_ for _ in ()).throw(TimeoutError())
        with self.assertRaises(RuntimeError): self.api.submit("old")
        # Even a historically verified checkout must refuse unknown paid jobs.
        with patch("main_experiment.common.transport_policy.verify_legacy_science"):
            with self.assertRaisesRegex(RuntimeError,"結果不明"):
                record_transport(self.cp,step=STEP,mode="batch",new_code=NEW,initial_mode="standard",allow_upgrade=True)
        self.assertEqual(self.cp.manifest["code_commit"],LEGACY_CODE)
    def test_prepared_conversion_and_resume(self):
        old=self.api.prepare("old",STEP,[self.req("a")],mode="standard")
        new=convert_unsent_standard(self.api,"old")
        self.assertEqual(new["request_ids"],old["request_ids"])
        self.assertEqual(new["input_sha256"],old["input_sha256"])
        self.assertEqual(new["input_path"],old["input_path"])
        self.assertAlmostEqual(new["reserved_usd"],old["reserved_usd"]/2)
        self.assertEqual(self.provider.standard_calls,0)
        self.assertEqual(new["mode"],"batch")
        self.assertTrue(self.cp.verify("api-old-0002"))
        self.api.submit("old");self.api.submit("old")
        self.assertEqual(self.provider.creates,1)
        with self.assertRaises(RuntimeError): convert_unsent_standard(self.api,"old")
    def test_dispatch_only_unsubmitted_ids(self):
        self.api.prepare("old",STEP,[self.req("a")],mode="standard")
        self.api.submit("old")
        self.api.prepare("prepared",STEP,[self.req("b")],mode="standard")
        s=BatchScheduler(self.api,queued_input_token_limit=200000)
        p=Phase1(self.cp,self.api,s,STEP,"batch");p.start()
        self.assertEqual(p.result("a","Test",100),"result")
        self.assertIsNone(p.result("b","Test",100))
        self.assertIsNone(p.result("c","Test",100))
        p.dispatch()
        self.assertEqual(self.provider.standard_calls,1)
        self.assertEqual(self.provider.creates,2)
        self.assertEqual(self.api.jobs["old"]["mode"],"standard")
        self.assertEqual(self.api.jobs["prepared"]["mode"],"batch")
        ids=[cid for job in self.api.jobs.values() for cid in job["request_ids"]]
        self.assertCountEqual(ids,["a","b","c"])
        p.start();p.result("c","Test",100);p.dispatch()
        self.assertEqual(self.provider.creates,2)
    def test_auto_uses_batch_when_daily_remaining_insufficient(self):
        self.assertEqual(select_route("auto",self.std,2),"standard")
        for _ in range(49):
            self.std.events.append([self.std.clock()-120,100])
        self.assertEqual(select_route("auto",self.std,2),"batch")
        self.assertEqual(select_route("auto",self.std,1),"standard")
        self.assertEqual(select_route("batch",None,1),"batch")
    def test_distinct_step_policies(self):
        record_transport(self.cp,step="01_concept_candidates",mode="standard",new_code=LEGACY_CODE,initial_mode="standard")
        record_transport(self.cp,step=STEP,mode="batch",new_code=LEGACY_CODE,initial_mode="standard")
        self.assertEqual(self.cp.manifest["transport_policy"],{"01_concept_candidates":"standard",STEP:"batch"})
