import json
import unittest
from unittest.mock import patch
from main_experiment import phase04_provisional_test as t
from main_experiment.tests.test_phase04_v0100 import fixture,CP
from main_experiment.common.validation import ROOT,validate_notebook

class TestProvisional04(unittest.TestCase):
    def test_separate_output_and_resume(self):
        cp=CP(run_id="v0100-provisional-cpu04-test")
        inp={"pair":{"train":fixture("train"),"explore":fixture("explore")}}
        out=t.run(cp,inp)
        self.assertTrue(out[0]["formal_use_forbidden"])
        self.assertFalse(out[0]["formal_adopted"])
        self.assertNotIn("probe_pass",out[0])
        self.assertEqual(len(out[0]["layers"]),24)
        self.assertEqual(set(cp.manifest["chunks"]),{"provisional-probe-test-pair"})
        with patch.object(t.p,"fit_layer",side_effect=AssertionError("refit")):
            self.assertEqual(t.run(cp,inp),out)
    def test_no_formal_run(self):
        with self.assertRaises(ValueError): t.run(CP(run_id="v0100-cpu04-formal"),{})
    def test_notebook(self):
        nb=json.loads((ROOT/"notebooks/phase_02_training/04_probe_training_v0100_provisional.ipynb").read_text())
        self.assertEqual(validate_notebook(nb),[])
        for c in nb["cells"]:
            if c["cell_type"]=="code": compile("".join(c["source"]),"provisional notebook","exec")
if __name__=="__main__": unittest.main()
