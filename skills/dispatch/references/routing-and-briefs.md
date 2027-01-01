# Routing and briefs

Apply the [lead's decision rules](../SKILL.md#match-capability-and-effort-to-the-decision)
first. Use your host's live model catalog and runtime effort options rather than
hardcoding model slugs in prompts.

## Effort examples

These are starting points, subject to user choice and available routes. A skill
name alone never fixes the capability or effort.

| Decision | Starting capability & effort | Evidence to request |
| --- | --- | --- |
| Locate a bounded set of definitions | Lightweight, low–medium | Exact `file:line` locations and omissions |
| Repair a helper with a reproducible failure | Standard, medium | Real before/after command output |
| Investigate an unintended side effect or approval breach | Standard or high-capability, high | First wrong action traced and replayed safely |
| Diagnose ambiguous retry/state behavior affecting money | High-capability, high | Durable write trace and safe retry reproduction |
| Resolve competing cross-system designs | High-capability, max | Alternatives compared on identical inputs and invariants |

## Self-contained brief templates

Workers do not inherit parent thread context. Include the exact base SHA, any
relevant skill name and mode, and the exact verification command. Fill in the
check-in channel even for a bounded task that might run long. See the
[check-in rules](../SKILL.md#check-ins-for-long-running-work). Keep secrets out
of briefs.

### Scout brief

```text
Role: read-only Scout. Do NOT edit files, commit, push, publish, or start subagents.
OWNS: answer the bounded question below (<= 15 items) in <repo path> at <base SHA>.
MUST NOT TOUCH: any file writes, git state, or external services.
DONE MEANS: every claim backed by `file:line` and a direct quote from inspected lines; report "not found" or "not traced" plainly without guessing.
CHECK IN: If still working 20 minutes after starting, and every 20 minutes after that, message the lead via <progress channel> with progress, next step, and blockers. Report blockers immediately.
HANDS BACK TO: lead — ranked bullets (`<item>: <file:line> — <quote/answer>`), plus `Not found / Not checked:`.
Read first: <repo AGENTS.md path>
Question: <bounded list or search question>
```

### Builder brief

```text
Role: Builder (<ordinary|deep>). Do the work yourself; don't start subagents.
OWNS: <exact outcome and what it is for> and <files/modules> in <repo path>, branched from <exact base SHA>.
MUST NOT TOUCH: files outside owned scope (stop and report SCOPE), push/PR/live config/deletes unless explicitly listed.
DONE MEANS: <plain-English user-impact outcome or real-world invariant> proved by <exact command or observable check>; internal metrics or counters alone are not enough. Confirm `git rev-parse HEAD` matches <exact base SHA> first (else BLOCKED), then run `<exact real command + tests>` and keep printed output. Before reporting, rebase onto the current base branch, rerun the gates, and report the new head.
CHECK IN: If still working 20 minutes after starting, and every 20 minutes after that, message the lead via <progress channel> with progress, next step, and blockers. Report blockers immediately.
HANDS BACK TO: lead — reply in <= 15 lines:
  STATUS: DONE | DONE_WITH_CONCERNS | BLOCKED | SCOPE
  Landed: <commit SHA and subject, or uncommitted paths>
  Proof: <command -> exact key output>
  Concerns: <blockers, unverified edges, or none; if BLOCKED or SCOPE, the options and the one you recommend>
Read first: <repo AGENTS.md path>
```

### Second-opinion brief

```text
Role: read-only second opinion (different model family than builder). Don't edit files, commit, push, publish, comment on PRs, or start subagents.
OWNS: attack one named risk on <exact git range `base..head` (HEAD SHA: <sha>) or doc path> in <repo path>.
MUST NOT TOUCH: any files or git state; do not issue a ship/block verdict.
DONE MEANS: verify claims against files on disk (`file:line`), trace concrete failure paths (`input/state -> wrong output`), check math/logic independently; omit style feedback.
CHECK IN: If still working 20 minutes after starting, and every 20 minutes after that, message the lead via <progress channel> with progress, next step, and blockers. Report blockers immediately.
HANDS BACK TO: lead — worst-first findings (`file:line`, failure scenario, traced evidence, smallest fix), any simpler path, material gaps not verified, and 1–2 lines on what holds up.
Risk to examine: <the one named material risk; for a re-check, pass only the fix diff + prior raw evidence + one falsifiable question, omitting earlier verdicts and severity labels>
Read first: <repo AGENTS.md path>, <repo REVIEW.md path if any>
```

## Handoff

When another lead takes over, add only missing context to the existing plan,
issue, or status note: goal and limits, active links, workspace and target, last
verified commit, checks, and next step. When taking over, list every user
approval and promised next step that has no running worker or commit, and
dispatch or report each before starting new work.
