import hashlib
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

class FoundationTests(unittest.TestCase):
    def test_license_is_exact(self):
        data = (ROOT / "LICENSE").read_bytes()
        blob = b"blob " + str(len(data)).encode("ascii") + b"\0" + data
        self.assertEqual(hashlib.sha1(blob).hexdigest(), "90abd0e6c64a135f42451762337a397bf27f4862")

    def test_version_and_readme(self):
        self.assertEqual((ROOT / "VERSION").read_text().strip(), "v0.0.1")
        readme = (ROOT / "README.md").read_text()
        self.assertIn("[PolyForm Strict 1.0.0](LICENSE)", readme)
        self.assertIn("no product release is claimed", readme)
        self.assertNotIn("genuine schedule witness remains deferred", readme)
        self.assertIn("Former scheduled witness is owner-superseded, not passed", readme)
        self.assertIn("no recurring workflow is part of this candidate", readme)
        self.assertFalse((ROOT / ".github/workflows/arch-observation.yml").exists())
        self.assertIn("General-purpose live installation and supported distribution remain gated", readme)

    def test_pinned_baselines(self):
        plan = (ROOT / "DEVELOPMENT.md").read_text()
        for sha in (
            "eb954e2879a525a0e94e3cdb99bdded6b3832aba",
            "c6f57e665445f9324ffa031ac5faef495fd64816",
            "6a8be841910a2b957907dd969f6ff5c6420dafd1",
        ):
            self.assertIn(sha, plan)

if __name__ == "__main__":
    unittest.main()
