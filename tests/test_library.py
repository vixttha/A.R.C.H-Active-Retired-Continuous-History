"""Ordinary read-only Repository Branch Library regression tests."""
import copy
import importlib.util
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("arch_core", ROOT / "distribution/tools/arch_core.py")
core = importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)
A, B, C = "a" * 40, "b" * 40, "c" * 40
T0 = "2026-12-08T00:00:00Z"
T1 = "2026-12-08T00:01:00Z"
T2 = "2026-12-08T00:02:00Z"
T3 = "2026-12-08T00:03:00Z"
T4 = "2026-12-08T00:04:00Z"

def snapshot(refs, coverage="complete"):
    return {"refs": refs, "pages": 1, "coverage": coverage, "limitations": [] if coverage == "complete" else ["page unavailable"]}

def observe(state, refs, when, coverage="complete"):
    return core.prepare_observation(state, snapshot(refs, coverage), 42, A, when)

class LibraryTests(unittest.TestCase):
    def setUp(self):
        self.initial = core.initial_state(42, "fixture/consumer", "main", A, T0)
        self.first = observe(self.initial, {"main": A, "A.R.C.H": A, "feature/Alpha": B, "old/work": C}, T1)
        self.second = observe(self.first, {"main": A, "A.R.C.H": A, "feature/Alpha": C}, T2)
        self.third = observe(self.second, {"main": A, "A.R.C.H": A, "feature/Alpha": C, "old/work": B}, T3)

    def test_initial_unavailable_not_empty_verified_inventory(self):
        result = core.repository_library(self.initial, A, T0)
        self.assertEqual(result["coverage"], "unavailable")
        self.assertEqual(result["freshness"], "unavailable")
        self.assertEqual(result["counts"]["total"], 0)
        self.assertIsNone(result["observation_path"])

    def test_reused_names_remain_separate_and_searchable(self):
        result = core.search_library(self.third, A, T4, query="OLD/WORK")
        self.assertEqual(result["match_count"], 2)
        old, new = sorted(result["branches"], key=lambda r: r["first_seen"])
        self.assertEqual(old["current_presence"], "absent")
        self.assertEqual(new["current_presence"], "present")
        self.assertNotEqual(old["id"], new["id"])
        self.assertIn(old["id"], new["possible_predecessors"])
        self.assertEqual(core.inspect_library_record(self.third, A, T4, old["id"]), old)
        self.assertEqual(old["source_reference"]["reachability"], "unverified")

    def test_history_exact_prior_tip_and_navigation(self):
        row = core.search_library(self.third, A, T4, query="alpha " + B)["branches"][0]
        self.assertEqual(row["tip"], C)
        self.assertEqual([e["kind"] for e in row["history"]], ["discovered", "tip_changed"])
        self.assertEqual(row["history"][1]["before"]["tip"], B)
        self.assertEqual(row["history"][1]["after"]["tip"], C)
        for e in row["history"]:
            self.assertIn(e["path"], self.third)
            self.assertIn(e["observation_path"], self.third)
        self.assertIn(row["record_path"], self.third)
        self.assertIn(row["observation_path"], self.third)

    def test_historical_timeline_record_pagination_identity_and_coverage(self):
        before = copy.deepcopy(self.third)
        whole = core.historical_timeline(self.third,A,T4,limit=1000)
        pages = [core.historical_timeline(self.third,A,T4,offset=i,limit=2)
                 for i in range(0,whole["match_count"],2)]
        self.assertEqual([e for p in pages for e in p["events"]],whole["events"])
        self.assertEqual(len({e["path"] for e in whole["events"]}),whole["match_count"])
        self.assertTrue(all(e["path"] in self.third for e in whole["events"]))
        self.assertTrue(all(e["occurred_at"] is None for e in whole["events"]))
        self.assertTrue(all(not e["execution_authorized"] for e in whole["events"]))
        old,new = sorted([r for r in core.search_library(self.third,A,T4,query="old/work")["branches"] if r["name"]=="old/work"],key=lambda r:r["first_seen"])
        for row in (old,new):
            result = core.historical_timeline(self.third,A,T4,branch_id=row["id"],kinds=["discovered","absent"],explain=True,query="old/work")
            self.assertTrue(result["events"])
            self.assertTrue(all(e["branch_id"]==row["id"] and e["match_explanation"]["same_record"] for e in result["events"]))
        self.assertEqual(self.third,before)
        partial = observe(self.third,{"feature/Alpha":C},T4,"partial")
        self.assertEqual(core.historical_timeline(partial,A,T4)["observation_coverage"],"partial")
        for kw in ({"limit":True},{"kinds":["bogus"]},{"branch_id":"missing"},{"query":[]},{"offset":-1}):
            with self.assertRaises(ValueError):
                core.historical_timeline(self.third,A,T4,**kw)

    def test_historical_revision_discovery_and_legacy_search(self):
        row = core.search_library(self.third,A,T4,query="feature/alpha")["branches"][0]
        result = core.historical_revisions(self.third,A,T4,row["id"])
        self.assertEqual({x["revision"] for x in result["revisions"]},{B,C})
        self.assertTrue(all(p in self.third for x in result["revisions"] for p in x["evidence_paths"]))
        self.assertEqual(core.historical_context(self.third,A,T4,query="feature/alpha")["branches"],
                         core.search_library(self.third,A,T4,query="feature/alpha")["branches"])
        evidence = core.historical_context(self.third,A,T4,query="feature/alpha",evidence=True,
                                           kinds=["tip_changed"],explain=True,compact=True)
        self.assertEqual(evidence["match_count"],1)
        self.assertNotIn("record",evidence["events"][0])

    def test_filters_independent_and_read_only(self):
        state = copy.deepcopy(self.first)
        row = next(v for p, v in state.items() if p.startswith("branches/") and v["name"] == "feature/Alpha")
        row.update(purpose="Feature", disposition="Active", activity="Blocked", completion="Incomplete")
        before = copy.deepcopy(state)
        result = core.search_library(state, A, T4, filters={"purpose": "Feature", "activity": "Blocked", "attention": "recorded_incomplete"})
        self.assertEqual(result["match_count"], 1)
        self.assertEqual(result["branches"][0]["classification_provenance"], "recorded_not_authenticated")
        self.assertEqual(result["branches"][0]["relationship_status"], "not_evaluated")
        self.assertEqual(core.search_library(state, A, T4, filters={"purpose": "Feature", "activity": "Idle"})["match_count"], 0)
        self.assertEqual(state, before)

    def test_partial_coverage_keeps_prior_facts_but_unresolved_current_presence(self):
        partial = observe(self.third, {"feature/Alpha": C}, T4, "partial")
        result = core.repository_library(partial, A, T4)
        self.assertEqual(result["coverage"], "partial")
        self.assertEqual(result["limitations"], ["page unavailable"])
        self.assertEqual(result["counts"], {"total": 5, "present": 1, "absent": 0, "unresolved": 4})
        main = core.search_library(partial, A, T4, query="main")["branches"][0]
        self.assertEqual(main["presence"], "present")
        self.assertEqual(main["current_presence"], "unresolved")
        self.assertFalse(main["default_branch"])
        self.assertTrue(main["bound_default_name"])
        self.assertIn("presence_unresolved", main["attention"])

    def test_freshness_boundary_and_time_validation(self):
        first = core.repository_library(self.first, A, T2, stale_after_seconds=60)
        self.assertEqual(first["freshness"], "stale")
        self.assertTrue(all(row["freshness"] == "stale" for row in first["branches"]))
        self.assertEqual(core.repository_library(self.first, A, T2, stale_after_seconds=61)["freshness"], "fresh")
        self.assertEqual(core.search_library(self.first, A, T2, filters={"attention": "stale_observation"}, stale_after_seconds=60)["match_count"], 4)
        for invalid in (0, -1, True, 1.5):
            with self.assertRaises(ValueError):
                core.repository_library(self.first, A, T2, invalid)
        with self.assertRaises(ValueError):
            core.repository_library(self.first, A, T0)

    def test_deterministic_pagination_and_input_rejection(self):
        pages = [core.search_library(self.third, A, T4, offset=i, limit=2) for i in (0, 2, 4)]
        expected = core.repository_library(self.third, A, T4)["branches"]
        self.assertEqual([r for p in pages for r in p["branches"]], expected)
        self.assertEqual([p["next_offset"] for p in pages], [2, 4, None])
        for kwargs in ({"limit": 0}, {"offset": -1}, {"limit": True}, {"query": []}, {"filters": {"unknown": "x"}}, {"filters": {"system_branch": "true"}}):
            with self.assertRaises(ValueError):
                core.search_library(self.third, A, T4, **kwargs)
        with self.assertRaises(ValueError):
            core.inspect_library_record(self.third, A, T4, "br_" + "0" * 32)

    def test_corrupt_or_stale_view_detected_and_regenerated(self):
        index = core.repository_library(self.third, A, T4)
        self.assertTrue(core.verify_library_view(self.third, A, T4, index))
        for damaged in (None, {}, {**index, "view_version": True}, {**index, "branches": []}, {**index, "source_head": B}):
            self.assertFalse(core.verify_library_view(self.third, A, T4, damaged))
        self.assertFalse(core.verify_library_view(self.second, A, T4, index))
        self.assertFalse(core.verify_library_view(self.third, B, T4, index))
        self.assertFalse(core.verify_library_view(self.third, A, "2026-12-16T00:00:00Z", index))
        self.assertEqual(core.repository_library(self.third, A, T4), index)

    def test_saved_views_integrity_separate_from_observation_freshness(self):
        files = core.prepare_files(self.first, A, T1)
        index = json.loads(files["views/branch-index.json"])
        markdown = files["views/REPOSITORY-OVERVIEW.md"]
        result = core.check_library_views(self.first, A, T2, index, markdown)
        self.assertEqual(result, {"integrity": "valid", "coverage": "complete", "freshness": "fresh", "regeneration_required": False})
        stale = core.check_library_views(self.first, A, "2026-12-16T00:00:00Z", index, markdown)
        self.assertEqual(stale["integrity"], "valid")
        self.assertEqual(stale["freshness"], "stale")
        self.assertTrue(stale["regeneration_required"])
        self.assertEqual(core.check_library_views(self.second, A, T2, index, markdown)["integrity"], "outdated")
        self.assertEqual(core.check_library_views(self.first, A, T2, index, markdown + "tampered")["integrity"], "invalid")
        self.assertEqual(core.check_library_views(self.first, A, T2, None, markdown)["integrity"], "missing")
        self.assertEqual(core.check_library_views(self.first, A, T2, {**index, "generated_at": "bad"}, markdown)["integrity"], "invalid")
        self.assertEqual(core.check_library_views(self.first, A, T2, {**index, "counts": {"total": True}}, markdown)["integrity"], "invalid")

    def test_explained_compact_search_preserves_matching_and_history(self):
        before = copy.deepcopy(self.third)
        full = core.search_library(self.third, A, T4, query="alpha " + B)
        compact = core.search_library(self.third, A, T4, query="alpha " + B, explain=True, compact=True)
        self.assertEqual(full["match_count"], compact["match_count"])
        row = compact["branches"][0]
        self.assertEqual(row["id"], full["branches"][0]["id"])
        self.assertNotIn("history", row)
        self.assertEqual(row["history_count"], len(full["branches"][0]["history"]))
        explanation = row["match_explanation"]
        self.assertTrue(explanation["advisory_only"])
        self.assertTrue(any(e["status"] == "historical_event" and B in e["terms"] for e in explanation["evidence"]))
        self.assertTrue(all(e["path"] in self.third for e in explanation["evidence"]))
        self.assertEqual(core.search_library(self.third, A, T4, explain=True)["match_count"], 5)
        self.assertEqual(core.search_library(self.third, A, T4, query="not-found", compact=True)["match_count"], 0)
        for key in ("explain","compact"):
            with self.assertRaises(ValueError):
                core.search_library(self.third, A, T4, **{key:1})
        self.assertEqual(self.third, before)

    def test_render_links_and_untrusted_names(self):
        state = observe(self.initial, {"main": A, "A.R.C.H": A, "x/<tag>|bad": B}, T1)
        before = copy.deepcopy(state)
        files = core.prepare_files(state, A, T1)
        overview = files["views/REPOSITORY-OVERVIEW.md"]
        self.assertNotIn("<tag>", overview)
        self.assertIn("&#124;", overview)
        self.assertIn("canonical system branch", overview)
        self.assertIn("## Find branches", overview)
        self.assertIn("Unknown means insufficient recorded evidence", overview)
        for path in re.findall(r"\]\(([^)]+)\)", overview):
            actual = path[3:] if path.startswith("../") else "views/" + path
            self.assertIn(actual, files)
        index = json.loads(files["views/branch-index.json"])
        self.assertEqual(index, core.repository_library(state, A, T1))
        self.assertEqual(state, before)
        self.assertEqual(core.prepare_files(state, A, T1), files)

if __name__ == "__main__":
    unittest.main()
