import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from main_experiment.common.local_storage import LocalStorage,SyncError
from main_experiment.common.rate_limit import RateLimiter
from main_experiment.common.checkpoint import Checkpoint
from main_experiment.common.dashboard import START,END,REGISTRY
from main_experiment.common.batch_api_client import ManagedAPI,make_request
from main_experiment.common.standard_limit import StandardLimiter
from test_batch_api import FakeAPI

class LocalStorageTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.remote=self.root/"remote.git"
        self.work=self.root/"work"
        self.git("init","--bare",str(self.remote))
        self.git("init","-b","main",str(self.work))
        self.git("-C",str(self.work),"config","user.name","test")
        self.git("-C",str(self.work),"config","user.email","test@example.com")
        (self.work/"README.md").write_text("# Thesis\n"+START+"\nold\n"+END+"\n# Other\n")
        self.git("-C",str(self.work),"add",".")
        self.git("-C",str(self.work),"commit","-m","initial")
        self.git("-C",str(self.work),"push",str(self.remote),"main")
        self.limiter=RateLimiter(self.root/"ledger",confirmed_idle=True)
    def git(self,*args):
        return subprocess.check_output(["git",*args],stderr=subprocess.DEVNULL)
    def open(self,name="local"):
        s=LocalStorage(self.root/name,"example/repo",None,self.limiter,"tech",remote=str(self.remote))
        self.addCleanup(s.close)
        return s
    def cp(self,s):
        return Checkpoint(s,"tech",code_commit="a",config_sha256="b")
    def remote_read(self,path):
        return self.git("--git-dir",str(self.remote),"show","main:"+path)
    def test_local_checkpoint_restart_and_single_sync(self):
        s=self.open();s.claim();c=self.cp(s)
        for n in range(100):
            c.save("chunk-"+str(n),"01_concept_candidates",{"data.json":b"{}"})
        self.assertEqual(s.statistics()["native_git_pushes"],1)
        self.assertEqual(self.limiter.snapshot()["used_last_hour"],0)
        self.assertEqual(s.pending_count(),101)
        with self.assertRaises(subprocess.CalledProcessError):
            self.remote_read(c.path)
        d=self.open();d.claim();r=self.cp(d)
        self.assertEqual(len(r.manifest["chunks"]),100)
        self.assertTrue(r.verify("chunk-99"))
        self.assertTrue(d.sync(force=True))
        self.assertEqual(d.pending_count(),0)
        self.assertEqual(d.statistics()["native_git_pushes"],2)
        self.assertEqual(len(json.loads(self.remote_read(c.path))["chunks"]),100)
        self.assertIn("tech",json.loads(self.remote_read(REGISTRY))["runs"])
    def test_owner_guard_prevents_other_machine(self):
        s=self.open();s.claim()
        other=self.open("other")
        with self.assertRaisesRegex(SyncError,"別端末"):
            other.claim()
    def test_lost_claim_push_cannot_start_until_published(self):
        s=self.open()
        original=s._git
        def fail(*args,**kwargs):
            if args[0]=="push":
                raise SyncError("offline")
            return original(*args,**kwargs)
        s._git=fail
        with self.assertRaises(SyncError):
            s.claim()
        d=self.open()
        self.assertEqual(d.pending_count(),1)
        d.claim()
        self.assertEqual(d.pending_count(),0)
        self.assertIsNotNone(self.remote_read(d.guard))
    def test_lost_push_response_reconciles_without_duplicate(self):
        s=self.open();s.claim();c=self.cp(s)
        c.save("data","01_concept_candidates",{"data.json":b"{}"})
        original=s._git
        def lost(*args,**kwargs):
            result=original(*args,**kwargs)
            if args[0]=="push":
                raise SyncError("lost response")
            return result
        s._git=lost
        self.assertTrue(s.sync(force=True))
        self.assertEqual(s.pending_count(),0)
        self.assertEqual(s.statistics()["native_git_pushes"],2)
        self.assertTrue(self.cp(self.open()).verify("data"))
    def external_change(self,path,content):
        self.git("-C",str(self.work),"pull","--ff-only",str(self.remote),"main")
        p=self.work/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(content)
        self.git("-C",str(self.work),"add",".")
        self.git("-C",str(self.work),"commit","-m","external")
        self.git("-C",str(self.work),"push",str(self.remote),"main")
    def test_unrelated_readme_change_preserved(self):
        s=self.open();s.claim();c=self.cp(s)
        c.save("data","01_concept_candidates",{"data.json":b"{}"})
        self.external_change("README.md",("# Thesis\n"+START+"\nold\n"+END+"\nNew text\n").encode())
        self.assertTrue(s.sync(force=True))
        self.assertIn(b"New text",self.remote_read("README.md"))
    def test_same_run_change_stops_and_preserves_pending(self):
        s=self.open();s.claim();c=self.cp(s)
        c.save("data","01_concept_candidates",{"data.json":b"{}"})
        self.external_change(s.root+"/other.json",b"{}")
        with self.assertRaisesRegex(SyncError,"同一run"):
            s.sync(force=True)
        self.assertGreater(s.pending_count(),0)
    def test_unsynced_api_intent_restart_does_not_resend(self):
        s=self.open();s.claim();c=self.cp(s);api=FakeAPI()
        std=StandardLimiter(self.root/"std",confirmed_idle=True)
        m=ManagedAPI(api,c,budget_usd=1,standard_limiter=std)
        m.prepare("job","01_concept_candidates",[make_request("a","Test",max_output_tokens=100,input_token_upper_bound=100)],mode="standard")
        def lost(**kwargs):
            api.standard_calls+=1
            raise TimeoutError()
        api.responses.create=lost
        with self.assertRaises(RuntimeError): m.submit("job")
        d=self.open();d.claim();m=ManagedAPI(api,self.cp(d),budget_usd=1,standard_limiter=std)
        with self.assertRaises(RuntimeError): m.submit("job")
        self.assertEqual(api.standard_calls,1)
        self.assertEqual(m.jobs["job"]["status"],"submitting")
        self.assertTrue(d.sync(force=True))
    def test_sync_is_deferred_until_interval_or_forced(self):
        s=self.open();s.claim();c=self.cp(s)
        c.save("data","01_concept_candidates",{"data.json":b"{}"})
        self.assertFalse(s.sync())
        self.assertTrue(s.sync(force=True))

    def test_open_phase_background_claim_and_resume(self):
        from unittest.mock import patch
        from main_experiment.common import phase1_runtime as runtime
        from main_experiment.common.validation import select_config_profile
        select_config_profile("v0100")
        self.addCleanup(select_config_profile,"legacy")
        for claimed in (False,True):
            with self.subTest(claimed=claimed):
                run_id="v0100-claim-regression-"+str(int(claimed))
                ledger=self.root/run_id
                opened=[]
                def local(*args,**kwargs):
                    s=LocalStorage(*args,**kwargs,remote=str(self.remote))
                    opened.append(s)
                    self.addCleanup(s.close)
                    return s
                if claimed:
                    s=local(ledger/"storage"/run_id,"example/repo",None,self.limiter,run_id)
                    s.claim()
                    self.assertIsNone(s.read_bytes(s.manifest_path,missing_ok=True))
                kwargs=dict(run_id=run_id,code_commit="a"*40,step="01_concept_candidates",
                            mode="background",model_size="0.5B",resume=False,scope="test",
                            api_budget=1,max_active_batches=1,queue_limit=200000,
                            external_tokens=40000,confirmed_idle=True,ledger_dir=ledger,
                            github_token=None,api_key="test",storage_mode="sqlite-git-v1")
                with patch.object(runtime,"LocalStorage",side_effect=local), patch.object(runtime,"is_colab",return_value=False), patch("openai.OpenAI") as provider:
                    p=runtime.open_phase(**kwargs)
                    self.assertEqual(p.cp.head,opened[-1].head())
                    self.assertTrue(p.cp.verify("phase1-run-settings"))
                    p.cp.save("regression-data","01_concept_candidates",{"data.json":b"{}"})
                    q=runtime.open_phase(**{**kwargs,"resume":True})
                    self.assertEqual(q.cp.head,opened[-1].head())
                    self.assertTrue(q.cp.verify("regression-data"))
                    q.cp.save("after-resume","01_concept_candidates",{"data.json":b"{}"})
                    self.assertTrue(q.cp.verify("after-resume"))
                    provider.return_value.responses.create.assert_not_called()
                    self.assertFalse(q.cp.manifest.get("api_jobs"))

    def test_m013_migration_preserves_jobs_and_resumes(self):
        from unittest.mock import patch
        from main_experiment.common import phase1_runtime as runtime
        from main_experiment.common.m013_migration import RUN,OLD,STEP,REQUESTS
        from main_experiment.common.m014_migration import PREVIOUS,STEP as STEP02
        from main_experiment.common import m015_migration as m015
        from main_experiment.common.phase1_probe_texts import collect_audit,duplicate_results,M015_REQUEST_ID
        from test_phase1_probe_texts import M015RecoveryTests
        from main_experiment.common.validation import select_config_profile,json_bytes,sha256
        from test_background_api import Provider
        select_config_profile("v0100")
        self.addCleanup(select_config_profile,"legacy")
        provider=Provider()
        ledger=self.root/"m013"
        opened=[]
        def local(*args,**kwargs):
            s=LocalStorage(*args,**kwargs,remote=str(self.remote))
            opened.append(s)
            self.addCleanup(s.close)
            return s
        kwargs=dict(run_id=RUN,code_commit=OLD,step=STEP,mode="background",model_size="0.5B",
                    resume=None,scope={"categories":[["c01","vehicles",2]],"target_concepts":2},
                    api_budget=1,max_active_batches=1,queue_limit=200000,external_tokens=40000,
                    confirmed_idle=True,ledger_dir=ledger,github_token=None,api_key="test",
                    storage_mode="sqlite-git-v1",confirm_single_writer=True)
        with patch.object(runtime,"LocalStorage",side_effect=local), patch.object(runtime,"is_colab",return_value=False), patch("openai.OpenAI",return_value=provider):
            p=runtime.open_phase(**kwargs)
            for cid in ("x-fixed","xaudit-c01","xfixed-c01","xraw-c01","yraw-c01-01","yraw-c01-02"):
                p.cp.save(cid,STEP,{"data.json":b"{}"})
            for i,cid in enumerate(sorted(REQUESTS)):
                jid="bg-test-"+str(i)
                p.api.prepare_one(jid,STEP,make_request(cid,"old prompt",max_output_tokens=100,input_token_upper_bound=100))
                job=p.api.submit(jid)
                if cid!="yaudit-c01-01":
                    provider.finish(job["response_id"])
                    p.api.poll(jid)
            p.cp.storage.sync(force=True)
            before=json_bytes(p.cp.manifest)
            jobs=json_bytes(p.api.jobs)
            chunks=dict(p.cp.manifest["chunks"])
            new={**kwargs,"code_commit":PREVIOUS}
            with self.assertRaisesRegex(RuntimeError,"固定コード"):
                runtime.open_phase(**new)
            with self.assertRaisesRegex(RuntimeError,"M013"):
                runtime.open_phase(**{**new,"m013_approval":"invalid"})
            q=runtime.open_phase(**{**new,"m013_approval":"M013"})
            self.assertEqual(q.cp.manifest["code_commit"],PREVIOUS)
            self.assertEqual(json_bytes(q.api.jobs),jobs)
            self.assertEqual({k:q.cp.manifest["chunks"][k] for k in chunks},chunks)
            event=q.cp.manifest["transport_history"][-1]
            self.assertEqual(event["previous_manifest_sha256"],sha256(before))
            self.assertEqual(event["api_jobs_sha256"],sha256(jobs))
            self.assertTrue(q.cp.verify("transport-policy-0002"))
            self.assertEqual(q.cp.storage.pending_count(),0)
            # Restart with the same code and approval; no duplicate migration event.
            r=runtime.open_phase(**{**new,"m013_approval":"M013"})
            self.assertEqual(len(r.cp.manifest["transport_history"]),2)
            r.start()
            self.assertEqual(r.result("yaudit-c01-02","new prompt"),"result")
            self.assertIsNone(r.result("yaudit-c01-01","new prompt"))
            self.assertEqual(r.wanted,{})
            self.assertEqual(provider.sent,6)
            active=next(j for j in r.api.jobs.values() if j["request_ids"]==["yaudit-c01-01"])
            provider.finish(active["response_id"])
            r.scheduler.last_poll.clear()
            r.start()
            self.assertEqual(r.result("yaudit-c01-01","new prompt"),"result")
            self.assertEqual(provider.sent,6)
            with self.assertRaisesRegex(RuntimeError,"固定コード"):
                runtime.open_phase(**kwargs)

            # M014 is rejected before 01 completion; no code or request state changes.
            handoff={**new,"code_commit":m015.PREVIOUS,"step":STEP02,"resume":True}
            with self.assertRaises(RuntimeError):
                runtime.open_phase(**{**handoff,"m014_approval":"M014"})
            self.assertEqual(provider.sent,6)
            for cid in ("yaudit-c01-01","yaudit-c01-02","rank-c01-01","rank-c01-02"):
                r.cp.save(cid,STEP,{"data.json":b"{}"})
            r.cp.publish_progress(STEP,{"status":"completed","counts":{"x_ranked":2,"y_ranked":40,"formal_adopted":0}})
            r.cp.storage.sync(force=True)
            before=json_bytes(r.cp.manifest)
            jobs=json_bytes(r.api.jobs)
            chunks=dict(r.cp.manifest["chunks"])
            with self.assertRaisesRegex(RuntimeError,"固定コード"):
                runtime.open_phase(**handoff)
            with self.assertRaisesRegex(RuntimeError,"M014"):
                runtime.open_phase(**{**handoff,"m014_approval":"invalid"})
            h=runtime.open_phase(**{**handoff,"m014_approval":"M014"})
            self.assertEqual(h.cp.manifest["code_commit"],m015.PREVIOUS)
            self.assertEqual(json_bytes(h.api.jobs),jobs)
            self.assertEqual({k:h.cp.manifest["chunks"][k] for k in chunks},chunks)
            event=h.cp.manifest["transport_history"][-1]
            self.assertEqual(event["previous_manifest_sha256"],sha256(before))
            self.assertEqual(event["api_jobs_sha256"],sha256(jobs))
            self.assertTrue(h.cp.verify("transport-policy-0003"))
            self.assertEqual(h.cp.storage.pending_count(),0)
            again=runtime.open_phase(**{**handoff,"m014_approval":"M014"})
            self.assertEqual(len(again.cp.manifest["transport_history"]),3)
            self.assertEqual(json_bytes(again.api.jobs),jobs)
            self.assertEqual(provider.sent,6)
            with self.assertRaisesRegex(RuntimeError,"固定コード"):
                runtime.open_phase(**new)

            # M015: a collected malformed audit plus a still-active request.
            h=again
            for jid,cid in (("bg-m015-target",M015_REQUEST_ID),("bg-m015-active","pt-explore-other")):
                h.api.prepare_one(jid,STEP02,make_request(cid,"original prompt",max_output_tokens=4000,input_token_upper_bound=100))
                job=h.api.submit(jid)
                if cid==M015_REQUEST_ID:
                    provider.finish(job["response_id"])
                    provider.objects[job["response_id"]]["output"]=[{"type":"message","content":[{"type":"output_text","text":M015RecoveryTests.RAW}]}]
                    h.api.poll(jid)
            h.cp.publish_progress(STEP02,{"status":"running","counts":{"mode":"explore","generated":192,"audited":192}})
            h.cp.storage.sync(force=True)
            baseline={"source_commit":"fixture","jobs":{jid:{k:j[k] for k in ("request_ids","response_id","input_sha256","step_id","status","event")} for jid,j in h.api.jobs.items()},
                      "chunks":{cid:[[a["path"],a["sha256"]] for a in c["artifacts"]] for cid,c in h.cp.manifest["chunks"].items()}}
            jobs=json_bytes(h.api.jobs)
            chunks=dict(h.cp.manifest["chunks"])
            previous=json_bytes(h.cp.manifest)
            recovery={**handoff,"code_commit":"d"*40}
            with patch.object(m015,"approved_snapshot",return_value=baseline):
                with self.assertRaisesRegex(RuntimeError,"固定コード"):
                    runtime.open_phase(**recovery)
                with self.assertRaisesRegex(RuntimeError,"M015"):
                    runtime.open_phase(**{**recovery,"m015_approval":"invalid"})
                bad={**baseline,"jobs":{**baseline["jobs"],"bg-m015-active":{**baseline["jobs"]["bg-m015-active"],"response_id":"wrong"}}}
                with patch.object(m015,"approved_snapshot",return_value=bad):
                    with self.assertRaisesRegex(RuntimeError,"M015"):
                        runtime.open_phase(**{**recovery,"m015_approval":"M015"})
                u=runtime.open_phase(**{**recovery,"m015_approval":"M015"})
                self.assertEqual(json_bytes(u.api.jobs),jobs)
                self.assertEqual({k:u.cp.manifest["chunks"][k] for k in chunks},chunks)
                self.assertEqual(u.cp.manifest["code_commit"],"d"*40)
                event=u.cp.manifest["transport_history"][-1]
                self.assertEqual(event["previous_manifest_sha256"],sha256(previous))
                self.assertEqual(event["api_jobs_sha256"],sha256(jobs))
                self.assertTrue(u.cp.verify("transport-policy-0004"))
                self.assertEqual(u.cp.storage.pending_count(),0)
                u=runtime.open_phase(**{**recovery,"m015_approval":"M015"})
                self.assertEqual(len(u.cp.manifest["transport_history"]),4)
                u.start()
                rows=[{"id":v} for v in M015RecoveryTests.EXPECTED]
                key=M015_REQUEST_ID+"-quality"
                out=collect_audit(u,key,M015_REQUEST_ID,"original prompt",duplicate_results,rows,4000)
                self.assertEqual(len(out),12)
                self.assertEqual(u.wanted,{})
                self.assertEqual(u.staged[key]["artifacts"]["audit_response.txt"],M015RecoveryTests.RAW.encode())
                self.assertEqual(provider.sent,8)
                active=u.api.jobs["bg-m015-active"]
                provider.finish(active["response_id"])
                u.scheduler.last_poll.clear()
                u.start()
                self.assertEqual(u.result("pt-explore-other","original prompt",max_output=4000),"result")
                self.assertEqual(provider.sent,8)
