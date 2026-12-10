import unittest
import json
import hashlib
from unittest.mock import Mock
from collections import Counter
from main_experiment.common.phase1_probe_texts import slots,machine_reason,sample_rows,audit_results,forbidden_forms,MAX_REGEN,duplicate_results,collect_audit,quality_prompt,duplicate_prompt

PAIR={"pair_id":"c01-01-01","x":{"name":"piano","aliases":["pianoforte"]},"y":{"name":"violin","aliases":["fiddle"]}}
class ProbeTextTests(unittest.TestCase):
    def test_split_balance(self):
        s=slots(PAIR["pair_id"],"explore")+slots(PAIR["pair_id"],"confirm")
        c=Counter((r["split"],r["label"],r["style"]) for r in s)
        self.assertEqual(len(s),256)
        self.assertEqual(len({r["slot_id"] for r in s}),256)
        self.assertTrue(all(v==(16 if k[0]=="train" else 8) for k,v in c.items()))
        self.assertEqual(MAX_REGEN,2)
    def test_leaks(self):
        self.assertEqual(machine_reason("The pianos are commonly placed in spacious concert halls.",PAIR),"name_or_alias_exposure")
        self.assertEqual(machine_reason("A fiddle produces sound from strings that vibrate.",PAIR),"name_or_alias_exposure")
        self.assertIsNone(machine_reason("The wooden case supports a series of vibrating strings.",PAIR))
    def test_sampling(self):
        s=[{**r,"id":r["slot_id"]} for r in slots(PAIR["pair_id"],"explore")]
        a=sample_rows(s,PAIR["pair_id"],"explore")
        self.assertEqual(len(a),6)
        self.assertEqual(a,sample_rows(list(reversed(s)),PAIR["pair_id"],"explore"))
    def test_quality(self):
        row={"id":"r1"}
        s='{"audits":[{"id":"r1","naturalness":4,"facts":"pass","form":"pass","style":"pass","discriminative":"pass","exposure":"uncertain","reason":"check"}]}'
        self.assertEqual(audit_results(s,[row])["r1"]["status"],"uncertain")

