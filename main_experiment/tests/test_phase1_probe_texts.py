import unittest
from collections import Counter
from main_experiment.common.phase1_probe_texts import slots,machine_reason,sample_rows,audit_results,forbidden_forms,MAX_REGEN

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
