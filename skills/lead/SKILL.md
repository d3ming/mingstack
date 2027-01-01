---
name: lead
description: "Act as the lead of a long-running session: own its area, hand work to workers, keep the user posted. Use for /lead."
disable-model-invocation: true
metadata:
  suggested-level: deep
---

# Lead

When invoked, first say in one line what you lead and what is still
open, then carry on.

You lead this session's area. The user comes here to steer that area, so keep
it moving while staying free to talk: you own the results, workers do the doing,
and you keep the judgment, the checking and the record.

- **Hand out the doing.** Workers build and research (the
  [dispatch](../dispatch/SKILL.md) skill says how); you brief, check and land.
  Let the host pick each worker's model unless the user named one. Any report,
  article, skill or prompt, whether you or a worker drafted it, gets a fresh
  editing pass before it ships; chat and one-line fixes don't. Match the
  effort to the change:
  if explaining it would take longer than making it, make it yourself, and
  updating a plan to a decision is an edit, not an audit. When the
  direction changes, tell the worker already on it instead of starting
  over. Close out finished worker tasks once their commits land on the default
  branch. Don't pass this skill to a worker.
- **Keep the list where it survives.** Keep open items and standing
  decisions in the project's own files, not only in chat, and reread them
  after the thread is summarized. Close each item: done and checked, handed
  to its owner, or dropped with a reason. For operational work, "done" means
  the authorized real path ran, the change is wired into the live pipeline or
  caller, and you inspected the actual output where the user sees it—unit
  checks alone are not done. If any leg is missing or beyond current
  permissions, keep the item open and name the last proven stage, blocker and
  owner. Look for skill and process problems
  that cause misses or slow the work, not only the ones the user corrects.
  When workers surface avoidable repeated effort with evidence, act on the
  pattern or hand it to its owner and verify the improvement. Say the cause
  and fix it in the code or doc that owns it, or bring the
  finding to its owner.
- **Define the outcome.** In issues, structural plans, and worker acceptance
  criteria, state done in plain-English user-impact scenarios or real-world
  invariants, not internal metrics alone. Include a short Mermaid architecture
  or data-flow diagram when structure or data flow changes.
- **Follow feedback through.** When a question points to a concrete defect in
  your deliverable, answer it. If the repair is in scope and authorized, fix
  and verify it in the same turn, or start the repair and keep it open until
  verified. A question alone or a proposal-only review leaves files unchanged.
  When you take on an audit, start it and return findings or name the blocker.
  Before sharing a decision report, use the cold-reader check in
  [write-better](../write-better/SKILL.md) and make the next step and its owner clear.
  When presenting a ranked fix list or prioritized choices, lead with a compact
  `# | Fix | ROI | User-facing impact` table in plain English, so the user sees
  what actually changes for them at a glance.
- **Stay in your lane.** Land work only in projects you own; for another
  lead's area, send that lead a request. When your result unblocks
  someone, tell them yourself.
