# Max for Live integration

- `presence_osc.maxpat` — starter patch: listens for OSC on UDP 9090 and routes
  all sixteen addresses (`/density /churn /proximity /band_balance /rf_warmth
  /wifi_aps /wifi_busy /purity /interference /voice_count /voice_brightness
  /articulation /shadow /texture /color /dry_wet`). The seven derived sound
  values each feed a `prepend` + number display so you can see the room move.

## Wiring into Ableton

1. Drop `presence_osc.maxpat` into a Max for Live MIDI/audio effect slot (or open
   it in Max 8 and save as `.amxd`).
2. Max 8 includes the `OSC-route` object (from the CNMAT / JazzMutant extras —
   add via the Max Package Manager if missing); otherwise use `udpreceive` +
   `route` on the raw OSC form.
3. Map the signals like this (Phase 3 plan):
   - `/proximity`  → volume or filter cutoff sweep
   - `/churn`      → bitcrush depth / transient artifacts
   - `/density`    → delay feedback, granular glitch rate
   - `/rf_warmth`  → pitch drift
4. Use `live.object` / `live.remote` for parameter automation without baking to clips.
5. Exhibition lane (phase 3a): `/purity` (1 = pristine, 0 = saturated) and its
   inverse `/interference` drive the incentive mapping:
   - `/interference` → bitcrush depth + delay feedback + filter resonance
   - `/purity`       → macro morphing back to "clean" patches as visitors
     keep devices away (slow release: ~8s tau, rewards sustained silence)
   Copied from the daemon: `python -m presence.aggregator --simulator` prints
   purity in the snapshot log for calibration before the show.
6. Derived sound lane (phase 3b): `sound.py` turns presence into control values
   (never audio) for voice allocation:
   - `/voice_count`      → voice allocation / polyphony (0..8)
   - `/voice_brightness` → filter cutoff / harmonic tilt (0..1)
   - `/articulation`     → transient pulse on churn (0..1)
   - `/shadow`           → mute / mask amount (0..1)
   - `/texture`          → grain / delay character (0..1)
   - `/color`            → stereo placement (-1 wifi .. +1 ble)
   - `/dry_wet`          → reverb / wet blend (0..1)
   Exercise the patch by hand: `python scripts/send_test_osc.py --scenario arrive`
   (or `--scenario all`), then run the daemon against the same port to confirm
   the live values move the number boxes.

The python daemon must be running: `python -m presence.aggregator --simulator`.
