# Mode: help

Tell the asker which mode fits and hand them a prompt to send. Do not start
the audit: a help request asks how, and an audit spends real time and
tokens. A message that asks for the audit itself is not a help request.

## Situation to mode

| The asker wants to | Mode | Example prompt |
| --- | --- | --- |
| Find whole controls or workflows to retire | `simplify` | `harness-audit simplify on <repo>: what would we put back today?` |
| Cut or move lines in a bloated `AGENTS.md`, `CLAUDE.md` or rules file | `instructions` | `harness-audit instructions on <repo>: which lines to cut, move or enforce` |
| Know whether the repo's skills are worth loading and well written | `skills` | `harness-audit skills on <repo>` |
| Fix one skill that misbehaves | not this skill | `eval-tune <path to its SKILL.md>: <what goes wrong>` |
| Improve this repo until its agents behave, and this skill along the way | not a mode: [eval-tune](../../eval-tune/SKILL.md) | `eval-tune harness-audit` |
| Improve only this skill | not this skill | `eval-tune <path to harness-audit/SKILL.md> on its stored cases` (they are in its source repo, not in installed packs) |
| Find out why agents call work done when it is not, or whether a hook or permission really blocks something | `gates` | `harness-audit gates on <repo>: can an agent prove <change> works where it runs?` |
| See what agents actually load, call and retry, or what a session starts with | `usage` | `harness-audit usage on <repo> since <date>` |
| Settle whether a rule or skill can go | `ablation` | `harness-audit ablation on <repo>: does <text> change behavior on <task>?` |
| Check a model change | `upgrade` | `harness-audit upgrade on <repo> from <old> to <new>` |
| Review the entire harness | `full` | `harness-audit on <repo>, target <model>` |
| Audit the code's structure, or `ARCHITECTURE.md` | not this skill | `code-audit on <repo>`, or `architecture-doc: review only` |

## State that changes the answer

Check only what applies, and mention it only when it changes the advice:

- **Transcripts.** When `scan.py` finds no sessions, `usage` is empty and
  `full` runs from the inventory alone.
- **Cost.** `ablation` needs at least three runs per variant on the target
  model; suggest it only for a removal nothing cheaper can settle.

## Reply

Lead with the mode and why it fits, give one prompt in a code block, and link
the mode file it runs. Add the host's invocation form when it differs
(`/harness-audit` in Claude Code, `$harness-audit` in Codex).
