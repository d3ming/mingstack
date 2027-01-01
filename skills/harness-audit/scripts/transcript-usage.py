#!/usr/bin/env python3
"""Usage, errors, compactions, and context-bloat metrics across Claude Code, Codex, and Antigravity.

    python3 transcript-usage.py ~/.claude/projects/-Users-me-projects-repo* [--since 2026-11-01]
    python3 transcript-usage.py --project /path/to/my-repo [--since 2026-11-01] [--hosts claude,codex,agy]

Positional arguments are Claude Code project folders (reads *.jsonl and
<session>/subagents/*.jsonl). Pass --project <repo path> to auto-discover
sessions across Claude Code, Codex (~/.codex/sessions, including .jsonl.zst
rollouts, which need Python 3.14+), and Antigravity. Only sessions started in
that repo's main checkout or one of its worktrees count, so a repo named `app`
does not read another project's sessions. The report lists the folders and
files it read. A Codex child session's replay of its parent's turns is not
counted.
"""

from __future__ import annotations

import argparse
import collections
import datetime as dt
import fnmatch
import glob
import json
import os
import re
import statistics
import subprocess
import sys
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from installed_skills import installed_skill_dirs, is_installed  # noqa: E402

try:
    from compression import zstd
except ImportError:  # Python before 3.14
    zstd = None

NOISE = re.compile(r"(/[\w.@~-]+)+|\b[0-9a-f]{8,}\b|\d+")
SKILL_FILE = r"skills/(?P<skill>[a-z0-9-]+)/SKILL\.md"
SKILL_PATH_RE = re.compile(
    rf"(?<![\w./@~$+-])(?P<path>(?:[\w.@~$+-]*/)*{SKILL_FILE})(?![\w./@~$+-])"
)
SKILL_PATH_END_RE = re.compile(rf"(?:^|/){SKILL_FILE}$")
MD_PATH_RE = re.compile(r"[\w.@~$+/-]*[\w-]\.md\b")
CODEX_ERR_RE = re.compile(
    r"(?:^|\n)(?:Exit code|Process exited with code|Command exited with code):\s*[1-9]|"
    r"Execution error:|Sandbox\s*\([^)]*denied|rejected by",
    re.IGNORECASE,
)
AGY_ERR_RE = re.compile(
    r"^(Command exited with code [1-9]\d*|Encountered error in step execution:.*)$",
    re.MULTILINE,
)
LARGE_OUTPUT_CHARS = 20_000
REPEATED_READ_THRESHOLD = 3
UNKNOWN_CODEX_CONTEXT = ("unknown", "unknown")
LISTED_SESSIONS = 10


