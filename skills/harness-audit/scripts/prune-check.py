#!/usr/bin/env python3
"""Check a harness prune branch for the breakage reviewers miss by reading.

Compares two commits of one repo through git objects only (read-only, works in a
worktree, needs no checkout) and prints what the prune broke or must justify:

  folder          every changed file, grouped by folder, with bytes removed. The
                  review gives each group a disposition, so none goes unchecked
  BROKEN link     a link or href in any tracked text file, or a path to a .md file
                  named in code, html or config, that resolved at --base and does
                  not at --head. A #anchor counts, checked against the target's
                  headings. OLD link: broken at --base too, in a changed .md file
  BROKEN citation a line naming a Markdown file and, in quotes, a heading that file
                  lost (a code comment citing `rules.md "Risk rate"`)
  BROKEN index    a record that still exists but lost its row in the README.md or
                  index.md of its decisions or adr folder
  CHECK claim     an added line that calls a Markdown file deleted, removed or
                  retired while a file of that name still exists
  CHECK source    any changed file that is not Markdown: deleted, added,
                  comment-only (Python compared by syntax tree without docstrings)
                  or code, with the files that name it. A comment-only edit still
                  changes the bytes a hash, seal or snapshot gate reads. Diffs of
                  up to 8 lines are printed, so a lowered size ceiling shows

Breakage present at both commits is left out, except as OLD. Data files (JSON,
JSONL, CSV, logs) are not read for links. --exclude GLOB (repeatable, `*` crosses
folders) drops sources and readers, like the triage's excludes. Exit 1 on any
BROKEN line; each CHECK line needs a written disposition in the review.

Usage:
  prune-check.py --root REPO --base REF [--head REF] [--exclude GLOB ...]
"""

from __future__ import annotations

import argparse
import ast
import fnmatch
import posixpath
import re
import subprocess
import sys
import urllib.parse
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path

MARKDOWN = (".md", ".mdx", ".markdown")
DATA = (".json", ".jsonl", ".ndjson", ".csv", ".tsv", ".log")
LINK = re.compile(r"\]\(\s*<?([^)\s>]+)|\b(?:href|src)=[\"']([^\"']+)[\"']")
BARE_MD = re.compile(r"(?<![\w/.-])((?:\.{1,2}/|[\w.-]+/)+[\w.-]+\.md(?:#[\w-]+)?)\b")
HEADING = re.compile(r"^#{1,6}\s+(.*?)\s*#*\s*$")
HTML_ID = re.compile(r"\b(?:id|name)=[\"']([^\"']+)[\"']")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
SKIP = re.compile(r"^(?:[a-z][\w+.-]*:|/|~|\$|\{|<)", re.I)
INDEX_DIR = re.compile(r"(^|/)(decisions?|adrs?|decision-records)$", re.I)
GONE = re.compile(r"\b(deleted|removed|retired)\b", re.I)
NAMED_FILE = re.compile(r"`([^`\s]+\.md)`|\]\(([^)\s#]+\.md)")
COMMENT = ("#", "//", "/*", "*", "*/", "<!--", "-->", "--", ";", "%")
QUOTES = ('"{}"', "'{}'", "“{}”", "‘{}’", "`{}`")
SHORT_DIFF = 8
NEAR = 40  # characters between "deleted" and the file it names

Change = tuple[str, str, str]  # status letter, old path, new path


