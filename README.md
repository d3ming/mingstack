# Mingstack

Agent skills for reviewing code, designing interfaces, evaluating prompts and
shipping changes. Install the pack to keep cross-skill references intact. Start with a single task.

## Try it in one project

In your project, use the [skills CLI](https://skills.sh/) with the `skills` folder in a separate checkout.

```sh
npx skills@1.12.2 add /path/to/mingstack/skills --agent codex claude-code
```

Review the selection before installing. Omit either agent you don't use.
Start a new session and try `$mingstack-help map` in Codex or
`/mingstack-help map` in Claude Code. For a first audit, ask for
`code-audit, report only`. The default audit aims to fix issues and open a PR.
Check the host's project permissions before running skills or scripts.

[Find a skill by job](skills/mingstack-help/SKILL.md).

## Contributing

Report the task, what went wrong and the smallest synthetic example that
reproduces it. Remove private context. For a proposed rule, show a second
project where it helps. This repo is generated. Maintainers incorporate
accepted changes at the source and regenerate the pack.

## Examples

| Task | Prompt |
| --- | --- |
| Review a change | [code-audit](skills/code-audit/SKILL.md) — Review this branch for bugs, report only. |
| Improve a screen | [frontend-design](skills/frontend-design/SKILL.md) — Make the checkout usable on a small phone. |
| Evaluate a workflow | [eval-tune](skills/eval-tune/SKILL.md) — Compare these two prompts on saved examples. |
| Prepare a release | [release](skills/release/SKILL.md) — Check the candidate against our release rules. |

## Suggested model levels

`metadata.suggested-level` describes the work: `scout` (bounded), `builder`
(technical), `writer` (prose), or `deep` (complex judgment). Optional
`metadata.suggested-effort` is `low`, `medium`, or `high`. These are hints,
not provider service tiers; user choices and host policy take precedence.

## Requirements and data use

- Use Python 3.11+ on macOS or Linux for Python helpers, and Node (`skill-cleaner.ts`: Node 22.6+).
- `harness-audit` can read local agent transcripts. Pass `--repo-only` to
  its scanner to skip transcript usage.
- `eval-tune` can start multiple agent sessions and incur provider charges.
  Review the run budget first.
- `decision-api` needs a configured local server or an explicitly selected
  cloud provider. Its call log stores inputs locally by default. Use
  `--no-store-input` to omit input text. Cloud calls send data to the provider.

## Companion packs

For full security audits, add
[security-audit](https://github.com/cloudflare/security-audit-skill).

Also see [pstack](https://github.com/cursor/plugins/tree/main/pstack),
[mattpocock/skills](https://github.com/mattpocock/skills), and
[agent-scripts](https://github.com/steipete/agent-scripts).

## License and credits

Original material is under the [MIT license](LICENSE). These components
retain their own notices.

- [Frontend design](skills/frontend-design/LICENSE.txt) adapts
  [Anthropic's skill](https://github.com/anthropics/skills/tree/main/skills/frontend-design)
  under Apache 2.0, with revised design and verification guidance.
- [Design doc](skills/design-doc/LICENSE) adapts Matt Pocock's
  [to-spec](skills/design-doc/upstream.toml).
- [Empirical research](skills/empirical-research/LICENSE) adapts Dan McAteer's
  [research workflow](skills/empirical-research/upstream.toml).
- [Skill cleaner](skills/harness-audit/scripts/skill-cleaner.LICENSE) adapts
  Peter Steinberger's [agent-scripts](https://github.com/steipete/agent-scripts).
