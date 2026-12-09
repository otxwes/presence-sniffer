#!/usr/bin/env bash
# Install the Choir systemd units on the Pi. Idempotent; run as root.
#
#   sudo ./deploy/install.sh
#   ./deploy/install.sh --dry-run
set -euo pipefail

DRY_RUN=0
if [ "${1:-}" = "--dry-run" ]; then
  DRY_RUN=1
fi

if [ "$DRY_RUN" -eq 0 ] && [ "$(id -u)" -ne 0 ]; then
  echo "deploy/install.sh: run as root (or use --dry-run)" >&2
  exit 1
fi

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
UNIT_DIR="/etc/systemd/system"
ENV_FILE="/etc/presence.env"

run() {
  if [ "$DRY_RUN" -eq 1 ]; then
    printf '+ %s\n' "$*"
  else
    "$@"
  fi
}

for unit in \
  presence-feed.service \
  presence-wifi-env.service \
  presence.target \
  alfa-watch.service \
  alfa-watch.timer
do
  run install -m 0644 "$ROOT/deploy/systemd/$unit" "$UNIT_DIR/$unit"
done

run install -m 0755 "$ROOT/deploy/bin/alfa-watch.sh" /usr/local/sbin/alfa-watch.sh

if [ ! -f "$ENV_FILE" ]; then
  run install -m 0600 "$ROOT/deploy/presence.env.example" "$ENV_FILE"
  echo "Created $ENV_FILE from the example." >&2
  echo "Fill WIFI_PORT/BLE_PORT from: ls /dev/serial/by-id/" >&2
  echo "Set OSC_HOST to the Mac (192.168.50.1 on the private link)." >&2
else
  echo "Keeping existing $ENV_FILE."
fi

run systemctl daemon-reload
run systemctl enable presence.target
run systemctl enable --now alfa-watch.timer

echo "Installed. Next: edit $ENV_FILE, then 'sudo systemctl start presence.target'."
