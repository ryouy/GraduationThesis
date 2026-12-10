import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import Mock
from main_experiment.common.response_validation import (
    strict_json,validate_response,response_schema,quality_status,transport_state,ResponseValidationError)
from main_experiment.common.response_audit import inspect_snapshot
from main_experiment.common.phase1_runtime import Phase1

class ResponseValidationTests(unittest.TestCase):
    def test_strict_json(self):
        self.assertEqual(strict_json('{"x":1}'),{"x":1})
        self.assertEqual(strict_json('\x60\x60\x60json\n{"x":1}\n\x60\x60\x60'),{"x":1})
        for raw,code in [('{"x":1,"x":2}',"duplicate_key"),('{"x":{"a":1,"\\u0061":2}}',"duplicate_key"),
                         ('{"x":NaN}',"nonstandard_constant"),('{"x":Infinity}',"nonstandard_constant"),
                         ('{"x":1e999}',"nonstandard_constant"),('{"x":1}</|fim_suffix|>',"marker"),
                         ('{"x":',"json_syntax")]:
            with self.subTest(raw=raw):
                with self.assertRaises(ResponseValidationError) as ctx: strict_json(raw)
                self.assertEqual(ctx.exception.code,code)

    def test_shape_type_and_count(self):
        cases=[('{"sentences":["a"],"extra":1}',"schema_shape"),('{"sentences":[1]}',"field_type"),
               ('{"sentences":[]}',"count_mismatch"),('{"other":[]}',"schema_shape")]
        for raw,code in cases:
            with self.assertRaises(ResponseValidationError) as ctx:
                validate_response(raw,"probe_generation",count=1)
            self.assertEqual(ctx.exception.code,code)

    def test_id_multiset_and_value(self):
        import json
        records=[{"id":"a","verdict":"distinct","reason":"ok"},{"id":"b","verdict":"duplicate","reason":"ok"}]
        for arr,code in [(records[:1],"id_missing"),(records+[records[0]],"id_duplicate"),
                         (records+[dict(records[0],id="c")],"id_extra"),
                         ([dict(records[0],verdict="maybe"),records[1]],"enum")]:
            with self.assertRaises(ResponseValidationError) as ctx:
                validate_response(json.dumps({"decisions":arr}),"duplicate_audit",ids=["a","b"])
            self.assertEqual(ctx.exception.code,code)

    def test_research_quality_is_not_format_error(self):
        import json
        row={"id":"a","naturalness":3,"facts":"pass","form":"pass","style":"pass",
             "discriminative":"pass","exposure":"pass","reason":"ok"}
        obj,_=validate_response(json.dumps({"audits":[row]}),"probe_quality",ids=["a"])
        self.assertEqual(quality_status(obj["audits"][0]),"fail")
        row.update(naturalness=4,facts="uncertain")
        self.assertEqual(quality_status(row),"uncertain")
        row["facts"]="pass"
        self.assertEqual(quality_status(row),"pass")

    def test_quarantine_append_no_resend(self):
        cp=Mock();cp.manifest={"chunks":{}};api=Mock()
        p=Phase1(cp,api,Mock(),"02_probe_text_generation","background")
        raw='{"x":1,"x":2}'
        with self.assertRaises(ResponseValidationError) as ctx: strict_json(raw)
        key=p.quarantine("req",raw,ctx.exception,kind="duplicate_audit")
        cp.save_batch.assert_called_once()
        record=cp.save_batch.call_args.args[0][0]
        self.assertEqual(record["chunk_id"],key)
        self.assertEqual(record["artifacts"]["raw_response.txt"],raw.encode())
        self.assertEqual(strict_json(record["artifacts"]["data.json"].decode())["classification"],"duplicate_key")
        self.assertEqual(p.wanted,{})
        self.assertTrue(p.blocked)

    def test_m017_all_123_read_only(self):
        root=Path(__file__).resolve().parents[2]
        import subprocess
        snapshot="90f010109e23a59f4f2499940dd56fc76a612223"
        def read(path): return subprocess.check_output(["git","-C",str(root),"show",snapshot+":"+path])
        manifest=strict_json(read("main_experiment/runs/v0100-bg-integration-001/manifest.json").decode())
        rows=list(inspect_snapshot(root,root/"management/reports/02_m017_audit.csv",manifest,read_bytes=read))
        self.assertEqual(len(rows),123)
        self.assertEqual(Counter(r["classification"] for r in rows),Counter(normal=119,format_anomaly=4))
        self.assertEqual(Counter(r["rule"] for r in rows if r["rule"]),Counter(M013=2,M015=1,M017=1))
        self.assertEqual(sum(r["processed"] for r in rows),105)
        self.assertTrue(all(r["transport"]=="completed" and r["semantic"]=="validated" for r in rows))
