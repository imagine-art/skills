#!/usr/bin/env bash
set -u
cd "$(dirname "$0")/.." || exit 1
fail=0

check() { # name condition
  if [ "$2" -eq 0 ]; then echo "ok - $1"; else echo "FAIL - $1"; fail=1; fi
}

# Foreign folder: setup must fail, not print Done, and leave the file unchanged.
tmp=$(mktemp -d)
mkdir -p "$tmp/social"
printf 'foreign\n' > "$tmp/social/SKILL.md"
out=$(./setup --target-dir "$tmp" 2>&1); code=$?
[ "$code" -ne 0 ]; check "foreign folder exits non-zero" $?
case "$out" in *"social not installed"*) check "foreign folder reported not installed" 0;; *) check "foreign folder reported not installed" 1;; esac
case "$out" in *$'\nDone.'*) check "foreign folder does not print Done" 1;; *) check "foreign folder does not print Done" 0;; esac
[ "$(cat "$tmp/social/SKILL.md")" = "foreign" ]; check "foreign file unchanged" $?
rm -rf "$tmp"

# Clean target: setup succeeds.
tmp=$(mktemp -d)
out=$(./setup --target-dir "$tmp" 2>&1); code=$?
[ "$code" -eq 0 ]; check "clean target exits zero" $?
[ -f "$tmp/social/SKILL.md" ]; check "clean target installs social" $?

# Already symlinked correctly: rerunning setup still succeeds.
out=$(./setup --target-dir "$tmp" 2>&1); code=$?
[ "$code" -eq 0 ]; check "already symlinked exits zero" $?
case "$out" in *"social already symlinked"*) check "already symlinked reported" 0;; *) check "already symlinked reported" 1;; esac
rm -rf "$tmp"

exit "$fail"
