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
TEXT_SUFFIXES = {".md", ".json", ".py", ".yml", ".yaml", ".txt", ".html", ".css", ".sh"}
TEXT_NAMES = {".gitignore"}
SKIP_DIRS = {".git", "__pycache__", "tmp"}

# Person and account names that must not appear. CI does not load the gitignored
# private word list, so these are part of every run. This file is not scanned.
BUILTIN_NAMES = ("madan", "mmmiitr")

LEAK_PATTERNS = {
    # The host's first label must start with a letter, so a pinned pkg@1.2.3 is not
    # an address. A host whose first label starts with a digit is not matched.
    "email address": re.compile(r"\b[\w.+-]+@(?!example\.)[A-Za-z][\w.-]*\.[A-Za-z][\w.]*\b"),
    "home path": re.compile(r"/(?:Users|home)/(?!Shared\b|<)[\w.-]+"),
    "local port": re.compile(r"\b(?:localhost|127\.0\.0\.1):\d+"),
}
# A backticked repo-relative path, for example `agent-patterns/open-loops.md`.
REF = re.compile(r"`((?:skills|agents|agent-patterns|scripts|tests|templates)/[\w./-]+)`")
FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def text_files(root: Path):
    for p in sorted(root.rglob("*")):
        if not p.is_file() or SKIP_DIRS & set(p.relative_to(root).parts):
            continue
        if p.suffix in TEXT_SUFFIXES or p.name in TEXT_NAMES:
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
    names: list[str] = []
    seen: set[str] = set()
    for word in [*words, *BUILTIN_NAMES]:
        key = word.casefold()
        if not key or key in seen:
            continue
        seen.add(key)
        names.append(word)
    word_re = re.compile(r"\b(" + "|".join(map(re.escape, names)) + r")\b", re.I) if names else None
    for p in text_files(root):
        if p.name in {".private-words", "check.py", "test_check.py"}:
            continue
        for n, line in enumerate(p.read_text(errors="replace").splitlines(), 1):
            for kind, rx in LEAK_PATTERNS.items():
                if rx.search(line) and "noreply" not in line:
                    out.append(f"FAIL leak {p.relative_to(root)}:{n}: {kind}")
            if word_re:
                for _match in word_re.finditer(line):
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


def ref_exists(root: Path, src: Path, ref: str) -> bool:
    """True when a backticked path is in this repo, or is a template copied into another one."""
    if "<" in ref:
        return True
    if "/templates/.prodstead-spec/" in src.as_posix():
        return True  # vendored third-party text; its paths point into its own upstream repository
    base = src.parent if ref.startswith("templates/") else root
    if (base / ref).exists():
        return True
    skills = root / "skills"
    if skills.is_dir() and any(hit.is_file() for hit in skills.glob("*/templates/" + ref)):
        return True
    return False


def check_refs(root: Path) -> list[str]:
    out = []
    for p in text_files(root):
        if p.suffix != ".md":
            continue
        for ref in REF.findall(p.read_text()):
            if not ref_exists(root, p, ref):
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


def check_protection(root: Path) -> list[str]:
    """The template's branch-protection script and its doc describe the same rules."""
    doc = root / "skills/agent-ready-repo/templates/.github/BRANCH_PROTECTION.md"
    script = root / "skills/agent-ready-repo/templates/scripts/protect-main.sh"
    out = []
    if not doc.is_file() or not script.is_file():
        return ["FAIL branch protection doc or script is missing"]
    text = doc.read_text()
    code = script.read_text()
    if "## Who approves" not in text:
        out.append("FAIL branch protection doc is missing the Who approves section")
    for phrase in ("--reviews 0", "`ci`", "force-push", "deletion", "administrators"):
        if phrase not in text:
            out.append(f"FAIL branch protection doc is missing {phrase}")
    if not re.search(r"^REVIEWS=0$", code, re.M):
        out.append("FAIL protect-main.sh default review count is not 0")
    for piece in (
        '"enforce_admins": true',
        '"allow_force_pushes": false',
        '"allow_deletions": false',
        '"contexts": ["ci"]',
        '"required_approving_review_count": ${REVIEWS}',
    ):
        if piece not in code:
            out.append(f"FAIL protect-main.sh protection body is missing {piece}")
    return out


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
        problems = (
            check_units(ROOT)
            + check_refs(ROOT)
            + check_protection(ROOT)
            + leaks(ROOT, private_words(ROOT))
            + check_manifest(ROOT)
        )
    else:
        print(__doc__)
        return 3
    for line in problems:
        print(line)
    print("FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
