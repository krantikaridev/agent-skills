"""Hermetic tests for the drive-context-ingest scripts: a stub rclone on PATH, a local folder as the Drive."""

import os
import stat
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "drive-context-ingest" / "scripts"

STUB = textwrap.dedent(
    '''\
    #!/usr/bin/env python3
    """Stub rclone. The Drive is $FAKE_DRIVE/<folder-id>; the remote name is ignored."""
    import os, shutil, sys
    argv = sys.argv[1:]
    sub = argv[0]
    root_id = None
    pos = []
    i = 1
    while i < len(argv):
        a = argv[i]
        if a == "--drive-root-folder-id":
            root_id = argv[i + 1]; i += 2; continue
        if a.startswith("-"):
            i += 1; continue
        pos.append(a); i += 1
    base = os.path.join(os.environ["FAKE_DRIVE"], root_id)
    os.makedirs(base, exist_ok=True)
    with open(os.environ["FAKE_LOG"], "a") as fh:
        fh.write(sub + " " + root_id + "\\n")

    def path(remote):
        return os.path.join(base, remote.split(":", 1)[1])

    def files(top):
        for d, _, fs in os.walk(top):
            for f in sorted(fs):
                yield os.path.join(d, f)

    if sub == "lsl":
        top = path(pos[0])
        if not os.path.isdir(top):
            sys.exit(3)
        for f in files(top):
            print("%10d 2026-12-10 10:00:00.000000000 %s" % (os.path.getsize(f), os.path.relpath(f, top)))
    elif sub == "cat":
        p = path(pos[0])
        if not os.path.isfile(p):
            sys.exit(1)
        sys.stdout.write(open(p).read())
    elif sub == "lsf":
        top = path(pos[0])
        if not os.path.isdir(top):
            sys.exit(3)
        for n in sorted(os.listdir(top)):
            if os.path.isdir(os.path.join(top, n)):
                print(n + "/")
    elif sub == "copy":
        shutil.copytree(path(pos[0]), pos[1], dirs_exist_ok=True)
    elif sub == "copyto":
        dst = path(pos[1]); os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(pos[0], dst)
    elif sub == "move":
        src, dst = path(pos[0]), path(pos[1])
        for f in list(files(src)):
            t = os.path.join(dst, os.path.relpath(f, src))
            os.makedirs(os.path.dirname(t), exist_ok=True); shutil.move(f, t)
        shutil.rmtree(src, ignore_errors=True)
    else:
        sys.exit("stub: unsupported " + sub)
    '''
)

HEADER = (
    "# Ingest ledger\n\n"
    "| Date range | Chat label | Files | Bytes | Ingested on | Ingested by | Last message timestamp (baseline) |\n"
    "|---|---|---|---|---|---|---|\n"
)


