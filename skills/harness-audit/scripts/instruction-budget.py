#!/usr/bin/env python3
"""Index a repo's Markdown instruction files and ratchet their size.

Budgeted: every tracked AGENTS.md, CLAUDE.md and GEMINI.md, and with
"caps": true every tracked Markdown file with an ALL-CAPS name (README, REVIEW,
ARCHITECTURE ...) outside skill folders, which have their own checks. Each
needs a byte budget in `.instruction-budget.json` at the repo root; a file
over its budget, or with none, fails. `--write` sets budgets to current sizes, so a cut locks in and
growth needs a visible budget change in the same commit.

`.instruction-budget.json`: {"caps": bool, "exclude": [globs], "budgets":
{path: bytes}}, or a flat {path: bytes}. Exclude data trees and vendored
mirrors. Any other path listed in budgets (a global AGENTS.md source) is
budgeted too. Markdown under a `test`, `tests`, `fixtures` or `corpus` folder
is test data in any repo and is never indexed, budgeted or scored. So are skills
installed under `.agents/skills` or `.claude/skills` (see installed_skills.py).
`--exclude GLOB` (repeatable) adds globs for one run; `*` crosses folders, so
`research/*` drops the whole tree. Put lasting excludes in the file (the flat format has
none; switch to the nested form with "caps": false to keep its behaviour).

`--leads` prints lines in AGENTS.md, CLAUDE.md and GEMINI.md files that name a path the agent can see
with `ls`, and directory-layout bullets. `--inventory` lists every tracked
Markdown file outside the excludes (largest first, `--top N` to cap) with its
class, bytes and how many budgeted files link to it. Neither fails; read each line before cutting.

Usage:
  instruction-budget.py [--root DIR] [--exclude GLOB ...] [--write] [--leads] [--inventory [--top N]]
Exit 1 when a budgeted file is over budget or unbudgeted. A repo with no budget file has not opted
in: that is a note, and `--write` starts the ratchet.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from installed_skills import installed_skill_dirs, is_installed  # noqa: E402

BUDGET_FILE = ".instruction-budget.json"
LOADED = {"AGENTS.md", "CLAUDE.md", "GEMINI.md"}
CAPS = re.compile(r"^[A-Z][A-Z0-9_-]*\.md$")
TEST_DATA = {"test", "tests", "fixtures", "corpus"}
IN_SKILL = re.compile(r"(^|/)skills/[^/]+/")
TICKED = re.compile(r"`([^`\s]+)`")
LINK = re.compile(r"\]\(([^)\s#]+)")
LAYOUT = re.compile(r"^\s*[-*]\s+`?[\w.-]+/`?\s*[:—–-]")


def tracked_markdown(root: Path, exclude: list[str]) -> list[str]:
    out = subprocess.run(
        ["git", "ls-files", "--", "*.md"], cwd=root, check=True, capture_output=True, text=True
    ).stdout.split()
    installed = installed_skill_dirs(root)
    return sorted(
        p
        for p in out
        if (root / p).is_file()
        and not is_installed(p, installed)
        and not TEST_DATA.intersection(p.split("/")[:-1])
        and not any(fnmatch.fnmatch(p, g) for g in exclude)
    )


def kind(rel: str) -> str:
    name = rel.rsplit("/", 1)[-1]
    if name in LOADED:
        return "loaded" if "/" not in rel else "nested"
    if IN_SKILL.search(rel):
        return "skill"
    return "caps" if CAPS.match(name) else "doc"


def referenced(root: Path, rel: str) -> set[str]:
    base = (root / rel).parent
    out = set()
    for token in TICKED.findall((root / rel).read_text()) + LINK.findall((root / rel).read_text()):
        if token.startswith(("~", "$", "-", "http")):
            continue
        path = token.split("#")[0].rstrip("/")
        for candidate in (root / path, base / path):
            resolved = candidate.resolve()
            if path and resolved.exists() and resolved.is_relative_to(root):
                out.add(str(resolved.relative_to(root)))
    return out


def load_config(root: Path) -> tuple[dict, bool, list[str], bool]:
    """Return (budgets, flat, exclude globs, caps) from the repo's budget file."""
    budget_path = root / BUDGET_FILE
    config = json.loads(budget_path.read_text()) if budget_path.exists() else {}
    flat = "budgets" not in config
    budgets = config if flat else config["budgets"]
    return budgets, flat, ([] if flat else config.get("exclude", [])), (not flat and config.get("caps", False))


