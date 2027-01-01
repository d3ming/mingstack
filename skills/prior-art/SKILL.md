---
name: prior-art
description: "Find the best real systems, papers and practitioners that already solved this shape of problem, verify each source, and say what to steal, adapt or skip. Use for /prior-art."
disable-model-invocation: true
metadata:
  suggested-level: deep
  suggested-effort: medium
---

# Prior art

Someone has probably solved this shape of problem well. Find out who, learn how
it works, and take what fits. Read-only: recommend, don't build.

## 1. Ground the problem

Read the files, code and history the problem lives in. In a few lines, state
what must be true when it is solved, the constraints that bind (scale, budget,
team, stack, latency, risk) and what exists or was tried here already. Cite
files, and mark anything you could not check as an assumption.

## 2. Find the best three to five

Look for systems in real use, repositories, papers and named practitioners.
Pick those with the strongest results on this shape of problem, not the most
popular or the most similar in name. Search neighboring fields that met the
same problem under another name, and include one that took a different approach.

Open every primary source: the docs, code, post or paper itself, not a summary
of it. For code, read the part that does the work and pin the version. Cut any
citation you can't confirm, even if that leaves fewer than three. If you can't
reach sources, say so and stop; don't fill in from memory. Keep private names,
code and data out of search queries.

## 3. Explain each one

- **How it works**, in plain words, and the key mechanism or invariant that
  makes it work. If you removed it, what would fail?
- **Evidence** it works: who runs it, at what scale, with what result. Separate
  measured results from the author's claims.
- **Where it breaks** for our scale or constraints, and what it costs to run.

## 4. Map it to our problem

| Source | Steal as-is | Adapt | Skip |
| --- | --- | --- | --- |
| Name and link | What to take unchanged, and where it goes here | What must change, and why | What doesn't fit, and why |

Lead the answer with the one idea most worth taking. Then name the cheapest
next test or step that would show it works here, and the result that would
change your mind. If what we have is already as good, say that.

## Boundary

- Vocabulary/reframing finds the expert words for an unfamiliar problem.
- `prior-art` finds the best implementations of a solution.
- [empirical-research](../empirical-research/SKILL.md) tries to disprove one
  specific proposal against this repo's goals. Send a promising "Adapt" there
  when adopting it would be costly to undo.
