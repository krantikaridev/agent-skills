"""Hermetic test: whatsapp-desktop-export skill passes generic skills check."""
import pathlib
import re

SKILL_DIR = pathlib.Path("skills/whatsapp-desktop-export")
SKILL_MD = SKILL_DIR / "SKILL.md"
EXPORT_SH = SKILL_DIR / "scripts/export.sh"

def test_skill_exists():
    assert SKILL_MD.exists(), f"{SKILL_MD} missing"
    assert EXPORT_SH.exists(), f"{EXPORT_SH} missing"

def test_front_matter():
    txt = SKILL_MD.read_text()
    assert re.search(r"^name:.*", txt, re.M), "name: front-matter missing"
    assert re.search(r"^description:.*", txt, re.M), "description: front-matter missing"

def test_no_personal_paths():
    txt = SKILL_MD.read_text()
    # No /Users paths, no mmmiitr, no krantikari in description/setup
    assert "/Users/" not in txt, "SKILL.md contains /Users/ paths"
    assert "mmmiitr" not in txt, "SKILL.md mentions mmmiitr"
    assert "krantikari" not in txt, "SKILL.md mentions krantikari"

def test_exports_args():
    txt = EXPORT_SH.read_text()
    assert "--date" in txt, "export.sh missing --date arg"
    assert "--chat-regex" in txt, "export.sh missing --chat-regex arg"
    assert "--out" in txt, "export.sh missing --out arg"

def test_counts_only_output():
    txt = EXPORT_SH.read_text()
    assert "RESULT:" in txt, "export.sh must print RESULT:"
