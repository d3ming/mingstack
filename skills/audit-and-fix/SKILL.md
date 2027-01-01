---
name: audit-and-fix
description: "Audit a codebase or area from every angle in parallel, turn the findings into ranked fixes, run them in separate worktrees, land what measurably helps, then audit again until nothing worth fixing is left. Takes a direction or picks its own. Use for /audit-and-fix."
disable-model-invocation: true
metadata:
  suggested-level: deep
---

# Audit and fix

Lead the work in parallel. Workers scout and build. You choose the hills,
judge the evidence and land changes that move a result the owner cares about.

## What the invocation allows

- This invokes the named skills, including explicit-only skills, and authorizes
  parallel workers and review panels. Read each skill when needed. Report any unavailable skills.
- Land reversible fixes through the repository's workflow. `plan only` stops after the board.
- Get explicit approval before spending money, publishing externally, sharing
  private data, destroying data, rewriting shared history, changing shared
  settings or access, interrupting services, or editing another owner's project.
  Honor existing approvals, review requirements and refusals.
- Park questions that need the owner, keep climbing and ask them together.

## 1. Frame

Pin the base, scope and exclusions. Run the full check and record existing
failures. Read recent owner requests, issues and audits for settled decisions.
Set an **ambitious measurable target** for the chosen or given direction (e.g.,
2×–4× faster or 50% smaller). Baseline it before changing anything.

- **Direction given:** Fix and measure a dominant cause first. If the target
  remains unmet, scout angles that can move it. Also flag serious bugs.
- **No direction:** Choose based on what matters to the owner. Scout every row
  and climb hills above the bar in rank order.

Use lightweight workers for mechanical sweeps and spend deeper effort on
refutation and hard decisions. Count nested workers toward user limits and
combine angles to fit. Report sampling. Under a landing cap, save the last
slot until every scout reports. At the cap, leave the rest ranked.
Set a deadline or explicit spend cap for long runs. State scope, target,
limits and stop rules in one message, then start.

Keep a durable dated run ledger (`YYYY-MM-DD-<scope>.md`, never `/tmp/`):
in the repo's report folder if it defines one, otherwise in
`~/.local/share/audit-and-fix/<repo>/`. Record metadata (`date`, `repo`, `base_sha`,
`head_sha`, `target`, `landed`, `dropped`, `net_lines`, `skills_used`), every
hill's state and evidence, worker thread/session links, and parked questions.
Resume from it after context loss so runs stay mineable.

## 2. Scout everything at once

Run in-scope angles at once, read-only, split by subsystem when the repository is
large. Lead the skills that start their own workers yourself
([code-audit](../code-audit/SKILL.md)); give each other
angle to one scout. Run every audit as `report only`; you alone land fixes.
Use [dispatch](../dispatch/SKILL.md) for delegation and
briefs.

| Angle | How |
| --- | --- |
| Structure, failures, redesign | [code-audit](../code-audit/SKILL.md) `deep` |
| Deletions, strict types, CI ratchets | [simplify-audit](../simplify-audit/SKILL.md), unless `code-audit` already ran it |
| Agent instructions, skills, gates | [harness-audit](../harness-audit/SKILL.md) `full` |
| Does this project do what it exists for? | Check behavior and docs against stated user goals and real workflows |
| Tests that cost more than they catch, and gaps that would hurt | [test-audit](../test-audit/SKILL.md) |
| History and friction | Use [harness-audit](../harness-audit/SKILL.md) `usage` for 30 days of recurring errors, slow tools and CPU/RAM bottlenecks, and [test-audit](../test-audit/SKILL.md) for CI failures and real catches. Route a skill's own failures to [eval-tune](../eval-tune/references/skill-eval.md). |
| Speed and cost | Profile paths people wait for, including CI wall time and repeated DB queries, network calls, logging and jobs. Separate human/agent-blocking from background wall time, note cold vs warm timings and eligible run count, and estimate 30-day savings against fix cost. |
| Real use | Walk the main paths of the product or CLI as a user, on test data or a copy, and note every wrong, slow or confusing step |
| Security | Trace trust boundaries, auth, input validation, and secret handling only where there is a trust boundary |

