# The Choir Installation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn the existing presence-sniffer feed into the first ongoing Choir installation: baseline-relative presence drives a source-agnostic distortion/modulation layer, with a room-scale sensor gate, a v1 visibility meter, session logging, auto-start/recovery, and a multi-hour 3–5 person evaluation.

**Architecture:** Python owns sensing, baseline/delta purity, room-scale gating, sound mapping, OSC, visual state, and logging. Max/Ableton owns the audio: a Max for Live audio effect receives seven derived control values and applies voices + corrosion to whatever source is on the track. A stdlib HTTP server on the aggregator serves the v1 meter; systemd on the Pi runs the feed and the root ALFA capture, with an ALFA watchdog and a Max-side OSC watchdog for fail-safe dry audio.

**Tech Stack:** Python 3.11+, asyncio, pytest, python-osc (already installed), stdlib `http.server`, Max 8 / Max for Live, Ableton Live Suite, Raspberry Pi 5 + systemd.

**Spec:** `docs/superpowers/specs/2026-11-08-surveillance-installation-design.md`

## Plan defaults (open design choices resolved for this plan)

These are defaults, not new design decisions. Override any of them before execution if you prefer.

- **First source:** a user-supplied track/loop in Ableton (any 2–3 minute loop works for the bench); no audio files are committed to the repo.
- **Sound world:** warm choral drone, D minor pentatonic, 8 voices, long reverb; the shadow is saturation + short comb/delay + darkening, musical rather than harsh.
- **Signage:** direct/plain, not poetic (copy in Task 12).
- **Visual v1:** simple purity meter + anonymous aggregate dot field + environment bands; full constellation later.
- **Control:** Choir only for the first run; Purity Room remains the fallback, not a simultaneous second room.
- **Installation network:** a private `192.168.50.0/24` LAN (Mac `.1`, Pi `.2`); direct Ethernet via a USB-C adapter or USB-C-to-RJ45 cable is the default (Pi and Mac sit together), and a dedicated travel router is the fallback if they must be separated. No gallery router or gallery Wi-Fi dependency.
- **CDJ/mixer:** deferred; the derived-control OSC layer is the integration point for the later send/return version.

## Global Constraints

- Python >= 3.11; runtime dependencies stay at the current set (`python-osc` included); new code uses the stdlib where possible.
- Passive/receive-only. Raw MACs stay at the sensor boundary; only hashed IDs move downstream. No content, cameras, cloud, or identification.
- The `surveillance_*` / police-proxy lane is not used in the installation.
- Aggregate/local only. The visual says "signals," never "people"; no per-person feedback is promised.
- **Clean = baseline, not zero.** Purity is baseline-relative: the room at baseline is clean; the audience's additions are the delta.
- **Environment = character, presence = amount.** `purity`/`interference` gates the shadow level; `rf_warmth`/`wifi_aps`/`wifi_busy` color its timbre.
- Purity envelope: fast attack 0.4 s, slow release 8 s. The code is the source of truth.
- Room-scale presence: an RSSI floor excludes far-away devices; building APs/RF are background weather, not audience presence.
- **No gallery router dependency.** The installation link is a private `192.168.50.0/24` LAN (Mac `.1`, Pi `.2`), via a direct Ethernet cable (default) or a dedicated travel router (if the Pi and Mac must be separated); SSH, visual, and OSC all use the private link. Use IPs, not `sniffer.local`, at the gallery. The Mac has no built-in Ethernet, so the direct link requires a USB-C Gigabit Ethernet adapter or USB-C-to-RJ45 cable; the Mac's Wi-Fi stays free for internet.
- The piece is ongoing/always-on; no fixed duration. The first test is a multi-hour run with 3–5 people observing inside it.
- No floor simulator. Sensor failure falls back to the dry source plus a status cue.
- Evaluation audio is a line-out/board recording only; no room microphone, no visitor speech.
- Every code task ends with the full suite green and a commit. Manual Max/Ableton and bench tasks end with their named acceptance check. Bench evidence goes into `BENCH.md`; phase status goes into `PLAN.md`.

## Review Focus

The spec implies these conditions but no single test below covers all of them; each line is pinned to the task that owns it.

1. **High ambient baseline.** A room already at density 33–35 must read as clean (purity ≈ 1.0) at baseline, while one new nearby phone still moves purity. Pinned in Tasks 2 and 4.
2. **Edge-of-room devices.** A device below the RSSI floor must not count as presence; a device inside the room must. Pinned in Task 3, calibrated in Task 13.
3. **Sensor dropout.** If the ALFA, Nooelec, or a serial board disappears mid-run, the feed must not freeze at a loud shadow or show stale data as live. Pinned in Task 3 (stale decay) and Task 11 (hotplug/recovery).
4. **OSC loss.** If the aggregator or network stops, the wet layer must not stay stuck; the audio must return to dry within a few seconds. Pinned in Task 9 (Max watchdog) and Task 11 (kill test).
5. **Non-author recovery.** A non-author must be able to tell whether the rig is healthy and recover it: private link down, ALFA not in monitor mode, missing baseline, port conflict, stale visual. Pinned in Task 10 (link), Task 11 (preflight), and Task 12 (runbook).

---

## File Structure

**New Python modules**

- `src/presence/baseline.py` — `PurityBaseline`, `BaselineAccumulator`, load/save, `capture_baseline()`. Owns the clean-room snapshot and its persistence.
- `src/presence/sound.py` — `SoundState`, `SoundMapper`. Owns the spec's signal→sound decisions (voice count, brightness, articulation, shadow, texture, color, dry/wet) so Max stays a dumb audio engine and the mapping is testable.
- `src/presence/visual.py` — `VisualState`, `VisualServer`, v1 HTML. Serves `/` and `/state.json` from the aggregator process.
- `src/presence/session_log.py` — `SessionLogger`. JSONL session evidence for the multi-hour run.
- `src/presence/osc_test.py` — scripted OSC scenarios used to verify Max without sensors.

**Modified Python**

- `src/presence/purity.py` — baseline-relative delta terms.
- `src/presence/aggregator.py` — RSSI gate, stale environment decay, baseline capture/load, sound mapper, visual server, session logger, new CLI flags.
- `src/presence/bus.py` — `unsubscribe()` so baseline capture can detach cleanly.
- `src/presence/osc_bridge.py` — `/voice_count`, `/voice_brightness`, `/articulation`, `/shadow`, `/texture`, `/color`, `/dry_wet`.
- `tests/test_core.py`, `tests/test_environment.py` — existing suites extended.
- New tests: `tests/test_baseline.py`, `tests/test_aggregator.py`, `tests/test_sound.py`, `tests/test_visual.py`, `tests/test_session_log.py`, `tests/test_osc_test.py`.

**Max / Ableton**

- `maxforlive/presence_osc.maxpat` — route and display the full address set.
- `maxforlive/voice.maxpat` — one voice abstraction for `poly~`.
- `maxforlive/choir_layer.maxpat` — the source-agnostic audio effect (dry/wet, voices, shadow, watchdog); saved as `.amxd` in Ableton.
- `maxforlive/README.md`, `docs/ABLETON.md` — wiring and tuning.

**Deployment / operations**

