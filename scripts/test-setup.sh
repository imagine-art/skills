#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export HOME="$tmp"
target="$tmp/selected skills"

./setup --help | grep -F 'story sfx'
./setup --target-dir "$target" story sfx
[ -f "$target/story/SKILL.md" ]
[ -f "$target/sfx/SKILL.md" ]
entries=("$target"/*)
[ "${#entries[@]}" -eq 2 ]

# A later typo must not even refresh an existing managed copy.
mkdir "$target/sound"
touch "$target/sound/.imagineart-setup-copy" "$target/sound/keep"
if ./setup --target-dir "$target" sound typo; then exit 1; fi
[ -f "$target/sound/keep" ]
./setup --target-dir "$target" story
[ -f "$target/sound/keep" ]
[ -f "$target/sfx/SKILL.md" ]
if ./setup --target-dir "$tmp/new" story '../story'; then exit 1; fi
[ ! -e "$tmp/new" ]

./setup --host codex story
[ -f "$HOME/.agents/skills/story/SKILL.md" ]
[ ! -e "$HOME/.agents/skills/sfx" ]
./setup --target-dir="$tmp/all"
for skill in skills/*/SKILL.md; do
  [ -f "$tmp/all/${skill#skills/}" ]
done
