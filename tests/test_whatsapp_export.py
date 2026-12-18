"""Hermetic tests for the whatsapp-desktop-export skill (Mac -> Google Drive sync)."""
import datetime, importlib.util, os, pathlib, re, sqlite3

SKILL_DIR = pathlib.Path("skills/whatsapp-desktop-export")
SKILL_MD = SKILL_DIR / "SKILL.md"
spec = importlib.util.spec_from_file_location("wa_export", SKILL_DIR / "scripts/wa_export.py")
wa = importlib.util.module_from_spec(spec); spec.loader.exec_module(wa)


def test_files_and_front_matter():
    for f in ["SKILL.md", "README.md", "install.command", "uninstall.command", "scripts/wa_export.py", "scripts/launcher.c"]:
        assert (SKILL_DIR / f).exists(), f
    txt = SKILL_MD.read_text()
    assert re.search(r"^name: whatsapp-desktop-export$", txt, re.M)
    assert re.search(r"^description:.*", txt, re.M)


def test_no_personal_paths_or_names():
    for f in SKILL_DIR.rglob("*"):
        if f.is_file() and "__pycache__" not in f.parts:
            t = f.read_text()
            for bad in ("/Users/", "mmmiitr", "krantikari", "sudoers"):
                assert bad not in t, f"{f} contains {bad}"


def test_masking_keeps_urls():
    assert wa.clean("call +91 98765 43210 now") == "call [phone] now"
    assert wa.clean("see https://92-4-73-239.sslip.io/x") == "see https://92-4-73-239.sslip.io/x"
    assert "[phone]" in wa.clean("https://wa.me/919876543210")
    jid = "@".join(["12345", "s.whatsapp.net"])  # built at runtime: the repo leak check rejects literal addresses
    assert wa.clean(jid) == "[jid]"
    assert wa.clean("order 1234 ok") == "order 1234 ok"
    assert wa.clean("+91 98765 43210", mask_phones=False) == "+91 98765 43210"


def test_two_day_window():
    assert wa.days_to_export(today=datetime.date(2026, 1, 1)) == ["2025-12-31", "2026-01-01"]
    assert wa.days_to_export(date="2026-05-05") == ["2026-05-05"]


def _fake_store(tmp):
    gc = tmp / "gc"; (gc / "Message" / "Media").mkdir(parents=True)
    (gc / "Message" / "Media" / "a.jpg").write_bytes(b"img")
    db = sqlite3.connect(gc / "ChatStorage.sqlite")
    db.executescript("""
      CREATE TABLE ZWACHATSESSION (Z_PK INTEGER, ZPARTNERNAME TEXT, ZSESSIONTYPE INTEGER);
      CREATE TABLE ZWAMESSAGE (Z_PK INTEGER, ZCHATSESSION INTEGER, ZMESSAGEDATE REAL, ZISFROMME INTEGER, ZTEXT TEXT);
      CREATE TABLE ZWAMEDIAITEM (ZMESSAGE INTEGER, ZMEDIALOCALPATH TEXT);""")
    db.execute("INSERT INTO ZWACHATSESSION VALUES (1,'Alice/Team',0),(2,'Quiet',0)")
    ts = datetime.datetime(2026, 1, 1, 10, 0).timestamp() - wa.APPLE
    db.execute("INSERT INTO ZWAMESSAGE VALUES (10,1,?,0,'hi +91 98765 43210')", (ts,))
    db.execute("INSERT INTO ZWAMESSAGE VALUES (11,1,?,1,NULL)", (ts + 5,))
    db.execute("INSERT INTO ZWAMEDIAITEM VALUES (11,'Media/a.jpg')")
    db.commit(); db.close()
    return gc


def test_export_end_to_end(tmp_path):
    gc = _fake_store(tmp_path); dest = tmp_path / "drive"
    assert wa.main(["--dest", str(dest), "--date", "2026-01-01", "--group-container", str(gc)]) == 0
    day = dest / "Alice_Team" / "2026-01-01"
    msgs = (day / "messages.txt").read_text()
    assert "them: hi [phone]" in msgs and "[attachment: media/11-a.jpg]" in msgs
    assert (day / "media" / "11-a.jpg").read_bytes() == b"img"
    assert not (dest / "Quiet").exists()
    assert (dest / "_status" / "last-run.txt").exists() and (dest / "README-for-agents.md").exists()
    # second run rewrites, never appends
    wa.main(["--dest", str(dest), "--date", "2026-01-01", "--group-container", str(gc)])
    assert (day / "messages.txt").read_text() == msgs


def test_marker_on_quiet_day(tmp_path):
    gc = _fake_store(tmp_path); dest = tmp_path / "drive"
    assert wa.main(["--dest", str(dest), "--date", "2026-02-02", "--group-container", str(gc)]) == 0
    assert (dest / "_status" / "last-run.txt").exists()


def test_only_and_skip(tmp_path):
    gc = _fake_store(tmp_path)
    d1 = tmp_path / "only"; wa.main(["--dest", str(d1), "--date", "2026-01-01", "--group-container", str(gc), "--only", "nobody"])
    assert not (d1 / "Alice_Team").exists()
    d2 = tmp_path / "skip"; wa.main(["--dest", str(d2), "--date", "2026-01-01", "--group-container", str(gc), "--skip", "alice"])
    assert not (d2 / "Alice_Team").exists()
    d3 = tmp_path / "inc"; wa.main(["--dest", str(d3), "--date", "2026-01-01", "--group-container", str(gc), "--only", "alice"])
    assert (d3 / "Alice_Team").exists()


def test_folder_names_mask_phones():
    assert "98765" not in wa.safe_name("+91 98765 43210", "chat-1")
    assert wa.safe_name("Family", "chat-1") == "Family"