@dataclass
class UsageStats:
    sessions: collections.Counter[str] = field(default_factory=collections.Counter)
    tools: collections.Counter[str] = field(default_factory=collections.Counter)
    skill_invocations: collections.Counter[tuple[str, str]] = field(
        default_factory=collections.Counter
    )
    skill_read_requests: collections.Counter[tuple[str, str]] = field(
        default_factory=collections.Counter
    )
    skill_path_mentions: collections.Counter[tuple[str, str]] = field(
        default_factory=collections.Counter
    )
    codex_call_contexts: collections.Counter[tuple[str, str]] = field(
        default_factory=collections.Counter
    )
    agents: collections.Counter[tuple[str, str]] = field(default_factory=collections.Counter)
    codex_children: collections.Counter[tuple[str, str, str]] = field(
        default_factory=collections.Counter
    )
    errors: collections.Counter[str] = field(default_factory=collections.Counter)
    error_files: dict[str, set[str]] = field(default_factory=lambda: collections.defaultdict(set))
    start_tokens: dict[str, list[int]] = field(
        default_factory=lambda: collections.defaultdict(list)
    )
    compactions: collections.Counter[str] = field(default_factory=collections.Counter)
    output_chars_by_tool: collections.Counter[str] = field(default_factory=collections.Counter)
    oversized_outputs: list[tuple[int, str, str]] = field(default_factory=list)
    md_mentions: collections.Counter[str] = field(default_factory=collections.Counter)
    repeated_reads: collections.Counter[str] = field(default_factory=collections.Counter)
    skipped: collections.Counter[str] = field(default_factory=collections.Counter)
    read: dict[str, list[str]] = field(default_factory=lambda: collections.defaultdict(list))
    first_day: str = "9999"
    last_day: str = ""

    def note_day(self, ts: str) -> None:
        day = ts[:10]
        if len(day) == 10 and day[0:2] == "20":
            self.first_day = min(self.first_day, day)
            self.last_day = max(self.last_day, day)

    def note_error(self, text: str, path: str) -> None:
        first_line = (text.strip().splitlines() or [""])[0]
        head = NOISE.sub("#", first_line)[:110]
        self.errors[head] += 1
        self.error_files[head].add(path)

    def note_output(self, tool: str, text: str, session_path: str) -> None:
        size = len(text)
        self.output_chars_by_tool[tool] += size
        if size > LARGE_OUTPUT_CHARS:
            self.oversized_outputs.append((size, tool, os.path.basename(session_path)))

    def note_skill_evidence(
        self,
        host: str,
        inputs: tuple[object, ...],
        *,
        invocation: object = None,
        read_path: str = "",
    ) -> None:
        if isinstance(invocation, str) and invocation.strip():
            self.skill_invocations[host, invocation.strip()] += 1
        if match := SKILL_PATH_END_RE.search(read_path):
            self.skill_read_requests[host, match["skill"]] += 1

        paths = {
            match["path"]: match["skill"]
            for value in _input_strings(inputs)
            if value != read_path
            for match in SKILL_PATH_RE.finditer(value)
        }
        paths.pop(read_path, None)
        for skill in paths.values():
            self.skill_path_mentions[host, skill] += 1
        self.md_mentions.update(
            {m for value in _input_strings(inputs) for m in MD_PATH_RE.findall(value)}
        )


def _since_cutoff(since: str) -> float:
    if not since:
        return 0.0
    try:
        return dt.datetime.fromisoformat(since[:10]).timestamp() - 86400
    except ValueError:
        return 0.0


def _recent(path: str, cut: float) -> bool:
    if cut <= 0:
        return True
    try:
        return os.path.getmtime(path) >= cut
    except OSError:
        return True


def _input_strings(value: object) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, item in value.items():
            yield from _input_strings(key)
            yield from _input_strings(item)
    elif isinstance(value, (tuple, list)):
        for item in value:
            yield from _input_strings(item)


def _open_text(path: str):
    """Open a transcript for reading, decompressing .zst."""
    opener = zstd.open if path.endswith(".zst") else open
    return opener(path, "rt", errors="ignore")


def _object_args(value: object) -> dict:
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except ValueError:
            return {}
    return value if isinstance(value, dict) else {}


@dataclass(frozen=True)
class Repo:
    """One repo as its sessions record it: the main checkout and its worktrees."""

    main: str
    roots: tuple[str, ...]  # the main checkout and the linked worktrees git lists
    trees: tuple[str, ...]  # globs for worktrees git no longer lists, where the hosts make them

    def contains(self, path: str) -> bool:
        """True when `path` is one of the repo's checkouts or inside one."""
        return any(path == r or path.startswith(r + "/") for r in self.roots) or any(
            fnmatch.fnmatchcase(path, g) or fnmatch.fnmatchcase(path, g + "/*") for g in self.trees
        )

    def claude_folder(self, name: str) -> bool:
        """True when a ~/.claude/projects folder is exactly the folder of one of the repo's checkouts."""
        return name in {_slug(r) for r in self.roots} or any(
            fnmatch.fnmatchcase(name, _slug(g)) or fnmatch.fnmatchcase(name, _slug(g) + "-*")
            for g in self.trees
        )

    def path_regex(self, then: str = r"""(?=[/"'\s\\]|$)""") -> str:
        """Regex for the repo's checkouts as absolute paths in tool input, then `then`."""
        trees = (re.escape(g).replace(r"\*", r"""[^/"'\s\\]+""") for g in self.trees)
        return "(?:" + "|".join([*map(re.escape, self.roots), *trees]) + ")" + then


