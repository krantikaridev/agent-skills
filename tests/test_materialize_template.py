"""Hermetic tests for materialize-template.sh. Uses this repo's git metadata, writes only under /tmp."""

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "skills" / "agent-ready-repo" / "scripts" / "materialize-template.sh"


def run(args, cwd):
    return subprocess.run(
        ["bash", str(SCRIPT), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )


class MaterializeTemplateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.left = Path(self.tmp.name) / "left"
        self.right = Path(self.tmp.name) / "right"

    def test_two_runs_match_and_check_ignores_only_the_commit_line(self):
        first = run([str(self.left)], Path(self.tmp.name))
        self.assertEqual(first.returncode, 0, first.stderr)
        second = run([str(self.right)], Path(self.tmp.name))
        self.assertEqual(second.returncode, 0, second.stderr)
        diff = subprocess.run(["diff", "-rq", str(self.left), str(self.right)], capture_output=True, text=True, check=False)
        self.assertEqual(diff.returncode, 0, diff.stdout)
        self.assertTrue((self.left / ".gitignore").is_file())
        self.assertTrue((self.left / ".github" / "workflows" / "ci.yml").is_file())
        self.assertTrue(os.access(self.left / "scripts" / "bootstrap-tracker.sh", os.X_OK))
        self.assertTrue(os.access(self.left / "scripts" / "generate-codemap.sh", os.X_OK))
        source = (self.left / "TEMPLATE-SOURCE.md").read_text()
        self.assertIn("Source repo:", source)
        self.assertIn("Source path: skills/agent-ready-repo/templates", source)
        self.assertIn("Source commit:", source)
        codemap = (self.left / "docs" / "CODEMAP.md").read_text()
        self.assertNotIn("stub:", codemap)
        self.assertIn("Prepare the local parts of a new project", codemap)
        self.assertIn("Create labels, milestones", (self.left / "scripts" / "bootstrap-tracker.sh").read_text())
        again = run([str(self.left)], Path(self.tmp.name))
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertEqual((self.left / "TEMPLATE-SOURCE.md").read_text(), source)

        checked = run(["--check", str(self.left)], Path(self.tmp.name))
        self.assertEqual(checked.returncode, 0, checked.stderr)
        lines = []
        for line in source.splitlines(True):
            if line.startswith("Source commit:"):
                lines.append("Source commit: 0000000000000000000000000000000000000000\n")
            else:
                lines.append(line)
        (self.left / "TEMPLATE-SOURCE.md").write_text("".join(lines))
        ignored = run(["--check", str(self.left)], Path(self.tmp.name))
        self.assertEqual(ignored.returncode, 0, ignored.stderr)

        readme = self.left / "README.md"
        readme.write_text(readme.read_text() + "\nExtra.\n")
        drifted = run(["--check", str(self.left)], Path(self.tmp.name))
        self.assertNotEqual(drifted.returncode, 0)

    def test_source_sha_is_recorded_and_a_lost_exec_bit_fails_check(self):
        sha = "0123456789abcdef0123456789abcdef01234567"
        written = run(["--source-sha", sha, str(self.left)], Path(self.tmp.name))
        self.assertEqual(written.returncode, 0, written.stderr)
        self.assertIn(f"Source commit: {sha}\n", (self.left / "TEMPLATE-SOURCE.md").read_text())
        bad = run(["--source-sha", "abc", str(self.right)], Path(self.tmp.name))
        self.assertEqual(bad.returncode, 2)
        empty = run(["--source-sha", "", str(self.right)], Path(self.tmp.name))
        self.assertEqual(empty.returncode, 2, empty.stderr)
        self.assertFalse((self.right / "TEMPLATE-SOURCE.md").exists())
        script = self.left / "scripts" / "protect-main.sh"
        script.chmod(script.stat().st_mode & ~0o111)
        drifted = run(["--check", str(self.left)], Path(self.tmp.name))
        self.assertNotEqual(drifted.returncode, 0)
        self.assertIn("mode differs", drifted.stderr)

    def test_sync_replaces_extra_files_and_keeps_git(self):
        out = Path(self.tmp.name) / "existing"
        out.mkdir()
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=out, check=True)
        (out / "junk.txt").write_text("remove me\n")
        result = run([str(out)], Path(self.tmp.name))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((out / "junk.txt").exists())
        self.assertTrue((out / ".git").is_dir())
        self.assertTrue((out / "TEMPLATE-SOURCE.md").is_file())

    def test_usage(self):
        missing = run([], Path(self.tmp.name))
        self.assertEqual(missing.returncode, 2)
        help_run = run(["--help"], Path(self.tmp.name))
        self.assertEqual(help_run.returncode, 0)
        self.assertIn("--check", help_run.stdout)


class ClientTermsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name) / "repo"
        self.repo.mkdir()
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=self.repo, check=True)
        github = self.repo / ".github"
        github.mkdir()
        template = (
            Path(__file__).resolve().parent.parent
            / "skills"
            / "agent-ready-repo"
            / "templates"
            / ".github"
            / "client-terms.txt"
        )
        (github / "client-terms.txt").write_text(template.read_text())
        (self.repo / "README.md").write_text("A project with no listed names.\n")
        subprocess.run(["git", "add", "-A"], cwd=self.repo, check=True)
        self.script = (
            Path(__file__).resolve().parent.parent
            / "skills"
            / "agent-ready-repo"
            / "templates"
            / "scripts"
            / "check-client-terms.sh"
        )

    def check(self):
        return subprocess.run(["bash", str(self.script)], cwd=self.repo, capture_output=True, text=True, check=False)

    def test_placeholders_pass_and_a_planted_term_fails(self):
        clean = self.check()
        self.assertEqual(clean.returncode, 0, clean.stderr)
        self.assertIn("no client terms configured", clean.stdout)
        terms = self.repo / ".github" / "client-terms.txt"
        terms.write_text(terms.read_text() + "ZZZ-planted-term\n")
        subprocess.run(["git", "add", "-A"], cwd=self.repo, check=True)
        only_in_list = self.check()
        self.assertEqual(only_in_list.returncode, 0, only_in_list.stderr)
        (self.repo / "README.md").write_text("See ZZZ-planted-term in the notes.\n")
        subprocess.run(["git", "add", "-A"], cwd=self.repo, check=True)
        planted = self.check()
        self.assertNotEqual(planted.returncode, 0)
        self.assertIn("ZZZ-planted-term", planted.stderr)
        terms = self.repo / ".github" / "client-terms.txt"
        terms.write_text("ForbiddenWord\n")
        (self.repo / "README.md").write_text("see forbiddenword here\n")
        subprocess.run(["git", "add", "-A"], cwd=self.repo, check=True)
        folded = self.check()
        self.assertNotEqual(folded.returncode, 0)
        self.assertIn("ForbiddenWord", folded.stderr)


class ProtectMainTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        stub_dir = Path(self.tmp.name)
        stub = stub_dir / "gh"
        self.log = stub_dir / "gh.log"
        stub.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, sys\n"
            "argv = sys.argv[1:]\n"
            "with open(os.environ['GH_STUB_LOG'], 'a', encoding='utf-8') as fh:\n"
            "    fh.write(json.dumps(argv) + '\\n')\n"
            "if '--method' in argv:\n"
            "    sys.stderr.write('stub: unexpected write\\n')\n"
            "    raise SystemExit(99)\n"
            "raise SystemExit(0)\n"
        )
        stub.chmod(0o755)
        self.env = os.environ.copy()
        self.env["PATH"] = str(stub_dir) + os.pathsep + self.env.get("PATH", "")
        self.env["GH_STUB_LOG"] = str(self.log)
        self.script = (
            Path(__file__).resolve().parent.parent
            / "skills"
            / "agent-ready-repo"
            / "templates"
            / "scripts"
            / "protect-main.sh"
        )

    def run_script(self, *args):
        return subprocess.run(
            ["bash", str(self.script), *args],
            capture_output=True,
            text=True,
            env=self.env,
            check=False,
        )

    def body(self, stdout):
        marker = "body: "
        return json.loads(stdout[stdout.index(marker) + len(marker):])

    def expected_body(self, reviews, linear_history=False):
        return {
            "required_status_checks": {"strict": False, "contexts": ["ci"]},
            "enforce_admins": True,
            "required_pull_request_reviews": {"required_approving_review_count": reviews},
            "restrictions": None,
            "required_linear_history": linear_history,
            "allow_force_pushes": False,
            "allow_deletions": False,
        }

    def test_dry_run_prints_protection_and_does_not_call_gh(self):
        result = self.run_script("--repo", "owner/name")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.startswith("mode: dry-run\n"))
        self.assertIn("repos/owner/name/branches/main/protection", result.stdout)
        self.assertEqual(self.body(result.stdout), self.expected_body(0))
        self.assertFalse(self.log.exists())
        linear = self.run_script("--repo", "owner/name", "--linear-history")
        self.assertEqual(linear.returncode, 0, linear.stderr)
        self.assertEqual(self.body(linear.stdout), self.expected_body(0, linear_history=True))
        one = self.run_script("--reviews", "1", "--repo", "owner/name")
        self.assertEqual(one.returncode, 0, one.stderr)
        self.assertEqual(self.body(one.stdout), self.expected_body(1))
        six = self.run_script("--reviews", "6", "--repo", "owner/name")
        self.assertEqual(six.returncode, 0, six.stderr)
        self.assertEqual(self.body(six.stdout), self.expected_body(6))
        self.assertFalse(self.log.exists())
        for bad in ("../x", "./x", ".hidden/name", "name/.hidden", "owner/name/extra"):
            rejected = self.run_script("--repo", bad)
            self.assertEqual(rejected.returncode, 2, bad)
        for bad_n in ("-1", "01", "07", "1.5", "nope", "7", "", "18446744073709551616", "18446744073709551622"):
            rejected = self.run_script("--repo", "owner/name", "--reviews", bad_n)
            self.assertEqual(rejected.returncode, 2, bad_n or "empty")

    def test_apply_calls_gh(self):
        result = self.run_script("--apply", "--repo", "owner/name")
        self.assertNotEqual(result.returncode, 0)
        logged = self.log.read_text()
        self.assertIn("PUT", logged)
        self.assertIn("repos/owner/name/branches/main/protection", logged)


if __name__ == "__main__":
    unittest.main()
