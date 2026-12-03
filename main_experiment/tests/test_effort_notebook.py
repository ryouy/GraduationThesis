import ast,json,unittest
from pathlib import Path
from main_experiment.common.validation import validate_notebook

class EffortNotebookTests(unittest.TestCase):
    def test_notebook_structure_and_no_default_paid_calls(self):
        root=Path(__file__).resolve().parents[2]
        nb=json.loads((root/"experiments/2026-12/1203_reasoning_effort_comparison/reasoning_effort_comparison.ipynb").read_text())
        self.assertEqual(validate_notebook(nb),[])
        code="\n".join("".join(c["source"]) for c in nb["cells"] if c["cell_type"]=="code")
        ast.parse(code)
        for flag in ["RUN_MEDIUM = False","RUN_LOW = False","SOURCE_WRITER_STOPPED = False","EXCLUSIVE_STANDARD = False","CONFIRMED_DAILY_REMAINING = 0"]:
            self.assertIn(flag,code)