class DriveContextIngest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        self.drive = t / "drive"
        self.work = t / "work"
        self.work.mkdir()
        bindir = t / "bin"
        bindir.mkdir()
        stub = bindir / "rclone"
        stub.write_text(STUB)
        stub.chmod(stub.stat().st_mode | stat.S_IEXEC)
        self.repos = t / "repos.tsv"
        self.repos.write_text("# repo\tfolder\tremote\nproj\tF1\tdrv\n")
        self.log = t / "log"
        self.env = dict(
            os.environ,
            PATH=f"{bindir}:{os.environ['PATH']}",
            FAKE_DRIVE=str(self.drive),
            FAKE_LOG=str(self.log),
            DRIVE_INGEST_REPOS=str(self.repos),
        )
        self.env.pop("DRIVE_INGEST_CHANNEL", None)
        self.folder = self.drive / "F1"

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, rel, text):
        p = self.folder / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)

    def run_script(self, name, *args, env=None):
        return subprocess.run(
            ["bash", str(SCRIPTS / name), *args], env=env or self.env, capture_output=True, text=True
        )

    def test_list_shows_size_and_path_without_contents(self):
        self.put("a/b.txt", "secret body")
        r = self.run_script("drive-list.sh", "proj")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("a/b.txt", r.stdout)
        self.assertIn("11", r.stdout)
        self.assertNotIn("secret body", r.stdout)

    def test_every_call_is_pinned_to_the_mapped_folder(self):
        self.put("x.txt", "1")
        self.run_script("drive-list.sh", "proj")
        self.run_script("drive-read.sh", "proj", "x.txt")
        ids = {line.split()[1] for line in self.log.read_text().splitlines()}
        self.assertEqual(ids, {"F1"})

    def test_read_prints_one_file_and_rejects_escapes(self):
        self.put("notes/n.txt", "hello")
        ok = self.run_script("drive-read.sh", "proj", "notes/n.txt")
        self.assertEqual((ok.returncode, ok.stdout), (0, "hello"))
        for bad in ("../x", "/etc/passwd", "a/../../b", ""):
            r = self.run_script("drive-read.sh", "proj", bad)
            self.assertEqual(r.returncode, 2, bad)

    def test_unknown_repo_and_missing_mapping_fail_clearly(self):
        r = self.run_script("drive-list.sh", "other")
        self.assertEqual(r.returncode, 2)
        self.assertIn("not in the mapping file", r.stderr)
        env = dict(self.env, DRIVE_INGEST_REPOS=str(self.repos) + ".missing")
        r = self.run_script("drive-list.sh", "proj", env=env)
        self.assertEqual(r.returncode, 2)

    def test_baseline_is_the_latest_timestamp_per_chat(self):
        rows = (
            "| 2026-12-07 | chat-a | 1 | 10 | 2026-12-10 | tester | 2026-12-07 21:29:09 |\n"
            "| 2026-12-08 | chat-a | 1 | 10 | 2026-12-10 | tester | 2026-12-08 00:37:20 |\n"
            "| 2026-12-08 | chat-b | 1 | 10 | 2026-12-10 | tester | 2026-12-08 09:00:00 |\n"
        )
        self.put("INGEST-LEDGER.md", HEADER + rows + "\n## Notes\n\n| Type | Bytes |\n|---|---|\n| pptx | 5 |\n")
        r = self.run_script("drive-baseline.sh", "proj")
        self.assertEqual(r.stdout.splitlines(), ["chat-a\t2026-12-08 00:37:20", "chat-b\t2026-12-08 09:00:00"])

    def test_baseline_without_a_ledger_is_none(self):
        self.assertEqual(self.run_script("drive-baseline.sh", "proj").stdout.strip(), "none")

    def test_pull_copies_incoming_and_leaves_drive_untouched(self):
        self.put("incoming/2026-12-10/chat/messages.txt", "abc")
        self.put("incoming/not-a-date/x.txt", "zzz")
        self.put("archive/2026-12-09/old.txt", "old")
        dest = self.work / "in"
        r = self.run_script("drive-pull.sh", "proj", str(dest))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((dest / "2026-12-10/chat/messages.txt").read_text(), "abc")
        self.assertFalse((dest / "not-a-date").exists())
        self.assertIn("2026-12-10: 1 files, 3 bytes", r.stdout)
        self.assertTrue((self.folder / "incoming/2026-12-10/chat/messages.txt").exists())

    def test_pull_with_nothing_incoming_says_so(self):
        r = self.run_script("drive-pull.sh", "proj", str(self.work / "in"))
        self.assertEqual(r.returncode, 0)
        self.assertIn("nothing to ingest", r.stdout)

    def test_archive_moves_the_day_and_adds_a_ledger_row_in_the_table(self):
        self.put("incoming/2026-12-10/chat/messages.txt", "abc")
        self.put("incoming/2026-12-10/chat/doc.pdf", "12345")
        self.put("INGEST-LEDGER.md", HEADER + "\n## Notes\n\ntext\n")
        r = self.run_script("drive-archive.sh", "proj", "2026-12-10", "chat-a", "local-agent", "2026-12-10 15:04:56")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse((self.folder / "incoming/2026-12-10").exists())
        self.assertEqual((self.folder / "archive/2026-12-10/chat/doc.pdf").read_text(), "12345")
        ledger = (self.folder / "INGEST-LEDGER.md").read_text()
        row = [l for l in ledger.splitlines() if l.startswith("| 2026-12-10 |")][0]
        self.assertIn("| chat-a | 2 | 8 |", row)
        self.assertTrue(row.endswith("| local-agent | 2026-12-10 15:04:56 |"))
        self.assertLess(ledger.index(row), ledger.index("## Notes"))
        base = self.run_script("drive-baseline.sh", "proj").stdout
        self.assertEqual(base, "chat-a\t2026-12-10 15:04:56\n")

    def test_archive_creates_a_ledger_and_refuses_empty_or_bad_input(self):
        self.put("incoming/2026-12-10/f.txt", "x")
        ok = self.run_script("drive-archive.sh", "proj", "2026-12-10", "c", "me", "2026-12-10 01:02:03")
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertIn("| Date range |", (self.folder / "INGEST-LEDGER.md").read_text())
        for args in (
            ("2026-12-11", "c", "me", "2026-12-11 01:02:03"),  # nothing incoming
            ("12-10", "c", "me", "2026-12-10 01:02:03"),  # bad date
            ("2026-12-10", "c", "me", "yesterday"),  # bad timestamp
            ("2026-12-10", "a|b", "me", "2026-12-10 01:02:03"),  # table breaker
        ):
            self.assertEqual(self.run_script("drive-archive.sh", "proj", *args).returncode, 2, args)

    def test_channel_subfolder_is_honoured(self):
        self.put("chan/incoming/2026-12-10/f.txt", "x")
        env = dict(self.env, DRIVE_INGEST_CHANNEL="chan")
        r = self.run_script("drive-archive.sh", "proj", "2026-12-10", "c", "me", "2026-12-10 01:02:03", env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((self.folder / "chan/archive/2026-12-10/f.txt").exists())

    def test_scripts_carry_no_ids_names_or_private_paths(self):
        for path in SCRIPTS.glob("*.sh"):
            text = path.read_text()
            self.assertNotRegex(text, r"/Users/(?!Shared\b)|/home/\w+", path.name)
            self.assertNotRegex(text, r"[A-Za-z0-9_-]{28,}", path.name)


if __name__ == "__main__":
    unittest.main()
