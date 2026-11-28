#!/usr/bin/env python3
"""Check this repository: front matter, references that resolve, the manifest, and leaks.

Usage:
  python3 scripts/check.py                  check the repository
  python3 scripts/check.py --write-manifest regenerate manifest.json, then check
  python3 scripts/check.py --path DIR       leak scan only, on another tree

Private words (names that must never appear) are read from the file named by
$AGENT_SKILLS_PRIVATE_WORDS, or from .private-words at the root (gitignored), one per line.

Exit codes: 0 PASS, 1 FAIL, 3 usage. Standard library only.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEXT_SUFFIXES = {".md", ".json", ".py", ".yml", ".yaml", ".txt", ".html", ".css"}
SKIP_DIRS = {".git", "__pycache__", "tmp"}

LEAK_PATTERNS = {
    "email address": re.compile(r"\b[\w.+-]+@(?!example\.)[\w-]+\.[\w.]+\b"),
    "home path": re.compile(r"/(?:Users|home)/(?!Shared\b|<)[\w.-]+"),
    "local port": re.compile(r"\b(?:localhost|127\.0\.0\.1):\d+"),
}
# A backticked repo-relative path, for example `agent-patterns/open-loops.md`.
REF = re.compile(r"`((?:skills|agents|agent-patterns|scripts|tests|templates)/[\w./-]+)`")
FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def text_files(root: Path):
    for p in sorted(root.rglob("*")):
        if p.is_file() and p.suffix in TEXT_SUFFIXES and not SKIP_DIRS & set(p.relative_to(root).parts):
            yield p


def private_words(root: Path) -> list[str]:
    src = os.environ.get("AGENT_SKILLS_PRIVATE_WORDS") or str(root / ".private-words")
    try:
        lines = Path(src).read_text().splitlines()
    except OSError:
        return []
    return [w.strip() for w in lines if w.strip() and not w.startswith("#")]


def leaks(root: Path, words: list[str]) -> list[str]:
    out = []
    word_re = re.compile(r"\b(" + "|".join(map(re.escape, words)) + r")\b", re.I) if words else None
    for p in text_files(root):
        if p.name in {".private-words", "check.py", "test_check.py"}:
            continue
        for n, line in enumerate(p.read_text(errors="replace").splitlines(), 1):
            for kind, rx in LEAK_PATTERNS.items():
                if rx.search(line) and "noreply" not in line:
                    out.append(f"FAIL leak {p.relative_to(root)}:{n}: {kind}")
            if word_re and word_re.search(line):
                out.append(f"FAIL leak {p.relative_to(root)}:{n}: private word")
    return out


def front_matter(path: Path) -> dict[str, str]:
    m = FRONT.match(path.read_text())
    if not m:
        return {}
    fields = {}
    for line in m.group(1).splitlines():
        key, _, value = line.partition(":")
        if value:
            fields[key.strip()] = value.strip().strip('"')
    return fields


def units(root: Path) -> list[tuple[str, Path, str]]:
    """(kind, file, expected name) for every skill and agent."""
    skills = [("skill", d / "SKILL.md", d.name) for d in sorted((root / "skills").glob("*")) if d.is_dir()]
    agents = [("agent", f, f.stem) for f in sorted((root / "agents").glob("*.md"))]
    return skills + agents


def check_units(root: Path) -> list[str]:
    out = []
    for kind, path, name in units(root):
        rel = path.relative_to(root)
        if not path.exists():
            out.append(f"FAIL {kind} {rel}: missing")
            continue
        fm = front_matter(path)
        if fm.get("name") != name:
            out.append(f"FAIL {kind} {rel}: front matter name is {fm.get('name')!r}, expected {name!r}")
        if len(fm.get("description", "")) < 40:
            out.append(f"FAIL {kind} {rel}: description missing or too short to say when to use it")
    return out


def check_refs(root: Path) -> list[str]:
    out = []
    for p in text_files(root):
        if p.suffix != ".md":
            continue
        for ref in REF.findall(p.read_text()):
            if "<" in ref:
                continue
            base = p.parent if ref.startswith("templates/") else root
            if not (base / ref).exists():
                out.append(f"FAIL ref {p.relative_to(root)}: `{ref}` does not exist in this repository")
    return out


def manifest(root: Path) -> dict:
    files = [p for p in text_files(root) if p.name not in {"manifest.json", ".private-words"}]
    return {
        "skills": [n for k, _, n in units(root) if k == "skill"],
        "agents": [n for k, _, n in units(root) if k == "agent"],
        "files": [
            {"path": str(p.relative_to(root)), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
            for p in files + [root / "LICENSE"]
            if p.exists()
        ],
    }


def check_manifest(root: Path) -> list[str]:
    try:
        have = json.loads((root / "manifest.json").read_text())
    except (OSError, ValueError):
        return ["FAIL manifest.json missing or unreadable (run with --write-manifest)"]
    if have != manifest(root):
        return ["FAIL manifest.json is out of date (run: python3 scripts/check.py --write-manifest)"]
    return []


def main(argv: list[str]) -> int:
    if argv[:1] == ["--path"] and len(argv) == 2:
        target = Path(argv[1])
        if not target.is_dir():
            print(f"BLOCKED {target} is not a folder")
            return 3
        problems = leaks(target, private_words(ROOT))
    elif argv in ([], ["--write-manifest"]):
        if argv:
            (ROOT / "manifest.json").write_text(json.dumps(manifest(ROOT), indent=2) + "\n")
        problems = check_units(ROOT) + check_refs(ROOT) + leaks(ROOT, private_words(ROOT)) + check_manifest(ROOT)
    else:
        print(__doc__)
        return 3
    for line in problems:
        print(line)
    print("FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