def _slug(path: str) -> str:
    """Claude Code names a project's folder after its path: every character but a letter, digit or - becomes -."""
    return re.sub(r"[^A-Za-z0-9*-]", "-", path)


def repo_for(path: str) -> Repo:
    """The repo whose main checkout or worktree is at `path`; a plain folder stands for itself."""
    top = os.path.realpath(os.path.expanduser(path))
    if not os.path.isdir(top):
        raise ValueError(f"--project takes the repo's path; not a folder: {path}")
    try:
        main = main_checkout_path(top)
        listing = subprocess.run(
            ["git", "worktree", "list", "--porcelain"], cwd=main, capture_output=True, text=True, check=True
        ).stdout
    except (subprocess.CalledProcessError, OSError):
        main, listing = top, ""
    linked = {os.path.realpath(line[9:]) for line in listing.splitlines() if line.startswith("worktree ")}
    name = os.path.basename(main)
    trees = (  # Common linked-worktree layouts across Claude Code, Codex, and local scripts
        os.path.join(main, ".claude", "worktrees", "*"),
        os.path.join(main, ".worktrees", "*"),
        os.path.expanduser(f"~/.codex/worktrees/*/{name}"),
    )
    return Repo(main, (main, *sorted(linked - {main})), trees)


def _discover_claude(folders: list[str], repo: Repo | None, cut: float) -> list[str]:
    dirs: list[str] = []
    for folder in folders:
        expanded = glob.glob(os.path.expanduser(folder))
        dirs.extend(expanded or [os.path.expanduser(folder)])
    if repo:
        base = os.path.expanduser("~/.claude/projects")
        if os.path.isdir(base):
            dirs.extend(os.path.join(base, e) for e in sorted(os.listdir(base)) if repo.claude_folder(e))
    files = {
        f
        for d in dirs
        for f in glob.glob(os.path.join(d, "*.jsonl"))
        + glob.glob(os.path.join(d, "*", "subagents", "*.jsonl"))
        if _recent(f, cut)
    }
    return sorted(files)


def _discover_codex(repo: Repo, cut: float, stats: UsageStats) -> list[str]:
    files: list[str] = []
    seen: set[str] = set()
    pattern = os.path.expanduser("~/.codex/sessions/**/*.jsonl*")
    for path in sorted(glob.iglob(pattern, recursive=True)):
        if not path.endswith((".jsonl", ".jsonl.zst")) or not _recent(path, cut):
            continue
        if path.endswith(".zst") and zstd is None:
            stats.skipped["codex .zst rollouts (needs Python 3.14+)"] += 1
            continue
        try:
            with _open_text(path) as fh:
                first = fh.readline()
            meta = json.loads(first).get("payload") or {}
        except (OSError, ValueError):
            continue
        if not repo.contains(meta.get("cwd") or ""):
            continue
        # A rollout can exist both plain and compressed while the host compresses it.
        if (session_id := str(meta.get("id") or path)) not in seen:
            seen.add(session_id)
            files.append(path)
    return files


