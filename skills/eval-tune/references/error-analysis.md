# Error analysis on traces

## 1. Sample real runs

Start with a representative slice of recent tasks. Include ordinary successes,
common failures, and rare failures with serious consequences. Record the
sampling window and how you chose runs. If you oversample failures to diagnose
them, keep that sample separate from any estimate of how often they occur.
Use only traces you can inspect safely; redact sensitive data. Keep synthetic
examples separate and provisional until checked against real runs.

## 2. Open-code observations

Read each trace in order. Record the raw request, relevant inputs, actions,
resulting state, and expected outcome. Mark the first point where the run went
wrong in a way that changed the outcome, citing the turn or artifact. Note
whether recovery was possible or attempted. Write an observation before
assigning a category: “The lookup returned no rows; the agent reported a
confirmed total” gives you more to test than “hallucination.”

## 3. Group by the first consequential failure

Group open observations that share a plausible mechanism (axial coding).
Separate the first failure from downstream symptoms and check the groups
against successful traces. Treat each root cause as a hypothesis until a replay,
comparison, or direct inspection supports it:

- **Grader:** the run met the contract, but the evaluator rejected it (or missed a failure).
- **Data:** the input or fixture was missing, ambiguous, or stale.
- **Tool:** an operation or dependency failed or returned misleading state.
- **Workflow:** step order, routing, or handoff made the right action unlikely.
- **Instruction:** guidance conflicted, omitted a constraint, or was misread.
- **Model:** the model still failed with clear inputs, instructions, and working tools under the tested settings.

## 4. Pick the next case to fix

Rank groups by **frequency × impact**. Count affected runs over the sampled
denominator where representative; otherwise label frequency as unknown or
provisional. Score impact by the consequence for the user and treat safety
violations as guardrail failures even when rare. Pick a practice example that
isolates the top cause, plus a neighboring success or negative control that
could expose an overcorrection. Do not mine the final holdout for examples.
