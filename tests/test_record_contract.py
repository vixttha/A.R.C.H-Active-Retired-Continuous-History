"""Ordinary regressions for record contracts and isolated Git persistence."""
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


SHA = "a" * 40
NEXT = "b" * 40
T0 = "2026-12-08T00:00:00+00:00"
T1 = "2026-12-08T00:01:00+00:00"
T2 = "2026-12-08T00:02:00+00:00"
T3 = "2026-12-08T00:03:00+00:00"

def snapshot(refs):
    return {"refs": refs, "pages": 1, "coverage": "complete", "limitations": []}

def package():
    return {p: (ROOT / ("LICENSE" if p == "LICENSE" else "distribution/" + p)).read_text(encoding="utf-8") for p in core.PACKAGE_PATHS}

class RecordContractTests(unittest.TestCase):
    def setUp(self):
        self.initial = core.initial_state(42, "fixture/consumer", "main", SHA, T0)
        self.first = core.prepare_observation(self.initial, snapshot({"A.R.C.H": SHA, "main": SHA}), 42, SHA, T1)
        self.second = core.prepare_observation(self.first, snapshot({"A.R.C.H": NEXT, "main": NEXT}), 42, NEXT, T2)

    def test_schema_contracts_and_reserved_records(self):
        self.assertEqual(len(core.schema_documents()), 9)
        for text in core.schema_documents().values():
            self.assertEqual(json.loads(text)["$schema"], "https://json-schema.org/draft/2020-12/schema")
        for path in ("reports/proposals/example.json", "operations/requests/example.json", "operations/receipts/example.json"):
            with self.assertRaises(ValueError):
                core.validate({**self.first, path: {}})

    def test_draft_contracts_do_not_enable_runtime(self):
        m = self.initial["manifest.json"]
        bid = next(v["id"] for p,v in self.first.items() if p.startswith("branches/"))
        record = {"schema_version": 1, "repository_id": m["id"], "branch_id": bid,
                  "id": "report_" + "a" * 32, "reporter": "fixture", "source": "fixture",
                  "submitted_at": T1, "authority": "Reporter", "proposed_field": "activity",
                  "proposed_value": "Paused", "evidence": [], "confidence": "Unknown",
                  "limitations": [], "review_status": "pending", "acceptance_actor": None,
                  "accepted_at": None, "authorization": None}
        rule = json.loads(core.schema_documents()["schemas/v1/report.schema.json"])
        core.check_schema(record, rule)
        with self.assertRaises(ValueError):
            core.validate({**self.first, "reports/proposals/" + record["id"] + ".json": record})
        operation = {"schema_version": 1, "repository_id": m["id"], "branch_id": bid,
                     "id": "op_" + "b" * 32, "name": "work", "expected_tip": SHA,
                     "expected_tree": NEXT, "kind": "rename", "destination": "old/work",
                     "dependency_review": [], "coverage": "partial", "preservation_plan": "fixture",
                     "expected_side_effects": [], "authorization": None, "recorded_at": T1,
                     "record_type": "request", "preflight": "blocked"}
        rule = json.loads(core.schema_documents()["schemas/v1/operation.schema.json"])
        core.check_schema(operation, rule)
        with self.assertRaises(ValueError):
            core.validate({**self.first, "operations/requests/" + operation["id"] + ".json": operation})
        operation["kind"] = "delete"
        with self.assertRaises(ValueError):
            core.check_schema(operation, rule)

    def test_fractional_second_real_timestamps(self):
        timestamp = "2026-12-08T20:49:40.123456+00:00"
        initial = core.initial_state(42, "fixture/consumer", "main", SHA, timestamp)
        core.validate(initial)
        current = core.now()
        state = core.initial_state(42, "fixture/consumer", "main", SHA, current)
        core.validate(state)
        for invalid in ("2026-12-08T20:49:40x123Z", "2026-12-08T20:49:40.123"):
            with self.assertRaises(ValueError):
                core.initial_state(42, "fixture/consumer", "main", SHA, invalid)

    def test_strict_types_and_unknown_fields(self):
        for field, value in (("provider_id", True), ("schema_version", True), ("installed_at", "2026-12-08")):
            data = copy.deepcopy(self.initial)
            data["manifest.json"][field] = value
            data["repository/repository.json"][field] = value
            with self.assertRaises(ValueError):
                core.validate(data)
        for path, field, value in [(next(p for p in self.first if p.startswith("branches/")), "disposition", "Invented"),
                                   (next(p for p in self.first if p.startswith("branches/")), "unexpected", True)]:
            data = copy.deepcopy(self.first)
            data[path][field] = value
            with self.assertRaises(ValueError):
                core.validate(data)

    def test_corrupt_history_rejected(self):
        event = next(p for p, v in self.second.items() if p.startswith("history/") and v["kind"] == "tip_changed")
        for mutation in ("remove", "change_before", "change_after"):
            data = copy.deepcopy(self.second)
            if mutation == "remove":
                del data[event]
            else:
                data[event]["before" if mutation == "change_before" else "after"]["tip"] = "c" * 40
            with self.assertRaises(ValueError):
                core.validate(data)
        data = copy.deepcopy(self.second)
        record = next(v for p, v in data.items() if p.startswith("branches/"))
        record["first_seen"] = T2
        with self.assertRaises(ValueError):
            core.validate(data)

    def test_invalid_json_and_foreign_tree_rejected(self):
        for value in ('{"x":1,"x":2}', '{"x":NaN}', '{"x":1e999}'):
            with self.assertRaises(ValueError):
                core.strict_json(value)
        files = {**package(), **core.prepare_files(self.first, SHA, T1)}
        self.assertEqual(storage.load_tree(files), self.first)
        with self.assertRaises(ValueError):
            storage.load_tree({**files, "foreign/source.py": "foreign"})
        bad = dict(files)
        bad["tools/arch_core.py"] += "\n# changed"
        with self.assertRaises(ValueError):
            storage.load_tree(bad)

    def test_installation_rejects_modified_schema_even_with_new_digest(self):
        files = package()
        path = next(iter(core.SCHEMA_PATHS))
        files[path] += "\n"
        hashes = {p: core.git_blob_sha(v) for p, v in files.items()}
        with self.assertRaises(ValueError):
            core.prepare_installation(42, "fixture/consumer", "main", SHA, NEXT, snapshot({"main": SHA}), files, hashes, T0)

    def test_wrong_repo_and_time_rejected(self):
        with self.assertRaises(ValueError):
            core.prepare_observation(self.initial, snapshot({"A.R.C.H": SHA}), 42.0, SHA, T1)
        with self.assertRaises(ValueError):
            core.prepare_observation(self.initial, snapshot({"A.R.C.H": SHA}), 42, SHA, "2026-12-07T00:00:00Z")