def _discover_agy(repo: Repo, cut: float, shared: tuple[str, ...]) -> list[str]:
    candidates = glob.glob(
        os.path.expanduser("~/.gemini/antigravity/brain/*/.system_generated/logs/transcript.jsonl")
    )
    matched: list[str] = []
    # Count the repo's absolute paths in tool calls against its siblings', and ignore
    # cross-repo reads of its skills and --shared-path trees.
    proj_pat = re.compile(repo.path_regex())
    parent = os.path.dirname(repo.main)
    sibling_pat = re.compile(re.escape(parent) + r"/([A-Za-z0-9._-]+)")
    own_names = {os.path.basename(r) for r in repo.roots}
    shared_dirs = "|".join([r"""(?:[^"'\s]*/)?skills/""", *(re.escape(s.strip("/") + "/") for s in shared)])
    shared_pat = re.compile(f"{repo.path_regex('/')}(?:{shared_dirs})")
    for path in candidates:
        if not _recent(path, cut):
            continue
        hits = 0
        repo_counts: collections.Counter[str] = collections.Counter()
        try:
            with open(path, errors="ignore") as fh:
                for line in fh:
                    if '"tool_calls"' not in line:
                        continue
                    try:
                        entry = json.loads(line)
                    except ValueError:
                        continue
                    for tc in entry.get("tool_calls") or []:
                        blob = json.dumps(tc.get("args") or {}) if isinstance(tc, dict) else ""
                        if not shared_pat.search(blob):
                            for rm in sibling_pat.finditer(blob):
                                repo_counts[rm.group(1)] += 1
                            if proj_pat.search(blob):
                                hits += 1
        except OSError:
            continue
        top_other = max((c for r, c in repo_counts.items() if r not in own_names), default=0)
        if hits > 0 and hits >= top_other:
            matched.append(path)
    return sorted(matched)


def _parse_claude(files: list[str], since: str, stats: UsageStats) -> None:
    for path in files:
        is_sub = "/subagents/" in path
        stats.sessions["claude:sub" if is_sub else "claude:main"] += 1
        started = False
        tool_by_id: dict[str, str] = {}
        reads: collections.Counter[str] = collections.Counter()
        for line in open(path, errors="ignore"):
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            ts = entry.get("timestamp") or ""
            if since and ts and ts[:10] < since[:10]:
                continue
            if ts:
                stats.note_day(ts)
            if entry.get("type") == "user" and "This session is being continued" in line[:3000]:
                stats.compactions["claude"] += 1
            msg = entry.get("message") or {}
            content = msg.get("content")
            if not isinstance(content, list):
                content = []
            if entry.get("type") == "assistant":
                usage = msg.get("usage") or {}
                if usage and not started:
                    key = "claude:sub" if is_sub else "claude:main"
                    stats.start_tokens[key].append(
                        sum(
                            usage.get(k, 0)
                            for k in (
                                "input_tokens",
                                "cache_creation_input_tokens",
                                "cache_read_input_tokens",
                            )
                        )
                    )
                    started = True
                for item in content:
                    if not isinstance(item, dict) or item.get("type") != "tool_use":
                        continue
                    tname = item.get("name") or "unknown"
                    stats.tools[tname] += 1
                    if item.get("id"):
                        tool_by_id[str(item["id"])] = tname
                    inp = _object_args(item.get("input"))
                    read_path = inp.get("file_path") if tname == "Read" else None
                    read_path = read_path if isinstance(read_path, str) else ""
                    if read_path:
                        reads[read_path] += 1
                    stats.note_skill_evidence(
                        "claude",
                        (inp,),
                        invocation=inp.get("skill") if tname == "Skill" else None,
                        read_path=read_path,
                    )
                    if tname in ("Agent", "Task"):
                        stats.agents[
                            (
                                str(inp.get("subagent_type") or "general-purpose"),
                                str(inp.get("model") or "default"),
                            )
                        ] += 1
            for item in content:
                if not isinstance(item, dict) or item.get("type") != "tool_result":
                    continue
                raw = item.get("content")
                text = raw if isinstance(raw, str) else json.dumps(raw)
                tname = tool_by_id.get(str(item.get("tool_use_id") or ""), "claude_tool")
                stats.note_output(tname, text, path)
                if item.get("is_error"):
                    stats.note_error(text, path)
        for fp, count in reads.items():
            if count >= REPEATED_READ_THRESHOLD:
                stats.repeated_reads[fp] += count


