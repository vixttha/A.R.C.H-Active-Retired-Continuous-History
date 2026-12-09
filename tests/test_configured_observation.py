"""Ordinary isolated configurable observation tests; no schedule installation."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"distribution/tools"))
import arch_core as core
import arch_storage as storage


def fixture_refresh(store, **kwargs):
    return storage.refresh_observation(store,actor="fixture operator",verifier=lambda q:{"request":q,"allowed":q["required_role"]=="Operator","reference":"synthetic fixture grant"},**kwargs)

A="a"*40
T0,T1,T2=[f"2026-12-08T00:0{i}:00Z" for i in range(3)]
def snap(refs):
    return {"refs":refs,"pages":1,"coverage":"complete","limitations":[]}
def grant(role):
    return lambda q:{"request":q,"allowed":q["required_role"]==role,"reference":"synthetic "+role}

class ConfiguredObservationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        subprocess.run(["git","init","--bare","--initial-branch=main",self.tmp.name],check=True,capture_output=True)
        self.store=storage.BareGitStore(self.tmp.name)
        tree=self.store.git("mktree",data=b"").decode().strip()
        self.main=self.store.git("commit-tree",tree,"-m","fixture").decode().strip()
        self.store.git("update-ref","refs/heads/main",self.main)
        self.store.git("update-ref","refs/heads/work",self.main)
        package={p:(ROOT/("LICENSE" if p=="LICENSE" else "distribution/"+p)).read_text(encoding="utf-8") for p in core.PACKAGE_PATHS}
        staged=core.prepare_installation(42,"fixture/consumer","main",self.main,os.environ.get("GITHUB_SHA",A),
               snap({"main":self.main,"work":self.main}),package,{p:core.git_blob_sha(v) for p,v in package.items()},T0)
        first=self.store.create(staged["files"],self.main)
        self.store.git("update-ref",storage.REF,first,"0"*40)
        self.head=fixture_refresh(self.store,expected_head=first,provider_id=42,repository="fixture/consumer",
            snapshot=snap({"main":self.main,"work":self.main,"A.R.C.H":first}),recorded_at=T1,authorization="fixture")["candidate"]
    def configure(self,head,**kw):
        state=storage.load_tree(self.store.tree(head))
        return storage.publish_observation_policy(self.store,**({"provider_id":42,"repository":"fixture/consumer",
               "expected_head":head,"mode":"interval","interval_seconds":60,"expected_policy_digest":core.library_digest(state["config/policy.json"]),
               "actor":"fixture owner","authorization":"fixture","recorded_at":T2,"verifier":grant("Approver")} | kw))
    def trigger(self,head,**kw):
        return storage.refresh_configured_observation(self.store,**({"provider_id":42,"repository":"fixture/consumer",
            "expected_head":head,"actor":"fixture operator","authorization":"fixture","verifier":grant("Operator")} | kw))
    def test_opt_in_due_refresh_manual_and_not_due(self):
        self.assertEqual(self.trigger(self.head)["status"],"manual_mode")
        with self.assertRaises(ValueError):
            self.configure(self.head,verifier=grant("Reporter"))
        config=self.configure(self.head)
        self.assertFalse(config["schedule_activated"])
        head=config["candidate"]
        with self.assertRaises(ValueError):
            self.trigger(head,verifier=grant("Reader"))
        self.assertEqual(self.store.head(),head)
        result=self.trigger(head)
        self.assertEqual(result["status"],"verified")
        now=result["candidate"]
        self.assertEqual(self.trigger(now)["status"],"not_due")
        disabled=self.configure(now,mode="manual",interval_seconds=None,recorded_at=core.now())
        self.assertEqual(self.trigger(disabled["candidate"])["status"],"manual_mode")
        self.assertEqual(self.store.git("show-ref","--hash","refs/heads/main").decode().strip(),self.main)
        self.assertEqual(self.store.git("show-ref","--hash","refs/heads/work").decode().strip(),self.main)

    def test_failed_due_attempt_preserves_previous_facts(self):
        head=self.configure(self.head)["candidate"]
        original=storage.collect_bare_observation
        def fail(*args,**kw):
            raise ValueError("fixture read failure")
        storage.collect_bare_observation=fail
        try:
            result=self.trigger(head)
        finally:
            storage.collect_bare_observation=original
        state=storage.load_tree(self.store.tree(result["candidate"]))
        view=core.repository_library(state,result["candidate"],core.now())
        self.assertEqual(view["coverage"],"failed")
        self.assertEqual(view["last_successful_observation_at"],T1)
        self.assertEqual(view["counts"]["unresolved"],3)
        self.assertEqual(self.trigger(result["candidate"])["status"],"not_due")

if __name__=="__main__":
    unittest.main()
