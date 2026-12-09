"""Hermetic tests for new-project bootstrap and drop stubs. Writes only under a temp git repo."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

TEMPLATES = (
    Path(__file__).resolve().parent.parent / "skills" / "agent-ready-repo" / "templates"
)


def run(cmd, cwd, env=None):
    merged = os.environ.copy()
    if env:
        merged.update(env)
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=False, env=merged)


class NewProjectTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.repo = Path(self.dir.name) / "repo"
        self.repo.mkdir()
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=self.repo, check=True)
        for rel in (
            "scripts/bootstrap-new-project.sh",
            "scripts/drops/write-drop.sh",
            "scripts/drops/gmail-drop.sh",
            "scripts/drops/whatsapp-drop.sh",
            "scripts/drops/drive-drop.sh",
            "scripts/checks/no-large-files.sh",
            "config/gmail-drop.conf",
            "config/gmail-account.conf",
            "config/whatsapp-drop/routes.conf",
            "config/profile.conf",
            "config/profile-budget.conf",
            "scripts/checks/mac-shared-software.sh",
            "scripts/checks/profile-budget.sh",
            "config/new-repo.conf",
            "docs/DRIVE.md",
            "docs/prompts/after-first-ingestion.md",
        ):
            dest = self.repo / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(TEMPLATES / rel, dest)
        subprocess.run(["git", "add", "-A"], cwd=self.repo, check=True)
        subprocess.run(
            ["git", "-c", "user.email=test@example.com", "-c", "user.name=test", "commit", "-q", "-m", "init"],
            cwd=self.repo,
            check=True,
        )

    def test_check_writes_nothing_and_names_the_manual_steps(self):
        bindir = self.repo / "bin"
        bindir.mkdir()
        gh = bindir / "gh"
        gh.write_text("#!/bin/sh\nexit 9\n")
        gh.chmod(0o755)
        before = set(self.repo.rglob("*"))
        result = run(
            ["bash", "scripts/bootstrap-new-project.sh", "--check"],
            self.repo,
            env={"PATH": str(bindir) + os.pathsep + os.environ["PATH"]},
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("step 1: mac profile", result.stdout)
        self.assertIn("step 2: gmail account", result.stdout)
        self.assertIn("Chrome", result.stdout)
        self.assertIn("Drive folder", result.stdout)
        self.assertIn("--private", result.stdout)
        self.assertIn("routes.conf", result.stdout)
        self.assertIn("after-first-ingestion.md", result.stdout)
        self.assertIn("sudo -n /usr/local/libexec/kaf/kaf-new-profiles.sh --apply <profile-name>", result.stdout)
        self.assertIn("heavy agents: off", result.stdout)
        self.assertIn("no files written", result.stdout)
        self.assertFalse((self.repo / "input").exists())
        self.assertEqual(before, set(self.repo.rglob("*")))

    def test_apply_pauses_for_phone_verification(self):
        result = run(["bash", "scripts/bootstrap-new-project.sh"], self.repo)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("paused: phone verification", result.stdout)
        self.assertIn("human-only", result.stdout)
        self.assertFalse((self.repo / "input").exists())

    def test_apply_creates_the_ledger_once_after_phone_verification(self):
        account = self.repo / "config" / "gmail-account.conf"
        account.write_text("primary=<org-google-account>\nfallback=<personal-google-account>\nphone_verified=yes\n")
        first = run(["bash", "scripts/bootstrap-new-project.sh"], self.repo)
        self.assertEqual(first.returncode, 0, first.stderr)
        ledger = self.repo / "input" / "processed" / "LEDGER.md"
        self.assertTrue(ledger.is_file())
        text = ledger.read_text()
        second = run(["bash", "scripts/bootstrap-new-project.sh"], self.repo)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(ledger.read_text(), text)
        self.assertIn("keep", second.stdout)

    def test_windows_is_not_supported(self):
        result = run(["bash", "scripts/bootstrap-new-project.sh", "--check"], self.repo, env={"OS_FAMILY": "windows"})
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("not yet supported", result.stdout)
        self.assertFalse((self.repo / "input").exists())

    def test_drops_are_idempotent_and_honor_the_read_profile(self):
        gmail = self.repo / "config" / "gmail-drop.conf"
        gmail.write_text("label=inbox\nchannel=mail\nread_profile=reader\n")
        routes = self.repo / "config" / "whatsapp-drop" / "routes.conf"
        routes.write_text("friends | chat | reader\n<whatsapp-group> | <channel> | <profile>\n")
        blocked = run(["bash", "scripts/drops/gmail-drop.sh"], self.repo, env={"CURRENT_PROFILE": "other"})
        self.assertEqual(blocked.returncode, 2, blocked.stderr)
        self.assertIn("may not read", blocked.stderr)
        self.assertFalse((self.repo / "input").exists())
        first = run(["bash", "scripts/drops/gmail-drop.sh"], self.repo, env={"CURRENT_PROFILE": "reader"})
        self.assertEqual(first.returncode, 0, first.stderr)
        second = run(["bash", "scripts/drops/gmail-drop.sh"], self.repo, env={"CURRENT_PROFILE": "reader"})
        self.assertEqual(second.returncode, 0, second.stderr)
        chat = run(["bash", "scripts/drops/whatsapp-drop.sh"], self.repo, env={"CURRENT_PROFILE": "reader"})
        self.assertEqual(chat.returncode, 0, chat.stderr)
        drops = list((self.repo / "input").glob("* - mail.md"))
        self.assertEqual(len(drops), 1)
        self.assertIn("Read profile: reader", drops[0].read_text())
        self.assertEqual(len(list((self.repo / "input").glob("* - chat.md"))), 1)
        ledger = (self.repo / "input" / "processed" / "LEDGER.md").read_text().splitlines()
        self.assertEqual(sum(1 for line in ledger if "gmail/inbox" in line), 1)
        self.assertEqual(sum(1 for line in ledger if "whatsapp/friends" in line), 1)
        again = run(["bash", "scripts/drops/whatsapp-drop.sh"], self.repo, env={"CURRENT_PROFILE": "reader"})
        self.assertEqual(again.returncode, 0, again.stderr)
        ledger2 = (self.repo / "input" / "processed" / "LEDGER.md").read_text().splitlines()
        self.assertEqual(sum(1 for line in ledger2 if "whatsapp/friends" in line), 1)
        (self.repo / "docs" / "DRIVE.md").write_text("Folder ID: `folder123`\nRead profile: `reader`\n")
        drive = run(["bash", "scripts/drops/drive-drop.sh"], self.repo, env={"CURRENT_PROFILE": "reader"})
        self.assertEqual(drive.returncode, 0, drive.stderr)
        self.assertEqual(len(list((self.repo / "input").glob("* - drive.md"))), 1)
        again_drive = run(["bash", "scripts/drops/drive-drop.sh"], self.repo, env={"CURRENT_PROFILE": "reader"})
        self.assertEqual(again_drive.returncode, 0, again_drive.stderr)
        ledger3 = (self.repo / "input" / "processed" / "LEDGER.md").read_text().splitlines()
        self.assertEqual(sum(1 for line in ledger3 if "drive/folder123" in line), 1)

    def test_placeholder_config_writes_nothing(self):
        result = run(["bash", "scripts/drops/gmail-drop.sh", "--check"], self.repo)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("placeholder", result.stdout)
        self.assertFalse((self.repo / "input").exists())

    def test_large_tracked_file_fails(self):
        small = run(["bash", "scripts/checks/no-large-files.sh"], self.repo)
        self.assertEqual(small.returncode, 0, small.stderr)
        big = self.repo / "big.bin"
        big.write_bytes(b"x" * (1048576 + 1))
        subprocess.run(["git", "add", "big.bin"], cwd=self.repo, check=True)
        failed = run(["bash", "scripts/checks/no-large-files.sh"], self.repo)
        self.assertEqual(failed.returncode, 1)
        self.assertIn("large file", failed.stderr)

    def test_sudo_n_failure_stops_without_a_password_prompt(self):
        (self.repo / "config" / "profile.conf").write_text("name=new-profile\nheavy_agents=no\n")
        bindir = self.repo / "bin"
        bindir.mkdir()
        sudo = bindir / "sudo"
        log = self.repo / "sudo.log"
        sudo.write_text("#!/bin/sh\nprintf '%s\\n' \"$*\" >> \"$SUDO_LOG\"\nexit 1\n")
        sudo.chmod(0o755)
        for tool in ("true",):
            pass
        for name in ("chrome", "docker", "python3", "brew"):
            path = bindir / name
            path.write_text("#!/bin/sh\nexit 0\n")
            path.chmod(0o755)
        env = {
            "OS_FAMILY": "mac",
            "PATH": str(bindir) + os.pathsep + os.environ["PATH"],
            "SUDO_LOG": str(log),
            "CHROME_BIN": str(bindir / "chrome"),
            "DOCKER_BIN": str(bindir / "docker"),
            "PYTHON_BIN": str(bindir / "python3"),
            "BREW_BIN": str(bindir / "brew"),
            "MAC_SOFTWARE_CHECK": "1",
        }
        result = run(["bash", "scripts/bootstrap-new-project.sh"], self.repo, env=env)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("sudoers rule", result.stdout)
        self.assertIn("does not ask for a password", result.stdout)
        self.assertNotIn("paused: phone verification", result.stdout)
        self.assertIn("-n /usr/local/libexec/kaf/kaf-new-profiles.sh --apply new-profile", log.read_text())

    def test_budget_check_names_what_is_over(self):
        under = run(
            ["bash", "scripts/checks/profile-budget.sh"],
            self.repo,
            env={"MEASURE_CPU": "2", "MEASURE_RAM_MB": "1024", "MEASURE_LOGIN_ITEMS": "1", "MEASURE_LAUNCH_AGENTS": "1"},
        )
        self.assertEqual(under.returncode, 0, under.stderr)
        over = run(
            ["bash", "scripts/checks/profile-budget.sh"],
            self.repo,
            env={"MEASURE_CPU": "2", "MEASURE_RAM_MB": "1024", "MEASURE_LOGIN_ITEMS": "1", "MEASURE_LAUNCH_AGENTS": "99"},
        )
        self.assertEqual(over.returncode, 1)
        self.assertIn("over budget: launch_agents 99 > 6", over.stderr)

    def test_shared_software_skips_off_mac_and_reports_missing(self):
        skipped = run(["bash", "scripts/checks/mac-shared-software.sh"], self.repo, env={"OS_FAMILY": "other"})
        self.assertEqual(skipped.returncode, 0, skipped.stderr)
        self.assertIn("skip", skipped.stdout)
        missing = run(
            ["bash", "scripts/checks/mac-shared-software.sh"],
            self.repo,
            env={
                "OS_FAMILY": "mac",
                "CHROME_BIN": "/no/chrome",
                "DOCKER_BIN": "/no/docker",
                "PYTHON_BIN": "/no/python",
                "BREW_BIN": "/no/brew",
            },
        )
        self.assertEqual(missing.returncode, 1)
        self.assertIn("missing: chrome", missing.stderr)
        self.assertIn("not per profile", missing.stderr)

    def test_repo_create_is_private_and_runs_once(self):
        account = self.repo / "config" / "gmail-account.conf"
        account.write_text("primary=org-account\nfallback=personal-account\nphone_verified=yes\n")
        (self.repo / "config" / "new-repo.conf").write_text(
            "owner=example-owner\nname=example-repo\ntemplate=example-owner/agent-repo-template\n"
        )
        bindir = self.repo / "bin"
        bindir.mkdir()
        log = self.repo / "gh.log"
        exists = self.repo / "gh.exists"
        gh = bindir / "gh"
        gh.write_text(
            "#!/bin/sh\n"
            "printf '%s\\n' \"$*\" >> \"$GH_LOG\"\n"
            "if [ \"$1\" = repo ] && [ \"$2\" = view ]; then\n"
            "  if [ -f \"$GH_EXISTS\" ]; then exit 0; fi\n"
            "  exit 1\n"
            "fi\n"
            "touch \"$GH_EXISTS\"\n"
            "exit 0\n"
        )
        gh.chmod(0o755)
        env = {
            "PATH": str(bindir) + os.pathsep + os.environ["PATH"],
            "GH_LOG": str(log),
            "GH_EXISTS": str(exists),
        }
        first = run(["bash", "scripts/bootstrap-new-project.sh"], self.repo, env=env)
        self.assertEqual(first.returncode, 0, first.stderr)
        creates = [line for line in log.read_text().splitlines() if line.startswith("repo create ")]
        self.assertEqual(
            creates,
            ["repo create example-owner/example-repo --template example-owner/agent-repo-template --private"],
        )
        second = run(["bash", "scripts/bootstrap-new-project.sh"], self.repo, env=env)
        self.assertEqual(second.returncode, 0, second.stderr)
        creates = [line for line in log.read_text().splitlines() if line.startswith("repo create ")]
        self.assertEqual(len(creates), 1)
        self.assertIn("keep repo", second.stdout)