- `deploy/systemd/presence-feed.service`, `presence-wifi-env.service`, `presence.target`.
- `deploy/systemd/alfa-watch.service`, `alfa-watch.timer`, `deploy/bin/alfa-watch.sh`.
- `deploy/presence.env.example`, `deploy/install.sh`.
- `scripts/choir-link.sh`, `scripts/preflight.sh`, `scripts/record-lineout.sh`, `scripts/send_test_osc.py`.
- `docs/NETWORK.md`, `docs/RUNBOOK.md`, `docs/SIGNAGE.md`.

---

### Task 1: Baseline model and persistence

**Files:**
- Create: `src/presence/baseline.py`
- Test: `tests/test_baseline.py`

**Interfaces:**
- Consumes: `PresenceSnapshot` from `presence.events`.
- Produces:
  - `@dataclass(frozen=True, slots=True) class PurityBaseline` with `density: float`, `churn: float`, `proximity: float`, `captured_at: float`, `sample_count: int`; `to_dict() -> dict`; `classmethod from_dict(data: dict) -> PurityBaseline`.
  - `class BaselineAccumulator` with `add(snap: PresenceSnapshot) -> None` and `result() -> PurityBaseline` (median of samples; empty samples return all-zero values with `sample_count=0`).
  - `save_baseline(baseline: PurityBaseline, path: str | Path) -> None`.
  - `load_baseline(path: str | Path) -> PurityBaseline | None` (missing/invalid returns `None`).
  - `DEFAULT_BASELINE_PATH = Path("state/baseline.json")`.

- [ ] **Step 1: Write the failing tests**

```python
def test_baseline_accumulator_uses_median():
    acc = BaselineAccumulator()
    for density, churn, proximity in [(30, 0.1, 0.2), (34, 0.2, 0.3), (40, 0.3, 0.4)]:
        acc.add(PresenceSnapshot(density=density, churn=churn, proximity=proximity))
    b = acc.result()
    assert (b.density, b.churn, b.proximity) == (34, 0.2, 0.3)
    assert b.sample_count == 3


def test_baseline_roundtrip(tmp_path):
    b = PurityBaseline(density=35, churn=0.2, proximity=0.19,
                       captured_at=123.0, sample_count=20)
    path = tmp_path / "baseline.json"
    save_baseline(b, path)
    assert load_baseline(path) == b


def test_load_baseline_missing_or_invalid_returns_none(tmp_path):
    assert load_baseline(tmp_path / "missing.json") is None
    bad = tmp_path / "bad.json"
    bad.write_text('{"density": "many"}')
    assert load_baseline(bad) is None
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `pytest tests/test_baseline.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'presence.baseline'`.

- [ ] **Step 3: Implement `baseline.py`**

Use `statistics.median` over the collected `density`, `churn`, and `proximity` values. `save_baseline` creates parent directories and writes JSON with `json.dumps(baseline.to_dict(), indent=2)`. `load_baseline` catches `OSError`, `ValueError`, `TypeError`, and `json.JSONDecodeError`, returning `None`; `from_dict` rejects booleans, non-numeric values, and negative values.

- [ ] **Step 4: Run the tests to verify they pass**

Run: `pytest tests/test_baseline.py -v`
Expected: PASS (3 tests).

- [ ] **Step 5: Commit**

```bash
git add src/presence/baseline.py tests/test_baseline.py
git commit -m "feat: baseline model and persistence for purity"
```

---

### Task 2: Baseline-relative purity

**Files:**
- Modify: `src/presence/purity.py`
- Test: `tests/test_core.py`

**Interfaces:**
- Consumes: `PurityBaseline` from Task 1.
- Produces:
  - `PurityCalculator(clock=time.time, baseline: PurityBaseline | None = None)`.
  - `PurityCalculator.set_baseline(baseline: PurityBaseline) -> None` (resets smoothing).
  - Constants `DENSITY_DELTA_SATURATE = 8.0`, `CHURN_DELTA_SATURATE = 2.0`, `PROXIMITY_DELTA_SATURATE = 0.5`.
  - Existing `PurityScore`, `on_snapshot`, `reset` keep their signatures; `reset()` keeps the baseline.

- [ ] **Step 1: Write the failing tests**

```python
def test_purity_baseline_room_reads_clean():
    from presence.baseline import PurityBaseline

    baseline = PurityBaseline(density=35, churn=0.2, proximity=0.19)
    calc = PurityCalculator(clock=lambda: 1000.0, baseline=baseline)
    received = []
    bus = EventBus()
    bus.subscribe("purity", lambda p: received.append(p) or asyncio.sleep(0))
    asyncio.run(calc.on_snapshot(
        PresenceSnapshot(density=35, churn=0.2, proximity=0.19), bus))
    assert received[-1].value == pytest.approx(1.0)
    assert received[-1].interference == pytest.approx(0.0)


def test_purity_delta_still_reacts_to_one_close_phone():
    from presence.baseline import PurityBaseline

    class Clock:
        def __init__(self):
            self.t = 1000.0

        def __call__(self):
            return self.t

    async def scenario():
        clock = Clock()
        bus = EventBus()
        received = []
        bus.subscribe("purity", lambda p: received.append(p) or asyncio.sleep(0))
        calc = PurityCalculator(clock=clock, baseline=PurityBaseline(
            density=35, churn=0.2, proximity=0.19))
        for _ in range(6):
            clock.t += 0.5
            await calc.on_snapshot(
                PresenceSnapshot(density=36, churn=0.2, proximity=0.7), bus)
        return received[-1]

    assert asyncio.run(scenario()).interference > 0.4


def test_purity_set_baseline_restarts_smoothing():
    from presence.baseline import PurityBaseline

    calc = PurityCalculator(clock=lambda: 1000.0)
    calc._interference = 0.8
    calc.set_baseline(PurityBaseline(density=35, churn=0.2, proximity=0.19))
    assert calc._interference == 0.0
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `pytest tests/test_core.py -k "baseline or delta" -v`
Expected: FAIL with `TypeError: __init__() got an unexpected keyword argument 'baseline'`.

- [ ] **Step 3: Implement the delta terms**

In `_capture_interference`, subtract the baseline before normalizing:

```
density_term     = min(max(0, density - b.density) / 8.0, 1.0)
churn_term       = min(max(0, churn - b.churn) / 2.0, 1.0)
proximity_term   = min(max(0, proximity - b.proximity) / 0.5, 1.0)
interference     = 0.55*proximity_term + 0.30*density_term + 0.15*churn_term
```

Keep the existing 0.4 s / 8 s envelope. With no baseline, `PurityBaseline()` gives the old zero-baseline behavior, so the existing purity tests stay valid. Update the module docstring to say "clean = baseline."

- [ ] **Step 4: Run the purity suite**

Run: `pytest tests/test_core.py -v`
Expected: PASS, including the existing empty-room, attack, and release tests.

- [ ] **Step 5: Commit**

```bash
git add src/presence/purity.py tests/test_core.py
git commit -m "feat: baseline-relative purity delta"
```

---

### Task 3: Room-scale RSSI gate and stale environment decay

**Files:**
- Modify: `src/presence/aggregator.py`
- Test: `tests/test_aggregator.py`

