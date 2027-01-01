#!/usr/bin/env python3
"""Fail when instruction text carries history instead of rules.

Instruction files (skills, agent definitions, AGENTS.md, CLAUDE.md, GEMINI.md,
README, ARCHITECTURE, TENETS) tell an agent what to do now. A person's name, an
"X asked" attribution or a dated incident note spends context on history and
teaches the next author to write more of it. Intent belongs in the commit message.

Checks, per tracked (or discovered in non-git repos) instruction file:
  name         the owner's name (pass --name, repeatable)
  attribution  "the owner asked/said/rejected/caught ..." past-tense reports
  dated        an incident-style date outside code, links and paths. Files under
               a references/ directory may carry source-freshness dates.
  expired      a temporary rule tagged `expires: YYYY-MM-DD` whose date has passed.
               Tag only temporary overrides (rate-limit switches, model bans, freezes);
               an expired one fails until someone deletes or renews it.

Usage:
  instruction-text-check.py --root <repo> [--name NAME ...] [--allow FILE] [--json]
                            [--today YYYY-MM-DD] [--include GLOB ...] [--skip FOLDER ...]

--include GLOB (repeatable; `*` crosses folders) adds instruction files the default
names miss, such as a shared instruction source or agent definitions. --skip FOLDER
(repeatable) leaves out every file under a folder of that name, as `vendor` and
`node_modules` always are. Skills installed under `.agents/skills` or `.claude/skills`
are not the repo's and are never scanned.

--allow names a file of glob patterns (one per line, # comments) for data that
must not change, such as hash-pinned or append-only records. It never exempts an
AGENTS.md, CLAUDE.md, GEMINI.md, or SKILL.md. Exit 1 on findings.
"""

from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from installed_skills import installed_skill_dirs, is_installed  # noqa: E402

INSTRUCTION = re.compile(
    r"(^|/)(SKILL|AGENTS|CLAUDE|GEMINI|README|ARCHITECTURE|TENETS|REVIEW|ONBOARDING|SOUL)\.md$"
    r"|(^|/)skills/[^/]+/references/.+\.md$"
)
NEVER_ALLOWED = re.compile(r"(^|/)(AGENTS|CLAUDE|GEMINI|SKILL)\.md$")
SKIP_DIRS = ("/vendor/", "/node_modules/")
WALK_SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", ".tox", ".worktrees"}
DATE = re.compile(r"(?<![\w/.-])20\d\d-\d\d-\d\d(?![\w-]|\.md)")
EXPIRES = re.compile(r"\bexpires:\s*(20\d\d-\d\d-\d\d)\b")
FLAG_ARG = re.compile(r"--?(since|until|date|from|to|after|before)\b|=\s*$|T\d\d:")
ATTRIBUTION = re.compile(
    r"\b(?:the owner|owner)\s+(?:said|asked|wants|prefers|told|requested|rejected|"
    r"caught|complained|noticed|could not find|expects?\s+these)\b",
    re.IGNORECASE,
)


def tracked(root: Path) -> list[str]:
    completed = subprocess.run(
        ["git", "-C", str(root), "ls-files"], capture_output=True, text=True, check=False
    )
    if completed.returncode == 0:
        return completed.stdout.splitlines()

    found: list[str] = []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        in_dot_claude = os.path.basename(dirpath) == ".claude"
        dirnames[:] = [
            d
            for d in dirnames
            if d not in WALK_SKIP_DIRS
            and not (in_dot_claude and d == "worktrees")
            and not os.path.lexists(os.path.join(dirpath, d, ".git"))
        ]
        for fname in filenames:
            rel = Path(dirpath, fname).relative_to(root).as_posix()
            found.append(rel)
    return sorted(found)


def allowed(rel: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatch(rel, p) for p in patterns)


def scan(text: str, rel: str, names: list[str], today: str = "") -> list[dict]:
    in_ref = "/references/" in f"/{rel}"
    name_re = re.compile(r"\b(?:{})\b".format("|".join(map(re.escape, names)))) if names else None
    findings: list[dict] = []
    fenced = False
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if name_re and name_re.search(line):
            findings.append({"line": number, "kind": "name", "text": line.strip()[:160]})
        if ATTRIBUTION.search(line) and not fenced:
            findings.append({"line": number, "kind": "attribution", "text": line.strip()[:160]})
        if fenced:
            continue
        sunset = EXPIRES.search(line)
        if sunset and today and sunset.group(1) < today:
            findings.append({"line": number, "kind": "expired", "text": line.strip()[:160]})
        if in_ref:
            continue
        stripped = re.sub(r"\]\([^)]*\)", "]()", EXPIRES.sub("", line))
        for match in DATE.finditer(stripped):
            if FLAG_ARG.search(stripped[max(0, match.start() - 12) : match.start()]):
                continue
            findings.append({"line": number, "kind": "dated", "text": line.strip()[:160]})
            break
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--root", default=".")
    parser.add_argument("--name", action="append", default=[])
    parser.add_argument("--allow")
    parser.add_argument("--include", action="append", default=[], help="extra instruction-file glob")
    parser.add_argument("--skip", action="append", default=[], help="folder name to leave out")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--today", default=dt.date.today().isoformat())
    args = parser.parse_args()
    root = Path(args.root).resolve()
    patterns: list[str] = []
    if args.allow:
        for raw in Path(args.allow).read_text().splitlines():
            raw = raw.split("#", 1)[0].strip()
            if raw:
                patterns.append(raw)
    results: dict[str, list[dict]] = {}
    scanned = 0
    skip_dirs = SKIP_DIRS + tuple(f"/{name.strip('/')}/" for name in args.skip)
    installed = installed_skill_dirs(root)
    for rel in tracked(root):
        if not (INSTRUCTION.search(rel) or allowed(rel, args.include)):
            continue
        if any(s in f"/{rel}" for s in skip_dirs) or is_installed(rel, installed):
            continue
        if allowed(rel, patterns) and not NEVER_ALLOWED.search(rel):
            continue
        path = root / rel
        if not path.is_file() or path.is_symlink():
            continue
        scanned += 1
        found = scan(path.read_text(errors="replace"), rel, args.name, args.today)
        if found:
            results[rel] = found
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for rel, found in sorted(results.items()):
            for item in found:
                print(f"{rel}:{item['line']}: {item['kind']}: {item['text']}")
        total = sum(map(len, results.values()))
        print(
            f"instruction-text-check: {total} finding(s) in {len(results)} of {scanned} file(s) scanned",
            file=sys.stderr,
        )
    return 1 if results else 0


if __name__ == "__main__":
    sys.exit(main())
