---
name: harness-audit
description: "Audit and simplify a repository’s agent harness. Find mechanisms to retire or combine across instruction files (AGENTS.md, CLAUDE.md, GEMINI.md, rules), the skill catalog, gates and permissions, usage and model upgrades. Read-only. Use eval-tune to change one skill or reword one prompt, and code-audit for code structure."
disable-model-invocation: true
metadata:
  suggested-level: deep
  suggested-effort: medium
---

# Harness Audit

Before proposing a repair, ask what would break if the entire mechanism
disappeared. Find what current models still need and what can go. The harness
is everything around the model: instructions, skills, roles, tools, hooks,
permissions, checks, limits, injected text and unattended runs.

The audit is read-only. Applying fixes, changing live settings, committing and
publishing are a separate task ([remediation](references/remediation.md)). Run
anything with side effects only in a disposable copy with test data. The code
itself (coupling, runtime state, module boundaries) and what `ARCHITECTURE.md`
says belong to `code-audit`; pass a finding there to it as a lead.

## Modes

Use the named mode or the one question clearly asked. Otherwise run `full`.
Read only the references needed for that scope. For `help`, answer and stop.
Resolve `<skill-dir>` from this loaded `SKILL.md`. Start every mode except
`help` with `python3 "<skill-dir>/scripts/scan.py" --root <repo>`: it runs
each scanner and names it, and each script's `--help` gives its options.

| Mode | Question | File |
| --- | --- | --- |
| `simplify` | Which whole mechanisms would we put back today? | [simplify.md](references/simplify.md) |
| `instructions` | Does each line of AGENTS.md, CLAUDE.md, rules and prompts earn its place, and is it in the right place? | [instructions.md](references/instructions.md) |
| `skills` | Is the skill catalog worth what it costs to load, and is each skill well written? | [skills.md](references/skills.md) |
| `gates` | Can an agent prove its work where it runs, and do its tools, hooks and permissions do what they claim? | [gates.md](references/gates.md) |
| `usage` | What do agents actually load, call, retry and break in this repo? | [usage.md](references/usage.md) |
| `ablation` | Does this specific text change behavior enough to keep? | [ablation.md](references/ablation.md) |
| `upgrade` | What changes after switching models with the same harness? | [upgrade.md](references/upgrade.md) |
| `full` (default) | Inventory, usage and simplification, then targeted checks | this file |
| `help` | Which mode fits, and what prompt runs it? Answers without auditing | [help.md](references/help.md) |

In `full`, start with `git ls-files --cached --others --exclude-standard`.
Also check relevant ignored settings and installed instructions, hooks,
permissions and jobs on each in-scope host. Omit secrets and name access
gaps. Identify owners, triggers and loaded evidence. Use [usage](references/usage.md)
to prioritize, or history and inventory when transcripts are unavailable.
Always run [simplify](references/simplify.md) in full, even on passing
mechanisms. Group layers by outcome and look for entire groups to drop.
Give every line of the root and nested instruction files a verdict ([instructions](references/instructions.md)).
Trace the commonest task, or the most repeated correction, through what the
agent loads (instructions, skills, memory, host config, role defaults) to
the file it copies, and compare that with what runs.
Use targeted checks to resolve the leading candidates.

For relevant `usage` and `gates` checks, including in `full`:

- **History retention.** Compare agent retention settings and the oldest
  accessible sessions with the window needed for failure mining and evals.
  Check whether short auto-trim (e.g., 30 days) cuts off useful history
  and whether six months or more is appropriate.
- **Parallel local verification.** In disposable worktrees, run representative
  tests, dev servers and DB snapshot operations concurrently. Check for
  collisions in ports, data paths and shared state.

## Target

Use the requested model or the deployed models and settings for the job ([vendor notes](../eval-tune/references/vendor-notes.md)).
Test whether a rule prevents a real failure on the models that rely on it.
Recommend encoding mechanically enforceable agent-facing rules in types, lints,
or tests, then deleting the replaced prose entirely once enforcement is verified.
Prefer improving what the model can see (tools, errors, checks, facts,
limits) over adding a rule. Removing a preset helps only when the model gets
the lever for that decision, such as a timeout it sets. A line only a smaller
worker needs belongs in that worker's brief; presets still help lower-tier
models ([Freehand](https://arxiv.org/abs/2612.02442)).

## Keep

Never remove these on a pattern match alone:

- Tests, schema checks, permission gates and safety reviewers.
- A completion check with written criteria.
- Approvals for destructive, irreversible or outward-facing actions. Flag a
  category-wide one ("ask before changing anything shared") for its owner to
  narrow.
- Exact commands for fragile or destructive operations.
- In a role definition, a line that role's own model still needs.
- A copy of a rule for a host or agent that never loads the original.
- Anything with a measured benefit now, or tied to a failure that still
  happens on the target.

## Evidence

Label each claim documented, observed or inferred. Read
[host loading and evidence](references/host-loading-and-evidence.md) before
calling text loaded, unused or too long. Prefer behavior over reading:
transcripts, retries, reverts, gate results. Record the revision, command,
exit status and evidence path for anything you run, and mark a check you did
not run "not reached", never passed.

Script matches are leads. Check history and blame for the original failure.
A clean run with a guard in place cannot prove it unnecessary. In any mode,
recommend removing a safeguard only after proving the original failure
obsolete or showing that a surviving owner catches it on the affected
paths: name its file and line, the condition it rejects and one bad input it
still accepts. Text that guards that input stays. Otherwise keep it and
propose a safe experiment.

## Report

Lead with the decision, mode, scope, model and evidence gaps. In `full` and
`simplify`, label each decision **delete**, **collapse**, **keep** or
**experiment**. Say what could disappear and what must remain. No safe cut
is a valid result.

Rank up to five decisions by likelihood × impact; list instruction-line cuts
in full beside them. Lead them with a compact
`# | Fix | ROI | User-facing impact` table: in plain English, what
actually changes for the user. Give the location, owner,
evidence, cost, failure at stake and verification. Separate hypotheses from
proved results.

Background: [principles and failure modes](references/principles-and-failure-modes.md).
