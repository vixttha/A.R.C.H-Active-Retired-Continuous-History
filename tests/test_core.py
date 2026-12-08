import copy
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("arch_core", ROOT / "distribution/tools/arch_core.py")
core = importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)
SHA = "a" * 40
NEXT = "b" * 40
T0 = "2026-12-08T00:00:00+00:00"
T1 = "2026-12-08T00:01:00+00:00"
T2 = "2026-12-08T00:02:00+00:00"
T3 = "2026-12-08T00:03:00+00:00"

def snapshot(refs, coverage="complete"):
    return {"refs": refs, "pages": 1, "coverage": coverage, "limitations": [] if coverage == "complete" else ["partial"]}

def records(state):
    return [r for p, r in core.entries(state, "branches/records/")]

class CoreTests(unittest.TestCase):
    def setUp(self):
        self.initial = core.initial_state(42, "owner/example", "main", SHA, T0)

    def observe(self, state, refs, time=T1, coverage="complete"):
        return core.prepare_observation(state, snapshot({"A.R.C.H": SHA, "main": SHA, **refs}, coverage), 42, SHA, time)

    def test_initial_identity_and_no_mutation(self):
        before = copy.deepcopy(self.initial)
        updated = self.observe(self.initial, {"main": SHA, "feature/a": NEXT})
        self.assertEqual(self.initial, before)
        self.assertEqual(len(records(updated)), 3)
        self.assertTrue(all(r["disposition"] == "Unknown" for r in records(updated)))
        self.assertEqual(len(core.entries(updated, "history/events/")), 3)
        self.assertEqual(len(core.entries(updated, "observations/runs/")), 1)

    def test_partial_never_marks_absent(self):
        old = self.observe(self.initial, {"main": SHA, "feature/a": NEXT})
        updated = self.observe(old, {"main": SHA}, T2, "partial")
        self.assertTrue(all(r["presence"] == "present" for r in records(updated)))
        self.assertEqual(json.loads(core.generate_views(updated, SHA, T3)["views/branch-index.json"])["coverage"], "partial")

    def test_absence_and_name_reuse_preserve_history(self):
        old = self.observe(self.initial, {"main": SHA, "work": NEXT})
        absent = self.observe(old, {"main": SHA}, T2)
        original = next(r for r in records(absent) if r["name"] == "work")
        self.assertEqual(original["presence"], "absent")
        reused = self.observe(absent, {"main": SHA, "work": NEXT}, T3)
        work = [r for r in records(reused) if r["name"] == "work"]
        self.assertEqual(len(work), 2)
        new = next(r for r in work if r["presence"] == "present")
        self.assertNotEqual(new["id"], original["id"])
        self.assertEqual(new["identity_state"], "unresolved")
        self.assertIn(original["id"], new["possible_predecessors"])
        new["possible_predecessors"] = []
        new["identity_state"] = "observed"
        with self.assertRaises(ValueError):
            core.validate(reused)

    def test_matching_sha_does_not_merge_rename(self):
        old = self.observe(self.initial, {"old": SHA})
        new = self.observe(old, {"new": SHA}, T2)
        self.assertEqual(len(records(new)), 4)
        self.assertEqual(next(r for r in records(new) if r["name"] == "new")["identity_state"], "unresolved")

    def test_tip_change_and_classification_preserved(self):
        old = self.observe(self.initial, {"work": SHA})
        record = next(r for r in records(old) if r["name"] == "work")
        record["purpose"] = "Feature"
        updated = self.observe(old, {"work": NEXT}, T2)
        r = next(r for r in records(updated) if r["name"] == "work")
        self.assertEqual(r["id"], record["id"])
        self.assertEqual(r["purpose"], "Feature")
        self.assertEqual(r["tip"], NEXT)

    def test_empty_workspace_is_not_inferred(self):
        state = self.observe(self.initial, {"main": SHA, "active/feature": NEXT})
        views = core.generate_views(state, SHA, T2)
        index = json.loads(views["views/workspace-index.json"])
        self.assertEqual(index["participating"], [])
        self.assertEqual(len(index["unresolved"]), 3)
        self.assertEqual(views, core.generate_views(state, SHA, T2))

    def test_explicit_membership_and_scopes(self):
        state = self.observe(self.initial, {"work": SHA})
        m = state["manifest.json"]
        r = next(r for r in records(state) if r["name"] == "work")
        sid, mid = core.allocate("scope", state), core.allocate("mem", state)
        state["workspace/scopes/" + sid + ".json"] = {"schema_version": 1, "id": sid, "repository_id": m["id"], "branch_id": r["id"], "base": SHA, "head": NEXT, "release_condition": "Unreleased", "description": "fixture only"}
        state["workspace/memberships/" + mid + ".json"] = {"schema_version": 1, "id": mid, "repository_id": m["id"], "workspace_id": m["workspace_id"], "branch_id": r["id"], "state": "Participating", "decision_status": "accepted", "authorization": "synthetic owner fixture", "scope_ids": [sid], "recorded_at": T2}
        views = core.generate_views(state, SHA, T3)
        self.assertEqual(len(json.loads(views["views/workspace-index.json"])["participating"]), 0)
        self.assertEqual(len(json.loads(views["views/workspace-index.json"])["unresolved"]), 3)
        del state["workspace/scopes/" + sid + ".json"]
        with self.assertRaises(ValueError):
            core.generate_views(state, SHA, T3)

    def test_pagination_failure_preserves_only_completed_pages(self):
        def fetch(n):
            if n == 1:
                return [{"name": "main", "commit": {"sha": SHA}}], True
            raise RuntimeError("unavailable")
        result = core.collect_pages(fetch)
        self.assertEqual(result["coverage"], "partial")
        self.assertEqual(result["pages"], 1)
        self.assertEqual(result["refs"], {"main": SHA})

    def test_pagination_complete_and_duplicate(self):
        def fetch(n):
            return [{"name": str(n), "commit": {"sha": SHA}}], n == 1
        self.assertEqual(core.collect_pages(fetch)["coverage"], "complete")
        self.assertEqual(core.collect_pages(lambda n: ([{"name": "main", "commit": {"sha": SHA}}], True))["coverage"], "partial")

    def test_bad_repository_timestamp_and_tip_rejected(self):
        with self.assertRaises(ValueError):
            core.prepare_observation(self.initial, snapshot({"main": SHA}), 43, SHA, T1)
        with self.assertRaises(ValueError):
            self.observe(self.initial, {"main": "bad"})
        old = self.observe(self.initial, {"main": SHA})
        with self.assertRaises(ValueError):
            self.observe(old, {"main": NEXT}, T1)
        with self.assertRaises(ValueError):
            self.observe(self.initial, {"bad..name": SHA})

    def test_no_unsafe_markup_and_serialization(self):
        state = self.observe(self.initial, {"feature/<tag>": SHA})
        files = core.prepare_files(state, SHA, T2)
        self.assertNotIn("<tag>", files["views/REPOSITORY-OVERVIEW.md"])
        self.assertIn("&#60;", files["views/REPOSITORY-OVERVIEW.md"])
        self.assertEqual(json.loads(files["manifest.json"]), state["manifest.json"])

    def test_system_branch_identified_and_evidence_checked(self):
        state = self.observe(self.initial, {"A.R.C.H": SHA, "main": NEXT})
        canonical = next(r for r in records(state) if r["name"] == "A.R.C.H")
        self.assertTrue(canonical["system_branch"])
        self.assertIn("canonical system branch", core.generate_views(state, SHA, T2)["views/REPOSITORY-OVERVIEW.md"])
        canonical["tip"] = NEXT
        with self.assertRaises(ValueError):
            core.validate(state)

    def package(self):
        files = {p: ("fixture " + p) for p in core.PACKAGE_PATHS}
        files["LICENSE"] = (ROOT / "LICENSE").read_text()
        files.update(core.schema_documents())
        return files, {p: core.git_blob_sha(v) for p, v in files.items()}

    def test_staged_installation_isolated_and_fresh(self):
        files, hashes = self.package()
        original = copy.deepcopy(files)
        result = core.prepare_installation(42, "owner/example", "main", SHA, NEXT, snapshot({"main": SHA}), files, hashes, T0)
        self.assertEqual(files, original)
        self.assertEqual(result["target_branch"], "A.R.C.H")
        self.assertEqual(result["expected_parent"], SHA)
        payload = result["files"]
        self.assertEqual(json.loads(payload["manifest.json"])["source_revision"], NEXT)
        self.assertEqual(json.loads(payload["views/branch-index.json"])["coverage"], "unavailable")
        self.assertFalse(any(p.startswith(("history/", "observations/", "branches/", ".github/")) for p in payload))
        other = core.prepare_installation(43, "owner/other", "main", SHA, NEXT, snapshot({"main": SHA}), files, hashes, T0)
        self.assertNotEqual(json.loads(payload["manifest.json"])["id"], json.loads(other["files"]["manifest.json"])["id"])

    def test_installation_rejects_collisions_drift_and_copying_development_files(self):
        files, hashes = self.package()
        for bad in (snapshot({"main": SHA, "a.r.c.h": NEXT}), snapshot({"main": SHA, "A.R.C.H/old": NEXT}), snapshot({"main": NEXT}), snapshot({"main": SHA}, "partial")):
            with self.assertRaises(ValueError):
                core.prepare_installation(42, "owner/example", "main", SHA, NEXT, bad, files, hashes, T0)
        altered = {**files, "DEVELOPMENT.md": "foreign history"}
        with self.assertRaises(ValueError):
            core.prepare_installation(42, "owner/example", "main", SHA, NEXT, snapshot({"main": SHA}), altered, hashes, T0)
        altered = {**files, "README.md": "changed after source read"}
        with self.assertRaises(ValueError):
            core.prepare_installation(42, "owner/example", "main", SHA, NEXT, snapshot({"main": SHA}), altered, hashes, T0)

    def test_complete_inventory_requires_expected_canonical_head(self):
        for bad in (snapshot({"main": SHA}), snapshot({"A.R.C.H": SHA}), snapshot({"main": SHA, "A.R.C.H": NEXT})):
            with self.assertRaises(ValueError):
                core.prepare_observation(self.initial, bad, 42, SHA, T1)
        # Partial scans may omit the ref; they may not contradict its pinned head.
        state = core.prepare_observation(self.initial, snapshot({"main": SHA}, "partial"), 42, SHA, T1)
        self.assertTrue(core.validate(state))
        with self.assertRaises(ValueError):
            core.prepare_observation(self.initial, snapshot({"A.R.C.H": NEXT}, "partial"), 42, SHA, T1)

    def test_incomplete_data_does_not_claim_success(self):
        with self.assertRaises(ValueError):
            core.prepare_observation(self.initial, {"refs": {}, "pages": 0, "coverage": "complete", "limitations": []}, 42, SHA, T1)

if __name__ == "__main__":
    unittest.main()
