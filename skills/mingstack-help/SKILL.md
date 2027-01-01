---
name: mingstack-help
description: Browse the Mingstack skill map or choose an installed skill for a job. Explains when to use it and gives an example without starting the work.
disable-model-invocation: true
metadata:
  suggested-level: scout
---

# Mingstack help

With `map` or no job, show every section below, starting with **Where to start**.
This is a recommended map; usage rankings need host and time-window evidence.
With a job, pick
one skill. Read its entry point and any help mode, then give why it fits, an
example prompt, and a link. Skills linked here are part of the pack; a skill
missing from the automatic catalog may be explicit-only. Check the host's
full catalog before claiming a skill needs installing. Use `$skill-name` in
Codex, `/skill:name` in Pi, or `/skill-name` in Claude Code.

## Where to start

| When | Start with |
| --- | --- |
| You own an area across turns | [lead](../lead/SKILL.md); [dispatch](../dispatch/SKILL.md) for a specific handoff |
| Would you still give me that advice? | [conviction-check](../conviction-check/SKILL.md) challenges the recommendation and checks the evidence before I decide |
| I want you to take it from here | [own-it](../own-it/SKILL.md) carries out the work we discussed, verifies it, and brings back only decisions that need me |
| You want to know who already solved this best, and what to take from them | [prior-art](../prior-art/SKILL.md), explicit-only |
| A recommendation may rest on a wrong premise, or a second fix just failed | [sharpen-plan](../sharpen-plan/SKILL.md), explicit-only; asks before it builds |
| A proposal needs observable evidence against principles and goals | [empirical-research](../empirical-research/SKILL.md), explicit-only |
| You are changing test coverage | [test-audit](../test-audit/SKILL.md); use [prevent](../prevent/SKILL.md) to guard a confirmed recurring failure |
| You want to measure or improve an LLM prompt, agent, workflow, grader, or skill | [eval-tune](../eval-tune/SKILL.md), or `eval-tune harness-audit` to improve a repo and that skill together; [skill evals](../eval-tune/references/skill-eval.md) cover activation and fixtures |
| Readers need a report, article, doc, or copy edit | [write-better](../write-better/SKILL.md) with guides for [arguments and memos](../write-better/references/thesis.md), [technical docs](../write-better/references/tech-doc.md) and [line edits](../write-better/references/line-edit.md) |
| You have settled a plan and need a PRD or design doc | [design-doc](../design-doc/SKILL.md), explicit-only |
| You are cutting, preparing or checking a release | [release](../release/SKILL.md); each repo adapts it in its own [release page](../release/references/release-page.md) |
| You want maximum parallel effort on a whole codebase or area, fixes included | [audit-and-fix](../audit-and-fix/SKILL.md), explicit-only; expect heavy token/compute use |
| The agent setup is getting in the way | [harness-audit](../harness-audit/references/help.md) for the system; [eval-tune](../eval-tune/references/skill-eval.md) for one skill |

## Audits

Each runs on its own; name the one you want. `code-audit` and `simplify-audit`
diagnose read-only, then open a PR with confirmed fixes; say `report only` to
stop at findings. The rest are read-only unless you ask for edits. All read
committed code, so say when uncommitted work is in scope. When one concern is
named, pick its audit over `code-audit`.

| Question | Audit | Example prompt |
| --- | --- | --- |
| What is wrong with this codebase overall? | [code-audit](../code-audit/SKILL.md) runs its bug pass or picks the audit that fits; `deep` runs the bug pass everywhere plus each audit the repository supports | `code-audit on <repo or path>` |
| Which bad states, retry or crash gaps, silent failures or disagreeing copies are there? | [code-audit](../code-audit/SKILL.md) | `code-audit on <path>: what breaks if this job runs twice?` |
| Where are cycles, layer leaks, or one rule with two owners? | [coupling-audit](../coupling-audit/SKILL.md) | `coupling-audit on <repo>` |
| What can be deleted, flattened or strictly typed, and which CI checks keep it that way? | [simplify-audit](../simplify-audit/SKILL.md) | `simplify-audit on <path>` |
| Would we choose this design today? | [first-principles-audit](../first-principles-audit/SKILL.md) | `first-principles-audit on <subsystem>` |
| What structure did this branch or pull request add? | [code-audit](../code-audit/SKILL.md) `branch` | `code-audit branch` |
| Can I have a quick skim? It covers only the riskiest parts | [code-audit](../code-audit/SKILL.md) `quick` | `code-audit quick on <path>` |
| Is `ARCHITECTURE.md` true and useful, or can you write it? Start here when people or agents keep getting lost | [architecture-doc](../architecture-doc/SKILL.md) | `architecture-doc: review only, don't edit` |
| How does another agent carry out the fixes? | [code-audit](../code-audit/SKILL.md) with its [handoff plans](../code-audit/references/handoff-plan.md) | `code-audit: write handoff plans for the findings above` |
| Which tests earn their cost? | [test-audit](../test-audit/SKILL.md) | `test-audit on <suite>` |
| Is an authorization boundary safe? Static source review only | [code-audit](../code-audit/SKILL.md) | `code-audit on <service>: trust boundaries only` |
| Is the agent setup helping? | [harness-audit](../harness-audit/references/help.md) | `harness-audit on <repo>` |

## Other jobs

| What the user wants | Where to go |
| --- | --- |
| Improve the wording of one prompt or instruction | [eval-tune](../eval-tune/SKILL.md)'s [instruction guide](../eval-tune/references/prompt-engineer.md) |
| Compare artifacts produced by different model families on the same task | [eval-tune](../eval-tune/SKILL.md)'s [blind judging](../eval-tune/references/blind-judge.md) |
| Build or grade a classifier, router or gate on a Decisions API (paid calls) | [decision-api](../decision-api/SKILL.md) |
| Build, redesign, fix, or deslop web or app UI | [frontend-design](../frontend-design/SKILL.md); its [slop scan](../frontend-design/references/deslop-ui.md) covers static HTML/CSS |
| Show data in a chart, metric card, table or dashboard so the figure makes the point | [data-first-design](../data-first-design/SKILL.md) |

Help requests end after the recommendation. If the user asks to run the work,
use the selected skill under the repository's instructions. A request like
“how do I check whether our hooks are effective?” should yield a prompt such as
`$harness-audit gates: can an agent prove changes work where it runs?`