Each scout returns candidate hills with evidence, the number that would move
and the files involved. "Nothing worth doing here" is a good answer.

## 3. Pick the hills

Merge findings with one cause and rank by likelihood × impact, 1–10 each, so
scores run from 1 to 100. Then, from the top, reproduce each claim yourself or
have a scout who did not make it try to refute it. Check only the hills you are
about to climb and mark the rest provisional. Note anything below the owner's
bar on the board and don't climb it; with no stated bar, use 5. That drops only
trivia: a wrong number users probably see is 7 × 8 = 56, a rare typo in a log is
2 × 1 = 2. The ranking decides what gets climbed first. Look first for a
deletion that would make several hills disappear.

Every hill on the board has: the outcome, today's value and the command that
prints it, the checks that must stay green, the files it owns, and when to
stop. Give each a shape:

- **Fix:** one known change with an obvious check. One worker.
- **Climb:** one number to push. You set the target and stop rule; one worker
  runs the climb loop itself, without subagents: freeze the measurement, change
  one thing, measure, keep or revert.
- **Contest:** the right shape is unclear and costly to get wrong. Solicit
  independent design or implementation proposals against the same brief and
  constraints, compare them on evidence, then build the winner.

If a hill has no number, use a check that fails today and passes when done.
To prove a check still catches a fault, plant one and confirm the failure names
it, then confirm a clean run passes; a command that never ran also fails.

## 4. Climb in parallel

Fill every slot with hills that own different files, each in its own worktree.
When one finishes, start the next at once; don't wait for the batch. Hills that
share files queue behind each other or batch into one worker. If a hill changes
something other hills build on, land it first.

Brief the outcome, number and invariants. Workers choose their steps, verify the change, run the full check, and commit on their branch.
Encode mechanically enforceable agent-facing rules in types, lints, or tests;
verify enforcement, then delete the replaced prose entirely.
Tag batch PRs and branches with a short hunt label for triage and closure.
Use [dispatch](../dispatch/SKILL.md) to ready PRs or close those not needed. Landing stays with the lead.
Isolate speed measurements or alternate before and after for at least three
rounds. For speed or cost, probe large data and slow or dropped networks
where relevant. If a commit is blocked, return one patch per hill with evidence.

Park a fix or contest after three failed tries at the same check; a climb
follows its own stop rule. A worker's warning or refusal to go on is something
to check, not a reason to drop the hill.

## 5. Land one at a time

You are the only one landing. For each finished hill, read the diff, combine it
with the current base the way the repository does (rebase or merge), and rerun
its measurement and the full check on that exact result. Two wins can cancel
out, so a number from the worker's branch does not count.
Check that the measurement ran the new code: a command that uses a deployed or
installed copy shows no gain until that copy is updated.
Reject a change that games its measurement, adds more than it is worth or
weakens a safeguard. Changes to stored data, money, permissions or gates get
one review on the final version; verify small corrections yourself. Never mix
hills in one commit, so each can be reverted alone.

## 6. Go again

Scout again when the hills run out: the changed areas, the angles that found
the most, one angle nobody has tried, and, where one exists, a check against an
outside source of truth. Tell scouts what was already found and rejected. A
confirmed mistake that could recur goes through [prevent](../prevent/SKILL.md).

An empty round finds no hill above the bar. Stop after one, or two for speed or cost
climbs. One empty round suffices there if an independent review probes the weakest
claim and you resolve material risks it raises. Stop at the deadline, budget
or user limit, or when only parked questions remain. Keep the bar fixed.
Before finishing, verify the full check on the landed head, walk the main
path again and close workers and worktrees that hold no unlanded work.

## Report

Update and link the saved run ledger at the top. Lead with what is better for
the owner and a `compare/<base>...<head>` link. Lead any ranked fixes, landed or
deferred, with a compact `# | Fix | ROI | User-facing impact` table (plain English:
what actually changes for the user). Then:

- **Landed hills:** hill, before → after, commit SHA, worker thread/session link;
- **Scouts & backlog:** angle, scout thread link, unlanded hills (score + why deferred);
- **Tried & dropped** (thread link + why), net lines added/removed, and skill/harness friction observed;
- **Parked questions** (each with your pick) and **how to undo** any hill.
