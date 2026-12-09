# Max for Live integration

- `presence_osc.maxpat` — receiver/display for the 16 OSC addresses on UDP
  9090. It routes the original seven signals, `/purity`/`/interference`, and
  the seven derived sound controls.
- `voice.maxpat` — one `poly~` voice for the choir; build it first.
- `choir_layer.maxpat` — the source-agnostic audio effect (dry/wet, voices,
  shadow, watchdog). Save it as `choir_layer.amxd` in the Ableton User
  Library.
- Build guide: `docs/ABLETON.md`.
- Test sender: `scripts/send_test_osc.py` (no Pi required).

## OSC addresses

```
/density /churn /proximity /band_balance /rf_warmth /wifi_aps /wifi_busy
/purity /interference
/voice_count /voice_brightness /articulation /shadow /texture /color /dry_wet
```

The installation feed runs with `--no-threat`, so the dormant
`/surveillance_*` research lane is not sent. The Max patch does not route it.

## Wiring into Ableton

1. Build/save `choir_layer.amxd` from `choir_layer.maxpat`.
2. Put it on the source audio track as an audio effect.
3. Route the track to the master and the audio interface/speakers.
4. For the later CDJ/mixer version, use a return track with a send/return.

## Test

```bash
.venv/bin/python scripts/send_test_osc.py --scenario all --delay 3
```

Expected: clean → voices → shadow → clean; stopping the sender returns the
device to dry within 3 s. Then use the live feed when the Pi is reachable.
