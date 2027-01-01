# Mode: gates

Decide whether an agent can prove its work where it runs, and whether its
tools, hooks and permissions do what they claim. Done means each certifying
check ran where agents work (or is marked "not reached") and each
enforcement claim was tested with a violation and a normal pass. Which code
invariants deserve a fence is `code-audit`'s call; this mode checks that the
fences agents rely on run where agents work.

Before extending a gate, [test its unique contribution](simplify.md).
Compare the direct command and the wrapper on the same good and bad inputs.
Check whether the wrapper adds coverage, isolation or enforcement.

## The check where agents work

Run the repo's checks in the
lightest disposable checkout (`git worktree add --detach`, reusing the
existing environment). Report a broken default branch at once. Then run the
certifying check where agents actually work: a local clone with the agent's
permissions, and a cloud-style clone, where pre-push hooks do not install
themselves. A gate that needs secrets or host-only tools does not gate
agents. Plant a bad skill manifest to confirm every host's skill root is
validated.

## Who decides done

- Can the builder edit its own tests or acceptance criteria? Where gaming
  would pay, load gate scripts and review rules from the base branch so a diff
  cannot weaken the check that judges it, or keep a hidden holdout.
- Does "done" need runnable evidence that the real outcome changed (command
  output, screenshots, before and after data), or only a diff summary? For UI
  surfaces, prefer live DOM geometry and hit-test invariants
  (`getBoundingClientRect` overlap, minimum pane widths, topmost hit-target)
  over brittle pixel diffs or self-reported visual checks.
- Do new gates roll out in stages (`off -> observe -> enforce`) so false
  positives surface before blocking, and do commits record how they were
  verified (including `none`) via a trailer or receipt?
- What catches a bad change after merge: preview environments, flags,
  rollback, telemetry?

## Tools and CLIs agents call

- Overlapping single-purpose wrappers where a shell or query tool would
  serve, or a reader that loads a whole file where the shell would filter it:
  merge or remove, unless one enforces a boundary or has measured value.
- Each tool agents hit most has clear `--help`, strict flags or enums, closed
  JSON schemas, bounded output with long logs sent to a file, and errors that
  say what failed and what to do next.
- When a host refuses a requested action, check whether the action is
  necessary and permitted before proposing a wording change.

## Enforcement facts for Claude Code

Checked against the permissions docs; recheck after a release.

- Bash rules match the typed command text only. They miss scripts, `make`
  targets, `bash -c "..."`, full paths and `git -C <dir>` unless a hook parses
  the command.
- `Read` and `Edit` deny rules cover recognized Bash file commands (`cat`,
  `head`, `tail`, `sed`, `tee`, redirects); `grep -r`, `rm`, `mv` and scripts
  need a hook.
- Deny rules resolve paths and symlink targets (`/path` repo-relative,
  `//path` absolute); a bare `mcp__server` matches every tool on it; a hook
  that exits 0 with no output makes no decision. Keep ask rules apart from
  deny rules, which block explicit user requests too.

Other hosts: [host loading](host-loading-and-evidence.md).

## Agents' working state

Check that links and paths resolve, that no script, job or skill names a
retired machine or folder, and that installed wrappers and symlinks point at
the real revision. Look for tests writing outside temp directories, shared
scratch, colliding manual and scheduled runs, and cleanup jobs whose preview
acts on nothing. The product's own runtime state is `code-audit`'s.
