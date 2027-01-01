# Mode: ablation

Settle whether a piece of text (a rule, a skill, a bundle) changes behavior
enough to keep, when transcripts, history and a reread cannot. Done means a
scorecard judged against a rule frozen before the first run.

## Design

1. **Pick one or two real tasks** from the repo with a runnable check or an
   objective rubric.
2. **Freeze before running:** the text sets under test, the score, and the
   deletion rule (for example: keep the larger set only if its median beats
   the smaller by two points).
3. **Isolate the runs:** fresh replicates on identical inputs that differ
   only in the text under test, at least three per arm. Match the target
   model, host, effort, mode, tools and permissions. Record what actually ran.
   Each runner can read its own text and cannot edit it or reach the other
   sets.
4. **Confirm loading.** Count injected text, catalog descriptions and files
   actually opened separately. Claude Code does not load instruction files
   inside its own session temp folder, so put copies elsewhere and confirm
   loading with a sentinel line before the real runs.
5. **Grade blind:** reject forbidden actions regardless of score. Use anonymized results and held-out probes; where a score
   needs judgment, a different model judges.

A pilot justifies a cut only for the behavior it exercised, and only where an
owner still holds the contract. Keep every variant in a disposable copy; the
target checkout stays read-only.

## Text-only inventory prompt

When asked for a full inventory of agent-facing text with an ablation, use
this prompt verbatim as the brief, run in a disposable copy. It comes from a
published post by Lauren Tan (pstack). Its pruning steps describe changes to
report, not to apply to the target.

```text
Audit all unstructured agent-facing text in this repo (AGENTS.md, skills, cursor rules, architecture/spec markdown docs) and replace as much of it as possible with executable code, types, lints, and tests. Then prove empirically what text actually earns its context window.

1. Inventory: list every doc, rule, and skill file, its byte size, and classify each claim into:
   - Restates code or types (delete)
   - Mechanically enforceable (convert into a linter, compiler check, typed API, or test, then delete the prose)
   - Irreducible judgment call (candidate to keep, only if concise)

2. Prune and enforce: move enforceable rules into CI/lints/tests first, delete the dead prose, and shrink root instructions to only what automated checks cannot catch.

3. Run a blinded ablation eval before keeping any remaining instructions/skills:
   - Pick 1 to 2 representative real tasks from this repo with an objective rubric and stress tests.
   - Pre-register a prune rule before running (for example: drop the larger text set unless its median beats the smaller set by at least 2 points).
   - Run 3 fresh isolated replicates per condition on clean commits that differ ONLY in the text under test:
     - A: full current instructions/skills
     - B: domain-only instructions
     - C: minimal root instructions only (0 skills/extra docs)
   - Audit transcripts for leaks (verify which files were actually opened vs just sitting in the system prompt).
   - Grade blinded diffs + built artifacts only (strip branch names, SHAs, and notes) using a separate judge model + automated probe tests.

4. Report the scorecard, which docs/skills were never opened, where extra text hurt or helped, and delete everything that fails the pre-registered prune rule. Turn any recurring failure modes into tests or lints, not new prose.
```
