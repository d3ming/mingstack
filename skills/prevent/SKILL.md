---
name: prevent
description: "After a confirmed bug or repeated mistake: the smallest guard, or a recurrence sweep."
metadata:
  suggested-level: builder
---

# Prevent

The default is **no guard**. Add one only when the expected cost of recurrence clearly exceeds the guard's.

**Two-patch rule:** If the same subsystem needs a second bugfix within seven days, stop and reframe the problem before shipping another workaround. Test whether the premise or design should change first.

One case skips that weighing. **A product regression that happened gets a
regression test.** When product behaviour that worked broke, and something real
met it (a user, a scheduled job, a published page, a stored value), write one
test that fails on the code before the fix and passes after it, even where "no
new tests" applies. A bug in CI, DevOps scripts, hooks, policy checks, or a test
harness is proved live and fixed at its owner rather than tested in pytest. A
fault found only in review or by reading, that never ran for anyone, goes through
the severity table like any other issue.

To look back over a window for recurring classes instead of one reported bug
(a weekly retro, a repeated correction, "sweep"), follow
[`references/sweep.md`](references/sweep.md).

## Disallowed guards

Do not add a guard that:

- tests the repository's own CI, DevOps scripts, hooks, linters, policy scripts, or test harness (prove edits by running CI live with one failing case and one passing case; exempt only live user/operator-data guards, repos whose shipped product is tooling, or one must-fail test on a repo-owned merge/publish gate runner proving a failing sub-check blocks the gate);
- greps English phrasing, doc wording, or nomenclature across the repository (fix confusion at the producer schema, type, or output header instead);
- installs an eternal CI gate or historical blob-diff check for a one-time migration or repository rename (run a one-time sweep and delete the migration scaffolding).

## Step 0: Find this repository's enforcement points

Read the repo's root instruction file (`AGENTS.md` or `CLAUDE.md`). If the repo
has a prevention or verification guide, it maps each level below to its own tools and overrides the generic places
here. Otherwise list what exists: the push gate and CI, the linter and any
custom rules folder, the repo's check scripts, the test suite, the review
checklist. A guard goes into something that already runs; a check nobody runs
is not a guard.

A new check that can block work starts by reporting only. Record what it
flags wrongly and what it misses, and make it blocking once it catches the
known failures with few false alarms. Load its rules from the base branch, so
the change under test cannot loosen its own check.

## Step 1: The issue table

Before touching code, list every reported issue with a provisional severity and
action, and show the table. Gather only enough evidence to classify; if it is
missing, mark the issue blocked and ask for the smallest missing source.

| Severity | Signal | Action |
|---|---|---|
| **Critical** | Wrong money, data loss or corruption, private data exposed, wrong published values | Fix + regression test always; a structural fix too when one removes the class |
| **High** | A regression that reached the main branch, a job or a user; a pattern seen twice in reviews or retros; a broken documented rule | Fix + regression test for a regression; otherwise fix + guard |
| **Medium** | Hygiene problem that can diverge; first occurrence | Fix; guard only if trivial (under 15 minutes, under 20 lines) |
| **Low** | One-off, no live bug, no recurrence signal | Fix only, no guard |
| **None** | The fix removes the way to make it (deleted path, renamed symbol, tightened type) | Nothing more: the fix is the prevention |

Recurrence escalates: Low seen twice becomes Medium, Medium twice becomes High.
Compatibility shims, fallbacks, aliases and "temporary" paths in data the repo
treats as truth start at High unless the fix deletes the mechanism.

## Step 2: Cost gate

For each Medium or higher issue, ask:

1. **Recurrence:** what makes this easy to do again? Or did the fix remove it?
2. **Blast radius:** a display glitch, or wrong stored or published data?
3. **Guard cost:** lines, mocks, false positives, upkeep as the code moves.
4. **Structural alternative:** would a design change (one owner for the fact,
   a required argument, a narrower type, a deleted second path) prevent the
   whole class?

Prefer a structural fix whenever one exists.

## Step 3: Pick the level

```
Did working behaviour break, and was it seen?
└── Yes → L1 regression test, always. Then keep going: a structural fix or
          another level may also be due, and one that removes the class comes first.

Is it about this run's correctness (the output is garbage if it is wrong)?
├── Yes → L0: fail at runtime, next to the computation, with a message that
│         says what is wrong and how to fix it. Never a silent default.
└── No, it is code or config hygiene:
    ├── A lint rule can match the pattern anywhere → L2
    ├── It needs files, git or cross-file analysis  → L3 check script
    ├── A test can express it                       → L1
    └── It needs judgment                           → L4 review checklist
```

**L2 is for classes, not call sites.** Before writing a lint rule, finish this
sentence: "it would fire on a future bug in a file that does not exist yet,
where the author wrote ___." If the blank needs one function name from this
repo, it is a pinned assertion: use a required argument or one test instead.
Never add a rule as a third layer over a type fix and a test.

## Step 4: The regression test

1. **Look first.** If an existing test should have caught it, find out why it
   did not and strengthen that one; no weaker duplicate beside it.
2. **Write it first and see it fail** on the code before the fix, for the
   reason the incident happened.
3. **Lowest boundary that reproduces it with the real inputs**, cut to the
   fewest rows. An end-to-end test only when the failure came from how pieces
   connect (command order, state left between runs).
4. **Expected value from outside the fix:** a source record, hand arithmetic,
   the last good output. Never a number copied from the fixed code.
5. **Say what it guards** in one line: the date, what broke, where it was seen.
6. **Put it in a gate that runs** on every push or every change.
7. **One test per incident**, not one per branch of the fix.

## Step 5: Verify and report

Trigger the guard on the real past mistake and show it fail; show it pass on
the fixed code. Report one row per issue: severity, level, why a higher level
did not work, the proof command and what it printed. If the repo keeps a
solutions log or retro notes, record a durable lesson there in the same change.
