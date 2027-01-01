---
name: architecture-doc
disable-model-invocation: true
description: "Write, update or grade the root ARCHITECTURE.md: code map, one traced flow with diagrams, and invariants marked enforced or convention, checked by script. Use for /architecture-doc."
metadata:
  suggested-level: deep
  suggested-effort: medium
---

# Architecture doc

Write or improve the repository's root `ARCHITECTURE.md`: the map a new
contributor, human or agent, reads before changing code they have not seen.
It answers "where is the thing that does X, and what must I not break?" It
is not a tutorial, an API reference, a design history or a rule list.

When asked to review or grade it, run steps 2 and 5 read-only, report the
findings and evidence (or the missing doc), and stop. When asked to write or
update it, edit only that file.

## Procedure

1. **Recon.** Pin the commit. List every durable store, state or lifecycle
   boundary and cross-surface contract, and find the files that change most in
   `git log`. The boundaries become the doc's invariants; churn hotspots tell
   you which modules deserve a line in the code map. Read the existing doc, README,
   `AGENTS.md` and any `docs/architecture*` pages, so you link to them instead
   of repeating them.
2. **Grade the existing doc** (skip when there is none). For each section of
   the skeleton below: present, stale (names a path or symbol that moved; run
   the check script), missing, or padding (restates README, tells history,
   gives rules that belong in `AGENTS.md`). Keep what is true and earns its
   place; owners wrote it for reasons the code may not show.
3. **Trace before you draw.** Follow one real request or job end to end in the
   source (entry point → core → storage → output) and note the file and symbol
   at each hop. That trace is the main flow diagram. Do not draw from directory
   names.
4. **Write** to the skeleton and rules below.
5. **Verify.** Run this skill's `scripts/arch-doc-check.py --root <repo>`
   (relative to this file) until it reports nothing. It flags backticked paths and symbols that do
   not exist, dead relative links and heading anchors, top-level directories
   the doc never mentions, and oversized mermaid blocks. Its checks are
   lexical: a symbol passes if the word appears anywhere in code, even in a
   comment. It skips fenced blocks, and directory coverage skips names beginning
   with `.` or `_`. It cannot tell whether a sentence is true; you check that by
   reading the code. Check every absence claim ("`a/` never imports `b/`") with a search,
   and say in the doc whether something enforces it. Render each mermaid block
   once (GitHub preview, or a mermaid live editor); a block that fails to parse
   shows as raw text.
6. **Fence it.** Offer to add the check script to the repo's lint target
   (copy it in when the repo cannot reach this skill). It catches renames and
   new top-level directories; whether the prose is still true needs a reread
   when a boundary changes.

Inside another audit, do not rewrite the doc; report drift as a finding and
recommend this skill.

## Skeleton

Use these sections in this order; drop any that would be empty.

1. **Title and one paragraph:** what the system does and for whom, in plain
   words. Point to the README for setup and to the tenets or design docs for
   why.
2. **Bird's-eye view:** the problem, inputs and outputs, the main parts and
   how data or control moves between them, with the context or layer diagram
   and the direction dependencies point. Say what is ground truth and what is
   derived from it. Name what is outside the repo (callers, stores, services)
   at the edge of the picture.
3. **What it is not:** two to four non-goals that head off the likeliest
   wrong mental model (not a database, not the owner of X's data).
4. **Code map:** one row or short paragraph per top-level directory or major
   module: what it is, what it owns, and the file or symbol to open first
   (entry points such as `main` and the core API types). Include the parts a
   newcomer would not guess from the name and where each area's tests live.
   Skip trivial directories. Keep it at component level, not file by file.
5. **Main flow:** one real path end to end, as a sequence diagram or numbered
   steps naming the file and symbol at each hop. Add a second only for a
   distinctly different path (a build pipeline beside a request path).
6. **Invariants and boundaries:** what must stay true, including absences
   ("the parser never does I/O", "only `store/` writes the database"), and
   which modules are API boundaries other code may rely on. Mark each one
   enforced (name the check) or convention. An agent cannot infer an absence
   from code it has not read, so state absences outright.
7. **Cross-cutting concerns:** errors, testing, configuration, release,
   concurrency, security, observability; only those with a repo-wide rule.
8. **Extending:** where a new instance of the common change goes (a new
   command, lane, plugin, endpoint), when the repo has one.
9. **Where to go next:** links to deeper design docs, owned elsewhere.

## Rules

- **Short.** Strong examples run about 130–500 lines; aim for 150–300. If a section needs
  more, it belongs in its own doc that this one links to.
- **Stable facts only.** Write what changes rarely: modules, boundaries,
  invariants, flows. Leave out counts, versions, dates, roadmaps and anything
  that changes with ordinary feature work.
- **Name, don't link line numbers.** Give full repo paths and exact symbol
  names in backticks so a reader can search for them; line links rot on the
  next edit; a link that must exist is pinned to a commit. Prefer paths from
  the repo root; the check script also accepts a short name when some tracked
  path ends with it, so a short name that matches the wrong file still passes.
- **Explain why a boundary exists**, in one clause, when it is not obvious.
  An agent follows a rule it understands more reliably than a bare order.
- **One owner per fact.** Commands and procedures live in README or
  `AGENTS.md`; product vocabulary in its glossary. Link, don't copy.
- **Same doc for humans and agents.** Plain markdown, descriptive headings,
  tables for maps. Agents need the same thing people do: exact names, real
  paths, explicit boundaries. Do not add an agent-only section; put agent
  working rules in `AGENTS.md`.
- **No aspirations.** Describe the code as it is. A planned redesign goes in a
  plan doc; a known gap between doc and code is a finding, not prose.

## Diagrams

- Use **mermaid** in fenced blocks: GitHub renders it, it diffs as text, and
  an agent reads the source directly. A small ASCII layer diagram is fine too;
  it reads the same everywhere. Never use PNG or SVG images for structure: an
  agent cannot read them and nobody can diff them.
- One to three diagrams: a component or layer diagram for the bird's-eye view
  (arrows in one direction, dependency direction stated), a sequence diagram
  for the main flow, and optionally one contrasting a second mode or
  subsystem.
- Keep each under about 12–15 nodes (the check script flags more). Split by
  subsystem rather than shrinking text.
- Label nodes with the real directory, module or command name so the diagram
  doubles as an index into the code map. Label edges with the verb or command
  (`writes`, `make setup-apply`).
- Show the repo boundary (a `subgraph`) and external actors at the edge.
- Every diagram needs a sentence of prose near it saying what to take from it.
- Parsing is not rendering: mermaid reads labels as markdown, so two `~` in
  one label strike the text through, and `end` breaks as a node id. Look at
  the rendered diagram, not just the parse result.

## Failure modes to fix

- A generic template (quality attributes, future considerations) that says
  nothing specific to this code.
- Roadmap items ("planned: X") that went stale when X shipped.
- A directory listing with no "what it owns" or "start here".
- Philosophy or tenets with no code map: the reader still cannot find code.
- Diagrams drawn from intentions or folder names, not traced code paths.
- Paths and symbols that no longer exist (the check script finds them), and
  unpinned links into a moving branch.
- Rules for agents mixed in (they belong in `AGENTS.md`), or history ("we
  used to", dated incidents).
- Duplicated README or setup content that drifts from the original.
