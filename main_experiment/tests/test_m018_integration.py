"""M018 final integration: actual saved responses, isolated in-memory checkpoints, no network."""
import subprocess
import unittest
from pathlib import Path
from copy import deepcopy
from unittest.mock import Mock,patch
from main_experiment.common.recovery_registry import INITIAL,RUN,SNAPSHOT,digest,pin_registry,activate_registry,recover_for_phase
from main_experiment.common.response_validation import strict_json,ResponseValidationError
from main_experiment.common.response_audit import expected_from_request
from main_experiment.common.phase1_runtime import Phase1
from main_experiment.common.phase1_probe_texts import collect_audit,duplicate_results
from main_experiment.common.phase1_concepts import audits
from main_experiment.common.structured_outputs import descriptor,validate_structured_text
from main_experiment.common.batch_api_client import ManagedAPI,make_request
from main_experiment.common.validation import sha256

class IntegratedRecoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root=Path(__file__).resolve().parents[2]
        def read(path): return subprocess.check_output(["git","-C",str(root),"show",SNAPSHOT+":"+path])
        manifest=strict_json(read("main_experiment/runs/"+RUN+"/manifest.json").decode())
        cls.cases=[]
        for e in INITIAL["entries"]:
            jid=e["evidence"].split(":")[1]
            j=manifest["api_jobs"][jid]
            chunk=manifest["chunks"]["api-"+jid+"-"+f'{j["event"]:04d}']
            a=next(a for a in chunk["artifacts"] if "/normalized-" in a["path"])
            raw=read(a["path"])
            assert sha256(raw)==a["sha256"]
            text=strict_json(raw.decode())["text"]
            inp=read(j["input_path"])
            assert sha256(inp)==j["input_sha256"]
            body=strict_json(inp.decode())["body"]
            _,ids=expected_from_request(e["kind"],body["input"])
            cls.cases.append((e,jid,text,body,ids))
    def phase(self,e,jid,text):
        api=Mock()
        step="01_concept_candidates" if e["kind"]=="concept_audit" else "02_probe_text_generation"
        api.jobs={jid:{"step_id":step,"status":"collected","request_ids":[e["request_id"]],"parent_job":None}}
        api.results.return_value=[{"custom_id":e["request_id"],"status":"success","text":text}]
        cp=Mock();cp.manifest={"run_id":RUN,"chunks":{}}
        p=Phase1(cp,api,Mock(),step,"background")
        p.refresh_index()
        store={}
        def put(key,value,**kw):
            self.assertNotIn(key,store)
            store[key]=(deepcopy(value),kw)
            cp.manifest["chunks"][key]={}
        p.get=Mock(side_effect=lambda key:deepcopy(store[key][0]) if key in store else None)
        p.put=Mock(side_effect=put)
        p.flush=Mock()
        p.exists=Mock(side_effect=lambda key:key in store)
        pin_registry(p,deepcopy(INITIAL),approved_revision=1,approved_sha256=digest(INITIAL),approval_id="M018")
        activate_registry(p,approved_revision=1,approved_sha256=digest(INITIAL),approval_id="M018")
        return p,store
    def test_four_saved_responses_registry_on_schema_off(self):
        for e,jid,text,body,ids in self.cases:
            with self.subTest(request=e["request_id"]):
                p,store=self.phase(e,jid,text)
                rid=e["request_id"];rows=[{"id":i} for i in ids]
                self.assertNotIn("structured-output-policy-v1",p.cp.manifest["chunks"])
                if e["kind"]=="duplicate_audit":
                    result=collect_audit(p,"integrated-result",rid,body["input"],duplicate_results,rows,body["max_output_tokens"])
                    self.assertEqual(collect_audit(p,"integrated-result",rid,body["input"],duplicate_results,rows,body["max_output_tokens"]),result)
                    evidence=store["integrated-result"][1]["extra"]
                    processed=evidence["audit_processed_response.txt"].decode()
                    history=strict_json(evidence["audit_processing.json"].decode())
                else:
                    raw=p.result(rid,body["input"],body["max_output_tokens"])
                    processed,history=recover_for_phase(p,rid,raw,e["kind"],ids)
                    result=audits(processed,rows)
                    self.assertEqual(result,audits(raw,rows,x_id=e["context_id"],history={}))
                validated,_=validate_structured_text(processed,descriptor(e["kind"],ids=ids))
                field="decisions" if e["kind"]=="duplicate_audit" else "audits"
                self.assertEqual(result,{v["id"]:v for v in validated[field]})
                self.assertEqual(history["registry_revision"],1)
                self.assertEqual(history["raw_response_sha256"],sha256(text.encode()))
                self.assertEqual(history["processed_response_sha256"],sha256(processed.encode()))
                self.assertEqual(p.wanted,{})
                p.api.results.assert_called_once_with(jid)
                p.api.prepare.assert_not_called();p.api.submit.assert_not_called()
                p.scheduler.tick.assert_not_called()
    def test_unknown_raw_is_quarantined_without_resend(self):
        e,jid,text,body,ids=next(c for c in self.cases if c[0]["approval_id"]=="M017")
        p,store=self.phase(e,jid,text+" ")
        with self.assertRaises(ValueError):
            collect_audit(p,"integrated-result",e["request_id"],body["input"],duplicate_results,[{"id":i} for i in ids],body["max_output_tokens"])
        self.assertNotIn("integrated-result",store)
        self.assertTrue(any(k.startswith("quarantine-") for k in store))
        self.assertTrue(p.blocked)
        self.assertEqual(p.wanted,{})
        p.api.prepare.assert_not_called();p.api.submit.assert_not_called()
    def test_disabled_request_body_matches_saved_intent(self):
        for e,jid,text,body,ids in self.cases:
            p,store=self.phase(e,jid,text)
            api=ManagedAPI.__new__(ManagedAPI)
            api.settings={"model":body["model"],"reasoning_effort":body["reasoning"]["effort"]}
            req=make_request(e["request_id"],body["input"],max_output_tokens=body["max_output_tokens"],input_token_upper_bound=1)
            self.assertEqual(api._request_body(req,"background"),body)
            self.assertNotIn("structured",req)
