"""Ordinary workspace coordination tests; no live adopter or external authority."""
import copy
import json
import os
from pathlib import Path
import re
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


A, B, C, D = ("a" * 40, "b" * 40, "c" * 40, "d" * 40)
T0, T1, T2, T3, T4, T5 = [f"2026-12-08T00:0{i}:00Z" for i in range(6)]

def snap(refs, partial=False):
    return {"refs": refs, "pages": 1, "coverage": "partial" if partial else "complete",
            "limitations": ["incomplete"] if partial else []}

def evidence(revision, time=T1):
    return {"source": "synthetic fixture", "reference": "fixture decision", "revision": revision,
            "kind": "owner_declaration", "recorded_at": time}

def scope(head=B, release="Unreleased", base=A, **kw):
    return {"base": base, "head": head, "description": "Implement parser",
            "release_condition": release, "integration": "Integrated", "work_condition": "Blocked",
            "release_evidence": [evidence(head)], "context_evidence": [evidence(head)],
            "blockers": ["parser compatibility"], "next_context": "Inspect parser source",
            "relationships": [], **kw}

def args(state, branch_id, **kw):
    row = state["branches/records/" + branch_id + ".json"]
    return {"provider_id": 42, "repository": "fixture/consumer", "expected_head": A,
            "branch_id": branch_id, "expected_tip": row["tip"], "expected_previous": None,
            "membership": "Participating", "scopes": [scope(head=row["tip"])],
            "actor": "fixture owner", "authorization": "synthetic authorization", "reason": "current work",
            "evidence": [evidence(A)], "recorded_at": T2, **kw}