**Interfaces:**
- Produces:
  - `DEFAULT_RSSI_FLOOR = -80.0`, `ENV_STALE_SECONDS = 10.0`, `RF_STALE_SECONDS = 10.0`.
  - `Aggregator(bus, print_events=False, rssi_floor=DEFAULT_RSSI_FLOOR)`.
  - `on_event` ignores `event.rssi < rssi_floor` entirely (no density, churn, or proximity contribution).
  - `_make_snapshot(now: float | None = None)` zeroes `wifi_aps`/`wifi_busy` after 10 s without an environment reading, and `rf_warmth` after 10 s without an RF reading.
  - CLI `--rssi-floor FLOAT` (default `-80`; `-100` effectively disables the gate).

- [ ] **Step 1: Write the failing tests**

```python
def test_rssi_floor_excludes_far_devices():
    agg = Aggregator(EventBus(), rssi_floor=-80.0)
    asyncio.run(agg.on_event(PresenceEvent("far", "ble", rssi=-90)))
    asyncio.run(agg.on_event(PresenceEvent("near", "ble", rssi=-60)))
    snap = agg._make_snapshot()
    assert snap.density == 1
    assert snap.proximity == pytest.approx(PresenceEvent("x", "ble", rssi=-60).proximity)


def test_environment_and_rf_decay_when_stale():
    agg = Aggregator(EventBus())
    now = time.time()
    asyncio.run(agg.on_environment(WifiEnvironment(ts=now, aps=8, busy=20.0)))
    asyncio.run(agg.on_rf(RfReading(ts=now, warmth=0.5, floor=-90, peak=-60, occupancy=0.1)))
    fresh = agg._make_snapshot(now=now + 1.0)
    assert (fresh.wifi_aps, fresh.rf_warmth) == (8, 0.5)
    stale = agg._make_snapshot(now=now + 11.0)
    assert (stale.wifi_aps, stale.wifi_busy, stale.rf_warmth) == (0, 0.0, 0.0)
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `pytest tests/test_aggregator.py -v`
Expected: FAIL because `Aggregator` does not accept `rssi_floor`, and stale values persist.

- [ ] **Step 3: Implement the gate and decay**

Add the constants and constructor parameter. In `on_event`, return before touching `_seen`/`_arrivals` when below the floor. Record `self._env_ts = time.time()` in `on_environment` and `self._rf_ts = time.time()` in `on_rf`. In `_make_snapshot`, compute `now` once and use conditional zeros. Pass `args.rssi_floor` from `main()`.

- [ ] **Step 4: Run the aggregator and core suites**

Run: `pytest tests/test_aggregator.py tests/test_core.py -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/presence/aggregator.py tests/test_aggregator.py
git commit -m "feat: room-scale RSSI gate and stale environment decay"
```

---

### Task 4: Baseline capture at startup

**Files:**
- Modify: `src/presence/baseline.py`
- Modify: `src/presence/bus.py`
- Modify: `src/presence/aggregator.py`
- Modify: `.gitignore`
- Test: `tests/test_baseline.py`, `tests/test_core.py`

**Interfaces:**
- Produces:
  - `EventBus.unsubscribe(channel: str, handler) -> None`.
  - `async def capture_baseline(bus: EventBus, seconds: float) -> PurityBaseline` — subscribes to `"snapshot"`, collects for `seconds`, unsubscribes, returns the accumulator result.
  - CLI `--baseline PATH` (default `state/baseline.json`) and `--capture-baseline SECONDS` (default `0`).
  - Startup order: snapshot loop runs → optional capture and save → construct `PurityCalculator` with the resolved baseline → start purity loop. If capture is off and the file is missing, log a warning and use a zero baseline.

- [ ] **Step 1: Write the failing tests**

```python
def test_capture_baseline_collects_snapshots():
    async def scenario():
        bus = EventBus()

        async def pump():
            for density in (30, 34, 40):
                await bus.publish("snapshot", PresenceSnapshot(
                    density=density, churn=0.2, proximity=0.19))
                await asyncio.sleep(0.05)

        task = asyncio.create_task(pump())
        baseline = await capture_baseline(bus, seconds=0.12)
        await task
        return baseline

    baseline = asyncio.run(scenario())
    assert baseline.sample_count >= 1
    assert baseline.density == pytest.approx(34, abs=6)


def test_bus_unsubscribe_stops_delivery():
    bus = EventBus()
    got = []

    async def handler(value):
        got.append(value)

    async def scenario():
        bus.subscribe("x", handler)
        await bus.publish("x", 1)
        bus.unsubscribe("x", handler)
        await bus.publish("x", 2)

    asyncio.run(scenario())
    assert got == [1]
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `pytest tests/test_baseline.py tests/test_core.py -k "capture or unsubscribe" -v`
Expected: FAIL with missing `capture_baseline` / `unsubscribe`.

- [ ] **Step 3: Implement capture and startup wiring**

`EventBus.unsubscribe` removes the handler from the channel list if present (ignore missing). `capture_baseline` uses `asyncio.sleep(seconds)` and a `finally` that unsubscribes. In `aggregator.main`, after the sensor **and simulator** tasks are created but before `stop.wait()` (otherwise `--simulator --capture-baseline` collects nothing):

```python
baseline = None
if args.capture_baseline > 0:
    baseline = await capture_baseline(bus, args.capture_baseline)
    save_baseline(baseline, args.baseline)
    print(f"[baseline] density={baseline.density} ...", file=sys.stderr)
elif args.baseline:
    baseline = load_baseline(args.baseline)
    if baseline is None:
        print("aggregator: no baseline file; using zero baseline", file=sys.stderr)
```

Then construct `PurityCalculator(baseline=baseline)` and append the purity loop task. Print the resolved baseline at startup so the runbook can confirm it. Add `state/` to `.gitignore` (the baseline lives there and is installation-local).

- [ ] **Step 4: Run the tests and the simulator smoke check**

Run: `pytest tests/test_baseline.py tests/test_core.py -v`
Expected: PASS.

Run: `python -m presence.aggregator --simulator --capture-baseline 2 --baseline /tmp/choir-baseline.json`
Wait ~3 s, press Ctrl-C, then `cat /tmp/choir-baseline.json`.
Expected: a JSON object with `sample_count >= 3` and non-negative values.

- [ ] **Step 5: Commit**

```bash
git add src/presence/baseline.py src/presence/bus.py src/presence/aggregator.py .gitignore tests/test_baseline.py tests/test_core.py
git commit -m "feat: capture and load the clean-room baseline at startup"
```

---

### Task 5: Derived sound mapping

**Files:**
- Create: `src/presence/sound.py`
- Test: `tests/test_sound.py`

**Interfaces:**
- Consumes: `PresenceSnapshot`, `PurityScore`, `PurityBaseline`.
- Produces:
  - `@dataclass(slots=True) class SoundState` with `ts: float`, `voice_count: int`, `brightness: float`, `articulation: float`, `shadow: float`, `texture: float`, `color: float`, `dry_wet: float`; `to_dict() -> dict`.
  - `SoundMapper(bus, baseline: PurityBaseline | None = None, clock=time.time)` with `async on_snapshot(snap)`, `async on_purity(score)`, `set_baseline(baseline)`, `reset()`.
  - Constants `VOICE_CAP = 8`, `DEVICES_PER_VOICE = 2.0`, `BRIGHTNESS_DELTA_FULL = 0.5`, `CHURN_ARTICULATION_THRESHOLD = 0.25`, `ARTICULATION_MIN_INTERVAL = 0.25`, `BUSY_FULL = 50.0`, `APS_FULL = 20.0`.
  - `on_snapshot` stores the latest snapshot and updates voice count, brightness, color, and the articulation pulse; it does **not** publish. `on_purity` publishes one `"sound"` state per purity tick and clears the pulse.