def budgeted_files(root: Path, markdown: list[str], budgets: dict, caps: bool) -> list[str]:
    wanted = {"loaded", "nested", "caps"} if caps else {"loaded", "nested"}
    return sorted(
        {rel for rel in markdown if kind(rel) in wanted}
        | {rel for rel in budgets if (root / rel).is_file()}
    )


def inbound_links(root: Path, files: list[str]) -> Counter[str]:
    """How many of `files` link to or name each path."""
    inbound: Counter[str] = Counter()
    for rel in files:
        inbound.update(referenced(root, rel) - {rel})
    return inbound


def leads(root: Path, rel: str) -> list[str]:
    found = []
    base = (root / rel).parent
    for number, line in enumerate((root / rel).read_text().splitlines(), 1):
        if LAYOUT.match(line):
            found.append(f"{rel}:{number}: layout bullet (visible with ls)")
            continue
        for token in TICKED.findall(line):
            if "/" not in token or token.startswith(("~", "$", "-", "http")):
                continue
            path = token.split("#")[0].rstrip("/")
            if (root / path).exists() or (base / path).exists():
                found.append(f"{rel}:{number}: names existing path `{token}`")
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--write", action="store_true", help="set budgets to current sizes")
    parser.add_argument("--leads", action="store_true", help="print derivable-line leads")
    parser.add_argument("--inventory", action="store_true", help="list every Markdown file")
    parser.add_argument("--top", type=int, default=0, help="cap inventory rows (0 = all)")
    parser.add_argument("--exclude", action="append", default=[], help="extra exclude glob for this run")
    args = parser.parse_args()
    root = args.root.resolve()
    budget_path = root / BUDGET_FILE
    budgets, flat, exclude, caps = load_config(root)
    markdown = tracked_markdown(root, exclude + args.exclude)
    files = budgeted_files(root, markdown, budgets, caps)
    sizes = {rel: len((root / rel).read_bytes()) for rel in files}

    if args.write:
        out = sizes if flat else {"caps": caps, "exclude": exclude, "budgets": sizes}
        budget_path.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
        print(f"wrote {BUDGET_FILE}: {len(sizes)} files, {sum(sizes.values())} bytes")
        return 0

    problems = []
    if not budget_path.exists():
        print(
            f"note: no {BUDGET_FILE}, so {len(sizes)} files have no budget. To start the ratchet, add "
            "data trees and vendored mirrors to its exclude list, cut what no check, code or skill "
            "needs, then run --write"
        )
        sizes = {}
    for rel, size in sizes.items():
        limit = budgets.get(rel)
        if limit is None:
            problems.append(
                f"{rel}: no budget; cut it to what no check, code or skill says, then run --write"
            )
        elif size > limit:
            problems.append(
                f"{rel}: {size} bytes, budget {limit}. Cut a line for each one added; "
                "raise the budget only with the reason in the commit message"
            )
    stale = sorted(set(budgets) - set(files))
    problems += [f"{rel}: budget for a file that no longer exists; run --write" for rel in stale]

    if args.inventory:
        inbound = inbound_links(root, files)
        print("kind\tbytes\tlinked_from_budgeted\tpath")
        ranked = sorted(markdown, key=lambda r: -len((root / r).read_bytes()))
        for rel in ranked[: args.top or None]:
            print(f"{kind(rel)}\t{len((root / rel).read_bytes())}\t{inbound[rel]}\t{rel}")
        totals = Counter()
        for rel in markdown:
            totals[kind(rel)] += len((root / rel).read_bytes())
        print("totals\t" + "\t".join(f"{k}={v}" for k, v in sorted(totals.items())))
    if args.leads:
        for rel in files:
            if kind(rel) not in {"loaded", "nested"}:
                continue
            for lead in leads(root, rel):
                print(f"lead {lead}")
    for problem in problems:
        print(f"FAIL {problem}")
    total = sum(len((root / rel).read_bytes()) for rel in files)
    print(f"instruction-budget: {len(files)} files, {total} bytes, {len(problems)} failure(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
