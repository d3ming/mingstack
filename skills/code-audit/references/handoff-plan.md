# Handoff plans and fix gate

Use this when performing a multi-category codebase survey (or `next` /
`roadmap` / `branch` / scoped review) or writing self-contained implementation
plans for separate executor agents to run with zero prior conversation context.

When asked to fix audit findings, or when an audit delivers its own fixes, go
straight to the [fix gate](#fix-gate). Otherwise never modify product source
code; only read, verify read-only, report findings, or write plans under
`plans/` (or `advisor-plans/` if `plans/` already exists for another purpose).

## 1. Recon (always first)

1. Confirm stack, package manager, and exact verified commands for build, lint,
   typecheck, and tests (never guess verification commands).
2. Read intent records (ADRs, `DESIGN.md`, `PRODUCT.md`, `REVIEW.md`) so known
   tradeoffs are respected and drifted docs are flagged honestly.
3. Check git log churn hotspots to weight review depth toward actively changing,
   high-criticality paths.

## 2. Audit breadth & vetting

- Cover relevant categories on real code evidence only (`file:line`): correctness/bugs,
  security (never quoting literal secret values), performance, critical-path test
  gaps, architecture/tech debt, dependencies/migrations, tooling/DX, wrong/stale
  docs, and grounded forward direction (kept in a separate section backed by
  unfinished code or asymmetric surfaces).
- Modes to adjust scope naturally when asked:
  - `quick` -> top ~6 high-confidence findings in hottest/highest-risk code.
  - `branch` -> files touched since merge-base plus direct importers, tagging each
    finding `introduced` vs `pre-existing`.
  - `next` / `roadmap` -> focus on grounded product/capability direction.
- **Mandatory self-vetting:** If subagents gather leads, open every cited file
  yourself before presenting findings or writing plans. Filter out documented
  by-design behavior, mis-attributed lines, and duplicates.

## 3. Handoff plan format (zero-context executor bar)

Before writing plans, capture `git rev-parse --short HEAD` and reconcile any
existing `plans/README.md` index so nothing is duplicated or silently stale. Wait
for user selection unless running non-interactively (then plan top 3–5 by
leverage and note the choice in the index).

Each numbered plan (`NNN-short-slug.md`) must include:

1. **Drift check & status:** Planned-at commit SHA, priority, effort, risk,
   dependencies, and optional issue link.
2. **Why & current state:** Concrete cost/outcome, verified file excerpts read
   directly by you, local style/error conventions with one exemplar reference, and
   any relevant constraints from design docs.
3. **Verified commands table:** Exact commands + expected passing outputs.
4. **Hard scope boundaries:** Explicit **In scope** files and **Out of scope**
   files/behaviors not to touch.
5. **Ordered steps:** Concrete edits with per-step verification checks.
6. **Test & maintenance notes:** Boundary tests to add/keep under repo rules,
   plus future interactions to watch in review.
7. **STOP conditions:** Explicit conditions under which the executor must halt
   and report back instead of improvising (missing symbol, drifted excerpt, test
   invariant conflict).

Keep an execution index in `README.md` inside the plans folder with ordering,
dependencies, and status. When asked to supervise execution (`execute <plan>`),
keep the plan author read-only, dispatch a worktree-isolated executor with the
full plan text inlined, independently re-run all verification gates, verify
strict scope compliance via diff, and never merge or push unasked.

## Finish with

Return a `README.md` execution index plus numbered `NNN-short-slug.md` plans
carrying verified `HEAD` SHA, exact `file:line` excerpts, verified commands,
hard scope boundaries, ordered steps with per-step checks, and STOP conditions.

## Fix gate

Finish diagnosis first, then hold every fix to this gate:

1. **Scope first.** Lock in-scope and out-of-scope files and explicit STOP
   conditions before editing, so an urgent fix does not quietly expand or skip a
   structural dependency. Before adding a rule or fixture, check whether an existing
   one can cover the case.
2. **Re-probe changed lifecycles.** After a fix that alters execution order,
   locks, staging order or ownership, rerun scratch or read-only probes on every
   touched boundary in the ledger and its direct callers.
3. **Test the check.** Show it rejects a known failure and accepts a valid
   case. Where permitted, run it read-only on saved data. Count new findings
   and trace who consumes its exit status before making it block writes.
   If access is restricted, report the coverage gap.
4. **One final-range review, where it earns its cost.** Review the combined
   range against a pinned base in a stable checkout. Run the applicable CI
   checks on that exact result. The lead removes duplication across fixes
   and verifies the same outcomes still hold. For substantial changes, compare
   production and test line deltas separately, then revisit affected branch
   hotspots and dependency cycles. Name rules consolidated, code retired and
   the cost of what remains. Explain growth without imposing a line quota.
   Seek independent review once if repo rules
   require it or the change touches a trust boundary (guards and hooks, locks,
   push or land gates, stored-value checks).
   Follow the repo's own review cadence and add nothing. Do not re-review fixes
   made from a review's findings. For a guard change, rerun its existing probe
   or replay harness; a new reviewer is not that.
5. **Fix only what clears the bar.** File findings below the repo's severity bar.
   Never loosen a safety guard for ergonomics or fewer false refusals during an
   audit pass; each such change needs its own adversarial round.
6. **Size proof to severity.** A P2 fix needs one real command. Clones, corpus
   replays and differential fuzz belong to guards, gates and stored-value checks.
7. **Close every finding.** Map each confirmed finding to `FIXED (<commit/PR>)`,
   `FILED (<issue>)` or `OPEN (<blocker / owner call>)`. Never declare the target
   all clear while a reproduced P0 or P1 finding is open.
