#!/usr/bin/env python3
"""Fail when an architecture doc names paths, links or symbols the repo no longer has.

An ARCHITECTURE.md rots quietly: a module moves, a function is renamed, and the
map keeps pointing at it. This check reads the doc and verifies what it can
mechanically, against tracked files only (so a worktree sees what Git sees):

  path     a backticked token whose first segment is a tracked top-level entry
           (`src/cli.py`, `docs/`), or a bare file name with a source extension
           (`cli.py`, which passes when some tracked path ends with it)
  link     a relative markdown link that stays inside the repo ([x](docs/README.md)),
           including its #heading anchor when the target is markdown
  symbol   a backticked identifier with an underscore or inner capital
           (`resolve_paths`, `PathConfig`, `store.load_items`), found with
           `git grep -w` in non-markdown, non-JSON files; a dotted name is looked
           up in the module it names when that module exists
  diagram  a mermaid block with more than --max-nodes distinct nodes (too big to read)
  coverage a tracked top-level directory the doc never mentions (dot and
           underscore directories skipped; --ignore NAME to exempt one)

Skipped on purpose: home paths (~/...), globs, placeholders (<name>, YYYY),
tokens with spaces, URLs, ALL_CAPS names (environment variables, external
constants), single plain words, and anything inside fenced code blocks. It
cannot tell whether a sentence is true; that needs a reader. Exit 1 on findings.

Usage:
  arch-doc-check.py [--root REPO] [--doc ARCHITECTURE.md] [--max-nodes 15]
                    [--ignore NAME ...] [--json]
"""

from __future__ import annotations

import argparse
import json
import posixpath
import re
import subprocess
import sys
from pathlib import Path

FENCE_OPEN = re.compile(r"^(`{3,}|~{3,})\s*([\w-]*)")
CODE = re.compile(r"`([^`\n]+)`")
LINK = re.compile(r"\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
FILE_EXT = re.compile(r"\.(md|py|sh|ts|tsx|rs|go|toml|yaml|yml|json|txt|plist|rb|java|kt|swift)$")
SYMBOL = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)*$")
SKIP_MARKS = ("~", "<", ">", "*", "...", "YYYY", "$", "{", "}", "|", "=", "(", ")", "@", ":")
EDGE_TEXT = re.compile(r"(--|-\.|==)\s[^\"]*?\s(-->|\.->|==>|---)")
LABEL = re.compile(r"\[[^\]]*\]|\([^)]*\)|\{[^}]*\}|\"[^\"]*\"|\|[^|]*\|")
NODE_ID = re.compile(r"(?<![\w-])([A-Za-z][\w]*)(?![\w-])")
SEQUENCE_ACTOR = re.compile(r"^\s*(?:participant|actor)\s+(\w+)", re.MULTILINE)
SEQUENCE_ARROW = re.compile(r"^\s*(\w+)\s*[-=.x)>]+[+-]?\s*(\w+)\s*:", re.MULTILINE)
MERMAID_WORDS = {
    "flowchart", "graph", "subgraph", "end", "direction", "classDef", "class", "style",
    "linkStyle", "click", "LR", "RL", "TB", "BT", "TD", "o", "x",
}  # fmt: skip


def tracked_paths(root: Path) -> set[str]:
    listed = subprocess.run(
        ["git", "-C", str(root), "ls-files"], capture_output=True, text=True, check=False
    ).stdout.splitlines()
    paths = set(listed)
    for path in listed:
        parts = path.split("/")
        paths.update("/".join(parts[:end]) for end in range(1, len(parts)))
    return paths


def looks_like_path(token: str, top_level: set[str]) -> bool:
    if " " in token or "://" in token or any(mark in token for mark in SKIP_MARKS):
        return False
    if "/" in token:
        return token.strip("./").split("/", 1)[0] in top_level or token.startswith(("./", "../"))
    # Bare file names: `cli.py`, `RELEASE_NOTES.md`; not product names like `Next.js`.
    return bool(FILE_EXT.search(token)) and (not token[:1].isupper() or "_" in token)


