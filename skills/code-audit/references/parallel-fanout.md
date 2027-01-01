# Parallel fan-out for large repositories

Use this when one careful pass cannot cover every boundary in scope. The lead
keeps Phase 0, the choice of audits, verification, the final report and any
delivery of fixes.

## Split the work

- Run Phase 0 once and pin one shared inventory: SHA, check results, footprint,
  churn hotspots (deleted and generated paths filtered out) and boundaries. Every
  worker gets it and does not repeat that recon.
- Assign one owner to follow each critical outcome across subsystem boundaries.
  The lead verifies the final result even when every slice passes.
- Give each worker one question: the bug pass, or one
  standalone audit the signal supports. Use as many workers as there are
  independent slices, and assign every boundary to exactly one worker per audit.
- Start the batch together, read-only. If others may commit meanwhile, give
  workers a `git archive <sha>` snapshot and separate scratch roots.
- Use a capable model for workers and the strongest available where a missed
  failure is costly (money, stored data) or a report comes back thin.
- Without workers, run the slices yourself one after another and say so. Finish
  one slice's output before starting the next.
- If findings or evidence must outlive the audit, choose a persistent folder
  outside the audited checkout before any probe runs, and name it in each brief.

## Worker brief

Fill in every field so the worker needs no other context:

> Other workers are auditing other slices in parallel. Go deep across every
> boundary in yours. A failure that belongs to another slice gets one line under
> unconfirmed leads.
>
> Repository `{absolute path}` at `{SHA}`. Scope `{scope}`. Constraints and
> exclusions `{repo rules}`. Check results and what they exclude `{results}`.
> Footprint and hotspots `{footprint}`. Your boundaries `{inventory}`. Kept proof
> goes only to `{destination or none}`. This inventory is the shared recon: do
> not rebuild it.
>
> 1. Read `{absolute path to the audit's SKILL.md}` in full before inspecting
>    source. You are a worker: for `code-audit`, run only its bug pass and
>    verification, without choosing audits or starting workers. Run any audit as
>    `report only`.
> 2. Stay read-only on tracked files and live state: no edits, commits, pushes,
>    PRs or issues. Leave operator and production data untouched. Probe in
>    scratch.
> 3. Report every defect you can prove in your slice, however many there are.
> 4. Prefer a minimal reproduction over reading alone, and record the exact
>    command and output. When a check passes cleanly, inspect what it excludes.
> 5. Open every `file:line` you cite. Check shipped or stored data before
>    claiming a state is unreachable. Omit secrets and private figures.
>
> Return, in order: status (`PASS`, `ISSUES` or `BLOCKED`); the SHA and the audit
> file you read; one row per boundary (`boundary | owner | invariant | check |
> PROBED, READ-ONLY or UNCHECKED`); any output the audit requires; confirmed
> findings, each with `file:line`, trigger → consequence, evidence, earliest-owner
> fix, deletions and strongest guard; then unconfirmed leads and paths you did
> not inspect.

## Bring it together

- Rerun a report that lacks its SHA, boundary rows or citations once. After a
  second miss, record the slice as `UNCHECKED`.
- Reproduce or trace each lead yourself before confirming it.
- Merge the workers' rows and findings into one combined proof ledger.
- Give the top findings and proposed fixes and deletions to one fresh worker
  whose only job is to show each is wrong. Drop or demote what falls.
- Group findings across slices by shared cause. When several callers repeat one
  read, filter or parse rule, or work around the same migration, rank one fix
  that gives the rule a single owner, and list the call sites as symptoms.
