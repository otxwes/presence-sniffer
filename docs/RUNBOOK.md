# The Choir — installation runbook

Operational guide for the ongoing gallery run. The piece senses anonymous
device broadcasts, turns them into a live sound layer, and lets visitors hear
the room change when they deactivate a device.

## Signal flow

```
XIAO WiFi probe ─┐
XIAO BLE adverts ─┼─> Pi aggregator ─> OSC (UDP 9090) ─> Mac Max/Ableton
ALFA 5 GHz env ──┤        │                                  │
Nooelec rf_warmth┘        ├─> visual meter (Pi :8080)        └─> speakers
                          └─> JSONL session log
```

- Presence is room-scale: the aggregator's RSSI floor excludes far-away
  devices; the building's APs/RF are weather, not audience presence.
- Purity is baseline-relative: the room at its captured baseline is clean;
  the audience's additions drive the shadow. The envelope is fast attack /
  slow release.
- The audio source is interchangeable. The sensor layer is the piece.

## Private installation LAN

The installation does **not** use the gallery router or gallery Wi-Fi. See
[`docs/NETWORK.md`](NETWORK.md) for the full topology and troubleshooting.

| Device | Address | Use |
|---|---|---|
| Mac | `192.168.50.1` | OSC receiver (`:9090`), browser |
| Pi | `192.168.50.2` | SSH, visual `http://192.168.50.2:8080/`, feed |

Direct Ethernet (USB-C adapter/cable) is the primary link; a dedicated travel
router is the fallback if the Pi and Mac must be separated.

## Before the run

1. **Power and link.** Pi powered, ALFA and Nooelec connected, XIAO boards on
   their by-id ports. From the Mac, the quickest path is:

   ```bash
   choir demo   # or: choir check to verify without launching Ableton
   ```

   `choir demo` fixes the Mac adapter IP / Pi `choir-link` / `OSC_HOST` if
   needed, starts `presence.target`, verifies every sensor lane and OSC packets
   on the Pi's `eth0` to `192.168.50.1:9090`, ensures the plugin is installed,
   and opens Ableton if it is not running. The manual steps below remain the
   reference. Confirm the Mac can reach the Pi:

   ```bash
   ssh otxwes@192.168.50.2
   ```

2. **ALFA monitor mode.**

   ```bash
   iw dev wlan1 info | grep "type monitor"
   ```

   If it is missing, `sudo systemctl restart sniffer-monitor` or wait for
   `alfa-watch.timer` (10 s).

3. **Services.**

   ```bash
   sudo systemctl start presence.target
   sudo systemctl status presence-feed presence-wifi-env --no-pager
   ```

4. **Pre-flight.**

   ```bash
   cd ~/presence-bench
   ./scripts/preflight.sh
   ```

   Every line must be `PASS`. The pre-flight checks the target, ALFA monitor
   mode, both serial ports, the baseline, a fresh `/state.json`, the Mac at
   `192.168.50.1`, placeholders in `/etc/presence.env`, and disk space. From
   the Mac, `choir check` gives the fuller bench report including the
   Ethernet OSC path and plugin install.

5. **Visual.** Open `http://192.168.50.2:8080/` on the Mac. It should show a
   fresh state (`stale: false`), the purity bar, and the anonymous dot field.
   For a compact live summary in the terminal, run `choir feed` (add
   `--once` for one snapshot, or `--interval` to change the refresh rate).

6. **Audio.** Open the Ableton session and confirm the Max device receives
   live OSC (the number boxes move). The device must be on the chosen source
   track as an audio effect.

7. **Recording.** Start the line-out recording **before** the first visitor:

   ```bash
   scripts/record-lineout.sh --device <audio-interface-index> \
     --out ~/choir-recordings/$(date +%Y%m%d-%H%M%S).wav
   ```

   List devices with:

   ```bash
   ffmpeg -f avfoundation -list_devices true -i ""
   ```

   Use the audio interface's input index, never a microphone. The script
   refuses `default`/microphone-like device strings.

## Baseline capture (room empty)

The baseline is the room's quiet-state reference. Capture it **with the
sensors connected and the room empty**. A capture with no sensors wired
produces zero-valued snapshots and must not replace a good baseline.

1. Stop the feed so the serial ports are free:

   ```bash
   sudo systemctl stop presence-feed
   ```

2. Keep the ALFA environment service running (it feeds UDP 9998), and load the
   host settings:

   ```bash
   set -a; . /etc/presence.env; set +a
   test -e "$WIFI_PORT" && test -e "$BLE_PORT" && echo "sensors present"
   ```

3. Back up the current baseline and capture:

   ```bash
   cd ~/presence-bench
   cp state/baseline.json state/baseline.previous.json 2>/dev/null || true
   ~/.venvs/presence/bin/python -m presence.aggregator \
     --serial-wifi "$WIFI_PORT" --serial-ble "$BLE_PORT" \
     --wifi-env-port 9998 --rf-warmth \
     --capture-baseline 20 --baseline state/baseline.json \
     --rssi-floor "$RSSI_FLOOR" --visual-port 0 --print
   ```

   Wait for `[baseline] captured N samples` and the density/churn/proximity
   line, then stop with Ctrl-C.