def looks_like_symbol(token: str) -> bool:
    if not SYMBOL.match(token) or FILE_EXT.search(token):
        return False
    last = token.rsplit(".", 1)[-1]
    if last.isupper():
        return False
    return "_" in last.strip("_") or bool(re.search(r"[a-z][A-Z]", last))


def split_doc(text: str) -> tuple[list[tuple[int, str]], list[tuple[int, str]]]:
    """Return (prose lines, mermaid blocks) with 1-based line numbers."""
    prose: list[tuple[int, str]] = []
    mermaid: list[tuple[int, str]] = []
    marker = ""
    lang = ""
    start = 0
    block: list[str] = []
    for number, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if not marker:
            match = FENCE_OPEN.match(stripped)
            if match:
                marker, lang, start, block = match.group(1), match.group(2), number, []
            else:
                prose.append((number, line))
            continue
        if stripped.startswith(marker) and stripped.strip(marker[0]) == "":
            if lang == "mermaid":
                mermaid.append((start, "\n".join(block)))
            marker = ""
            continue
        block.append(line)
    return prose, mermaid


def resolve(token: str, doc_rel_dir: str) -> list[str]:
    """Candidate repo-relative paths for a token; empty when it leaves the repo."""
    token = token.split("#", 1)[0].split("?", 1)[0].rstrip("/")
    if not token:
        return ["."]
    if token.startswith("/"):
        bases = [token.lstrip("/")]
    else:
        bases = [token, posixpath.join(doc_rel_dir, token)]
    out = []
    for base in bases:
        norm = posixpath.normpath(base)
        if norm != ".." and not norm.startswith("../"):
            out.append(norm)
    return out


def path_exists(token: str, doc_rel_dir: str, tracked: set[str], suffix_ok: bool) -> bool:
    candidates = resolve(token, doc_rel_dir)
    if not candidates:
        return True  # outside the repo: not ours to check
    if any(c == "." or c in tracked for c in candidates):
        return True
    name = token.strip("/")
    return suffix_ok and any(path.endswith("/" + name) for path in tracked)


def heading_slugs(path: Path) -> set[str]:
    """GitHub-style anchors for a markdown file's headings."""
    slugs: set[str] = set()
    seen: dict[str, int] = {}
    in_fence = False
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if FENCE_OPEN.match(line.strip()):
            in_fence = not in_fence
            continue
        match = re.match(r"^#{1,6}\s+(.*?)\s*#*\s*$", line)
        if in_fence or not match:
            continue
        text = re.sub(r"[`*_\[\]]|\]\([^)]*\)", "", match.group(1)).lower()
        slug = re.sub(r"[^\w\- ]", "", text).replace(" ", "-")
        count = seen.get(slug, 0)
        seen[slug] = count + 1
        slugs.add(slug if count == 0 else f"{slug}-{count}")
    return slugs


def anchor_exists(root: Path, doc: Path, target: str, doc_rel_dir: str) -> bool:
    path_part, _, anchor = target.partition("#")
    if not anchor:
        return True
    if not path_part:
        file = doc
    else:
        candidates = resolve(path_part, doc_rel_dir)
        found = [root / c for c in candidates if (root / c).is_file()]
        if not found:
            return True  # the path check reports a missing file
        file = found[0]
    if file.suffix.lower() != ".md":
        return True
    return anchor.lower() in heading_slugs(file)


def symbol_exists(root: Path, symbol: str, tracked: set[str]) -> bool:
    parts = symbol.split(".")
    name = parts[-1]
    pathspecs = [":!*.md", ":!*.json"]
    if len(parts) > 1:
        module = parts[-2]
        modules = [p for p in tracked if posixpath.basename(p).split(".")[0] == module]
        modules = [p for p in modules if "." in posixpath.basename(p)]
        if modules:
            pathspecs = modules
    found = subprocess.run(
        ["git", "-C", str(root), "grep", "-q", "-w", "-I", "-e", name, "--", *pathspecs],
        capture_output=True,
        check=False,
    )
    return found.returncode == 0


