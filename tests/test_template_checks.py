"""Hermetic tests for the template hook and check stubs. Writes only under a temp git repo."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

CHECKS = (
    Path(__file__).resolve().parent.parent
    / "skills"
    / "agent-ready-repo"
    / "templates"
    / "scripts"
    / "checks"
)


def run(cmd, cwd, stdin=""):
    return subprocess.run(
        cmd,
        cwd=cwd,
        input=stdin,
        capture_output=True,
        text=True,
        check=False,
    )


class TemplateCheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name) / "repo"
        dest = self.repo / "scripts" / "checks"
        dest.mkdir(parents=True)
        shutil.copytree(CHECKS, dest, dirs_exist_ok=True)
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=self.repo, check=True)
        self.pre = dest / "pre-tool.sh"
        self.check = dest / "check.sh"

    def pre_tool(self, event):
        return run(["bash", str(self.pre)], self.repo, stdin=event)

    def test_protected_path_blocks_and_a_normal_path_does_not(self):
        allowed = self.pre_tool('{"tool_input":{"path":"README.md"}}')
        self.assertEqual(allowed.returncode, 0, allowed.stderr)
        placeholder = self.pre_tool('{"tool_input":{"path":"<held-out-folder>/secret"}}')
        self.assertEqual(placeholder.returncode, 0, placeholder.stderr)
        blocked = self.pre_tool('{"tool_input":{"path":".env"}}')
        self.assertEqual(blocked.returncode, 2, blocked.stderr)
        self.assertIn("protected path", blocked.stderr)

    def test_heavy_command_follows_the_window(self):
        untouched = self.pre_tool('{"tool_input":{"command":"podman run"}}')
        self.assertEqual(untouched.returncode, 0, untouched.stderr)
        heavy = self.repo / "scripts" / "checks" / "heavy-commands.txt"
        heavy.write_text(heavy.read_text() + "podman\n")
        closed = self.pre_tool('{"tool_input":{"command":"podman run"}}')
        self.assertEqual(closed.returncode, 2, closed.stderr)
        self.assertIn("booked window", closed.stderr)
        window = self.repo / "scripts" / "checks" / "window.txt"
        window.write_text("# booked\nopen until 2999-01-01T00:00Z\n")
        opened = self.pre_tool('{"tool_input":{"command":"podman run"}}')
        self.assertEqual(opened.returncode, 0, opened.stderr)

    def test_check_prefers_the_project_virtualenv(self):
        missing = run(["bash", str(self.check), "--print-path"], self.repo)
        self.assertEqual(missing.returncode, 0, missing.stderr)
        self.assertFalse(missing.stdout.startswith(str(self.repo / ".venv" / "bin")))
        venv = self.repo / ".venv" / "bin"
        venv.mkdir(parents=True)
        found = run(["bash", str(self.check), "--print-path"], self.repo)
        self.assertEqual(found.returncode, 0, found.stderr)
        self.assertTrue(found.stdout.startswith(str(venv) + os.pathsep), found.stdout)
