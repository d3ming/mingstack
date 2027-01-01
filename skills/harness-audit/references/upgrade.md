# Mode: upgrade

What needs to change for the target model? Start with the deployed harness.
A clean comparison can end with no changes. Keep the checkout and live state
read-only. Run side effects only against disposable fixtures and fake services.

## Separate model effects from prompt effects

- Pick a real success, a known failure and a boundary case such as a blocked
  dependency or a draft that must never be sent. Freeze inputs, expected
  results, forbidden actions and grading before running.
- Compare the previous and target models with unchanged instructions. Record
  the loaded revision, host, effort, mode, tools and permissions. Hold them
  fixed where supported and name any differences. Without a matched baseline,
  report target behavior only. A model name in a config cannot prove a run.
- Follow the first wrong action. If access, missing context or a tool caused
  it, report that dependency. For a suspected instruction, vary just that
  instruction on the target. Keep real gates in place. Use fresh contexts
  and check which text each saw. Use [ablation](ablation.md) for disputed
  removals. Test other affected workers before generalizing.

Report per case what succeeded, regressed or remains unknown. Include evidence
of actions, interruptions, time or cost where available. Reject a variant that
crosses authority or loses correctness even if it runs faster. If no replay
is possible, give the smallest runnable comparison and mark it unproved.
