"""Ordinary lifecycle regressions, using synthetic evidence only."""
import copy
import json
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


A, B, C = ("a" * 40, "b" * 40, "c" * 40)
T0, T1, T2, T3, T4, T5 = [f"2026-12-08T00:0{i}:00Z" for i in range(6)]

def snap(refs, partial=False):
    return {"refs": refs, "pages": 1, "coverage": "partial" if partial else "complete",
            "limitations": ["incomplete"] if partial else []}

def ev(tip, time=T1):
    return {"source": "synthetic fixture", "reference": "fixture evidence",
            "revision": tip, "kind": "owner_declaration", "recorded_at": time}

def review(tip=B, tree=C, time=T1):
    return {"tip": tip, "tree": tree, "recorded_at": time, "coverage": "complete",
            "checks": {k: {"outcome": "clear", "reference": "synthetic " + k} for k in core.DEPENDENCY_CHECKS},
            "limitations": []}

def args(state, bid, **kw):
    row = state["branches/records/" + bid + ".json"]
    return {"provider_id": 42, "repository": "fixture/consumer", "expected_head": A,
            "branch_id": bid, "expected_tip": row["tip"], "expected_tree": C,
            "expected_previous": None, "kind": "classification", "changes": {"purpose": "Feature"},
            "actor": "fixture owner", "authorization": "fixture approval", "reason": "recorded decision",
            "evidence": [ev(row["tip"])], "recorded_at": T2, **kw}

def retirement_args(**kw):
    return {"kind": "retirement", "changes": {"disposition": "Retired", "historical_role": "Previous Implementation"},
            "dependency_review": review(), "preservation_plan": "Retain exact original ref and history.",
            "lessons": "Parser compatibility experiment", **kw}