- [ ] **Step 1: Write the failing tests**

```python
def _mapper(bus=None):
    return SoundMapper(bus or EventBus(), baseline=PurityBaseline(
        density=35, churn=0.2, proximity=0.19))


def test_voice_count_tracks_density_delta_and_caps():
    mapper = _mapper()
    for density, expected in [(35, 0), (36, 1), (41, 3), (80, 8)]:
        asyncio.run(mapper.on_snapshot(PresenceSnapshot(
            density=density, churn=0.2, proximity=0.19)))
        assert mapper._voice_count == expected


def test_shadow_texture_and_dry_wet_from_purity_and_environment():
    bus = EventBus()
    received = []
    bus.subscribe("sound", lambda s: received.append(s) or asyncio.sleep(0))
    mapper = _mapper(bus)
    asyncio.run(mapper.on_snapshot(PresenceSnapshot(
        density=41, churn=0.4, proximity=0.6,
        wifi_aps=20, wifi_busy=50.0, rf_warmth=1.0, band_balance=0.5)))
    asyncio.run(mapper.on_purity(PurityScore(value=0.4, interference=0.6)))
    state = received[-1]
    assert state.shadow == pytest.approx(0.6)
    assert state.dry_wet == pytest.approx(0.6)
    assert state.texture == pytest.approx(1.0)
    assert state.voice_count == 3
    assert state.brightness > 0.0


def test_articulation_is_rate_limited():
    class Clock:
        def __init__(self):
            self.t = 1000.0

        def __call__(self):
            return self.t

    bus = EventBus()
    received = []
    bus.subscribe("sound", lambda s: received.append(s) or asyncio.sleep(0))
    clock = Clock()
    mapper = SoundMapper(bus, baseline=PurityBaseline(
        density=35, churn=0.2, proximity=0.19), clock=clock)
    snap = PresenceSnapshot(density=36, churn=0.8, proximity=0.5)
    for dt in (0.0, 0.1, 0.3):
        clock.t += dt
        asyncio.run(mapper.on_snapshot(snap))
        asyncio.run(mapper.on_purity(PurityScore(value=0.5, interference=0.5)))
    assert [s.articulation for s in received] == [1.0, 0.0, 1.0]
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `pytest tests/test_sound.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'presence.sound'`.

- [ ] **Step 3: Implement the mapping**

Pin these formulas:

```
density_delta   = max(0, snap.density - baseline.density)
voice_count     = 0 if density_delta < 1 else min(8, ceil(density_delta / 2))
brightness_tgt  = clamp((snap.proximity - baseline.proximity) / 0.5, 0, 1)
color_tgt       = clamp(snap.band_balance, -1, 1)
articulation    = 1.0 when churn_delta > 0.25 and >=0.25 s since the last pulse, else 0.0
shadow          = 1 - purity.value
dry_wet         = shadow
texture         = clamp(0.5*min(wifi_busy/50, 1) + 0.3*min(wifi_aps/20, 1) + 0.2*rf_warmth, 0, 1)
```

Smooth `brightness` with a 1 s EMA and `color` with a 2 s EMA; the first sample initializes directly. `on_purity` uses the latest snapshot (defaults if none), publishes `SoundState`, then sets `_articulation = 0.0`. `set_baseline` resets smoothing; `reset()` clears the snapshot and pulse but keeps the baseline.

- [ ] **Step 4: Run the sound suite**

Run: `pytest tests/test_sound.py -v`
Expected: PASS (3 tests).

- [ ] **Step 5: Commit**

```bash
git add src/presence/sound.py tests/test_sound.py
git commit -m "feat: testable sensor-to-sound mapping"
```

---

### Task 6: OSC sound routes, Max route patch, and test sender

**Files:**
- Modify: `src/presence/osc_bridge.py`
- Modify: `src/presence/aggregator.py`
- Modify: `maxforlive/presence_osc.maxpat`
- Modify: `maxforlive/README.md`
- Create: `src/presence/osc_test.py`
- Create: `scripts/send_test_osc.py`
- Test: `tests/test_environment.py`, `tests/test_osc_test.py`

**Interfaces:**
- Consumes: `SoundState` and `SoundMapper` from Task 5; the resolved baseline and `PurityCalculator` from Task 4.
- Produces:
  - `OscBridge.on_sound(state) -> None` sending `/voice_count` (int), `/voice_brightness`, `/articulation`, `/shadow`, `/texture`, `/color`, `/dry_wet` (floats).
  - Aggregator wiring: after baseline resolution, construct `SoundMapper(bus, baseline=baseline)`, subscribe `"snapshot"` → `mapper.on_snapshot`, `"purity"` → `mapper.on_purity`, and `"sound"` → `osc.on_sound`.
  - `osc_test.SCENARIOS` and `build_scenario(name: str) -> list[tuple[str, float | int]]`.
  - `scripts/send_test_osc.py --host H --port P --scenario NAME --delay SECONDS`; `NAME` is `clean`, `arrive`, `shadow`, `deactivate`, or `all` (sends the four in order with pauses).
  - `presence_osc.maxpat` routes all 16 addresses: the existing seven, `/purity`, `/interference`, and the seven sound addresses.

- [ ] **Step 1: Write the failing tests**

```python
def test_osc_bridge_sends_purity_and_sound():
    class FakeClient:
        def __init__(self):
            self.sent = []

        def send_message(self, address, value):
            self.sent.append((address, value))

    osc = OscBridge()
    osc._client = FakeClient()
    asyncio.run(osc.on_purity(PurityScore(value=0.7, interference=0.3)))
    asyncio.run(osc.on_sound(SoundState(
        ts=1.0, voice_count=3, brightness=0.5, articulation=1.0,
        shadow=0.3, texture=0.6, color=-0.2, dry_wet=0.3)))
    sent = dict(osc._client.sent)
    assert sent["/purity"] == pytest.approx(0.7)
    assert sent["/interference"] == pytest.approx(0.3)
    assert sent["/voice_count"] == 3
    assert sent["/texture"] == pytest.approx(0.6)
    assert sent["/dry_wet"] == pytest.approx(0.3)


def test_test_scenarios_cover_clean_arrive_shadow_deactivate():
    assert build_scenario("clean")[0][0] == "/voice_count"
    assert dict(build_scenario("arrive"))["/voice_count"] > 0
    assert dict(build_scenario("shadow"))["/shadow"] > 0.7
    assert dict(build_scenario("deactivate"))["/voice_count"] == 0
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `pytest tests/test_environment.py tests/test_osc_test.py -k "osc or scenario" -v`
Expected: FAIL with missing `on_sound` / `osc_test`.

- [ ] **Step 3: Implement the routes and sender**

Add `on_sound` to `OscBridge`, clamped with the existing `_f`. Define four scenarios: `clean` (all zero), `arrive` (voice 3, brightness .5, shadow .25, texture .3, color .4, dry_wet .25), `shadow` (voice 8, brightness .9, shadow .9, texture .85, color -.6, dry_wet .9), `deactivate` (all zero). `build_scenario` returns the list in a fixed order. The script loops the pairs with `time.sleep(delay)` and prints each send.

