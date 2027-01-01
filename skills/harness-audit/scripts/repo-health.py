#!/usr/bin/env python3
"""Measure repo slop-meter signals (reverts, same-day fix-on-fix) and unshipped inventory.

Read-only. Works in any git repository. Use in harness audits (step 6) before
scaling agent autonomy or parallelism.

Usage:
  python3 repo-health.py [--root .] [--days 30] [--base REF] [--exclude PREFIX]... [--json]
"""

from __future__ import annotations

import argparse
import collections
import fnmatch
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

REVERT_RE = re.compile(r"(?:^Revert\b|\brevert\b)", re.IGNORECASE)
FIX_INTENT_RE = re.compile(
    r"(?:^(?:fix|hotfix|bugfix|revert)(?:\(|:|\b)|\bfix(?:es|ed)?\b)",
    re.IGNORECASE,
)


def _git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    # Git status can refresh the index and change the worktree's recorded activity.
    return subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        check=False,
        env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"},
    )


def _detect_base(root: Path, explicit: str) -> str | None:
    candidates: list[str] = [explicit] if explicit else []
    head_ref = _git(root, "symbolic-ref", "--quiet", "--short", "refs/remotes/origin/HEAD")
    if head_ref.returncode == 0 and head_ref.stdout.strip():
        candidates.append(head_ref.stdout.strip())
    candidates.extend(("origin/main", "main", "origin/master", "master"))
    for ref in candidates:
        if ref and _git(root, "rev-parse", "--verify", "--quiet", ref).returncode == 0:
            return ref
    return None


def _matches_exclude(rel: str, excludes: list[str]) -> bool:
    for pat in excludes:
        if rel.startswith(pat) or fnmatch.fnmatch(rel, pat):
            return True
    return False


def _parse_commits(root: Path, days: int, excludes: list[str]) -> tuple[list[dict], int]:
    proc = _git(
        root,
        "log",
        "--no-merges",
        f"--since={days}.days.ago",
        "--format=@@@%H\t%ct\t%s",
        "--name-only",
    )
    if proc.returncode != 0:
        return [], 0

    raw_commits: list[dict] = []
    current: dict | None = None
    for line in proc.stdout.splitlines():
        if line.startswith("@@@"):
            if current is not None:
                raw_commits.append(current)
            parts = line[3:].split("\t", 2)
            if len(parts) != 3:
                current = None
                continue
            sha, ts_raw, subject = parts
            try:
                ts = int(ts_raw)
            except ValueError:
                ts = 0
            current = {"sha": sha[:8], "ts": ts, "subject": subject, "files": []}
        elif current is not None and line.strip():
            current["files"].append(line.strip())
    if current is not None:
        raw_commits.append(current)

    if not excludes:
        return raw_commits, 0

    kept: list[dict] = []
    skipped = 0
    for c in raw_commits:
        kept_files = [f for f in c["files"] if not _matches_exclude(f, excludes)]
        if kept_files or not c["files"]:
            kept.append({**c, "files": kept_files})
        else:
            skipped += 1
    return kept, skipped


def _analyze_slop(commits: list[dict]) -> dict:
    # Walk oldest-first to detect follow-up fixes within 24 hours of a prior touch.
    ordered = list(reversed(commits))
    last_touched: dict[str, int] = {}
    reverts: list[dict] = []
    fix_on_fix: list[dict] = []
    churn_files: collections.Counter[str] = collections.Counter()

    for c in ordered:
        ts = c["ts"]
        subj = c["subject"]
        is_revert = bool(REVERT_RE.search(subj))
        if is_revert:
            reverts.append({"sha": c["sha"], "subject": subj})

        hit_files = [
            f for f in c["files"] if f in last_touched and 0 <= (ts - last_touched[f]) <= 86400
        ]
        if not is_revert and FIX_INTENT_RE.search(subj) and hit_files:
            fix_on_fix.append({"sha": c["sha"], "subject": subj, "files": hit_files[:5]})
            churn_files.update(hit_files)

        for f in c["files"]:
            last_touched[f] = ts

    total = len(commits)
    return {
        "commits": total,
        "reverts": len(reverts),
        "revert_rate": round(len(reverts) / total, 4) if total else 0.0,
        "same_day_fix_on_fix": len(fix_on_fix),
        "fix_on_fix_rate": round(len(fix_on_fix) / total, 4) if total else 0.0,
        "top_churn_files": churn_files.most_common(5),
        "sample_reverts": reverts[:5],
        "sample_fix_on_fix": fix_on_fix[:5],
    }


