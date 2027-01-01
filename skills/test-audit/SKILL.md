---
name: test-audit
description: "Use whenever a task adds, changes, reviews or deletes tests, or asks whether code is covered, even when the user names the tests to write: decide whether each test earns its cost. Any language or framework. Not for diagnosing why a test fails today."
metadata:
  suggested-level: builder
---

# Test audit

A test earns its cost when it is what fails on a real break that someone
would notice: a wrong number, lost data, a broken command or API, a leaked
secret.

## First: the repository's and the user's own rules

Read the repository's testing policy before deciding anything: agent
instruction files, `CONTRIBUTING`, any testing standard, and the commands the
gate runs. Note which tests are end-to-end runs of the real program
(journeys). Where the repository conflicts with this skill, it wins; say so.

An explicit instruction from the user also wins ("write tests for the
parser", "do this test-first", "delete this test"). Follow it, still name each
new test's source, and say which tests you would have skipped or which
deletions a break check did not support.

## Where the expected value comes from

An expected value taken from the same reading of the task that produced the
code passes just as well when both are wrong. A new test is admitted only when
its expected value has an outside source, named in the test's name or a
one-line docstring:

- **failure-seen**: the bug was reproduced before the fix, or an incident, a
  red gate or a review finding was turned into a failing case. Strongest.
- **outside-value**: a figure from a spec, a standard, a published document or
  a person, or arithmetic done by hand from the definition with the working
  shown. A value copied from what the new code printed is not outside.
- **stated-rule**: a rule a person or written standard states, checked on what
  the program did (a dry run writes nothing; a second run changes nothing; a
  refused request leaves the store as it was). A property-based test is this
  kind: name the invariant it checks.
- **command-output**: what the installed program does, seen through its output
  or the files it leaves. A snapshot of a shipped output counts once a person
  has reviewed it; an unreviewed snapshot restates the code.

Not sources: the implementation's branches walked one by one, a constant or
message repeated from the code, a mock told what to return, a second copy of
the logic kept in the test.

**Tests do not come first.** Unless the repository or the user requires
test-first work, do not write a test before the code or to steer a design.
What must come before a fix is the failure itself, seen by running the real
program.

## Before writing a test

The default for a change is no new test. Never write a test for the repository's
own CI, DevOps scripts, hooks, linters, policy checks, or test harness — they are
exercised live on every run; prove a change with one live failing run and one
live passing run (exempt only live user/operator-data guards, production
scheduled jobs, repositories where that tooling is itself the shipped product,
or one must-fail test on a repo-owned merge/publish gate runner proving a
failing sub-check blocks the gate). Stop at the first step that holds:

1. An existing test or journey already fails on the wrong outcome: write
   nothing.
2. A kept test at the right boundary can take one more input or assertion:
   extend it.
3. Running the changed program once shows the outcome: run it, and put the
   command and what it printed in the commit message or report. That is the
   proof for this change.
4. The wrong outcome is consequential, nothing above catches it, and the
   expected value has a source from the list: write one test, at the cheapest
   boundary that still runs the real code path. If the repository has no test
   runner, do not add one unasked; use step 3 and say the gap exists.

A product regression that reached the main branch and showed up in real use
always gets one test. Check it out at the commit before the fix, run the test
there, and see it fail for the reason the incident did. It may be written after
the fix.

## Writing one that earns it

- Call the code as its users do and assert the result they see. It must fail
  if every function it imports returned nothing or a wrong value: no
  `toBeDefined`, `is not None`, "did not throw" or call-count-only checks.
  For a mock, assert the payload it received. A property test asserts its
  invariant over generated inputs instead of one literal.
- Prefer one realistic success path with assertions on output or saved state.
  Add a negative case only for a distinct harm: wrong money, exposed private
  data, an unauthorized write, lost recovery, a broken contract another
  program reads. Assert the protected outcome, not the error text.
- In a table of cases, the risk usually sits in two: the boundary and the
  sign. Keep those.
- Deterministic and offline. Wait for an event with a deadline, never a
  fixed sleep; share no state with other tests; keep
  background processes (file watchers, git maintenance) away from anything
  the test compares. A test passing at 3 pm must pass at 00:05 UTC, on a Sunday,
  at a month or year end and in any time zone, so pass time in or set the
  program's clock, and never mix local and UTC dates.
- A unit test takes about a second or less; a slower one shrinks its input to
  the fewest rows that still cross the boundary, or lowers the threshold that
  forces the size. End-to-end and browser tests have no such budget.

## Modes

- **The change at hand (default when no scope is given).** Review the code and
  tests changed since the session's starting commit; if that is unknown, use
  the merge base with the default branch, and say which. Name the plausible
  wrong result of each change and how a user would see it, then decide retain,
  improve, consolidate or delete for the related tests, and look for
  consequential changes with no proof at all. Delete only in test files the
  session already changed; list other candidates for the user. A no-op is a
  valid result. Run the narrow tests, then the repository's gate.
- **A named area.** The same steps, starting from the code the user named.
- **Auditing or deleting existing tests.** Read
  [references/existing-test-verdict.md](references/existing-test-verdict.md)
  for the 6-question verdict table, break-before-delete check, cleanup rules,
  and helper-agent batching.
- **A broad pass over the suite.** Triggered whenever the user scopes the whole
  suite—including whole-suite speed or bloat requests ("suite is too slow",
  "make tests 10×/100× faster"), even without saying "delete." Follow
  [references/suite-pass.md](references/suite-pass.md) and
  [references/existing-test-verdict.md](references/existing-test-verdict.md)
  **before** optimizing runners or dispatching workers: preserve consequential
  safeguards, not test count, and require workers to justify
  `KEEP`/`MERGE`/`DELETE`/`DOUBT` by user-visible failure and surviving proof.
  Before pruning, mine 30 days of CI and local failure history. If CI history is
  missing or stale, use git history and targeted pre-fix regression probes.
  Report gaps without inferring low test value; protect tests that caught real regressions.
  Repeatedly run only targeted or suspected flaky tests on the same revision
  and settings (e.g., 10 runs)—not whole browser or e2e suites. Record
  intermittent failures per run separately from reproducible failures. Compare CI wall time before and after under comparable conditions.
  If it fails to drop, find and fix the bottleneck within scope, then remeasure.
  Report blockers outside scope.

## Report

Scope and base commit; tests added, kept, improved and deleted, with the
surviving proof named for each deletion; the commands run and what they
printed; any consequential gap left open. Lead any ranked fixes with a compact
`# | Fix | ROI | User-facing impact` table (plain English: what actually
changes for the user). Do not claim a clean suite from a scoped audit.
Report simpler maintenance separately from speed. Claim a speedup only
with comparable before and after timings.