In `aggregator.main`, after the baseline is resolved and `PurityCalculator` is constructed, construct `SoundMapper(bus, baseline=baseline)`, subscribe `"snapshot"` to `mapper.on_snapshot`, `"purity"` to `mapper.on_purity`, and `"sound"` to `osc.on_sound`. Do not subscribe `"sound"` twice.

In `presence_osc.maxpat`, extend the existing `OSC-route` text to the full address list and add a `prepend` + `number` display for each new value so the patch is visibly receiving. Keep the patch loadable in Max 8 (no new externals).

- [ ] **Step 4: Run the tests and verify the patch text**

Run: `pytest tests/test_environment.py tests/test_osc_test.py -v`
Expected: PASS.

Run: `grep -o "/voice_count\|/dry_wet\|/purity" maxforlive/presence_osc.maxpat | sort -u`
Expected: all three addresses appear.

Manual check: open `maxforlive/presence_osc.maxpat` in Max, run `python scripts/send_test_osc.py --scenario arrive`, and confirm the number boxes move. Then run `python -m presence.aggregator --simulator` against the same OSC port and confirm the live `/voice_count`/`/shadow`/`/dry_wet` values reach the patch (this proves the aggregator wiring, not just the sender).

- [ ] **Step 5: Commit**

```bash
git add src/presence/osc_bridge.py src/presence/aggregator.py src/presence/osc_test.py scripts/send_test_osc.py maxforlive/presence_osc.maxpat maxforlive/README.md tests/test_environment.py tests/test_osc_test.py
git commit -m "feat: derived sound OSC routes and test sender"
```

---

### Task 7: V1 visibility meter

**Files:**
- Create: `src/presence/visual.py`
- Modify: `src/presence/aggregator.py`
- Test: `tests/test_visual.py`

**Interfaces:**
- Consumes: `PresenceSnapshot`, `PurityScore`.
- Produces:
  - `VisualState` with `on_snapshot(snap)`, `on_purity(score)`, `to_dict(now: float | None = None) -> dict`.
  - `VisualServer(state, host="0.0.0.0", port=8080)` with `start() -> int` (returns the bound port) and `stop() -> None`.
  - `STALE_AFTER = 3.0`; `to_dict` includes `"stale": bool` and the aggregate fields `density`, `churn`, `proximity`, `band_balance`, `rf_warmth`, `wifi_aps`, `wifi_busy`, `purity`, `interference`, `ts`.
  - CLI `--visual-port` (default `8080`; `0` disables). A bind failure logs a warning and does not stop the feed.

- [ ] **Step 1: Write the failing tests**

```python
def test_visual_state_is_fresh_then_stale():
    state = VisualState()
    state.on_snapshot(PresenceSnapshot(density=4, wifi_aps=6, wifi_busy=12.0))
    state.on_purity(PurityScore(value=0.8, interference=0.2))
    fresh = state.to_dict(now=state.updated_at + 1.0)
    assert fresh["stale"] is False
    assert fresh["density"] == 4
    assert fresh["purity"] == pytest.approx(0.8)
    assert state.to_dict(now=state.updated_at + 4.0)["stale"] is True


def test_visual_server_serves_state_and_page():
    state = VisualState()
    state.on_snapshot(PresenceSnapshot(density=2))
    server = VisualServer(state, host="127.0.0.1", port=0)
    port = server.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/state.json") as resp:
            assert json.loads(resp.read())["density"] == 2
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/") as resp:
            html = resp.read().decode()
            assert "signals, not people" in html
            assert 'id="purity-bar"' in html
    finally:
        server.stop()
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `pytest tests/test_visual.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'presence.visual'`.

- [ ] **Step 3: Implement the state, server, and page**

Use `http.server.ThreadingHTTPServer` in a daemon thread. The handler serves `/` (`text/html`) and `/state.json` (`application/json`, `Cache-Control: no-store`), and 404 otherwise; silence request logging. `start()` binds and returns `server.server_address[1]`, which makes port 0 usable in tests.

The page is a dark, instrument-like meter: large title "THE CHOIR", a horizontal purity bar (`id="purity-bar"`), the numeric density, three thin environment bands for APs / busy / warmth, an anonymous canvas dot field whose dot count is `density` (no positions tied to devices), and the line "signals, not people." It polls `/state.json` every 500 ms; when `stale` is true it shows "signal lost — room at baseline" and drains the bar to 1.0. No red alert styling, no tables, no per-device identifiers.

In `aggregator.main`, construct `VisualState`, subscribe `"snapshot"` and `"purity"`, start `VisualServer` when `args.visual_port`, and call `stop()` during shutdown. Catch `OSError` on bind and log.

- [ ] **Step 4: Run the tests and check the page**

Run: `pytest tests/test_visual.py -v`
Expected: PASS.

Manual check: `python -m presence.aggregator --simulator --visual-port 8080`, open `http://127.0.0.1:8080/`, confirm the bar and dots move.

- [ ] **Step 5: Commit**

```bash
git add src/presence/visual.py src/presence/aggregator.py tests/test_visual.py
git commit -m "feat: v1 visibility meter served by the aggregator"
```

---

### Task 8: Session logging

**Files:**
- Create: `src/presence/session_log.py`
- Modify: `src/presence/aggregator.py`
- Modify: `.gitignore`
- Test: `tests/test_session_log.py`

**Interfaces:**
- Consumes: `PresenceSnapshot`, `PurityScore`, `SoundState`.
- Produces:
  - `SessionLogger(log_dir: str | Path, clock=time.time)` with public `path: Path` and `on_snapshot`, `on_purity`, `on_sound`, `close()`.
  - JSONL records `{"kind": "snapshot"|"purity"|"sound", ...to_dict()}`; filename `session-YYYYmmdd-HHMMSS.jsonl`.
  - CLI `--log-dir` (default `""`, off). When set, the logger subscribes to all three channels and closes on shutdown.

- [ ] **Step 1: Write the failing tests**