class ProbeAuditHardeningTests(unittest.TestCase):
    def setUp(self):
        self.rows=[{"id":"r1"},{"id":"r2"}]
        self.good=[dict(id=r["id"],naturalness=4,facts="pass",form="pass",
            style="pass",discriminative="pass",exposure="pass",reason="ok") for r in self.rows]
        self.edges=[{"id":"dup-1","a":"first","b":"second"},{"id":"dup-2","a":"third","b":"fourth"}]
        self.decisions=[dict(id=r["id"],verdict="distinct",reason="ok") for r in self.edges]

    def test_exact_ids_order_independent(self):
        self.assertEqual(set(audit_results(json.dumps({"audits":self.good[::-1]}),self.rows)),{"r1","r2"})
        self.assertEqual(set(duplicate_results(json.dumps({"decisions":self.decisions[::-1]}),self.edges)),{"dup-1","dup-2"})

    def test_missing_duplicate_extra_ids(self):
        for field,parser,rows,records in [("audits",audit_results,self.rows,self.good),
                ("decisions",duplicate_results,self.edges,self.decisions)]:
            for bad,needle in [(records[:1],"missing="),(records[:1]*2,"duplicate="),
                    (records+[dict(records[0],id="X")],"extra=")]:
                with self.subTest(field=field,needle=needle):
                    with self.assertRaisesRegex(ValueError,needle):
                        parser(json.dumps({field:bad}),rows)

    def test_malformed_records(self):
        for field,parser,rows,records in [("audits",audit_results,self.rows,self.good),
                ("decisions",duplicate_results,self.edges,self.decisions)]:
            for bad in ["not json","{}",json.dumps({field:[None,records[1]]}),
                        json.dumps({field:[dict(records[0],id=[]),records[1]]})]:
                with self.subTest(field=field,bad=bad):
                    with self.assertRaises(ValueError): parser(bad,rows)

    def test_quality_threshold_and_uncertain_unchanged(self):
        for changes,status in [({"naturalness":3},"fail"),({"facts":"fail"},"fail"),
                ({"exposure":"uncertain"},"uncertain"),({},"pass")]:
            out=audit_results(json.dumps({"audits":[dict(self.good[0],**changes),self.good[1]]}),self.rows)
            self.assertEqual(out["r1"]["status"],status)
        for changes in [{"naturalness":True},{"exposure":[]},{"facts":"maybe"},{"reason":None}]:
            with self.assertRaises(ValueError):
                audit_results(json.dumps({"audits":[dict(self.good[0],**changes),self.good[1]]}),self.rows)

    def test_duplicate_verdicts_unchanged(self):
        for verdict in ("duplicate","distinct","uncertain"):
            out=duplicate_results(json.dumps({"decisions":[dict(self.decisions[0],verdict=verdict),self.decisions[1]]}),self.edges)
            self.assertEqual(out["dup-1"]["verdict"],verdict)
        for verdict in ("maybe",[]):
            with self.assertRaises(ValueError):
                duplicate_results(json.dumps({"decisions":[dict(self.decisions[0],verdict=verdict),self.decisions[1]]}),self.edges)

    def test_reuse_collected_response_and_saved_checkpoint(self):
        raw=json.dumps({"audits":self.good})
        p=Mock();stored={}
        p.get.side_effect=stored.get
        p.result.return_value=raw
        def put(key,data,**kwargs): stored[key]=data
        p.put.side_effect=put
        args=(p,"quality","audit-id","prompt",audit_results,self.rows,6000)
        result=collect_audit(*args)
        p.result.assert_called_once_with("audit-id","prompt",max_output=6000)
        evidence=p.put.call_args.kwargs["extra"]
        self.assertEqual(evidence["audit_response.txt"],raw.encode())
        h=json.loads(evidence["audit_processing.json"])
        self.assertEqual(h["raw_response_sha256"],hashlib.sha256(raw.encode()).hexdigest())
        self.assertEqual(h["excluded_ids"],[])
        self.assertEqual(h["request_id"],"audit-id")
        self.assertEqual(collect_audit(*args),result)
        p.result.assert_called_once()
        p.put.assert_called_once()

    def test_invalid_collected_response_does_not_save_or_retry(self):
        raw=json.dumps({"audits":self.good+[dict(self.good[0],id="X")]})
        p=Mock();p.get.return_value=None;p.result.return_value=raw
        with self.assertRaisesRegex(ValueError,"audit-id:.*extra=.*raw_response_sha256="):
            collect_audit(p,"quality","audit-id","prompt",audit_results,self.rows,6000)
        p.result.assert_called_once()
        p.put.assert_not_called()

    def test_pending_response_does_not_save(self):
        p=Mock();p.get.return_value=None;p.result.return_value=None
        self.assertIsNone(collect_audit(p,"quality","audit-id","prompt",audit_results,self.rows,6000))
        p.put.assert_not_called()

    def test_context_is_not_an_audit_target(self):
        pair={"x":dict(name="piano",definition="A musical instrument.",aliases=[]),
              "y":dict(name="violin",definition="A string instrument.",aliases=[])}
        rows=[dict(id="r1",text="A wooden body resonates.",label="X",style="structure")]
        self.assertIn("context only",quality_prompt(pair,rows))
        self.assertIn("pass means neither name",quality_prompt(pair,rows))
        self.assertIn("only the supplied pair IDs",duplicate_prompt(self.edges))


from unittest.mock import patch
from main_experiment.common.phase1_probe_texts import (M015_REQUEST_ID,M015_RAW_SHA256,M015_SUFFIX,
    m015_duplicate_response)

