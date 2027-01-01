---
name: dispatch
description: Choose when to delegate, how to match task difficulty to model capability and effort, how to write a self-contained worker brief, and how to budget cross-vendor reviews. Host-agnostic.
metadata:
  suggested-level: builder
---

# Dispatch

The lead owns the outcome and its proof. Use your host's native or cross-provider
delegation tools; host-specific tool names, routing policies, and effort option keys
belong to the runtime, not this skill.

## Choose the work

Keep bounded sequential work local. Delegate when authorized and useful for
independent slices, a large evidence sweep, a capability only another model or
tool has, or independent review. Give parallel writers disjoint ownership and
separate worktrees. A request for a worker never authorizes starting a new
standalone session.

Choose by the decision the recipient must make. Honor named skills; otherwise
match the task to the destination's skill descriptions and invocation policy.
Use explicit-only skills only when requested, and no skill for a plain lookup.

## Match capability and effort to the decision

`metadata.suggested-level` hints at work level (`scout`, `builder`, `writer`, `deep`)
and optional `metadata.suggested-effort` hints at reasoning effort (`low`, `medium`, `high`);
neither opts into a priority/fast provider service tier.
Follow task needs, explicit user selections, and host policy.

Start from the role's pinned settings when defined, not the lead's inherited
model blindly. Use a lighter, faster model and lower effort for bounded lookups
or mechanical edits with a decisive check. Raise capability and effort for
competing explanations, costly mistakes, or weak independent checks. A large
inventory can be easy; a one-line change to a payout rule can be hard. Judge the
task you hand over, not its subject: a bounded lookup stays lightweight even
when the topic is money or safety, or the user is frustrated.

- Defer model selection, routing policies, pauses, and usage limits to the
  host's routing interface.
- Never fold published prose for people (articles, research reports, decision
  memos) into a code or analysis worker's brief. First a `builder` or `deep`
  worker returns verified numbers, charts and raw findings. Then a separate
  `writer` pass, told to load [write-better](../write-better/SKILL.md), drafts
  or edits the piece from those outputs and cold-reads it.
- Other prose someone will rely on, skills and prompts included, also gets its
  own editing pass, not one folded into implementation. Reserve `writer` for
  pure prose drafting or editing once design and facts are settled; designing
  a new skill, prompt architecture, or anything that mixes code with prose
  starts on `builder` or `deep`.
- Pass effort through the host's runtime option. Asking a model to "think
  harder" in prose does not change runtime effort.
- Respect user selections and repo allowlists. Never silently downgrade a pinned
  request or switch providers without approval when the requested route is
  unavailable.
- A rate-limit error is a routing problem, not evidence that the task needs more
  reasoning.

## Brief and verify

Write a self-contained brief even if context is inherited. Use the templates in
[routing and briefs](references/routing-and-briefs.md) and always state four
things explicitly:

- **OWNS**: exact goal and what it is for, so the worker can make the right
  call when the plan doesn't fit; files/modules; and base commit SHA
  (isolated worktrees omit uncommitted parent edits).
- **MUST NOT TOUCH**: out-of-scope files, forbidden actions (push, publish,
  spawning subagents), and stop conditions (`BLOCKED` / `SCOPE`).
- **DONE MEANS**: state the user-impact outcome or real-world invariant in
  plain English first, paired with an exact command or observable check that
  proves it; internal metrics or counters alone are not enough. Run checks
  after rebasing onto the current base branch. For PR work, ask the worker
  to drive it to verified, low-risk and ready, or prove it unnecessary and
  close it when authorized. Hold routine handback until then. Surface blocked
  work, scope changes and approval decisions promptly.
- **HANDS BACK TO**: the lead (or durable file/branch destination), plus any
  other agent waiting on the result, which the worker tells directly. A
  worker that stops brings the options and the one it recommends, not
  only a question.

### Check-ins for long-running work

Use the host's check-in policy where available, naming the progress channel in
the brief. Each check-in says what changed, what's next, and what's blocked;
skip routine all-clear reports. Report blockers as soon as you find them.
At check-in or handoff, also surface avoidable repeated effort even when
unblocked, with observed cost and evidence.

Before dispatch, split long blocking steps where feasible so the worker can
still check in. A missed check-in means progress is unknown, not that the task
failed; reconcile the run and any side effects before retrying or replacing it.
Use host-supported stalled-run signals when available, not polling loops.

For architecture or scoping briefs, use moderate capability for scoped,
reversible work and reserve higher capability for genuinely ambiguous,
cross-system, or hard-to-reverse calls. At either level, give the user's
problem, desired outcome, and constraints and leave the protocol and options
open.
Have architecture and integration workers first read both sides' top-level docs and CLI `--help` and check existing adapters, providers, and plugins.
Ask them to challenge the brief's premise if a simpler built-in connection meets the goal.

A read-only brief cannot enforce permissions; preserve host sandbox wrappers.
If a real check disproves an approach, escalate the failing evidence and
unresolved question to a stronger eligible worker rather than looping blindly.
Stop and involve a human after three failed verification rounds (ceiling rule).
Verify the returned result yourself before accepting it: command output,
checkout state, and the result people use. Before calling user-facing work done
or asking the user to try it, have a cheap tester walk the user's main path on
the live surface with real data; a placeholder, stub or "unknown" state is not
done. Keep the goal open while any worker or check is pending, and run work
that depends on another result, or publishes, one step at a time.

## Review budget

For scoped changes, verify directly. Use independent review when requested,
required or when broad work leaves material doubt. Ask a different model
family than the builder to verify the real outcome and look for needless
complexity or shared blind spots. Use fresh context, raw evidence and a
falsifiable question. Judge findings yourself and verify small fixes directly.
Cap verify-and-simplify work at three rounds by default, five for material
risk. Stop sooner when risk is low or the failed-verification ceiling is hit.
Bring any remaining decision to the lead with evidence. Panels require a request.
