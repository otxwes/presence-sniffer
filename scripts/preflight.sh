#!/usr/bin/env bash
# Pre-flight checks for the Choir installation on the Pi.
# Prints PASS/FAIL per check and exits non-zero if any check fails.
set -uo pipefail

ENV_FILE="/etc/presence.env"
REPO="$(cd "$(dirname "$0")/.." && pwd)"
FAIL=0

pass() { printf 'PASS  %s\n' "$*"; }
fail() { printf 'FAIL  %s\n' "$*"; FAIL=1; }

if [ -f "$ENV_FILE" ]; then
  # shellcheck disable=SC1090
  set -a
  . "$ENV_FILE"
  set +a
  pass "loaded $ENV_FILE"
else
  fail "missing $ENV_FILE"
fi

if systemctl is-active --quiet presence.target; then
  pass "presence.target active"
else
  fail "presence.target not active"
fi

if command -v iw >/dev/null 2>&1 && iw dev wlan1 info 2>/dev/null | grep -q "type monitor"; then
  pass "wlan1 in monitor mode"
else
  fail "wlan1 not in monitor mode"
fi

for var in WIFI_PORT BLE_PORT; do
  path="${!var:-}"
  if [ -n "$path" ] && [ -e "$path" ]; then
    pass "$var exists: $path"
  else
    fail "$var missing or not a device: ${path:-<unset>}"
  fi
done

if [ -s "$REPO/state/baseline.json" ]; then
  pass "baseline present: state/baseline.json"
else
  fail "baseline missing/empty: state/baseline.json"
fi

STATE="$(curl -fsS --max-time 3 http://127.0.0.1:8080/state.json 2>/dev/null || true)"
if [ -n "$STATE" ] && python3 -c 'import json,sys; d=json.load(sys.stdin); sys.exit(0 if not d.get("stale", True) else 1)' <<<"$STATE"; then
  pass "visual state fresh"
else
  fail "visual state stale or unreachable"
fi

if [ -n "${OSC_HOST:-}" ] && ping -c1 -W1 "$OSC_HOST" >/dev/null 2>&1; then
  pass "Mac reachable at $OSC_HOST"
else
  fail "Mac unreachable at ${OSC_HOST:-<unset>}"
fi

if [ -f "$ENV_FILE" ] && grep -q '<' "$ENV_FILE"; then
  fail "placeholders remain in $ENV_FILE"
else
  pass "no placeholders in $ENV_FILE"
fi

AVAIL_KB="$(df -Pk "$REPO" | awk 'NR==2 {print $4}')"
if [ "${AVAIL_KB:-0}" -ge 1048576 ]; then
  pass "disk >= 1 GB free"
else
  fail "disk < 1 GB free"
fi

exit "$FAIL"
