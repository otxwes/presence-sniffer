# The Choir — Max for Live choir layer plugin + live sensitivity (Task 9) — design

**Date:** 2026-12-17
**Status:** approved 2026-12-17
**Project:** presence-sniffer
**Parent spec:** `docs/superpowers/specs/2026-11-08-surveillance-installation-design.md`
**Parent plan:** `docs/superpowers/plans/2026-12-07-installation-implementation.md` (Task 9)
**Build guide:** `docs/ABLETON.md`

## Intent and why

The Choir installation needs its audio layer: a Max for Live audio effect that
sits on the chosen source track and turns the installation's OSC control feed
into a choir of voices (augment) and a corrosion shadow (corrode). When the
feed stops, the effect must fall back to the dry source. It also needs a live
**Sensitivity** control: the same number of devices should be able to feel
strong in a small gathering and subtle in a larger one, adjusted on screen in
Ableton during the installation. Everything else in the installation (sensing,
baseline/delta purity, sound mapping, OSC, visual, logging, network, systemd,
runbook) is already built; this extends the remaining offline Task 9.

## Goals

- `maxforlive/voice.maxpat` — one `poly~` voice: two detuned `cycle~`
  oscillators, slow attack/release envelope, per-voice gain ~0.1, `out~ 1`.
- `maxforlive/choir_layer.maxpat` — source-agnostic stereo Max for Live audio
  effect (`plugin~`/`plugout~`, default stereo) with dry/wet crossfade, 8 fixed D minor
  pentatonic voices, brightness low-pass, articulation accent, RF pitch drift,
  shadow chain (drive → comb → filter → soft clip), color balance, OSC
  watchdog/dry fallback, artist dials (Voice Level, Shadow Level, Master,
  Sensitivity), and a status indicator.
- **Live sensitivity:** a Sensitivity parameter in the Python mapping
  (`PurityCalculator` + `SoundMapper`) that scales baseline-relative deltas,
  adjustable at runtime via an OSC control input from the Max dial. Range
  0.25×–4×, default 1.0× (current behavior), persisted across feed restarts.
- `maxforlive/choir_layer.amxd` generated from `choir_layer.maxpat` and
  installed into the Ableton User Library, with `voice.maxpat` resolvable by
  `poly~`.
- Structural tests (`tests/test_maxplugin.py`), sensitivity tests, and the
  existing suite stay green.
- Verified with `scripts/send_test_osc.py`, the live control path, and the
  live feed; listening acceptance in Ableton by the user.

## Non-goals

- No changes to sensing, the existing 16-address feed protocol, baseline
  capture, or `presence_osc.maxpat` (reference receiver).
- No physical knob/MIDI controller yet; the on-screen dial is the first step
  and its parameter is MIDI-mappable later.
- No automatic crowd-size normalization (auto-AGC); the operator sets
  sensitivity deliberately.
- No new Max packages or third-party externals; use objects bundled with Max 9.
- No CDJ/mixer/return-track wiring and no committed Ableton session media.

## Anti-goals

- Wet layer stuck on when the feed stops; harsh/unmusical shadow; clipping;
  silent failure; patch that depends on absolute paths in the repo.

## Constraints

- Ableton Live 12 Suite is installed and bundles Max 9.1.5. The `OSC-route`
  external referenced by the older reference patch is **not** present in the
  bundled Max 9 resources. Max's built-in `udpreceive 9090` already decodes
  OSC into native Max messages (selector `/address` + arguments), so the
  plugin uses `udpreceive 9090` → `route` directly.
- The feed emits the 16 addresses from `osc_bridge.py`; the installation runs
  with `--no-threat`, so `/surveillance_*` is not sent.
- Sound controls from `SoundMapper`: `/voice_count` 0–8, `/voice_brightness`
  0–1, `/articulation` pulse, `/shadow` 0–1, `/texture` 0–1, `/color` −1..1,
  `/dry_wet` 0–1; raw `/rf_warmth`, `/wifi_aps`, `/wifi_busy`.
- Repo source of truth is hand-authored `.maxpat` JSON (same approach as
  `presence_osc.maxpat`), guarded by structural tests.
- The private installation LAN is Mac `192.168.50.1` (OSC receiver on UDP
  9090) and Pi `192.168.50.2` (control listener on UDP 9091); Max sends the
  Sensitivity dial back to the Pi at `192.168.50.2:9091`.
- `python-osc` (already a dependency) provides the asyncio UDP server for the
  control listener; no new dependency.

## Approaches considered

- **A (chosen): hand-author `.maxpat` JSON in the repo, generate `.amxd`, and
  install it.** Reproducible, diffable, structurally testable, and matches the
  existing patch workflow. The generated `.amxd` uses the plain `ampf` audio
  effect container (same format as Ableton's shipped "Max Audio Effect"
  template).
- **B: build manually in the Max editor and save `.amxd`.** Uses the editor's
  own validation but is slow, not reproducible, and leaves no testable source
  in the repo.
- **C: inline eight voices without `poly~`/`voice.maxpat`.** Simplifies
  packaging but diverges from the approved plan/build guide and loses the
  voice abstraction; rejected.

