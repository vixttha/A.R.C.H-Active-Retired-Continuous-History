"""Ordinary backward-compatible receipt, failed-scan and timing tests."""
import copy
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT / "distribution/tools"))
import arch_core as core
import arch_storage as storage


def fixture_refresh(store, **kwargs):
    return storage.refresh_observation(store,actor="fixture operator",verifier=lambda q:{"request":q,"allowed":q["required_role"]=="Operator","reference":"synthetic fixture grant"},**kwargs)


A,B = "a"*40,"b"*40
T0,T1,T2,T3,T4 = [f"2026-12-08T00:0{i}:00Z" for i in range(5)]
def snap(refs):
    return {"refs":refs,"pages":1,"coverage":"complete","limitations":[]}

def receipt(refs, **kw):
    return core.observation_provenance(**({"source":"git:ls-remote","refs":refs,"pages":1,
                "coverage":"complete","limitations":[],"started_at":T0,"completed_at":T1,
                "permission_scope":"public","reference":"fixture visible public heads"} | kw))

class ProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.initial = core.initial_state(42,"fixture/consumer","main",A,T0)
        self.refs = {"main":A,"work":B,"A.R.C.H":A}
        self.first = core.prepare_observation(self.initial,receipt(self.refs),42,A,T1)
        self.bid = next(v["id"] for p,v in self.first.items() if p.startswith("branches/") and v["name"]=="work")

    def test_source_and_access_not_requested_distinction(self):
        view = core.repository_library(self.first,A,T1)
        self.assertEqual(view["observation_source"],"git:ls-remote")
        self.assertEqual(view["observation_provenance"]["permission_scope"],"public")
        self.assertEqual(view["observation_provenance"]["metadata"]["activity"],"not_requested")
        legacy = core.prepare_observation(self.initial,snap(self.refs),42,A,T1)
        self.assertIsNone(core.repository_library(legacy,A,T1)["observation_provenance"])

    def test_failed_and_unavailable_attempts_preserve_records(self):
        prior = self.first
        for coverage in ("failed","unavailable"):
            current = core.prepare_observation(prior,receipt({},pages=0,coverage=coverage,
                      limitations=["fixture access failure"],permission_scope="unavailable",completed_at=T2),42,A,T2)
            for p,v in prior.items():
                self.assertEqual(current[p],v)
            view = core.repository_library(current,A,T2)
            self.assertEqual(view["coverage"],coverage)
            self.assertEqual(view["last_successful_observation_at"],T1)
            self.assertEqual(view["last_observed_at"],T2)
            self.assertEqual(view["counts"]["unresolved"],3)
            self.assertEqual(core.workspace_view(current,A,T2)["counts"]["participating"],0)

    def test_false_complete_and_mismatched_metadata_rejected(self):
        for kw in ({"permission_scope":"unavailable"},{"coverage":"failed","limitations":["error"]},
                   {"completed_at":T3},{"activity_coverage":"complete","activity":{}},
                   {"activity_coverage":"partial","activity":{"work":{"tip":A,"committed_at":T0}}},
                   {"activity_coverage":"not_requested","activity":{"work":{"tip":B,"committed_at":T0}}}):
            with self.assertRaises(ValueError):
                core.prepare_observation(self.initial,receipt(self.refs,**kw),42,A,T1)

    def test_commit_timestamp_not_observation_time_or_classification(self):
        state = core.prepare_observation(self.initial,receipt(self.refs,activity_coverage="partial",
                    activity={"work":{"tip":B,"committed_at":"2026-01-01T00:00:00Z"}}),42,A,T1)
        row = next(r for r in core.repository_library(state,A,T1)["branches"] if r["name"]=="work")
        self.assertEqual(row["activity"],"Unknown")
        self.assertIn("old_commit_timestamp",row["attention"])
        self.assertEqual(row["observed_activity"]["committed_at"],"2026-01-01T00:00:00Z")
        self.assertEqual(row["last_seen"],T1)
        changed = core.prepare_observation(state,snap({**self.refs,"work":A}),42,A,T2)
        self.assertIsNone(core.inspect_library_record(changed,A,T2,row["id"])["observed_activity"])

    def test_scheduling_windows_handle_jitter_duplicates_and_misses(self):
        state=core.initial_state(42,"fixture/consumer","main",A,"2026-12-08T10:00:00Z")
        state=core.prepare_observation(state,snap(self.refs),42,A,"2026-12-08T10:19:00Z")
        def due(at):
            return core.observation_due(state,at,interval_seconds=3600,automatic_enabled=True,window_offset_seconds=17*60)
        self.assertFalse(due("2026-12-08T11:16:59Z")["due"])
        self.assertTrue(due("2026-12-08T11:17:00Z")["due"])
        self.assertEqual(due("2026-12-08T13:17:00Z")["missed_windows_since_attempt"],2)
        self.assertFalse(core.observation_due(state,"2026-12-08T11:17:00Z",interval_seconds=3600,automatic_enabled=True)["due"])
        state=core.prepare_observation(state,core.observation_provenance(source="git:bare",refs={},pages=0,
            coverage="failed",limitations=["fixture"],started_at="2026-12-08T11:17:00Z",
            completed_at="2026-12-08T11:18:00Z",permission_scope="unavailable",reference="fixture"),42,A,"2026-12-08T11:18:00Z")
        self.assertFalse(due("2026-12-08T11:19:00Z")["due"])
        self.assertTrue(due("2026-12-08T12:17:00Z")["due"])
        self.assertEqual(due("2026-12-08T12:17:00Z")["last_success"],"2026-12-08T10:19:00Z")

    def test_due_is_opt_in_and_uses_last_attempt_not_last_success(self):
        self.assertFalse(core.observation_due(self.first,T3,interval_seconds=60)["due"])
        failed = core.prepare_observation(self.first,receipt({},pages=0,coverage="failed",
                  limitations=["error"],completed_at=T2),42,A,T2)
        due = core.observation_due(failed,T2,interval_seconds=60,automatic_enabled=True)
        self.assertFalse(due["due"])
        self.assertEqual(due["last_success"],T1)
        self.assertTrue(core.observation_due(failed,T3,interval_seconds=60,automatic_enabled=True)["due"])
        self.assertFalse(due["write_authorized"])

