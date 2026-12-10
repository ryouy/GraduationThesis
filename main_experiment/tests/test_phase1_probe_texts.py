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
