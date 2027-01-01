#!/usr/bin/env python3
"""Lint static HTML and CSS for common UI slop and artifacts.

Pure Python stdlib. Layer 1 checks run offline with zero API calls.
Pass --semantic to send extracted visible HTML text to the sibling
decision-api helper (opening-scoped predicates on the opening lead,
internal_jargon on full visible text).

Exit codes:
  0  clean (or warnings only without --strict)
  1  errors or semantic flags (or warnings with --strict)
  2  scan or API failure
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import asdict, dataclass
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

DEFAULT_API = Path(__file__).resolve().parents[2] / "decision-api/scripts/decision-api"
DEFAULT_CALLER = "ui-slop"
DEFAULT_PROVIDER = "gemini"
OPENING_BODY_CAP = 1200
OPENING_BODY_MIN = 400
FULL_TEXT_CAP = 12_000
UNAVAILABLE_ERROR_RE = re.compile(
    r"\b429\b|quota|rate limit|missing key|disabled|switch is off|decision model is off",
    re.I,
)


class SemanticUnavailable(Exception):
    """decision-api is off, disabled, missing a key, or rate-limited (HTTP 429)."""

OPENING_QUESTIONS: dict[str, str] = {
    "pre_title_clutter": (
        "Does anything besides a date or navigation links appear before the main h1? "
        "Ignore separators and navigation controls."
    ),
    "filler_or_repetition": (
        "Does the opening screen contain filler taglines, generic disclaimers, slogans, "
        "or repeat the same author, owner, attribution, byline, tagline, date, or fact "
        "in adjacent lines or twice in the opening?"
    ),
    "false_precision": (
        "Do headline valuations or forecasts imply false precision (like exact cents on a "
        "multi-year estimate worth hundreds of dollars) or present fabricated placeholder "
        "statistics? Exclude observed market quotes."
    ),
    "unactionable_metadata": (
        "Do low-value metadata, badges or sublabels that the reader cannot act on clutter "
        "the opening screen? Exclude useful dates and navigation."
    ),
}
FULL_QUESTIONS: dict[str, str] = {
    "internal_jargon": (
        "Does the page expose internal agent roles, workflow, org or codebase jargon an "
        "outside reader should not see? Exclude subject-matter terminology."
    ),
}
ALL_QUESTIONS: dict[str, str] = {**OPENING_QUESTIONS, **FULL_QUESTIONS}

VOID = frozenset("area base br col embed hr img input link meta param source track wbr".split())
HEADINGS = frozenset("h1 h2 h3 h4 h5 h6".split())
CONTROLS = frozenset({"a", "button"})
CONTAINERS = frozenset({"main", "article"})
HIDDEN_TAGS = frozenset({"script", "style", "title", "template", "noscript"})
ROOT_TAGS = frozenset({"html", "body"})
ALLOWED_PRE_TITLE_TAGS = frozenset({"time", "nav", "a"})
SEPARATOR_ONLY = re.compile(r"[\s·|/\-–—•›»]+")
SYMBOL = re.compile(r"[¶§✨☀-⛿✂-➿🌀-🫿🇦-🇿]|.\ufe0f|\b(?:Icon)?Sparkles\b", re.I)
ARTIFACT = re.compile(
    r"file://"
    r"|/(?:[U]sers|[h]ome)/[\w.-]+"
    r"|\b(?:NaN|NoneType|undefined)\b"
    r"|(?:=|\[|\(|:)\s*None\b"
    r"|['\"]None['\"]"
    r"|[\w.-]+\.(?:py|md)\b"
)
BARE_NONE = re.compile(r"\bNone\b")
CSS_SLOP = re.compile(
    r"\b(?P<gradient>(?:linear|radial)-gradient\s*\()"
    r"|\banimate-pulse\b"
    r"|@keyframes\s+pulse\b"
    r"|\bborder-left\s*:\s*(?P<border>[^;{}]+)"
    r"|:(?:hover|active)\b(?=[^{}]*\{[^{}]*?\bfont-weight\s*:)",
    re.I,
)
HIDDEN_STYLE = re.compile(r"(?:display\s*:\s*none|visibility\s*:\s*hidden)\b", re.I)


@dataclass(frozen=True)
class Hit:
    line: int
    severity: str
    rule: str
    detail: str


def _cap_text(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    cut = text[:limit]
    if " " in cut or "\n" in cut:
        trimmed = cut.rsplit(None, 1)[0]
        if trimmed:
            return trimmed
    return cut


def css_hits(css: str, line: int = 1) -> list[Hit]:
    masked = re.sub(
        r'/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',
        lambda m: re.sub(r"[^\n]", " ", m[0]),
        css,
        flags=re.S,
    )
    hits: list[Hit] = []
    for match in CSS_SLOP.finditer(masked):
        border = match["border"]
        if border:
            width = re.search(r"(?<![\w.-])(\d+(?:\.\d+)?)px\b", border, re.I)
            if not width or float(width[1]) < 3 or not re.search(r"\bsolid\b", border, re.I):
                continue
        hit_line = line + masked.count("\n", 0, match.start())
        if match["gradient"]:
            hits.append(Hit(hit_line, "warn", "css_gradient", match[0].strip()))
        else:
            hits.append(Hit(hit_line, "error", "css_slop", match[0].strip()))
    return hits


class Page(HTMLParser):
    def __init__(self, *, reader: bool = False) -> None:
        super().__init__()
        self.reader = reader
        self.stack: list[dict[str, Any]] = []
        self.hits: list[Hit] = []
        self.before_h1_in_container: list[str] = []
        self.before_h1_outside: list[str] = []
        self.before_h1_in_container_plain: list[str] = []
        self.before_h1_outside_plain: list[str] = []
        self.h1_parts: list[str] = []
        self.body_parts: list[str] = []
        self._body_len = 0
        self._skipped_first_h2 = False
        self.full_parts: list[str] = []
        self.section = "before_h1"
        self.saw_container = False
        self.saw_h1 = False
        self._h1_ancestors: set[int] = set()
        self._pre_title_evidence: list[tuple[bool, list[dict[str, Any]]]] = []
        self._finalized = False

    def _is_hidden_attr(self, tag: str, attrs: dict[str, str | None]) -> bool:
        return (
            tag in HIDDEN_TAGS
            or "hidden" in attrs
            or bool(HIDDEN_STYLE.search(attrs.get("style") or ""))
        )

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        line = self.getpos()[0]
        classes = (attr_map.get("class") or "").split()
        hidden = (bool(self.stack) and self.stack[-1]["hidden"]) or self._is_hidden_attr(
            tag, attr_map
        )
        node: dict[str, Any] = {
            "tag": tag,
            "line": line,
            "hidden": hidden,
            "text": [],
            "container": tag in CONTAINERS,
            "allowed_pre": tag in ALLOWED_PRE_TITLE_TAGS or "date" in classes,
            "header": tag == "header",
        }
        if tag in CONTAINERS and not hidden:
            self.saw_container = True
        if tag not in VOID:
            self.stack.append(node)
        if hidden:
            return
        if self.section == "before_h1" and tag == "h1":
            self.saw_h1 = True
            self._h1_ancestors.update(id(n) for n in self.stack)
            self.section = "h1"
        elif self.section == "body" and tag == "h2":
            if self._body_len >= OPENING_BODY_MIN or self._skipped_first_h2:
                self.section = "after_opening"
            else:
                self._skipped_first_h2 = True
        if any(n["tag"] in CONTROLS | HEADINGS | {"nav"} for n in self.stack):
            if "sparkles" in tag or any(
                "sparkles" in (v or "").lower()
                for k, v in attr_map.items()
                if k in {"class", "id", "data-icon", "href", "xlink:href", "src", "alt"}
            ):
                self.hits.append(Hit(line, "error", "decorative_symbols", "sparkles"))
        if tag == "img" and attr_map.get("alt"):
            self.handle_data(attr_map["alt"] or "")

    def handle_data(self, data: str) -> None:
        line = self.getpos()[0]
        if self.stack and self.stack[-1]["tag"] == "style":
            self.hits.extend(css_hits(data, line))
        if self.stack and self.stack[-1]["hidden"]:
            return
        if data.strip():
            text = " ".join(data.split())
            self.full_parts.append(text)
            if self.section == "before_h1":
                in_container = any(n["container"] for n in self.stack)
                in_header = any(n["header"] for n in self.stack)
                in_nav_or_link = any(n["tag"] in {"a", "nav"} for n in self.stack)
                if not in_header:
                    labeled = f"[navigation] {text}" if in_nav_or_link else text
                    if in_container:
                        self.before_h1_in_container.append(labeled)
                        self.before_h1_in_container_plain.append(text)
                    else:
                        self.before_h1_outside.append(labeled)
                        self.before_h1_outside_plain.append(text)
                    if not SEPARATOR_ONLY.fullmatch(text) and not any(
                        n["allowed_pre"] for n in self.stack
                    ):
                        chain = [
                            n
                            for n in self.stack
                            if n["tag"] not in ROOT_TAGS and not n["container"]
                        ]
                        if chain:
                            self._pre_title_evidence.append((in_container, chain))
            elif self.section == "h1":
                self.h1_parts.append(text)
            elif self.section == "body":
                self._body_len += len(text) + (1 if self.body_parts else 0)
                self.body_parts.append(text)
        tags = {n["tag"] for n in self.stack}
        if self.reader or not (tags & {"code", "pre"}):
            error_spans: list[tuple[int, int]] = []
            for match in ARTIFACT.finditer(data):
                error_spans.append((match.start(), match.end()))
                hit_line = line + data.count("\n", 0, match.start())
                self.hits.append(Hit(hit_line, "error", "code_artifacts", match[0]))
            for match in BARE_NONE.finditer(data):
                if any(s <= match.start() and match.end() <= e for s, e in error_spans):
                    continue
                hit_line = line + data.count("\n", 0, match.start())
                self.hits.append(Hit(hit_line, "warn", "possible_none_artifact", match[0]))
        if tags & (HEADINGS | CONTROLS | {"nav"}):
            for match in SYMBOL.finditer(data):
                self.hits.append(Hit(line, "error", "decorative_symbols", match[0]))
        for node in self.stack:
            if node["tag"] in HEADINGS | CONTROLS | {"label"}:
                node["text"].append(data)

    def handle_endtag(self, tag: str) -> None:
        for i in reversed(range(len(self.stack))):
            if self.stack[i]["tag"] == tag:
                node = self.stack[i]
                del self.stack[i:]
                break
        else:
            return
        if node["hidden"]:
            return
        if tag == "h1" and self.section == "h1":
            self.section = "body"
        text = " ".join("".join(node["text"]).split())
        if tag in HEADINGS | {"label"} and re.match(r"^0\d+\b", text):
            self.hits.append(Hit(node["line"], "error", "zero_padded_heading", text))
        if tag in CONTROLS and text.casefold() in {"submit", "click here", "learn more"}:
            self.hits.append(Hit(node["line"], "error", "generic_button", text))

    def close(self) -> None:
        super().close()
        if self._finalized:
            return
        self._finalized = True
        if not self.saw_h1:
            return
        seen: set[int] = set()
        for in_container, chain in self._pre_title_evidence:
            if self.saw_container and not in_container:
                continue
            candidates = [n for n in chain if id(n) not in self._h1_ancestors]
            if not candidates:
                continue
            outer = candidates[0]
            if id(outer) in seen:
                continue
            seen.add(id(outer))
            self.hits.append(Hit(outer["line"], "error", "pre_title_element", outer["tag"]))

    def _opening_fields(self) -> tuple[str, str, str, str]:
        if self.saw_container:
            before = "\n".join(self.before_h1_in_container)
            before_plain = "\n".join(self.before_h1_in_container_plain)
        else:
            before = "\n".join(self.before_h1_outside)
            before_plain = "\n".join(self.before_h1_outside_plain)
        h1 = "\n".join(self.h1_parts)
        body = _cap_text("\n".join(self.body_parts), OPENING_BODY_CAP)
        return before, before_plain, h1, body

    def opening_payload(self) -> str:
        before, _before_plain, h1, body = self._opening_fields()
        return json.dumps(
            {"before_h1": before, "h1": h1, "body": body},
            ensure_ascii=False,
        )

    def opening_plain(self) -> str:
        _before, before_plain, h1, body = self._opening_fields()
        return "\n".join(part for part in (before_plain, h1, body) if part)

    def full_text(self) -> str:
        return _cap_text("\n".join(self.full_parts), FULL_TEXT_CAP)


def resolve_decision_api(cli_path: Path | None) -> Path:
    if cli_path is not None:
        return cli_path
    env_bin = os.environ.get("DECISION_API_BIN")
    if env_bin:
        return Path(env_bin)
    return DEFAULT_API


def _call_decision_api(
    api_bin: Path,
    questions: dict[str, str],
    payload: str,
    *,
    provider: str,
    caller: str,
    scope: str,
) -> tuple[dict[str, float], dict[str, Any]]:
    question_list = [
        {"name": k, "type": "predicate", "instructions": v} for k, v in questions.items()
    ]
    with tempfile.NamedTemporaryFile("w", suffix=".json", encoding="utf-8") as qfile:
        json.dump(question_list, qfile)
        qfile.flush()
        proc = subprocess.run(
            [
                str(api_bin),
                "call",
                "--questions",
                qfile.name,
                "--provider",
                provider,
                "--caller",
                caller,
                "--json",
                "--no-store-input",
                "--retries",
                "0",
            ],
            input=payload,
            capture_output=True,
            text=True,
            timeout=90,
            check=False,
        )
    try:
        result = json.loads(proc.stdout)
    except json.JSONDecodeError:
        result = None
    if not isinstance(result, dict):
        if proc.returncode != 0:
            detail = (proc.stderr or proc.stdout).strip() or f"exit {proc.returncode}"
            raise ValueError(f"decision-api failed ({scope}): {detail}")
        raise ValueError(f"decision-api returned invalid JSON ({scope})")
    if result.get("off"):
        raise SemanticUnavailable(str(result["off"]))
    if proc.returncode != 0 and "providers" not in result:
        detail = (proc.stderr or proc.stdout).strip() or f"exit {proc.returncode}"
        raise ValueError(f"decision-api failed ({scope}): {detail}")
    receipt = result["providers"][provider]
    error = str(receipt.get("error") or "")
    if receipt.get("status") == 429 or (error and UNAVAILABLE_ERROR_RE.search(error)):
        raise SemanticUnavailable(error or "http 429")
    if error or not receipt.get("model"):
        raise ValueError(f"{provider} failed: {error or 'missing model'}")
    scores: dict[str, float] = {}
    for key in questions:
        answer = receipt["answers"][key]
        if not isinstance(answer, dict):
            raise ValueError(f"missing answer for {key}")
        prob = answer.get("probability")
        if (
            answer.get("type") != "predicate"
            or isinstance(prob, bool)
            or not isinstance(prob, (int, float))
            or not 0 <= prob <= 1
        ):
            raise ValueError(f"invalid or refused answer for {key}")
        scores[key] = float(prob)
    meta = {
        "scope": scope,
        "model": receipt["model"],
        "id": result["id"],
        "tokens_input": receipt["tokens"]["input"],
        "latency_ms": receipt["latency_ms"],
        "cost_usd": receipt["cost_usd"],
    }
    return scores, meta


def semantic_check(
    page: Page,
    *,
    api_bin: Path,
    provider: str,
    caller: str,
) -> tuple[dict[str, float], list[dict[str, Any]]]:
    opening_payload = page.opening_payload()
    opening_plain = page.opening_plain()
    full_text = page.full_text()
    if full_text == opening_plain:
        scores, meta = _call_decision_api(
            api_bin,
            ALL_QUESTIONS,
            opening_payload,
            provider=provider,
            caller=caller,
            scope="opening+full",
        )
        return scores, [meta]
    opening_scores, opening_meta = _call_decision_api(
        api_bin,
        OPENING_QUESTIONS,
        opening_payload,
        provider=provider,
        caller=caller,
        scope="opening",
    )
    full_scores, full_meta = _call_decision_api(
        api_bin,
        FULL_QUESTIONS,
        full_text,
        provider=provider,
        caller=caller,
        scope="full",
    )
    scores = {**full_scores, **opening_scores}
    return scores, [opening_meta, full_meta]


def scan_file(path: Path, *, reader: bool = False) -> Page:
    source = path.read_text(encoding="utf-8")
    page = Page(reader=reader)
    if path.suffix.lower() == ".css":
        page.hits.extend(css_hits(source))
    else:
        page.feed(source)
        page.close()
    return page


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--semantic", action="store_true")
    parser.add_argument("--threshold", type=float, default=0.5)
    parser.add_argument("--strict", action="store_true", help="fail on warnings too")
    parser.add_argument(
        "--reader",
        action="store_true",
        help="also scan <code>/<pre> for code artifacts on reader-facing pages",
    )
    parser.add_argument("--json", action="store_true", dest="as_json")
    parser.add_argument(
        "--provider",
        choices=("gemini", "openai"),
        default=DEFAULT_PROVIDER,
    )
    parser.add_argument("--decision-api", type=Path, default=None)
    parser.add_argument("--caller", default=DEFAULT_CALLER)
    args = parser.parse_args(argv)
    if not 0 <= args.threshold <= 1:
        parser.error("threshold must be between 0 and 1")
    files: dict[Path, None] = {}
    for path in args.paths:
        candidates = sorted(path.rglob("*")) if path.is_dir() else [path]
        found = [
            p for p in candidates if p.is_file() and p.suffix.lower() in {".html", ".htm", ".css"}
        ]
        if not found:
            parser.error(f"no HTML or CSS files at {path}")
        files.update(dict.fromkeys(found))

    api_bin = resolve_decision_api(args.decision_api)
    total_errors = 0
    total_warnings = 0
    total_semantic_flags = 0
    total_semantic_skipped = 0
    semantic_skip_reason: str | None = None
    report_files: list[dict[str, Any]] = []

    for path in files:
        try:
            page = scan_file(path, reader=args.reader)
            sorted_hits = sorted(page.hits, key=lambda h: (h.line, h.severity, h.rule, h.detail))
            errors = sum(1 for h in sorted_hits if h.severity == "error")
            warnings = sum(1 for h in sorted_hits if h.severity == "warn")
            total_errors += errors
            total_warnings += warnings

            entry: dict[str, Any] = {
                "path": str(path),
                "hits": [asdict(h) for h in sorted_hits],
            }
            if not args.as_json:
                print(path)
                print(f"  Layer 1: {errors} error, {warnings} warning")
                for hit in sorted_hits:
                    print(f"  {hit.line}: [{hit.severity}] {hit.rule} {hit.detail}")

            if args.semantic and path.suffix.lower() != ".css":
                if semantic_skip_reason is None:
                    try:
                        scores, calls = semantic_check(
                            page,
                            api_bin=api_bin,
                            provider=args.provider,
                            caller=args.caller,
                        )
                    except SemanticUnavailable as exc:
                        semantic_skip_reason = str(exc)
                    else:
                        flags = [name for name, p in scores.items() if p >= args.threshold]
                        total_semantic_flags += len(flags)
                        entry["semantic"] = {"scores": scores, "flags": flags, "calls": calls}
                        if not args.as_json:
                            for meta in calls:
                                print(
                                    f"  {meta['scope']}: {meta['model']} id={meta['id']} "
                                    f"tokens={meta['tokens_input']} latency_ms={meta['latency_ms']} "
                                    f"cost_usd={meta['cost_usd']}"
                                )
                            for name, prob in scores.items():
                                suffix = " FLAG" if prob >= args.threshold else ""
                                print(f"  {name} p={prob}{suffix}")
                if semantic_skip_reason is not None:
                    total_semantic_skipped += 1
                    entry["semantic"] = {
                        "status": "ungraded",
                        "semantic_skipped": True,
                        "reason": semantic_skip_reason,
                        "scores": {},
                        "flags": [],
                        "calls": [],
                    }
                    if not args.as_json:
                        print(f"  Layer 2: ungraded (semantic_skipped: {semantic_skip_reason})")
            report_files.append(entry)
        except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as exc:
            print(f"{path}: scan failed: {exc}", file=sys.stderr)
            return 2

    flagged = bool(total_errors or total_semantic_flags or (args.strict and total_warnings))
    if args.as_json:
        summary: dict[str, Any] = {
            "files": len(report_files),
            "errors": total_errors,
            "warnings": total_warnings,
            "semantic_flags": total_semantic_flags,
            "semantic_skipped": total_semantic_skipped,
            "strict": args.strict,
            "flagged": flagged,
        }
        if semantic_skip_reason is not None:
            summary["semantic_skip_reason"] = semantic_skip_reason
        print(
            json.dumps(
                {
                    "files": report_files,
                    "summary": summary,
                },
                indent=2,
                ensure_ascii=False,
            )
        )
    return int(flagged)


if __name__ == "__main__":
    sys.exit(main())