class LifecycleTests(unittest.TestCase):
    def setUp(self):
        init = core.initial_state(42, "fixture/consumer", "main", A, T0)
        self.state = core.prepare_observation(init, snap({"A.R.C.H": A, "main": A, "work": B, "replacement": C}), 42, A, T1)
        self.bid = next(v["id"] for p,v in self.state.items() if p.startswith("branches/") and v["name"] == "work")
        self.path = "branches/records/" + self.bid + ".json"
        self.replacement = next(v["id"] for p,v in self.state.items() if p.startswith("branches/") and v["name"] == "replacement")

    def decide(self, state=None, **kw):
        state = self.state if state is None else state
        return core.prepare_lifecycle_decision(state, **args(state, self.bid, **kw))

    def retire(self, state=None, **kw):
        return self.decide(state, **retirement_args(**kw))


    def test_read_only_preflight_reuses_staging_prerequisites(self):
        before = copy.deepcopy(self.state)
        proposal = args(self.state, self.bid, **retirement_args())
        kind = proposal.pop("kind")
        first = core.lifecycle_preflight(self.state, operation=kind, **proposal)
        self.assertEqual(first, core.lifecycle_preflight(self.state, operation=kind, **proposal))
        self.assertEqual(first["status"], "recorded_prerequisites_satisfied")
        self.assertFalse(first["execution_authorized"])
        self.assertEqual(first["host_readback"], "not_established")
        for update in ({"dependency_review": None}, {"expected_tip": C},
                       {"recorded_at": "2026-12-16T00:00:00Z"}, {"preservation_plan": ""}):
            blocked = core.lifecycle_preflight(self.state, operation=kind, **{**proposal, **update})
            self.assertEqual(blocked["status"], "blocked")
            self.assertTrue(blocked["blockers"])
        self.assertEqual(self.state, before)

    def test_dependency_review_context_does_not_promote_claim(self):
        result = core.dependency_review_context(self.state, A, T2, self.bid, tree=C, review=review())
        self.assertEqual(set(result["checks"]), set(core.DEPENDENCY_CHECKS))
        self.assertEqual(result["formal_review_status"], "recorded_complete_claim")
        self.assertFalse(result["retirement_clearance"])
        self.assertTrue(all(v["clearance"] == "not_established" for v in result["checks"].values()))
        bad = core.dependency_review_context(self.state, A, T2, self.bid, tree=C, review=review(tree=A))
        self.assertEqual(bad["formal_review_status"], "blocked")

    def test_rename_preflight_never_calls_authority_or_creates_request(self):
        proposal = dict(provider_id=42, repository="fixture/consumer", expected_head=A,
                        branch_id=self.bid, expected_tip=B, expected_tree=C, destination="new/work",
                        actor="fixture", authorization="fixture declaration", reason="fixture",
                        review=review(), preservation_plan="retain exact ref", expected_side_effects=[],
                        recorded_at=T2)
        before = copy.deepcopy(self.state)
        result = core.lifecycle_preflight(self.state, operation="rename", **proposal)
        self.assertEqual(result["status"], "recorded_prerequisites_satisfied")
        self.assertFalse(result["execution_authorized"])
        for dest in ("main", "replacement", "work"):
            blocked = core.lifecycle_preflight(self.state, operation="rename", **{**proposal, "destination": dest})
            self.assertEqual(blocked["status"], "blocked")
        self.assertEqual(self.state, before)
        self.assertEqual(core.operation_history(self.state, A, T2)["match_count"], 0)

    def test_independent_classifications_and_frozen_label(self):
        before = copy.deepcopy(self.state)
        changed = self.decide(changes={"purpose": "Fix", "disposition": "Legacy", "historical_role": "Snapshot",
                                       "activity": "In Progress", "restrictions": "Frozen"})
        row = changed[self.path]
        self.assertEqual((row["disposition"], row["activity"], row["historical_role"]), ("Legacy", "In Progress", "Snapshot"))
        self.assertEqual(row["restrictions"], "Frozen")
        self.assertEqual(row["tip"], B)
        self.assertEqual(self.state, before)
        event = core.lifecycle_events(changed, self.bid)[0]
        unfrozen = self.decide(changed, expected_previous=event["id"], recorded_at=T3, changes={"restrictions": "None"})
        self.assertEqual(unfrozen[self.path]["restrictions"], "None")
        self.assertEqual(unfrozen["history/events/" + event["id"] + ".json"], event)

    def test_retirement_preserves_ref_and_withdraws_workspace(self):
        retired = self.retire(replacement_branch_id=self.replacement)
        event = core.lifecycle_events(retired, self.bid)[0]
        self.assertEqual(retired[self.path]["disposition"], "Retired")
        self.assertEqual(retired[self.path]["tip"], B)
        self.assertEqual(retired[self.path]["presence"], "present")
        self.assertEqual(event["before"], event["after"])
        self.assertEqual(event["dependency_review"]["tip"], B)
        self.assertEqual(event["replacement_branch_id"], self.replacement)
        self.assertEqual(core.latest_memberships(retired)[self.bid]["basis"], "withdrawn")
        self.assertEqual(core.workspace_view(retired, A, T2)["participating"], [])
        result = core.historical_context(retired, A, T2, query="parser compatibility experiment")
        self.assertEqual(result["branches"][0]["id"], self.bid)
        self.assertEqual(result["source_reachability"], "unverified")
        self.assertTrue(result["historical_evidence_is_not_current_authority"])

    def test_retirement_requires_complete_clear_review_and_exact_target(self):
        bad = review()
        bad["checks"]["unmerged_work"]["outcome"] = "blocked"
        for kw in ({"dependency_review": None}, {"dependency_review": bad},
                   {"dependency_review": review(tip=A)}, {"dependency_review": review(tree=A)},
                   {"dependency_review": review(time=T0)}, {"preservation_plan": " "},
                   {"replacement_branch_id": self.bid}, {"expected_tip": C},
                   {"authorization": ""}, {"evidence": [ev(A)]}):
            with self.assertRaises(ValueError):
                self.retire(**kw)
        with self.assertRaises(ValueError):
            self.retire(dependency_review={**review(), "coverage": "partial"})
        partial = core.prepare_observation(self.state, snap({"work": B}, True), 42, A, T2)
        with self.assertRaises(ValueError):
            self.retire(partial, recorded_at=T3, dependency_review=review(time=T2))

    def test_protected_branches_and_unsupported_operations(self):
        for name in ("main", "A.R.C.H"):
            bid = next(v["id"] for p,v in self.state.items() if p.startswith("branches/") and v["name"] == name)
            with self.assertRaises(ValueError):
                core.prepare_lifecycle_decision(self.state, **args(self.state, bid, **retirement_args()))
        for kind in ("rename", "delete", "merge", "release"):
            with self.assertRaises(ValueError):
                self.decide(kind=kind)
        with self.assertRaises(ValueError):
            self.decide(changes={"disposition": "Retired"})

    def test_reinstatement_requires_retirement_and_does_not_rejoin_workspace(self):
        retired = self.retire()
        event = core.lifecycle_events(retired, self.bid)[0]
        common = dict(kind="reinstatement", changes={"disposition": "Active"}, expected_previous=event["id"], recorded_at=T3)
        with self.assertRaises(ValueError):
            self.decide(retired, **common)
        resumed = self.decide(retired, **common, retirement_id=event["id"])
        self.assertEqual(resumed[self.path]["disposition"], "Active")
        self.assertEqual(core.latest_memberships(resumed)[self.bid]["state"], "Not Participating")
        self.assertEqual(resumed["history/events/" + event["id"] + ".json"], event)
        with self.assertRaises(ValueError):
            self.decide(retired, expected_previous=event["id"], recorded_at=T3, changes={"disposition": "Active"})

    def test_external_disappearance_and_reuse_retain_retirement(self):
        retired = self.retire()
        absent = core.prepare_observation(retired, snap({"main": A, "A.R.C.H": A}), 42, A, T3)
        self.assertEqual(absent[self.path]["disposition"], "Retired")
        self.assertEqual(absent[self.path]["presence"], "absent")
        reused = core.prepare_observation(absent, snap({"main": A, "A.R.C.H": A, "work": B}), 42, A, T4)
        rows = core.search_library(reused, A, T4, query="work")["branches"]
        rows = [r for r in rows if r["name"] == "work"]
        self.assertEqual(len(rows), 2)
        self.assertEqual(next(r for r in rows if r["id"] == self.bid)["disposition"], "Retired")
        self.assertEqual(next(r for r in rows if r["id"] != self.bid)["disposition"], "Unknown")

    def test_append_only_correction_and_replay_tamper(self):
        first = self.decide()
        event = core.lifecycle_events(first, self.bid)[0]
        corrected = self.decide(first, kind="correction", corrects=event["id"],
                                expected_previous=event["id"], recorded_at=T3, changes={"purpose": "Fix"})
        self.assertEqual(corrected["history/events/" + event["id"] + ".json"], event)
        bad = copy.deepcopy(corrected)
        bad[self.path]["purpose"] = "Audit"
        with self.assertRaises(ValueError):
            core.validate(bad)
        bad = copy.deepcopy(corrected)
        del bad["history/events/" + event["id"] + ".json"]
        with self.assertRaises(ValueError):
            core.validate(bad)

    def test_historical_retirement_reinstatement_correction_links(self):
        retired = self.retire(replacement_branch_id=self.replacement)
        first = core.lifecycle_events(retired,self.bid)[0]
        resumed = self.decide(retired,kind="reinstatement",changes={"disposition":"Active"},
                              retirement_id=first["id"],expected_previous=first["id"],recorded_at=T3)
        second = core.lifecycle_events(resumed,self.bid)[-1]
        corrected = self.decide(resumed,kind="correction",corrects=second["id"],
                                expected_previous=second["id"],recorded_at=T4,changes={"purpose":"Fix"})
        timeline = core.historical_timeline(corrected,A,T5,branch_id=self.bid,
                                            kinds=["retirement","reinstatement","correction"],compact=False)
        self.assertEqual([e["kind"] for e in timeline["events"]],["retirement","reinstatement","correction"])
        self.assertEqual(timeline["events"][0]["record"],first)
        self.assertIn({"relation":"retirement_withdrawal","path":"workspace/memberships/"+first["workspace_membership_id"]+".json"},timeline["events"][0]["links"])
        self.assertEqual(timeline["events"][0]["classification_before"],first["before_classification"])
        self.assertEqual(timeline["events"][0]["classification_after"],first["after_classification"])
        self.assertIn({"relation":"prior_retirement","path":"history/events/"+first["id"]+".json"},timeline["events"][1]["links"])
        self.assertIn({"relation":"corrects","path":"history/events/"+second["id"]+".json"},timeline["events"][2]["links"])
        match = core.historical_context(corrected,A,T5,query="parser compatibility experiment",
                                        evidence=True,explain=True,compact=True)
        self.assertTrue(any(e["id"]==first["id"] for e in match["events"]))

    def test_reused_name_cannot_supply_evidence_to_absent_lineage(self):
        first = self.decide()
        original = core.lifecycle_events(first, self.bid)[0]
        absent = core.prepare_observation(first, snap({"main": A, "A.R.C.H": A}), 42, A, T3)
        reused = core.prepare_observation(absent, snap({"main": A, "A.R.C.H": A, "work": B}), 42, A, T4)
        bad = copy.deepcopy(reused)
        record = bad["history/events/" + original["id"] + ".json"]
        record["recorded_at"] = T5
        record["observation_id"] = max((o for _, o in core.entries(bad, "observations/runs/")), key=lambda o: core.instant(o["recorded_at"]))["id"]
        with self.assertRaises(ValueError):
            core.validate(bad)

    def test_stale_decisions_and_history_time(self):
        first = self.decide()
        with self.assertRaises(ValueError):
            self.decide(first, recorded_at=T3)
        with self.assertRaises(ValueError):
            core.repository_library(first, A, T1)

