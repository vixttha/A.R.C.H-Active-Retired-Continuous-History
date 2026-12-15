"""Ordinary reporting, authority and dependency regressions; synthetic authority only."""
import copy
import json
import os
from pathlib import Path
from datetime import timedelta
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

def grant(role):
    def verify(request):
        return {"request": request, "allowed": request["required_role"] == role, "reference": "synthetic attestation"}
    return verify

def common(state, bid, **kw):
    return {"provider_id": 42, "repository": "fixture/consumer", "expected_head": A,
            "branch_id": bid, "expected_tip": state["branches/records/" + bid + ".json"]["tip"], **kw}

def proposal(state, bid, **kw):
    return common(state, bid, reporter="fixture reporter", source="fixture", authorization="fixture authorization",
                  proposed_field="activity", proposed_value="Paused", reason="parser investigation",
                  evidence=[{"reference": "fixture source", "revision": state["branches/records/" + bid + ".json"]["tip"]}],
                  confidence="Medium", limitations=[], recorded_at=T2, verifier=grant("Reporter"), **{}) | kw

def report_review(state, bid, rid, **kw):
    return common(state, bid, report_id=rid, expected_previous=None, reviewer="fixture approver",
                  authorization="fixture approval", reason="fixture review", review_status="rejected",
                  recorded_at=T4, verifier=grant("Approver")) | kw

def latest_report(state, old):
    return next(v["id"] for p,v in state.items() if p.startswith("reports/") and p not in old)

def lifecycle(state, bid, **kw):
    tip = state["branches/records/" + bid + ".json"]["tip"]
    return common(state, bid, expected_tree=C, expected_previous=None, kind="classification",
                  changes={"activity": "Paused"}, actor="fixture owner", authorization="fixture approval",
                  reason="accepted pause", evidence=[{"source": "fixture", "reference": "fixture",
                  "revision": tip, "kind": "owner_declaration", "recorded_at": T2}], recorded_at=T3) | kw