def _codex_output_text(raw: object) -> str:
    if isinstance(raw, str):
        return raw
    if isinstance(raw, list):
        parts = [
            x.get("text", "") for x in raw if isinstance(x, dict) and isinstance(x.get("text"), str)
        ]
        if parts:
            return "\n".join(parts)
    return json.dumps(raw)


def _parse_codex(files: list[str], since: str, stats: UsageStats) -> None:
    for path in files:
        stats.sessions["codex"] += 1
        call_by_id: dict[str, str] = {}
        turn_context = UNKNOWN_CODEX_CONTEXT
        context_turn_id = None
        child_role = ""
        child_context = UNKNOWN_CODEX_CONTEXT
        first_meta = True
        replaying = False  # a child's records before its first settings event are its parent's
        for line in _open_text(path):
            entry = _object_args(line)
            etype = entry.get("type")
            payload = entry.get("payload")
            if not etype or not isinstance(payload, dict):
                # A damaged record may have been a turn boundary.
                turn_context = UNKNOWN_CODEX_CONTEXT
                context_turn_id = None
                continue
            ptype = payload.get("type")
            if etype == "event_msg" and ptype == "thread_settings_applied":
                replaying = False
            if (
                etype == "event_msg" and ptype in ("task_started", "task_complete", "turn_aborted")
            ) or (payload.get("turn_id") and payload["turn_id"] != context_turn_id):
                turn_context = UNKNOWN_CODEX_CONTEXT
                context_turn_id = None
            if etype == "session_meta" and first_meta:
                first_meta = False
                source = payload.get("source")
                replaying = isinstance(source, dict) or bool(payload.get("parent_thread_id"))
                subagent = source.get("subagent") if isinstance(source, dict) else None
                spawn = subagent.get("thread_spawn") if isinstance(subagent, dict) else None
                if isinstance(spawn, dict):
                    child_role = str(
                        spawn.get("agent_role") or payload.get("agent_role") or "default"
                    )
            if etype == "turn_context":
                model = payload.get("model")
                effort = payload.get("effort") or payload.get("reasoning_effort")
                turn_context = (
                    model if isinstance(model, str) and model.strip() else "unknown",
                    effort if isinstance(effort, str) and effort.strip() else "unknown",
                )
                context_turn_id = payload.get("turn_id")
                if child_role:
                    child_context = turn_context
            if replaying:
                continue

            ts = entry.get("timestamp") or ""
            if since and ts and ts[:10] < since[:10]:
                continue
            if ts:
                stats.note_day(ts)
            if etype == "compacted" or ptype == "context_compacted":
                stats.compactions["codex"] += 1
            if etype != "response_item":
                continue
            if ptype in ("function_call", "custom_tool_call"):
                tname = str(payload.get("name") or ptype)
                stats.tools[tname] += 1
                stats.codex_call_contexts[turn_context] += 1
                if payload.get("call_id"):
                    call_by_id[str(payload["call_id"])] = tname
                arguments = payload.get("arguments")
                custom_input = payload.get("input")
                args = _object_args(arguments)
                read_path = (
                    (args.get("file_path") or args.get("path")) if tname == "read_file" else None
                )
                stats.note_skill_evidence(
                    "codex",
                    (args or arguments, custom_input),
                    read_path=read_path if isinstance(read_path, str) else "",
                )
                if tname == "spawn_agent":
                    stats.agents[
                        (
                            str(args.get("agent_type") or args.get("role") or "codex"),
                            str(args.get("model") or "default"),
                        )
                    ] += 1
            elif ptype in ("function_call_output", "custom_tool_call_output"):
                text = _codex_output_text(payload.get("output"))
                tname = call_by_id.get(str(payload.get("call_id") or ""), ptype)
                stats.note_output(tname, text, path)
                if CODEX_ERR_RE.search(text):
                    stats.note_error(text, path)
        if child_role:
            # A child replays its parent's turn first; its last context is its own.
            stats.codex_children[(child_role, *child_context)] += 1


