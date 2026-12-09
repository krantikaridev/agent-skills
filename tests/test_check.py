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

    def test_builtin_person_and_account_names_fail(self):
        root = tree({"skills/mac/SKILL.md": "Madan uses the account mmmiitr.\n"})
        found = check.leaks(root, [])
        self.assertEqual(len(found), 2)
        self.assertTrue(all(line.endswith("private word") for line in found))

    def test_version_pin_is_not_an_email(self):
        root = tree({"a.md": "npx -y pkg@1.2.3\n"})
        self.assertEqual(check.leaks(root, []), [])

    def test_protection_doc_must_name_who_approves(self):
        root = tree({
            "skills/agent-ready-repo/templates/.github/BRANCH_PROTECTION.md": "# Branch protection\n--reviews 0\n`ci`\nforce-push\ndeletion\nadministrators\n",
            "skills/agent-ready-repo/templates/scripts/protect-main.sh": "\n".join([
                "REVIEWS=0",
                '"enforce_admins": true',
                '"allow_force_pushes": false',
                '"allow_deletions": false',
                '"contexts": ["ci"]',
                '"required_approving_review_count": ${REVIEWS}',
                "",
            ]),
        })
        self.assertTrue(any("Who approves" in line for line in check.check_protection(root)))

    def test_stale_manifest_fails(self):
        root = tree({"skills/demo/SKILL.md": GOOD, "manifest.json": "{}"})
        self.assertIn("out of date", check.check_manifest(root)[0])

    def test_path_mode_blocked_on_missing_folder(self):
        self.assertEqual(check.main(["--path", "/nonexistent-folder-for-test"]), 3)

    def test_shell_and_gitignore_are_tracked_text(self):
        root = tree({
            "scripts/demo.sh": "echo ok\n",
            ".gitignore": "input/\n",
            "skills/demo/SKILL.md": GOOD,
        })
        paths = [str(p.relative_to(root)) for p in check.text_files(root)]
        self.assertIn("scripts/demo.sh", paths)
        self.assertIn(".gitignore", paths)

    def test_template_script_ref_resolves(self):
        root = tree({
            "skills/demo/SKILL.md": GOOD + "Run `scripts/bootstrap-tracker.sh`.\n",
            "skills/demo/templates/scripts/bootstrap-tracker.sh": "#!/bin/sh\n",
        })
        self.assertEqual(check.check_refs(root), [])

    def test_missing_template_script_ref_fails(self):
        root = tree({"skills/demo/SKILL.md": GOOD + "Run `scripts/missing.sh`.\n"})
        self.assertIn("does not exist", check.check_refs(root)[0])


if __name__ == "__main__":
    unittest.main()
