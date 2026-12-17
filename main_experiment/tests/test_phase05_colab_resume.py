"""Regression for 05 checkpoint read after save_batch changes manifest identity."""
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from main_experiment.run_phase05_colab import _saved_record

class ManifestRefreshTests(unittest.TestCase):
    def test_newly_committed_probe_uses_latest_manifest(self):
        old={"chunks":{}}
        cp=SimpleNamespace(manifest=old,verify=lambda key: True)
        self.assertIsNone(_saved_record(cp,"05-probe-c01-01-20"))
        cp.manifest={"chunks":{"05-probe-c01-01-20":{"artifacts":[]}}}
        with patch("main_experiment.run_phase05_colab.p05.get",
                   return_value={"pair_id":"c01-01-20","probe_pass":True}) as get:
            result=_saved_record(cp,"05-probe-c01-01-20")
        self.assertTrue(result["probe_pass"])
        get.assert_called_once_with(cp,"05-probe-c01-01-20")
        self.assertNotIn("05-probe-c01-01-20",old["chunks"])

    def test_corrupted_checkpoint_fails_closed(self):
        cp=SimpleNamespace(manifest={"chunks":{"05-probe-c01-01-20":{}}},
                           verify=lambda key: False)
        with self.assertRaisesRegex(ValueError,"failed validation"):
            _saved_record(cp,"05-probe-c01-01-20")

    def test_run_identity_kept_stable(self):
        from main_experiment.run_phase05_colab import RUN_IDENTITY_CODE
        self.assertEqual(RUN_IDENTITY_CODE,
                         "30a84a4485494b86ab71fbf3560c57e33c7f84e8")

if __name__=="__main__":
    unittest.main()
