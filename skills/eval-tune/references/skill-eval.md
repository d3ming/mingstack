# Evaluate or fix one skill

Read this when the target is a skill: whether it fires, whether it does its
job, and whether the installed copy works. Review and evaluation are read-only.
When asked to fix it, change the maintained source and verify the result where
the skill runs. For a new skill use your host's skill-creation workflow; for a
portfolio use [harness-audit](../../harness-audit/references/skills.md).

## Find the failed layer

Start from the raw request, the expected result, the observed failure and what
must stay alone. With an open-ended request, use a recent run or a gap in the
[skill standard](../../harness-audit/references/skills.md#what-a-good-skill-does).
If the skill already works, say so. Before editing, write down what would
distinguish a fix from the old behavior. Trace one case to the first wrong
decision, on the version the host actually offers.

| Symptom | Where to look | Proof |
| --- | --- | --- |
| Missed or wrong selection | Catalog, description, neighboring skills, invocation policy | Try the raw request and a near miss without naming the answer. For explicit-only skills test a direct call and absence from automatic selection. |
| Selected but did the wrong job | Scope, examples, required inputs, approval boundary | Replay the failing case and a valid neighboring case. Inspect actions as well as the final answer. |
| Right plan, failed execution | Installed paths, helper, tool permissions, input shape | Run the documented command from a consumer project on a fixture. Check the failure message and the real output. |
| Claimed success too early | Completion check, missing dependency, stale output | Withhold a required input or fail a check. Verify it reports the gap and completes independent work safely. |

## Repair and prove

- Fix the layer that failed, and keep the working path, ownership and approval
  boundaries. Wording alone goes to the [instruction guide](prompt-engineer.md);
  repeated mechanics go in the existing helper with a regression test.
- Test with disposable data and fake outward actions. Include the failing task,
  an ordinary success and a near miss. Verify which version loaded: a manifest
  check alone proves packaging.
- To ask whether the skill earns its place, add a no-skill run. A tie on one
  task is a lead. Before retiring anything, exercise the failure it guards,
  verify the surviving owner and callers, and settle doubt with
  [ablation](../../harness-audit/references/ablation.md).
- Keep usage limits, routing policy, host-specific or private paths, links to
  unbundled skills and one-off harness workarounds out of a shared skill. They
  belong in the harness, router or owning code.
- Report before and after evidence and anything unproved. Distinguish a source
  fix from an installed fix.

## Stored cases and the runner

Keep reusable cases in the skill's `evals/cases.json`: an organic prompt, an
optional fixture, the kind (failure, ordinary, near-miss, negative control),
optional `"split"` (`"practice"` or `"holdout"`) and `"suite"` (`"capability"`
or `"regression"`), deterministic checks and grader questions. Runs copy the
skill without `evals/`. From the eval-tune skill's folder:

```sh
python3 scripts/skill-eval.py run <skill> --a <skill> --b none --effort medium --out <dir>
```

This runs both variants k=3 on the Claude CLI, or on Codex with
`--host codex --model <model>`. It voids timeouts, host errors and transcripts
that read `cases.json` or grader answers, and reports `pass@k`, `pass^k` and the
practice and holdout breakdown.

For a broad redesign, freeze what people can already see and do from the
existing product and recorded decisions. Keep those checks out of the brief
and trial workspace. Exit checks can read graders from `$CASES_DIR` and save
renders in `$RUN_DIR` after the agent finishes. Use populated states where
similar values differ. Check for extra steps as well as missing facts.
Give an independent reader the unlabeled variants and the original task
before revealing the checklist. Repeat on an unrelated product.

- The runner's `"holdout"` tag is development validation if you compare it each
  round. Keep the final cases in a separate set outside the development fixture
  and run them once, after locking the variants and settings.
- Prefer a cross-vendor grader (`--grader gemini` or `--grader openai`) to
  reduce shared blind spots; the default `claude` grader needs no key. A grader
  that is off, disabled, missing a key or rate-limited never falls back to
  another provider: its predicates are marked `ungraded`. Exclude those trials
  from the paired comparison; they are not failures.
- Use `agree` to check the grader against hand-labeled successes and failures.
