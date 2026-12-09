import json
import unittest
from pathlib import Path
from main_experiment.common.validation import validate_notebook,ROOT

class NotebookTests(unittest.TestCase):
    def test_notebooks(self):
        path=ROOT/"notebooks"/"phase_01_preparation"
        for name in ("01_concept_candidates","02_probe_text_generation"):
            notebook=json.loads((path/(name+".ipynb")).read_text())
            self.assertEqual(validate_notebook(notebook),[])
            code=[c for c in notebook["cells"] if c["cell_type"]=="code"]
            self.assertGreaterEqual(len(code),10)
            for i,c in enumerate(code):
                compile("".join(c["source"]),f"{name}:{i}","exec")
            self.assertIn("DRY_RUN = True","".join(code[0]["source"]))
            self.assertIn("API_BUDGET_USD = None","".join(code[0]["source"]))

    def test_v0100_local_notebooks_compile(self):
        path=ROOT/"notebooks"/"phase_01_preparation"
        for name in ("01_concept_candidates_v0100_local","02_probe_text_generation_v0100_local"):
            notebook=json.loads((path/(name+".ipynb")).read_text())
            self.assertEqual(validate_notebook(notebook),[])
            code=[c for c in notebook["cells"] if c["cell_type"]=="code"]
            for i,c in enumerate(code):
                compile("".join(c["source"]),f"{name}:{i}","exec")
            self.assertIn("INTEGRATION_TEST = True","".join(code[0]["source"]))
            self.assertIn("BACKGROUND_INTEGRATION_REVIEWED = False","".join(code[0]["source"]))
