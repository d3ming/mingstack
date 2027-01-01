#!/usr/bin/env python3
"""List what a repo's instruction files and skills name but cannot find.

Read-only. Scans the root instruction files and every SKILL.md and reference
under the repo's skill folders, except skills installed under .agents/skills or
.claude/skills (see installed_skills.py), which can be named but are not audited.
Resolves markdown links, backticked paths, ~/ and absolute paths, named skills
and `make` targets against the file's own folder, its skill folder, the repo,
--also roots and home. Prints a TSV of misses (or every row with --all).
Review hits by hand: prose paths relative to some other working directory show up
as misses.

  skill-deps.py --root <repo> [--also <sibling-repo>]... [--skills-dir <folder>]... [--all]

--skills-dir adds a skill folder beyond the defaults (skills, .agent/skills, .claude/skills,
.agents/skills), such as a shared or custom user skill directory.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from installed_skills import installed_skill_dirs, is_installed  # noqa: E402

HOME = Path.home()
ROOT_FILES = ("AGENTS.md", "CLAUDE.md", "GEMINI.md", "README.md", "ARCHITECTURE.md")
REPO_SKILL_DIRS = (
    "skills",
    ".agent/skills",
    ".claude/skills",
    ".agents/skills",
)
USER_SKILL_DIRS = (
    HOME / ".claude/skills",
    HOME / ".codex/skills",
    HOME / ".agents/skills",
)
PLACEHOLDER = re.compile(r"<[^>]*>|YYYY|\*|\[|\{|\$|\.\.\.")
PATHLIKE = re.compile(r"/|\.(md|py|json|jsonl|ya?ml|toml|sh|ts|js|txt|html|csv)$")
SKILL_REF = re.compile(
    r"`([a-z0-9][a-z0-9:-]*)`\s+skill|skill\s+`([a-z0-9][a-z0-9:-]*)`|(?:\.agents?/|\.claude/|^|\s)skills/([a-z0-9][a-z0-9-]*)"
)


def skill_dirs(root: Path, also: list[Path], extra: list[Path]) -> dict[str, Path]:
    names: dict[str, Path] = {}
    for base in [
        *skill_bases(root, extra),
        *(r / d for r in also for d in REPO_SKILL_DIRS),
        *USER_SKILL_DIRS,
    ]:
        if base.is_dir():
            for p in base.iterdir():
                if (p / "SKILL.md").exists():
                    names.setdefault(p.name, p)
    return names


def make_targets(root: Path) -> set[str] | None:
    makefile = root / "Makefile"
    if not makefile.exists():
        return None
    return {
        m.group(1)
        for line in makefile.read_text().splitlines()
        if (m := re.match(r"^([A-Za-z0-9_.-]+)\s*:", line))
    }


def skill_bases(root: Path, extra: list[Path]) -> list[Path]:
    bases = [root / d for d in REPO_SKILL_DIRS] + extra
    if root.is_dir() and any((p / "SKILL.md").exists() for p in root.iterdir() if p.is_dir()):
        bases.append(root)
    return [b for b in bases if b.is_dir()]


def files_to_scan(root: Path, extra: list[Path]) -> list[Path]:
    found = [root / f for f in ROOT_FILES if (root / f).exists()]
    installed = installed_skill_dirs(root)
    for base in skill_bases(root, extra):
        if base.is_relative_to(root) and is_installed(base.relative_to(root).as_posix(), installed):
            continue
        for skill in sorted(base.iterdir()):
            if skill.is_dir() and not (
                skill.is_relative_to(root) and is_installed(skill.relative_to(root).as_posix(), installed)
            ):
                found += sorted(
                    p for p in skill.resolve().rglob("*.md") if "node_modules" not in p.parts
                )
        found += sorted(p for p in base.glob("*.md"))
    return list(dict.fromkeys(p.resolve() for p in found))


def resolve(token: str, src: Path, root: Path, also: list[Path], skills: dict[str, Path]) -> str:
    t = token.strip().rstrip(".,:;)").split()[0]
    if re.match(r"^[A-Z_][A-Z0-9_]*=", t):
        return "skip"
    if re.match(r"^[a-z]+://", t) or t.startswith(
        ("#", "mailto:", "-", "?", "origin/", "wt/", "refs/")
    ):
        return "skip"
    if re.match(r"^[\w-]+(\.[\w-]+)*\.(com|io|org|net|ai|app|dev)(/|$)", t):
        return "skip"
    if t.startswith("/") and not Path("/" + t.strip("/").split("/")[0]).exists():
        return "skip"
    if re.search(r"[<*]|\.\.\.", t):
        return "template"
    if m := PLACEHOLDER.search(t):
        t = t[: m.start()].rsplit("/", 1)[0] if "/" in t[: m.start()] else ""
        if not t:
            return "template"
    if t.startswith("~/"):
        return "ok" if (HOME / t[2:]).exists() else "runtime"
    elif t.startswith("/"):
        candidates = [Path(t)]
    else:
        skill_dir = next((p for p in src.parents if (p / "SKILL.md").exists()), None)
        candidates = [
            src.parent / t,
            *([skill_dir / t] if skill_dir else []),
            root / t,
            *(r / t for r in also),
        ]
        candidates += [d / t for d in skills.values()]
        head, _, rest = t.partition("/")
        if head in skills and rest:
            candidates.append(skills[head] / rest)
    return "ok" if any(c.exists() for c in candidates) else "MISSING"


def scan(root: Path, also: list[Path], extra: list[Path]) -> list[tuple[str, int, str, str, str]]:
    skills = skill_dirs(root, also, extra)
    targets = make_targets(root)
    rows = []
    for path in files_to_scan(root, extra):
        rel = (
            str(path.relative_to(root))
            if path.is_relative_to(root)
            else str(path).replace(str(HOME), "~")
        )
        for n, line in enumerate(path.read_text(errors="replace").splitlines(), 1):
            if line.lstrip().startswith("```"):
                continue
            for m in re.finditer(r"\[[^\]]*\]\(([^)\s]+)\)", line):
                rows.append(
                    (
                        rel,
                        n,
                        "link",
                        m.group(1),
                        resolve(m.group(1).split("#")[0] or "#", path, root, also, skills),
                    )
                )
            for m in SKILL_REF.finditer(line):
                name = next(g for g in m.groups() if g).split(":")[-1]
                rows.append((rel, n, "skill", name, "ok" if name in skills else "MISSING"))
            for m in re.finditer(r"`make ([a-z][a-z0-9_-]+)", line):
                if targets is not None:
                    rows.append(
                        (rel, n, "make", m.group(1), "ok" if m.group(1) in targets else "MISSING")
                    )
            tokens = re.findall(r"`([^`\s]+)`", line) + re.findall(r"(~/[A-Za-z0-9._/-]+)", line)
            for tok in dict.fromkeys(tokens):
                if (
                    "/" in tok.rstrip("/")
                    and PATHLIKE.search(tok)
                    and not tok.startswith(("/api", "/mcp"))
                ):
                    rows.append((rel, n, "path", tok, resolve(tok, path, root, also, skills)))
    return list(dict.fromkeys(rows))


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument(
        "--also", type=Path, action="append", default=[], help="sibling repo paths may resolve into"
    )
    parser.add_argument(
        "--skills-dir", type=Path, action="append", default=[], help="extra skill folder to scan"
    )
    parser.add_argument("--all", action="store_true", help="print resolved rows too")
    args = parser.parse_args()
    root = args.root.expanduser().resolve()
    also = [p.expanduser().resolve() for p in args.also]
    extra = [p.expanduser().resolve() for p in args.skills_dir]
    rows = [r for r in scan(root, also, extra) if r[4] != "skip"]
    print("file\tline\tkind\tname\tstatus")
    shown = [r for r in rows if args.all or r[4] == "MISSING"]
    for r in shown:
        print("\t".join(map(str, r)))
    missing = sum(r[4] == "MISSING" for r in rows)
    print(f"{len(rows)} references, {missing} missing", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