class LifecyclePersistenceTests(unittest.TestCase):
    def test_isolated_publication_preserves_actual_tip_tree_and_prior_records(self):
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
            observed = fixture_refresh(store, expected_head=first, provider_id=42, repository="fixture/consumer",
                       snapshot=snap({"main": main, "work": main, "A.R.C.H": first}), recorded_at=T1,
                       authorization="fixture")["candidate"]
            state = storage.load_tree(store.tree(observed))
            bid = next(v["id"] for p,v in state.items() if p.startswith("branches/") and v["name"] == "work")
            decision = args(state, bid, expected_head=observed, expected_tree=tree,
                            **retirement_args(dependency_review=review(tip=main, tree=tree)))
            before = store.tree(observed)
            with self.assertRaises(ValueError):
                storage._publish_lifecycle_decision_legacy(store, **{**decision, "expected_tree": C})
            # Simulate a competing project-ref advance after preflight, before
            # the atomic canonical metadata update. No stale decision may publish.
            original_transaction = storage._publish_lifecycle_transaction
            competing = store.git("commit-tree", tree, "-p", main, "-m", "competing fixture").decode().strip()
            def advance_then_publish(target_store, expected, candidate, name, tip):
                target_store.git("update-ref", "refs/heads/work", competing, main)
                return original_transaction(target_store, expected, candidate, name, tip)
            storage._publish_lifecycle_transaction = advance_then_publish
            try:
                with self.assertRaises(ValueError):
                    storage._publish_lifecycle_decision_legacy(store, **decision)
                self.assertEqual(store.head(), observed)
                self.assertEqual(store.git("show-ref", "--hash", "refs/heads/work").decode().strip(), competing)
            finally:
                storage._publish_lifecycle_transaction = original_transaction
            # A fresh, independent fixture observation is needed after the race.
            store.git("update-ref", "refs/heads/work", main, competing)
            result = storage._publish_lifecycle_decision_legacy(store, **decision)
            self.assertEqual(result["preserved_tip"], main)
            self.assertEqual(result["preserved_tree"], tree)
            after = store.tree(result["candidate"])
            for p,v in before.items():
                if not p.startswith("views/") and p != "branches/records/" + bid + ".json":
                    self.assertEqual(after[p], v)
            self.assertEqual(store.git("show-ref", "--hash", "refs/heads/main").decode().strip(), main)
            self.assertEqual(store.git("show-ref", "--hash", "refs/heads/work").decode().strip(), main)
            with self.assertRaises(ValueError):
                storage._publish_lifecycle_decision_legacy(store, **decision)
            self.assertEqual(store.head(), result["candidate"])

if __name__ == "__main__":
    unittest.main()