### Live sensitivity control (chosen approach)

- **Chosen: on-screen Sensitivity dial in `choir_layer` → OSC control message
  to the Pi aggregator → Python mapping scales.** Keeps mapping testable in
  Python, needs no extra hardware, and the dial is visible/live in Ableton.
- **Rejected for now:** physical knob/MIDI controller (later step on the same
  parameter); setup-time-only setting (not live); automatic crowd
  normalization (would partially undo the deactivation reward when devices
  leave).

## Design

### Files

- `maxforlive/voice.maxpat` — the voice abstraction.
- `maxforlive/choir_layer.maxpat` — the effect.
- `src/presence/sensitivity.py` — constants (`MIN_SENSITIVITY = 0.25`,
  `MAX_SENSITIVITY = 4.0`, `DEFAULT_SENSITIVITY = 1.0`), clamp/parse helpers,
  and persistence load/save for `state/sensitivity.json`.
- `src/presence/control.py` — asyncio OSC control listener for
  `/sensitivity <float>` on UDP 9091.
- `scripts/build_max_amxd.py` — wraps `choir_layer.maxpat` into
  `choir_layer.amxd` (plain `ampf` container, audio-effect type `aaaa`,
  `meta` 0, `ptch` JSON) and installs `choir_layer.amxd` plus `voice.maxpat`
  into the User Library and `~/Documents/Max 9/Library/` so `poly~ voice`
  resolves. The binary `.amxd` is an installed artifact, not committed.
- `scripts/set_sensitivity.py` — small CLI/bench helper sending
  `/sensitivity` to the control port.
- `tests/test_maxplugin.py`, `tests/test_sensitivity.py` — structural and
  behavior tests.
- `docs/ABLETON.md`, `maxforlive/README.md`, `docs/RUNBOOK.md` — update to
  the built files, install/verify steps, and sensitivity calibration notes.

### Live sensitivity control

- **Parameter:** `sensitivity` in `[0.25, 4.0]`, default `1.0` (current
  behavior). Values outside the range are clamped.
- **Mapping effect:** multiply every positive baseline-relative delta by
  sensitivity before the existing saturation/normalization:
  - `PurityCalculator`: density delta, churn delta, proximity delta are each
    scaled before their existing saturate constants (`8`, `2`, `0.5`); the
    55/30/15 weights and 0.4 s/8 s envelope stay unchanged.
  - `SoundMapper`: effective density delta drives `voice_count`
    (`0 if effective < 1 else min(8, ceil(effective / 2))`); effective
    proximity delta drives brightness; effective churn delta gates the
    articulation pulse. `shadow = 1 - purity` and `dry_wet = shadow` follow
    automatically; `texture` and `color` are environment/band signals and are
    not scaled.
- **Live update:** `PurityCalculator.set_sensitivity(v)` and
  `SoundMapper.set_sensitivity(v)` update the value without resetting the
  baseline or smoothing; the next snapshot/purity tick picks it up.
- **Aggregator:** new args `--sensitivity FLOAT` (initial override; default
  load from file), `--sensitivity-file PATH` (default
  `state/sensitivity.json`), and `--control-port INT` (default `9091`, `0`
  disables). The control listener binds `0.0.0.0:9091`, accepts OSC
  `/sensitivity <float>`, clamps/applies to both calculators, persists the
  value to the sensitivity file, and logs the change to stderr. The
  systemd unit needs no new args; `WorkingDirectory` already has `state/`.
- **Max:** a `live.dial` "Sensitivity" (0.25–4.0, initial 1.0) in
  `choir_layer` → `prepend /sensitivity` → `udpsend 192.168.50.2 9091`. A
  `live.thisdevice` bang → dial bang sends the current value on device load
  so the dial is authoritative for the session; moving the dial sends
  immediately. Bench override: edit the `udpsend` host or use
  `scripts/set_sensitivity.py`.
- **Persistence:** live updates write `state/sensitivity.json`; startup
  prefers `--sensitivity` if explicitly given, else the file, else 1.0.
  Invalid/missing files fall back to the default with a warning.

### `voice.maxpat`

- `in 1` receives gate messages `1`/`0` from the parent; `select` triggers
  `line~`: target `1` in 2500 ms (attack), target `0` in 5000 ms (release).
- `loadbang` → `thispoly~` → `select 1..8` → message boxes with fixed MIDI
  notes `50 53 55 57 60 62 65 67` → `mtof` → `sig~` → `+~` drift input →
  first `cycle~`; second `cycle~` is detuned +0.1 Hz.
- `in~ 2` carries the pitch-drift signal (Hz) from the parent and is added to
  both oscillator frequencies.
- Both oscillators sum → `*~` envelope → `*~ 0.1` per-voice gain → `out~ 1`.
- No note allocation: the parent addresses voices explicitly with `target N`
  and gate messages, so voice slot N always maps to its fixed note.

### `choir_layer.maxpat`

