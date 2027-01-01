#!/usr/bin/env python3
"""Run every read-only harness-audit scanner on one repo and print one report.

Sections: instruction files (inventory, size budgets, derivable-path leads),
history in instruction text, CLAUDE.md/GEMINI.md shadowing, broken skill and
instruction references, repo churn, and agent usage from local transcripts,
ending with tracked Markdown files no tool call named.
Each section shows the command it ran and its exit status; a failing section
does not stop the rest. Read-only: it never writes, even without a budget file.

Skills installed under `.agents/skills` or `.claude/skills` (a skills-lock.json entry, a
symlink or an untracked folder) are not the repo's harness and are left out of every section.

Usage:
  scan.py [--root DIR] [--name ALIAS ...] [--allow FILE] [--project PATH] [--days N]
          [--skills-dir DIR ...] [--include GLOB ...] [--skip FOLDER ...] [--shared-path DIR ...]
          [--repo-only] [--section-timeout SECONDS]
--name   owner aliases for the history check (repeatable)
--allow  the repo's data-glob file for the history check, as its lint gate passes
--project the repo's path, whose sessions the usage section reads (default: --root's main checkout,
         so a worktree works). Only that repo's checkouts match, never another project with a similar name
--days   lookback for repo churn and transcript usage (default: 30)
--skills-dir  skill folder beyond skills, .agent/skills, .claude/skills and .agents/skills (repeatable)
--include     instruction-file glob beyond the default names, for the history check (repeatable)
--skip        folder name the history check leaves out (repeatable)
--shared-path folder of this repo that other projects' Antigravity sessions read (repeatable)
--repo-only   skip agent transcript usage
--section-timeout maximum seconds per section (default: 60, 0 disables)
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from functools import partial
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_SECTION_TIMEOUT = 60


def section(
    title: str, cmd: list[str], cwd: Path, *, timeout: int = DEFAULT_SECTION_TIMEOUT
) -> int:
    print(f"\n## {title}\n$ {' '.join(cmd)}")
    sys.stdout.flush()
    try:
        result = subprocess.run(cmd, cwd=cwd, timeout=timeout or None)
    except subprocess.TimeoutExpired:
        print(f"(timed out after {timeout}s, exit 124)")
        return 124
    print(f"(exit {result.returncode})")
    return result.returncode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--name", action="append", default=[])
    parser.add_argument("--project", type=Path)
    parser.add_argument("--skills-dir", action="append", default=[])
    parser.add_argument("--include", action="append", default=[])
    parser.add_argument("--skip", action="append", default=[])
    parser.add_argument("--shared-path", action="append", default=[])
    parser.add_argument(
        "--days",
        type=int,
        default=30,
        help="lookback for repo churn and transcript usage (default: 30)",
    )
    parser.add_argument("--allow", type=Path, help="data globs for the history check")
    parser.add_argument("--repo-only", action="store_true", help="skip agent transcript usage")
    parser.add_argument(
        "--section-timeout",
        type=int,
        default=DEFAULT_SECTION_TIMEOUT,
        help="maximum seconds per section (default: %(default)s, 0 disables)",
    )
    args = parser.parse_args()
    if args.section_timeout < 0:
        parser.error("--section-timeout must be non-negative")
    run_section = partial(section, timeout=args.section_timeout)
    root = args.root.resolve()
    py = sys.executable
    names = [x for n in args.name for x in ("--name", n)]
    history = [
        x
        for flag, values in (("--include", args.include), ("--skip", args.skip))
        for v in values
        for x in (flag, v)
    ]
    skills = [x for d in args.skills_dir for x in ("--skills-dir", str((root / d).resolve()))]
    run_section(
        "Instruction files",
        [
            py,
            str(HERE / "instruction-budget.py"),
            "--root",
            str(root),
            "--inventory",
            "--top",
            "30",
            "--leads",
        ],
        root,
    )
    run_section(
        "History in instruction text",
        [py, str(HERE / "instruction-text-check.py"), "--root", str(root), *names, *history]
        + (["--allow", str(args.allow)] if args.allow else []),
        root,
    )
    run_section(
        "CLAUDE.md or GEMINI.md beside AGENTS.md",
        [py, str(HERE / "agents-md-audit.py"), str(root)],
        root,
    )
    run_section(
        "Broken references", [py, str(HERE / "skill-deps.py"), "--root", str(root), *skills], root
    )
    run_section(
        "Repo churn",
        [py, str(HERE / "repo-health.py"), "--root", str(root), "--days", str(args.days)],
        root,
    )
    if not args.repo_only:
        since = (datetime.now(timezone.utc).date() - timedelta(days=args.days)).isoformat()
        shared = [x for d in args.shared_path for x in ("--shared-path", d)]
        run_section(
            "Agent usage",
            [
                py,
                str(HERE / "transcript-usage.py"),
                "--docs-root",
                str(root),
                "--since",
                since,
                *shared,
            ]
            + (["--project", str(args.project.resolve())] if args.project else []),
            root,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
