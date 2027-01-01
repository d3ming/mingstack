# Mode: instructions

Decide whether each line an agent is told to follow earns its place and sits
in the right place: always-loaded files (`AGENTS.md`, `CLAUDE.md`,
`GEMINI.md`, rules folders), role definitions, prompts and injected text.
First [test the need](simplify.md) for the behavior behind each flagged
group. Give surviving lines a verdict, owner and reason.

## Start with the scan

`scan.py`'s first three sections cover this mode: the Markdown inventory with
size budgets and path leads, history in instruction text, and a `CLAUDE.md` or
`GEMINI.md` that hides `AGENTS.md` ([host loading](host-loading-and-evidence.md)).
Its agent-usage section ends with every tracked Markdown file no tool call
named; start the "do we need this file" pass there, then split the rest of the
inventory by folder across reviewers. A per-file Decisions API pass found
only dated history and missed every deletion that rested on overlap.
Optional bundled ratchets: if a repo opts into `.instruction-budget.json`
(with `instruction-budget.py` and `instruction-text-check.py`), report missing
budgets or drift. Their absence is not a defect on its own; suggest adopting
them when instruction growth is an observed problem.
- `git log --since <window> --numstat -- <instruction files>` shows where
  growth came from (FM-13). Standing rules added without an owner or review
  sunset accumulate and stretch past their scope; flag net-growing rule files
  and any shared-queue workflow that lacks explicit ownership, lease expiry, or
  a WIP cap.

Grep named paths and commands against their own `--help`, each other and
user-level instructions; test a pattern on a known match before reporting
zero hits.

## Structure a strong model no longer needs

| Pattern | Looks like | Fix |
| --- | --- | --- |
| Verification ritual | "Double-check", a repeat lookup after the result confirmed the action | Delete; keep a named check for a failure the result would not show |
| Review at every step | A second model or agent reviewing each tool call or stage | One check of the finished work against written criteria |
| Reasoning scaffold | "Think step by step", scratchpad tags, a think tool, "show your reasoning" | Delete and set effort |
| Booster | IMPORTANT, MUST, CRITICAL, "be extra careful" in instructions (not output markers) | State the rule once with when and why, or name the specific risk |
| Fixed process | Numbered steps for judgment work | Give the goal, the reason and what done looks like. Keep steps where order or completeness matters |
| Ask-first reflex | Stopping for the user when the answer is reachable (a 403, a missing file, a call it owns) | Say what it may decide alone; keep asks for approvals |
| Fixed roles or mandated delegation | "Always delegate X", roles split like an org chart, a routing rubric copied into several places | Say when delegation pays; divide work by the context each part needs |
| Hidden or wrong-sized limit | A cap or timeout sized for an older model; a rule about time the model cannot see | Check real limits and existing protection before retaining a separate cap |
| Countdown or early reset | A token countdown, forced session rotation, early compaction | Remove it, unless the vendor notes say otherwise |
| Rule without a reason | A bare ban, or an incident story in place of the reason | Keep the reason beside the rule; move the history to the commit message |

## What the model needs and lacks

Facts it cannot find (environment, boundaries, which command certifies work);
one current answer where instructions conflict with each other or the host;
a check instead of prose for a rule that must hold ([gates](gates.md)); and,
for unattended runs, a way to report a broken task to someone who reads it.

## Verdict per line

| Verdict | Test | Action |
| --- | --- | --- |
| Derivable or owned elsewhere | Code, `ls`, `--help`, config, a hook, a skill trigger or a narrower file says it | Delete. It is not a safeguard, so it needs no proof that a failure is obsolete |
| Enforceable | The outcome still matters | Prefer an existing direct check. Add enforcement only for a demonstrated gap |
| Model scaffold | A weakness the target model lacks (table above) | Delete, or move it to the one worker that needs it |
| Interface prose | Example payloads duplicating a schema; layout described in paragraphs | State it once in the schema or `--help`; use a reference image and a render check |
| Rigid style ban | A blanket code-style or comment rule not protecting safety, data or approvals | A formatter, or a cue to match the surrounding code |
| History or audience | Who asked, when it broke, the incident story | Delete the clause; the reason stays |
| Restatement | Repeats a nearby rule | Delete one, unless a host that never loads the original reads the copy |
| Preference, fact or boundary | A real choice, environment fact, approval or data limit the repo cannot show | Keep once, scoped, with its reason |

When a rule is ignored, find the layer before blaming the wording: loaded,
selected, tools exposed, executed, check run.

## Where a rule goes

Start from an observed failure; the first row that can hold it wins.

| Place | Use for | Note |
| --- | --- | --- |
| Check, hook, permission or lint | Machine-decidable rules | Prove with a violation and a normal pass; fail on stale exemptions; the error names the fix, never a bypass |
| Tool schema or CLI | Flags, enums, output shape | State once in the schema or `--help`; send long logs to files |
| Render check | UI, diagrams, motion | Reference image plus render-and-inspect |
| Command output | Mechanics and next steps | Arrives when needed |
| Commit message or one-line comment | Why code is the way it is | Only where an agent would undo a non-obvious choice |
| Nested `AGENTS.md` | Facts for one subtree | Never restate root rules; nested files may not load |
| Skill | A procedure, fast-moving CLI or internal SDK | See [skills](skills.md) |
| Handoff file | State that crosses sessions or agents | Goal, verified decisions, paths, check command |
| Worker brief | One job's files, limits, proof and stop rule | Scoped to that worker |
| Root `AGENTS.md` | About a screen of gotchas, boundaries and entry commands | Optional: `instruction-budget.py` can hold the size if adopted |
