"""Verify prd-to-design standalone repository integrity."""
from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPECTED_SKILLS = ("prd-to-design", "design-doc-impl", "design-doc-spec", "grilling", "codebase-design")


class TestRepoIntegrity(unittest.TestCase):
    def test_all_5_skills_present_with_frontmatter(self) -> None:
        for sk in EXPECTED_SKILLS:
            md = ROOT / "skills" / sk / "SKILL.md"
            self.assertTrue(md.is_file(), f"Missing {md}")
            head = md.read_text(encoding="utf-8")[:300]
            self.assertTrue(head.startswith("---"), f"Missing YAML frontmatter in {sk}")
            self.assertIn(f"name: {sk}", head)

    def test_required_references_exist(self) -> None:
        for rel in (
            "skills/design-doc-impl/references/impl-outline.md",
            "skills/design-doc-impl/references/high-risk-checks.md",
            "skills/design-doc-spec/references/spec-outline.md",
            "skills/codebase-design/DEEPENING.md",
            "skills/codebase-design/DESIGN-IT-TWICE.md",
        ):
            self.assertTrue((ROOT / rel).is_file(), f"Missing reference {rel}")


if __name__ == "__main__":
    unittest.main()
