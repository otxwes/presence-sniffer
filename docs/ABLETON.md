# Ableton / Max for Live build — The Choir

The audio side is a Max for Live **audio effect** that sits on the chosen
source track. The sensor feed only supplies control values; the source can be
an Ableton loop, a pre-recorded mix, a live input, or later a CDJ/mixer.

## Files

- `maxforlive/voice.maxpat` — one `poly~` voice (two detuned oscillators,
  slow attack/release, fixed D minor pentatonic note per slot).
- `maxforlive/choir_layer.maxpat` — the audio effect (dry/wet, 8 voices,
  shadow, watchdog, dials, status, Sensitivity control).
- `maxforlive/choir_layer.amxd` — generated from `choir_layer.maxpat` and
  installed into the Ableton User Library (not committed; `.maxpat` files are
  the source of truth).
- `scripts/build_max_amxd.py` — wraps `choir_layer.maxpat` into the `.amxd`
  container; `--check` validates the container, `--install` installs the
  device and `voice.maxpat`.
- `scripts/send_test_osc.py` — scripted test signals; no Pi needed.
- `scripts/set_sensitivity.py` — send a live `/sensitivity` value to the
  aggregator control port (useful without the Max dial / on the bench).
- `maxforlive/presence_osc.maxpat` — older receiver/display reference for the
  16 OSC addresses. It uses the `OSC-route` external, which is not present in
  the bundled Max 9 resources; `choir_layer.maxpat` uses built-in
  `udpreceive 9090` → `route` instead and does not need `OSC-route`.

## Prerequisites

- Ableton Live Suite with Max for Live (bundled Max 9 works).
- No extra Max packages or externals; the plugin uses only bundled Max 9
  objects.
- The Python sender uses the repo venv: `.venv/bin/python`.

## 1. Build and install

```bash
.venv/bin/python scripts/build_max_amxd.py --check
.venv/bin/python scripts/build_max_amxd.py --install
```

`--install` copies `choir_layer.amxd` and `voice.maxpat` to
`~/Music/Ableton/User Library/Presets/Audio Effects/Max Audio Effect/choir/`
and copies `voice.maxpat` to `~/Documents/Max 9/Library/` so `poly~ voice 8`
resolves. To open the source patch directly in Max, open
`maxforlive/choir_layer.maxpat` (its sibling `voice.maxpat` resolves from the
same folder).

## 2. `voice.maxpat` — one voice

- `loadbang` → `thispoly~` → `select 1..8` selects the slot's fixed MIDI note
  `50 53 55 57 60 62 65 67` → `mtof` → `sig~`.
- `in~ 2` carries the pitch-drift signal (Hz) from the parent; it is added to
  both oscillator frequencies.
- Two `cycle~` oscillators: the second is detuned by +0.1 Hz.
- `in 1` receives gate messages `1`/`0`; `select 1 0` triggers `line~ 0` with
  `1 2500` (2.5 s attack) or `0 5000` (5 s release).
- Oscillator sum × envelope × `0.1` per-voice gain → `out~ 1`.

## 3. `choir_layer.maxpat` — the effect

### I/O and dry/wet

- `plugin~` (no argument = default stereo 2-channel input) → dry path (L/R).
- `plugin~` → stereo shadow path + mono voice bus (added to both channels).
- Dry gain `1 - dry_wet` and wet gain `dry_wet`, both smoothed over 50 ms
  with `line~`; sum dry + wet → × Master → `clip~ -0.9 0.9` → `plugout~`
  (no argument = default stereo 2-channel output).

### OSC input

`udpreceive 9090` → `route` with all 16 addresses:

```
/density /churn /proximity /band_balance /rf_warmth /wifi_aps /wifi_busy
/purity /interference
/voice_count /voice_brightness /articulation /shadow /texture /color /dry_wet
```

The installation feed runs with `--no-threat`, so `/surveillance_*` is not
sent and the patch never routes it.

### Voices

- `poly~ voice 8` with fixed MIDI notes `50 53 55 57 60 62 65 67` (D minor
  pentatonic).
- `/voice_count` (0–8) selects a message that sends `target N` + gate `1` for
  slots below the count and gate `0` for slots at/above it.
- `/voice_brightness` (0–1) → `onepole~` low-pass cutoff (~300–6000 Hz,
  smoothed with `line~`) on the voice bus.
- `/articulation` pulse → short filtered noise ping (`noise~` → `onepole~` →
  fast `line~` envelope) mixed into the voice bus.
- Raw `/rf_warmth` (0–1) → slow `cycle~ 0.06` LFO depth → `poly~` signal inlet
  2, adding pitch drift to all voices.

### Shadow (corrosion)

Stereo source → `overdrive~` → `comb~` (max delay 50 ms) → `onepole~` →
`tanh~` → shadow gain.