class PersistenceTests(unittest.TestCase):
    def test_atomic_publish_and_race(self):
        with tempfile.TemporaryDirectory() as directory:
            subprocess.run(["git", "init", "--bare", "--initial-branch=main", directory], check=True, capture_output=True)
            store = storage.BareGitStore(directory)
            tree = store.git("mktree", data=b"").decode().strip()
            main = store.git("commit-tree", tree, "-m", "fixture").decode().strip()
            store.git("update-ref", "refs/heads/main", main)
            store.git("update-ref", "refs/heads/work", main)
            files = package()
            staged = core.prepare_installation(42, "fixture/consumer", "main", main, os.environ.get("GITHUB_SHA", SHA),
                       snapshot({"main": main, "work": main}), files, {p: core.git_blob_sha(v) for p,v in files.items()}, T0)
            first = store.create(staged["files"], main)
            store.git("update-ref", storage.REF, first, "0" * 40)
            def refresh(head, when, **override):
                args = dict(expected_head=head, provider_id=42, repository="fixture/consumer",
                            snapshot=snapshot({"main": main, "work": main, "A.R.C.H": head}),
                            recorded_at=when, authorization="synthetic fixture approval")
                args.update(override)
                return fixture_refresh(store, **args)
            for override in ({"authorization": ""}, {"provider_id": 43}, {"repository": "other/repo"}):
                with self.assertRaises(ValueError):
                    refresh(first, T1, **override)
                self.assertEqual(store.head(), first)
            store.git("symbolic-ref", "HEAD", "refs/heads/work")
            with self.assertRaises(ValueError):
                refresh(first, T1)
            store.git("symbolic-ref", "HEAD", "refs/heads/main")
            result = refresh(first, T1)
            second = result["candidate"]
            self.assertEqual(store.head(), second)
            before = storage.load_tree(store.tree(second))
            # Noncanonical whitespace in an immutable receipt must not be rewritten.
            original_files = store.tree(second)
            receipt = next(p for p in original_files if p.startswith("observations/"))
            original_files[receipt] = json.dumps(json.loads(original_files[receipt]), separators=(",", ":"))
            formatted = store.create(original_files, second)
            store.compare_and_swap(second, formatted)
            second = formatted
            self.assertEqual(len(core.entries(before, "history/events/")), 3)
            with self.assertRaises(ValueError):
                refresh(first, T2)
            # Simulate another writer advancing the canonical ref during publication.
            orig = storage._adoption_transaction
            def race(target, inventory, candidate, expected, **kw):
                other = target.create(target.tree(expected), expected)
                target.compare_and_swap(expected, other)
                orig(target,inventory,candidate,expected,**kw)
            storage._adoption_transaction = race
            with self.assertRaises(ValueError):
                refresh(second, T2)
            third = store.head()
            self.assertNotEqual(third, second)
            self.assertEqual(store.tree(third), store.tree(second))
            storage._adoption_transaction = orig
            final = refresh(third, T3)["candidate"]
            self.assertEqual(store.tree(final)[receipt], original_files[receipt])
            after = storage.load_tree(store.tree(final))
            for path, record in before.items():
                if not path.startswith("branches/records/"):
                    self.assertEqual(after[path], record)
            self.assertEqual(store.git("show-ref", "--hash", "refs/heads/main").decode().strip(), main)
            self.assertEqual(store.git("show-ref", "--hash", "refs/heads/work").decode().strip(), main)
            self.assertEqual(store.head(), final)
            store.git("symbolic-ref", storage.REF, "refs/heads/main")
            with self.assertRaises(ValueError):
                refresh(main, T3)
            self.assertEqual(store.git("show-ref", "--hash", "refs/heads/main").decode().strip(), main)

