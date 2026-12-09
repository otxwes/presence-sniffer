# Installation network — private Mac↔Pi link

The installation does **not** use the gallery router or gallery Wi-Fi. The Pi
and the Mac sit together and talk over a private `192.168.50.0/24` Ethernet
link. The Mac's Wi-Fi stays free for internet; the Pi's Wi-Fi is
development-only.

## Address plan

| Device | Address | Used for |
|---|---|---|
| Mac | `192.168.50.1` | OSC receiver (`:9090`), browser, SSH client |
| Pi | `192.168.50.2` | SSH, visual meter (`http://192.168.50.2:8080/`), feed |
| Gateway | none | the link is local-only |

`/etc/presence.env` on the Pi sets `OSC_HOST=192.168.50.1`.

## Mode A — direct Ethernet (primary)

Hardware: a USB-C Gigabit Ethernet adapter **or** a USB-C-to-RJ45 cable on the
Mac, and a normal Ethernet cable (or the cable's RJ45 end) to the Pi. The Pi
and Mac must be close enough for the cable; 3.3 ft is tight, 5–6.6 ft is
safer.

### One-time bootstrap (before the first direct boot)

The Pi needs the `choir-link` profile created **once** while it is reachable.
Any one of these works:

- **Wi-Fi, if configured:** power the Pi, SSH to it, and run
  `scripts/choir-link.sh up`. No router cable is needed.
- **Router Ethernet for one boot:** connect the Pi to the router, SSH, run the
  helper, then unplug. The profile autoconnects on the direct link afterward.
- **Mac Internet Sharing (no router):** connect the Pi to the Mac's USB-C
  Ethernet adapter, share the Mac's Wi-Fi to that adapter (System Settings →
  General → Sharing → Internet Sharing). The Pi's normal DHCP profile gets a
  lease; SSH to that address and run the helper. Then turn sharing off and set
  the Mac's adapter to `192.168.50.1/24`.
- **Console:** HDMI + keyboard on the Pi, run the helper locally.

After the profile exists, the Pi boots directly connected to the Mac with no
router. `autoconnect` is enabled and `never-default` keeps the link local.

### Mac

1. Plug in the adapter/cable. Find the service name:

   ```bash
   networksetup -listallnetworkservices
   ```

2. Set the adapter to a manual address with **no router**:

   ```bash
   sudo networksetup -setmanual "USB 10/100/1000 LAN" \
     192.168.50.1 255.255.255.0
   ```

   Use the actual service name from step 1. Leave the router/gateway blank.

3. Confirm the interface has the address:

   ```bash
   ifconfig | grep -A3 "192.168.50.1"
   ```

### Pi

Create and activate the `choir-link` NetworkManager profile:

```bash
scripts/choir-link.sh up
```

The helper creates (or updates) a profile on `eth0` with
`192.168.50.2/24`, `never-default`, IPv6 disabled, autoconnect, and a high
autoconnect priority. If you are SSH'd over that same Ethernet interface,
the session will drop; reconnect at `192.168.50.2`.

If the Pi's built-in `eth0` must stay on home DHCP, use a USB Ethernet adapter
for the link and set `CHOIR_IFACE=eth1`:

```bash
CHOIR_IFACE=eth1 scripts/choir-link.sh up
```

### Verify

From the Mac:

```bash
ping -c3 192.168.50.2
ssh otxwes@192.168.50.2
curl http://192.168.50.2:8080/state.json
```

OSC is UDP; the simplest receiver is the Max patch. With the feed running on
the Pi, open `maxforlive/presence_osc.maxpat` and confirm the number boxes
move. A plain listener also works:

```bash
python3 - <<'PY'
import socket
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.bind(("0.0.0.0", 9090))
while True:
    data, addr = s.recvfrom(65535)
    print(addr, data[:80])
PY
```

Reboot the Pi once and confirm `.2` returns without a console. The profile has
`autoconnect yes`; if it does not return, run `scripts/choir-link.sh up` from
the Mac over a serial/console path or re-check the profile.

### Return to the home network

```bash
scripts/choir-link.sh down
```

`down` brings `choir-link` down and reconnects the first other Ethernet
profile it finds (normally the DHCP `Wired connection 1`). To prevent
`choir-link` from grabbing the interface again, it sets autoconnect off
first.

## Mode B — travel-router fallback

Use this only if the Pi and Mac must be separated, or if the Mac has no
USB-C Ethernet adapter and you do not want to buy one.

- Router LAN: `192.168.50.0/24`, router address `192.168.50.254`.
- DHCP on; static leases Mac `.1` (by its Wi-Fi MAC) and Pi `.2`.
- Leave the router's WAN unplugged; no internet is required.
- Connect the Pi to a LAN port; join the Mac to the router's Wi-Fi.
- macOS will report "no internet" on that Wi-Fi. That is expected; authorize
  Ableton before the demo. SSH, OSC, and the visual still work.
- If both devices are wired, turn the router's Wi-Fi off.

The same addresses, `OSC_HOST`, and visual URL apply. The Pi's normal DHCP
Ethernet profile connects without changes.

## Mode C — Pi as Wi-Fi AP (last resort, no purchase)

This is documented for completeness, not part of the v1 acceptance path.

- Install `hostapd` + `dnsmasq`; put the Pi's onboard `wlan0` in AP mode with
  SSID `choir-pi`, address `192.168.50.2/24`, DHCP range
  `192.168.50.100–200`, and a static lease for the Mac at `.1`.
- Use a 2.4 GHz channel (the ALFA environment capture is 5 GHz). The AP
  beacons become constant `wifi_aps` weather; the baseline captures them.
- Keep the Pi's AP antenna away from the XIAO WiFi antenna. A strong local
  2.4 GHz AP can desensitize the probe sensor.
- The Mac's Wi-Fi is occupied by the Pi AP, so it has no internet during the
  run.

## Troubleshooting

| Symptom | Check |
|---|---|
| `ping 192.168.50.2` fails | Is the cable/adapter seated? Does the Mac service have `192.168.50.1/24`? Does `scripts/choir-link.sh status` show `.2` on the Pi? |
| SSH drops when running `up` | Expected if the session is on `eth0`; reconnect at `.2`. Run the helper over Wi-Fi or a console instead. |
| Pi has no `.2` after reboot | `nmcli connection show choir-link`; `nmcli connection up choir-link`; confirm `connection.autoconnect yes`. |
| macOS says "no internet" | Expected in Mode B; in Mode A, the Mac's Wi-Fi should still carry internet. Check the service order / default route. |
| OSC number boxes do not move | Mac firewall: allow incoming UDP 9090 for Max/Ableton. Confirm `OSC_HOST=192.168.50.1` and the feed is running. |
| Visual page does not load | `curl http://127.0.0.1:8080/state.json` on the Pi; check `--visual-port` and the bind-failure log. |
| Pi's own `wlan0` appears in the feed | The Pi is scanning as an unassociated station. Baseline captures it as constant; if it is distracting, take `wlan0` down for the run (`sudo ip link set wlan0 down`) and restore it afterward. |
| Wrong subnet | The link is `192.168.50.0/24`; do not use the gallery's `192.168.x.x` range. |

No mDNS is required at the gallery; use the IPs. `sniffer.local` remains a
home convenience. The link is local-only and carries no cloud traffic.
