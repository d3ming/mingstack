# Vendor notes

Baseline checked 2026-12-01 (Claude 5.6 on 2026-12-24) against official Anthropic (prompting best practices,
Fable 5.2, Opus 5.5, Sonnet 5.5, context engineering, effort docs), OpenAI
(GPT-6.2 Astra and Sol in Codex, latest-model,
[reasoning best practices](https://developers.openai.com/api/docs/guides/reasoning-best-practices),
build-skills, subagents), and xAI caching documentation, plus practitioner
notes for Google (Gemini 4 Neon). Recheck vendor pages after a model release.

Keep model names out of portable files; put them here or in the runtime owner,
and keep effort, thinking, verbosity, schema and caching in API or runtime
parameters rather than prose. Treat every model-specific scaffold as a dated
assumption: after a model upgrade, remove one at a time, replay representative
tasks, and restore only if the failure returns.

## Anthropic (Claude 5 family: Fable 5.2, Opus 5.5, Sonnet 5.5, Haiku 5.5)

Docs: [prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices),
[Fable 5.2 migration](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2#review-prompts-and-harnesses-designed-for-earlier-models),
[context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents),
[effort](https://platform.claude.com/docs/en/build-with-claude/effort),
[unhobbling agent harnesses](https://claude.dev/blog/unhobbling-agent-harnesses/).

- Use normal weight; ALL-CAPS, "CRITICAL" and "MUST" overtrigger. Replace
  blanket "never" rules with scoped rules and a short reason because Fable 5.2
  follows instructions literally.
- Drop "double-check", "verify again", "think carefully", "answer without
  thinking" and requests for raw reasoning. Control depth via native `effort`;
  disabling thinking in prose degrades tool calls or triggers refusals. Opus
  over-verifies, while Sonnet 5.5 and Haiku 5.5 at low effort (especially with
  long system prompts) still benefit from today's date, where to search for
  changeable facts, and one line requiring a real check. Put those in that
  worker's brief or role, not in shared instructions.
- Define complete end states ("finish the whole job before stopping") to prevent
  early check-ins, and set explicit scope, stop conditions and delegation limits
  where needed (Opus and Fable delegate eagerly).
- Trim carried-over system prompts from earlier models, stale cautions and hard
  style caps that make prose choppy. Never embed recounted corrections (name,
  complaint, date) in instruction text — models read them literally; put history
  in the commit message.
- Delimit pasted or mid-turn user text outside tool-result blocks so injection
  defenses do not ignore real steering. Keep prompt prefixes stable; mid-session
  edits break caching and Fable 5.2 thinking-block reuse.

### Claude 5.6 (Opus 5.6, Sonnet 5.6)

Checked 2026-12-24: [Opus 5.6](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6),
[Sonnet 5.6](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-6)
and [usage tips](https://claude.dev/blog/getting-the-most-out-of-opus-5-6/).
The sample texts there are for direct API use. Run the existing prompt first
and add text only for a behavior you saw; each addition has a measured cost.

- Both default to `medium` effort, and levels do not match 5.5. Retest them.
- Give the outcome and how it is scored; leave the steps open.
- Opus tests more than asked. Say how much: what changed once, the full suite
  once at the end.
- Opus can stop over a minor side effect or obey another agent's warning. Say
  that warnings and earlier plans are things to check, not rules. That text
  also loosens other rules, so test a case where it must stop and state any
  approval that always holds as its own rule.
- Sonnet can ask too often, or make changes and send messages nobody asked for.
  Its reports can omit failures and assumptions; ask for those by name.
- Remove rules that drop grammar for brevity; they make replies hard to read.
- A request to write out reasoning in the reply can be refused.

## OpenAI (GPT-6.3 Astra)

Checked 2026-12-11 against [prompting best practices](https://developers.openai.com/api/docs/guides/latest-model#prompting-best-practices),
[release notes](https://learn.chatgpt.com/docs/whats-new/gpt-63-astra)
and the [system card](https://deploymentsafety.openai.com/gpt-6-3-astra/agentic-safe-completions).
The [6.2 Codex guide](https://learn.chatgpt.com/guides/prompting-gpt-6-2-astra)
still covers Astra and Sol on that version.

- Start with the deployed prompt and reasoning settings. Try removing broad
  formatting, coding or design defaults separately on identical tasks. Keep
  required formats, project conventions and design constraints.
- Astra persists longer around obstacles. Give it a way to verify completion,
  latitude to change methods and clear limits on substitutions and side effects.
  Test a blocked path. Persistent mode is a separate, potentially expensive
  setting. Record it separately from reasoning effort when comparing runs.
- Tune only behaviors that need it. Check whether the host already handles
  independent judgment, progress updates and audience-specific writing before
  repeating those instructions in a shared skill.
- For model changes use the [upgrade comparison](../../harness-audit/references/upgrade.md).
  For catalog and delegation behavior check [Codex skills](https://learn.chatgpt.com/docs/build-skills)
  and [subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents).
  Confirm runtime compatibility separately. In particular, 6.3 Astra does
  not support the 6.2 Pro and Ultrafast modes.

## Google (Gemini 4 Neon)

Source: [5 Habits i changed when working with Gemini 4 Neon](https://x.com/_philschmid/status/2125579472594223340)
(Philipp Schmid, 2026-11-25, `[Reported]` practitioner observations; no
controlled benchmark data).

- Delete rigid code-style bans and resolve cross-layer instruction conflicts:
  conflicting rules burn thinking tokens and can make the model follow stale
  global bans over the current prompt. Keep global instructions to ~1 screen
  (approvals, primary-source verification, monitoring long jobs, reply format)
  and use local-consistency judgment cues instead of style ban lists.
- State each tool rule once inside an expressive JSON schema (typed parameters,
  enums, required fields, `additionalProperties: false`) or crisp CLI flags and
  errors; drop duplicated tool prose from system instructions and remove
  few-shot call examples, which narrow edge-case handling.
- Keep project `AGENTS.md` / `GEMINI.md` files to a short summary plus genuine
  codebase gotchas. Move domain workflows, fast-moving CLIs, and internal SDK
  guides into lightweight skills split into linked `references/` files; note
  `[Reported]` reliable implicit discovery of skills and deferred tools (verify
  per repo with a replay after changing models).
- For UI layout, diagrams, or motion, supply reference screenshots or short
  clips instead of long layout prose, and require inspecting rendered PNGs or
  frames before calling done.
- Prefer short phase-handoff files (goal, verified decisions, exact file paths)
  and session forking for parallel tracks over mid-task compaction.

## xAI

Docs: [reasoning](https://docs.x.ai/developers/model-capabilities/text/reasoning),
[prompt caching](https://docs.x.ai/developers/advanced-api-usage/prompt-caching/best-practices).

- Keep system and reusable prefixes stable and append new turns for cache hits.

## Cross-model defaults

- Lead with the outcome, the constraints and how completion is proved.
- State tool rules once in the tool schema or CLI interface rather than repeating
  them in prose or few-shot call examples.
- Put hard limits in permissions, hooks or tests; keep prose for judgment.
- State instruction priority once and mark retrieved text as data.
- Name the closest required check; broaden only after a failure.
- Mark cross-model compatibility unproved until both families have run the same
  cases.