def count_nodes(block: str) -> int:
    lines = block.strip().splitlines()
    if lines and lines[0].strip().startswith("sequenceDiagram"):
        return len(set(SEQUENCE_ACTOR.findall(block)) | {
            name for pair in SEQUENCE_ARROW.findall(block) for name in pair
        })  # fmt: skip
    nodes: set[str] = set()
    for line in lines[1:]:
        stripped = line.strip()
        if not stripped or stripped.startswith(("%%", "classDef", "style", "linkStyle", "click")):
            continue
        if stripped.startswith("subgraph"):
            continue
        bare = EDGE_TEXT.sub(" --> ", LABEL.sub(" ", stripped))
        nodes.update(NODE_ID.findall(bare))
    return len(nodes - MERMAID_WORDS)


def check(
    root: Path, doc: Path, max_nodes: int, ignore: set[str] | None = None
) -> list[dict[str, object]]:
    findings: list[dict[str, object]] = []
    text = doc.read_text(encoding="utf-8")
    prose, mermaid = split_doc(text)
    tracked = tracked_paths(root)
    top_level = {path.split("/", 1)[0] for path in tracked}
    try:
        doc_rel_dir = doc.resolve().parent.relative_to(root).as_posix()
    except ValueError:
        doc_rel_dir = "."
    seen: set[str] = set()
    for number, line in prose:
        for target in LINK.findall(line):
            if re.match(r"^[a-z][a-z+.-]*:", target):
                continue
            if f"link {target}" in seen:
                continue
            seen.add(f"link {target}")
            if not target.startswith("#") and not path_exists(
                target, doc_rel_dir, tracked, suffix_ok=False
            ):
                findings.append({"kind": "link", "line": number, "value": target})
            elif not anchor_exists(root, doc, target, doc_rel_dir):
                findings.append({"kind": "anchor", "line": number, "value": target})
        for token in CODE.findall(line):
            token = token.strip()
            if token in seen:
                continue
            seen.add(token)
            if looks_like_path(token, top_level):
                if not path_exists(token, doc_rel_dir, tracked, suffix_ok=True):
                    findings.append({"kind": "path", "line": number, "value": token})
            elif looks_like_symbol(token) and not symbol_exists(root, token, tracked):
                findings.append({"kind": "symbol", "line": number, "value": token})
    for start, block in mermaid:
        nodes = count_nodes(block)
        if nodes > max_nodes:
            findings.append(
                {"kind": "diagram", "line": start, "value": f"{nodes} nodes, limit {max_nodes}"}
            )
    top_dirs = {path.split("/", 1)[0] for path in tracked if "/" in path}
    for name in sorted(top_dirs - (ignore or set())):
        if name.startswith((".", "_")):
            continue
        if not re.search(rf"(?<![\w./-]){re.escape(name)}/", text):
            findings.append({"kind": "coverage", "line": 0, "value": f"{name}/"})
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=".", help="repository root")
    parser.add_argument("--doc", default="ARCHITECTURE.md", help="doc path, relative to root")
    parser.add_argument("--max-nodes", type=int, default=15)
    parser.add_argument("--ignore", action="append", default=[], help="top-level dir to skip")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    doc = root / args.doc
    if not doc.is_file():
        print(f"arch-doc-check: {args.doc} not found under {root}", file=sys.stderr)
        return 2
    findings = check(root, doc, args.max_nodes, set(args.ignore))
    if args.json:
        print(json.dumps({"doc": args.doc, "findings": findings}, indent=2))
    else:
        for item in findings:
            problem = {"diagram": "too large", "coverage": "not mentioned"}.get(
                str(item["kind"]), "not found"
            )
            print(f"{args.doc}:{item['line']}: {item['kind']} {problem}: {item['value']}")
        print(f"arch-doc-check: {len(findings)} finding(s) in {args.doc}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
