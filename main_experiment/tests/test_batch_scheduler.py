import tempfile
import unittest
from pathlib import Path
from copy import deepcopy
from main_experiment.common.batch_scheduler import BatchScheduler
from main_experiment.common.batch_api_client import ManagedAPI, make_request
from main_experiment.common.checkpoint import Checkpoint
from main_experiment.common.rate_limit import RateLimiter
from main_experiment.common.validation import config
from test_batch_api import FakeAPI
from test_common import FakeStorage

class SchedulerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.storage=FakeStorage(RateLimiter(Path(self.tmp.name)/"ledger",confirmed_idle=True))
        self.api=FakeAPI()
        self.now=1000.
        self.cp=Checkpoint(self.storage,"parallel",code_commit="abc",config_sha256="def")
        self.settings=deepcopy(config("api"))
        self.settings["batch"]["max_requests"]=2
        self.manager=ManagedAPI(self.api,self.cp,budget_usd=1,settings=self.settings)
    def scheduler(self,limit=10000,max_active=2):
        return BatchScheduler(self.manager,queued_input_token_limit=limit,
                              max_active_batches=max_active,clock=lambda:self.now)
    def requests(self,n):
        return [make_request(f"r{i}","Test",max_output_tokens=100,input_token_upper_bound=100) for i in range(n)]
    def finish(self,j):
        job=self.manager.jobs[j]
        self.api.finish(job["batch_id"],[{"custom_id":cid,"response":{"status_code":200,"body":self.api.body()}} for cid in job["request_ids"]])
    def test_parallel_slots_and_resume(self):
        q=self.scheduler()
        ids=q.enqueue("gen","02_probe_text_generation",self.requests(6))["job_ids"]
        self.assertEqual(len(ids),3)
        tick=q.tick()
        self.assertEqual(tick["submitted"],ids[:2])
        self.assertEqual(q.snapshot()["active"],2)
        self.assertEqual(self.api.creates,2)
        self.assertEqual(q.tick()["submitted"],[])
        self.assertEqual(q.tick()["polled"],[])
        # 新Colabでmanifestを復元しても同じBatchを再送しない。
        self.cp=Checkpoint(self.storage,"parallel",code_commit="abc",config_sha256="def")
        self.manager=ManagedAPI(self.api,self.cp,budget_usd=1,settings=self.settings)
        q=self.scheduler()
        self.assertEqual(q.enqueue("gen","02_probe_text_generation",self.requests(6))["job_ids"],ids)
        self.finish(ids[0])
        result=q.tick()
        self.assertEqual(result["collected"],[ids[0]])
        self.assertEqual(result["submitted"],[ids[2]])
        self.assertEqual(self.api.creates,3)
        self.assertEqual(q.snapshot()["active"],2)
    def test_token_cap(self):
        q=self.scheduler(limit=1000,max_active=10)  # local cap 800; 2*260=520
        ids=q.enqueue("gen","06_cue_generation",self.requests(6))["job_ids"]
        q.tick()
        self.assertEqual(q.snapshot()["active"],1)
        self.assertEqual(self.api.creates,1)
        self.assertEqual(q.snapshot()["available_input_upper"],280)
        self.finish(ids[0]);self.now+=301
        self.assertEqual(q.tick()["submitted"],[ids[1]])
    def test_dependency_gate(self):
        q=self.scheduler()
        result=q.enqueue("audit","07_cue_selection",self.requests(1),required_chunks=["generated"])
        self.assertEqual(result["status"],"waiting_dependencies")
        self.assertEqual(self.manager.jobs,{})
        self.cp.save("generated","06_cue_generation",{"data.json":b"{}"},units=1)
        self.assertEqual(q.enqueue("audit","07_cue_selection",self.requests(1),required_chunks=["generated"])["status"],"queued")
    def test_ambiguous_blocks_submission(self):
        q=self.scheduler()
        q.enqueue("gen","06_cue_generation",self.requests(4))
        self.api.lose_create=True
        with self.assertRaises(RuntimeError): q.tick()
        self.assertEqual(self.api.creates,1)
        self.assertIn("manual_reconciliation_required",q.tick()["blocked"])
        self.assertEqual(self.api.creates,1)
    def test_github_reserve(self):
        q=self.scheduler()
        q.enqueue("gen","06_cue_generation",self.requests(2))
        for _ in range(400): self.storage.limiter.acquire()
        self.assertIn("github_submit_capacity",q.tick()["blocked"])
        self.assertEqual(self.api.creates,0)
    def test_explicit_limit(self):
        with self.assertRaises(ValueError): self.scheduler(limit=None)
        with self.assertRaises(ValueError): self.scheduler(max_active=11)

    def test_shard_target_and_external_tokens(self):
        self.manager.settings["batch"]["max_requests"]=500
        self.manager.settings["batch"]["parallel"]["target_input_tokens_per_batch"]=20000
        q=self.scheduler(limit=200000,max_active=10)
        req=[make_request(f"long{i}","Test",max_output_tokens=100,input_token_upper_bound=5000) for i in range(20)]
        ids=q.enqueue("balanced","06_cue_generation",req)["job_ids"]
        self.assertEqual(len(ids),5)
        self.assertEqual(q.snapshot()["target_input_tokens_per_batch"],20000)
        self.assertEqual(q.tick()["submitted"],ids)
        self.assertEqual(q.snapshot()["active_input_upper"],100000)
        # 外部キュー量の変動は分割IDを変えない。
        q=BatchScheduler(self.manager,queued_input_token_limit=200000,max_active_batches=10,external_queued_tokens=50000)
        self.assertEqual(q.enqueue("balanced","06_cue_generation",req)["job_ids"],ids)
        self.assertEqual(q.snapshot()["local_token_cap"],110000)