class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        init = core.initial_state(42, "fixture/consumer", "main", A, T0)
        self.state = core.prepare_observation(init, snap({"A.R.C.H": A, "main": A, "work": B, "other": C}), 42, A, T1)
        self.bid = next(v["id"] for p,v in self.state.items() if p.startswith("branches/") and v["name"] == "work")
        self.oid = next(v["id"] for p,v in self.state.items() if p.startswith("branches/") and v["name"] == "other")

    def decide(self, state=None, **kw):
        state = self.state if state is None else state
        return core.prepare_workspace_decision(state, **args(state, self.bid, **kw))

    def test_compact_explained_route_preserves_selection_and_authority(self):
        state = self.decide()
        original = copy.deepcopy(state)
        full = core.route_workspace(state,A,T2,query="parser",include_unresolved=True)
        compact = core.route_workspace(state,A,T2,query="parser",include_unresolved=True,compact=True,explain=True)
        self.assertEqual([r["branch_id"] for r in full["branches"]],[r["branch_id"] for r in compact["branches"]])
        self.assertEqual(full["match_count"],compact["match_count"])
        self.assertEqual(full["library_match_count"],compact["library_match_count"])
        row=compact["branches"][0]
        self.assertFalse(row["execution_authorized"])
        self.assertTrue(all(e["path"] in state for e in row["match_explanation"]["evidence"]))
        self.assertEqual(row["continuation"][0]["status"],"review_recorded_blockers")
        self.assertLess(len(core.json_text(compact)),len(core.json_text(full)))
        page=core.route_workspace(state,A,T2,query="",include_unresolved=True,compact=True,explain=True,limit=1,offset=1,library_offset=0)
        all_rows=core.route_workspace(state,A,T2,query="",include_unresolved=True,compact=True,explain=True)
        self.assertEqual(page["branches"],all_rows["branches"][1:2])
        self.assertEqual(page["library_matches"],all_rows["library_matches"][:1])
        self.assertEqual(state,original)
        with self.assertRaises(ValueError):
            core.route_workspace(state,A,T2,compact="yes")

    def test_reader_navigation_retains_exact_paths(self):
        state=self.decide()
        library=core.repository_library(state,A,T2)
        view=core.workspace_view(state,A,T2)
        self.assertEqual(library["installed_source_revision"],state["manifest.json"]["source_revision"])
        for markdown in (core.render_repository_library(library),core.render_workspace(view)):
            self.assertIn("Projection input head: "+A,markdown)
            self.assertIn("../manifest.json",markdown)
            self.assertIn("Reading grants no write authority",markdown)
            self.assertIn("not the containing output commit",markdown)
        self.assertEqual(core.generate_views(state,A,T2),core.generate_views(state,A,T2))

    def test_no_inferred_membership(self):
        view = core.workspace_view(self.state, A, T2)
        self.assertEqual(view["counts"], {"participating": 0, "not_participating": 0, "unresolved": 4})

    def test_integrated_blocked_unreleased_and_routing(self):
        before = copy.deepcopy(self.state)
        s = scope(relationships=[{"branch_id": self.oid, "kind": "depends_on", "evidence": evidence(B)}])
        state = self.decide(scopes=[s])
        view = core.workspace_view(state, A, T2)
        row = view["participating"][0]
        self.assertEqual(row["branch_id"], self.bid)
        self.assertEqual(row["scopes"][0]["integration"], "Integrated")
        self.assertEqual(row["scopes"][0]["release_condition"], "Unreleased")
        self.assertEqual(row["scopes"][0]["work_condition"], "Blocked")
        route = core.route_workspace(state, A, T2, query="parser compatibility")
        self.assertTrue(route["advisory_only"])
        self.assertEqual(route["branches"][0]["branch_id"], self.bid)
        self.assertEqual(self.state, before)
        self.assertEqual(view["dependency_coverage"], "recorded_scope_relationships_only")
        self.assertEqual(row["authority_status"], "external_verification_required")

    def test_mixed_scopes_and_release_not_inferred(self):
        state = self.decide(scopes=[scope(head=C, release="Released"), scope(head=B, release="Unreleased")])
        self.assertEqual(len(core.workspace_view(state, A, T2)["participating"][0]["scopes"]), 2)
        for condition in ("Released", "Unknown", "Not Applicable"):
            with self.assertRaises(ValueError):
                self.decide(scopes=[scope(release=condition)])
        with self.assertRaises(ValueError):
            self.decide(scopes=[scope(release_evidence=[])])
        with self.assertRaises(ValueError):
            self.decide(scopes=[scope(release_evidence=[evidence(C)])])

    def test_retired_system_and_stale_identity_rejected(self):
        state = copy.deepcopy(self.state)
        state["branches/records/" + self.bid + ".json"]["disposition"] = "Retired"
        with self.assertRaises(ValueError):
            self.decide(state)
        system = next(v["id"] for p,v in state.items() if p.startswith("branches/") and v["system_branch"])
        with self.assertRaises(ValueError):
            core.prepare_workspace_decision(state, **args(state, system))
        with self.assertRaises(ValueError):
            self.decide(expected_tip=C)
        with self.assertRaises(ValueError):
            self.decide(stale_after_seconds=1)

    def test_reconcile_release_withdrawal_and_reentry_preserves_history(self):
        first = self.decide()
        m1 = core.latest_memberships(first)[self.bid]
        second = self.decide(first, membership="Not Participating", basis="released", scopes=[scope(release="Released")],
                             expected_previous=m1["id"], recorded_at=T3, reason="release recorded")
        m2 = core.latest_memberships(second)[self.bid]
        self.assertEqual(core.workspace_view(second, A, T3)["counts"]["not_participating"], 1)
        third = self.decide(second, expected_previous=m2["id"], recorded_at=T4, reason="new current work")
        self.assertEqual(len(core.workspace_view(third, A, T4)["participating"][0]["membership_history"]), 3)
        for p,v in second.items():
            self.assertEqual(third[p], v)
        with self.assertRaises(ValueError):
            self.decide(second, expected_previous=m1["id"], recorded_at=T4)

    def test_partial_absent_tip_drift_and_stale_are_unresolved(self):
        state = self.decide()
        for refs, partial in [({"A.R.C.H": A, "main": A}, True),
                              ({"A.R.C.H": A, "main": A, "other": C}, False),
                              ({"A.R.C.H": A, "main": A, "work": D}, False)]:
            changed = core.prepare_observation(state, snap(refs, partial), 42, A, T3)
            view = core.workspace_view(changed, A, T3)
            self.assertEqual(view["participating"], [])
            row = next(r for r in view["unresolved"] if r["branch_id"] == self.bid)
            self.assertEqual(row["recorded_membership"], "Participating")
        self.assertEqual(core.workspace_view(state, A, T3, 1)["participating"], [])

    def test_conflicting_scope_conditions_and_invalid_decisions(self):
        with self.assertRaises(ValueError):
            self.decide(scopes=[scope(), scope(release="Released")])
        for kw in ({"authorization": ""}, {"actor": " "}, {"evidence": []}, {"provider_id": 43},
                   {"repository": "foreign/repo"}, {"evidence": [evidence(B)]}, {"recorded_at": T0},
                   {"scopes": [scope(relationships=[{"branch_id": self.bid, "kind": "depends_on", "evidence": evidence(B)}])]}):
            with self.assertRaises(ValueError):
                self.decide(**kw)

    def test_history_ancestry_and_cross_branch_scope_validation(self):
        first = self.decide()
        m1 = core.latest_memberships(first)[self.bid]
        second = self.decide(first, membership="Unresolved", scopes=m1["scope_ids"], expected_previous=m1["id"], recorded_at=T3)
        bad = copy.deepcopy(second)
        m2 = core.latest_memberships(bad)[self.bid]
        m2["previous_membership_id"] = None
        with self.assertRaises(ValueError):
            core.validate(bad)
        with self.assertRaises(ValueError):
            core.prepare_workspace_decision(first, **args(first, self.oid, scopes=m1["scope_ids"]))

    def test_release_closure_requires_all_prior_scopes_and_explicit_basis(self):
        first = self.decide(scopes=[scope(), scope(head=C, base=B)])
        old = core.latest_memberships(first)[self.bid]["id"]
        common = dict(membership="Not Participating", expected_previous=old, recorded_at=T3)
        with self.assertRaises(ValueError):
            self.decide(first, **common)
        with self.assertRaises(ValueError):
            self.decide(first, **common, basis="released", scopes=[scope(release="Released")])
        with self.assertRaises(ValueError):
            self.decide(first, **common, basis="excluded", scopes=[])
        released = self.decide(first, **common, basis="released",
                               scopes=[scope(release="Released"), scope(head=C, base=B, release="Released")])
        self.assertEqual(core.workspace_view(released, A, T3)["counts"]["not_participating"], 1)
        withdrawn = self.decide(first, **common, basis="withdrawn", scopes=[], reason="explicit fixture withdrawal")
        self.assertEqual(core.workspace_view(withdrawn, A, T3)["counts"]["not_participating"], 1)
        for p,v in first.items():
            self.assertEqual(withdrawn[p], v)

    def test_unresolved_decision_cannot_bypass_prior_scope_closure(self):
        first = self.decide(scopes=[scope(), scope(head=C, base=B)])
        previous = core.latest_memberships(first)[self.bid]["id"]
        uncertain = self.decide(first, membership="Unresolved", scopes=[], expected_previous=previous, recorded_at=T3)
        latest = core.latest_memberships(uncertain)[self.bid]["id"]
        common = dict(membership="Not Participating", expected_previous=latest, recorded_at=T4)
        with self.assertRaises(ValueError):
            self.decide(uncertain, **common, basis="excluded", scopes=[])
        with self.assertRaises(ValueError):
            self.decide(uncertain, **common, basis="released", scopes=[scope(release="Released")])
        released = self.decide(uncertain, **common, basis="released",
                               scopes=[scope(release="Released"), scope(head=C, base=B, release="Released")])
        self.assertEqual(core.workspace_view(released, A, T4)["counts"]["not_participating"], 1)

    def test_participating_update_cannot_drop_outstanding_scopes(self):
        first = self.decide(scopes=[scope(), scope(head=C, base=B)])
        prior = core.latest_memberships(first)[self.bid]["id"]
        updated = self.decide(first, scopes=[scope()], expected_previous=prior, recorded_at=T3)
        latest = core.latest_memberships(updated)[self.bid]["id"]
        with self.assertRaises(ValueError):
            self.decide(updated, membership="Not Participating", basis="released", scopes=[scope(release="Released")],
                        expected_previous=latest, recorded_at=T4)
        closed = self.decide(updated, membership="Not Participating", basis="released",
                       scopes=[scope(release="Released"), scope(head=C, base=B, release="Released")],
                       expected_previous=latest, recorded_at=T4)
        self.assertEqual(core.workspace_view(closed, A, T4)["counts"]["not_participating"], 1)

    def test_omitted_outstanding_scope_stays_visible_and_routable(self):
        first = self.decide(scopes=[scope(description="current parser"), scope(head=C, base=B, description="old serializer debt",
                           relationships=[{"branch_id":self.oid,"kind":"depends_on","evidence":evidence(C)}])])
        prior = core.latest_memberships(first)[self.bid]["id"]
        updated = self.decide(first, scopes=[scope(description="current parser replacement")], expected_previous=prior, recorded_at=T3)
        row = core.workspace_view(updated,A,T3)["participating"][0]
        self.assertEqual({s["scope_status"] for s in row["scopes"]},{"current","outstanding"})
        debt = next(s for s in row["scopes"] if s["description"]=="old serializer debt")
        self.assertFalse(debt["selected"])
        self.assertTrue(debt["outstanding"])
        self.assertEqual(debt["scope_status_decision_path"],"workspace/memberships/"+prior+".json")
        rendered=core.render_workspace(core.workspace_view(updated,A,T3))
        self.assertIn(debt["path"],rendered)
        self.assertIn("## Resume work",rendered)
        self.assertIn("Earlier or unresolved scope recorded blocker (reconcile)",rendered)
        self.assertIn("Current scope recorded blocker",rendered)
        self.assertIn("Unknown membership does not mean active work",rendered)
        self.assertEqual(core.route_workspace(updated,A,T3,query="serializer debt")["branches"][0]["branch_id"],self.bid)
        prior = core.latest_memberships(updated)[self.bid]["id"]
        uncertain = self.decide(updated,membership="Unresolved",scopes=[debt["id"]],expected_previous=prior,recorded_at=T4)
        row = next(r for r in core.workspace_view(uncertain,A,T4)["unresolved"] if r["branch_id"]==self.bid)
        self.assertEqual({s["scope_status"] for s in row["scopes"]},{"outstanding"})
        retained = next(s for s in row["scopes"] if s["id"]==debt["id"])
        self.assertEqual(retained["scope_status_decision_path"],debt["scope_status_decision_path"])
        self.assertTrue(retained["selected"])
        edges = core.workspace_relationship_analysis(uncertain,A,T4)["edges"]
        self.assertEqual([(e["scope_status"],e["status"]) for e in edges],[("outstanding","requires_reconciliation")])
        self.assertFalse(core.route_workspace(uncertain,A,T4,query="serializer debt")["branches"])
        self.assertEqual(core.route_workspace(uncertain,A,T4,query="serializer debt",include_unresolved=True)["branches"][0]["branch_id"],self.bid)
        for p,v in first.items():
            self.assertEqual(uncertain[p],v)

    def test_historical_scope_search_separates_release_and_withdrawal(self):
        first = self.decide(scopes=[scope(description="archived parser context")])
        prior = core.latest_memberships(first)[self.bid]["id"]
        released = self.decide(first,membership="Not Participating",basis="released",
                    scopes=[scope(release="Released",description="release evidence")],expected_previous=prior,recorded_at=T3)
        row = core.workspace_view(released,A,T3)["not_participating"][0]
        self.assertEqual(row["historical_scopes"][0]["scope_status"],"released")
        self.assertEqual(row["historical_scopes"][0]["scope_status_decision_path"],row["decision_path"])
        self.assertEqual(row["historical_scopes"][0]["release_condition"],"Unreleased")
        self.assertEqual(row["continuation"][0]["status"],"historical_only")
        found = core.historical_context(released,A,T3,query="archived parser context")
        self.assertEqual(found["branches"][0]["scope_matches"][0]["scope_status"],"released")
        self.assertTrue(found["historical_evidence_is_not_current_authority"])
        explained = core.search_library(released,A,T3,query="archived parser context",
                                        explain=True,compact=True)["branches"][0]
        hits = [e for e in explained["match_explanation"]["evidence"]
                if e["field"]=="scope" and "archived" in e["terms"]]
        self.assertEqual([e["path"] for e in hits],[row["historical_scopes"][0]["path"]])
        self.assertEqual(hits[0]["status"],"released")
        self.assertIn(hits[0]["path"],released)
        route = core.route_workspace(released,A,T3,query="archived parser context")
        self.assertFalse(route["branches"])
        self.assertEqual(route["library_matches"][0]["scope_matches"][0]["path"],row["historical_scopes"][0]["path"])
        withdrawn = self.decide(first,membership="Not Participating",basis="withdrawn",scopes=[],expected_previous=prior,recorded_at=T3)
        row = core.workspace_view(withdrawn,A,T3)["not_participating"][0]
        self.assertEqual(row["historical_scopes"][0]["scope_status"],"withdrawn")
        self.assertEqual(row["historical_scopes"][0]["scope_status_decision_path"],row["decision_path"])
        self.assertEqual(row["historical_scopes"][0]["release_condition"],"Unreleased")
        self.assertIn("withdrawn",core.render_workspace(core.workspace_view(withdrawn,A,T3)))

    def test_route_and_history_pagination(self):
        state = self.decide()
        state = core.prepare_workspace_decision(state,**args(state,self.oid,scopes=[scope(head=C)],recorded_at=T3))
        before = copy.deepcopy(state)
        all_rows = core.route_workspace(state,A,T3,query="parser")
        page1 = core.route_workspace(state,A,T3,query="parser",limit=1)
        page2 = core.route_workspace(state,A,T3,query="parser",limit=1,offset=page1["next_offset"],library_offset=page1["library_next_offset"])
        self.assertEqual(page1["branches"]+page2["branches"],all_rows["branches"])
        self.assertEqual(page1["library_matches"]+page2["library_matches"],all_rows["library_matches"])
        self.assertIsNone(page2["next_offset"])
        self.assertIsNone(page2["library_next_offset"])
        self.assertEqual(core.historical_context(state,A,T3,query="parser",limit=1,offset=1)["branches"],page2["library_matches"])
        for kw in ({"offset":-1},{"library_offset":True},{"limit":0}):
            with self.assertRaises(ValueError):
                core.route_workspace(state,A,T3,**kw)
        self.assertEqual(state,before)

    def test_explicit_exclusion_without_prior_work(self):
        state = self.decide(membership="Not Participating", basis="excluded", scopes=[])
        self.assertEqual(core.workspace_view(state, A, T2)["counts"]["not_participating"], 1)

    def test_view_cannot_include_future_workspace_decision(self):
        state = self.decide()
        with self.assertRaises(ValueError):
            core.repository_library(state, A, T1)

    def test_relationship_cycle_and_unresolved_target_are_advisory(self):
        state = self.decide(scopes=[scope(relationships=[
                    {"branch_id":self.oid,"kind":"depends_on","evidence":evidence(B)}])])
        first = core.workspace_relationship_analysis(state,A,T2)
        self.assertEqual(first["edges"][0]["status"],"requires_reconciliation")
        self.assertEqual(first["possible_cycle_branch_ids"],[])
        other = scope(head=C,relationships=[{"branch_id":self.bid,"kind":"depends_on","evidence":evidence(C)}])
        both = core.prepare_workspace_decision(state, **args(state,self.oid,scopes=[other],recorded_at=T3))
        analysis = core.workspace_relationship_analysis(both,A,T3)
        self.assertEqual(set(analysis["possible_cycle_branch_ids"]),{self.bid,self.oid})
        self.assertEqual(analysis["integration_order"],"not_established")
        self.assertFalse(analysis["execution_authorized"])
        self.assertEqual({e["status"] for e in analysis["edges"]},{"current_recorded_claim"})
        self.assertEqual(core.workspace_view(state,A,T2)["counts"]["participating"],1)

    def test_continuation_never_confuses_completion_or_uncertainty_with_assignment(self):
        for condition, blockers, expected in (
                ("In Progress", [], "recorded_continuation"),
                ("Incomplete", [], "recorded_continuation"),
                ("Complete", ["release pending"], "completed_checkpoint"),
                ("Blocked", [], "review_recorded_blockers"),
                ("Paused", [], "paused_review_resume_conditions"),
                ("Awaiting Review", [], "review_required"),
                ("Unknown", [], "no_actionable_context_established")):
            state = self.decide(scopes=[scope(work_condition=condition, blockers=blockers)])
            original = copy.deepcopy(state)
            row = core.workspace_view(state,A,T2)["participating"][0]
            entry = row["continuation"][0]
            self.assertEqual(entry["status"], expected)
            self.assertEqual(entry["revision"], B)
            self.assertIn(entry["scope_path"], state)
            self.assertIn(entry["decision_path"], state)
            self.assertFalse(entry["execution_authorized"])
            self.assertTrue(entry["authorization_required"])
            self.assertEqual(core.route_workspace(state,A,T2)["branches"][0]["continuation"], row["continuation"])
            stale = core.workspace_view(state,A,T3,1)
            unresolved = next(r for r in stale["unresolved"] if r["branch_id"]==self.bid)
            self.assertEqual(unresolved["continuation"][0]["status"], "reconcile_prior_or_unresolved")
            self.assertEqual(state,original)

    def test_partial_coverage_even_with_visible_tip_is_not_actionable(self):
        state = self.decide(scopes=[scope(work_condition="In Progress", blockers=[])])
        partial = core.prepare_observation(state,snap({"A.R.C.H":A,"main":A,"work":B},True),42,A,T3)
        view = core.workspace_view(partial,A,T3)
        row = next(r for group in ("participating","unresolved") for r in view[group] if r["branch_id"]==self.bid)
        self.assertEqual(row["continuation"][0]["status"],"reconcile_prior_or_unresolved")
        self.assertIn("No actionable implementation continuation",core.render_workspace(view))
        missing = self.decide(scopes=[scope(work_condition="In Progress", blockers=[], next_context=None)])
        self.assertEqual(core.workspace_view(missing,A,T2)["participating"][0]["continuation"][0]["status"],
                         "no_actionable_context_established")

    def test_relationship_navigation_and_multiple_continuations(self):
        state = self.decide(scopes=[scope(work_condition="In Progress", blockers=[],
                     relationships=[{"branch_id":self.oid,"kind":"possible_overlap","evidence":evidence(B)}])])
        state = core.prepare_workspace_decision(state, **args(state,self.oid,
                     scopes=[scope(head=C,work_condition="Incomplete",blockers=[])],recorded_at=T3))
        graph = core.workspace_relationship_analysis(state,A,T3)
        self.assertEqual(graph["edges"][0]["target_name"],"other")
        self.assertEqual(graph["edges"][0]["target_membership"],"Participating")
        self.assertEqual(graph["edges"][0]["source_revision"], B)
        self.assertIn(graph["edges"][0]["target_record_path"],state)
        self.assertFalse(graph["execution_authorized"])
        rendered = core.render_workspace(core.workspace_view(state,A,T3))
        self.assertIn("## Recorded relationships",rendered)
        self.assertIn("recorded continuation",rendered)
        self.assertNotIn("No actionable implementation continuation",rendered)

    def test_workspace_saved_view_verification(self):
        state = self.decide()
        files = core.prepare_files(state, A, T2)
        index, markdown = json.loads(files["views/workspace-index.json"]), files["views/WORKSPACE.md"]
        fresh = core.check_workspace_views(state, A, T3, index, markdown)
        self.assertEqual(fresh["integrity"], "valid")
        self.assertFalse(fresh["regeneration_required"])
        stale = core.check_workspace_views(state, A, "2026-12-16T00:00:00Z", index, markdown)
        self.assertEqual(stale["integrity"], "valid")
        self.assertTrue(stale["regeneration_required"])
        self.assertEqual(core.check_workspace_views(state, A, T3, index, markdown + "bad")["integrity"], "invalid")
        self.assertEqual(core.check_workspace_views(state, A, T3, None, markdown)["integrity"], "missing")
        self.assertEqual(core.check_workspace_views(state, B, T3, index, markdown)["integrity"], "outdated")
        self.assertEqual(index["view_version"],2)
        old = {**index,"view_version":1}
        self.assertEqual(core.check_workspace_views(state,A,T3,old,markdown)["integrity"],"outdated")
        self.assertTrue(core.check_workspace_views(state,A,T3,old,markdown)["regeneration_required"])

    def test_views_reproducible_safe_and_linked(self):
        state = self.decide(scopes=[scope(description="parser <tag>|bad")])
        before = copy.deepcopy(state)
        files = core.prepare_files(state, A, T2)
        markdown = files["views/WORKSPACE.md"]
        self.assertNotIn("<tag>", markdown)
        for link in re.findall(r"\]\(([^)]+)\)", markdown):
            self.assertIn(link[3:] if link.startswith("../") else "views/" + link, files)
        self.assertEqual(core.prepare_files(state, A, T2), files)
        self.assertEqual(state, before)
        self.assertEqual(json.loads(files["views/workspace-index.json"]), core.workspace_view(state, A, T2))

