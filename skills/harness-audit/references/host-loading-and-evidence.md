# Host loading and evidence

Read this before calling an instruction or skill loaded, too long or worth
keeping. Checked 2026-10-15 against vendor docs and studies; vendor pages are
mostly undated, so re-verify a number before relying on it.

## What each host loads

| Question | Claude Code | Codex | Antigravity (Gemini) |
| --- | --- | --- | --- |
| Instruction file | `CLAUDE.md`, with `@imports` (4 hops). `AGENTS.md` loads through the built-in agents-md plugin, set by its `instructionFiles` option: `claude-md-or-agents-md` (default) gives a project with no `CLAUDE.md` or `CLAUDE.local.md` of its own its `AGENTS.md` files instead, loaded where `CLAUDE.md` would be; `claude-md-and-agents-md` loads both, once each; `claude-md` ignores `AGENTS.md`. A `CLAUDE.md`, `.claude/CLAUDE.md`, or `CLAUDE.local.md` in the working directory or any ancestor counts as the project's own and, on the default setting, suppresses `AGENTS.md`. `~/.claude/CLAUDE.md`, the organization's managed `CLAUDE.md`, and `.claude/rules/` files do not count. It looks for `AGENTS.md` and `.claude/AGENTS.md` in each ancestor folder, so `~/.claude/AGENTS.md` loads for any repo under the home folder; never add a `CLAUDE.md` import, user level included. | `AGENTS.md`, global first, then root to working directory, one file per directory. `AGENTS.override.md` shadows. Closest file wins. | Global instruction file configured for the host (for example `~/.gemini/AGENTS.md` or `GEMINI.md`), plus `<workspace>/AGENTS.md` (or `GEMINI.md`). |
| Nested files | Ancestors load at launch. A subdirectory file loads when Claude touches a file there. | Loaded by the working-directory path only. Work started at the repo root does not load a nested file. | Root workspace `AGENTS.md` loaded at turn start; nested `AGENTS.md` read on demand. |
| Size | Advice: under 200 lines per file. No hard cap found. | About 32 KiB combined by default. Later content is cut silently. | Loaded in `<user_rules>` system prompt. |
| Imports | Organize a file but save no context. | Not applicable. | Not applicable. |
| Scoped rules | `.claude/rules/*.md` with a `paths:` field. | Nested `AGENTS.md`. | `.agent/rules/*.md` or `~/.gemini/rules/*.md`. |
| Skill location | `.claude/skills/<name>` and `~/.claude/skills/<name>`. A per-skill link is required. | `.agents/skills` and `$HOME/.agents/skills`. Symlinks are followed. | Repo-local skill directory (for example `.agent/skills/<name>`) and the host's configured user skills directory. Symlinks followed. |
| Keep out of the catalog | `disable-model-invocation: true` in `SKILL.md`. claude.ai connectors leave with `ENABLE_CLAUDEAI_MCP_SERVERS=false` or per server in `/mcp` (observed 2026-12-08). | `allow_implicit_invocation: false` in `agents/openai.yaml`. | `disable-model-invocation: true` is honored (explicit-only skills are omitted from the model catalog). Configured plugin skills are listed too. |
| Catalog budget | Default 1% of context, with up to 1,536 characters of description plus `when_to_use` per skill. Overflow keeps names and drops least-used descriptions. See `/context` and `/doctor`. [Anthropic settings](https://code.claude.com/docs/en/settings-reference#skilllistingbudgetfraction) | Default 2% of context, or 8,000 characters when unknown. Descriptions shorten first, then skills drop with a warning. `skills.max_context_tokens` overrides the listing budget up to 10,000 tokens. [OpenAI skill docs](https://learn.chatgpt.com/docs/build-skills) | Descriptions of model-invocable skills, built-in and plugin skills included, listed in `<skills>`. |
| After compaction | Project-root file is re-read. Nested files and conversation-only rules are lost. Invoked skills are re-attached within a size cap. | Check before assuming; users report dropped rules. | `<user_rules>` and `<skills>` stay in the system prompt; prior turns summarized in `<CONTEXT_SUMMARY>` pointing to `transcript.jsonl`. |
| Cloud sessions | Only what is in the clone. No `~/.claude`, user plugins, or auto memory. The clone may sit outside `$HOME` (observed: `<workspace>/<repo>`, `HOME=/root`), so `~/.claude/AGENTS.md` is not an ancestor; a setup script must write `~/.claude/CLAUDE.md`. | Project config and hooks load only for a trusted project. | Workspace files only. |
| Memory | `~/.claude/projects/<path>/memory/`, Claude only; deleting a file drops its rule. | Memories and `developer_instructions` in `~/.codex/config.toml`. | Knowledge items; check. |
| Hard limits | `permissions.deny` (checked first) and hooks. A Bash rule matches the typed command text only; see "Enforcement facts for Claude Code" in [gates](gates.md). | Sandbox mode, approval policy, and hooks. | `config.json` `globalPermissionGrants` and `.agent/hooks.json` / `~/.gemini/hooks.json` (exit code 2 blocks `PreToolUse` and `Stop`). |

The `AGENTS.md` options come from Claude Code 2.1.310 (2026-10-27) and the
[memory docs](https://code.claude.com/docs/en/memory) (2026-11-08); check the
installed version's setting before relying on them.

`skill-cleaner.ts` can read the catalog a fresh Codex CLI renders in
the current directory. Verify Desktop and Claude Code separately. The
filesystem fallback can count skills hidden from the model by invocation
policy, so use it for file inventory and duplication checks.

A custom Codex role that appears in the catalog can still fail at spawn: in
Codex 0.166.0 a symlink at the role file itself is
[rejected](https://github.com/openai/codex/blob/rust-v0.166.0/codex-rs/exec-server/src/regular_file.rs),
while a linked agents folder with regular files works. Run the role before
calling it wired.

## What the evidence says

| Finding | Source and strength |
| --- | --- |
| Auto-generated context files gave no reliable gain (about -0.5 to -2 points on resolve rate). Human-written ones gave about +2.4, not significant. Both raised cost 19 to 20%. File length and category had no significant effect. | arXiv 2602.11988, controlled study, Python and SWE-bench style. Strong on "no reliable gain". |
| Agents follow what the file names. A tool named in the file was used about 1.6 times per task, against almost never when unnamed. | Same paper. Strong. |
| File size, position, and a conflicting neighbor file had no detectable effect on compliance. Compliance fell as a session grew longer. | arXiv 2605.10039, one author, 1,650 Claude Code sessions. Medium. |
| With no file, an always-on file, or on-demand retrieval, pass rates matched. | arXiv 2607.27250, three repos, underpowered. Weak. |
| Curated skills matched to tasks raised pass rate from 24.3% to 40.6% across seven configurations on 84 tasks, and 16 tasks got worse. Focused skills with 2–3 modules beat exhaustive ones. Self-written skills gave no average gain. The paper calls this an optimistic setting. | SkillsBench, arXiv 2602.12670. Measured, one paper, optimistic setting. Medium. |
| With 1,000 distractor skills, implicit loading recall fell from 73.6% to 27.4%. Explicit selection held at about 74%. | arXiv 2610.18522, October 2026, unreplicated. Medium. |
| A skill alone was never invoked in 56% of cases. A short docs index in `AGENTS.md` scored best. | Vercel and Expo reports. Vendor, medium. |
| Harness-only changes (a pre-exit verification step, loop detection, an effort schedule) moved a benchmark from 52.8 to 66.5 with the model fixed. | LangChain, vendor, one benchmark. Medium. |
| A prompt change that capped verbosity measurably hurt coding quality. A scaffold added for one model became dead weight on the next. | Anthropic postmortem and harness essays, 2026. Vendor, medium. |
| On Gemini 4 Neon, removing style bans, duplicated tool prose and few-shot tool examples cut wasted tokens and call errors; skills and deferred tools were found reliably; render-and-inspect and phase handoffs beat mid-task compaction. | Philipp Schmid, Nov 25, 2026. Single practitioner report, no numbers. Weak. |
| Verification rituals, review at every step, mandated delegation, boosters and a too-small shown token budget raised cost or cut completion on a newer model. | [Unhobbling agent harnesses](https://claude.dev/blog/unhobbling-agent-harnesses/), 2026-12-08. Vendor, toy support-desk benchmark with planted patterns, medium. Cost per ticket: +89% with a reviewer on every tool call and +23% with a repeat-lookup ritual, neither improving accuracy; +55% with mandated delegation; +11% with "be extra careful". A 6,000-token countdown cut late-shift tickets resolved from 100% to 41%. Anthropic's longer, Claude-only [harness audit](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/claude-api/shared/harness-audit.md) and [prompt audit](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/claude-api/shared/prompt-audit.md) suit code that calls the Claude API. |
| On frontier models, a harness with a ~200-word descriptive prompt, one bash tool with a model-set timeout, a context file the model edits and a per-turn cost and context footer beat Codex, Claude Code and Gemini CLI in all 11 settings (+5.1 points, 49% lower cost). Restoring Codex's prompt and tools cost 2.5–3.8 points at +53–68% cost. A bash-only harness that kept a fixed workflow and a 30 s timeout trailed it at 35% higher cost. On lower-tier models (Sonnet 5.5, GPT-6 Sol) the first-party harnesses won by 5–7 points. Codex's prompt alone caused false refusals of a benign task (10 of 10) and halting to ask the user when data was reachable elsewhere. | [Freehand](https://arxiv.org/abs/2612.02442), Microsoft, Dec 2026. Benchmarks with official verifiers, 2–5 rounds each, ablations inside one loop. Strong for direction; benchmark tasks, not repo work. |
| Automatic harness editing without a grader (run the task with the base harness, propose edits to prompt, skills, scripts and plugins, rerun, let a blind judge pick among anonymous outputs that include the unmodified base, keep per-domain lessons) gained up to 11.5 points on GLM-5 and Gemini 3.5 Flash. No frontier model was tested; each step costs several extra runs of the task. | [Harness²](https://arxiv.org/abs/2610.14224), Google Research, Oct 2026, code at google-research/harness2. Benchmarks, lower-tier models only. Medium; consistent with presets helping weaker models. |
| Agent teams add rules far faster than they retire them: a rule was added in more than 1 in 5 Claude Code sessions with subagents and deleted in about 1 in 100; a withdrawn rule kept spreading through skills and docs. Higher cost to add, a cap and a sunset slowed growth; a single-agent review body did not. Prescriptive ownership rules (who does what, an owner, a claim that expires) fixed coordination failures; posting raw evidence instead of conclusions stopped herding. | [Anthropic, multi-agent governance](https://www.anthropic.com/research/multi-agent-governance), 2026-12. Vendor, small experiments on Claude 5.5 models. Medium. |
| Harness releases changed quality while unit tests still passed. | arXiv 2607.03691. Medium. |
| Reviewer subagents with a clean context help. Parallel writer agents conflict. | Cognition, vendor. Medium. |
| Hooks beat prose for must-hold rules. | Vendor guidance only. No controlled comparison exists. |

Not found: an independent controlled study of emphatic wording, or a study of
rules duplicated across files or of a safe tool-count limit. Say so rather than
citing folklore.