- **OSC:** `udpreceive 9090` → `route /density /churn /proximity /band_balance
  /rf_warmth /wifi_aps /wifi_busy /purity /interference /voice_count
  /voice_brightness /articulation /shadow /texture /color /dry_wet` (all 16
  addresses). The same `udpreceive` outlet also feeds the watchdog reset.
- **Voices:** `poly~ voice 8`. `/voice_count` → `select 0..8` → message boxes
  that send `target 1, 1/0, target 2, 1/0, … target 8, 1/0` (slots below the
  count on, slots at/above the count off). Voice bus (mono) → `onepole~`
  low-pass with cutoff mapped from `/voice_brightness` (0..1 → ~300–6000 Hz,
  smoothed with `line~`) → articulation accent added.
- **Articulation:** a pulse on `/articulation` triggers a short filtered noise
  ping (`noise~` → `onepole~` → fast `line~` envelope) into the voice bus.
- **Pitch drift:** `/rf_warmth` → scale to depth (0..1.5 Hz) → `*~` with a very
  slow `cycle~ 0.06` LFO → `poly~` signal inlet 2.
- **Shadow (stereo):** source from `plugin~` → per-channel `overdrive~`
  (drive mapped from `/shadow`, 1..8) → `comb~` (max delay 50 ms; delay and
  feedback mapped from `/texture`) → `onepole~` (cutoff mapped from
  `/texture`, ~6000→600 Hz) → `tanh~`. Shadow gain = `/shadow` × Shadow Level
  × shadow balance.
- **Color balance:** `/color` −1..1 → scale to 0..1 voice balance; shadow
  balance is its complement. Voice gain = Voice Level × voice balance; shadow
  gain = Shadow Level × `/shadow` × shadow balance.
- **Dry/wet:** gated `dry_wet` → `line~ 50` wet gain and `1 − gated` →
  `line~ 50` dry gain; output = dry × dry gain + (shadow + voices) × wet gain;
  then × Master, `clip~ -0.9 0.9`, `plugout~`.
- **Watchdog:** `timer` left inlet reset on every `udpreceive` message; a
  `metro 500` bangs the right inlet and `> 3000` detects loss. Loss sets the
  gate to 0; any incoming message sets it back to 1. The gate multiplies the
  incoming `/dry_wet` (re-emitting the latest value on gate changes) so gate 0
  forces dry output and gate 1 lets `/dry_wet` take over again. A
  `live.toggle` shows status 1/0.
- **Controls:** `live.dial` for Voice Level (0..1, init 1.0), Shadow Level
  (0..1, init 1.0), Master (0..1, init 0.9), and Sensitivity (0.25–4.0,
  init 1.0), placed in presentation. Sensitivity sends `/sensitivity` to
  `192.168.50.2:9091` via `udpsend`; the other three stay local audio gains.
- **Raw environment addresses:** `/rf_warmth` drives pitch drift;
  `/wifi_aps`/`/wifi_busy` are routed and received but not double-mapped into
  the shadow because `/texture` already folds them in (design call, matching
  "Max is a dumb audio engine; Python owns the mapping").

### Verification

- `pytest tests/test_maxplugin.py` — JSON validity, unique ids, valid
  patchlines/outlets/inlets, required objects, 16 route addresses, 8 voice
  notes, dials/status, Sensitivity dial + `/sensitivity` prepend + `udpsend`,
  `voice.maxpat` structure, and builder round-trip.
- `pytest tests/test_sensitivity.py` — default 1.0 matches existing mapping;
  2× makes 5 devices stronger (more voices/brightness/articulation/purity
  interference) and 0.25× subtler; clamping; live `set_sensitivity`; file
  persistence and invalid-file fallback; control handler applies to both
  calculators and persists; an ephemeral-port UDP integration test for the
  `/sensitivity` control path.
- `scripts/build_max_amxd.py --check` (or test) verifies the generated
  container.
- Open `choir_layer.maxpat` in Max / load `choir_layer.amxd` in Ableton and
  confirm no object errors.
- Run `.venv/bin/python scripts/send_test_osc.py --scenario all --delay 0.2 --hold 10`:
  clean → voices join → strong musical shadow → clean; stop the sender and
  wait 3 s → dry fallback and status 0; confirm no clipping. Check an
  articulation pulse with a one-off OSC send. Send `/sensitivity 2.0` and
  `/sensitivity 0.25` via `scripts/set_sensitivity.py` (or the dial) and
  confirm the mapped voice count/shadow scale changes live and persists.
- Live feed from the Pi (or local simulator) reaches UDP 9090 and the patch
  follows.
- Listening acceptance in Ableton by the user.

### What is left to the builder

- Tune the exact shadow timbre values (drive range, comb delay/feedback,
  filter cutoff) by ear in Ableton.
- Confirm Ableton loads the generated `.amxd` and resolves `voice.maxpat`;
  if `poly~` cannot find it, fall back to saving the device from Max (which
  embeds dependencies) and document that step.
- Confirm the Sensitivity dial reaches the Pi at `192.168.50.2:9091` on the
  private LAN (and document the bench override).
- The listening check on the user's machine.
