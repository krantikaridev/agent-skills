# Profile-creation guards for the new-project bootstrap.
"""The profile name is checked before sudo, a missing root script is not a sudoers failure, and an over-budget profile prints stopped."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(cmd, cwd, env=None):
    merged = os.environ.copy()
    merged.pop("PROFILE_CREATE_SCRIPT", None)
    if env:
        merged.update(env)
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=False, env=merged)


class ProfileGuardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name) / "repo"
        self.repo.mkdir()
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=self.repo, check=True)
        for rel in (
            "scripts/bootstrap-new-project.sh",
            "scripts/checks/mac-shared-software.sh",
            "scripts/checks/profile-budget.sh",
            "config/profile.conf",
            "config/profile-budget.conf",
            "config/gmail-account.conf",
        ):
            dest = self.repo / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / rel, dest)
        self.bindir = self.repo / "bin"
        self.bindir.mkdir()
        self.sudo_log = self.repo / "sudo.log"
        sudo = self.bindir / "sudo"
        sudo.write_text("#!/bin/sh\nprintf '%s\\n' \"$*\" >> \"$SUDO_LOG\"\nexit \"${SUDO_EXIT:-0}\"\n")
        sudo.chmod(0o755)
        for name in ("chrome", "docker", "python3", "brew"):
            path = self.bindir / name
            path.write_text("#!/bin/sh\nexit 0\n")
            path.chmod(0o755)
        self.base_env = {
            "OS_FAMILY": "mac",
            "PATH": str(self.bindir) + os.pathsep + os.environ["PATH"],
            "SUDO_LOG": str(self.sudo_log),
            "CHROME_BIN": str(self.bindir / "chrome"),
            "DOCKER_BIN": str(self.bindir / "docker"),
            "PYTHON_BIN": str(self.bindir / "python3"),
            "BREW_BIN": str(self.bindir / "brew"),
            "MAC_SOFTWARE_CHECK": "1",
        }

    def set_name(self, name):
        (self.repo / "config" / "profile.conf").write_text(f"name={name}\nheavy_agents=no\n")

    def bootstrap(self, extra=None):
        env = dict(self.base_env)
        if extra:
            env.update(extra)
        return run(["bash", "scripts/bootstrap-new-project.sh"], self.repo, env=env)

    def test_a_leading_dash_never_calls_sudo(self):
        self.set_name("-bad")
        result = self.bootstrap()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("must not start with a dash", result.stdout)
        self.assertFalse(self.sudo_log.exists())

    def test_names_outside_the_pattern_never_call_sudo(self):
        for name in ("A", "a", "has_space x", "ab" + "c" * 30):
            self.sudo_log.unlink(missing_ok=True)
            self.set_name(name)
            result = self.bootstrap()
            self.assertEqual(result.returncode, 1, name + result.stdout)
            self.assertIn("must match", result.stdout)
            self.assertFalse(self.sudo_log.exists(), name)

    def test_a_missing_root_script_is_not_a_sudoers_failure(self):
        self.set_name("new-profile")
        result = self.bootstrap({"PROFILE_CREATE_SCRIPT": "/no/such/kaf-new-profiles.sh", "SUDO_EXIT": "0"})
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("/no/such/kaf-new-profiles.sh is missing.", result.stdout)
        self.assertNotIn("sudoers", result.stdout)
        self.assertFalse(self.sudo_log.exists())

    def test_sudo_n_failure_means_the_sudoers_rule_is_missing(self):
        script = self.repo / "kaf-new-profiles.sh"
        script.write_text("#!/bin/sh\nexit 0\n")
        script.chmod(0o755)
        self.set_name("new-profile")
        result = self.bootstrap({"PROFILE_CREATE_SCRIPT": str(script), "SUDO_EXIT": "1"})
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("sudoers rule", result.stdout)
        self.assertNotIn("is missing", result.stdout)
        self.assertIn(f"-n {script} --apply new-profile", self.sudo_log.read_text())

    def test_over_budget_exit_prints_stopped(self):
        script = self.repo / "kaf-new-profiles.sh"
        script.write_text("#!/bin/sh\nexit 0\n")
        script.chmod(0o755)
        self.set_name("new-profile")
        result = self.bootstrap({
            "PROFILE_CREATE_SCRIPT": str(script),
            "SUDO_EXIT": "0",
            "MEASURE_CPU": "2",
            "MEASURE_RAM_MB": "1024",
            "MEASURE_LOGIN_ITEMS": "1",
            "MEASURE_LAUNCH_AGENTS": "99",
        })
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("over budget: launch_agents 99 > 6", result.stderr)
        self.assertIn("stopped: the new profile is over its resource budget.", result.stderr)
        self.assertNotIn("paused: phone verification", result.stdout)
