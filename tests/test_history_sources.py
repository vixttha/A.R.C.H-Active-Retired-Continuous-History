"""Ordinary exact-source read and comparison tests in isolated Git stores."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "distribution/tools"))
import arch_core as core
import arch_storage as storage


def fixture_refresh(store, **kwargs):
    return storage.refresh_observation(store,actor="fixture operator",verifier=lambda q:{"request":q,"allowed":q["required_role"]=="Operator","reference":"synthetic fixture grant"},**kwargs)


A = "a" * 40
T0, T1, T2, T3 = [f"2026-12-08T00:0{i}:00Z" for i in range(4)]

class HistoricalSourceTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        subprocess.run(["git", "init", "--bare", "--initial-branch=main", self.directory.name], check=True, capture_output=True)
        self.store = storage.BareGitStore(self.directory.name)
        tree = self.store.git("mktree", data=b"").decode().strip()
        seed = self.store.git("commit-tree", tree, "-m", "fixture").decode().strip()
        self.old = self.store.create({"app.py":"old source\n", "gone.txt":"old\n", "large.txt":"x"*300}, seed)
        self.new = self.store.create({"app.py":"new source\n", "added.txt":"new\n", "large.txt":"x"*300}, self.old)
        self.store.git("update-ref", "refs/heads/main", self.new)
        self.store.git("update-ref", "refs/heads/work", self.old)
        package = {p:(ROOT / ("LICENSE" if p=="LICENSE" else "distribution/"+p)).read_text(encoding="utf-8") for p in core.PACKAGE_PATHS}
        def snapshot(refs):
            return {"refs":refs, "pages":1, "coverage":"complete", "limitations":[]}
        staged = core.prepare_installation(42,"fixture/consumer","main",self.new,os.environ.get("GITHUB_SHA",A),
                  snapshot({"main":self.new,"work":self.old}),package,{p:core.git_blob_sha(v) for p,v in package.items()},T0)
        initial = self.store.create(staged["files"],self.new)
        self.store.git("update-ref",storage.REF,initial,"0"*40)
        first = fixture_refresh(self.store,expected_head=initial,provider_id=42,repository="fixture/consumer",
                    snapshot=snapshot({"main":self.new,"work":self.old,"A.R.C.H":initial}),recorded_at=T1,authorization="fixture")["candidate"]
        self.store.git("update-ref","refs/heads/work",self.new,self.old)
        self.head = fixture_refresh(self.store,expected_head=first,provider_id=42,repository="fixture/consumer",
                    snapshot=snapshot({"main":self.new,"work":self.new,"A.R.C.H":first}),recorded_at=T2,authorization="fixture")["candidate"]
        state = storage.load_tree(self.store.tree(self.head))
        self.bid = next(v["id"] for p,v in state.items() if p.startswith("branches/") and v["name"]=="work")
        self.refs = storage.inventory_heads(self.store)

    def read(self, **kw):
        return storage.inspect_historical_source(self.store, **({"source_head":self.head,"branch_id":self.bid,
                     "revision":self.old,"recorded_at":T3} | kw))

    def compare(self, **kw):
        return storage.compare_historical_sources(self.store, **({"source_head":self.head,"left_branch_id":self.bid,
                    "left_revision":self.old,"right_branch_id":self.bid,"right_revision":self.new,"recorded_at":T3} | kw))

    def test_exact_previous_source_read_and_no_mutation(self):
        result = self.read(path="app.py")
        self.assertEqual(result["file"]["content"],"old source\n")
        self.assertTrue(result["revision_evidence_paths"])
        self.assertFalse(result["execution_authorized"])
        self.assertEqual(result["provider_reachability"],"unverified")
        self.assertTrue(result["advisory_only"])
        self.assertEqual(storage.inventory_heads(self.store),self.refs)
        self.assertEqual(self.read(path="large.txt",max_bytes=10)["file"]["reason"],"byte bound reached")

    def test_unrecorded_revision_and_unsafe_paths_rejected(self):
        for kw in ({"revision":A},{"source_head":self.new},{"path":"../app.py"},{"path":"/app.py"},
                   {"path":"a/../app.py"},{"path":"a\0b"},{"max_bytes":True}):
            with self.assertRaises(ValueError):
                self.read(**kw)
        self.assertEqual(storage.inventory_heads(self.store),self.refs)

    def test_tree_comparison_and_partial_coverage(self):
        result = self.compare()
        self.assertEqual(result["coverage"],"complete")
        self.assertEqual({x["path"] for x in result["changes"]},{"app.py","gone.txt","added.txt"})
        self.assertEqual(result["root_cause"],"not_established")
        partial = self.compare(max_entries=1)
        self.assertEqual(partial["coverage"],"partial")
        self.assertTrue(all(x["before"] is not None and x["after"] is not None for x in partial["changes"]))
        self.assertEqual(storage.inventory_heads(self.store),self.refs)

    def test_missing_recorded_object_is_not_a_backup_guarantee(self):
        # An observation can retain a SHA whose object is unavailable locally.
        updated = core.prepare_observation(storage.load_tree(self.store.tree(self.head)),
                   {"refs": {"main":self.new,"work":A,"A.R.C.H":self.head},"pages":1,"coverage":"complete","limitations":[]},
                   42,self.head,T3)
        original = self.store.tree(self.head)
        files = {**{p:original[p] for p in core.PACKAGE_PATHS}, **core.prepare_files(updated,self.head,T3)}
        child = self.store.create(files,self.head)
        self.store.compare_and_swap(self.head,child)
        result = self.read(source_head=child,revision=A)
        self.assertEqual(result["availability"]["status"],"unavailable")
        self.assertEqual(result["provider_reachability"],"unverified")
        comparison = self.compare(source_head=child,left_revision=A)
        self.assertEqual(comparison["coverage"],"unavailable")
        self.assertEqual(comparison["changes"],[])
        self.assertEqual(comparison["root_cause"],"not_established")

if __name__ == "__main__":
    unittest.main()
