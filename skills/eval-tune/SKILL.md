---
name: eval-tune
description: "Evaluate or iteratively tune an LLM prompt, agent, workflow, grader or skill: evals, trace error analysis, judge calibration. `/eval-tune <skill>` improves a repo and that skill together. Also instruction wording and blind model comparisons. Skip for code reviews, ordinary unit tests or architecture trade-offs."
disable-model-invocation: true
metadata:
  suggested-level: deep
  suggested-effort: medium
---

# Eval tune

| Command | What it does |
| --- | --- |
| `/eval-tune <skill>` | Improves the current repo with that skill, and the skill when a miss is its fault. No other input is needed. Follow the [paired run](references/hillclimb.md#7-climb-a-repo-and-the-skill-that-fixes-it). |
| `/eval-tune <anything else>` | Improves that one prompt, agent, workflow, grader or skill file with the [hill-climb protocol](references/hillclimb.md). |
| `/eval-tune resume <run file>` | Continues a saved run. |

The first form applies when the first word names an installed skill: it changes
the **current repo** using that skill, and edits the skill only when a miss is
the skill's fault. Words after it narrow the run. To improve only a skill, give
its `SKILL.md` path and follow [skill evals](references/skill-eval.md). For any
other question about evals, use the rest of this file.

**eval-tune never removes skill text itself.** It may add to a skill, and it may
test a cut or a rewrite in a scratch copy. The cut stays a proposal: show the
user each old line, what would replace it, the reason and the scores, and leave
the skill as it was until they approve those lines.

Keep repo-specific incidents and eval cohorts out of shared skill prose; record them with the change.

Use the smallest setup that can distinguish a real improvement from noise.
For a pilot, replay tasks in fresh sessions and record results in a table;
deterministic checks and manual grading are enough. No paid judge is required.

## Start from behavior

Read real traces, including ordinary successes, before inventing failure
categories. Capture the raw task, what should have happened, and what the run
actually did or left behind. For diagnosis, use
[error analysis](references/error-analysis.md). With no traces, use realistic
synthetic cases marked provisional and check them against real use when available.

## Freeze the eval contract

Name one primary outcome, safety and regression floors, cost and time limits,
the trial budget, and the rule for promoting a change. Grade the resulting
state (including forbidden side effects); require a specific path only when
the path itself is part of the contract. Keep inputs, checks, and the promotion
rule fixed across arms. If the contract changes, rebaseline before comparing.

## Validate the evaluator

Check observable state with deterministic assertions first. Send only what
requires judgment to a human or narrowly scoped judge. Ask concrete questions
and blind the judge to the variant. Compare its grades against human-labeled
successes and failures; report failure detection and false alarms separately,
with counts and denominators. Set acceptable rates before relying on the judge.
If an evaluator is unavailable, mark affected trials ungraded. Never silently
switch providers.

## Split by use and by purpose

- **Use:** Practice cases supply traces for diagnosis and edits. Validation
  scores guide round-by-round selection. Keep a separate **final holdout**
  untouched until a single confirmation of the locked candidate and baseline.
- **Purpose:** Capability cases probe what the target can do; regression
  cases protect what already works. Graduate mastered capability cases into
  regression. Include ordinary successes and negative controls. A case's
  purpose does not determine its split.

## Compare and iterate

Pair baseline and candidate on the same tasks under matching conditions. Use
`k ≥ 3` repeated trials per arm and task as a pilot default. Report **pass@k**
(at least one pass) for capability and **pass^k** (all pass) for reliability,
with paired task-level deltas. Void incomplete, contaminated, or ungraded
trials and report why; compare at the same valid `k` or flag missing pairs.
Change one cause at a time. For multiple rounds, use the
[hill-climb protocol](references/hillclimb.md).

## Reduce cost after reaching the target

- **Context-trim pass:** Remove instructions or inputs in passes and replay the
  paired eval on practice and validation. Keep removals that preserve the score
  and guardrails. In a skill, propose them instead.
- **Effort-calibration pass:** Replay tasks from real `high`-effort history at
  `medium` and `low`, holding the model, inputs, and tools fixed. Keep the
  cheapest setting that holds both quality and reliability floors.

Do both passes before opening the final holdout. Report the decision, paired
results, voids, costs, and what the evidence does not cover.

## Specialists

- One skill's activation, installed paths, fixtures, or `scripts/skill-eval.py` → [skill evals](references/skill-eval.md)
- Review, write or edit instruction wording → [instruction wording](references/prompt-engineer.md); model-specific prompting facts → [vendor notes](references/vendor-notes.md)
- Blind comparison with model as the variable → [blind judging](references/blind-judge.md)
- Retiring or ablating a harness rule or skill → [harness-audit](../harness-audit/SKILL.md)
- Bounded paid grader API transport → [decision-api](../decision-api/SKILL.md)
