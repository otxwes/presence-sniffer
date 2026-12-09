#!/usr/bin/env bash
# Restore the ALFA's monitor mode if NetworkManager or a hotplug reverted it.
# Safe to run every 10 seconds: exits quietly when wlan1 is absent or already
# in monitor mode.
set -euo pipefail

IFACE="${ALFA_IFACE:-wlan1}"
IW_BIN="$(command -v iw || true)"
IP_BIN="$(command -v ip || true)"
IW_BIN="${IW_BIN:-/usr/sbin/iw}"
IP_BIN="${IP_BIN:-/usr/sbin/ip}"

if [ ! -e "/sys/class/net/$IFACE" ]; then
  exit 0
fi

if "$IW_BIN" dev "$IFACE" info 2>/dev/null | grep -q "type monitor"; then
  exit 0
fi

echo "alfa-watch: restoring monitor mode on $IFACE" >&2
"$IP_BIN" link set "$IFACE" down || true
"$IW_BIN" dev "$IFACE" set type monitor
"$IP_BIN" link set "$IFACE" up
