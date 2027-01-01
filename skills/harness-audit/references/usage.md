# Mode: usage

Find out what agents in this repo load, call, retry and break,
before anyone judges the rules. Done means each count states its filter and
window, and the report names recurring failures and gaps in the evidence.

## What agents do

- `scan.py`'s usage section runs `transcript-usage.py`; its `--help` defines
  each count. A Codex child on its parent's model suggests an unpinned role.
- A repeated failed call is a missing fact, bad error or conflicting rule.
- Corrections are pushback ("we don't use that anymore", "why did you"). Read
  the user messages in the transcripts `scan.py` named (or use any local
  correction-collector tool if available). Read each in context. A theme across
  sessions is a lead: find what teaches it, or show it is fixed, host
  behavior or one agent's invention.
## What breaks

- `repo-health.py --root <repo> --days 30` gives revert and same-day
  fix-on-fix rates and unshipped work (dirty or ahead worktrees, stale
  branches). Pass `--exclude` for data-only trees. Below about 50 fix
  commits, read the commits instead.
- Read reverts, fix chains, gate logs and CI failures, and tag each with a
  failure mode from
  [principles and failure modes](principles-and-failure-modes.md). Do not
  recommend more autonomy or parallelism while churn is rising.

## What a session starts with

Measure each layer before deciding what to cut; repo text is often a small
share. For Claude Code, run a one-word headless prompt (`claude -p --model
<model> --no-session-persistence --output-format json -- "Reply ok."`; with
hooks the output is an array, so read the last element) and sum
`input_tokens`, `cache_creation_input_tokens` and `cache_read_input_tokens`
with each layer removed: `--strict-mcp-config` (MCP servers),
`ENABLE_CLAUDEAI_MCP_SERVERS=false` (claude.ai connectors),
`--disable-slash-commands` (skill catalog), `--setting-sources project` (user
settings).

Before proposing to disable a connector, MCP server, plugin or automatic
skill, measure its cost where the host loads it and check that it guards no
needed workflow or safety boundary. Sparse transcripts call for reading the
sessions, not a count.