def _parse_agy(files: list[str], since: str, stats: UsageStats) -> None:
    for path in files:
        stats.sessions["agy"] += 1
        started = False
        reads: collections.Counter[str] = collections.Counter()
        for line in open(path, errors="ignore"):
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            ts = entry.get("created_at") or ""
            if since and ts and ts[:10] < since[:10]:
                continue
            if ts:
                stats.note_day(ts)
            etype = entry.get("type")
            if etype == "SYSTEM_MESSAGE" and "<CONTEXT_SUMMARY>" in str(entry.get("content") or ""):
                stats.compactions["agy"] += 1
            elif etype == "PLANNER_RESPONSE":
                if not started and entry.get("input_tokens") is not None:
                    try:
                        total = int(entry.get("input_tokens") or 0) + int(
                            entry.get("cache_read_tokens") or 0
                        )
                        if total > 0:
                            stats.start_tokens["agy"].append(total)
                            started = True
                    except (TypeError, ValueError):
                        pass
                for tc in entry.get("tool_calls") or []:
                    if not isinstance(tc, dict):
                        continue
                    tname = str(tc.get("name") or "unknown")
                    stats.tools[tname] += 1
                    args = _object_args(tc.get("args"))
                    raw_path = args.get("Path") if tname == "read_file" else None
                    read_path = raw_path.strip('"') if isinstance(raw_path, str) else ""
                    if read_path:
                        reads[read_path] += 1
                    stats.note_skill_evidence(
                        "agy",
                        ({**args, "Path": read_path} if read_path else args,),
                        read_path=read_path,
                    )
                    if tname == "invoke_subagent":
                        stats.agents[
                            (
                                str(args.get("TypeName") or "subagent").strip('"'),
                                str(args.get("Model") or "inherit").strip('"'),
                            )
                        ] += 1
            elif etype == "GENERIC" and entry.get("source") == "MODEL":
                text = str(entry.get("content") or "")
                stats.note_output("agy_step_result", text, path)
                header = "\n".join(text.splitlines()[:6])
                if err_match := AGY_ERR_RE.search(header):
                    stats.note_error(err_match.group(1), path)
        for fp, count in reads.items():
            if count >= REPEATED_READ_THRESHOLD:
                stats.repeated_reads[fp] += count


def _claude_folder(path: str) -> str:
    """The project folder holding a session file, or a subagent file's parent session."""
    head, sep, _ = path.partition("/subagents/")
    return os.path.dirname(head if sep else path)


def _print_sources(read: dict[str, list[str]]) -> None:
    """Name the session folders and files behind the counts."""
    if not any(read.values()):
        print("read: no session files matched")
    for host, paths in sorted(read.items()):
        if host == "claude":
            for folder, n in sorted(collections.Counter(_claude_folder(p) for p in paths).items()):
                print(f"read claude {folder}: {n} session files")
            continue
        for path in paths[:LISTED_SESSIONS]:
            print(f"read {host} {path}")
        if len(paths) > LISTED_SESSIONS:
            print(f"read {host}: and {len(paths) - LISTED_SESSIONS} more")


