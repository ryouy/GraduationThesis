"""Offline structural contract tests for the seven canonical Colab notebooks.

No GPU, paid APIs, or GitHub writes are performed by these tests.
"""
import ast
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NOTEBOOK_ROOT = ROOT / "main_experiment/notebooks/reproducible_colab"
FILENAMES = {
    "01": "01_concept_candidates.ipynb",
    "02": "02_probe_text_generation.ipynb",
    "03": "03_probe_hidden_states.ipynb",
    "04": "04_probe_training.ipynb",
    "05": "05_concept_selection.ipynb",
    "06": "06_cue_generation_export.ipynb",
    "07": "07_cue_selection.ipynb",
}


class CanonicalNotebookTests(unittest.TestCase):
    def notebook(self, phase):
        file = NOTEBOOK_ROOT / FILENAMES[phase]
        data = json.loads(file.read_text(encoding="utf-8"))
        self.assertEqual(data["nbformat"], 4)
        return data

    def test_all_seven_have_parseable_code_and_explanation(self):
        self.assertEqual(len(FILENAMES), 7)
        for phase in FILENAMES:
            with self.subTest(phase=phase):
                nb = self.notebook(phase)
                for i, cell in enumerate(nb["cells"]):
                    if cell["cell_type"] != "code":
                        continue
                    self.assertGreater(i, 0)
                    self.assertEqual(nb["cells"][i - 1]["cell_type"], "markdown")
                    source = "".join(cell["source"])
                    ast.parse(source, filename=FILENAMES[phase])
                    self.assertNotIn("ipywidgets", source)
                    self.assertNotIn("UI[", source)

    def test_forms_default_to_no_execution(self):
        for phase in FILENAMES:
            with self.subTest(phase=phase):
                source = "".join(self.notebook(phase)["cells"][2]["source"])
                self.assertIn("#@title", source)
                self.assertIn("#@param", source)
                self.assertIn("RUN_NOW = False", source)

    def test_03_and_04_are_independent(self):
        nb03 = self.notebook("03")
        nb04 = self.notebook("04")
        cfg03 = "".join(nb03["cells"][4]["source"])
        cfg04 = "".join(nb04["cells"][4]["source"])
        self.assertIn('ACTION="03 only"', cfg03)
        self.assertIn('ACTION="04 only"', cfg04)
        for nb in (nb03, nb04):
            self.assertNotIn("03+04", "".join(nb["cells"][2]["source"]))
        self.assertFalse(any("03_04" in name for name in FILENAMES.values()))

    def test_05_requires_independent_confirmation_and_bh(self):
        nb = self.notebook("05")
        text = "\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code")
        self.assertIn("confirmation.run_confirmation(", text)
        self.assertIn('confirmation_result["confirmation_complete"] is True', text)
        self.assertIn("MAX_CONFIRM_CALLS", text)
        self.assertIn("HUMAN_REVIEW_CSV", text)
        self.assertIn("CONFIRM_HELPER_BLOB_SHA", text)
        self.assertNotIn("SKIP_CONFIRMATION", text)

    def test_confirmation_module_compiles_and_includes_strict_gates(self):
        module = ROOT / "main_experiment/tools/phase05_independent_confirmation.py"
        source = module.read_text(encoding="utf-8")
        ast.parse(source, filename=str(module))
        for contract in (
            "9999", "human", "audit", "p04mod.evaluate(",
            "p05mod.finalize(", "Unresolved paid API intent", "all_results",
        ):
            self.assertIn(contract, source)


if __name__ == "__main__":
    unittest.main()