class WorkspacePersistenceTests(unittest.TestCase):
    def test_publish_decision_and_reject_stale_head(self):
        with tempfile.TemporaryDirectory() as directory:
            subprocess.run(["git", "init", "--bare", "--initial-branch=main", directory], check=True, capture_output=True)
            store = storage.BareGitStore(directory)
            tree = store.git("mktree", data=b"").decode().strip()
            main = store.git("commit-tree", tree, "-m", "fixture").decode().strip()
            store.git("update-ref", "refs/heads/main", main)
            store.git("update-ref", "refs/heads/work", main)
            package = {p: (ROOT / ("LICENSE" if p == "LICENSE" else "distribution/" + p)).read_text(encoding="utf-8") for p in core.PACKAGE_PATHS}
            staged = core.prepare_installation(42, "fixture/consumer", "main", main, os.environ.get("GITHUB_SHA", A),
                        snap({"main": main, "work": main}), package, {p: core.git_blob_sha(v) for p,v in package.items()}, T0)
            first = store.create(staged["files"], main)
            store.git("update-ref", storage.REF, first, "0" * 40)
            observed = fixture_refresh(store, expected_head=first, provider_id=42,
                       repository="fixture/consumer", snapshot=snap({"main": main, "work": main, "A.R.C.H": first}),
                       recorded_at=T1, authorization="fixture")["candidate"]
            state = storage.load_tree(store.tree(observed))
            bid = next(v["id"] for p,v in state.items() if p.startswith("branches/") and v["name"] == "work")
            decision = args(state, bid, expected_head=observed, evidence=[evidence(observed)])
            original = store.tree(observed)
            original_transaction = storage._publish_lifecycle_transaction
            competing = store.git("commit-tree", tree, "-p", main, "-m", "competing workspace fixture").decode().strip()
            def advance_then_publish(target_store, expected, candidate, name, tip):
                target_store.git("update-ref", "refs/heads/work", competing, main)
                return original_transaction(target_store, expected, candidate, name, tip)
            storage._publish_lifecycle_transaction = advance_then_publish
            try:
                with self.assertRaises(ValueError):
                    storage._publish_workspace_decision_legacy(store, **decision)
                self.assertEqual(store.head(), observed)
                self.assertEqual(store.git("show-ref", "--hash", "refs/heads/work").decode().strip(), competing)
            finally:
                storage._publish_lifecycle_transaction = original_transaction
            store.git("update-ref", "refs/heads/work", main, competing)
            result = storage._publish_workspace_decision_legacy(store, **decision)
            final = result["candidate"]
            self.assertEqual(store.head(), final)
            after = store.tree(final)
            for p,v in original.items():
                if not p.startswith("views/"):
                    self.assertEqual(after[p], v)
            self.assertEqual(json.loads(after["views/workspace-index.json"])["counts"]["participating"], 1)
            with self.assertRaises(ValueError):
                storage._publish_workspace_decision_legacy(store, **decision)
            self.assertEqual(store.head(), final)
            self.assertEqual(store.git("show-ref", "--hash", "refs/heads/main").decode().strip(), main)
            self.assertEqual(store.git("show-ref", "--hash", "refs/heads/work").decode().strip(), main)

