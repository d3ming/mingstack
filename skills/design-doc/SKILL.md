---
name: design-doc
description: Turn what has already been decided into a PRD or an engineering design doc, without an interview.
disable-model-invocation: true
metadata:
  suggested-level: writer
  suggested-effort: medium
---

# Design doc

Synthesize what the conversation has already decided, for example after a
requirements interview. Do not interview. Ask only when a decision is
missing and the doc cannot be written without it. Distinguish what the user
explicitly ruled from what an agent proposed; never present an unapproved
suggestion as a settled decision.

First read the repo's current state, its glossary and the ADRs in the area you
are touching. Use the glossary's words and respect the ADRs. If the
conversation contradicts one, say so in the doc. Verify live counts, dates and
current-state figures against the system before writing; never copy an
unchecked number from chat.

Lead with a two- or three-sentence proposal and a top **Decisions for the
reader** callout listing each open call with your recommended pick. Size the
doc to the decision: a small feature fits on one screen; a multi-part system
can run longer if the top proposal and decision box let the reader rule in a
minute.

## Pick one mode

Choose by the question the reader has to settle, and do not blend the two.

### PRD: what to build and why

- **Problem and stakes**, from the user's point of view.
- **Scenarios**: plain, specific accounts of who does what and what they get.
  Skip the "As an <actor>, I want" template.
- **Scope**, and what is explicitly out of scope.
- **How we prove it works**: acceptance criteria in plain-English user-impact
  outcomes or observable real-world invariants, not internal plumbing jargon.
- **Open product calls**, each with your recommended pick.

### Engineering design doc: how to build it

- **Problem and constraints.**
- **Chosen design against the strongest alternative**: what we give up and what
  would change our mind.
- **Interfaces, data model and invariants.** Leave out file-path lists, which go
  stale. Inline a short schema or state machine only when it states a decision
  better than prose. When system structure, boundaries, or data flow changes,
  include a concise Mermaid architecture or data-flow diagram to align readers
  and builders before work and help verify the outcome.
- **Testing seams**: where behavior gets tested from outside. Prefer existing
  seams, as high as possible; the ideal number is one.
- **Failure modes, migration and rollback.**
- **Rollout steps**, each with an owner.

Mark anything undecided or unverified as such. Do not fill a section with a
guess.

## Write, then place

Get the content right before choosing where it goes. Apply
[write-better](../write-better/SKILL.md): plain words, nothing above the title
but a date, and a check that a reader without this conversation can follow it.

Put it where the user asked. Otherwise:

1. A document in the project's issue tracker, attached to the owning project or
   issue. This keeps unshipped PRDs and RFCs out of the code repository, where
   agents would read them as current truth.
2. With no tracker, a shared workspace doc.
3. With neither, ask for a path.

Only what stays true after shipping belongs in the code repository:
`ARCHITECTURE.md` and short ADRs. Do not generate standalone HTML unless asked.
Respect the target workspace's privacy and redaction limits (such as bans on
secrets, holdings or private figures), and read the published document back
after creating or updating it to verify tables, callouts and diagrams rendered
cleanly.

## Lifecycle

Start the document as `Draft`. Mark it `Approved` with the date once the owner
rules. After shipping, fold durable architecture and rulings into
`ARCHITECTURE.md` or ADRs and mark the design doc `Shipped` or `Superseded`
(linking its replacement) so the tracker does not collect stale plans.
