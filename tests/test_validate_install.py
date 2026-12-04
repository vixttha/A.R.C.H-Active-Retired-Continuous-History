"""Focused regression tests for the A.R.C.H Instructions HQ installation."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validate_install import INSTRUCTIONS_PATH, validate_instruction_text, validate_source_archive


class InstallationTests(unittest.TestCase):
    def test_all_upstream_files_match_their_pins(self):
        self.assertEqual(validate_source_archive(), 23)

    def test_active_project_instructions_fit_the_chatgpt_limit(self):
        text = INSTRUCTIONS_PATH.read_text(encoding="utf-8")
        self.assertLessEqual(validate_instruction_text(text), 8000)

    def test_over_limit_instructions_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "exceed 8000 characters"):
            validate_instruction_text("x" * 8001)

    def test_missing_arch_pillar_is_rejected(self):
        text = INSTRUCTIONS_PATH.read_text(encoding="utf-8")
        text = text.replace("Repository Branch Library", "Branch Library", 1)
        with self.assertRaisesRegex(ValueError, "Missing required instruction markers"):
            validate_instruction_text(text)


if __name__ == "__main__":
    unittest.main()