class ReportingTests(unittest.TestCase):
    def setUp(self):
        init = core.initial_state(42, "fixture/consumer", "main", A, T0)
        self.state = core.prepare_observation(init, snap({"A.R.C.H": A, "main": A, "work": B, "other": C}), 42, A, T1)
        self.bid = next(v["id"] for p,v in self.state.items() if p.startswith("branches/") and v["name"] == "work")
        self.path = "branches/records/" + self.bid + ".json"

    def submit(self, state=None, **kw):
        state = self.state if state is None else state
        return core.prepare_report(state, **proposal(state, self.bid, **kw))

    def test_report_only_appends_and_is_searchable(self):
        state = self.submit()
        for p,v in self.state.items():
            self.assertEqual(state[p], v)
        self.assertEqual(state[self.path]["activity"], "Unknown")
        row = core.search_library(state, A, T2, query="parser investigation")["branches"][0]
        self.assertEqual(row["id"], self.bid)
        self.assertEqual(row["reports"][0]["effective_status"], "pending")
        files = core.prepare_files(state, A, T2)
        for view in ("views/REPOSITORY-OVERVIEW.md", "views/WORKSPACE.md"):
            for link in re.findall(r"\]\(([^)]+)\)", files[view]):
                self.assertIn(link[3:] if link.startswith("../") else "views/" + link, files)

    def test_explained_report_search_links_exact_proposals(self):
        first = self.submit()
        first_id = latest_report(first, self.state)
        state = self.submit(first, reason="lexer investigation", recorded_at=T3)
        second_id = latest_report(state, first)
        before = copy.deepcopy(state)
        for query, report_id in (("parser investigation", first_id),
                                 ("lexer investigation", second_id)):
            full = core.search_library(state, A, T3, query=query)
            for compact in (False, True):
                result = core.search_library(state, A, T3, query=query,
                                             explain=True, compact=compact)
                self.assertEqual(result["match_count"], full["match_count"])
                row = result["branches"][0]
                self.assertEqual(row["id"], self.bid)
                hits = [e for e in row["match_explanation"]["evidence"]
                        if e["field"] == "report" and query.split()[0] in e["terms"]]
                expected = "reports/proposals/" + report_id + ".json"
                self.assertEqual([e["path"] for e in hits], [expected])
                self.assertEqual(state[expected]["reason"], query)
                self.assertTrue(all(e["status"] == "recorded_claim" for e in hits))
        self.assertEqual(state, before)

    def test_authority_fails_closed_and_no_role_inheritance(self):
        for verifier in (None, grant("Reader"), grant("Approver"), grant("Operator"),
                         lambda r: True, lambda r: {"request": {**r, "expected_head": C}, "allowed": True, "reference": "wrong"},
                         lambda r: {"request": r, "allowed": 1, "reference": "wrong"}):
            with self.assertRaises(ValueError):
                self.submit(verifier=verifier)
        def unavailable(request):
            raise RuntimeError("unavailable")
        with self.assertRaises(ValueError):
            self.submit(verifier=unavailable)
        with self.assertRaises(ValueError):
            self.submit(repository="foreign/repo")

    def test_exact_payload_bound_to_attestation(self):
        captured = []
        def verifier(request):
            captured.append(request)
            return {"request": request, "allowed": True, "reference": "fixture"}
        first = self.submit(verifier=verifier)
        self.submit(verifier=verifier, proposed_value="Blocked")
        self.assertNotEqual(captured[0]["payload_digest"], captured[1]["payload_digest"])
        self.assertEqual(captured[0]["branch_id"], self.bid)
        with self.assertRaises(ValueError):
            self.submit(verifier=lambda r: {"request": captured[0], "allowed": True, "reference": "replay"}, proposed_value="Blocked")

    def test_conflicting_reports_preserved_and_explicit_rejection(self):
        first = self.submit()
        r1 = latest_report(first, self.state)
        second = self.submit(first, proposed_value="Blocked", recorded_at=T3)
        r2 = latest_report(second, first)
        claims = core.inspect_library_record(second, A, T3, self.bid)["reports"]
        self.assertEqual({c["effective_status"] for c in claims}, {"unresolved"})
        rejected = core.prepare_report_review(second, **report_review(second, self.bid, r2))
        self.assertEqual(rejected["reports/proposals/" + r1 + ".json"], first["reports/proposals/" + r1 + ".json"])
        self.assertEqual(rejected["reports/proposals/" + r2 + ".json"], second["reports/proposals/" + r2 + ".json"])
        claims = core.inspect_library_record(rejected, A, T4, self.bid)["reports"]
        self.assertEqual({c["effective_status"] for c in claims}, {"pending", "rejected"})
        self.assertEqual(rejected[self.path], self.state[self.path])

    def test_acceptance_requires_authoritative_matching_record(self):
        first = self.submit()
        rid = latest_report(first, self.state)
        with self.assertRaises(ValueError):
            core.prepare_report_review(first, **report_review(first, self.bid, rid, review_status="accepted"))
        decided = core.prepare_lifecycle_decision(first, **lifecycle(first, self.bid))
        ep = next(p for p in decided if p.startswith("history/") and p not in first)
        with self.assertRaises(ValueError):
            core.prepare_report_review(decided, **report_review(decided, self.bid, rid, review_status="accepted", decision_path=ep, verifier=grant("Reporter")))
        reviewed = core.prepare_report_review(decided, **report_review(decided, self.bid, rid, review_status="accepted", decision_path=ep))
        self.assertEqual(reviewed[self.path]["activity"], "Paused")
        history=core.historical_timeline(reviewed,A,T4,branch_id=self.bid,kinds=["report_proposal","report_review"],compact=False)
        self.assertEqual([e["kind"] for e in history["events"]],["report_proposal","report_review"])
        self.assertEqual(history["events"][0]["time_basis"],"submitted_at")
        self.assertEqual(history["events"][1]["time_basis"],"reviewed_at")
        self.assertIn({"relation":"report_proposal","path":"reports/proposals/"+rid+".json"},history["events"][1]["links"])
        self.assertIn({"relation":"accepted_decision","path":ep},history["events"][1]["links"])
        self.assertFalse(history["events"][1]["execution_authorized"])
        self.assertEqual(core.inspect_library_record(reviewed, A, T4, self.bid)["reports"][0]["effective_status"], "accepted")
        for p,v in decided.items():
            self.assertEqual(reviewed[p], v)

    def test_incomplete_stale_partial_and_supersession(self):
        first = self.submit(evidence=[], limitations=["not observed"])
        rid = latest_report(first, self.state)
        self.assertEqual(core.inspect_library_record(first, A, T2, self.bid)["reports"][0]["effective_status"], "unresolved")
        newer = self.submit(first, recorded_at=T3)
        newer_id = latest_report(newer, first)
        reviewed = core.prepare_report_review(newer, **report_review(newer, self.bid, rid, review_status="superseded", superseded_by=newer_id))
        self.assertEqual(core.inspect_library_record(reviewed, A, T4, self.bid)["reports"][0]["effective_status"], "superseded")
        history = core.historical_timeline(reviewed,A,T4,branch_id=self.bid,kinds=["report_review"],compact=False)
        self.assertIn({"relation":"superseded_by","path":"reports/proposals/"+newer_id+".json"},history["events"][0]["links"])
        self.assertEqual(history["events"][0]["record"]["review_status"],"superseded")
        changed = core.prepare_observation(reviewed, snap({"A.R.C.H": A, "main": A}, True), 42, A, T5)
        self.assertEqual(core.inspect_library_record(changed, A, T5, self.bid)["reports"][1]["effective_status"], "unresolved")
        aged = core.inspect_library_record(newer, A, "2026-12-16T00:00:00Z", self.bid)
        self.assertIn("report_stale", aged["reports"][1]["uncertainty"])

    def test_terminal_review_and_tampered_ancestry(self):
        first = self.submit()
        rid = latest_report(first, self.state)
        unresolved = core.prepare_report_review(first, **report_review(first, self.bid, rid, review_status="unresolved"))
        r2 = latest_report(unresolved, first)
        rejected = core.prepare_report_review(unresolved, **report_review(unresolved, self.bid, rid, expected_previous=r2, recorded_at=T5))
        r3 = latest_report(rejected, unresolved)
        with self.assertRaises(ValueError):
            core.prepare_report_review(rejected, **report_review(rejected, self.bid, rid, expected_previous=r3, recorded_at="2026-12-08T00:06:00Z"))
        bad = copy.deepcopy(rejected)
        bad["reports/proposals/" + r3 + ".json"]["previous_review_id"] = None
        with self.assertRaises(ValueError):
            core.validate(bad)

    def test_accepted_claim_can_be_explicitly_superseded_without_rewriting(self):
        first = self.submit()
        rid = latest_report(first, self.state)
        decided = core.prepare_lifecycle_decision(first, **lifecycle(first, self.bid))
        ep = next(p for p in decided if p.startswith("history/") and p not in first)
        accepted = core.prepare_report_review(decided, **report_review(decided, self.bid, rid, review_status="accepted", decision_path=ep))
        review_id = latest_report(accepted, decided)
        newer = self.submit(accepted, recorded_at=T5, proposed_value="Blocked")
        new_id = latest_report(newer, accepted)
        self.assertEqual({c["effective_status"] for c in core.inspect_library_record(newer, A, T5, self.bid)["reports"]}, {"unresolved"})
        superseded = core.prepare_report_review(newer, **report_review(newer, self.bid, rid,
            expected_previous=review_id, review_status="superseded", superseded_by=new_id,
            recorded_at="2026-12-08T00:06:00Z"))
        self.assertEqual(superseded["reports/proposals/" + review_id + ".json"], accepted["reports/proposals/" + review_id + ".json"])
        self.assertEqual({c["effective_status"] for c in core.inspect_library_record(superseded, A, "2026-12-08T00:06:00Z", self.bid)["reports"]}, {"superseded", "pending"})

    def test_accepted_report_not_current_after_authoritative_change(self):
        first = self.submit()
        rid = latest_report(first, self.state)
        decided = core.prepare_lifecycle_decision(first, **lifecycle(first, self.bid))
        ep = next(p for p in decided if p.startswith("history/") and p not in first)
        accepted = core.prepare_report_review(decided, **report_review(decided, self.bid, rid, review_status="accepted", decision_path=ep))
        changed = core.prepare_lifecycle_decision(accepted, **lifecycle(accepted, self.bid,
                    expected_previous=decided[ep]["id"], changes={"activity":"Blocked"}, recorded_at=T5))
        claim = core.inspect_library_record(changed, A, T5, self.bid)["reports"][0]
        self.assertEqual(claim["recorded_status"], "accepted")
        self.assertEqual(claim["effective_status"], "unresolved")
        self.assertIn("accepted_classification_changed", claim["uncertainty"])
        self.assertEqual(changed[self.path]["activity"], "Blocked")

    def test_accepted_membership_report_becomes_unresolved_after_withdrawal(self):
        from test_workspace import args as membership_args
        first = self.submit(proposed_field="membership", proposed_value="Participating")
        rid = latest_report(first,self.state)
        decided = core.prepare_workspace_decision(first, **membership_args(first,self.bid,recorded_at=T3))
        member = core.latest_memberships(decided)[self.bid]
        path = "workspace/memberships/" + member["id"] + ".json"
        accepted = core.prepare_report_review(decided, **report_review(decided,self.bid,rid,review_status="accepted",decision_path=path))
        self.assertEqual(core.inspect_library_record(accepted,A,T4,self.bid)["reports"][0]["effective_status"],"accepted")
        withdrawn = core.prepare_workspace_decision(accepted, **membership_args(accepted,self.bid,
                 membership="Not Participating",basis="withdrawn",scopes=[],expected_previous=member["id"],recorded_at=T5))
        claim = core.inspect_library_record(withdrawn,A,T5,self.bid)["reports"][0]
        self.assertEqual(claim["recorded_status"],"accepted")
        self.assertEqual(claim["effective_status"],"unresolved")
        self.assertIn("accepted_workspace_context_changed",claim["uncertainty"])

    def test_multiple_blockers_are_not_mutually_exclusive(self):
        first = self.submit(proposed_field="blocker", proposed_value="missing dependency")
        second = self.submit(first, proposed_field="blocker", proposed_value="awaiting review", recorded_at=T3)
        self.assertEqual({c["effective_status"] for c in core.inspect_library_record(second, A, T3, self.bid)["reports"]}, {"pending"})

    def test_report_age_can_require_regeneration_independent_of_observation_age(self):
        first = self.submit()
        refreshed = core.prepare_observation(first, snap({"A.R.C.H": A, "main": A, "work": B, "other": C}), 42, A, T3)
        files = core.prepare_files(refreshed, A, T3)
        result = core.check_library_views(refreshed, A, "2026-12-15T00:02:30Z",
            json.loads(files["views/branch-index.json"]), files["views/REPOSITORY-OVERVIEW.md"])
        self.assertEqual(result["integrity"], "valid")
        self.assertEqual(result["freshness"], "fresh")
        self.assertTrue(result["regeneration_required"])

    def test_malformed_pr_page_is_partial_not_complete(self):
        pr = core.collect_open_pr_pages(lambda n: ([{"number": 1}], False),
            manifest=self.state["manifest.json"], source_head=A, tip=B, recorded_at=T2)
        self.assertEqual(pr["coverage"], "partial")
        self.assertEqual(pr["items"], [])
        self.assertFalse(core.dependency_analysis(self.state, A, T2, self.bid, pull_requests=pr)["retirement_clearance"])

    def test_dependency_provider_identity_partial_and_no_clearance(self):
        m = self.state["manifest.json"]
        item = {"number": 1, "base": "work", "head": "work", "base_repository_id": 42, "head_repository_id": 99,
                "state": "open", "reference": "fixture PR 1"}
        def pages(n):
            if n == 1:
                return [item], True
            raise RuntimeError("unavailable")
        pr = core.collect_open_pr_pages(pages, manifest=m, source_head=A, tip=B, recorded_at=T2)
        self.assertEqual(pr["coverage"], "partial")
        result = core.dependency_analysis(self.state, A, T2, self.bid, pull_requests=pr)
        finding = result["checks"]["open_pull_requests"]["findings"][0]
        self.assertIn("as base", finding["fact"])
        self.assertNotIn("base/head", finding["fact"])
        self.assertFalse(result["retirement_clearance"])
        self.assertEqual(result["checks"]["provider_side_effects"]["coverage"], "unavailable")
        with self.assertRaises(ValueError):
            core.dependency_analysis(self.state, A, T2, self.bid, pull_requests={**pr, "tip": C})
        empty = core.dependency_analysis(self.state, A, T2, self.bid)
        self.assertEqual(empty["coverage"], "partial")
        self.assertFalse(empty["retirement_clearance"])

