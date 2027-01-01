# Hill-climb protocol

Use this loop for multiple eval rounds on a prompt, agent, workflow, grader,
or skill. For a single targeted fix, the [core skill](../SKILL.md) is enough.

## 1. Freeze one measure and its guards

Pick one primary outcome tied to the job. Agree on the minimum worthwhile
gain, non-regression and safety floors, acceptable cost and time, total trial
budget (including final confirmation), and promotion rule. Describe the state
that counts as success. Freeze the checks before comparing variants.

## 2. Calibrate the evaluator first

Use deterministic checks on resulting state wherever possible. For judgment
that remains, ask bounded, observable questions and blind the grader to the
arm. Calibrate against human-labeled successes and failures from development
data. Record detection and false-alarm rates separately with denominators.
If the evaluator or its provider changes, recalibrate and regrade both arms
before comparing. Never silently fall back.

## 3. Split cases on two independent axes

- **Practice:** inspect traces, diagnose root causes, and choose edits.
- **Validation:** score both arms during development; use the scores to
  select among edits. Repeated selection can overfit validation, too.
- **Final holdout:** seal cases, traces, and scores from the people or agents
  doing the tuning. Do not run or score these cases during development. Use
  them once after locking the candidate, baseline, and evaluation settings.

Group duplicates and near-duplicates into the same split. If there is too
little data for all three splits, develop on practice with validation if
possible, report development evidence only, and collect new cases for
independent confirmation. Any split whose scores guide edits is validation,
even if it was called holdout or its traces stayed hidden.

Independently tag cases **capability** (hard tasks that probe what can be done)
or **regression** (working behavior to protect). Graduate mastered capability
cases to regression without moving them between splits. Keep routine successes
and negative controls alongside difficult failures.

## 4. Measure a paired baseline

Match tasks, inputs, tools, environment, and model settings across arms except
for the variable under test; start each trial fresh. Use at least three trials
per arm and task for a pilot, and estimate baseline variation before treating
small gains as real. At fixed valid `k`, compute per task:

- **`pass@k`:** at least one of `k` trials passed (capability).
- **`pass^k`:** all `k` trials passed (reliability).

Void incomplete, contaminated, or ungraded trials and record the reasons.
A valid run that breaks a guardrail is a failure, even if otherwise successful.
Replace voids only under the pre-agreed budget and rules. If either arm falls
short of valid `k`, mark the pair missing and report missingness by arm; do not
credit the remaining runs as a full pair. Fix recurring infrastructure problems
before comparing.

Use a git worktree for ordinary rounds. Use a separate copy only when the agent
under test must not see the repo's history or the answers, because a worktree
shares its git history. Make it copy-on-write where the disk supports that
(`cp -c`, `cp --reflink=auto`). Keep results and transcripts, and remove the
trial copies you made once the round is scored.

## 5. Change one cause per round

Use [error analysis](error-analysis.md) on practice traces to pick one cause.
Prefer repairing a broken tool or input, then fixing workflow structure, then
editing instructions when the evidence points there. State what should improve
and what must stay unchanged; do not combine independent hypotheses in one edit.

Run both arms under the same contract on practice and validation. Record
candidate-minus-baseline deltas on matched tasks, summarize them by split and
suite, and check the guards. Keep an edit only if it meets the frozen selection
rule on both development splits. A practice gain without validation support
does not justify promotion. Break ties within noise in favor of simplicity
only if the contract allows it and all floors hold.

Stop tuning after two flat rounds, when you reach the target, or when the
trial budget runs out. Inspect remaining practice failures instead of spending
more rounds on the same hypothesis. Do any context trimming or effort
calibration on development data before locking the candidate.

Only reaching the target means the goal is met. Report any other stop as
**not met** and name the limit or decision that ended it. Leftover budget does
not approve another round.

## 6. Confirm once on the final holdout

Run the locked candidate and original baseline on the untouched final holdout
using the frozen checks and paired comparison. Promote only if the candidate
meets the predeclared confirmation rule and guardrails. Report a miss or an
inconclusive result as such. If any holdout result informs further changes,
retire that set from confirmation and collect a fresh untouched holdout.

## 7. Climb a repo and the skill that fixes it

`/eval-tune <skill>` improves the repo it is typed in. The skill picks the fixes,
and gets better when a miss is its fault. The repo and the skill each have
their own exam, and neither score stands in for the other.

Settle these choices yourself. Ask only if no fair exam can be built. When the
repo has its own stricter eval or hill-climb standard (such as
`evals/HILLCLIMB.md`), follow that instead of the lighter defaults below.
Otherwise the defaults below replace the trial counts and the final holdout in
sections 3, 4 and 6, so report the result as development evidence.

