# presence-sniffer

Portable device-presence sniffer → audio/visual instrument. See [PLAN.md](PLAN.md).

Passively senses nearby Wi-Fi / BLE / RF activity and maps it to Ableton Live
(via OSC) and a visualizer. **Crowd/presence-density instrument only** — it does not
and cannot identify specific people or device owners.

## Quick start (Mac dev, Phase 0)

```bash
./scripts/run.sh                  # creates .venv, installs deps + choir CLI
source .venv/bin/activate
choir check                       # verify link, sensors, OSC over Ethernet, plugin
choir up                          # bring the bench online (fixes link/env/services)
choir demo                        # prepare plugin + feed + Ableton, then open Live and load choir_layer
choir feed                        # live compact sensor summary (--once for one snapshot)
python -m presence.aggregator --simulator          # runs sim + OSC bridge (Ctrl-C to stop)
python -m presence.aggregator --simulator --print  # also prints events to console
# real boards on the Pi (concurrently): board 1 WiFi = B8:…:D8, board 2 BLE = 44:…:68
python -m presence.aggregator \
  --serial-wifi "/dev/serial/by-id/usb-Espressif_USB_JTAG_serial_debug_unit_B8:1F:3F:D9:28:D8-if00" \
  --serial-ble "/dev/serial/by-id/usb-Espressif_USB_JTAG_serial_debug_unit_44:B1:76:B0:55:68-if00" \
  --wifi-env-port 9998 --rf-warmth \
  --osc-host 192.168.1.156 --osc-port 9090 --print
```

Current bench network (2026-12-07): Pi `sniffer.local` / `192.168.1.204` on
`xenonia` 2.4 GHz; Mac OSC host `192.168.1.156`. On the Pi the aggregator and
ALFA capture run as `presence-aggregator.service` / `presence-wifi-env.service`;
see [BENCH.md](BENCH.md#wifi-profiles--bench-network-2026-12-07) for the old
network and switch-back steps.

OSC defaults to `127.0.0.1:9090`; the bench command above sends to the Mac at
`192.168.1.156:9090`. Open `maxforlive/presence_osc.maxpat` in Max (or drop the
`.amxd` equivalent into Live) to receive it.

## Layout

```
src/presence/          core package
  events.py            event dataclasses (PresenceEvent, DensityStats)
  bus.py               asyncio pub/sub event bus
  simulator.py         fake sensor for hardware-free dev
  aggregator.py        daemon: sensor -> bus -> subscribers (OSC, viz)
  osc_bridge.py        bus -> OSC UDP sender
  sensors/             real radio adapters (ESP32 serial, Scapy Wi-Fi, BLE)
  viz/                 web visualizer (Phase 4)
maxforlive/            Max for Live patch: OSC receiver + mapping macros
scripts/run.sh         env bootstrap
tests/                 unit tests
```

## Ethics

Passive sensing of broadcast signals only. Never intercept, decrypt, or deanonymize
traffic. Do not use to profile or track individuals.