4. **Validate before trusting it:**

   ```bash
   python3 - <<'PY'
   import json
   d = json.load(open("state/baseline.json"))
   print(d)
   assert d["sample_count"] >= 10, "too few samples"
   assert d["density"] > 0, "zero density: sensors were not feeding"
   PY
   ```

   If either assertion fails, restore the previous file and fix the sensors:

   ```bash
   cp state/baseline.previous.json state/baseline.json
   ```

5. Restart the feed:

   ```bash
   sudo systemctl start presence-feed
   ./scripts/preflight.sh
   ```

A clean room should read `purity ≈ 1.0` at baseline. One nearby phone should
move it; removing the phone should recover slowly over ~10–30 s.

## Calibration

Do this once per venue, then leave the settings alone during the run.

- **RSSI floor.** With the room empty, then with 1, 3, and 5 people, record
  density at `-70`, `-75`, `-80`, and `-85` dBm for 30 s each. Choose the
  floor where the room's people move density and the building's devices fade.
  Set `RSSI_FLOOR` in `/etc/presence.env`; restart the feed.
- **Voice cap / shadow balance.** Tune in the Max device: the choir should be
  inviting at baseline, the shadow uncomfortable but musical, and
  deactivation should audibly clear the room. Do not make the shadow so harsh
  that visitors leave.
- **Sensitivity.** Use the **Sensitivity** dial in `choir_layer` (0.25–4.0,
  default 1.0) to scale how much one device matters: higher values make a
  small gathering (e.g. 5 devices) strong; lower values make the same 5
  devices subtle in a larger gathering. The value is sent to the Pi
  (`192.168.50.2:9091`) and persisted in `state/sensitivity.json`. If the
  dial is unavailable, run `scripts/set_sensitivity.py <value> --host
  192.168.50.2`. Start around 1.0 and adjust as the room fills; keep the
  baseline captured with the room empty.
- **Visual.** Confirm the meter tracks the audio and says "signals," not
  "people."

## Multi-hour run

Run for at least 2–3 hours with 3–5 people entering and leaving. The piece is
ongoing; there is no fixed start or end for visitors.

Observe and note:

- Do visitors notice the shadow? Do they experiment with turning a device
  off? Does the clean state feel like a reward?
- Do they understand what is sensed and what is not? Does the signage help?
- Does the sound hold up for people entering at different times?
- Does the visual help or distract? Is the rig stable?

Record:

- **Line-out audio only** (no room microphone, no visitor speech).
- `logs/session-*.jsonl` (snapshots, purity, sound controls).
- Incident notes with timestamps.
- Consented questionnaire/interview notes.

## Failure and recovery

| Symptom | Check | Action |
|---|---|---|
| No SSH / visual | private link, Pi power, `ping 192.168.50.2` | reconnect the link; `scripts/choir-link.sh status`; reboot if needed |
| ALFA not in monitor mode | `iw dev wlan1 info` | `sudo systemctl restart sniffer-monitor`; the 10 s `alfa-watch.timer` also restores it |
| `wifi_aps`/`wifi_busy` frozen or zero | `systemctl status presence-wifi-env` | restart the service; check `wlan1` monitor mode |
| `rf_warmth` frozen or zero | `systemctl status presence-feed`; Nooelec seated | reseat the Nooelec; the RF loop retries every interval |
| A serial board missing | `ls /dev/serial/by-id/`; `journalctl -u presence-feed` | reseat the board; the service restarts every 2 s |
| Visual says stale | feed/OSC stopped, or Pi overloaded | `systemctl restart presence-feed`; check `journalctl` |
| Max device stuck wet | OSC/network lost | the Max watchdog returns to dry within 3 s; restore the feed |
| Sensitivity dial does nothing | Pi link / UDP 9091 / control listener | verify `192.168.50.2:9091` is reachable and `presence-feed` is running; use `scripts/set_sensitivity.py` to test |
| Purity never reaches 1.0 | baseline wrong, or room not empty at capture | recapture with the sensors connected and the room empty |
| Disk filling | `df -h` | archive/remove old `logs/` and recordings; keep ≥ 1 GB free |

If the feed fails and cannot be recovered quickly, the piece falls back to the
dry source plus the status cue; do not leave a stuck wet layer running.

## Shutdown

1. Stop the recording (Ctrl-C in the recording terminal).
2. Stop the feed:

   ```bash
   sudo systemctl stop presence.target
   ```

3. Collect the session log and the recording:

   ```bash
   ls -lh ~/presence-bench/logs/session-*.jsonl
   ```

4. Note the shutdown time, any incidents, and the final baseline/purity
   values in the session notes.

## Files

- `docs/NETWORK.md` — private link, adapter/travel-router modes, troubleshooting.
- `docs/SIGNAGE.md` — the visitor-facing copy.
- `docs/ABLETON.md` — Max/Ableton session wiring and tuning (created with the Max build).
- `deploy/` — systemd units, ALFA watchdog, install script.
- `scripts/preflight.sh` — the checks above.
- `scripts/record-lineout.sh` — line-out recorder.
- `scripts/send_test_osc.py` — scripted OSC test signals for the Max device.
