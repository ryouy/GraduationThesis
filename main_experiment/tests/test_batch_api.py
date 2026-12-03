import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from main_experiment.common.batch_api_client import ManagedAPI, make_request, api_mode
from main_experiment.common.api_client import BudgetExceeded
from main_experiment.common.checkpoint import Checkpoint
from main_experiment.common.standard_limit import StandardLimiter
from main_experiment.common.rate_limit import RateLimiter
from test_common import FakeStorage

class FakeAPI:
    def __init__(self):
        self.files=SimpleNamespace(create=self.create_file,content=self.content)
        self.batches=SimpleNamespace(create=self.create_batch,retrieve=self.retrieve,list=self.list)
        self.responses=SimpleNamespace(create=self.response)
        self.raw={}
        self.objects={}
        self.uploads=0
        self.creates=0
        self.standard_calls=0
        self.lose_create=False
    def with_options(self,**kwargs): return self
    def create_file(self,*,file,purpose):
        self.uploads+=1
        fid="file-"+str(self.uploads)
        self.raw[fid]=file[1]
        return SimpleNamespace(id=fid)
    def content(self,fid): return SimpleNamespace(content=self.raw[fid])
    def create_batch(self,**kwargs):
        self.creates+=1
        bid="batch-"+str(self.creates)
        obj={"id":bid,"status":"in_progress","input_file_id":kwargs["input_file_id"],
             "endpoint":kwargs["endpoint"],"metadata":kwargs["metadata"],
             "request_counts":{"total":2,"completed":0,"failed":0}}
        self.objects[bid]=obj
        if self.lose_create:
            raise TimeoutError()
        return obj
    def retrieve(self,bid): return self.objects[bid]
    def list(self,**kwargs): return list(self.objects.values())
    def response(self,**kwargs):
        self.standard_calls+=1
        return self.body()
    def body(self):
        return {"id":"resp-1","status":"completed","model":"gpt-6-luna",
                "output":[{"type":"message","content":[{"type":"output_text","text":"result"}]}],
                "usage":{"input_tokens":10,"output_tokens":20}}
    def finish(self,bid,rows,errors=()):
        obj=self.objects[bid]
        out=bid+"-out";err=bid+"-err"
        self.raw[out]=b"".join((json.dumps(x)+"\n").encode() for x in rows)
        self.raw[err]=b"".join((json.dumps(x)+"\n").encode() for x in errors)
        obj.update(status="completed",output_file_id=out,error_file_id=err,
                   request_counts={"total":len(rows)+len(errors),"completed":len(rows),"failed":len(errors)})

class BatchTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.storage=FakeStorage(RateLimiter(Path(self.tmp.name)/"ledger",confirmed_idle=True))
        self.api=FakeAPI()
        self.cp=Checkpoint(self.storage,"run",code_commit="abc",config_sha256="def")
    def manager(self,budget=1):
        return ManagedAPI(self.api,self.cp,budget_usd=budget,standard_limiter=StandardLimiter(Path(self.tmp.name)/"standard.json",confirmed_idle=True))
    def req(self,cid):
        return make_request(cid,"Example",max_output_tokens=100,input_token_upper_bound=100)
    def reload(self):
        self.cp=Checkpoint(self.storage,"run",code_commit="abc",config_sha256="def")
        return self.manager()
    def test_modes(self):
        self.assertEqual(api_mode("02_probe_text_generation"),"batch")
        self.assertEqual(api_mode("01_concept_candidates"),"batch")
        with self.assertRaises(ValueError): api_mode("08_main_hidden_states")
    def test_order_resume_retry_and_budget(self):
        m=self.manager()
        step="11_response_evaluation"
        m.prepare("job",step,[self.req("a"),self.req("b")])
        job=m.submit("job")
        bid=job["batch_id"]
        m=self.reload()
        self.assertEqual(m.submit("job")["batch_id"],bid)
        self.assertEqual(self.api.creates,1)
        self.api.finish(bid,[{"custom_id":"b","response":{"status_code":200,"body":self.api.body()},"error":None}],
                         [{"custom_id":"a","response":None,"error":{"code":"batch_expired"}}])
        self.assertEqual(m.poll("job")["status"],"completed")
        done=m.collect("job")
        self.assertEqual(done["successful_ids"],["b"])
        self.assertEqual(done["retryable_ids"],["a"])
        self.assertEqual(done["input_tokens"],10)
        self.assertAlmostEqual(done["estimated_usd"],(10*.05+20*.25)/1e6)
        self.assertGreater(done["reserved_usd"],0)
        self.assertEqual(m.collect("job"),done)
        self.assertEqual([r["custom_id"] for r in m.results("job")],["a","b"])
        self.assertEqual(m.results("job")[1]["text"],"result")
        self.assertEqual(sum(c["units"] for c in self.cp.manifest["chunks"].values()),0)
        with self.assertRaises(ValueError): m.retry_failed("job","bad",ids=["b"])
        retry=m.retry_failed("job","retry",mode="standard")
        self.assertEqual(retry["request_ids"],["a"])
        self.assertEqual(m.submit("retry")["successful_ids"],["a"])
        self.assertEqual(self.api.standard_calls,1)
        self.assertEqual(m.submit("retry")["status"],"collected")
        self.assertEqual(self.api.standard_calls,1)
        self.assertIn("OpenAI API・Batch処理状況",self.storage.data["README.md"].decode())
        usage=self.cp.manifest["metrics"]["api_usage_by_mode"]
        self.assertEqual(usage["batch"]["output_tokens"],20)
        self.assertEqual(usage["standard"]["output_tokens"],20)
        with self.assertRaises(RuntimeError): m.retry_failed("job","duplicate")
    def test_lost_create_recovery(self):
        m=self.manager()
        m.prepare("job","06_cue_generation",[self.req("a")])
        self.api.lose_create=True
        with self.assertRaises(RuntimeError): m.submit("job")
        m=self.reload()
        self.assertEqual(m.submit("job")["batch_id"],"batch-1")
        self.assertEqual(self.api.creates,1)
    def test_missing_and_unknown_ids(self):
        m=self.manager()
        m.prepare("job","02_probe_text_generation",[self.req("a"),self.req("b")])
        bid=m.submit("job")["batch_id"]
        self.api.finish(bid,[{"custom_id":"wrong","response":{"status_code":200,"body":self.api.body()}}])
        m.poll("job")
        with self.assertRaises(RuntimeError): m.collect("job")
        self.api.finish(bid,[{"custom_id":"a","response":{"status_code":200,"body":self.api.body()}}])
        done=m.collect("job")
        self.assertEqual(done["unknown_ids"],["b"])
        with self.assertRaises(ValueError): m.retry_failed("job","bad",ids=["b"])
    def test_budget_and_id_reuse(self):
        m=self.manager(.000001)
        with self.assertRaises(BudgetExceeded): m.prepare("job","02_probe_text_generation",[self.req("a")])
        m=self.manager()
        m.prepare("job","02_probe_text_generation",[self.req("a")])
        with self.assertRaises(RuntimeError): m.prepare("another","02_probe_text_generation",[self.req("a")])
        with self.assertRaises(RuntimeError): self.manager(2)
        self.assertEqual(self.api.creates,0)


    def test_standard_ambiguous_stops(self):
        m=self.manager()
        m.prepare("std","01_concept_candidates",[self.req("a")],mode="standard")
        def lost(**kwargs):
            self.api.standard_calls+=1
            raise TimeoutError()
        self.api.responses.create=lost
        with self.assertRaises(RuntimeError): m.submit("std")
        m=self.reload()
        with self.assertRaises(RuntimeError): m.submit("std")
        self.assertEqual(self.api.standard_calls,1)
        self.assertGreater(self.cp.manifest["metrics"]["api_reserved_usd"],0)

    def test_upload_lost_recovery(self):
        m=self.manager()
        m.prepare("job","06_cue_generation",[self.req("a")])
        original=self.api.files.create
        def lost(**kwargs):
            original(**kwargs)
            raise TimeoutError()
        self.api.files.create=lost
        with self.assertRaises(RuntimeError): m.submit("job")
        m=self.reload()
        with self.assertRaises(RuntimeError): m.submit("job")
        m.attach_file("job","file-1")
        m.submit("job")
        self.assertEqual(self.api.uploads,1)
        self.assertEqual(self.api.creates,1)

    def test_explicit_standard_429_retry(self):
        class Rejected(Exception):
            status_code=429
        m=self.manager()
        m.prepare("std","01_concept_candidates",[self.req("a")],mode="standard")
        self.api.responses.create=lambda **kwargs: (_ for _ in ()).throw(Rejected())
        self.assertEqual(m.submit("std")["retryable_ids"],["a"])
        m.retry_failed("std","std-retry",mode="standard")
        self.api.responses.create=self.api.response
        self.assertEqual(m.submit("std-retry")["successful_ids"],["a"])