def _print_report(stats: UsageStats, top: int, scope: str) -> None:
    print(f"scope: {scope}")
    sess_summary = ", ".join(f"{k}={v}" for k, v in sorted(stats.sessions.items())) or "none"
    days = f"{stats.first_day} to {stats.last_day}" if stats.last_day else "unknown"
    print(f"session files ({sess_summary}), observed days {days}")
    for what, n in sorted(stats.skipped.items()):
        print(f"skipped {what}: {n}")
    print(f"compactions: {dict(sorted(stats.compactions.items())) or '{}'}")
    print("tool calls", sum(stats.tools.values()), stats.tools.most_common(8))
    for host in sorted({host.split(":", 1)[0] for host in stats.sessions}):
        for label, evidence in (
            ("explicit skill tool invocations", stats.skill_invocations),
            ("structured skill file read requests", stats.skill_read_requests),
            ("incidental skill file path mentions", stats.skill_path_mentions),
        ):
            counts = collections.Counter(
                {
                    skill: n
                    for (evidence_host, skill), n in evidence.items()
                    if evidence_host == host
                }
            )
            print(f"{host} {label}: {counts.total()} {counts.most_common(top)}")
    if stats.sessions["codex"]:
        print(
            "codex tool calls by recorded turn (model, effort):",
            stats.codex_call_contexts.most_common(),
        )
    print("subagent types (type, model)", stats.agents.most_common(10))
    if stats.codex_children:
        print(
            "codex child sessions by last turn (role, model, effort):",
            stats.codex_children.most_common(10),
        )
    for k, vals in sorted(stats.start_tokens.items()):
        if vals:
            print(
                f"start tokens {k}: median {int(statistics.median(vals))}, max {max(vals)}, n {len(vals)}"
            )
    print(
        f"oversized tool outputs (> {LARGE_OUTPUT_CHARS} chars): {len(stats.oversized_outputs)}"
        + (f", max {max(x[0] for x in stats.oversized_outputs)}" if stats.oversized_outputs else "")
    )
    if stats.output_chars_by_tool:
        print("top output volume (tool, chars):", stats.output_chars_by_tool.most_common(5))
    if stats.repeated_reads:
        print(
            f"repeated file reads (>= {REPEATED_READ_THRESHOLD}x/session):",
            stats.repeated_reads.most_common(5),
        )
    print(f"failed tool calls {sum(stats.errors.values())}; top by first line (calls, sessions):")
    for head, n in stats.errors.most_common(top):
        print(f"  {n:5d} {len(stats.error_files[head]):4d}  {head}")


def main_checkout_path(root: str) -> str:
    """Path of the main checkout; a linked worktree's own folder has no transcripts of its own."""
    common = subprocess.run(
        ["git", "rev-parse", "--git-common-dir"], cwd=root, capture_output=True, text=True, check=True
    ).stdout.strip()
    return os.path.dirname(os.path.realpath(os.path.join(root, common)))


def main_checkout_name(root: str) -> str:
    """Folder name of the main checkout."""
    return os.path.basename(main_checkout_path(root))


def doc_mentions(stats: UsageStats, root: str, *, skills: bool = False) -> collections.Counter[str]:
    """Tool-call mentions per tracked Markdown file; skill folders only when `skills`."""

    tracked = subprocess.run(
        ["git", "ls-files", "-z", "--", "*.md"], cwd=root, capture_output=True, text=True, check=True
    ).stdout.split("\0")
    installed = installed_skill_dirs(Path(root))
    budget = os.path.join(root, ".instruction-budget.json")
    exclude = []
    if os.path.exists(budget):
        config = json.load(open(budget))
        exclude = config.get("exclude", []) if "budgets" in config else []
    docs = {
        p
        for p in tracked
        if p
        and not is_installed(p, installed)
        and (skills or not re.search(r"(^|/)skills/[^/]+/", p))
        and not any(fnmatch.fnmatch(p, g) for g in exclude)
    }
    counts = collections.Counter({p: 0 for p in docs})
    for mention, n in stats.md_mentions.items():
        parts = mention.lstrip("./").split("/")
        for i in range(len(parts)):
            if (tail := "/".join(parts[i:])) in docs:
                counts[tail] += n
                break
    return counts


