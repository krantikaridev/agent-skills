"""Hermetic tests for scripts/check.py: temp folders only, no network."""

import importlib.util
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("check", Path(__file__).parent.parent / "scripts" / "check.py")
check = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check)

GOOD = "---\nname: demo\ndescription: Use when a test needs a well-formed skill with a long enough description.\n---\n\nBody.\n"


def tree(files: dict) -> Path:
    root = Path(tempfile.mkdtemp())
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text)
    return root


class CheckTests(unittest.TestCase):
    def test_repository_passes(self):
        self.assertEqual(check.main([]), 0)

    def test_good_skill_passes(self):
        self.assertEqual(check.check_units(tree({"skills/demo/SKILL.md": GOOD})), [])

    def test_name_mismatch_fails(self):
        out = check.check_units(tree({"skills/other/SKILL.md": GOOD}))
        self.assertIn("expected 'other'", out[0])

    def test_missing_reference_fails(self):
        root = tree({"skills/demo/SKILL.md": GOOD + "Run `scripts/missing.py`.\n"})
        self.assertIn("does not exist", check.check_refs(root)[0])

    def test_placeholder_reference_is_ignored(self):
        root = tree({"skills/demo/SKILL.md": GOOD + "See `agents/<role>.md`.\n"})
        self.assertEqual(check.check_refs(root), [])

    def test_leaks_found(self):
        root = tree({"a.md": "mail someone@corp.io\n/Users/alice/x\nlocalhost:8080\nAcmeCo here\n"})
        kinds = [line.rsplit(": ", 1)[1] for line in check.leaks(root, ["AcmeCo"])]
        self.assertEqual(kinds, ["email address", "home path", "local port", "private word"])

    def test_shared_and_placeholder_paths_allowed(self):
        root = tree({"a.md": "/Users/Shared/<channel>/ and /Users/<you>/ and user@example.com\n"})
        self.assertEqual(check.leaks(root, []), [])

    def test_stale_manifest_fails(self):
        root = tree({"skills/demo/SKILL.md": GOOD, "manifest.json": "{}"})
        self.assertIn("out of date", check.check_manifest(root)[0])

    def test_path_mode_blocked_on_missing_folder(self):
        self.assertEqual(check.main(["--path", "/nonexistent-folder-for-test"]), 3)


if __name__ == "__main__":
    unittest.main()