```python
def test_session_logger_writes_jsonl_records(tmp_path):
    logger = SessionLogger(tmp_path, clock=lambda: 1_700_000_000.0)
    asyncio.run(logger.on_snapshot(PresenceSnapshot(density=3)))
    asyncio.run(logger.on_purity(PurityScore(value=0.9, interference=0.1)))
    asyncio.run(logger.on_sound(SoundState(ts=1.0, voice_count=2)))
    logger.close()
    lines = [json.loads(line) for line in logger.path.read_text().splitlines()]
    assert [r["kind"] for r in lines] == ["snapshot", "purity", "sound"]
    assert lines[0]["density"] == 3
    assert logger.path.name.startswith("session-") and logger.path.suffix == ".jsonl"
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `pytest tests/test_session_log.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'presence.session_log'`.

- [ ] **Step 3: Implement the logger and wire it**

Create the directory, open the file in append mode, write one compact JSON object per call, flush after each line, and make `close()` idempotent. In `aggregator.main`, when `--log-dir` is non-empty, construct the logger, subscribe the three channels, and close it in the shutdown block. Add `logs/` to `.gitignore` (`state/` was added in Task 4).

- [ ] **Step 4: Run the tests and a simulator smoke check**

Run: `pytest tests/test_session_log.py -v`
Expected: PASS.

Run: `python -m presence.aggregator --simulator --log-dir /tmp/choir-logs`, wait ~2 s, Ctrl-C, then `head -3 /tmp/choir-logs/session-*.jsonl`.
Expected: valid JSON lines with `kind` values.

- [ ] **Step 5: Commit**

```bash
git add src/presence/session_log.py src/presence/aggregator.py .gitignore tests/test_session_log.py
git commit -m "feat: JSONL session logging for the installation run"
```

---

### Task 9: Max for Live sensor layer (manual audio build)

**Files:**
- Create: `maxforlive/voice.maxpat`
- Create: `maxforlive/choir_layer.maxpat`
- Create: `docs/ABLETON.md`
- Modify: `maxforlive/README.md`

**Interfaces:**
- Consumes: OSC `/voice_count` (int 0–8), `/voice_brightness` (0–1), `/articulation` (pulse), `/shadow` (0–1), `/texture` (0–1), `/color` (-1..1), `/dry_wet` (0–1), plus the raw `/rf_warmth`, `/wifi_aps`, `/wifi_busy`.
- Produces: a Max for Live **audio effect** (`plugin~`/`plugout~`) that can sit on any source track; saved as `choir_layer.amxd` in the Ableton User Library.

This task is a manual Max/Ableton build. The acceptance test is listening plus the scripted sender; there is no unit test for the audio graph.

- [ ] **Step 1: Build the voice abstraction**

`voice.maxpat` is a `poly~` voice: note number → `mtof` → `cycle~` (plus a slightly detuned second oscillator), `thispoly~` → `line~` slow attack (~2.5 s) / release (~5 s) → `*~`, then `outlet~`. The voice must be quiet enough that eight voices do not clip; set the per-voice gain around 0.08–0.12.

- [ ] **Step 2: Build the parent patch**

`choir_layer.maxpat` contains:

- `plugin~ 2` input; dry path gain; wet path; `plugout~ 2`; final `clip~ -0.9 0.9`.
- `udpreceive 9090` → `OSC-route` for the sound addresses (and the raw environment addresses used for color/pitch drift).
- `poly~ voice 8` with fixed D minor pentatonic MIDI notes `50 53 55 57 60 62 65 67`; `voice_count` sends note-ons for slots below the count and note-offs for slots above it. If the installed `poly~` lacks `noteoff`, use `thispoly~`-driven amplitude gating instead; the audible result is the same.
- `brightness` → a low-pass filter (`onepole~` or `biquad~`) on the voice bus; `articulation` → a short bright accent (a filtered noise ping or a fast envelope on the top voice); `rf_warmth` → a very slow pitch-drift LFO on the voice oscillators.
- Shadow chain: wet bus → `overdrive~` → `comb~` (short delay, feedback) → `onepole~` → `tanh~`/`clip~`. `shadow` controls drive and wet gain; `texture` controls comb time/feedback and filter cutoff; `color` biases the voice-vs-shadow balance (BLE-positive = voices, WiFi-negative = shadow).
- Dry/wet crossfade: `dry * (1 - dry_wet) + wet * dry_wet`, both smoothed with `line~ 50`.
- Watchdog: `metro 500` resets a `timer` on every OSC message. If no message arrives for 3 s, force `dry_wet` to 0 and show status 0; when messages return, restore status 1 and let the incoming `dry_wet` take over. The watchdog gate must multiply the incoming value, not replace it permanently.
- Expose `live.dial` controls for `Voice Level`, `Shadow Level`, and `Master` so the artist can tune without editing the patch.

- [ ] **Step 3: Save as a Max for Live device and wire the session**

In Max, save the patch as a Max for Live Audio Effect (`choir_layer.amxd`) into the Ableton User Library. In `docs/ABLETON.md`, document the session: one audio track with the chosen source (loop, pre-recorded mix, or line input) → `choir_layer` as an insert → master → audio interface/speakers. For the later CDJ/mixer version, the same device moves to a return track with a send/return.

- [ ] **Step 4: Verify with the scripted sender**

Run: `python scripts/send_test_osc.py --scenario all --delay 3`
Expected, in order: clean source; voices join; shadow becomes strong but musical; returns to clean. Then stop the sender and wait 3 s: the output returns to dry and the status indicator shows lost. Confirm no clipping at the loudest shadow.

- [ ] **Step 5: Commit**

```bash
git add maxforlive/voice.maxpat maxforlive/choir_layer.maxpat maxforlive/README.md docs/ABLETON.md
git commit -m "feat: Max for Live choir sensor layer"
```

---

### Task 10: Self-contained installation network

**Files:**
- Create: `docs/NETWORK.md`
- Create: `scripts/choir-link.sh`
- Create: `deploy/presence.env.example`
- Modify: `HARDWARE.md`, `BENCH.md`

**Interfaces:**
- Private LAN `192.168.50.0/24`; Mac `192.168.50.1`, Pi `192.168.50.2`; `OSC_HOST=192.168.50.1`; visual `http://192.168.50.2:8080/`; SSH `otxwes@192.168.50.2`.
- **Primary (gallery):** a direct Mac↔Pi Ethernet link, with a USB-C Gigabit Ethernet adapter or USB-C-to-RJ45 cable on the Mac. The Pi and Mac sit together; choose a cable length that fits the layout (3.3 ft is tight, 5–6.6 ft is safer). `scripts/choir-link.sh up` creates/activates a NetworkManager profile `choir-link` on `eth0` with `192.168.50.2/24`, `never-default`, IPv6 disabled, and autoconnect; the Mac's adapter service is set manually to `192.168.50.1/24` with no router. `down` restores the previous profile; `status` prints the address and pings the Mac. The Mac's Wi-Fi stays free for internet.
- **Fallback (if the Pi and Mac must be separated):** a dedicated travel router on LAN `192.168.50.0/24` (router `.254`), DHCP on, static leases Mac `.1` / Pi `.2`, WAN unplugged. The Pi's existing DHCP Ethernet profile connects with no changes. The Mac joins the router's Wi-Fi (static lease by its Wi-Fi MAC); macOS will show "no internet" on that Wi-Fi, which is expected — authorize Ableton before the demo.
- **Last resort (no purchase):** the Pi as a Wi-Fi AP (`hostapd` + `dnsmasq`), Mac on the Pi's SSID. Document it in `docs/NETWORK.md` with the RF caveats (2.4 GHz AP next to the XIAO WiFi antenna; baseline captures the AP as constant weather) but keep it out of the v1 acceptance path.
- `deploy/presence.env.example` sets `OSC_HOST=192.168.50.1` and documents the serial by-id placeholders.
- No mDNS dependency at the gallery; use the IPs. `sniffer.local` remains a home convenience.

- [ ] **Step 1: Write the network doc**

Record the USB-C Gigabit Ethernet adapter or USB-C-to-RJ45 cable (model, length, and price) in `HARDWARE.md`; it is the one new part this network mode needs. `docs/NETWORK.md` explains the topology, the direct-Ethernet mode (primary; requires that adapter on the Mac), the travel-router fallback, the Mac `networksetup -listallnetworkservices` / `sudo networksetup -setmanual "<Ethernet Service>" 192.168.50.1 255.255.255.0` commands, the Pi `choir-link` profile, and troubleshooting: no DHCP, wrong subnet, macOS firewall blocking UDP 9090/8080, the Pi's `wlan0` scanning as a self-signal, and verification with `ping`, `ssh`, `curl`, and `nc -u`. Include the **no-adapter case**: use the travel-router fallback (Pi wired, Mac on Wi-Fi; expect macOS to report "no internet"; authorize Ableton beforehand). Include a short Pi-as-AP appendix as the no-purchase last resort.

