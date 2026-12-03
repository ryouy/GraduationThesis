import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from main_experiment.common.auto_runner import run_automatic
from main_experiment.common.rate_limit import RateLimiter, RateLimitError, prepare_github_session
from main_experiment.common.checkpoint import Checkpoint
from main_experiment.common.github_storage import HeadConflict,git_blob_sha
from test_common import FakeStorage
from test_batch_api import FakeAPI
from main_experiment.common.batch_api_client import ManagedAPI,make_request
from main_experiment.common.batch_scheduler import BatchScheduler

class ExternalStorage(FakeStorage):
    def __init__(self,limiter):
        super().__init__(limiter)
        self.history={self.revision:dict(self.data)}
        self.change=None
    def tree_blobs(self,ref):
        return {k:git_blob_sha(v) for k,v in self.history[ref].items()}
    def commit_batch(self,files,*,expected_head,message):
        if self.change:
            self.data.update(self.change);self.change=None
            self.revision="external-"+str(len(self.history))
            self.history[self.revision]=dict(self.data)
            raise HeadConflict("external edit")
        rev=super().commit_batch(files,expected_head=expected_head,message=message)
        self.history[rev]=dict(self.data)
        return rev

class AutoTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.now=10000.
        self.ledger=Path(self.tmp.name)/"ledger"
        self.limiter=RateLimiter(self.ledger,confirmed_idle=True,clock=lambda:self.now)
    def test_rebase_external_notebook_and_preserve_readme(self):
        s=ExternalStorage(self.limiter)
        cp=Checkpoint(s,"demo",code_commit="a",config_sha256="b")
        s.change={"notebook.ipynb":b"user edit","README.md":s.data["README.md"]+b"\nNew paragraph"}
        cp.save("one","01_concept_candidates",{"data.json":b"{}"})
        self.assertIn(b"New paragraph",s.data["README.md"])
        self.assertEqual(s.data["notebook.ipynb"],b"user edit")
        self.assertTrue(cp.verify("one"))
    def test_rebase_rejects_same_run_change(self):
        s=ExternalStorage(self.limiter)
        cp=Checkpoint(s,"demo",code_commit="a",config_sha256="b")
        s.change={cp.root+"/other.json":b"external data"}
        with self.assertRaisesRegex(RuntimeError,"同一run"):
            cp.save("one","01_concept_candidates",{"data.json":b"{}"})
        self.assertNotIn("one",cp.manifest["chunks"])
    def test_rebase_during_api_intent_does_not_duplicate(self):
        s=ExternalStorage(self.limiter)
        cp=Checkpoint(s,"demo",code_commit="a",config_sha256="b")
        api=FakeAPI()
        m=ManagedAPI(api,cp,budget_usd=1)
        req=make_request("one","Test",max_output_tokens=100,input_token_upper_bound=100)
        m.prepare("job","01_concept_candidates",[req],mode="batch")
        s.change={"notebook.ipynb":b"edited"}
        m.submit("job")
        self.assertEqual(api.creates,1)
        self.assertEqual(m.jobs["job"]["event"],5)
        resumed=ManagedAPI(api,Checkpoint(s,"demo",code_commit="a",config_sha256="b"),budget_usd=1)
        resumed.submit("job")
        self.assertEqual(api.creates,1)
    def fake_phase(self):
        q={"active":1,"queued":0,"collected":0,"ambiguous_ids":[],"available_input_upper":100}
        return SimpleNamespace(scheduler=SimpleNamespace(snapshot=lambda:q),
                               cp=SimpleNamespace(storage=SimpleNamespace(limiter=self.limiter),manifest={}),
                               blocked=[])
    def test_loop_stops_on_completion(self):
        p=self.fake_phase();calls=[];sleeps=[]
        def tick():
            calls.append(1)
            return {"progress":{"status":"completed" if len(calls)==3 else "running","target":2,"counts":{"x_ranked":len(calls)-1}}}
        r=run_automatic(p,tick,sleep=sleeps.append,emit=lambda _:None)
        self.assertEqual(r["progress"]["status"],"completed")
        self.assertEqual(sleeps,[300,300])
    def test_loop_stops_for_human_audit(self):
        r=run_automatic(self.fake_phase(),lambda:{"progress":{"status":"audit_wait","counts":{"human_wait":2}}},
                        sleep=lambda _:self.fail("should stop"),emit=lambda _:None)
        self.assertEqual(r["progress"]["status"],"audit_wait")
    def test_loop_waits_for_rolling_rate_limit(self):
        for _ in range(450):
            self.limiter.acquire()
        delays=[]
        def sleep(n):
            delays.append(n);self.now+=n+1
        def tick():
            self.limiter.require_capacity()
            return {"progress":{"status":"completed","counts":{}}}
        run_automatic(self.fake_phase(),tick,sleep=sleep,emit=lambda _:None)
        self.assertEqual(delays,[3600])
    def test_initial_wait_is_opt_in(self):
        path=Path(self.tmp.name)/"cold"
        delays=[]
        def sleep(n):
            delays.append(n);self.now+=n
        s=prepare_github_session(path,clock=lambda:self.now,ask=lambda _:"n",wait=True,sleep=sleep)
        self.assertEqual(delays,[3601])
        self.assertEqual(s["used_last_hour"],0)

    def test_standard_continues_without_batch_sleep(self):
        p=self.fake_phase();p.mode="standard"
        calls=[];sleeps=[]
        def tick():
            calls.append(1)
            return {"progress":{"status":"completed" if len(calls)==3 else "running","counts":{}},
                    "api":{"standard_completed":["a"],"standard_wait_seconds":0}}
        run_automatic(p,tick,sleep=sleeps.append,emit=lambda _:None)
        self.assertEqual(len(calls),3)
        self.assertEqual(sleeps,[])
    def test_standard_waits_only_for_required_capacity(self):
        p=self.fake_phase();p.mode="standard";calls=[];sleeps=[]
        def tick():
            calls.append(1)
            return {"progress":{"status":"completed" if len(calls)==2 else "running","counts":{}},
                    "api":{"standard_completed":[],"standard_wait_seconds":45}}
        run_automatic(p,tick,sleep=sleeps.append,emit=lambda _:None)
        self.assertEqual(sleeps,[45])
