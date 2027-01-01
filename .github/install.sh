#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
export HOME="$tmp/home" DISABLE_TELEMETRY=1 CI=1
mkdir "$HOME" "$tmp/project"
cd "$tmp/project"
git init -q
npx --yes skills@1.12.2 add "$root/skills" --agent codex claude-code --yes
for host in .agents .claude; do
  diff -qr "$root/skills" "$host/skills"
done
python3 -B .agents/skills/frontend-design/scripts/check-slop.py --help >/dev/null
python3 -B .claude/skills/eval-tune/scripts/skill-eval.py --help >/dev/null