- [ ] **Step 2: Write the Pi link helper**

`scripts/choir-link.sh up|down|status` (bash, `set -euo pipefail`). `up` creates the profile if missing, otherwise modifies it:

```bash
sudo nmcli connection add type ethernet ifname "${CHOIR_IFACE:-eth0}" con-name choir-link \
  ipv4.method manual ipv4.addresses 192.168.50.2/24 \
  ipv4.never-default yes ipv6.method disabled
sudo nmcli connection modify choir-link connection.autoconnect yes
sudo nmcli connection up choir-link
```

`down` brings the profile down and reconnects the previous DHCP profile if it exists; `status` prints `ip -4 addr show "${CHOIR_IFACE:-eth0}"` and `ping -c1 -W1 192.168.50.1`. Warn that `up` drops an SSH session on that interface; reconnect at `.2`.

- [ ] **Step 3: Configure the Mac and test the direct link**

Find the Mac's USB-C Ethernet service, set it manually to `192.168.50.1/24` with no router, connect the cable, and run `scripts/choir-link.sh up` on the Pi. From the Mac verify: `ping 192.168.50.2`, `ssh otxwes@192.168.50.2`, `curl http://192.168.50.2:8080/state.json`, and a test OSC send to `192.168.50.1:9090`. Confirm the Mac's Wi-Fi still carries internet while the direct link carries the installation. Reboot the Pi and confirm the link returns without a console.

- [ ] **Step 4: Test the travel-router fallback (only if the Pi and Mac must be separated)**

Configure the router's LAN to `192.168.50.0/24` (router `.254`), DHCP on, static leases Mac `.1` and Pi `.2`; leave WAN unplugged. Connect the Pi to a LAN port and join the Mac to the router's Wi-Fi; bind `.1` to the Mac's Wi-Fi MAC. Repeat the Step 3 checks over Wi-Fi. Confirm the Pi's existing DHCP profile connects without changes and that macOS's "no internet" warning does not break SSH/OSC/visual. Record both modes and the chosen one in `docs/NETWORK.md` and `BENCH.md`.

- [ ] **Step 5: Commit**

```bash
git add docs/NETWORK.md scripts/choir-link.sh deploy/presence.env.example HARDWARE.md BENCH.md
git commit -m "ops: direct Mac-Pi Ethernet primary, travel-router fallback"
```

---

### Task 11: Pi reliability, watchdog, and preflight

**Files:**
- Create: `deploy/systemd/presence-feed.service`
- Create: `deploy/systemd/presence-wifi-env.service`
- Create: `deploy/systemd/presence.target`
- Create: `deploy/systemd/alfa-watch.service`
- Create: `deploy/systemd/alfa-watch.timer`
- Create: `deploy/bin/alfa-watch.sh`
- Create: `deploy/install.sh`
- Create: `scripts/preflight.sh`
- Modify: `BENCH.md`

**Interfaces:**
- `presence.target` wants `presence-feed.service` and `presence-wifi-env.service`.
- `/etc/presence.env` provides `WIFI_PORT`, `BLE_PORT`, `OSC_HOST`, `RSSI_FLOOR`. `OSC_HOST=192.168.50.1` (the Mac on the private LAN from Task 10). The ALFA capture auto-excludes the Pi's `wlan0` MAC; `WIFI_EXCLUDE` is only for a manual extra exclusion.
- `presence-feed.service` runs the aggregator with `--serial-wifi ${WIFI_PORT} --serial-ble ${BLE_PORT} --wifi-env-port 9998 --rf-warmth --osc-host ${OSC_HOST} --osc-port 9090 --rssi-floor ${RSSI_FLOOR} --baseline state/baseline.json --visual-port 8080 --log-dir logs --print`.
- `presence-wifi-env.service` runs as root: `python -m presence.sensors.wifi_env --iface wlan1 --udp-port 9998`.
- `alfa-watch.timer` runs every 10 s after boot; the script restores monitor mode if `wlan1` exists but is not monitor, and exits quietly if the interface is absent.

- [ ] **Step 1: Write the units and scripts**

Use `Restart=always`, `RestartSec=2`, `WorkingDirectory=/home/otxwes/presence-bench`, and the venv Python at `/home/otxwes/.venvs/presence/bin/python`. `deploy/install.sh` must be idempotent, require root, support `--dry-run`, copy units and the ALFA script, create `/etc/presence.env` from the example only if missing, run `systemctl daemon-reload`, and enable `presence.target` + `alfa-watch.timer`. `scripts/preflight.sh` checks: target active, `wlan1` in monitor mode, baseline file non-empty, `/state.json` fresh (parse `stale` with Python), the Mac reachable at `192.168.50.1`, no `<` placeholders left in `/etc/presence.env`, and at least 1 GB free; print PASS/FAIL per line and exit non-zero on failure.

- [ ] **Step 2: Syntax-check and verify the units**

Run: `bash -n deploy/install.sh deploy/bin/alfa-watch.sh scripts/preflight.sh`
Expected: no output, exit 0.

On the Pi: `sudo systemd-analyze verify deploy/systemd/*.service deploy/systemd/*.target`
Expected: no errors (warnings about the environment file are acceptable until `/etc/presence.env` exists).

- [ ] **Step 3: Deploy and start**

On the Pi, copy the repo to `~/presence-bench`, fill `/etc/presence.env` from `ls /dev/serial/by-id/` with `OSC_HOST=192.168.50.1`, then `sudo ./deploy/install.sh`. Run `sudo systemctl start presence.target` and `./scripts/preflight.sh`.
Expected: all checks PASS; the visual responds on `http://192.168.50.2:8080/`.

- [ ] **Step 4: Prove recovery**

- Set `wlan1` to managed: `sudo ip link set wlan1 down && sudo iw dev wlan1 set type managed && sudo ip link set wlan1 up`; wait 15 s; `iw dev wlan1 info` shows monitor again.
- Stop `presence-wifi-env`; wait 11 s; the visual's AP/busy bands go to zero; start it; values return.
- Unplug the Nooelec; wait 11 s; `rf_warmth` goes to zero; replug; it recovers.
- `sudo systemctl restart presence-feed`; the feed returns and the visual refreshes.
- Stop the feed; confirm the Max device goes dry within 3 s (Task 9 watchdog); start it again.
- Unplug and replug the private Ethernet cable; confirm the Pi returns at `.2` and the Mac can SSH/curl. Reboot the Pi; confirm the same without a console.

Record each command and observed result in `BENCH.md`.

- [ ] **Step 5: Commit**

```bash
git add deploy scripts/preflight.sh BENCH.md
git commit -m "ops: systemd target, ALFA watchdog, preflight for the Pi"
```

---

### Task 12: Runbook, signage, and line-out recording

**Files:**
- Create: `docs/RUNBOOK.md`
- Create: `docs/SIGNAGE.md`
- Create: `scripts/record-lineout.sh`
- Modify: `PLAN.md`

**Interfaces:**
- Runbook sections: signal flow; the private installation LAN (link to `docs/NETWORK.md`); pre-flight; baseline capture with the room empty; start/stop; calibration (RSSI sweep, voice cap, shadow balance); multi-hour observation protocol; failure/recovery table; shutdown and log collection.
- Signage copy must state what is sensed, what is not, and the invitation to experiment.
- `scripts/record-lineout.sh --device INDEX --out FILE [--duration SECONDS]` records stereo 48 kHz from the Mac audio interface with `ffmpeg -f avfoundation`; it must never select a microphone input.

