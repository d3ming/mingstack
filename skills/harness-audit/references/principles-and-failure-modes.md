# Principles and failure modes

Compact reference for `harness-audit`. Check the workspace's
owning coding-agent guide (if present) for full source evidence and limitations.

## Principles (P1–P11)

The guide holds the reasoning and sources.

1. **P1.** Define done first; check both that it works and that it is the right thing, with a check proportionate to risk.
2. **P2.** Prefer structural prevention (types, lints, hooks, tests) when it earns its cost; keep prose for judgment.
3. **P3.** Keep the always-loaded file short: only what a capable model would get wrong here.
4. **P4.** When the model changes, remove scaffolds one at a time and replay; retry tasks that failed before.
5. **P5.** One source per fact, one writer per shared resource.
6. **P6.** Prove it by running it on the real artifact, and say what remains unproved.
7. **P7.** Script repeatable work; measure tokens before optimizing.
8. **P8.** Bound every loop with a count; freeze labels and thresholds before an evaluation.
9. **P9.** Visible checks become targets; protect acceptance checks from the builder.
10. **P10.** Keep state in files and work in small, checkable steps.
11. **P11.** Say what you checked, what you did not and what you assumed; label claims documented, observed or inferred.

## Failure modes (FM-1–FM-13)

| Id | Failure mode | Counter-practice |
| --- | --- | --- |
| FM-1 | "Done", "covered", or "no reader" claim fails when exercised | Run it; break it; recompute from source |
| FM-2 | Green check on the wrong layer while the real outcome fails | Check across the real boundary; add provenance or visual inspection |
| FM-3 | Harness blocks or hides behavior and every agent rediscovers it | Put the rule in worker rules or brief; fix the hook |
| FM-4 | Independence lost via brief leaks, shared tools, or self-grading | Audit briefs and tool scopes for leaks; a re-check or second reviewer gets raw evidence, never an earlier verdict |
| FM-5 | Concurrent writers and shared scratch state collide | One writer per resource; isolated scratch |
| FM-6 | Patching the reported line instead of fixing the mechanism | Round limit; revert and simplify; sweep shared state |
| FM-7 | Unbounded review loops and over-delegation | Cap as a count first; fewest independent readers |
| FM-8 | Expensive agent defaults where a short tool list suffices | Allowlist tools; measure startup tokens |
| FM-9 | Instruction text causes the failure it meant to prevent | One owner per rule; grep every pointer after a cut |
| FM-10 | Silent fallback or fabricated value hides absence | Fail closed when unsure; machine-check the class |
| FM-11 | Background helpers hang on interactive prompts or stdin | Ban interactive tools in background workers; explicit stdin/timeout |
| FM-12 | Stale names and paths survive a move or rename | Grep old names everywhere; preview every cleanup job |
| FM-13 | Harness accretion: rules added far faster than deleted, temporary overrides that never lapse, dead or self-testing checks kept | Trace why a check exists before optimizing; delete non-product, prose-grep, or retired checks first; tag temporary rules `expires: YYYY-MM-DD` |