def _inspect_worktrees(root: Path, base: str | None) -> list[dict]:
    proc = _git(root, "worktree", "list", "--porcelain")
    if proc.returncode != 0:
        return []
    root_resolved = root.resolve()
    entries: list[dict] = []
    current: dict = {}
    for line in [*proc.stdout.splitlines(), ""]:
        if not line.strip():
            if current.get("path"):
                entries.append(current)
            current = {}
            continue
        if line.startswith("worktree "):
            current["path"] = line[9:].strip()
        elif line.startswith("branch "):
            current["branch"] = line[7:].removeprefix("refs/heads/")
        elif line == "detached":
            current["branch"] = "(detached)"
        elif line.startswith("prunable"):
            current["prunable"] = True

    linked: list[dict] = []
    for entry in entries:
        wt_path = Path(entry["path"])
        if wt_path.resolve() == root_resolved:
            continue
        exists = wt_path.is_dir()
        dirty = 0
        ahead = None
        if exists:
            st = _git(wt_path, "status", "--porcelain")
            if st.returncode == 0:
                dirty = len([ln for ln in st.stdout.splitlines() if ln.strip()])
            if base:
                rev = _git(wt_path, "rev-list", "--count", f"{base}..HEAD")
                if rev.returncode == 0 and rev.stdout.strip().isdigit():
                    ahead = int(rev.stdout.strip())
        linked.append(
            {
                "path": entry["path"],
                "branch": entry.get("branch", "(unknown)"),
                "exists": exists,
                "dirty_files": dirty,
                "ahead_of_base": ahead,
            }
        )
    return linked


def _inspect_branches(root: Path, base: str | None, now: float) -> list[dict]:
    if not base:
        return []
    proc = _git(
        root, "for-each-ref", "--format=%(refname:short)\t%(committerdate:unix)", "refs/heads"
    )
    if proc.returncode != 0:
        return []
    base_short = base.removeprefix("origin/")
    unmerged: list[dict] = []
    for line in proc.stdout.splitlines():
        parts = line.split("\t", 1)
        if len(parts) != 2:
            continue
        branch, ts_raw = parts
        if branch == base or branch == base_short:
            continue
        cnt = _git(root, "rev-list", "--count", f"{base}..{branch}")
        if cnt.returncode != 0 or not cnt.stdout.strip().isdigit():
            continue
        ahead = int(cnt.stdout.strip())
        if ahead == 0:
            continue
        try:
            age_days = round(max(0.0, (now - int(ts_raw)) / 86400), 1)
        except ValueError:
            age_days = 0.0
        unmerged.append({"branch": branch, "ahead": ahead, "age_days": age_days})
    return sorted(unmerged, key=lambda x: (-x["age_days"], -x["ahead"]))


def _print_human(report: dict) -> None:
    slop = report["slop_meter"]
    print(f"repo: {report['root']} (days={report['days']}, base={report['base'] or 'none'})")
    excl_note = f", excluded_commits={report['excluded_commits']}" if report["excludes"] else ""
    print(
        f"slop meter: commits={slop['commits']}{excl_note}, "
        f"reverts={slop['reverts']} ({slop['revert_rate']:.1%}), "
        f"same_day_fix_on_fix={slop['same_day_fix_on_fix']} ({slop['fix_on_fix_rate']:.1%})"
    )
    if slop["top_churn_files"]:
        print("top same-day fix-churn files:", slop["top_churn_files"])
    if slop["sample_reverts"]:
        print("sample reverts:", [f"{r['sha']} {r['subject']}" for r in slop["sample_reverts"]])
    if slop["sample_fix_on_fix"]:
        print(
            "sample same-day fix-on-fix:",
            [f"{r['sha']} {r['subject']}" for r in slop["sample_fix_on_fix"]],
        )
    wts = report["worktrees"]
    dirty_wts = sum(1 for w in wts if w["dirty_files"] > 0)
    ahead_wts = sum(1 for w in wts if (w["ahead_of_base"] or 0) > 0)
    print(f"linked worktrees: {len(wts)} (dirty={dirty_wts}, ahead_of_base={ahead_wts})")
    for w in wts[:8]:
        label = "/".join(Path(w["path"]).parts[-2:])
        print(
            f"  wt {label}: branch={w['branch']} "
            f"dirty={w['dirty_files']} ahead={w['ahead_of_base']}"
        )
    branches = report["unmerged_branches"]
    print(f"unmerged local branches ahead of base: {len(branches)}")
    for b in branches[:10]:
        print(f"  {b['branch']}: ahead={b['ahead']}, age_days={b['age_days']}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--root", default=".", help="Git repository root")
    parser.add_argument("--days", type=int, default=30, help="Lookback window in days")
    parser.add_argument("--base", default="", help="Base ref for ahead/unmerged checks")
    parser.add_argument(
        "--exclude",
        action="append",
        default=[],
        help="Path prefix or glob to exclude from commit slop metrics (repeatable)",
    )
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of text")
    args = parser.parse_args()

    root = Path(args.root).expanduser().resolve()
    if _git(root, "rev-parse", "--is-inside-work-tree").returncode != 0:
        print(f"error: {root} is not a git repository", file=sys.stderr)
        return 1

    base = _detect_base(root, args.base)
    commits, skipped = _parse_commits(root, args.days, args.exclude)
    report = {
        "root": str(root),
        "days": args.days,
        "base": base,
        "excludes": args.exclude,
        "excluded_commits": skipped,
        "slop_meter": _analyze_slop(commits),
        "worktrees": _inspect_worktrees(root, base),
        "unmerged_branches": _inspect_branches(root, base, time.time()),
    }
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        _print_human(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