- [ ] **Step 1: Write the runbook**

Include the private-LAN setup from `docs/NETWORK.md` (direct Ethernet via a USB-C adapter or cable primary, Pi and Mac together; travel router fallback; SSH `otxwes@192.168.50.2`, visual `http://192.168.50.2:8080/`), the exact commands from Tasks 4, 10, 11, and 13, the baseline procedure (stop the feed, run the aggregator once with `--capture-baseline 20` while the room is empty, confirm the JSON, restart the feed), and the observation protocol: 3–5 people, note entry/exit and device-off/on times, ask the spec's questions, record line-out only, keep an incident log, collect `logs/session-*.jsonl`.

- [ ] **Step 2: Write the signage**

Use this copy, then tune the tone with the artist:

```text
THE CHOIR

This room listens to the radio signals that phones, watches, and earbuds
broadcast. It counts signals, never people. It does not record audio,
content, or identities, and nothing leaves this room.

As devices enter, they add voices to the choir and a shadow to its sound.
Turn a device off and listen: the shadow thins, and the room becomes clearer.
```

Add a short footer: "No cameras. No Wi-Fi association. No cloud. Anonymous broadcast metadata only."

- [ ] **Step 3: Write the recording script**

Use `ffmpeg -f avfoundation -i "none:<device>" -t <duration> -ac 2 -ar 48000 <out>`; print the resolved command and the selected device before recording. Refuse to run if the device string contains `default` or a known microphone name. `bash -n` must pass.

- [ ] **Step 4: Verify the docs and update PLAN.md**

Run: `bash -n scripts/record-lineout.sh` and `scripts/record-lineout.sh --help`.
Expected: syntax OK; help lists `--device`, `--out`, `--duration`.

Walk the runbook once on the bench; fix any command that does not match the actual paths. Add the installation phase and its status to `PLAN.md`.

- [ ] **Step 5: Commit**

```bash
git add docs/RUNBOOK.md docs/SIGNAGE.md scripts/record-lineout.sh PLAN.md
git commit -m "docs: installation runbook, signage, and line-out recording"
```

---

### Task 13: Bench calibration and the multi-hour run

**Files:**
- Modify: `BENCH.md`
- Modify: `PLAN.md`

**Interfaces:**
- Consumes: everything above.
- Produces: the evidence that the first ongoing run works, plus the tuned `RSSI_FLOOR`, baseline, and sound balance.

- [ ] **Step 1: Calibrate the room-scale gate**

With the room empty, then with 1, 3, and 5 people, record `density` at `--rssi-floor -70`, `-75`, `-80`, and `-85` for 30 s each. Choose the floor where the room's people move density and the building's devices fade. Record the table and the chosen value in `BENCH.md`; set `RSSI_FLOOR` in `/etc/presence.env`.

- [ ] **Step 2: Capture the baseline and prove the delta**

With the room empty, run the baseline capture, confirm `purity ≈ 1.0`, then add one phone: purity must fall; remove it: purity must recover slowly over ~10–30 s. Record the numbers. If the baseline room does not read clean, fix the baseline or the gate before the run.

- [ ] **Step 3: Verify the full chain with live sensors**

Confirm the Max device follows live sensors (not just the sender): clean at baseline, voices on arrival, shadow on proximity/density, deactivation recovery, dry fallback when the feed stops. Confirm the visual matches the audio. Record the OSC addresses and observed values.

- [ ] **Step 4: Run the multi-hour session**

Run for at least 2–3 hours with 3–5 people entering and leaving, on the private LAN from Task 10 (no gallery router). Record line-out audio, session JSONL, incident notes, and consented questionnaire/interview notes. Observe: do people notice the shadow, experiment with deactivation, understand what is sensed, and find the clean state rewarding? Does the sound hold up for people entering at different times? Does the rig survive?

- [ ] **Step 5: Record evidence and iterate**

Write the results, incidents, and tuning changes into `BENCH.md`; update `PLAN.md` with the next slice. If the mapping or signage needs changes, make them as small follow-up tasks and re-run the relevant checks.

```bash
git add BENCH.md PLAN.md
git commit -m "bench: first multi-hour Choir run evidence"
```

---

## Self-Review

**Spec coverage**

- §1 intent/ethics → Global Constraints; Tasks 7 (aggregate visual), 12 (signage).
- §2 goals/non-goals → Tasks 2–13; CDJ explicitly deferred.
- §3 constraints → Global Constraints; Tasks 10–13 (private LAN, reliability, run).
- §4 approach B (Choir) → Tasks 5, 6, 9.
- §5.1 journey → Tasks 5, 7, 9, 13.
- §5.2 mapping table → Task 5 formulas; `band_balance` → `color`, `rf_warmth`/`wifi_aps`/`wifi_busy` → `texture` + raw OSC, `surveillance_*` unused.
- §5.2b baseline/gating/room-level → Tasks 2, 3, 4, 13.
- §5.3 sound design → Tasks 5, 9.
- §5.4 visual/signage → Tasks 7, 12.
- §5.5 ethics → Global Constraints; Tasks 7, 12.
- §5.6 architecture/reliability → Tasks 3, 4, 6–11 (including the private LAN in Task 10 and systemd in Task 11).
- §5.7 evaluation → Tasks 8, 12, 13.
- §5.8 CDJ later → Plan defaults; not built.
- §6 risks → Review Focus; Tasks 3, 9, 10, 11.
- §7 builder work → all tasks.
- §8 decisions → Global Constraints; Tasks 2–4.

**Type consistency:** `PurityBaseline(density, churn, proximity, captured_at, sample_count)` is used identically in Tasks 1, 2, 4, 5. `SoundState` fields in Task 5 match the OSC addresses in Task 6 and the Max inputs in Task 9. `VisualState.to_dict()` keys match the page in Task 7. `SessionLogger` record kinds match Task 8. The private LAN addresses (`192.168.50.1` Mac, `192.168.50.2` Pi) are identical in Tasks 10–13.

**Review Focus check:** baseline (Task 2), edge devices (Tasks 3, 13), sensor dropout (Tasks 3, 11), OSC loss (Tasks 9, 11), operator recovery (Tasks 10, 11, 12). Each has a test or a named manual check.

**Proportion:** the Python tasks carry the tests; the Max/Ableton, network, and systemd tasks are manual acceptance checks because they cannot be unit-tested in this repo. The plan does not transcribe the audio graph, the router UI, or the HTML.

## Execution Handoff

Plan complete and saved to `docs/superpowers/plans/2026-12-07-installation-implementation.md`. Please review it. Which execution approach would you prefer?

- **Subagent-driven** — a fresh subagent implements each task and a fresh reviewer checks it before the next one starts. Best for Tasks 1–8, where the modules share interfaces and a baseline/purity mistake would invalidate the run.
- **Native** — I implement every task in this session, then one fresh reviewer checks the branch. Fastest, but the Max/Ableton and systemd steps still need your hands and ears.

For this plan I recommend **subagent-driven for Tasks 1–8, then native/human for Tasks 9–13**: the Python interfaces are precise enough to delegate, while the audio build, the private LAN, and the multi-hour run need your listening, your hardware, and the physical rig.

Does the plan capture what you want, and which approach should we use?