| Choice | Default |
| --- | --- |
| Repo exam | Two tasks taken from recent real failures, two runs each, and one ordinary success, one run. Look in reverts, repeat fixes, issues and user corrections. Test what the skill improves: a job for a fresh agent if that is how agents work, or a command that reproduces a live defect if that is code. A command needs no agent and one run. |
| Skill exam | Up to two of the skill's stored cases, chosen before any scoring. They are in `evals/cases.json` beside its `SKILL.md`, or in its source repo if the installed copy has none. With no stored cases, use two other repos with known faults and harmless decoys. One run per version. |
| Target | Every run of the repo exam passes. Keep a repo change if more failure runs pass and the ordinary task still passes. Keep a skill change if it finds more faults with no new false alarm. |
| Rounds | Two repo rounds, with one skill round between them if a miss is the skill's. That is enough to see whether a better skill picks a better fix. |
| Agent runs | 21 besides this session. Three scorings of the repo exam take up to 15, running the skill once a repo round takes 2, and a skill exam on two cases takes 4. Any other check needs the user to raise the limit. |
| Run file | `~/.local/share/climb-runs/<YYYY-MM-DD>-<repo>-<skill>.md` (or `$CLIMB_RUNS_DIR` if set; on ephemeral cloud machines, set `CLIMB_RUNS_DIR` to durable storage or a repo-side path). |

Every agent counts, including one that a run starts. Tell each audit or trial
how many agents it may start. The default is none. Stop before a step that
could pass the limit.

A fair repo task describes the job without naming the cause. Its check reads
the result, fails on the old mistake and passes on a right answer. Try each
check on both before using it. If every task passes at the baseline, look once
for harder real failures. If there are none, report that and stop.

1. **Write the run file** before any agent starts: the choices above, the limit,
   the worst-case total and hashes of the exam. Show the user the same summary.
   Update the file after every step below.
2. **Score the baseline** in fresh agents that cannot see the exam, the
   findings or the fix.
3. **Repo round.** Keep the skill at one version. If the host will not launch
   it, read its `SKILL.md`. Scope the run to the subsystem(s) behind the repo
   exam, named by area only and never by defect, task or check, so unrelated
   code does not dilute it. Apply one of its findings on a branch, score the
   repo exam, and keep or revert. Apply only a finding that touches the
   boundary a failing task exercises. If every confirmed finding is elsewhere,
   record them for the repo's owner as bonus findings, spend no patch or
   re-score on them, treat the miss as the skill's and go on to steps 4 and 5.
4. **Sort each miss.** It is the skill's miss when the skill missed the cause,
   raised a false alarm or gave advice that failed as written. It is the
   repo's when the cause was named and the fix is pending or badly made.
5. **Skill round,** only for a miss of the skill's. Make one edit in a scratch
   copy of the skill — never edit an installed skill copy in place. Aim it at
   the general cause and do not name this repo. If the skill's source lives in
   this repo, keep its edit on a separate branch; if its source lives in another
   repo, save the kept diff as a patch beside the run file for the skill's
   owner. Score the old and new versions on the skill's exam. A better repo
   score is not proof. Keep or revert, and record the version. An edit that
   removes or rewrites existing skill text is only a [proposal](../SKILL.md):
   list it line by line in the report, and use the old version for the next
   round.
6. **Second repo round** with the kept version. The repo exam and baseline
   still hold, because a new version of the method changes neither.

Report both scores before and after, or say that the skill was never scored.
Add the agents, tokens and minutes used, and the diff of each kept change. The repo's owner and the skill's owner decide
what lands.

By default, when the repo has a remote and kept changes exist on a branch,
`/eval-tune <skill>` opens a PR for them, plus a separate PR for a kept additive
skill edit if the skill lives in that repo, and reports each PR URL in the final
summary. `/eval-tune <skill> report-only` shows the diffs without opening a PR.
Skill text removals and rewrites stay proposals in the report either way.

## 8. Record the decision

Log the target revision, evaluator version, inputs, settings, checks, and costs.
Keep one row per round, including reverts. Leave final results blank until
confirmation.

Keep all of it in one run file that outlives the session, and update it every
round so a fresh session can resume from it alone. Include target repo and
commit SHA, skill name and version/revision, whether the goal is met, hashes of
the cases and checks, actual agent runs vs. cap (including subagents), any
external skill patch path, a short friction/voids note, the stop, the next step
and who must approve it. When a limit or rule changes, record who changed it,
when, and whether the next candidate had already run.

| Round | Hypothesis and change | Paired practice deltas | Paired validation deltas | Voids by arm | Guards and cost | Decision |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Fix an ambiguous tool result | Report pass@k and pass^k | Report pass@k and pass^k | Counts and reasons | Floors, time, spend | Keep, revert, or inconclusive |
