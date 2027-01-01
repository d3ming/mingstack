#!/usr/bin/env python3
"""
agents-md audit: find Claude Code instruction files that stop AGENTS.md
loading, GEMINI.md next to AGENTS.md, and directories with split CLAUDE.md +
GEMINI.md without AGENTS.md.

Under Claude Code's default instructionFiles setting (claude-md-or-agents-md),
a CLAUDE.md, .claude/CLAUDE.md or CLAUDE.local.md in the folder or any ancestor
counts as the project's own and AGENTS.md is not loaded (`~/.claude/CLAUDE.md`
does not count). Such a file that imports AGENTS.md (`@AGENTS.md`) is how
Claude gets it, so it is kept; it is redundant only under
claude-md-and-agents-md. GEMINI.md next to AGENTS.md splits instruction
ownership. Skips linked git worktrees and nested checkouts. Never edits files.

Output: one JSONL record per directory found, then a summary record.
Usage: python3 agents-md-audit.py [search_root ...]   (defaults to .)
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", ".tox", ".worktrees"}
CLAUDE_OWN = ("CLAUDE.md", ".claude/CLAUDE.md", "CLAUDE.local.md")
IMPORT = re.compile(r"(?<!\S)@([^\s`]+)")


def imports_agents(path: str, agents_md: str) -> bool:
    """True when `path` is, or `@`-imports, this AGENTS.md."""
    if os.path.realpath(path) == os.path.realpath(agents_md):
        return True
    try:
        text = Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False
    base = os.path.dirname(path)
    return any(
        os.path.realpath(os.path.join(base, os.path.expanduser(ref))) == os.path.realpath(agents_md)
        for ref in IMPORT.findall(text)
    )


def claude_files(directory: str, agents_md: str) -> list[dict]:
    """Claude Code's own instruction files in the folder and each ancestor."""
    here = Path(directory).resolve()
    home = Path.home().resolve()
    found = []
    for folder in (here, *here.parents):
        for name in CLAUDE_OWN:
            if folder == home and name == ".claude/CLAUDE.md":
                continue  # the user-level file does not count
            path = str(folder / name)
            if os.path.lexists(path):
                found.append(
                    {
                        "path": path,
                        "scope": "sibling" if folder == here else "ancestor",
                        "imports_agents": imports_agents(path, agents_md),
                    }
                )
    return found


def inspect_sibling(path: str, own: bool = False) -> tuple[str, dict]:
    """Return (status, extra_fields) for a sibling CLAUDE.md or GEMINI.md.

    For CLAUDE.md (`own`), whether it hides AGENTS.md is decided in check_dir
    from every Claude file; here it is only a wrapper or not.
    """
    if not os.path.lexists(path):
        return "ok", {}
    if os.path.islink(path):
        return "symlink", {"symlink_target": os.readlink(path)}
    try:
        content = Path(path).read_text(encoding="utf-8", errors="replace").strip()
    except OSError as exc:
        return "read_error", {"error": str(exc)}
    if own:
        return ("import_wrapper" if content == "@AGENTS.md" else "ok"), {}
    if content in ("", "@AGENTS.md"):
        return "redundant_wrapper", {}
    return "shadowing", {"preview": content[:120]}


def _fix_hint(kind: str, path: str, status: str, target_name: str = "AGENTS.md") -> str | None:
    if status == "ok":
        return None
    if status == "symlink":
        return f"Check the target, then remove the symlink {path}"
    if status == "read_error":
        return f"Fix permissions / read error on {path}"
    if status == "redundant_wrapper":
        return f"Delete {path}; read {target_name} natively"
    return f"Merge anything needed from {path} into {target_name}, then delete {kind}"


def check_dir(directory: str) -> dict:
    agents_md = os.path.join(directory, "AGENTS.md")
    claude_md = os.path.join(directory, "CLAUDE.md")
    gemini_md = os.path.join(directory, "GEMINI.md")
    has_agents = os.path.lexists(agents_md)

    claude_status, claude_meta = inspect_sibling(claude_md, own=True)
    gemini_status, gemini_meta = inspect_sibling(gemini_md)

    record: dict = {
        "directory": directory,
        "agents_md": agents_md if has_agents else None,
        "claude_md": claude_md,
        "claude_status": claude_status,
        "gemini_md": gemini_md,
        "gemini_status": gemini_status,
        "status": "ok",
        "fix": None,
    }

    if not has_agents:
        # Only reached when both CLAUDE.md and GEMINI.md exist without AGENTS.md.
        record["status"] = "split_instruction_files"
        record["fix"] = f"Consolidate {claude_md} and {gemini_md} into {agents_md}"
        if claude_meta:
            record["claude_meta"] = claude_meta
        if gemini_meta:
            record["gemini_meta"] = gemini_meta
        return record

    fixes: list[str] = []
    files = claude_files(directory, agents_md)
    record["claude_files"] = files
    if claude_status in ("ok", "import_wrapper") and files and not any(f["imports_agents"] for f in files):
        claude_status = record["claude_status"] = "shadowing"
        paths = ", ".join(f["path"] for f in files)
        fixes.append(
            f"Claude Code's default setting loads {paths} and skips {agents_md}; "
            "add @AGENTS.md to one of them, or remove them"
        )
    elif claude_status in ("symlink", "read_error"):
        fixes.append(_fix_hint("CLAUDE.md", claude_md, claude_status))
        for key in ("symlink_target", "error"):
            if key in claude_meta:
                record[key] = claude_meta[key]

    issues = [s for s in (claude_status, gemini_status) if s not in ("ok", "import_wrapper")]
    if issues:
        record["status"] = issues[0] if len(issues) == 1 else "multiple_issues"
    if gemini_status != "ok":
        fixes.append(_fix_hint("GEMINI.md", gemini_md, gemini_status) or "")
        if "preview" in gemini_meta:
            record["current_content_preview"] = gemini_meta["preview"]
        for key in ("symlink_target", "error"):
            if key in gemini_meta and key not in record:
                record[key] = gemini_meta[key]
    if fixes:
        record["fix"] = "; ".join(fixes)
    return record


def find_instruction_dirs(roots: list[str]) -> list[str]:
    found: list[str] = []
    for root in roots:
        root = os.path.expanduser(root)
        for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
            in_dot_claude = os.path.basename(dirpath) == ".claude"
            kept: list[str] = []
            for d in dirnames:
                if d in SKIP_DIRS or (in_dot_claude and d == "worktrees"):
                    continue
                if os.path.lexists(os.path.join(dirpath, d, ".git")):
                    continue
                kept.append(d)
            dirnames[:] = kept
            has_agents = "AGENTS.md" in filenames
            has_split = "CLAUDE.md" in filenames and "GEMINI.md" in filenames
            if has_agents or has_split:
                found.append(dirpath)
    return sorted(dict.fromkeys(found))


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(__doc__ or "").strip().split("\n\n")[0], epilog="Read-only; never edits files."
    )
    parser.add_argument("search_root", nargs="*", default=["."], help="folders to search (default .)")
    dirs = find_instruction_dirs(parser.parse_args().search_root)

    ok = 0
    issues = 0
    for directory in dirs:
        record = check_dir(directory)
        print(json.dumps(record))
        if record["status"] == "ok":
            ok += 1
        else:
            issues += 1

    print(json.dumps({"summary": True, "total": ok + issues, "ok": ok, "issues": issues}))


if __name__ == "__main__":
    main()
