#!/usr/bin/env bash
# Switch the Pi's Ethernet interface between the private installation link
# (192.168.50.0/24, no router) and the normal DHCP profile.
#
# Usage:
#   scripts/choir-link.sh up       # create/activate the static link
#   scripts/choir-link.sh down     # return to the previous DHCP profile
#   scripts/choir-link.sh status   # show the address and ping the Mac
#
# Environment overrides:
#   CHOIR_IFACE=eth1       # use a USB Ethernet adapter for the link
#   CHOIR_PROFILE=...      # NetworkManager profile name
#   CHOIR_PI_IP=...        # default 192.168.50.2
#   CHOIR_MAC_IP=...       # default 192.168.50.1
set -euo pipefail

IFACE="${CHOIR_IFACE:-eth0}"
PROFILE="${CHOIR_PROFILE:-choir-link}"
PI_IP="${CHOIR_PI_IP:-192.168.50.2}"
MAC_IP="${CHOIR_MAC_IP:-192.168.50.1}"

say() { printf '%s\n' "$*" >&2; }

need_nmcli() {
  command -v nmcli >/dev/null 2>&1 || {
    say "nmcli not found; NetworkManager is required for this helper."
    exit 1
  }
}

sudo_cmd() {
  if [ "$(id -u)" -eq 0 ]; then
    "$@"
  else
    sudo "$@"
  fi
}

profile_exists() {
  nmcli -t -f NAME connection show | grep -Fxq "$PROFILE"
}

previous_ethernet_profile() {
  nmcli -t -f NAME,TYPE connection show |
    awk -F: -v p="$PROFILE" '$2 == "802-3-ethernet" && $1 != p { print $1; exit }'
}

up() {
  need_nmcli
  if profile_exists; then
    sudo_cmd nmcli connection modify "$PROFILE" \
      connection.interface-name "$IFACE" \
      ipv4.method manual \
      ipv4.addresses "$PI_IP/24" \
      ipv4.never-default yes \
      ipv6.method disabled \
      connection.autoconnect yes \
      connection.autoconnect-priority 100
  else
    sudo_cmd nmcli connection add type ethernet ifname "$IFACE" con-name "$PROFILE" \
      ipv4.method manual \
      ipv4.addresses "$PI_IP/24" \
      ipv4.never-default yes \
      ipv6.method disabled
    sudo_cmd nmcli connection modify "$PROFILE" \
      connection.autoconnect yes \
      connection.autoconnect-priority 100
  fi
  say "Activating $PROFILE on $IFACE ($PI_IP/24)."
  say "If this SSH session runs over $IFACE it will drop; reconnect at $PI_IP."
  sudo_cmd nmcli connection up "$PROFILE"
  say "Up. The Mac should be $MAC_IP/24 with no router."
}

down() {
  need_nmcli
  sudo_cmd nmcli connection modify "$PROFILE" connection.autoconnect no 2>/dev/null || true
  sudo_cmd nmcli connection down "$PROFILE" 2>/dev/null || true
  local prev
  prev="$(previous_ethernet_profile || true)"
  if [ -n "$prev" ]; then
    say "Reconnecting previous Ethernet profile: $prev"
    sudo_cmd nmcli connection up "$prev" || true
  else
    say "No other Ethernet profile found; $IFACE is left down."
  fi
}

status() {
  ip -4 addr show "$IFACE" || true
  say ""
  if ping -c1 -W1 "$MAC_IP" >/dev/null 2>&1; then
    say "Mac reachable at $MAC_IP"
  else
    say "Mac NOT reachable at $MAC_IP"
  fi
}

case "${1:-status}" in
  up) up ;;
  down) down ;;
  status) status ;;
  *)
    say "usage: $0 {up|down|status}"
    exit 2
    ;;
esac