class ResourceBoundsTests(unittest.TestCase):
    def test_timeout_and_tree_bounds_do_not_advance_refs(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as directory:
            subprocess.run(["git","init","--bare","--initial-branch=main",directory],check=True,capture_output=True)
            store=storage.BareGitStore(directory)
            tree=store.git("mktree",data=b"").decode().strip()
            tip=store.git("commit-tree",tree,"-m","fixture").decode().strip()
            store.git("update-ref","refs/heads/main",tip)
            store.git("update-ref",storage.REF,tip)
            with patch.object(subprocess,"run",side_effect=subprocess.TimeoutExpired("git",1)):
                with self.assertRaisesRegex(ValueError,"timed out"):
                    store.git("status")
            self.assertEqual(store.head(),tip)
            candidate=store.create({"a":"x"*128,"b":"unicode \u03bb\n","c":""},tip)
            self.assertEqual(store.tree(candidate),{"a":"x"*128,"b":"unicode \u03bb\n","c":""})
            store.max_tree_bytes=64
            with self.assertRaisesRegex(ValueError,"resource bound"):
                store.tree(candidate)
            with self.assertRaisesRegex(ValueError,"resource bound"):
                store.create({"a":"x"*128},tip)
            self.assertEqual(store.head(),tip)


if __name__ == "__main__":
    unittest.main()
