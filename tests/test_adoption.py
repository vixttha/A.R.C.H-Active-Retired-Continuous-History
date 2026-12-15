"""Ordinary Git installation/upgrade/recovery regressions. No live provider."""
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


A = "a" * 40
T0,T1,T2,T3,T4,T5 = [f"2026-12-08T00:0{i}:00Z" for i in range(6)]

def snapshot(refs, coverage="complete"):
    return {"refs": refs, "pages": 1, "coverage": coverage, "limitations": [] if coverage == "complete" else ["partial"]}

def attest(request):
    return {"request": request, "allowed": True, "reference": "synthetic adoption approval"}

def package_current():
    return {p: (ROOT / ("LICENSE" if p == "LICENSE" else "distribution/" + p)).read_text(encoding="utf-8") for p in core.PACKAGE_PATHS}

def package_previous(revision=storage.PREDECESSOR, pins=storage.PREDECESSOR_BLOBS):
    result = {}
    for p in core.PACKAGE_PATHS:
        source = "LICENSE" if p == "LICENSE" else "distribution/" + p
        result[p] = subprocess.check_output(["git", "show", revision + ":" + source], cwd=ROOT).decode("utf-8")
    assert {p: core.git_blob_sha(v) for p,v in result.items()} == pins
    return result

class AdoptionTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        subprocess.run(["git", "init", "--bare", "--initial-branch=main", self.directory.name], check=True, capture_output=True)
        self.store = storage.BareGitStore(self.directory.name)
        tree = self.store.git("mktree", data=b"").decode().strip()
        seed = self.store.git("commit-tree", tree, "-m", "fixture seed").decode().strip()
        self.main = self.store.create({"app.py": "print('fixture')\n", ".github/workflows/host.yml": "fixture\n"}, seed)
        self.store.git("update-ref", "refs/heads/main", self.main)
        self.store.git("update-ref", "refs/heads/work", self.main)
        self.before = storage.inventory_heads(self.store)
        self.package = package_current()
        self.blobs = {p: core.git_blob_sha(v) for p,v in self.package.items()}
        self.source = os.environ.get("GITHUB_SHA", A)

    def common(self, **kw):
        return {"provider_id": 42, "repository": "fixture/consumer", "package": self.package,
                "blobs": self.blobs, "actor": "fixture owner", "authorization": "fixture approval",
                "rights_reference": "synthetic reuse permission", "recorded_at": T0, "verifier": attest,
                "expected_inventory": storage.inventory_heads(self.store), **kw}

    def install(self, **kw):
        return storage.install_consumer(self.store, **(self.common(expected_default_head=self.main, source_revision=self.source) | kw))

    def refresh(self, head, when=T1):
        return fixture_refresh(self.store, expected_head=head, provider_id=42, repository="fixture/consumer",
                    snapshot=snapshot(storage.inventory_heads(self.store)["refs"]), recorded_at=when,
                    authorization="synthetic observation approval")["candidate"]

    def verify(self, head, when=T2, **kw):
        req = {"provider_id":42, "repository":"fixture/consumer", "expected_head":head,
               "expected_inventory":storage.inventory_heads(self.store), "source_revision":self.source,
               "package":self.package, "blobs":self.blobs, "as_of":when}
        return storage.verify_consumer(self.store, **(req | kw))

    def preserved(self):
        self.assertEqual({n:v for n,v in storage.inventory_heads(self.store)["refs"].items() if n != "A.R.C.H"}, self.before["refs"])
        self.assertEqual(self.store.tree(self.main)["app.py"], "print('fixture')\n")
        self.assertEqual(self.store.default_ref(), "refs/heads/main")

    def test_fresh_install_and_manual_refresh(self):
        result = self.install()
        self.assertEqual(result["status"], "bootstrap_verified")
        self.assertTrue(result["observation_required"])
        files = self.store.tree(result["candidate"])
        self.assertEqual(set(files), core.PACKAGE_PATHS | storage.VIEW_PATHS | {"manifest.json", "repository/repository.json", "config/policy.json"})
        self.assertNotIn("app.py", files)
        manifest = json.loads(files["manifest.json"])
        self.assertEqual(manifest["source_revision"], self.source)
        self.assertEqual(json.loads(files["views/branch-index.json"])["coverage"], "unavailable")
        self.assertEqual(self.verify(result["candidate"], T0)["status"], "verified")
        self.assertTrue(self.verify(result["candidate"], T0)["observation_required"])
        head = self.refresh(result["candidate"])
        self.assertEqual(json.loads(self.store.tree(head)["views/branch-index.json"])["coverage"], "complete")
        verified = self.verify(head)
        self.assertEqual(verified["status"], "verified")
        self.assertFalse(verified["observation_required"])
        self.assertFalse(verified["live_provider_verified"])
        self.preserved()
        with self.assertRaises(ValueError):
            self.install()
        self.assertEqual(self.store.head(), head)

    def test_discovery_distinguishes_absence_permission_and_collision(self):
        def discover(refs, coverage="complete", reader=None):
            return storage.discover_installation(snapshot(refs, coverage), reader, provider_id=42, repository="fixture/consumer")
        self.assertEqual(discover(self.before["refs"])["status"], "not_found")
        self.assertEqual(discover(self.before["refs"], "partial")["status"], "unavailable")
        self.assertEqual(discover({**self.before["refs"], "a.r.c.h": self.main})["status"], "collision")
        head = self.install()["candidate"]
        refs = storage.inventory_heads(self.store)["refs"]
        self.assertEqual(discover(refs)["status"], "unavailable")
        reader = lambda h: json.loads(self.store.tree(h)["manifest.json"])
        found = discover(refs, reader=reader)
        self.assertEqual(found["head"], head)
        self.assertEqual(found["status"], "manifest_found")
        self.assertFalse(found["full_installation_verified"])
        self.assertEqual(discover(refs, reader=lambda h: {**reader(h), "provider_id": 99})["status"], "unresolved")

    def test_denial_drift_and_package_tampering_reject_installation(self):
        for kw in ({"rights_reference": ""}, {"verifier": None},
                   {"verifier": lambda req: {"request": req, "allowed": False, "reference": "denied"}},
                   {"verifier": lambda req: {"request": {**req, "source_revision": "b" * 40}, "allowed": True, "reference": "wrong"}},
                   {"package": {**self.package, "foreign.py": "bad"}},
                   {"blobs": {**self.blobs, "README.md": A}}):
            with self.assertRaises(ValueError):
                self.install(**kw)
            self.assertEqual(storage.inventory_heads(self.store), self.before)
        modified = {**self.package, "README.md": "changed"}
        with self.assertRaises(ValueError):
            self.install(package=modified, blobs={p: core.git_blob_sha(v) for p,v in modified.items()})
        with self.assertRaises(ValueError):
            self.install(expected_inventory={**self.before, "refs": {"main": self.main}})
        self.preserved()

    def test_collision_and_race_no_overwrite(self):
        self.store.git("update-ref", "refs/heads/a.r.c.h/old", self.main)
        with self.assertRaises(ValueError):
            self.install()
        # A separate fixture creates a canonical ref during authority verification.
        self.store.git("update-ref", "-d", "refs/heads/a.r.c.h/old", self.main)
        def racing(request):
            self.store.git("update-ref", storage.REF, self.main, "0" * 40)
            return attest(request)
        with self.assertRaises(ValueError):
            self.install(verifier=racing)
        self.assertEqual(self.store.head(), self.main)
        self.preserved()

    def previous_instance(self, revision=storage.PREDECESSOR, pins=storage.PREDECESSOR_BLOBS):
        old = package_previous(revision,pins)
        staged = core.prepare_installation(42, "fixture/consumer", "main", self.main, revision,
                    snapshot(self.before["refs"]), self.package, self.blobs, T0)
        staged["files"].update(old)
        initial = self.store.create(staged["files"], self.main)
        self.store.git("update-ref", storage.REF, initial, "0" * 40)
        # The record contract and core code are unchanged from predecessor.
        state = {p: json.loads(v) for p,v in staged["files"].items() if p not in core.PACKAGE_PATHS | storage.VIEW_PATHS}
        state = core.prepare_observation(state, snapshot(storage.inventory_heads(self.store)["refs"]), 42, initial, T1)
        bid = next(v["id"] for p,v in state.items() if p.startswith("branches/") and v["name"] == "work")
        state = core.prepare_report(state, provider_id=42, repository="fixture/consumer", expected_head=initial,
                    branch_id=bid, expected_tip=self.main, reporter="fixture reporter", source="fixture",
                    authorization="fixture approval", proposed_field="activity", proposed_value="Paused", reason="fixture",
                    evidence=[{"reference":"fixture", "revision":self.main}], confidence="Medium", limitations=[],
                    recorded_at=T2, verifier=attest)
        # Use the unchanged predecessor core to record real workspace and
        # lifecycle history alongside the report before the package upgrade.
        evidence = {"source":"fixture", "reference":"fixture approval", "revision":self.main,
                    "kind":"owner_declaration", "recorded_at":T2}
        scope = {"base":self.main, "head":self.main, "description":"fixture work",
                 "release_condition":"Unreleased", "integration":"Unknown", "work_condition":"In Progress",
                 "release_evidence":[evidence], "context_evidence":[evidence],
                 "blockers":[], "next_context":None, "relationships":[]}
        state = core.prepare_workspace_decision(state, provider_id=42, repository="fixture/consumer",
                    expected_head=initial, branch_id=bid, expected_tip=self.main, expected_previous=None,
                    membership="Participating", scopes=[scope], actor="fixture owner",
                    authorization="fixture approval", reason="fixture",
                    evidence=[{**evidence,"revision":initial}], recorded_at=T2)
        state = core.prepare_lifecycle_decision(state, provider_id=42, repository="fixture/consumer",
                    expected_head=initial, branch_id=bid, expected_tip=self.main,
                    expected_tree=self.store.git("rev-parse", self.main + "^{tree}").decode().strip(),
                    expected_previous=None, kind="classification", changes={"activity":"Paused"},
                    actor="fixture owner", authorization="fixture approval", reason="fixture",
                    evidence=[evidence], recorded_at=T2)
        files = {**old, **core.prepare_files(state, initial, T2)}
        # Preserve intentionally noncanonical formatting of a historical record.
        receipt = next(p for p in state if p.startswith("observations/"))
        files[receipt] = json.dumps(state[receipt], separators=(",", ":"))
        prior = self.store.create(files, initial)
        self.store.compare_and_swap(initial, prior)
        return prior, old, state

    def test_exact_predecessor_upgrade_preserves_records_and_history(self):
        prior, old, state = self.previous_instance()
        before = self.store.tree(prior)
        result = storage.upgrade_consumer(self.store, **self.common(expected_head=prior, source_revision=self.source,
                    old_package=old, recorded_at=T3))
        self.assertEqual(result["status"], "upgrade_verified")
        after = self.store.tree(result["candidate"])
        for p in state:
            if p not in ("manifest.json", "repository/repository.json"):
                self.assertEqual(after[p], before[p])
            else:
                self.assertEqual(json.loads(after[p]), {**json.loads(before[p]), "source_revision": self.source})
        self.assertEqual(self.store.tree(prior), before)
        self.assertEqual(self.store.git("rev-list", "--parents", "-n", "1", result["candidate"]).decode().split()[1:], [prior])
        self.assertEqual(storage.load_tree(after)["manifest.json"]["id"], state["manifest.json"]["id"])
        self.assertTrue(any(p.startswith("workspace/memberships/") for p in state))
        self.assertTrue(any(p.startswith("workspace/scopes/") for p in state))
        self.assertTrue(any(p.startswith("history/") and v.get("kind") == "classification" for p,v in state.items()))
        self.assertEqual(self.verify(result["candidate"], T3)["status"], "verified")
        self.preserved()

    def test_pending_native_rename_blocks_upgrade_and_view_recovery(self):
        from test_rename_protocol import request, review
        prior,old,state=self.previous_instance(storage.USABILITY_PREDECESSOR,storage.USABILITY_PREDECESSOR_BLOBS)
        bid=next(v["id"] for _,v in core.entries(state,"branches/records/") if v["name"]=="work")
        tree=self.store.git("rev-parse",self.main+"^{tree}").decode().strip()
        # Construct a valid pending predecessor request without running the
        # successor publisher against a different installed runtime.
        req=request(state,bid,expected_head=prior,expected_tip=self.main,expected_tree=tree,
                    review=review(self.main,tree),recorded_at=T3)
        staged=core.prepare_rename_request(state,**req)
        files={**old,**core.prepare_files(staged,prior,T3)}
        original=self.store.tree(prior)
        for p in state:
            if staged[p]==state[p]:
                files[p]=original[p]
        pending=self.store.create(files,prior)
        self.store.compare_and_swap(prior,pending)
        inventory=storage.inventory_heads(self.store)
        with self.assertRaisesRegex(ValueError,"pending native rename before upgrade"):
            storage.upgrade_consumer(self.store,**self.common(expected_head=pending,source_revision=self.source,old_package=old,recorded_at=T4))
        self.assertEqual(self.store.tree(pending),files)
        self.assertEqual(storage.inventory_heads(self.store),inventory)
        # View recovery is a same-runtime operation. Use a separate current
        # fixture installation rather than bypass the installed-source check.
        self.store.git("update-ref","-d",storage.REF,pending)
        h=self.refresh(self.install()["candidate"])
        state=storage.load_tree(self.store.tree(h))
        bid=next(v["id"] for _,v in core.entries(state,"branches/records/") if v["name"]=="work")
        q=storage.publish_rename_record(self.store,**request(state,bid,expected_head=h,expected_tip=self.main,
                expected_tree=tree,review=review(self.main,tree),recorded_at=T3))
        pending=q["candidate"]
        snapshot=self.store.tree(pending)
        inventory=storage.inventory_heads(self.store)
        with self.assertRaisesRegex(ValueError,"pending native rename before view recovery"):
            storage.recover_views(self.store,**self.common(expected_head=pending,recorded_at=T4))
        self.assertEqual(self.store.tree(pending),snapshot)
        self.assertEqual(storage.inventory_heads(self.store),inventory)

    def test_adoption_interruption_diagnostics_are_read_only(self):
        prior,old,state=self.previous_instance(storage.USABILITY_PREDECESSOR,storage.USABILITY_PREDECESSOR_BLOBS)
        expected=storage.inventory_heads(self.store)
        def inspect(h):
            before=storage.inventory_heads(self.store)
            data=storage.inspect_adoption_progress(self.store,provider_id=42,repository="fixture/consumer",
                previous_head=prior,expected_head=h,expected_inventory=expected,source_revision=self.source,
                package=self.package,blobs=self.blobs,as_of=T5)
            self.assertFalse(data["execution_authorized"])
            self.assertFalse(data["closure_verified"])
            self.assertEqual(storage.inventory_heads(self.store),before)
            return data
        self.assertEqual(inspect(prior)["status"],"previous_package")
        h=storage.upgrade_consumer(self.store,**self.common(expected_head=prior,source_revision=self.source,
            old_package=old,recorded_at=T3))["candidate"]
        self.assertEqual(inspect(h)["status"],"package_installed_observation_required")
        h=self.refresh(h,T4)
        self.assertEqual(inspect(h)["status"],"observation_recorded_readback_required")
        changed=self.store.create({"fixture.txt":"changed"},self.main)
        self.store.git("update-ref","refs/heads/work",changed,self.main)
        self.assertEqual(inspect(h)["status"],"unexpected_state")
        self.store.git("update-ref","refs/heads/work",self.main,changed)
        self.preserved()

    def test_actual_installed_predecessor_packages_upgrade(self):
        for revision,pins in ((storage.SELF_09_PREDECESSOR,storage.SELF_09_PREDECESSOR_BLOBS),
                              (storage.LIVE_09_PREDECESSOR,storage.LIVE_09_PREDECESSOR_BLOBS)):
            with self.subTest(revision=revision):
                initial,old,state=self.previous_instance(revision,pins)
                before=self.store.tree(initial)
                result=storage.upgrade_consumer(self.store,**self.common(expected_head=initial,source_revision=self.source,old_package=old,recorded_at=T3))
                self.assertEqual(result["status"],"upgrade_verified")
                self.assertEqual(self.store.tree(initial),before)
                after=self.store.tree(result["candidate"])
                for p in state:
                    if p not in ("manifest.json","repository/repository.json"):
                        self.assertEqual(after[p],before[p])
                self.assertEqual(storage.load_tree(after)["manifest.json"]["id"],state["manifest.json"]["id"])
                self.assertEqual(self.verify(result["candidate"],T3)["status"],"verified")
                self.preserved()
                # Reset fixture only; never a product operation.
                self.store.git("update-ref","-d",storage.REF,result["candidate"])

    def test_checkpoint_upgrade_requires_coordinated_workflow_repin(self):
        prior,old,state=self.previous_instance(storage.CHECKPOINT_10_PREDECESSOR,storage.CHECKPOINT_10_PREDECESSOR_BLOBS)
        original=self.store.tree(prior)
        result=storage.upgrade_consumer(self.store,**self.common(expected_head=prior,source_revision=self.source,old_package=old,recorded_at=T3))
        head=result["candidate"]
        req=dict(expected_head=head,source_revision=self.source,package=self.package,blobs=self.blobs)
        stale=storage.verify_observation_workflow_pin(self.store,**req,workflow_source_revision=storage.CHECKPOINT_10_PREDECESSOR,workflow_blobs=storage.CHECKPOINT_10_PREDECESSOR_BLOBS)
        self.assertEqual(stale["status"],"repin_required")
        aligned=storage.verify_observation_workflow_pin(self.store,**req,workflow_source_revision=self.source,workflow_blobs=self.blobs)
        self.assertEqual(aligned["status"],"matches")
        self.assertFalse(aligned["schedule_authorized"])
        self.assertEqual(self.store.tree(prior),original)
        self.preserved()

    def test_exact_11_upgrade_from_actual_predecessor_runtime(self):
        import importlib.util
        old = package_previous(storage.CHECKPOINT_11_PREDECESSOR,storage.CHECKPOINT_11_PREDECESSOR_BLOBS)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for p,v in old.items():
                path = root/p
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_text(v,encoding="utf-8")
            def load(name,path):
                spec = importlib.util.spec_from_file_location(name,path)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                return module
            old_core = load("arch_11_core",root/"tools/arch_core.py")
            previous = sys.modules["arch_core"]
            try:
                sys.modules["arch_core"] = old_core
                old_storage = load("arch_11_storage",root/"tools/arch_storage.py")
            finally:
                sys.modules["arch_core"] = previous
            old_store = old_storage.BareGitStore(self.directory.name)
            first = old_storage.install_consumer(old_store,**self.common(expected_default_head=self.main,
                      source_revision=storage.CHECKPOINT_11_PREDECESSOR,package=old,blobs=storage.CHECKPOINT_11_PREDECESSOR_BLOBS))["candidate"]
            head = old_storage.refresh_observation(old_store,expected_head=first,provider_id=42,repository="fixture/consumer",
                       snapshot=snapshot(old_storage.inventory_heads(old_store)["refs"]),recorded_at=T1,
                       authorization="fixture",actor="fixture operator",verifier=attest)["candidate"]
            state = old_storage.load_tree(old_store.tree(head))
            bid = next(v["id"] for p,v in state.items() if p.startswith("branches/") and v["name"]=="work")
            ev = {"source":"fixture","reference":"fixture approval","revision":self.main,"kind":"owner_declaration","recorded_at":T1}
            scope = {"base":self.main,"head":self.main,"description":"historical continuation",
                     "release_condition":"Unreleased","integration":"Unknown","work_condition":"Blocked",
                     "release_evidence":[ev],"context_evidence":[ev],"blockers":["fixture blocker"],"next_context":"resume fixture","relationships":[]}
            result = old_storage.publish_receipted_metadata(old_store,operation="workspace_decision",verifier=attest,
                        provider_id=42,repository="fixture/consumer",expected_head=head,branch_id=bid,expected_tip=self.main,
                        expected_previous=None,membership="Participating",scopes=[scope],actor="fixture owner",authorization="fixture",
                        reason="fixture",evidence=[{**ev,"revision":head}],recorded_at=T2)
            self.assertEqual(result["status"],"verified")
            prior = result["candidate"]
            old_files = old_store.tree(prior)
            old_state = old_storage.load_tree(old_files)
            self.assertEqual(json.loads(old_files["views/workspace-index.json"])["view_version"],1)
            self.assertEqual(old_storage.verify_consumer(old_store,provider_id=42,repository="fixture/consumer",expected_head=prior,
                        expected_inventory=old_storage.inventory_heads(old_store),source_revision=storage.CHECKPOINT_11_PREDECESSOR,
                        package=old,blobs=storage.CHECKPOINT_11_PREDECESSOR_BLOBS,as_of=old_core.now())["status"],"verified")
            upgraded = storage.upgrade_consumer(self.store,**self.common(expected_head=prior,source_revision=self.source,old_package=old,recorded_at=core.now()))
            final = upgraded["candidate"]
            after = self.store.tree(final)
            self.assertEqual(self.store.tree(prior),old_files)
            for p in old_state:
                if p not in ("manifest.json","repository/repository.json"):
                    self.assertEqual(after[p],old_files[p])
                else:
                    self.assertEqual(json.loads(after[p]),{**json.loads(old_files[p]),"source_revision":self.source})
            self.assertEqual(json.loads(after["views/workspace-index.json"])["view_version"],2)
            self.assertEqual(self.verify(final,core.now())["status"],"verified")
            self.assertTrue(storage.verify_metadata_receipt(self.store,expected_head=final,request_id=result["request_id"])["historical_commit_tree_verified"])
            self.assertEqual(storage.load_tree(after)["manifest.json"]["id"],old_state["manifest.json"]["id"])
            self.preserved()

    def test_upgrade_rejects_unsupported_or_modified_source_and_drift(self):
        prior, old, state = self.previous_instance()
        for kw in ({"old_package": {**old, "README.md":"modified"}}, {"source_revision": storage.PREDECESSOR},
                   {"expected_head":self.main}, {"provider_id":43}, {"verifier":None}):
            req = self.common(expected_head=prior, source_revision=self.source, old_package=old, recorded_at=T3) | kw
            with self.assertRaises(ValueError):
                storage.upgrade_consumer(self.store, **req)
            self.assertEqual(self.store.head(), prior)
        self.preserved()

    def test_recovery_repairs_views_without_changing_observations(self):
        head = self.refresh(self.install()["candidate"])
        before = self.store.tree(head)
        damaged = dict(before)
        damaged.pop("views/WORKSPACE.md")
        damaged["views/branch-index.json"] = "broken"
        corrupt = self.store.create(damaged, head)
        self.store.compare_and_swap(head, corrupt)
        result = storage.recover_views(self.store, **self.common(expected_head=corrupt, recorded_at=T3))
        after = self.store.tree(result["candidate"])
        self.assertFalse(result["observation_refreshed"])
        self.assertTrue(all(after[p] == v for p,v in damaged.items() if p not in storage.VIEW_PATHS))
        self.assertEqual(json.loads(after["views/branch-index.json"])["last_observed_at"], T1)
        self.assertEqual(self.store.tree(corrupt), damaged)
        self.preserved()

    def test_readback_detects_view_corruption_and_stale_observation(self):
        head = self.refresh(self.install()["candidate"])
        stale = self.verify(head, "2026-12-16T00:00:00Z")
        self.assertEqual(stale["status"], "verified")
        self.assertTrue(stale["observation_required"])
        files = self.store.tree(head)
        # A view copied from a valid parent is not valid at a new generation input.
        child = self.store.create(files, head)
        self.store.compare_and_swap(head, child)
        self.assertEqual(self.verify(child)["status"], "views_require_reconciliation")
        repaired = storage.recover_views(self.store, **self.common(expected_head=child, recorded_at=T3))
        self.assertEqual(self.verify(repaired["candidate"], T3)["status"], "verified")
        self.assertEqual(self.store.head(), repaired["candidate"])

    def test_readback_rejects_modified_package_and_wrong_identity(self):
        head = self.install()["candidate"]
        for kw in ({"source_revision":"b" * 40}, {"provider_id":43}, {"repository":"foreign/repo"}):
            with self.assertRaises(ValueError):
                self.verify(head, **kw)
        files = self.store.tree(head)
        files["README.md"] = "tampered"
        changed = self.store.create(files, head)
        self.store.compare_and_swap(head, changed)
        with self.assertRaises(ValueError):
            self.verify(changed)
        self.assertEqual(self.store.head(), changed)
        self.preserved()

    def test_recovery_blocks_corrupt_canonical_records(self):
        head = self.refresh(self.install()["candidate"])
        files = self.store.tree(head)
        receipt = next(p for p in files if p.startswith("observations/"))
        files[receipt] = "{"
        corrupt = self.store.create(files, head)
        self.store.compare_and_swap(head, corrupt)
        with self.assertRaises(ValueError):
            storage.recover_views(self.store, **self.common(expected_head=corrupt, recorded_at=T3))
        self.assertEqual(self.store.head(), corrupt)
        self.assertEqual(self.store.tree(corrupt)[receipt], "{")
        self.preserved()

if __name__ == "__main__":
    unittest.main()
