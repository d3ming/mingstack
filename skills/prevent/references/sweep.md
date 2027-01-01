# Sweep: find recurring mistake classes

Look back over a window, find the mistakes that keep recurring, and fix each
class once.

Assume every contributor is an agent that sees only the files it opened, copies
the nearest example, and takes the shortest path that passes the push gate. A
change that looks right from one file should be right for the whole repo.

## 1. Collect the window (default: the last 7 days)

- Check `git rev-parse --is-shallow-repository` first; if shallow, note that
  history is truncated before drawing conclusions.
- Fix commits and reverts on the main branch: first sample 20 recent titles
  (`git log --first-parent -n 20 --format='%h %s' origin/<main>`) to match the
  repo's commit-title style, then filter `--first-parent --since=<date>` (so
  branch and merge commits are not double-counted) and read each body and diff.
  Zero matches on a non-empty window means the filter missed the repo's style,
  not a clean week — widen the filter and re-run.
- Red CI or post-push check runs, and their failure lines.
- Findings from reviews and red-team runs.
- Corrections: session memory notes changed in the window (for example
  `~/.claude/projects/<project>/memory/` in Claude Code) and any corrections
  log the repo keeps.
- Harness refusals and retries in local transcripts (for example
  `~/.claude/projects/<project>*/` and `<session>/subagents/` in Claude Code);
  the `harness-audit` skill's `transcript-usage.py` groups them. A hook
  refusing the same command shape twice is a class too.

Say what the window covered and what it could not read. Most of a week's fixes
harden a feature landed that week; that is iteration, not recurrence. Count a
fix toward a class only when the same mechanism shows up across features or
weeks.

## 2. Group into classes

A class is one mechanism, not one symptom: "a constant added without its row in
the registry", not "FOO_SHARE missing". A class counts once it has happened
twice. One occurrence goes through `SKILL.md` as usual.

## 3. Find the rule and its enforcer

For each class, name the rule it broke and what enforces it: a check that
fails, a command that refuses, or only prose (an instruction file, a skill, a
memory note). Prose broken twice is the strongest candidate. A rule nothing
enforces and nobody has broken in a month may be cut instead. Drop a prose rule
from agent instructions once its mistake can no longer happen (covered by
architecture, types, or a gate).

## 4. Fix at the highest level that works

1. **Remove the way to make it.** One owner per fact, one supported path; delete
   the old way and the dead examples an agent would copy.
2. **Make it unwritable.** A required argument, a narrower type, an import that fails.
3. **A check whose error names the fix.** If the pattern is already common,
   fail only when a change adds more.
4. **A test**, under the repo's rule for admitting tests.
5. **Prose last**, only for a judgment call, in the narrowest file that loads
   when it is needed.

Score each class frequency × severity from the evidence, on these anchors:

| | 1 | 4 | 7 | 10 |
|---|---|---|---|---|
| Frequency | once a quarter | monthly | weekly | daily |
| Severity | a few agent minutes | red main, or blocks other agents | wrong stored or published value caught before it does harm | money lost, data lost, or private data public |

Under 5, open an issue and leave the code. Above it, `SKILL.md` Disallowed
guards and Step 2 still decide whether a guard is allowed and whether it
costs more than the recurrence.

## 5. Prove each new enforcer on the real past mistake

Check out the parent of a commit that made the mistake and show the new check
or refusal fails there and passes on the main branch. A check never seen failing
on a real instance is not landed. When an enforcer already exists, run it the
same way: if it catches the old mistake, the class is closed or the enforcer
only needs to move into a gate. One commit per class, with the evidence in its
body. For read-only proofs, `git worktree add --detach <scratch path> <commit>`
keeps the main checkout untouched.

## Report

One row per class: the class, its occurrences (commits, runs, notes), the rule
and its enforcer before, the level chosen and why a higher one did not work, and
the proof command with what it printed. Classes left as issues get their links.
