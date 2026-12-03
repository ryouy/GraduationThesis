import json
import tempfile
import unittest
from pathlib import Path
from main_experiment.common.validation import sha256, safe_path, validate_notebook, config, config_digest
from main_experiment.common.rate_limit import RateLimiter, RateLimitError, prepare_github_session
from main_experiment.common.checkpoint import Checkpoint
from main_experiment.common.dashboard import make_dashboard, START, END, REGISTRY, replace_section, chart_files, CHART_DIR

class FakeStorage:
    def __init__(self, limiter):
        self.limiter=limiter
        self.data={"README.md":("# Thesis\n\n"+START+"\nold\n"+END+"\n\n# Other").encode()}
        self.revision="initial"
    def head(self): return self.revision
    def read_bytes(self,path,**kwargs):
        return self.data.get(path)
    def commit_batch(self,files,*,expected_head,message):
        if expected_head!=self.revision:
            raise RuntimeError("conflict")
        self.data.update(files)
        self.revision=sha256(message.encode())
        return self.revision

class CommonTests(unittest.TestCase):
    def test_config(self):
        self.assertEqual(len(config("experiment")["categories"]),10)
        self.assertEqual(sum(len(x["steps"]) for x in config("phases")["phases"]),20)
        self.assertEqual(len(config_digest()),64)
    def test_paths(self):
        for p in ("../secret","/absolute","a//b","a/../b"):
            with self.assertRaises(ValueError): safe_path(p)
    def test_japanese_cells(self):
        self.assertEqual(validate_notebook({"cells":[{"cell_type":"markdown","source":["日本語の説明"]},{"cell_type":"code","source":["print(1)"]}]}),[])
        self.assertEqual(validate_notebook({"cells":[{"cell_type":"code"},{"cell_type":"markdown","source":["English"]},{"cell_type":"code"}]}),[0,2])
    def test_rolling_limit_and_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            now=[10000.]
            path=Path(tmp)/"ledger.json"
            limit=RateLimiter(path,confirmed_idle=True,clock=lambda:now[0])
            for _ in range(450): limit.acquire()
            with self.assertRaises(RateLimitError): limit.acquire()
            for _ in range(50): limit.acquire(reserve=True)
            with self.assertRaises(RateLimitError): limit.acquire(reserve=True)
            other=RateLimiter(path,clock=lambda:now[0])
            self.assertEqual(other.snapshot()["remaining"],0)
            now[0]+=3601
            other.acquire()
            self.assertEqual(other.snapshot()["remaining"],499)
    def test_cold_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            now=[10000.]
            limit=RateLimiter(Path(tmp)/"ledger.json",clock=lambda:now[0])
            with self.assertRaises(RateLimitError): limit.acquire(reserve=True)
            now[0]+=3601
            limit.acquire()
    def test_initial_confirmation_reopens_legacy_empty_ledger(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"github.json"
            path.write_text(json.dumps({"timestamps":[],"block_until":13600}))
            now=lambda:10000.
            prompts=[]
            state=prepare_github_session(path,clock=now,ask=lambda q: prompts.append(q) or "y")
            self.assertEqual(len(prompts),1)
            self.assertEqual(state["blocked_until_epoch"],0)
            other=RateLimiter(path,clock=now)
            other.acquire()
            self.assertEqual(other.snapshot()["used_last_hour"],1)

    def test_initial_confirmation_decline_and_retry(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"github.json"
            now=lambda:10000.
            with self.assertRaisesRegex(RateLimitError,"初回の利用履歴未確認.*JST"):
                prepare_github_session(path,clock=now,ask=lambda _: "n")
            state=prepare_github_session(path,clock=now,ask=lambda _: "yes")
            self.assertEqual(state["normal_remaining"],450)
            self.assertEqual(state["bootstrap_until_epoch"],0)

    def test_confirmation_preserves_server_limit_and_usage(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"github.json"
            now=[10000.]
            limit=RateLimiter(path,confirmed_idle=True,clock=lambda:now[0])
            limit.acquire()
            limit.observe({"Retry-After":"7200"})
            with self.assertRaisesRegex(RateLimitError,"GitHubからの制限通知"):
                prepare_github_session(path,confirmed_idle=True,clock=lambda:now[0],
                                       ask=lambda _: self.fail("server block must not prompt"))
            other=RateLimiter(path,clock=lambda:now[0],confirmed_idle=True)
            self.assertEqual(other.snapshot()["used_last_hour"],1)
            self.assertEqual(other.snapshot()["server_blocked_until_epoch"],17200)
            now[0]+=3601
            with self.assertRaises(RateLimitError):
                RateLimiter(path,clock=lambda:now[0],confirmed_idle=True).acquire()

    def test_warm_restart_does_not_ask_or_reset_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"github.json"
            now=lambda:10000.
            RateLimiter(path,confirmed_idle=True,clock=now).acquire()
            state=prepare_github_session(path,clock=now,ask=lambda _: self.fail("unexpected prompt"))
            self.assertEqual(state["used_last_hour"],1)
            self.assertEqual(state["normal_remaining"],449)

    def test_checkpoint_resume_and_corruption(self):
        with tempfile.TemporaryDirectory() as tmp:
            limit=RateLimiter(Path(tmp)/"ledger.json",confirmed_idle=True)
            s=FakeStorage(limit)
            c=Checkpoint(s,"test",code_commit="a",config_sha256="b")
            c.save("chunk-01","01_concept_candidates",{"data.csv":b"x\n"},units=1)
            d=Checkpoint(s,"test",code_commit="a",config_sha256="b")
            self.assertEqual(d.pending(["chunk-01","chunk-02"]),["chunk-02"])
            with self.assertRaises(RuntimeError):
                d.save("chunk-01","01_concept_candidates",{"data.csv":b"changed"},units=1)
            path=d.manifest["chunks"]["chunk-01"]["artifacts"][0]["path"]
            s.data[path]=b"bad"
            with self.assertRaises(RuntimeError): d.verify("chunk-01")
    def test_checkpoint_batch(self):
        with tempfile.TemporaryDirectory() as tmp:
            limit=RateLimiter(Path(tmp)/"ledger.json",confirmed_idle=True)
            s=FakeStorage(limit)
            c=Checkpoint(s,"batch",code_commit="a",config_sha256="b")
            c.save_batch([{"chunk_id":"one","step_id":"01_concept_candidates","artifacts":{"one.csv":b"a"},"units":1},
                          {"chunk_id":"two","step_id":"01_concept_candidates","artifacts":{"two.csv":b"b"},"units":2}])
            self.assertEqual(len(c.manifest["chunks"]),2)
            self.assertEqual(c.pending(["one","two"]),[])
            self.assertEqual(len(s.data),10)
            self.assertIn(b'0 / 20',s.data['README.md'])
            self.assertIn(b'# Other',s.data['README.md'])
            self.assertIn(b'batch',s.data[REGISTRY])
    def test_dashboard_no_fake_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=make_dashboard(tmp)
            self.assertEqual(d["runs"],[])
            self.assertEqual(len(d["phases"]),4)
    def test_dashboard_saved_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); run=root/"runs"/"demo";run.mkdir(parents=True)
            (run/"manifest.json").write_text(json.dumps({"schema":1,"run_id":"demo","mode":"test","chunks":{"a":{"step_id":"01_concept_candidates","units":3,"artifacts":[{"bytes":20}]}}}))
            d=make_dashboard(root)["runs"][0]
            self.assertEqual(d["steps"]["01_concept_candidates"]["saved"],3)
            self.assertEqual(d["metrics"]["saved_bytes"],20)
            self.assertEqual(d["mode"],"test")


    def test_progress_preserves_readme_and_separates_test(self):
        with tempfile.TemporaryDirectory() as tmp:
            s=FakeStorage(RateLimiter(Path(tmp)/"ledger.json",confirmed_idle=True))
            prod=Checkpoint(s,"real",code_commit="a",config_sha256="b",mode="main")
            prod.save("one","01_concept_candidates",{"a.csv":b"x"},units=3,
                      progress={"status":"running","target":200})
            test=Checkpoint(s,"test",code_commit="a",config_sha256="b",mode="test")
            test.save("one","01_concept_candidates",{"a.csv":b"x"},units=5,
                      progress={"status":"completed","target":5})
            body=s.data["README.md"].decode()
            self.assertIn("本実験・準備：real",body)
            self.assertIn("技術テスト：test",body)
            self.assertIn("3 / 200",body)
            self.assertIn("5 / 5",body)
            self.assertIn("# Other",body)
            self.assertIn("main_experiment/runs/phase_progress.svg",body)
            self.assertIn("main_experiment/runs/test/phase_progress.svg",body)
            self.assertIn("main_experiment/runs/real/progress.md",body)
            self.assertIn("main_experiment/runs/test/progress.md",body)
            self.assertEqual(len(json.loads(s.data[REGISTRY])["runs"]),2)

    def test_progress_marker_failure(self):
        with self.assertRaises(RuntimeError):
            replace_section("# No markers",{"schema":1,"runs":{}})

    def test_progress_graphs_no_test_pollution(self):
        import xml.etree.ElementTree as ET
        ns={"s":"http://www.w3.org/2000/svg"}
        with tempfile.TemporaryDirectory() as tmp:
            s=FakeStorage(RateLimiter(Path(tmp)/"ledger.json",confirmed_idle=True))
            prod=Checkpoint(s,"main",code_commit="a",config_sha256="b",mode="main")
            prod.save("one","01_concept_candidates",{"a.csv":b"x"},units=1,progress={"status":"completed"})
            main_svg=s.data[CHART_DIR+"/phase_progress.svg"]
            root=ET.fromstring(main_svg)
            self.assertTrue(any(t.text=="1 / 2" for t in root.findall(".//s:text",ns)))
            self.assertTrue(any(r.get("width")=="172.00" for r in root.findall(".//s:rect",ns)))
            category=ET.fromstring(s.data[CHART_DIR+"/category_progress.svg"])
            self.assertTrue(any(t.text=="— / 10" for t in category.findall(".//s:text",ns)))
            test=Checkpoint(s,"test",code_commit="a",config_sha256="b",mode="test")
            test.save("one","01_concept_candidates",{"a.csv":b"x"},units=1,progress={"status":"completed"})
            self.assertEqual(s.data[CHART_DIR+"/phase_progress.svg"],main_svg)
            self.assertIn(CHART_DIR+"/test/phase_progress.svg",s.data)

    def test_progress_graphs_initial(self):
        import xml.etree.ElementTree as ET
        graphs=chart_files(None)
        self.assertEqual(len(graphs),2)
        for svg in graphs.values():
            root=ET.fromstring(svg)
            self.assertTrue(root.tag.endswith("svg"))
        self.assertIn(b"0 / 2",graphs[CHART_DIR+"/phase_progress.svg"])
        self.assertIn(b"0 / 10",graphs[CHART_DIR+"/category_progress.svg"])
