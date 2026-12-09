"""Offline unit tests only: no provider calls."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from main_experiment.common.validation import select_config_profile
from main_experiment.common.background_api import BackgroundAPI,BackgroundScheduler
from main_experiment.common.batch_api_client import make_request
from main_experiment.common.checkpoint import Checkpoint
from main_experiment.common.rate_limit import RateLimiter
from test_common import FakeStorage

STEP="01_concept_candidates"
class Provider:
    def __init__(self):
        self.sent=0
        self.objects={}
        self.lose=False
        self.responses=SimpleNamespace(create=self.create,retrieve=lambda rid:self.objects[rid],
            input_tokens=SimpleNamespace(count=lambda **kw:SimpleNamespace(input_tokens=8)))
    def with_options(self,**kw): return self
    def create(self,**kw):
        assert kw["background"] is True and kw["service_tier"]=="default"
        assert kw["extra_body"]["background_options"]["completion_window"]=="2h"
        self.sent+=1
        rid="resp-"+str(self.sent)
        self.objects[rid]={"id":rid,"metadata":kw["metadata"],"status":"queued","service_tier":"default"}
        if self.lose: raise TimeoutError()
        return self.objects[rid]
    def finish(self,rid):
        self.objects[rid].update(status="completed",usage={"input_tokens":8,"output_tokens":10},
            output=[{"type":"message","content":[{"type":"output_text","text":"result"}]}])

class BackgroundTests(unittest.TestCase):
    def setUp(self):
        select_config_profile("v0100")
        self.addCleanup(select_config_profile,"legacy")
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.storage=FakeStorage(RateLimiter(Path(tmp.name)/"ledger",confirmed_idle=True))
        self.provider=Provider()
        self.cp=Checkpoint(self.storage,"v0100-bg-test",code_commit="abc",config_sha256="def")
    def manager(self):
        return BackgroundAPI(self.provider,self.cp,budget_usd=1)
    def request(self,cid):
        return make_request(cid,"Test",max_output_tokens=100,input_token_upper_bound=100)
    def test_queue_collect_and_refill(self):
        m=self.manager()
        s=BackgroundScheduler(m,queued_input_token_limit=1000,external_queued_tokens=400)
        # cap 500; each request reserves 260. Only one may be active.
        s.fill(STEP,[self.request("a"),self.request("b")])
        self.assertEqual(self.provider.sent,1)
        self.assertEqual(s.snapshot()["provider_queued"],1)
        jid=next(iter(m.jobs))
        self.assertEqual(m.jobs[jid]["input_count_details"]["a"]["official"],8)
        self.provider.finish("resp-1")
        s.last_poll.clear()
        s.tick()
        self.assertEqual(m.results(jid)[0]["text"],"result")
        self.assertAlmostEqual(m.jobs[jid]["estimated_usd"],(8*.07+10*.35)/1e6)
        s.fill(STEP,[self.request("b")])
        self.assertEqual(self.provider.sent,2)
    def test_lost_response_never_resends(self):
        m=self.manager()
        m.prepare_one("bg-1",STEP,self.request("a"))
        self.provider.lose=True
        with self.assertRaisesRegex(RuntimeError,"送信結果不明"):
            m.submit("bg-1")
        self.cp=Checkpoint(self.storage,"v0100-bg-test",code_commit="abc",config_sha256="def")
        m=self.manager()
        s=BackgroundScheduler(m,queued_input_token_limit=200000,external_queued_tokens=40000)
        s.fill(STEP,[self.request("b")])
        self.assertEqual(self.provider.sent,1)
        self.assertEqual(m.jobs["bg-1"]["status"],"submitting")
        self.provider.finish("resp-1")
        m.attach_response("bg-1","resp-1")
        self.assertEqual(m.results("bg-1")[0]["status"],"success")
        self.assertEqual(self.provider.sent,1)
