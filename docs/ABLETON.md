# Ableton / Max for Live build — The Choir

The audio side is a Max for Live **audio effect** that sits on the chosen
source track. The sensor feed only supplies control values; the source can be
an Ableton loop, a pre-recorded mix, a live input, or later a CDJ/mixer.

## Files

- `maxforlive/presence_osc.maxpat` — receiver/display for the 16 OSC addresses.
- `maxforlive/voice.maxpat` — one `poly~` voice (build this first).
- `maxforlive/choir_layer.maxpat` — the audio effect (dry/wet, voices, shadow,
  watchdog); save it as `choir_layer.amxd` in the Ableton User Library.
- `scripts/send_test_osc.py` — scripted test signals; no Pi needed.

## Prerequisites

- Ableton Live Suite with Max for Live.
- Max 8 (the Max for Live editor).
- The `OSC-route` object is part of the Max 8 extras; if it is missing, install
  the CNMAT/JazzMutant package, or use `udpreceive` + `route` on the raw OSC
  form.
- The Python sender uses the repo venv: `.venv/bin/python`.

## 1. `voice.maxpat` — one voice

Build a small voice patch:

- `inlet` (note number) → `mtof` → `cycle~` (plus a second `cycle~` detuned by
  about +0.1 Hz).
- `thispoly~` → `line~ 0 2500` (slow attack) and a long release; multiply the
  oscillator(s) by the envelope with `*~`.
- Sum to `outlet~`.
- Per-voice gain around `0.08–0.12` so eight voices do not clip.

Save it as `maxforlive/voice.maxpat`.

## 2. `choir_layer.maxpat` — the effect

### I/O and dry/wet

- `plugin~ 2` → dry path.
- `plugin~ 2` → wet path.
- Sum dry and wet, then `clip~ -0.9 0.9` → `plugout~ 2`.
- Dry gain `1 - dry_wet`; wet gain `dry_wet`; smooth both with `line~ 50`.

### Voices

- `poly~ voice 8` with fixed MIDI notes
  `50 53 55 57 60 62 65 67` (D minor pentatonic).
- `/voice_count` (0–8) sends note-ons for slots below the count and note-offs
  for slots above it. If the installed `poly~` lacks `noteoff`, use
  `thispoly~`-driven amplitude gating instead; the audible result is the same.
- `/voice_brightness` (0–1) → a low-pass filter on the voice bus
  (`onepole~` or `biquad~`).
- `/articulation` (a pulse) → a short bright accent: a filtered noise ping or
  a fast envelope on the top voice.
- Raw `/rf_warmth` (0–1) → a very slow pitch-drift LFO on the voice
  oscillators.

### Shadow (corrosion)

Wet bus → `overdrive~` → `comb~` (short delay, feedback) → `onepole~` →
`tanh~`/`clip~`.

- `/shadow` (0–1) controls drive and the shadow's wet gain.
- `/texture` (0–1) controls comb time/feedback and filter cutoff.
- `/color` (-1..1) biases the voice-vs-shadow balance: BLE-positive = voices,
  WiFi-negative = shadow.

### Watchdog / fail-safe

- `udpreceive 9090` → `OSC-route` for the sound addresses.
- A `metro 500` resets a `timer` on every OSC message. If no message arrives
  for 3 s, force `dry_wet` to 0 and show status 0; when messages return,
  restore status 1 and let the incoming `dry_wet` take over.
- The watchdog gate must multiply the incoming value, not replace it
  permanently.
- Expose `live.dial` controls for `Voice Level`, `Shadow Level`, and `Master`
  so the artist can tune without editing the patch.

### OSC addresses

The receiver should handle:

```
/density /churn /proximity /band_balance /rf_warmth /wifi_aps /wifi_busy
/purity /interference
/voice_count /voice_brightness /articulation /shadow /texture /color /dry_wet
```

The installation feed runs with `--no-threat`, so the dormant
`/surveillance_*` research lane is not sent. The Max patch never routes it.

## 3. Ableton session

1. Create an audio track with the chosen source (loop, pre-recorded mix, or
   line input).
2. Put `choir_layer` on that track as an audio effect.
3. Route the track to the master and the audio interface/speakers.
4. For the later CDJ/mixer version, move the same device to a return track and
   use a send/return.

Save the session as `ableton/choir_session.als` (not committed if it contains
large media).

## 4. Test without the Pi

Start the sender:

```bash
.venv/bin/python scripts/send_test_osc.py --scenario all --delay 3
```

Expected, in order:

1. **clean** — dry source, no voices/shadow.
2. **arrive** — voices join, slight shadow.
3. **shadow** — strong but musical corrosion.
4. **deactivate** — returns to clean.

Then stop the sender and wait 3 s: the output returns to dry and the status
indicator shows lost. Confirm no clipping at the loudest shadow.

## 5. Test with the live feed

When the Pi is reachable at `192.168.50.2` (or the bench Wi-Fi address), the
feed sends OSC to the Mac. Open the patch and confirm the number boxes move.
If the Mac firewall prompts, allow incoming UDP 9090 for Max/Ableton. If the
Mac is in stealth mode, the preflight ping may fail even though OSC works.

## 6. Save and install

- Save `choir_layer.maxpat` as a Max for Live **Audio Effect**
  (`choir_layer.amxd`) into the Ableton User Library.
- Keep the source `.maxpat` files in `maxforlive/` so the build is
  reproducible.
- Open `maxforlive/presence_osc.maxpat` once to confirm the 16-address route
  and the number boxes; it is the receiver reference.

## Troubleshooting

| Symptom | Check |
|---|---|
| No sound at clean | `plugin~`/`plugout~` routing; dry gain; source track level |
| No voices | `/voice_count` reaching the patch; `poly~` note-ons; voice gain |
| Shadow too harsh | lower `Shadow Level`/overdrive; raise the filter cutoff |
| Wet layer stuck | watchdog timer/gate; the feed/OSC stopped; dry fallback |
| No OSC | `udpreceive 9090`; `OSC-route` address list; Mac firewall UDP 9090 |
| Clipping | `clip~ -0.9 0.9`; per-voice gain; master dial |