def _print_doc_reads(stats: UsageStats, root: str) -> None:
    """Tool-call mentions per tracked Markdown file outside skill folders."""
    counts = doc_mentions(stats, root)
    never = sorted(p for p, n in counts.items() if n == 0)
    print(f"tracked Markdown outside skills: {len(counts)}; never named in a tool call: {len(never)}")
    for p in never:
        print(f"  0  {p}")
    print("most named:", counts.most_common(10))


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(__doc__ or "").split("\n\n")[0],
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Skill counts per host: explicit = Claude Code Skill requests; structured = a\n"
            "skill file in the path argument of Read/read_file; incidental = other literal\n"
            "skills/<name>/SKILL.md paths in tool input, once per path per call. Tool results,\n"
            "catalogs and assistant prose are not counted. Codex tool calls group by the\n"
            "turn_context model and effort; child sessions by role and the model they ran.\n"
            "--project takes the repo's path and reads only sessions started in its main\n"
            "checkout or a worktree of it; Antigravity sessions match by the absolute paths\n"
            "their tool calls name. --since\n"
            "compares UTC dates and keeps undated records. --docs-root counts tool calls whose\n"
            "input names each tracked Markdown file (Read, cat, sed, rg ...), matched by path\n"
            "suffix, so a bare README.md counts for the root one. Zero is the useful signal."
        ),
    )
    parser.add_argument("folders", nargs="*", help="Claude Code project folders")
    parser.add_argument(
        "--project",
        default="",
        help="the repo's path (its main checkout or a worktree); reads that repo's sessions across hosts "
        "(with --docs-root: the --docs-root repo's main checkout)",
    )
    parser.add_argument(
        "--shared-path",
        action="append",
        default=[],
        help="folder in the repo (relative, repeatable) whose reads from other projects' Antigravity "
        "sessions do not count as work on it; skill folders never count",
    )
    parser.add_argument(
        "--hosts",
        default="claude,codex,agy",
        help="Comma-separated hosts when using --project (claude,codex,agy)",
    )
    parser.add_argument("--since", default="", help="Start date YYYY-MM-DD")
    parser.add_argument("--top", type=int, default=15)
    parser.add_argument("--docs-root", help="repo whose tracked Markdown files to count")
    parser.add_argument(
        "--docs-json",
        help="with --docs-root, write {sessions, mentions} for every tracked Markdown file, skills included",
    )
    args = parser.parse_args()

    if args.docs_root and not args.folders and not args.project:
        args.project = main_checkout_path(args.docs_root)
    if not args.folders and not args.project:
        parser.error("pass positional Claude project folders or --project <repo path>")
    try:
        repo = repo_for(args.project) if args.project else None
    except ValueError as exc:
        parser.error(str(exc))

    hosts = {h.strip().lower() for h in args.hosts.split(",") if h.strip()}
    cut = _since_cutoff(args.since)
    stats = UsageStats()

    if args.folders or "claude" in hosts:
        stats.read["claude"] = _discover_claude(args.folders, repo, cut)
        _parse_claude(stats.read["claude"], args.since, stats)
    if repo and "codex" in hosts:
        stats.read["codex"] = _discover_codex(repo, cut, stats)
        _parse_codex(stats.read["codex"], args.since, stats)
    if repo and "agy" in hosts:
        stats.read["agy"] = _discover_agy(repo, cut, tuple(args.shared_path))
        _parse_agy(stats.read["agy"], args.since, stats)

    scope = (
        f"project={repo.main} hosts={','.join(sorted(hosts))}"
        if repo
        else f"folders={len(args.folders)}"
    )
    if args.since:
        scope += f" since={args.since}"
    _print_report(stats, args.top, scope)
    _print_sources(stats.read)
    if args.docs_root:
        _print_doc_reads(stats, args.docs_root)
        if args.docs_json:
            counts = doc_mentions(stats, args.docs_root, skills=True)
            with open(args.docs_json, "w") as f:
                json.dump({"sessions": sum(stats.sessions.values()), "mentions": counts}, f)
    elif args.docs_json:
        parser.error("--docs-json needs --docs-root")
    return 0


if __name__ == "__main__":
    sys.exit(main())