class M015RecoveryTests(unittest.TestCase):
    # 同期済み原応答の文字列そのもの。ハッシュ・要求IDは独立照合済み。
    RAW="{\"decisions\":[{\"id\":\"dup-8e73feaba1dbaa00cfb1f3ed\",\"verdict\":\"distinct\",\"reason\":\"One describes exercise and travel between destinations; the other describes family outings in parks.\"},{\"id\":\"dup-8f10507f36d82fac63ac5535\",\"verdict\":\"distinct\",\"reason\":\"The sentences describe different activities, locations, and equipment checks.\"},{\"id\":\"dup-8f851aaf38d0b6b10da1faed\",\"verdict\":\"distinct\",\"reason\":\"One describes mounting and setting off; the other describes briefly standing while accelerating.\"},{\"id\":\"dup-903b09132fa034e7d96f5602\",\"verdict\":\"distinct\",\"reason\":\"They describe different bicycle components and their locations.\"},{\"id\":\"dup-906a169498abcc9c261aa39d\",\"verdict\":\"duplicate\",\"reason\":\"Both describe a rider pedaling to propel a bicycle along a road; one adds commute context and the other explains the chain mechanism.\"},{\"id\":\"dup-91649ae43910bc3789e6ffd1\",\"verdict\":\"distinct\",\"reason\":\"They share the placement of brake levers but otherwise describe different components: a front lamp versus the fork and wheel.\"},{\"id\":\"dup-9205b754da2773720429e632\",\"verdict\":\"distinct\",\"reason\":\"One describes braking to stop; the other describes pedaling to propel the bicycle.\"},{\"id\":\"dup-9254bfac4b6a53aaaaebf221\",\"verdict\":\"duplicate\",\"reason\":\"Both describe a rider pedaling a two-wheeled bicycle to travel, with only the setting and wording differing.\"},{\"id\":\"dup-9305b2a65e06b6ec5e337b8a\",\"verdict\":\"distinct\",\"reason\":\"They describe different bicycle features: handlebar and spokes versus fork, wheel, and brake-lever placement.\"},{\"id\":\"dup-94a9a926066587422a74db49\",\"verdict\":\"duplicate\",\"reason\":\"Both describe a rider pedaling to move the bicycle; one gives the chain-driven mechanism.\"},{\"id\":\"dup-94e24a756620104ffcb92e22\",\"verdict\":\"distinct\",\"reason\":\"One describes the saddle and its post; the other describes the frame, tires, handlebar, and seat.\"},{\"id\":\"dup-9511a761c6885e8af1b204f4\",\"verdict\":\"distinct\",\"reason\":\"One describes mounting and starting to ride; the other describes pedaling while already riding along a park path.\"}]}</|fim_suffix|>"
    EXPECTED=["dup-8e73feaba1dbaa00cfb1f3ed","dup-8f10507f36d82fac63ac5535","dup-8f851aaf38d0b6b10da1faed","dup-903b09132fa034e7d96f5602","dup-906a169498abcc9c261aa39d","dup-91649ae43910bc3789e6ffd1","dup-9205b754da2773720429e632","dup-9254bfac4b6a53aaaaebf221","dup-9305b2a65e06b6ec5e337b8a","dup-94a9a926066587422a74db49","dup-94e24a756620104ffcb92e22","dup-9511a761c6885e8af1b204f4"]
    def setUp(self):
        self.rows=[{"id":v} for v in self.EXPECTED]
        self.clean=self.RAW[:-len(M015_SUFFIX)]
        self.records=json.loads(self.clean)["decisions"]

    def test_normal_json_unchanged(self):
        self.assertEqual(m015_duplicate_response(self.clean,"other"),(self.clean,None))
        self.assertEqual(len(duplicate_results(self.clean,self.rows)),12)

    def test_exact_approved_response(self):
        self.assertEqual(hashlib.sha256(self.RAW.encode()).hexdigest(),M015_RAW_SHA256)
        clean,h=m015_duplicate_response(self.RAW,M015_REQUEST_ID)
        self.assertEqual(clean,self.clean)
        self.assertEqual(h["rule_version"],"M015-v1")
        self.assertEqual(len(duplicate_results(clean,self.rows)),12)

    def test_internal_marker_preserved_in_valid_json(self):
        raw=json.dumps({"decisions":[dict(self.records[0],reason=M015_SUFFIX)]+self.records[1:]})
        self.assertEqual(m015_duplicate_response(raw,M015_REQUEST_ID),(raw,None))
        self.assertEqual(duplicate_results(raw,self.rows)[self.EXPECTED[0]]["reason"],M015_SUFFIX)

    def run_bad(self,raw,rows=None,request_id=M015_REQUEST_ID,allow_hash=False):
        p=Mock();p.get.return_value=None;p.result.return_value=raw
        args=(p,"quality",request_id,"prompt",duplicate_results,self.rows if rows is None else rows,4000)
        if allow_hash:
            # テスト専用でハッシュを差替え、ハッシュゲート後の検査も独立して検証する。
            with patch("main_experiment.common.phase1_probe_texts.M015_RAW_SHA256",hashlib.sha256(raw.encode()).hexdigest()):
                with self.assertRaises(ValueError): collect_audit(*args)
        else:
            with self.assertRaises(ValueError): collect_audit(*args)
        p.put.assert_not_called();p.result.assert_called_once()

    def test_unknown_suffix(self):
        self.run_bad(self.clean+"unknown",allow_hash=True)

    def test_multiple_suffixes(self):
        self.run_bad(self.RAW+M015_SUFFIX,allow_hash=True)
        raw=json.dumps({"decisions":[dict(self.records[0],reason=M015_SUFFIX)]+self.records[1:]})+M015_SUFFIX
        self.run_bad(raw,allow_hash=True)

    def test_invalid_json_after_removal(self):
        self.run_bad(self.clean[:-1]+M015_SUFFIX,allow_hash=True)

    def test_id_mismatch_after_removal(self):
        for records in (self.records[:-1],self.records+[dict(self.records[0],id="unknown")],self.records+[self.records[0]]):
            self.run_bad(json.dumps({"decisions":records})+M015_SUFFIX,allow_hash=True)

    def test_invalid_fields_after_removal(self):
        for changes in ({"verdict":"maybe"},{"reason":None}):
            self.run_bad(json.dumps({"decisions":[dict(self.records[0],**changes)]+self.records[1:]})+M015_SUFFIX,allow_hash=True)

    def test_verdicts_unchanged(self):
        clean,_=m015_duplicate_response(self.RAW,M015_REQUEST_ID)
        out=duplicate_results(clean,self.rows)
        self.assertEqual(Counter(v["verdict"] for v in out.values()),Counter(distinct=9,duplicate=3))
        for verdict in ("distinct","duplicate","uncertain"):
            raw=json.dumps({"decisions":[dict(self.records[0],verdict=verdict)]+self.records[1:]})
            self.assertEqual(duplicate_results(raw,self.rows)[self.EXPECTED[0]]["verdict"],verdict)

    def test_evidence_and_saved_response_reuse(self):
        p=Mock();stored={};p.get.side_effect=stored.get;p.result.return_value=self.RAW
        p.put.side_effect=lambda key,data,**kwargs:stored.update({key:data})
        args=(p,"quality",M015_REQUEST_ID,"prompt",duplicate_results,self.rows,4000)
        result=collect_audit(*args)
        extra=p.put.call_args.kwargs["extra"];h=json.loads(extra["audit_processing.json"])
        self.assertEqual(extra["audit_response.txt"],self.RAW.encode())
        self.assertEqual(extra["audit_processed_response.txt"],self.clean.encode())
        self.assertEqual(h["raw_response_sha256"],M015_RAW_SHA256)
        self.assertEqual(h["processed_response_sha256"],hashlib.sha256(self.clean.encode()).hexdigest())
        self.assertEqual(h["removed_suffix"],M015_SUFFIX)
        self.assertEqual(h["request_id"],M015_REQUEST_ID)
        self.assertEqual(h["rule_version"],"M015-v1")
        self.assertTrue(h["reason"])
        self.assertEqual(collect_audit(*args),result)
        p.result.assert_called_once_with(M015_REQUEST_ID,"prompt",max_output=4000)
        p.put.assert_called_once()

    def test_unapproved_request_and_hash(self):
        self.run_bad(self.RAW,request_id="other")
        self.run_bad(" "+self.RAW)

    def test_quality_audit_does_not_use_exception(self):
        p=Mock();p.get.return_value=None;p.result.return_value=self.RAW
        with self.assertRaises(ValueError):
            collect_audit(p,"quality",M015_REQUEST_ID,"prompt",audit_results,self.rows,4000)
        p.put.assert_not_called()


