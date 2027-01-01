# Apply a harness audit

For a separately requested fix or bootstrap. Start from approved findings,
use the owning repo’s workflow, apply only the requested scope, and preserve
contracts, unrelated work and approvals. Prove a new mechanical rule with a
violation and a normal pass.

Use the [instruction guide](../../eval-tune/references/prompt-engineer.md) for wording,
[eval-tune](../../eval-tune/references/skill-eval.md) for one skill’s behavior, and
[prevent](../../prevent/SKILL.md) for recurring failures. The placement
table is in [instructions](instructions.md#where-a-rule-goes); the keep list is in
[SKILL.md](../SKILL.md#keep).
Verify the installed or live surface the change affects.

If the repo adopts the optional bundled ratchets, run `instruction-budget.py --write`
after cutting instruction files and run `instruction-budget.py` and
`instruction-text-check.py` in its lint gate so the cut holds.

After a large prune, run `prune-check.py --root <repo> --base <merge base>`. Fix
every BROKEN line and justify every CHECK line. Have a fresh read-only reviewer
argue cuts back, restore what it wins, then rerun the check on the final head.

## Repeat until the repo's agents behave

A clean re-audit does not show that agents behave better. Run
[`/eval-tune harness-audit`](../../eval-tune/references/hillclimb.md#7-climb-a-repo-and-the-skill-that-fixes-it),
which scores each fix with fresh agents.

## Bootstrap a new repository

For a repository with no harness history or transcripts yet:

1. **Baseline the commands.** Run build, lint, type check and tests; note wall
   time, failure clarity and output size. Give a flooding command a quiet
   summary mode that writes full logs to a file.
2. **Harden the 3–5 interfaces agents hit most:** clear `--help`, strict flags,
   closed JSON schemas, actionable errors, no overlapping wrappers.
3. **Write root instructions of about one screen:** what the repo does, entry
   and verification commands, data and approval boundaries, non-obvious
   gotchas. No directory trees, generic practice or style bans.
4. **Add skills only where guessing hurts** (fast-moving CLIs, internal SDKs,
   recurring multi-step work), following [skills](skills.md#what-a-good-skill-does).
5. **Make done checkable:** must-hold rules in hooks, lints or CI (one
   violation, one pass), a render-and-inspect loop for visual output, and a
   way to catch or roll back a bad change after merge.
6. **Finish** with `agents-md-audit.py` and `skill-deps.py`. Optionally adopt
   `instruction-text-check.py` and `instruction-budget.py --write` (and add
   them to the lint gate) if the repo wants automated size and history ratchets.
