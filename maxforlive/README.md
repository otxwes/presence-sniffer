# Max for Live integration

- `voice.maxpat` — one `poly~` voice for the choir: fixed D minor pentatonic
  note per slot, two detuned `cycle~` oscillators, 2.5 s attack / 5 s release,
  0.1 per-voice gain, pitch-drift input.
- `choir_layer.maxpat` — the source-agnostic Max for Live audio effect
  (dry/wet, 8 voices, shadow chain, watchdog dry fallback, Voice/Shadow/Master
  dials, Sensitivity dial, status toggle). Uses built-in `udpreceive 9090` →
  `route` (all 16 addresses), no `OSC-route` external.
- `choir_layer.amxd` — generated from `choir_layer.maxpat` and installed into
  the Ableton User Library by `scripts/build_max_amxd.py --install` (not
  committed).
- `presence_osc.maxpat` — older receiver/display reference for the 16 OSC
  addresses; requires the `OSC-route` external, which is not bundled with
  Max 9, so it is not used by the installation device.
- Build guide: `docs/ABLETON.md`.
- Test sender: `scripts/send_test_osc.py` (no Pi required).
- Sensitivity helper: `scripts/set_sensitivity.py` (sends `/sensitivity` to
  the aggregator control port, default UDP 9091).

## OSC addresses

```
/density /churn /proximity /band_balance /rf_warmth /wifi_aps /wifi_busy
/purity /interference
/voice_count /voice_brightness /articulation /shadow /texture /color /dry_wet
```

The installation feed runs with `--no-threat`, so the dormant
`/surveillance_*` research lane is not sent. The Max patch does not route it.

## Build / install / wire

1. `.venv/bin/python scripts/build_max_amxd.py --check`
2. `.venv/bin/python scripts/build_max_amxd.py --install`
3. In Ableton: User Library → Presets → Audio Effects → Max Audio Effect →
   choir → `choir_layer`.
4. Put it on the source audio track as an audio effect.
5. Route the track to the master and the audio interface/speakers.
6. For the later CDJ/mixer version, use a return track with a send/return.

## Sensitivity

The **Sensitivity** dial (0.25–4.0, default 1.0) sends OSC `/sensitivity` to
the Pi aggregator at `192.168.50.2:9091`. The aggregator scales the
baseline-relative purity/sound mapping live and persists the value in
`state/sensitivity.json`. On the bench, edit the `udpsend` host in the patch
or use `scripts/set_sensitivity.py --host <pi>`.

## Test

```bash
.venv/bin/python scripts/send_test_osc.py --scenario all --delay 0.2 --hold 10
```

`--hold` keeps each phase active for at least that many seconds by resending
its messages (so the 3 s Max watchdog stays alive). Expected: clean → voices →
shadow → clean; stopping the sender returns the device to dry within 3 s.
Then use the live feed when the Pi is reachable.
