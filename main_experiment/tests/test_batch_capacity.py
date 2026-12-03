import unittest
from main_experiment.common.batch_capacity import analyze,local_cap,exact_reservation,pack,scenario,count_samples
from main_experiment.common.batch_api_client import _jsonl
from main_experiment.common.validation import sha256

class CapacityTests(unittest.TestCase):
    def test_cap(self):
        self.assertEqual(local_cap(200000,.8,3000),157000)
        self.assertEqual(local_cap(200000,.95,3000),187000)
        self.assertEqual(local_cap(200000,.9,200000),0)
    def test_official_count_required(self):
        self.assertEqual(exact_reservation(4000),4000)
        self.assertEqual(exact_reservation(4000,1000),1100)
        self.assertGreaterEqual(exact_reservation(4000,4500),4500)
        with self.assertRaises(ValueError): exact_reservation(4000,0)
    def test_pack_no_loss_or_overcommit(self):
        r=[(str(i),3800) for i in range(52)]
        p=pack(r,target=20000,cap=157000,max_active=10)
        self.assertEqual(p["total_tokens"],197600)
        self.assertEqual(sum(w["requests"] for w in p["waves"]),52)
        self.assertTrue(all(w["tokens"]<=157000 and w["batches"]<=10 for w in p["waves"]))
        self.assertEqual(len(p["waves"]),2)
        q=pack([(cid,1140) for cid,_ in r],target=20000,cap=157000)
        self.assertEqual(len(q["waves"]),1)
        with self.assertRaises(ValueError):pack([("a",1),("a",2)],target=100,cap=100)
    def test_sample_hash_and_no_prompt_change(self):
        body={"model":"gpt-6-luna","input":"Existing prompt","reasoning":{"effort":"medium"},"max_output_tokens":100,"store":False}
        raw=_jsonl([{"custom_id":"a-gen","method":"POST","url":"/v1/responses","body":body}])
        j={"job_id":"one","step_id":"02_probe_text_generation","request_ids":["a-gen"],
           "successful_ids":["a-gen"],"status":"collected","model":"gpt-6-luna","mode":"standard",
           "input_path":"x","input_sha256":sha256(raw),"bounds":{"a-gen":{"input":400,"output":100}},"input_tokens":80}
        m={"api_jobs":{"one":j}}
        self.assertEqual(analyze(m)["generation"]["input_actual"],80)
        self.assertEqual(count_samples(m,lambda _:raw,1)[0]["body"],body)
        with self.assertRaises(RuntimeError):count_samples(m,lambda _:b"corrupt",1)
        self.assertEqual(count_samples(m,lambda _:self.fail("must not read"),0),[])
