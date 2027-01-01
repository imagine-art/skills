#!/usr/bin/env bash
# The update checker prints one line. This checks the text line stays exactly as it was and the
# --json line is JSON a script can read without a parser for our own format.
set -uo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
script="$here/scripts/update-check.sh"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
pass=0; fail=0

check() { # <name> <expected> <actual>
  if [ "$2" = "$3" ]; then pass=$((pass+1)); printf 'ok   %s\n' "$1";
  else fail=$((fail+1)); printf 'FAIL %s\n  expected: %s\n  actual:   %s\n' "$1" "$2" "$3"; fi
}

# run <local> <remote> [flags...]
run() {
  local local_ver=$1 remote_ver=$2; shift 2
  local dir="$WORK/$RANDOM$RANDOM"
  mkdir -p "$dir/skill" "$dir/state"
  printf '%s\n' "$local_ver" > "$dir/skill/VERSION"
  printf '%s\n' "$remote_ver" > "$dir/remote"
  SKILL_DIR="$dir/skill" SKILLS_STATE="$dir/state" REMOTE_URL="file://$dir/remote" \
    bash "$script" "$@" 2>/dev/null
}

check "plain output is unchanged" \
  "UPGRADE_AVAILABLE 1.0.0 1.1.0" \
  "$(run 1.0.0 1.1.0)"

check "--json prints one line of JSON" \
  '{"state":"UPGRADE_AVAILABLE","local":"1.0.0","remote":"1.1.0"}' \
  "$(run 1.0.0 1.1.0 --json)"

check "--json says up to date instead of printing nothing" \
  '{"state":"UP_TO_DATE","local":"1.0.0","remote":"1.0.0"}' \
  "$(run 1.0.0 1.0.0 --json)"

check "plain mode still prints nothing when up to date" \
  "" \
  "$(run 1.0.0 1.0.0)"

check "--json rejects an HTML error page as a version" \
  '{"state":"UP_TO_DATE","local":"1.0.0","remote":"1.0.0"}' \
  "$(run 1.0.0 "<html>404</html>" --json)"

check "--json and --force work together" \
  '{"state":"UPGRADE_AVAILABLE","local":"2.0.0","remote":"2.1.0"}' \
  "$(run 2.0.0 2.1.0 --json --force)"

# The second run reads the cache instead of the network, and has to answer the same.
cached="$WORK/cached"
mkdir -p "$cached/skill" "$cached/state"
printf '1.0.0\n' > "$cached/skill/VERSION"
printf 'UP_TO_DATE 1.0.0\n' > "$cached/state/last-update-check"
check "--json answers from a fresh cache too" \
  '{"state":"UP_TO_DATE","local":"1.0.0","remote":"1.0.0"}' \
  "$(SKILL_DIR="$cached/skill" SKILLS_STATE="$cached/state" REMOTE_URL="file:///nowhere" bash "$script" --json 2>/dev/null)"

# An upgrade is the news: "up to date" must not follow it as a second line.
rm -f "$cached/state/last-update-check"
printf '0.9.0\n' > "$cached/state/just-upgraded-from"
check "--json prints one line after an upgrade" \
  '{"state":"JUST_UPGRADED","local":"0.9.0","remote":"1.0.0"}' \
  "$(SKILL_DIR="$cached/skill" SKILLS_STATE="$cached/state" REMOTE_URL="file:///nowhere" bash "$script" --json 2>/dev/null)"

# A real JSON reader must accept the line, not just the expected string.
json_line="$(run 3.0.0 3.1.0 --json)"
if printf '%s' "$json_line" | python3 -c 'import json,sys; d=json.load(sys.stdin); assert d["state"]=="UPGRADE_AVAILABLE" and d["local"]=="3.0.0" and d["remote"]=="3.1.0"' 2>/dev/null; then
  pass=$((pass+1)); printf 'ok   the line parses as JSON\n'
else
  fail=$((fail+1)); printf 'FAIL the line parses as JSON: %s\n' "$json_line"
fi

printf '\n%d passed, %d failed\n' "$pass" "$fail"
[ "$fail" -eq 0 ]
