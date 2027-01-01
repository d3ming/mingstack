# Simplify

If we rebuilt for today's models and tools, what would we put back?
Look for a whole hook, gate, role, limit, skill or workflow to retire,
including the instructions, copies and maintenance jobs that support it.
A working mechanism can still be redundant.

For a whole-repo pass, enumerate the in-scope entry points before choosing
findings. Group them by outcome and check each group against its direct
command, owning instructions and neighboring skills. Record what you examined
and what you left unassessed. Catalog counts and passing gates establish
inventory and validity. A keep decision needs evidence of a distinct job.

## Test the need before repairing the implementation

Start with the outcome and who still needs it. Trace a concrete failure
through the real entry points. What would break if this mechanism vanished?
Check history, consumers, scheduled jobs and hosts that may depend on it.
Compare unique failures prevented with upkeep: repeated edits, false alarms,
retries, duplicate owners, delays and context actually loaded. Distinguish
measured costs from estimates. Rare, severe failures can justify a guard.

Try the existing tool, receipt or check directly on an ordinary case and
the failure it should catch. Does it cover the same callers, inputs and
timing? A result observed after an irreversible action cannot replace
permission or prevention before it. Keep live safeguards intact.

## Decide

- **Delete** when the behavior is obsolete and no consumer still needs it.
  Name what can disappear together. No replacement is required.
- **Collapse** when an existing owner already covers the needed behavior.
  Show what proves that coverage and which copies or layers can go.
- **Keep** when the mechanism prevents a distinct material failure. Repair
  only the gap that matters. New tooling needs evidence that simpler
  verification leaves that gap open.
- **Experiment** when the answer depends on missing evidence. Name the
  cheapest safe comparison, the result that would permit removal and what
  would stop it. Start with a trace, saved example or disposable replay.
  Reserve [ablation](ablation.md) for unresolved effects of instruction text.

Example: a call tally aims to prevent exhausting a shared rate limit. Check the
actual unit, reset window, concurrent consumers and whether remaining
capacity is visible before spending. Replay recorded demand without the
tally against a simulated budget. Keep protection if it uniquely prevents
overruns. A per-worker counter and a balance returned after a call each
leave gaps. Never exhaust a live rate limit to find out.
