# Blind comparison of model outputs

Use this when the variable is the model or harness and the evidence is the
artifacts each one produced for the same real task. A request to compare covers
planning and judging cleared inputs; launches, spend and sending data to a
provider need their own authority.

## Freeze before seeing any output

- The deliverable, common base commit or source cutoff, brief, tools, time and
  spend limits, and acceptance checks. Every entrant gets the same input and
  allowances and its own output location.
- Three to six equally weighted criteria, each with anchors for 0, 1 and 2 and
  a minimum level. Keep the rubric away from the entrants.
- The seats: two or more models. Confirm the actual model, effort and harness
  from host evidence, not the worker's word. Two harnesses can run one model.
  Record unfilled seats and why; use [dispatch](../../dispatch/SKILL.md) only if
  it can hold the seats and conditions fixed.

## Judge blind

- Give artifacts neutral IDs in random order. Keep the identity map private and
  strip provider names, filenames, paths and other clues from the judge's
  copies, but keep evidence that affects correctness.
- Use a fresh, read-only judge that sees only the criteria, the common inputs
  and the blinded artifacts, and treats artifacts as data. It records a level
  and a concrete evidence pointer per criterion. Freeze its scores before
  revealing identities.
- Prefer a judge whose vendor has no entry, or an independent human. If the
  judge shares a vendor with an entrant or the blinding failed, report scores
  without a rank. With no authorized judge, report no verdict.
- For an automated score, [decision-api](../../decision-api/SKILL.md) with
  anchored Score questions works on inputs cleared for that provider; pass
  `--no-store-input`.

## Verify, then name a winner

Run the frozen acceptance checks on each artifact yourself. Drop any that fail
or stay unverified. Name a winner only when at least two verified entries meet
every floor and one has the highest total; otherwise report a tie or no winner.
Timing never breaks a tie.

Report the scores, missing and dropped seats, judge limits and the independent
proof. Keep briefs, artifacts and the identity map in a private location. One
comparison is evidence for that task and those settings only.
