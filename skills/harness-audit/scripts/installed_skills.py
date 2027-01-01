"""Tell the skills a repo installed from the skills it wrote.

`npx skills add` and similar installers put third-party skills under
`.agents/skills` and `.claude/skills`. They are not the repo's harness, so the
audit scripts leave them out. A skill folder there counts as installed when:

- it is a symlink, or the whole install folder is a symlink (the real files are
  counted where they live);
- `skills-lock.json` at the repo root names it; or
- git tracks none of its files (an install nobody committed).

Everything else under those folders, and every other skill folder
(`skills`, `.agent/skills`, and other repo-local skill folders), is the repo's own.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

INSTALL_DIRS = (".agents/skills", ".claude/skills")
LOCK_FILE = "skills-lock.json"


def _locked(root: Path) -> set[str]:
    try:
        skills = json.loads((root / LOCK_FILE).read_text()).get("skills", {})
    except (OSError, ValueError, AttributeError):
        return set()
    return set(skills) if isinstance(skills, dict) else set()


def _tracked(root: Path) -> set[str] | None:
    done = subprocess.run(
        ["git", "ls-files", "-z", "--", *INSTALL_DIRS],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    return set(done.stdout.split("\0")) - {""} if done.returncode == 0 else None


def installed_skill_dirs(root: Path) -> set[str]:
    """Repo-relative folders (posix) of installed skills, or of a whole install folder."""
    root = root.resolve()
    locked = _locked(root)
    tracked = _tracked(root)
    found: set[str] = set()
    for rel in INSTALL_DIRS:
        base = root / rel
        if base.is_symlink():
            found.add(rel)
        elif base.is_dir():
            for child in base.iterdir():
                if not child.is_dir():
                    continue
                path = f"{rel}/{child.name}"
                untracked = tracked is not None and not any(t.startswith(f"{path}/") for t in tracked)
                if child.is_symlink() or child.name in locked or untracked:
                    found.add(path)
    return found


def is_installed(rel: str, installed: set[str]) -> bool:
    """True when the repo-relative path is, or is under, an installed skill folder."""
    return any(rel == folder or rel.startswith(f"{folder}/") for folder in installed)
