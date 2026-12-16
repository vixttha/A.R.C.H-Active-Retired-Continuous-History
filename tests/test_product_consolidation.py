import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from historical_replay_coordinator import (  # noqa: E402
    FEATURE_PREFIX,
    HISTORICAL_STAGES,
    IDEA_PATH,
    catalog_path_inventory,
    core,
    fixture_refs_digest,
    validate_replay_receipt,
    verify_master_idea_record,
    verify_predecessor_package,
)


class ProductConsolidationTests(unittest.TestCase):
    def test_historical_stage_plan_is_exact_and_linear(self):
        versions = [stage[0] for stage in HISTORICAL_STAGES]
        sources = [stage[1] for stage in HISTORICAL_STAGES]
        self.assertEqual(versions, [f"v0.0.1.{n}" for n in range(2, 8)])
        self.assertTrue(all(len(stage) == 12 for stage in HISTORICAL_STAGES))
        self.assertEqual(len(sources), len(set(sources)))
        self.assertEqual([stage[8] for stage in HISTORICAL_STAGES], [30, 31, 32, 33, 34, 35])

    def test_catalog_path_inventory_excludes_placeholders_and_preserves_support_paths(self):
        feature_paths = [f"{FEATURE_PREFIX}/.gitkeep"] + [
            f"{FEATURE_PREFIX}/FEAT-{index:06d}.json" for index in range(1, 13)
        ]
        feature_records, feature_support = catalog_path_inventory(feature_paths)
        self.assertEqual(len(feature_records), 12)
        self.assertEqual(feature_support, (f"{FEATURE_PREFIX}/.gitkeep",))

        idea_prefix = IDEA_PATH.rsplit("/", 1)[0]
        idea_records, idea_support = catalog_path_inventory([
            f"{idea_prefix}/.gitkeep", IDEA_PATH
        ])
        self.assertEqual(idea_records, (IDEA_PATH,))
        self.assertEqual(idea_support, (f"{idea_prefix}/.gitkeep",))

        _, changed_support = catalog_path_inventory([
            *feature_paths, f"{FEATURE_PREFIX}/README.md"
        ])
        self.assertNotEqual(feature_support, changed_support)

    def test_fixture_digest_is_independent_of_mapping_order(self):
        first = {"main": "a" * 40, "A.R.C.H": "b" * 40}
        second = {"A.R.C.H": "b" * 40, "main": "a" * 40}
        self.assertEqual(fixture_refs_digest(first), fixture_refs_digest(second))
        second["main"] = "c" * 40
        self.assertNotEqual(fixture_refs_digest(first), fixture_refs_digest(second))

    def test_replay_receipt_accepts_exact_source_and_fixture(self):
        expected = {"version": "v0.0.1.2", "status": "PASS", "exit_status": 0,
                    "source_revision": "a" * 40, "fixture_refs_sha256": "b" * 64}
        self.assertTrue(validate_replay_receipt(dict(expected), expected))

    def test_replay_receipt_rejects_changed_authority_fields(self):
        expected = {"version": "v0.0.1.2", "status": "PASS", "exit_status": 0,
                    "source_revision": "a" * 40, "fixture_refs_sha256": "b" * 64}
        for key, value in (("status", "FAIL"), ("exit_status", 1),
                           ("source_revision", "c" * 40), ("fixture_refs_sha256", "d" * 64)):
            with self.subTest(key=key):
                altered = dict(expected)
                altered[key] = value
                with self.assertRaises(ValueError):
                    validate_replay_receipt(altered, expected)

    def _package_fixture(self):
        package = {path: "pinned content: " + path for path in core.PACKAGE_PATHS}
        package["LICENSE"] = (ROOT / "LICENSE").read_text(encoding="utf-8")
        expected = {path: core.git_blob_sha(content) for path, content in package.items()}
        self.assertEqual(expected["LICENSE"], core.LICENSE_BLOB)
        return package, expected

    def test_predecessor_package_accepts_exact_allowlisted_blobs(self):
        package, expected = self._package_fixture()
        self.assertEqual(verify_predecessor_package(package, expected), expected)

    def test_predecessor_package_rejects_changed_missing_and_extra_files(self):
        package, expected = self._package_fixture()
        changed = dict(package)
        changed["README.md"] += " changed"
        with self.assertRaises(ValueError):
            verify_predecessor_package(changed, expected)
        missing = dict(package)
        missing.pop("README.md")
        with self.assertRaises(ValueError):
            verify_predecessor_package(missing, expected)
        extra = dict(package)
        extra["unlisted.txt"] = "extra"
        with self.assertRaises(ValueError):
            verify_predecessor_package(extra, expected)

    def _idea_records(self):
        frozen = {
            "id": "IDEA-000001", "title": "A.R.C.H", "summary": "Original idea summary",
            "lifecycle_status": "captured", "implementation_status": "not_planned",
            "testing": {"status": "untested"}, "evidence": [], "origin": "owner",
        }
        current = {
            **frozen,
            "summary": "Original idea summary\n\nOwner-approved Option C clarification.",
            "lifecycle_status": "adopted", "implementation_status": "implemented",
            "testing": {"status": "tested", "outcome": "pass"},
            "evidence": [{"reference": "historical evidence"}],
            "decision": {"decided_by": "owner", "reason": "Owner-approved Option C."},
        }
        return frozen, current

    def test_master_idea_identity_and_original_summary_are_preserved(self):
        frozen, current = self._idea_records()
        self.assertTrue(verify_master_idea_record(frozen, current))

    def test_master_idea_rejects_rewritten_identity_or_original_summary(self):
        frozen, current = self._idea_records()
        current["summary"] = "Replacement idea"
        with self.assertRaises(ValueError):
            verify_master_idea_record(frozen, current)
        frozen, current = self._idea_records()
        current["id"] = "IDEA-000099"
        with self.assertRaises(ValueError):
            verify_master_idea_record(frozen, current)


if __name__ == "__main__":
    unittest.main()
