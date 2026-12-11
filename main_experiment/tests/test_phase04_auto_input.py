"""Regression checks for the new auto-input notebook; no network or run writes."""
import json
import re
import unittest
from types import SimpleNamespace
from pathlib import Path
from main_experiment.common.validation import validate_notebook, ROOT, sha256

NOTEBOOK=ROOT/"notebooks/phase_02_training/04_probe_training_v0100_auto_input.ipynb"
REF="a"*40
SOURCE_REF="b"*40
SOURCE_RUN="v0100-source"

class TestAutoInput(unittest.TestCase):
    def setUp(self):
        self.nb=json.loads(NOTEBOOK.read_text())
        self.raw=b'fixed source manifest'
        self.manifests={
            SOURCE_RUN:dict(mode="test",chunks={"probe-approved-explore-pair":{}}),
            "v0100-gpu03-ready":dict(chunks={"probe-hidden-source":{},"probe-hidden-train-pair-0000":{},"probe-hidden-explore-pair-0000":{}}),
            "v0100-provisional-gpu03-forbidden":dict(chunks={"probe-hidden-source":{}}),
        }
        self.src=dict(source_run=SOURCE_RUN,source_commit=SOURCE_REF,source_manifest_sha256=sha256(self.raw))
        self.tree={f"main_experiment/runs/{rid}/manifest.json":"blob" for rid in self.manifests}
        self.storage=SimpleNamespace(tree_blobs=lambda ref:self.tree,read_bytes=lambda *a,**kw:self.raw)
        def snapshot(storage,run,ref):
            return SimpleNamespace(manifest=self.manifests[run],run=run)
        def read(gpu,key):
            return json.dumps(self.src).encode()
        ns={"p":SimpleNamespace(snapshot=snapshot,read=read),"sha256":sha256}
        cell=next(c for c in self.nb["cells"] if c["cell_type"]=="code" and "def discover_gpu_run(" in "".join(c["source"]))
        exec(compile("".join(cell["source"]),"auto_input","exec"),ns)
        self.discover=ns["discover_gpu_run"]
    def test_notebook_syntax(self):
        self.assertEqual(validate_notebook(self.nb),[])
        for c in self.nb["cells"]:
            if c["cell_type"]=="code":
                compile("".join(c["source"]),"auto_input","exec")
    def test_ready(self):
        self.assertEqual(self.discover(self.storage,REF,"explore"),"v0100-gpu03-ready")
    def test_only_provisional(self):
        del self.tree["main_experiment/runs/v0100-gpu03-ready/manifest.json"]
        with self.assertRaisesRegex(RuntimeError,"正式承認済み03"):
            self.discover(self.storage,REF,"explore")
    def test_explicit_provisional(self):
        with self.assertRaisesRegex(RuntimeError,"正式承認済み03"):
            self.discover(self.storage,REF,"explore","v0100-provisional-gpu03-forbidden")
    def test_forbidden_source(self):
        self.src["formal_use_forbidden"]=True
        with self.assertRaisesRegex(RuntimeError,"正式承認済み03"):
            self.discover(self.storage,REF,"explore")
    def test_incomplete(self):
        del self.manifests["v0100-gpu03-ready"]["chunks"]["probe-hidden-explore-pair-0000"]
        with self.assertRaisesRegex(RuntimeError,"正式承認済み03"):
            self.discover(self.storage,REF,"explore")
    def test_explicit_truncated(self):
        self.storage.tree_blobs=lambda ref:None
        self.assertEqual(self.discover(self.storage,REF,"explore","v0100-gpu03-ready"),"v0100-gpu03-ready")
if __name__=="__main__": unittest.main()
