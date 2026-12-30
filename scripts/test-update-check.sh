#!/usr/bin/env bash
# Offline update-check regression: no network or real home-directory writes.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/bin" "$TMP/repo"
printf '1.2.3\n' > "$TMP/repo/VERSION"
cat > "$TMP/bin/curl" <<'MOCK'
#!/usr/bin/env bash
printf '%s\n' "$MOCK_VERSION"
exit "$MOCK_STATUS"
MOCK
chmod +x "$TMP/bin/curl"
export PATH="$TMP/bin:$PATH" SKILL_DIR="$TMP/repo" SKILLS_STATE="$TMP/state"
export MOCK_VERSION='' MOCK_STATUS=22
test -z "$(bash "$ROOT/scripts/update-check.sh")"
test ! -e "$SKILLS_STATE/last-update-check"
export MOCK_STATUS=0 MOCK_VERSION='1....'
test -z "$(bash "$ROOT/scripts/update-check.sh")"
test ! -e "$SKILLS_STATE/last-update-check"
export MOCK_VERSION='1.2.4'
test "$(bash "$ROOT/scripts/update-check.sh")" = 'UPGRADE_AVAILABLE 1.2.3 1.2.4'
test "$(cat "$SKILLS_STATE/last-update-check")" = 'UPGRADE_AVAILABLE 1.2.3 1.2.4'
export MOCK_VERSION='1.2.3'
test -z "$(bash "$ROOT/scripts/update-check.sh" --force)"
test "$(cat "$SKILLS_STATE/last-update-check")" = 'UP_TO_DATE 1.2.3'
echo 'Update check regressions passed'
