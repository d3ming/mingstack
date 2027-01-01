# Auditing Existing Tests

## Verdict on an existing test

Answer from the test body and the code it calls, quoting the deciding line. Take the
questions in order; the first that gives a verdict ends it.

1. **Does it run code the product runs?** It calls only test helpers, a
   repository's own non-product CI/DevOps/hook/policy/harness scripts
   (unless that tooling is the shipped product or the test guards live
   user/operator data), or a function nothing calls that is also not exported
   or documented as public API: `DELETE`. Cite the search or rule owner.
2. **Does anything live depend on what it protects?** Live: a shipped
   feature, a public API, a command people or agents run, a scheduled job, a
   published output. Name it. A removed or paused feature, or an experiment:
   `DELETE`, citing where it was removed or paused. Could not trace it either
   way: `DOUBT`.
3. **What would break it?** Name one change to one product line that makes
   it fail and that a user, a caller or a stored value would see. If only
   wording, log text, formatting nothing parses, argument order or private
   names would: `DELETE`. Output another program or a published artifact
   parses is a contract, not formatting.
   If the test looks brittle, run it in scratch on two independent edits
   from a passing baseline. A harmless change must pass and a real break
   must fail for the expected reason. If either misses, check the actual
   output and repair any gap in protection before deleting the test.
4. **Does another test fail on that same change?** Check the journeys first,
   then the same file. Name the test and the assertion. If one does:
   `DELETE`, or `MERGE` when this test carries an input or assertion the
   other lacks. "Probably covered" with no test named is not an answer.
5. **Where does its expected value come from?** A source from the list, or
   `restates-code` or `mock`. Those two give `WEAK`: it is the only thing that
   fails on a real break, so it stays, listed as proof to improve. Never
   delete a test for its source alone.
6. Otherwise `KEEP`.

A `DELETE` from questions 1 to 3 that rests on reading alone, with no search
or record to cite, is `DOUBT`. So is any `DELETE` or `MERGE` resting on a
guess at question 3 or 4 when the test guards money or other figures people
act on, persisted data and its recovery, migrations, permissions, secrets, a
publish or deploy decision, or concurrency. `DOUBT` stays and is listed.

One line per test, nothing else:

```text
<file>::<test> | KEEP|DELETE|MERGE|WEAK|DOUBT | q=<deciding question> | reader=<live dependant or none> | breaks_on=<file:line and the change, or none> | covered_by=<test or none> | source=<answer 5 or n/a> | <reason, under 20 words>
```

## A verdict is a proposal: break before you delete

Judging redundancy by reading is wrong more often than right. Before a
`DELETE` or `MERGE` from question 4 lands:

1. List each distinct assertion the test makes and each branch or argument
   value a live caller can reach in the code it calls.
2. For each, make the `breaks_on` change in a scratch copy or worktree, run
   the narrowest set of tests that includes `covered_by` (without the
   candidate), and restore the line. Never commit a break.
3. The test goes only if some other test fails on every break. Some caught
   and some not means it stays.

A mutation-testing tool (mutmut, Stryker, PIT, cargo-mutants, go-mutesting)
does step 2 at scale; use it when the repository has one. Set a cap before a
large round of breaks (candidates, or minutes of run time) and report what is
left when it is hit.

Keep without a break check any test with a recorded catch of a real defect,
and any test that is the only one passing some flag or argument value through
a live command.

## Cleanup

Delete in the same change what dies with the tests: fixtures, helpers, data
files and allowlist entries nothing else uses. Product code that only deleted
tests called is a finding for the user, not a silent deletion.

## Helper agents

Where the harness and the repository allow helpers, give one agent at most 15
tests and state its task against the easy answer ("prove this test is
needed"). A small model is fine at that batch size; have a stronger model
re-check every test the first called removable before anything is deleted.
