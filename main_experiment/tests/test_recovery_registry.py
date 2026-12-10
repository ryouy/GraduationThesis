"""Offline M018 registry checks against real and synthetic evidence."""
import unittest
import subprocess
from copy import deepcopy
from pathlib import Path
from main_experiment.common.recovery_registry import (
    INITIAL,RUN,SNAPSHOT,digest,check_registry,pin_registry,load_registry,
    activate_registry,recover,recover_for_phase)
from main_experiment.common.response_validation import strict_json,validate_response,ResponseValidationError
from main_experiment.common.response_audit import expected_from_request
from main_experiment.common.validation import json_bytes,sha256

class FakePhase:
    def __init__(self):
        from types import SimpleNamespace
        self.cp=SimpleNamespace(manifest={"run_id":RUN,"chunks":{}})
        self.data={}
        self.wanted={}
    def exists(self,k): return k in self.data
    def get(self,k): return deepcopy(self.data.get(k))
    def put(self,k,v):
        if k in self.data: raise AssertionError("overwrite")
        self.data[k]=deepcopy(v)
        self.cp.manifest["chunks"][k]={}
    def flush(self): pass

class RecoveryRegistryTests(unittest.TestCase):
    def setUp(self):
        self.registry=deepcopy(INITIAL)
        self.p=FakePhase()
    def pin(self,registry=None):
        r=self.registry if registry is None else registry
        return pin_registry(self.p,r,approved_revision=r["revision"],approved_sha256=digest(r),approval_id=r["approval_id"])
    def test_real_four_responses(self):
        root=Path(__file__).resolve().parents[2]
        def read(path):
            return subprocess.check_output(["git","-C",str(root),"show",SNAPSHOT+":"+path]).decode()
        manifest=strict_json(read("main_experiment/runs/"+RUN+"/manifest.json"))
        for e in self.registry["entries"]:
            with self.subTest(request=e["request_id"]):
                jobid=e["evidence"].split(":")[1]
                j=manifest["api_jobs"][jobid]
                c=manifest["chunks"]["api-"+jobid+"-"+f'{j["event"]:04d}']
                a=next(a for a in c["artifacts"] if "/normalized-" in a["path"])
                text=strict_json(read(a["path"]))["text"]
                inp=strict_json(read(j["input_path"]))
                _,ids=expected_from_request(e["kind"],inp["body"]["input"])
                kwargs=dict(run_id=RUN,request_id=e["request_id"],text=text,kind=e["kind"],ids=ids)
                out,h=recover(self.registry,**kwargs)
                value,_=validate_response(out,e["kind"],ids=ids)
                raw=strict_json(text[:-len("</|fim_suffix|>")] if e["transformation"]=="exact_suffix" else text)
                if e["transformation"]=="id_keyed_object":
                    self.assertEqual({x["id"]:{k:v for k,v in x.items() if k!="id"} for x in value["decisions"]},raw)
                elif e["transformation"]=="exclude_context_x":
                    self.assertEqual(value["audits"],[x for x in raw["audits"] if x["id"]!=e["context_id"]])
                else: self.assertEqual(value,raw)
                self.assertEqual(h["processed_response_sha256"],sha256(out.encode()))
                self.assertEqual(h["registry_sha256"],digest(self.registry))
                self.assertEqual(recover(self.registry,**kwargs),(out,h))
                with self.assertRaises(ResponseValidationError): recover(self.registry,**{**kwargs,"text":out})
                with self.assertRaises(ResponseValidationError): recover(self.registry,**kwargs,already_processed=True)
                for key,bad in [("run_id","other"),("request_id","other"),("text",text+" ")]:
                    with self.assertRaises(ResponseValidationError): recover(self.registry,**{**kwargs,key:bad})
    def test_pin_and_load(self):
        self.assertEqual(self.pin(),"recovery-registry-1")
        self.assertEqual(self.pin(),"recovery-registry-1")
        activate_registry(self.p,approved_revision=1,approved_sha256=digest(self.registry),approval_id="M018")
        self.assertEqual(self.p.recovery_registry,self.registry)
        for kwargs in [{"approved_revision":2},{"approved_sha256":"0"*64},{"approval_id":"M999"}]:
            args=dict(approved_revision=1,approved_sha256=digest(self.registry),approval_id="M018")
            args.update(kwargs)
            with self.assertRaises(ResponseValidationError): load_registry(self.p,**args)
        self.p.recovery_registry["entries"].pop()
        with self.assertRaises(ResponseValidationError):
            recover_for_phase(self.p,"other","{}","duplicate_audit",[])
    def test_append_only(self):
        self.pin()
        next_=deepcopy(self.registry)
        next_.update(revision=2,previous_sha256=digest(self.registry),approval_id="M019")
        bad=deepcopy(next_);bad["entries"].pop()
        with self.assertRaises(ResponseValidationError): self.pin(bad)
        self.pin(next_)
        self.assertEqual(self.p.get("recovery-registry-1"),self.registry)
        with self.assertRaises(ResponseValidationError): self.pin()
    def test_declarative_only(self):
        for key,value in [("transformation","eval"),("code","print(1)"),("raw_response_sha256","bad")]:
            bad=deepcopy(self.registry);bad["entries"][0][key]=value
            with self.assertRaises(ResponseValidationError): check_registry(bad)