class ProjectionEfficiencyTests(unittest.TestCase):
    def test_growth_reuses_single_library_and_preserves_results(self):
        import time
        from unittest.mock import patch
        from datetime import datetime,timezone,timedelta
        start=datetime(2026,12,8,tzinfo=timezone.utc)
        state=core.initial_state(42,"fixture/consumer","main","a"*40,start.isoformat())
        refs={"main":"a"*40,"A.R.C.H":"a"*40,**{"work/"+str(i):format(i+1,"040x") for i in range(40)}}
        for i in range(1,7):
            state=core.prepare_observation(state,{"refs":refs,"pages":1,"coverage":"complete","limitations":[]},42,"a"*40,(start+timedelta(minutes=i)).isoformat())
        at=(start+timedelta(minutes=7)).isoformat()
        before=core.library_digest(state)
        begin=time.perf_counter()
        expected=core.search_library(state,"a"*40,at,query="work",limit=100)
        core.workspace_view(state,"a"*40,at)
        old_elapsed=time.perf_counter()-begin
        begin=time.perf_counter()
        with patch.object(core,"repository_library",wraps=core.repository_library) as measured:
            routed=core.route_workspace(state,"a"*40,at,query="work",include_unresolved=True)
            self.assertEqual(measured.call_count,1)
        elapsed=time.perf_counter()-begin
        self.assertEqual(routed["library_matches"],expected["branches"])
        self.assertEqual(routed["library_match_count"],expected["match_count"])
        self.assertEqual(core.library_digest(state),before)
        print("ARCH_PROJECTION_BENCHMARK branches=42 observations=6 separate_reads_seconds=%.6f shared_route_seconds=%.6f"%(old_elapsed,elapsed))


if __name__ == "__main__":
    unittest.main()
