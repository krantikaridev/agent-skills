"""Hermetic tests for the tracker bootstrap: a stub gh on PATH, no network."""

import json
import os
import re
import stat
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "agent-ready-repo" / "templates" / "scripts" / "bootstrap-tracker.sh"
LABELS = ROOT / "skills" / "agent-ready-repo" / "templates" / ".github" / "labels.yml"
TEMPLATES = ROOT / "skills" / "agent-ready-repo" / "templates"

Q1 = "Q1: What is in scope for the first milestone?"
Q2 = "Q2: Who answers the first milestone?"
REPO = "owner/name"
MILESTONES = "M0 Foundation,M1 Next"


def stub_source():
    label_re = repr(r"(?m)^- name: (\S+)\s*$")
    return textwrap.dedent(
        f'''\
        #!/usr/bin/env python3
        import json, os, re, sys
        mode = os.environ.get("GH_STUB_MODE", "empty")
        log = os.environ["GH_STUB_LOG"]
        argv = sys.argv[1:]
        with open(log, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(argv) + "\\n")

        def endpoint():
            for arg in argv:
                if arg.startswith("repos/") or arg.startswith("orgs/"):
                    return arg
            return ""

        def fail(code, message):
            sys.stderr.write(message + "\\n")
            raise SystemExit(code)

        def emit(text):
            if text:
                sys.stdout.write(text if text.endswith("\\n") else text + "\\n")

        if "--method" in argv:
            method = argv[argv.index("--method") + 1]
            if method in {{"POST", "PUT", "PATCH", "DELETE"}} and os.environ.get("GH_STUB_ALLOW_WRITE") != "1":
                fail(99, "stub: unexpected write")

        ep = endpoint()
        if "issue-types" in ep and "--method" not in argv:
            if mode == "org-task-off":
                emit("Task\\tfalse\\t9")
            elif mode == "org-filled":
                names = ["Epic", "Story", "Question", "Research", "Task", "Bug"]
                emit("".join(f"{{name}}\\ttrue\\t{{i}}\\n" for i, name in enumerate(names, 1)))
            raise SystemExit(0)
        if ep.startswith("orgs/") and "--method" not in argv:
            if mode in {{"org", "org-task-off", "org-filled"}}:
                emit("owner")
                raise SystemExit(0)
            fail(1, "Not Found")
        if ep.endswith("/sub_issues") and "--method" not in argv:
            number = ep.split("/")[4] if ep.count("/") >= 5 else ""
            if mode == "filled" and number == "1":
                emit("103\\n104")
            raise SystemExit(0)
        if ep.endswith("/dependencies/blocked_by") and "--method" not in argv:
            number = ep.split("/")[4] if ep.count("/") >= 5 else ""
            if mode == "filled" and number == "1":
                emit("103\\n104")
            raise SystemExit(0)
        if "/labels" in ep and "--method" not in argv:
            if mode == "filled":
                with open(os.environ["GH_STUB_LABELS"], encoding="utf-8") as fh:
                    text = fh.read()
                emit("".join(name + "\\n" for name in re.findall({label_re}, text)))
            raise SystemExit(0)
        if "/milestones" in ep and "--method" not in argv:
            if mode == "filled":
                emit("1\\tM0 Foundation\\n2\\tM1 Next")
            raise SystemExit(0)
        if "/issues" in ep and "--method" not in argv:
            if mode == "filled":
                emit("1\\t101\\tEpic: M0 Foundation\\n2\\t102\\tEpic: M1 Next\\n3\\t103\\t{Q1}\\n4\\t104\\t{Q2}")
            raise SystemExit(0)
        fail(2, "stub: unhandled " + json.dumps(argv))
        '''
    )


def label_names():
    return re.findall(r"(?m)^- name: (\S+)\s*$", LABELS.read_text())


class BootstrapTrackerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        stub = Path(self.tmp.name) / "gh"
        stub.write_text(stub_source())
        stub.chmod(stub.stat().st_mode | stat.S_IEXEC)
        self.log = Path(self.tmp.name) / "gh.log"
        self.env = os.environ.copy()
        self.env["PATH"] = self.tmp.name + os.pathsep + self.env.get("PATH", "")
        self.env["GH_STUB_LOG"] = str(self.log)
        self.env["GH_STUB_LABELS"] = str(LABELS)
        self.env.pop("GH_STUB_ALLOW_WRITE", None)
        for key in ("GH_TOKEN", "GITHUB_TOKEN"):
            self.env.pop(key, None)

    def run_script(self, *args, mode="empty", questions=None):
        self.env["GH_STUB_MODE"] = mode
        cmd = ["bash", str(SCRIPT), "--repo", REPO, "--milestones", MILESTONES, "--maintainer", "maintainer", *args]
        if questions is not None:
            path = Path(self.tmp.name) / "questions.txt"
            path.write_text(questions)
            cmd.extend(["--questions", str(path)])
        return subprocess.run(cmd, capture_output=True, text=True, env=self.env, check=False)

    def writes(self):
        if not self.log.exists():
            return []
        found = []
        for line in self.log.read_text().splitlines():
            argv = json.loads(line)
            if "--method" in argv:
                found.append(argv)
        return found

    def test_templates_mirror_a_repository_root(self):
        expected = [
            "CLAUDE.md",
            "README.md",
            "VISION.md",
            ".gitignore",
            "AGENTS.md",
            "docs/AGENT_HARNESS.md",
            "docs/README.md",
            "docs/ROADMAP.md",
            "docs/GLOSSARY.md",
            "docs/CODEMAP.md",
            "docs/review/README.md",
            ".github/labels.yml",
            ".github/ISSUE_TYPES.md",
            ".github/BRANCH_PROTECTION.md",
            ".github/client-terms.txt",
            ".github/workflows/ci.yml",
            ".github/ISSUE_TEMPLATE/question.md",
            ".github/ISSUE_TEMPLATE/epic.md",
            ".github/ISSUE_TEMPLATE/sub-issue.md",
            "scripts/bootstrap-tracker.sh",
            "scripts/generate-codemap.sh",
            "scripts/protect-main.sh",
            "scripts/check-client-terms.sh",
            "scripts/checks/check.sh",
            "scripts/checks/pre-tool.sh",
            "scripts/checks/protected-paths.txt",
            "scripts/checks/heavy-commands.txt",
            "scripts/checks/window.txt",
            "scripts/checks/no-large-files.sh",
            "scripts/bootstrap-new-project.sh",
            "scripts/drops/write-drop.sh",
            "scripts/drops/gmail-drop.sh",
            "scripts/drops/whatsapp-drop.sh",
            "scripts/drops/drive-drop.sh",
            "config/gmail-drop.conf",
            "config/gmail-account.conf",
            "config/whatsapp-drop/routes.conf",
            "config/profile.conf",
            "config/profile-budget.conf",
            "scripts/checks/mac-shared-software.sh",
            "scripts/checks/profile-budget.sh",
            "config/tester.conf",
            "config/new-repo.conf",
            "docs/DRIVE.md",
            "docs/SKILL-MAP.md",
            "docs/TESTER.md",
            "docs/NEW-PROJECT-CHECKLIST.md",
            "docs/prompts/after-first-ingestion.md",
            ".github/ISSUE_TEMPLATE/retro.md",
        ]
        for rel in expected:
            self.assertTrue((TEMPLATES / rel).is_file(), rel)
        self.assertFalse((TEMPLATES / "AGENT_HARNESS.md").exists())
        self.assertFalse((TEMPLATES / ".github/ISSUE_TEMPLATE/story.md").exists())
        names = label_names()
        self.assertEqual(
            names,
            [
                "type:epic",
                "type:story",
                "type:question",
                "type:research",
                "type:retro",
                "status:proposed",
                "status:blocked",
                "needs:maintainer",
                "needs:product",
                "needs:client",
                "needs:domain",
                "size:S",
                "size:M",
                "size:L",
                "size:XL",
                "decision:provisional",
            ],
        )
        colors = re.findall(r'(?m)^  color: "([0-9a-fA-F]{6})"$', LABELS.read_text())
        descriptions = re.findall(r'(?m)^  description: "(.*)"$', LABELS.read_text())
        self.assertEqual(len(colors), len(names))
        self.assertEqual(len(set(colors)), len(colors))
        self.assertTrue(all(len(item) <= 100 for item in descriptions))

    def test_dry_run_prints_relationship_calls_and_does_not_execute_writes(self):
        questions = f"{Q1} | M0 Foundation\n{Q2} | M0 Foundation\n"
        first = self.run_script(questions=questions)
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertTrue(first.stdout.startswith("mode: dry-run\n"))
        self.assertIn("user-owned repos", first.stderr)
        self.assertEqual(self.writes(), [])
        self.assertEqual(sum(1 for line in first.stdout.splitlines() if "/labels" in line and "POST" in line), 16)
        self.assertIn("name=type:epic", first.stdout)
        self.assertIn("color=5319e7", first.stdout)
        self.assertEqual(first.stdout.count("/sub_issues"), 2)
        self.assertEqual(first.stdout.count("/dependencies/blocked_by"), 2)
        self.assertIn('{"sub_issue_id": "<id:' + Q1 + '>"}', first.stdout)
        self.assertIn('{"issue_id": "<id:' + Q2 + '>"}', first.stdout)
        self.assertIn("Epic:\\ M0\\ Foundation\\>/sub_issues", first.stdout)
        self.assertIn("Epic:\\ M0\\ Foundation\\>/dependencies/blocked_by", first.stdout)
        for line in first.stdout.splitlines():
            if "/sub_issues" in line or "blocked_by" in line:
                self.assertNotIn("M1 Next", line)
        self.assertNotIn("type=Epic", first.stdout)
        self.assertNotIn("type=Question", first.stdout)
        self.assertEqual(first.stdout.count("labels\\[\\]=status:proposed"), 2)
        self.assertEqual(first.stdout.count("assignees\\[\\]=maintainer"), 2)
        self.assertIn("needs:maintainer", first.stdout)
        second = self.run_script(questions=questions)
        self.assertEqual(second.stdout, first.stdout)
        self.assertEqual(second.stderr, first.stderr)

    def test_dry_run_skips_existing_labels_milestones_issues_and_links(self):
        questions = f"{Q1} | M0 Foundation\n{Q2} | M0 Foundation\n"
        result = self.run_script(mode="filled", questions=questions)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.writes(), [])
        self.assertEqual(sum(1 for line in result.stdout.splitlines() if line.startswith("skip: label ")), 16)
        self.assertIn("skip: milestone M0 Foundation", result.stdout)
        self.assertIn("skip: milestone M1 Next", result.stdout)
        self.assertIn("skip: issue Epic: M0 Foundation", result.stdout)
        self.assertIn("skip: issue " + Q1, result.stdout)
        self.assertIn("skip: sub-issue 103 on 1", result.stdout)
        self.assertIn("skip: sub-issue 104 on 1", result.stdout)
        self.assertIn("skip: blocked-by 103 on 1", result.stdout)
        self.assertIn("skip: blocked-by 104 on 1", result.stdout)
        self.assertNotIn("--method", result.stdout)
        post_links = [line for line in result.stdout.splitlines() if "POST" in line and ("sub_issues" in line or "blocked_by" in line)]
        self.assertEqual(post_links, [])

    def test_org_issue_types_are_created_or_enabled_and_set_on_issues(self):
        questions = f"{Q1} | M0 Foundation\n"
        created = self.run_script(mode="org-task-off", questions=questions)
        self.assertEqual(created.returncode, 0, created.stderr)
        self.assertNotIn("user-owned repos", created.stderr)
        self.assertEqual(self.writes(), [])
        posts = [line for line in created.stdout.splitlines() if "POST" in line and "issue-types" in line and "PUT" not in line]
        puts = [line for line in created.stdout.splitlines() if "PUT" in line and "issue-types/9" in line]
        self.assertEqual(len(posts), 5)
        self.assertTrue(all("name=Task" not in line for line in posts))
        self.assertEqual(len(puts), 1)
        self.assertIn("name=Task", puts[0])
        self.assertIn("is_enabled=true", puts[0])
        self.assertIn("name=Epic", created.stdout)
        self.assertIn("color=purple", created.stdout)
        self.assertIn("type=Epic", created.stdout)
        self.assertIn("type=Question", created.stdout)

        self.log.write_text("")
        filled = self.run_script(mode="org-filled", questions=questions)
        self.assertEqual(filled.returncode, 0, filled.stderr)
        for name in ("Epic", "Story", "Question", "Research", "Task", "Bug"):
            self.assertIn(f"skip: issue type {name}", filled.stdout)
        type_writes = [line for line in filled.stdout.splitlines() if "--method" in line and "issue-types" in line]
        self.assertEqual(type_writes, [])

    def test_questions_file_must_name_a_known_milestone(self):
        result = self.run_script(questions="Q1: Why? | M9 Missing\n")
        self.assertEqual(result.returncode, 2)
        self.assertIn("M9 Missing", result.stderr)
        self.assertFalse(self.log.exists())

    def test_without_questions_there_are_no_relationship_calls(self):
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("sub_issues", result.stdout)
        self.assertNotIn("blocked_by", result.stdout)
        self.assertIn("title=Epic:\\ M0\\ Foundation", result.stdout)
        self.assertIn("title=Epic:\\ M1\\ Next", result.stdout)

    def test_help_and_missing_args(self):
        help_run = subprocess.run(["bash", str(SCRIPT), "--help"], capture_output=True, text=True, check=False)
        self.assertEqual(help_run.returncode, 0)
        self.assertIn("--apply", help_run.stdout)
        self.assertIn("--dry-run", help_run.stdout)
        missing = subprocess.run(["bash", str(SCRIPT)], capture_output=True, text=True, check=False)
        self.assertEqual(missing.returncode, 2)


if __name__ == "__main__":
    unittest.main()