class ReportingPersistenceTests(unittest.TestCase):
    def test_isolated_report_publish_and_git_dependency_scan(self):
        anchor=core.instant(core.now())
        t0,t1,t2=[(anchor-timedelta(minutes=n)).isoformat() for n in (3,2,1)]
        with tempfile.TemporaryDirectory() as directory:
            subprocess.run(["git", "init", "--bare", "--initial-branch=main", directory], check=True, capture_output=True)
            store = storage.BareGitStore(directory)
            tree = store.git("mktree", data=b"").decode().strip()
            seed = store.git("commit-tree", tree, "-m", "fixture").decode().strip()
            main = store.create({"docs/notes.md": "Reference feature/work\n", "scripts/run.sh": "echo feature/work\n",
                                 ".github/workflows/build.yml": "branches: [feature/work]\n"}, seed)
            work = store.git("commit-tree", tree, "-p", main, "-m", "unmerged fixture").decode().strip()
            store.git("update-ref", "refs/heads/main", main)
            store.git("update-ref", "refs/heads/feature/work", work)
            package = {p: (ROOT / ("LICENSE" if p == "LICENSE" else "distribution/" + p)).read_text(encoding="utf-8") for p in core.PACKAGE_PATHS}
            staged = core.prepare_installation(42, "fixture/consumer", "main", main, os.environ.get("GITHUB_SHA", A),
                        snap({"main": main, "feature/work": work}), package, {p: core.git_blob_sha(v) for p,v in package.items()}, t0)
            first = store.create(staged["files"], main)
            store.git("update-ref", storage.REF, first, "0" * 40)
            observed = fixture_refresh(store, expected_head=first, provider_id=42, repository="fixture/consumer",
                       snapshot=snap({"main": main, "feature/work": work, "A.R.C.H": first}), recorded_at=t1,
                       authorization="fixture")["candidate"]
            state = storage.load_tree(store.tree(observed))
            bid = next(v["id"] for p,v in state.items() if p.startswith("branches/") and v["name"] == "feature/work")
            git = storage.collect_git_dependencies(store, state, source_head=observed, branch_id=bid, comparison_head=main, recorded_at=t2)
            self.assertEqual(git["unmerged_count"], 1)
            self.assertEqual({m["category"] for m in git["matches"]}, {"documentation", "scripts", "workflow_automation"})
            analysis = core.dependency_analysis(state, observed, t2, bid, git_evidence=git)
            self.assertFalse(analysis["retirement_clearance"])
            self.assertEqual(analysis["checks"]["scripts"]["findings"][0]["confidence"], "possible")
            bounded = storage.collect_git_dependencies(store, state, source_head=observed, branch_id=bid, comparison_head=main, recorded_at=t2, max_files=1)
            self.assertIn("scan bound reached", bounded["limitations"])
            request = proposal(state, bid, expected_head=observed, recorded_at=t2)
            original = store.tree(observed)
            with self.assertRaises(ValueError):
                storage.publish_report_record(store, **{**request, "verifier": grant("Reader")})
            receipt = storage.publish_report_record(store, **request)
            current = receipt["candidate"]
            for p,v in original.items():
                if not p.startswith("views/"):
                    self.assertEqual(store.tree(current)[p], v)
            with self.assertRaises(ValueError):
                storage.publish_report_record(store, **request)
            current_state = storage.load_tree(store.tree(current))
            d = lifecycle(current_state, bid, expected_head=current, expected_tree=tree, recorded_at=core.now())
            d["evidence"]=[{**e,"recorded_at":t2} for e in d["evidence"]]
            with self.assertRaises(ValueError):
                storage.publish_authorized_decision(store, operation="lifecycle_decision", verifier=grant("Reporter"), **d)
            approved = storage.publish_authorized_decision(store, operation="lifecycle_decision", verifier=grant("Approver"), **d)
            self.assertEqual(approved["authority_reference"], "synthetic attestation")
            self.assertEqual(store.git("show-ref", "--hash", "refs/heads/main").decode().strip(), main)
            self.assertEqual(store.git("show-ref", "--hash", "refs/heads/feature/work").decode().strip(), work)

if __name__ == "__main__":
    unittest.main()