class ActualGitObservationTests(unittest.TestCase):
    def test_bare_collector_and_publish_real_timestamp(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git","init","--bare","--initial-branch=main",d],check=True,capture_output=True)
            store=storage.BareGitStore(d)
            tree=store.git("mktree",data=b"").decode().strip()
            main=store.git("commit-tree",tree,"-m","fixture").decode().strip()
            store.git("update-ref","refs/heads/main",main)
            store.git("update-ref","refs/heads/work",main)
            package={p:(ROOT / ("LICENSE" if p=="LICENSE" else "distribution/"+p)).read_text(encoding="utf-8") for p in core.PACKAGE_PATHS}
            staged=core.prepare_installation(42,"fixture/consumer","main",main,os.environ.get("GITHUB_SHA",A),
                     snap({"main":main,"work":main}),package,{p:core.git_blob_sha(v) for p,v in package.items()},T0)
            first=store.create(staged["files"],main)
            store.git("update-ref",storage.REF,first,"0"*40)
            observed=storage.collect_bare_observation(store,provider_id=42,repository="fixture/consumer",
                     expected_head=first,include_activity=True)
            self.assertEqual(observed["provenance"]["metadata"]["activity"],"complete")
            self.assertEqual(observed["refs"]["work"],main)
            stamp=core.now()
            head=fixture_refresh(store,expected_head=first,provider_id=42,repository="fixture/consumer",
                     snapshot=observed,recorded_at=stamp,authorization="fixture")["candidate"]
            state=storage.load_tree(store.tree(head))
            view=core.repository_library(state,head,stamp)
            self.assertEqual(view["observation_source"],"git:bare")
            self.assertEqual(view["counts"]["present"],3)
            self.assertEqual(store.git("show-ref","--hash","refs/heads/work").decode().strip(),main)
            self.assertEqual(store.git("show-ref","--hash","refs/heads/main").decode().strip(),main)

if __name__ == "__main__":
    unittest.main()
