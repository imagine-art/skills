#!/usr/bin/env bash
# Checks which existing symlinks ./setup replaces and which it leaves alone.
# Usage: bash scripts/test-setup-symlinks.sh   (uses temp folders only)
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd -P)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/home" "$TMP/target"
fail=0

check() { # check <name> <command...>
  local name="$1"; shift
  if "$@"; then echo "ok - $name"; else echo "FAIL - $name"; fail=1; fi
}
run_setup() {
  code=0
  HOME="$TMP/home" bash "$REPO/setup" --host claude --target-dir "$TMP/target" > "$TMP/out" 2>&1 || code=$?
}
links_to() { [ "$(readlink "$TMP/target/$1")" = "$2" ]; }

# Clean install, then a re-run.
run_setup
check "clean install exits 0" [ "$code" -eq 0 ]
check "clean install links story" links_to story "$REPO/skills/story"
run_setup
check "re-run exits 0" [ "$code" -eq 0 ]
check "re-run keeps the link" grep -q "story already symlinked" "$TMP/out"

# The user's own skill, linked from somewhere else.
mkdir -p "$TMP/mine/story"
echo mine > "$TMP/mine/story/SKILL.md"
rm "$TMP/target/story" "$TMP/target/sound"
ln -s "$TMP/mine/story" "$TMP/target/story"
run_setup
check "user's own link is kept" links_to story "$TMP/mine/story"
check "user's own file is unchanged" [ "$(cat "$TMP/mine/story/SKILL.md")" = "mine" ]
check "user is warned about the kept link" grep -q "target/story exists.*leaving alone" "$TMP/out"
check "other skills are still installed" links_to sound "$REPO/skills/sound"

# Stale links: a broken one, and one into another ImagineArt clone.
mkdir -p "$TMP/old-clone/skills/social" "$TMP/old-clone/.claude-plugin"
cp "$REPO/.claude-plugin/marketplace.json" "$TMP/old-clone/.claude-plugin/"
rm "$TMP/target/story" "$TMP/target/social"
ln -s "$TMP/deleted/skills/story" "$TMP/target/story"
ln -s "$TMP/old-clone/skills/social" "$TMP/target/social"
run_setup
check "stale links: setup exits 0" [ "$code" -eq 0 ]
check "broken link is replaced" links_to story "$REPO/skills/story"
check "link to an older clone is replaced" links_to social "$REPO/skills/social"

exit "$fail"