- `/shadow` (0–1) controls `overdrive~` drive (1–8) and the shadow's gain.
- `/texture` (0–1) controls comb delay (2–20 ms), feedback (0–0.7), and filter
  cutoff (6000→600 Hz), smoothed with `line~`.
- `/color` (−1..1) maps to a voice balance (0..1); shadow balance is the
  complement. Voice gain = Voice Level × voice balance; shadow gain =
  Shadow Level × `/shadow` × shadow balance.

### Watchdog / fail-safe

- Every `udpreceive` message resets `timer` (left inlet) and sets the gate
  to 1. `metro 500` polls `timer` (right inlet); `> 3000` → `select 1` sets
  the gate to 0 after 3 s of silence.
- The gate multiplies the latest `/dry_wet` (stored in `f 0` and re-emitted
  when the gate changes) so gate 0 forces dry output; when messages return,
  the gate returns to 1 and the incoming `/dry_wet` takes over.
- A `live.toggle` (`Feed`) shows status 1/0.

### Controls

- `live.dial` **Voice Level** (0..1, init 1.0), **Shadow Level** (0..1, init
  1.0), **Master** (0..1, init 0.9), and **Sensitivity** (0.25..4.0, init
  1.0), placed in the device presentation.
- **Sensitivity** → `prepend /sensitivity` → `udpsend 192.168.50.2 9091`
  (Pi control listener). `live.thisdevice` bangs the dial on load so the
  device sends its current value. On the bench, edit the `udpsend` host or use
  `scripts/set_sensitivity.py --host <pi>`.
- Sensitivity scales baseline-relative deltas in Python: at 1.0× the mapping
  is unchanged; at 2× five devices feel stronger (more voices/shadow); at
  0.25× they feel subtler. The aggregator persists the value in
  `state/sensitivity.json`. Startup flags: `--sensitivity FLOAT`,
  `--sensitivity-file PATH`, `--control-port 9091` (`0` disables the
  listener).

## 4. Ableton session

1. Create an audio track with the chosen source (loop, pre-recorded mix, or
   line input).
2. Put `choir_layer` on that track as an audio effect (browser: User Library
   → Presets → Audio Effects → Max Audio Effect → choir → `choir_layer`).
3. Route the track to the master and the audio interface/speakers.
4. For the later CDJ/mixer version, move the same device to a return track and
   use a send/return.

Save the session as `ableton/choir_session.als` (not committed if it contains
large media).

## 5. Test without the Pi

Start the sender:

```bash
.venv/bin/python scripts/send_test_osc.py --scenario all --delay 0.2 --hold 10
```

`--hold` keeps each phase active for at least that many seconds by resending
its messages (so the 3 s Max watchdog stays alive); use a larger value to
listen longer. Without `--hold`, each scenario is sent once.

Expected, in order:

1. **clean** — dry source, no voices/shadow.
2. **arrive** — voices join, slight shadow.
3. **shadow** — strong but musical corrosion.
4. **deactivate** — returns to clean.

Then stop the sender and wait 3 s: the output returns to dry and the status
indicator shows 0 (lost). Confirm no clipping at the loudest shadow.

To test Sensitivity without the Pi:

```bash
.venv/bin/python -m presence.aggregator --simulator --control-port 9091
.venv/bin/python scripts/set_sensitivity.py 2.0
```

Expected: the aggregator logs `[sensitivity] 2.00` and writes
`state/sensitivity.json`; the next snapshots map more strongly.

## 6. Test with the live feed

When the Pi is reachable at `192.168.50.2` (or the bench Wi-Fi address), the
feed sends OSC to the Mac on UDP 9090, and the Sensitivity dial sends
`/sensitivity` back to the Pi on UDP 9091. Open the device and confirm the
values move. If the Mac firewall prompts, allow incoming UDP 9090 for
Max/Ableton; the Pi must allow incoming UDP 9091 for the aggregator. If the
Mac is in stealth mode, the preflight ping may fail even though OSC works.

## Troubleshooting

| Symptom | Check |
|---|---|
| No sound at clean | `plugin~`/`plugout~` routing; dry gain; source track level; Master dial |
| No voices | `/voice_count` reaching the patch; `poly~ voice 8` finding `voice.maxpat`; Voice Level dial |
| Shadow too harsh | lower `Shadow Level`; raise `/texture` filter cutoff; lower overdrive range |
| Wet layer stuck | watchdog timer/gate; the feed/OSC stopped; dry fallback within 3 s |
| No OSC | `udpreceive 9090`; `route` address list; Mac firewall UDP 9090 |
| Sensitivity dial does nothing | Pi reachable at `192.168.50.2`; `udpsend 192.168.50.2 9091`; aggregator `--control-port 9091`; firewall UDP 9091 |
| Sensitivity resets on feed restart | `state/sensitivity.json` present/writable; check `--sensitivity-file` |
| Clipping | `clip~ -0.9 0.9`; per-voice gain; Master dial |