class Repo:
    def __init__(self, root: Path, exclude: list[str]) -> None:
        self.root = root
        self.exclude = exclude
        self.batch: subprocess.Popen[bytes] | None = None

    def git(self, *args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=self.root, check=True, capture_output=True, text=True
        ).stdout

    def excluded(self, path: str) -> bool:
        return path.endswith(DATA) or any(fnmatch.fnmatch(path, g) for g in self.exclude)

    @cache
    def files(self, ref: str) -> frozenset[str]:
        return frozenset(self.git("ls-tree", "-r", "-z", "--name-only", ref).split("\0")) - {""}

    @cache
    def dirs(self, ref: str) -> frozenset[str]:
        out = {""}
        for path in self.files(ref):
            while path := posixpath.dirname(path):
                out.add(path)
        return frozenset(out)

    @cache
    def text(self, ref: str, path: str) -> str | None:
        """File text at ref through one `git cat-file --batch`; None when absent or binary."""
        if path not in self.files(ref):
            return None
        if self.batch is None:
            cmd = ["git", "cat-file", "--batch"]
            self.batch = subprocess.Popen(cmd, cwd=self.root, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        assert self.batch.stdin and self.batch.stdout
        self.batch.stdin.write(f"{ref}:{path}\n".encode())
        self.batch.stdin.flush()
        header = self.batch.stdout.readline().split()
        if len(header) < 3 or header[1] != b"blob":
            return None
        data = self.batch.stdout.read(int(header[2]) + 1)[:-1]
        return None if b"\0" in data[:8000] else data.decode("utf-8", "replace")

    def grep(self, ref: str, needles: set[str], *flags: str) -> list[str]:
        """Rows (`path` with -l, `path:line:text` with -n) at ref containing any needle."""
        if not needles:
            return []
        args = ["git", "grep", "-I", "-F", *flags]
        for needle in sorted(needles):
            args += ["-e", needle]
        result = subprocess.run([*args, ref], cwd=self.root, capture_output=True, text=True)
        rows = [row.split(":", 1)[1] for row in result.stdout.splitlines()]  # drop "ref:"
        return [row for row in rows if not self.excluded(row.split(":", 1)[0])]


def headings(text: str) -> list[str]:
    out, fenced = [], False
    for line in text.splitlines():
        if FENCE.match(line):
            fenced = not fenced
        elif not fenced and (match := HEADING.match(line)):
            out.append(match.group(1))
    return out


def anchors(text: str) -> set[str]:
    """GitHub heading anchors, plus explicit id= and name= anchors."""
    seen: Counter[str] = Counter()
    out = {a.lower() for a in HTML_ID.findall(text)}
    for heading in headings(text):
        plain = re.sub(r"\]\([^)]*\)|[`*_\[\]]", "", heading).strip().lower()
        slug = re.sub(r"[^\w\- ]", "", plain).replace(" ", "-")
        out.add(slug if not seen[slug] else f"{slug}-{seen[slug]}")
        seen[slug] += 1
    return out


def references(path: str, text: str) -> list[tuple[int, str]]:
    """(line, target) for links in any file, and bare .md paths outside Markdown."""
    out, fenced, markdown = [], False, path.endswith(MARKDOWN)
    for number, line in enumerate(text.splitlines(), 1):
        if markdown and FENCE.match(line):
            fenced = not fenced
            continue
        if fenced:
            continue
        found = [a or b for a, b in LINK.findall(line)]
        if not markdown:
            found += BARE_MD.findall(line)
        out += [(number, t) for t in dict.fromkeys(found) if not SKIP.match(t) and "*" not in t]
    return out


def resolve(repo: Repo, ref: str, src: str, target: str) -> str | None:
    """Why `target`, written in `src`, fails at `ref`; None when it resolves or leaves the repo."""
    raw, _, anchor = urllib.parse.unquote(target).partition("#")
    raw = raw.split("?", 1)[0].rstrip("/")
    found = src
    if raw:
        options = [posixpath.normpath(posixpath.join(posixpath.dirname(src), raw)), posixpath.normpath(raw)]
        options = [o for o in options if o != ".." and not o.startswith("../")]
        hits = [o for o in options if o in repo.files(ref) or o in repo.dirs(ref)]
        if not hits:
            return "missing file" if options else None
        found = hits[0]
    if anchor and found.endswith(MARKDOWN):
        text = repo.text(ref, found)
        if text is not None and anchor.lower() not in anchors(text):
            return "missing anchor"
    return None


def changes(repo: Repo, base: str, head: str) -> list[Change]:
    out = []
    for line in repo.git("diff", "--name-status", "-M", base, head).splitlines():
        status, *paths = line.split("\t")
        out.append((status[0], paths[0], paths[-1]))
    return out


def folder_groups(repo: Repo, base: str, head: str, changed: list[Change]) -> list[str]:
    groups: dict[str, Counter[str]] = defaultdict(Counter)
    for status, old, new in changed:
        group = groups[posixpath.dirname(old if status == "D" else new) or "(root)"]
        group[status] += 1
        before = 0 if status == "A" else len((repo.text(base, old) or "").encode())
        after = 0 if status == "D" else len((repo.text(head, new) or "").encode())
        group["bytes"] += after - before
    names = (("D", "deleted"), ("M", "changed"), ("R", "renamed"), ("A", "added"))
    return [
        f"folder {folder}: {', '.join(f'{c[k]} {name}' for k, name in names if c[k])}; {c['bytes']:+d} bytes"
        for folder, c in sorted(groups.items())
    ]


def broken_links(repo: Repo, base: str, head: str, changed: list[Change]) -> list[str]:
    """New breakage first, then OLD breakage in files the prune edited."""
    edited = {new for s, _, new in changed if s != "D"}
    touched = {posixpath.basename(old) for s, old, _ in changed if s in "DMR" and old.endswith(MARKDOWN)}
    new_lines, old_lines = [], []
    for src in sorted(edited | set(repo.grep(head, touched, "-l"))):
        text = repo.text(head, src)
        if text is None or repo.excluded(src):
            continue
        for number, target in references(src, text):
            why = resolve(repo, head, src, target)
            if not why:
                continue
            if resolve(repo, base, src, target) is None:
                new_lines.append(f"BROKEN link {src}:{number}: {target} ({why})")
            elif src in edited and src.endswith(MARKDOWN):
                old_lines.append(f"OLD link {src}:{number}: {target} ({why})")
    return new_lines + old_lines


def broken_citations(repo: Repo, base: str, head: str, changed: list[Change]) -> list[str]:
    lost: dict[str, set[str]] = {}
    for status, old, new in changed:
        if status in "DMR" and old.endswith(MARKDOWN):
            kept = set() if status == "D" else {h.lower() for h in headings(repo.text(head, new) or "")}
            gone = {h for h in headings(repo.text(base, old) or "") if h.lower() not in kept}
            if gone:
                lost[old] = gone
    out = []
    for row in repo.grep(head, {posixpath.basename(p) for p in lost}, "-n"):
        src, number, line = row.split(":", 2)
        low = line.lower()
        for doc, gone in lost.items():
            if src == doc or posixpath.basename(doc).lower() not in low:
                continue
            for heading in sorted(gone):
                if any(q.format(heading.lower()) in low for q in QUOTES):
                    out.append(f'BROKEN citation {src}:{number}: {doc} no longer has "{heading}"')
    return out


def listed(repo: Repo, ref: str, index: str) -> set[str]:
    text = repo.text(ref, index) or ""
    folder = posixpath.dirname(index)
    linked = {posixpath.normpath(posixpath.join(folder, t.split("#")[0])) for _, t in references(index, text)}
    return linked | {posixpath.join(folder, name) for name in re.findall(r"[\w.-]+\.md", text)}


def broken_indexes(repo: Repo, base: str, head: str) -> list[str]:
    out = []
    for index in sorted(repo.files(head)):
        folder, name = posixpath.split(index)
        if name.lower() not in ("readme.md", "index.md") or not INDEX_DIR.search(folder):
            continue
        now, then = listed(repo, head, index), listed(repo, base, index)
        for record in sorted(repo.files(head)):
            if posixpath.dirname(record) == folder and record in then - now and record != index:
                out.append(f"BROKEN index {index}: no longer lists {record}, which still exists")
    return out


def false_claims(repo: Repo, base: str, head: str, changed: list[Change]) -> list[str]:
    by_name: dict[str, list[str]] = defaultdict(list)
    for path in repo.files(head):
        by_name[posixpath.basename(path)].append(path)
    out = []
    for status, _, new in changed:
        if status == "D" or not new.endswith(MARKDOWN):
            continue
        number = 0
        for line in repo.git("diff", "-U0", base, head, "--", new).splitlines():
            if hunk := re.match(r"@@ -\S+ \+(\d+)", line):
                number = int(hunk.group(1)) - 1
                continue
            if not line.startswith("+") or line.startswith("+++"):
                continue
            number += 1
            prose = re.sub(r"\]\([^)]*\)", lambda m: " " * len(m.group()), line)  # not link targets
            words = list(GONE.finditer(prose))
            for match in NAMED_FILE.finditer(line):
                name = match.group(1) or match.group(2)
                word = next((w for w in words if abs(w.start() - match.start()) <= NEAR), None)
                if word is None:
                    continue
                options = [posixpath.normpath(posixpath.join(posixpath.dirname(new), name)), name]
                hits = sorted({o for o in options if o in repo.files(head)}) or by_name.get(posixpath.basename(name), [])
                claim = f"CHECK claim {new}:{number}: calls {name} {word.group(1)}, but {hits[0] if hits else ''} exists"
                if len(hits) == 1 and claim not in out:
                    out.append(claim)
    return out


def python_shape(text: str) -> str | None:
    """The syntax tree with docstrings blanked: equal shapes mean only comments or docstrings changed."""
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return None
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if isinstance(body, list) and body and isinstance(body[0], ast.Expr):
            value = body[0].value
            if isinstance(value, ast.Constant) and isinstance(value.value, str):
                body[0] = ast.Pass()
    return ast.dump(tree)


def source_edits(repo: Repo, base: str, head: str, changed: list[Change]) -> list[str]:
    out = []
    for status, old, new in changed:
        if old.endswith(MARKDOWN) and new.endswith(MARKDOWN):
            continue
        diff = repo.git("diff", "-U0", base, head, "--", old, new).splitlines()
        lines = [d for d in diff if d[:1] in "+-" and not d.startswith(("+++", "---"))]
        if status in "AD":
            kind = "added" if status == "A" else "deleted"
        elif new.endswith(".py"):
            before = python_shape(repo.text(base, old) or "")
            kind = "comment-only" if before is not None and before == python_shape(repo.text(head, new) or "") else "code"
        else:
            quiet = all(not d[1:].strip() or d[1:].strip().startswith(COMMENT) for d in lines)
            kind = "comment-only" if quiet else "code"
        named = ""
        if status != "D":
            readers = sorted(set(repo.grep(head, {posixpath.basename(new)}, "-l")) - {new})
            readers = [r for r in readers if not r.endswith(MARKDOWN)]
            more = f" and {len(readers) - 3} more" if len(readers) > 3 else ""
            named = f"; named by {', '.join(readers[:3])}{more}" if readers else ""
        out.append(f"CHECK source {new}: {kind}, {len(lines)} changed lines{named}")
        if status not in "AD" and len(lines) <= SHORT_DIFF:
            out += [f"    {d}" for d in lines]
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--base", required=True, help="the commit the prune started from")
    parser.add_argument("--head", default="HEAD", help="the prune's head (default HEAD)")
    parser.add_argument("--exclude", action="append", default=[], help="glob to leave out, repeatable")
    args = parser.parse_args(argv)
    repo = Repo(args.root.resolve(), args.exclude)
    base = repo.git("rev-parse", "--verify", args.base + "^{commit}").strip()
    head = repo.git("rev-parse", "--verify", args.head + "^{commit}").strip()
    changed = changes(repo, base, head)
    links = broken_links(repo, base, head, changed)
    broken = [x for x in links if x.startswith("BROKEN")]
    broken += broken_citations(repo, base, head, changed) + broken_indexes(repo, base, head)
    old = [x for x in links if x.startswith("OLD")]
    claims = false_claims(repo, base, head, changed)
    sources = source_edits(repo, base, head, changed)
    print(f"prune-check {base[:10]}..{head[:10]}: {len(changed)} changed files")
    for line in folder_groups(repo, base, head, changed) + broken + old + claims + sources:
        print(line)
    edits = sum(1 for line in sources if line.startswith("CHECK"))
    print(f"{len(broken)} broken, {len(old)} old; to justify: {len(claims)} claims, {edits} source edits")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
