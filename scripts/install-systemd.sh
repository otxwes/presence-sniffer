#!/usr/bin/env bash
# Install and enable the presence-sniffer bench services on the Pi.
# Run from the project checkout on the Pi: sudo ./scripts/install-systemd.sh
set -euo pipefail

if [[ $EUID -ne 0 ]]; then
  echo "run with sudo: sudo $0" >&2
  exit 1
fi

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
UNIT_DIR="$PROJECT_DIR/systemd"

if [[ ! -f "$UNIT_DIR/presence-aggregator.service" ]]; then
  echo "missing units under $UNIT_DIR" >&2
  exit 1
fi

echo "note: stop any manually launched aggregator / wifi_env first"
install -m 0644 "$UNIT_DIR/presence-aggregator.service" /etc/systemd/system/
install -m 0644 "$UNIT_DIR/presence-wifi-env.service" /etc/systemd/system/
install -m 0644 "$UNIT_DIR/99-sniffer-alfa.rules" /etc/udev/rules.d/

systemctl daemon-reload
udevadm control --reload-rules

systemctl enable sniffer-monitor.service
systemctl enable presence-wifi-env.service
systemctl enable presence-aggregator.service

systemctl restart sniffer-monitor.service
systemctl restart presence-wifi-env.service
systemctl restart presence-aggregator.service

systemctl --no-pager --full status \
  presence-wifi-env.service presence-aggregator.service | sed -n '1,40p'
