"""M018 C: offline tests only, using fake provider and checkpoint."""
import unittest
from copy import deepcopy
from unittest.mock import Mock
from main_experiment.common.structured_outputs import (
    descriptor,provider_text,checked_descriptor,validate_intent,
    validate_structured_text,enable_new_run,check_policy,POLICY_KEY,upper_bound)
from main_experiment.common.batch_api_client import ManagedAPI,make_request,_jsonl,_rows
from main_experiment.common.phase1_runtime import Phase1,request
from main_experiment.common.api_client import BudgetExceeded
from main_experiment.common.response_validation import ResponseValidationError
from test_batch_api import BatchTests as _BatchFixture

class StructuredOutputTests(unittest.TestCase):
    def setUp(self):
        self.fixture=_BatchFixture()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.m=self.fixture.manager()
        self.p=Phase1(self.fixture.cp,self.m,Mock(),"02_probe_text_generation","batch")
        self.meta=descriptor("probe_generation",count=1)
        self.step="02_probe_text_generation"
    def req(self):
        return make_request("pt-gen","Create exactly 1 description.",max_output_tokens=100,
                            input_token_upper_bound=100,structured=self.meta)
    def enable(self):
        enable_new_run(self.p,approval_id="M018")
    def test_five_schemas(self):
        for kind in ("concept_generation","concept_audit","probe_generation","probe_quality","duplicate_audit"):
            meta=descriptor(kind,count=2) if kind.endswith("generation") else descriptor(kind,ids=["a","b"])
            fmt=provider_text(meta)["format"]
            self.assertEqual(set(fmt),{"type","name","schema","strict"})
            self.assertTrue(fmt["strict"])
            self.assertFalse(fmt["schema"]["additionalProperties"])
            self.assertEqual(checked_descriptor(meta),meta)
    def test_disabled_legacy_body(self):
        r=make_request("a","Example",max_output_tokens=100,input_token_upper_bound=100)
        self.assertEqual(r,{"custom_id":"a","prompt":"Example","max_output_tokens":100,"input_upper":263})
        self.assertEqual(self.m._body(r),{"model":self.m.settings["model"],"input":"Example",
            "reasoning":{"effort":self.m.settings["reasoning_effort"]},"max_output_tokens":100,"store":False})
        self.assertFalse(check_policy(self.fixture.cp))
    def test_gate_and_saved_intent(self):
        with self.assertRaises(RuntimeError): self.m.prepare("job",self.step,[self.req()])
        self.enable()
        self.assertTrue(check_policy(self.fixture.cp))
        j=self.m.prepare("job",self.step,[self.req()])
        row=_rows(self.m._read_artifact(j["input_path"],j["input_sha256"]))[0]
        self.assertEqual(row["body"]["text"],provider_text(self.meta))
        self.assertEqual(j["structured"]["pt-gen"],self.meta)
        self.assertEqual(j["bounds"]["pt-gen"]["input"],upper_bound(self.req()["prompt"],self.meta))
        self.assertEqual(self.m.prepare("job",self.step,[self.req()]),j)
        bad=make_request("pt-gen",self.req()["prompt"],max_output_tokens=100,
                         input_token_upper_bound=100,structured=descriptor("probe_generation",count=2))
        with self.assertRaises(RuntimeError): self.m.prepare("job",self.step,[bad])
        self.assertEqual(self.fixture.api.creates,0)
    def test_existing_run_and_bad_approval(self):
        with self.assertRaises(ResponseValidationError): enable_new_run(self.p,approval_id="M999")
        self.m.prepare("old",self.step,[self.fixture.req("a")])
        with self.assertRaises(ResponseValidationError): self.enable()
    def test_schema_hash_and_body_tamper(self):
        bad=deepcopy(self.meta);bad["sha256"]="0"*64
        with self.assertRaises(ResponseValidationError): checked_descriptor(bad)
        body=self.m._body(self.req());body["text"]["format"]["strict"]=False
        with self.assertRaises(ResponseValidationError): validate_intent(self.meta,body)
    def test_budget_includes_schema(self):
        self.enable()
        m=self.fixture.manager(.000001)
        with self.assertRaises(BudgetExceeded): m.prepare("job",self.step,[self.req()])
        self.assertEqual(self.fixture.api.creates,0)
    def test_response_validation(self):
        self.assertEqual(validate_structured_text('{"sentences":["A sentence."]}',self.meta)[0]["sentences"],["A sentence."])
        for raw in ('{"sentences":[]}','{"sentences":["a"],"extra":0}','{"sentences":[1]}'):
            with self.assertRaises(ResponseValidationError): validate_structured_text(raw,self.meta)
    def test_provider_failures_not_retryable(self):
        self.enable()
        for i,(status,content,error) in enumerate([
            ("completed",[{"type":"refusal","refusal":"no"}],None),
            ("incomplete",[],None),("failed",[],{"code":"unsupported_schema"})]):
            cid="pt-"+str(i)+"-gen"
            req=make_request(cid,"Create exactly 1 description.",max_output_tokens=100,
                             input_token_upper_bound=100,structured=self.meta)
            j=self.m.prepare("job"+str(i),self.step,[req])
            body={"status":status,"output":[{"type":"message","content":content}],
                  "usage":{"input_tokens":10,"output_tokens":5}}
            raw=_jsonl([{"custom_id":cid,"response":{"status_code":200,"body":body},"error":error}])
            done=self.m._finish(j,raw,b"")
            self.assertEqual(done["unknown_ids"],[cid])
            self.assertEqual(done["retryable_ids"],[])
            with self.assertRaises(ValueError): self.m.retry_failed(j["job_id"],"retry"+str(i))