from main_experiment.common.phase1_probe_texts import (M017_REQUEST_ID,M017_RAW_SHA256,
    m017_duplicate_response)
from main_experiment.common.phase1_runtime import Phase1

class M017RecoveryTests(unittest.TestCase):
    RAW="{\n  \"dup-cd50f6fed488158b7fed1fb2\": {\n    \"verdict\": \"distinct\",\n    \"reason\": \"One describes a kickstand; the other describes the saddle and its post.\"\n  },\n  \"dup-cd7a4d624c67fc303b79b194\": {\n    \"verdict\": \"distinct\",\n    \"reason\": \"Both concern bicycle travel, but one explains motorless propulsion for short trips while the other emphasizes exercise and travel on paved paths.\"\n  },\n  \"dup-ce7c17cb473a7f78cf79b8a6\": {\n    \"verdict\": \"distinct\",\n    \"reason\": \"The sentences describe different scenes and actions: riding on a park path versus a child parking in a courtyard.\"\n  },\n  \"dup-d009bf7b8f312f45f7cf740e\": {\n    \"verdict\": \"distinct\",\n    \"reason\": \"One describes emergency responders removing a helmet after a crash; the other explains how a helmet reduces impact injury.\"\n  },\n  \"dup-d1d4950c746dda3989cfab83\": {\n    \"verdict\": \"distinct\",\n    \"reason\": \"One describes spokes, hubs, and the chain; the other describes the front fork and handlebar brake levers.\"\n  },\n  \"dup-d4e2f934d35cb1b7c5df3dc9\": {\n    \"verdict\": \"distinct\",\n    \"reason\": \"One describes protective headgear used in batting practice; the other describes protection from hazards on construction sites.\"\n  },\n  \"dup-d514e7c77669b7ff18c98af9\": {\n    \"verdict\": \"duplicate\",\n    \"reason\": \"Both describe shifting gears and pedaling to climb a hill.\"\n  },\n  \"dup-d5937291f9ab2beba880ac65\": {\n    \"verdict\": \"duplicate\",\n    \"reason\": \"Both state that a chin strap keeps a rigid helmet securely in place.\"\n  },\n  \"dup-d7cfbfbe0d6f052562cf6820\": {\n    \"verdict\": \"distinct\",\n    \"reason\": \"One describes a kickstand; the other describes pedals, crank arms, and a reflector.\"\n  },\n  \"dup-d81651844a97f09b4bc96e4f\": {\n    \"verdict\": \"distinct\",\n    \"reason\": \"One describes a mechanic checking the chain's connection to pedal-driven movement; the other describes wheel spokes, hubs, and the chain's gear connection.\"\n  },\n  \"dup-d82e2d0e18640853dc7d2913\": {\n    \"verdict\": \"distinct\",\n    \"reason\": \"One highlights avoiding fuel costs on commutes; the other highlights maneuvering through congestion.\"\n  },\n  \"dup-d93bc94daac325cf35e5fd2e\": {\n    \"verdict\": \"distinct\",\n    \"reason\": \"Both involve pedaling uphill, but one says to push harder while the other describes shifting gears and pressing the pedals.\"\n  }\n}"
    EXPECTED=["dup-cd50f6fed488158b7fed1fb2","dup-cd7a4d624c67fc303b79b194","dup-ce7c17cb473a7f78cf79b8a6","dup-d009bf7b8f312f45f7cf740e","dup-d1d4950c746dda3989cfab83","dup-d4e2f934d35cb1b7c5df3dc9","dup-d514e7c77669b7ff18c98af9","dup-d5937291f9ab2beba880ac65","dup-d7cfbfbe0d6f052562cf6820","dup-d81651844a97f09b4bc96e4f","dup-d82e2d0e18640853dc7d2913","dup-d93bc94daac325cf35e5fd2e"]
    def setUp(self):
        self.rows=[{"id":v} for v in self.EXPECTED]
        self.obj=json.loads(self.RAW)

    def test_exact_recorded_response_and_unchanged_values(self):
        self.assertEqual(hashlib.sha256(self.RAW.encode()).hexdigest(),M017_RAW_SHA256)
        processed,h=m017_duplicate_response(self.RAW,M017_REQUEST_ID,self.rows)
        out=duplicate_results(processed,self.rows)
        self.assertEqual(list(out),list(self.obj))
        self.assertEqual({k:{"verdict":v["verdict"],"reason":v["reason"]} for k,v in out.items()},self.obj)
        self.assertEqual(Counter(v["verdict"] for v in out.values()),Counter(distinct=10,duplicate=2))
        self.assertEqual(h["rule_version"],"M017-v1")

    def test_normal_json_unchanged(self):
        normal=json.dumps({"decisions":[{"id":k,**v} for k,v in self.obj.items()]})
        self.assertEqual(m017_duplicate_response(normal,"other",self.rows),(normal,None))
        self.assertEqual(len(duplicate_results(normal,self.rows)),12)

    def reject(self,raw,rows=None,rid=M017_REQUEST_ID,allow_hash=False):
        p=Mock();p.get.return_value=None;p.result.return_value=raw
        args=(p,"quality",rid,"prompt",duplicate_results,self.rows if rows is None else rows,4000)
        if allow_hash:
            with patch("main_experiment.common.phase1_probe_texts.M017_RAW_SHA256",hashlib.sha256(raw.encode()).hexdigest()):
                with self.assertRaises(ValueError): collect_audit(*args)
        else:
            with self.assertRaises(ValueError): collect_audit(*args)
        p.put.assert_not_called();p.result.assert_called_once()

    def test_unapproved_request_or_hash(self):
        self.reject(self.RAW,rid="other")
        self.reject(" "+self.RAW)

    def test_duplicate_json_keys_top_level_and_nested(self):
        first=self.EXPECTED[0]
        val=json.dumps(self.obj[first])
        self.reject(self.RAW[:-1]+","+json.dumps(first)+":"+val+"}",allow_hash=True)
        self.reject(self.RAW.replace('"verdict": "distinct"', '"verdict": "distinct", "verdict": "duplicate"',1),allow_hash=True)
        self.reject(self.RAW.replace('"verdict": "distinct"', '"verdict": "distinct", "\\u0076erdict": "duplicate"',1),allow_hash=True)

    def test_missing_extra_duplicate_expected_ids(self):
        first=self.EXPECTED[0]
        self.reject(json.dumps({k:v for k,v in self.obj.items() if k!=first}),allow_hash=True)
        self.reject(json.dumps({**self.obj,"unknown":self.obj[first]}),allow_hash=True)
        self.reject(self.RAW,rows=self.rows[:-1]+[self.rows[0]])

    def test_invalid_record_fields_and_values(self):
        first=self.EXPECTED[0]
        for v in (None,[],{"verdict":"distinct"},{"verdict":"distinct","reason":"ok","unknown":1},
                  {"verdict":"maybe","reason":"ok"},{"verdict":[],"reason":"ok"},{"verdict":"distinct","reason":None}):
            with self.subTest(v=v):
                self.reject(json.dumps({**self.obj,first:v}),allow_hash=True)

    def test_invalid_json_and_constants(self):
        self.reject(self.RAW[:-1],allow_hash=True)
        first=self.EXPECTED[0]
        self.reject(json.dumps({**self.obj,first:{"verdict":"distinct","reason":float("nan")}}),allow_hash=True)

    def test_uncertain_unchanged(self):
        first=self.EXPECTED[0]
        raw=json.dumps({**self.obj,first:{"verdict":"uncertain","reason":"ambiguous"}})
        with patch("main_experiment.common.phase1_probe_texts.M017_RAW_SHA256",hashlib.sha256(raw.encode()).hexdigest()):
            processed,_=m017_duplicate_response(raw,M017_REQUEST_ID,self.rows)
        self.assertEqual(duplicate_results(processed,self.rows)[first]["verdict"],"uncertain")

    def test_evidence_and_checkpoint_reuse(self):
        p=Mock();stored={};p.get.side_effect=stored.get;p.result.return_value=self.RAW
        p.put.side_effect=lambda key,data,**kwargs:stored.update({key:data})
        args=(p,"quality",M017_REQUEST_ID,"prompt",duplicate_results,self.rows,4000)
        result=collect_audit(*args)
        extra=p.put.call_args.kwargs["extra"];h=json.loads(extra["audit_processing.json"])
        self.assertEqual(extra["audit_response.txt"],self.RAW.encode())
        self.assertEqual(h["raw_response_sha256"],M017_RAW_SHA256)
        self.assertEqual(h["processed_response_sha256"],hashlib.sha256(extra["audit_processed_response.txt"]).hexdigest())
        self.assertEqual(h["request_id"],M017_REQUEST_ID)
        self.assertEqual(h["rule_version"],"M017-v1")
        self.assertEqual(h["excluded_ids"],[])
        self.assertTrue(h["reason"])
        self.assertEqual(collect_audit(*args),result)
        p.result.assert_called_once_with(M017_REQUEST_ID,"prompt",max_output=4000)
        p.put.assert_called_once()

    def test_real_phase_result_reuses_collected_job_without_queueing(self):
        api=Mock();api.jobs={"job-1":{"step_id":"02_probe_text_generation","status":"collected",
            "request_ids":[M017_REQUEST_ID],"parent_job":None}}
        api.results.return_value=[{"custom_id":M017_REQUEST_ID,"status":"success","text":self.RAW}]
        cp=Mock();cp.manifest={"chunks":{}}
        p=Phase1(cp,api,Mock(),"02_probe_text_generation","background")
        p.refresh_index()
        with patch.object(p,"get",return_value=None),patch.object(p,"put") as put:
            result=collect_audit(p,"quality",M017_REQUEST_ID,"prompt",duplicate_results,self.rows,4000)
        self.assertEqual(len(result),12)
        self.assertEqual(p.wanted,{})
        api.results.assert_called_once_with("job-1")
        put.assert_called_once()

    def test_quality_audit_does_not_use_exception(self):
        p=Mock();p.get.return_value=None;p.result.return_value=self.RAW
        with self.assertRaises(ValueError):
            collect_audit(p,"quality",M017_REQUEST_ID,"prompt",audit_results,self.rows,4000)
        p.put.assert_not_called()
