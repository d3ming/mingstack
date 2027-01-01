---
name: sharpen-plan
description: "Use /sharpen-plan to question the framing, check prior art and sharpen a recommendation, then ask before running own-it. Run straight through only when explicitly requested."
disable-model-invocation: true
metadata:
  suggested-level: deep
  suggested-effort: medium
---

# Sharpen plan

Question the framing and check prior art, sharpen, stop at the gate, then own it.

## 1. Question the framing

**Is the premise wrong?** Check this before building anything. State the
problem as given and the belief it rests on, then look in the files, code and
history for evidence against that belief. A second fix to the same place, a
workaround on a workaround, or a rule that keeps being broken usually means the
premise is wrong. Write down two or three other problems this could be and the
sign that would tell each apart. Keep any framing that changes what gets built,
including deleting the thing or doing nothing.

**For architecture or integration work, map both systems.** Read the target's
top-level `README.md`, the table of contents in `docs/`, and its CLI `--help`.
Inspect the host's `providers/`, `adapters/`, and `plugins/` directories where
present, and search the host code for the target's name. List every built-in or
standard connection you find (ACP, MCP, LSP, CLI, HTTP/WebSocket, plugins).
Test whether configuration alone meets the goal before investigating custom code.

**See who solved it already.** Run [prior-art](../prior-art/SKILL.md) on the
framing you kept. For a tiny, single-file question, checking the repo and
standard library is enough.

## 2. Sharpen

Make the task deeper, not bigger. Answer four questions:

1. What would a top professional do here that nobody asked for?
2. What is the rawest material to start from, in place of summaries?
3. Which specific methods and tools would they use?
4. What proof, other than your word or the user's, would show it is right?

Separate questions a quick test can answer from product choices. Settle the
first kind with a read-only check or disposable scratch prototype, leaving
tracked files untouched until the gate; leave the second to the user. Pick
the clearest approach and rewrite the task around it, within the user's goal.

## Gate: ask before step 3

Give the recommendation and ask whether to run own-it. Wait for the answer. Go
straight to step 3 only if the user explicitly asked to run straight through
(for example, “all the way”). Ask separately before changing product scope or
public visibility, or taking an irreversible action.

## 3. Own it

Once authorized, follow [own-it](../own-it/SKILL.md): run the agreed
experiments, apply the changes that pass their tests, and verify the result
where people use it.

## When an orchestrator runs sharpen-plan

Handle tiny, single-file questions in the main thread. For larger work, when
delegation is authorized, give a worker only the user's problem, desired
outcome, and constraints. Leave protocols and options open so it can explore
freely while the main thread stays responsive. Have it do steps 1 and 2.

Use a `builder` worker for scoped, reversible questions and a `deep` one for
ambiguous, cross-system, or hard-to-reverse calls. Weigh its findings yourself,
present the strongest recommendation, and hold the gate.

## Output

Before execution, lead with the strongest recommendation. Briefly say what
questioning the framing, prior art and sharpening changed, label hard calls by
what it costs to undo them, and ask whether to proceed if approval is pending.
After execution, lead with what shipped, how you verified it, and how to undo
it. Then summarize what changed along the way and any remaining hard calls.
