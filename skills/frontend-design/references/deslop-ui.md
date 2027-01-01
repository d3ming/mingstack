# Static UI slop scan

Executable gate for static HTML and CSS. It complements—and does not replace—visual screenshot review at phone and desktop widths.

## What it catches

- **Layer 1 (offline, stdlib):** `css_gradient` warnings (`linear-gradient`/`radial-gradient`), `css_slop` errors (`animate-pulse`, `@keyframes pulse`, `border-left` >= 3px solid, `:hover`/`:active` `font-weight` shift), `pre_title_element`, `code_artifacts` outside `<code>`/`<pre>`, `decorative_symbols` in headings/controls/nav, `zero_padded_heading`, and `generic_button`.
- **Layer 2 (`--semantic`, optional):** sends extracted visible HTML text to [decision-api](../../decision-api/SKILL.md) (defaults to `gemini`, no OpenAI fallback) to score `pre_title_clutter`, `filler_or_repetition`, `false_precision`, and `unactionable_metadata` on the opening screen, plus `internal_jargon` on full visible text. Paid API calls; requires a key. When `decision-api` is off, disabled, missing a key, or returns HTTP 429, Layer 1 still runs for every file and Layer 2 is marked `ungraded` (`semantic_skipped`).

## Usage

```sh
python3 scripts/check-slop.py [--reader] [--semantic] [--strict] [--json] <paths>
```

Run from the `frontend-design` skill folder, or pass the full path to [check-slop.py](../scripts/check-slop.py). Pass HTML/CSS files or directories. `--reader` also scans `<code>`/`<pre>` for code artifacts on non-developer reader-facing pages; `--strict` fails on warnings; `--json` emits machine-readable output.

## Exit codes

- `0` — clean, or warnings only without `--strict`.
- `1` — Layer 1 errors, semantic flags, or warnings with `--strict`.
- `2` — scan or `decision-api` failure.
