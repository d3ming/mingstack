# Tech doc

Use [Diátaxis](https://diataxis.fr/) to pick the reader's immediate job and
[Google Technical Writing](https://developers.google.com/tech-writing) to
write for their prior knowledge. State what the reader can learn, do, look
up, or understand here, plus any assumed knowledge or setup.

## Pick one mode

- **Tutorial** — Teach a skill through a worked example with a known starting
  point and visible milestones. Give the learner a way to confirm progress.
- **How-to** — Solve a concrete problem. List prerequisites, order steps by
  dependency, and put recovery with the step that can fail. Use this mode for
  runbooks that direct an operator through a task.
- **Reference** — Describe the system as it is, with exact names, inputs,
  defaults, outputs, and limits. For a spec, identify the behavior being
  specified and how someone can verify conformance.
- **Explanation** — Explain how or why the system works. Give the context and
  tradeoffs needed to understand it. Link to procedures or reference details
  when readers need to act or look something up.

Keep the page in its chosen mode. Link to the other document when a procedure
needs a conceptual explanation that would interrupt the steps.

## Write and verify

Use exact identifiers, commands, paths, and prerequisites. Say where to run
each command and which values the reader must supply. Show the observable
output, exit status, or state that confirms completion—including confirming
the command actually processed every expected target rather than exiting `0`
on skipped or empty input. When failure changes the next action, show how to
recognize it and recover.

Use terse imperatives for procedure steps. Give explanations room for
context, nuance, and natural syntax. Refer to the same thing by the same
name and put critical conditions before the action they govern.

Read the procedure from the stated starting point and verify commands and
outputs against the intended version or environment where possible. Verify
reference claims against the implementation or owning source. Mark gaps
where they affect use. Make the final edit for clarity in context.
