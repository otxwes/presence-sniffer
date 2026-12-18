# The Choir — Max for Live Plugin + Live Sensitivity Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the Choir Max for Live audio effect (`voice.maxpat` + `choir_layer.maxpat` + generated `choir_layer.amxd`) and a live Sensitivity control from an on-screen dial in Ableton to the Python mapping on the Pi.

**Architecture:** Python owns sensing, baseline-relative purity, and sound mapping. A new `sensitivity.py` scales baseline-relative deltas in `PurityCalculator`/`SoundMapper`; a small `python-osc` asyncio control listener on UDP 9091 accepts `/sensitivity` and persists it. Max/Ableton owns audio: hand-authored `.maxpat` JSON files (voice abstraction + effect with dry/wet, 8 voices, shadow chain, watchdog) are wrapped into an `.amxd` container by a build script; the Sensitivity `live.dial` sends `/sensitivity` back to the Pi.

**Tech Stack:** Python 3.11, asyncio, python-osc, pytest, Max 9 / Max for Live, Ableton Live 12 Suite.

**Spec:** `docs/superpowers/specs/2026-12-17-choir-layer-max-plugin-design.md`

## Global Constraints

- No new runtime dependencies; use stdlib and existing `python-osc`.
- Sensitivity range `0.25..4.0`, default `1.0`; `1.0` preserves existing mapping behavior.
- Existing 16-address OSC feed protocol is unchanged; installation runs `--no-threat` and never uses `/surveillance_*`.
- OSC feed: Pi → Mac UDP 9090; live control: Max → Pi `192.168.50.2:9091`.
- No `OSC-route` external; use built-in `udpreceive 9090` + `route`.
- `.maxpat` JSON files in `maxforlive/` are the source of truth; the generated `.amxd` is an installed artifact, not committed.
- Every code task ends with the full test suite green and a commit.

## Review Focus

- Sensitivity value arriving over UDP as non-numeric, out-of-range, NaN, or missing: must clamp or ignore without crashing the aggregator or silently resetting to the wrong value.
- Persisted `state/sensitivity.json` missing, corrupt, non-numeric, or bool: startup must fall back to `1.0` without crashing.
- Max patch box/line/outlet integrity: structural tests catch invalid patchlines, wrong outlet counts, missing gate sequences, and missing required objects.
- Watchdog dry fallback: timer/metro/gate wiring must force `dry_wet` to 0 on 3 s silence and let `/dry_wet` take over again on message return.
- Invalid `/sensitivity` control messages and live updates while running: handler ignores invalid input, applies clamped valid values to both calculators, and persists valid updates.

---

### Task 1: Sensitivity module and mapping integration

**Files:**
- Create: `src/presence/sensitivity.py`
- Modify: `src/presence/purity.py`
- Modify: `src/presence/sound.py`
- Test: `tests/test_sensitivity.py`

**Interfaces:**
- Produces in `src/presence/sensitivity.py`:
  - `MIN_SENSITIVITY = 0.25`, `MAX_SENSITIVITY = 4.0`, `DEFAULT_SENSITIVITY = 1.0`
  - `DEFAULT_SENSITIVITY_PATH = Path("state/sensitivity.json")`
  - `clamp_sensitivity(value: float) -> float` — raises `TypeError`/`ValueError` on non-numeric/non-finite input; clamps to range.
  - `load_sensitivity(path: str | Path = DEFAULT_SENSITIVITY_PATH) -> float` — returns default on missing/invalid file; clamps valid numeric values.
  - `save_sensitivity(value: float, path: str | Path = DEFAULT_SENSITIVITY_PATH) -> float` — clamps, writes `{"sensitivity": <value>}` JSON, returns clamped value.
  - `resolve_sensitivity(value: float | None, path: str | Path = DEFAULT_SENSITIVITY_PATH) -> float` — CLI value if not `None`, else file, else default.
- Produces on `PurityCalculator`: `__init__(..., sensitivity: float = DEFAULT_SENSITIVITY)`, `set_sensitivity(value: float) -> float`; scales positive density/churn/proximity deltas by sensitivity before existing saturation constants.
- Produces on `SoundMapper`: `__init__(..., sensitivity: float = DEFAULT_SENSITIVITY)`, `set_sensitivity(value: float) -> float`; scales effective density/proximity/churn deltas before voice count, brightness target, and articulation threshold.

- [ ] **Step 1: Write the failing tests in `tests/test_sensitivity.py`**

```python
import asyncio
import json
import pytest
from presence.baseline import PurityBaseline
from presence.bus import EventBus
from presence.events import PresenceSnapshot
from presence.purity import PurityCalculator
from presence.sensitivity import (
    DEFAULT_SENSITIVITY, MAX_SENSITIVITY, MIN_SENSITIVITY,
    clamp_sensitivity, load_sensitivity, resolve_sensitivity, save_sensitivity,
)
from presence.sound import SoundMapper


def test_clamp_sensitivity_bounds_and_rejects_bad_values():
    assert clamp_sensitivity(0.1) == MIN_SENSITIVITY
    assert clamp_sensitivity(99) == MAX_SENSITIVITY
    assert clamp_sensitivity(2.0) == 2.0
    with pytest.raises(ValueError):
        clamp_sensitivity(float("nan"))
    with pytest.raises((TypeError, ValueError)):
        clamp_sensitivity("bad")


def test_sensitivity_file_roundtrip_and_fallbacks(tmp_path):
    path = tmp_path / "sensitivity.json"
    assert load_sensitivity(path) == DEFAULT_SENSITIVITY
    assert save_sensitivity(2.5, path) == 2.5
    assert json.loads(path.read_text()) == {"sensitivity": 2.5}
    assert load_sensitivity(path) == 2.5
    path.write_text("not json")
    assert load_sensitivity(path) == DEFAULT_SENSITIVITY
    path.write_text('{"sensitivity": true}')
    assert load_sensitivity(path) == DEFAULT_SENSITIVITY
    path.write_text('{"sensitivity": 99}')
    assert load_sensitivity(path) == MAX_SENSITIVITY
    assert save_sensitivity(99, path) == MAX_SENSITIVITY


def test_resolve_sensitivity_prefers_cli_then_file_then_default(tmp_path):
    path = tmp_path / "sensitivity.json"
    assert resolve_sensitivity(None, path) == DEFAULT_SENSITIVITY
    save_sensitivity(2.0, path)
    assert resolve_sensitivity(None, path) == 2.0
    assert resolve_sensitivity(0.5, path) == 0.5
    assert resolve_sensitivity(99, path) == MAX_SENSITIVITY


def test_purity_sensitivity_scales_interference_and_set_is_live():
    baseline = PurityBaseline(density=35, churn=0.2, proximity=0.19)
    snap = PresenceSnapshot(density=40, churn=1.2, proximity=0.69)
    low = PurityCalculator(clock=lambda: 1000.0, baseline=baseline, sensitivity=0.25)
    high = PurityCalculator(clock=lambda: 1000.0, baseline=baseline, sensitivity=2.0)
    expected_low = 0.55 * 0.25 + 0.30 * (5 * 0.25 / 8) + 0.15 * (1 * 0.25 / 2)
    assert low._capture_interference(snap) == pytest.approx(expected_low)
    assert high._capture_interference(snap) == pytest.approx(1.0)
    low._interference = 0.7
    assert low.set_sensitivity(2.0) == 2.0
    assert low._interference == 0.7
    assert low._capture_interference(snap) == pytest.approx(1.0)


def test_sound_sensitivity_scales_voices_brightness_and_articulation():
    baseline = PurityBaseline(density=35, churn=0.2, proximity=0.19)
    snap = PresenceSnapshot(density=40, churn=0.3, proximity=0.44)
    base = SoundMapper(EventBus(), baseline=baseline, sensitivity=1.0)
    high = SoundMapper(EventBus(), baseline=baseline, sensitivity=2.0)
    low = SoundMapper(EventBus(), baseline=baseline, sensitivity=0.25)
    for mapper in (base, high, low):
        asyncio.run(mapper.on_snapshot(snap))
    assert base._voice_count == 3
    assert high._voice_count == 5
    assert low._voice_count == 1
    assert high._brightness == pytest.approx(1.0)
    assert base._brightness == pytest.approx(0.5)
    assert low._brightness == pytest.approx(0.125)
    assert high._articulation == 1.0
    assert base._articulation == 0.0


def test_sound_set_sensitivity_does_not_reset_smoothing():
    mapper = SoundMapper(EventBus(), baseline=PurityBaseline(
        density=35, churn=0.2, proximity=0.19))
    mapper._brightness = 0.4
    assert mapper.set_sensitivity(3.0) == 3.0
    assert mapper._brightness == 0.4
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `.venv/bin/python -m pytest tests/test_sensitivity.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'presence.sensitivity'`.

- [ ] **Step 3: Implement `sensitivity.py` and wire scaling into `purity.py` and `sound.py`**

Implement the signatures above. `PurityCalculator._capture_interference` multiplies each positive delta by `self._sensitivity` before dividing by `DENSITY_DELTA_SATURATE`/`CHURN_DELTA_SATURATE`/`PROXIMITY_DELTA_SATURATE`. `SoundMapper.on_snapshot` uses `effective_density = max(0.0, snap.density - b.density) * s`, `effective_proximity = (snap.proximity - b.proximity) * s`, `effective_churn = max(0.0, snap.churn - b.churn) * s`, then keeps existing voice/brightness/articulation logic. `set_sensitivity` stores the clamped value without resetting smoothing or baseline.

- [ ] **Step 4: Run tests to verify they pass**

Run: `.venv/bin/python -m pytest tests/test_sensitivity.py -v` and `.venv/bin/python -m pytest -q`
Expected: all tests pass (existing 98 + new).

- [ ] **Step 5: Commit**

```bash
git add src/presence/sensitivity.py src/presence/purity.py src/presence/sound.py tests/test_sensitivity.py
git commit -m "feat: live sensitivity scaling for purity and sound mapping"
```

---

### Task 2: OSC control listener, aggregator wiring, helper script

**Files:**
- Create: `src/presence/control.py`
- Modify: `src/presence/aggregator.py`
- Create: `scripts/set_sensitivity.py`
- Test: `tests/test_control.py`

**Interfaces:**
- Consumes: `clamp_sensitivity`, `resolve_sensitivity`, `save_sensitivity` from Task 1; `PurityCalculator.set_sensitivity`, `SoundMapper.set_sensitivity`.
- Produces: `SensitivityControl(on_sensitivity: Callable[[float], None], host: str = "0.0.0.0", port: int = 9091)` with `async start() -> int` (returns bound port), `stop() -> None`; maps OSC `/sensitivity` and ignores empty/invalid/non-finite args.
- Produces aggregator CLI args: `--sensitivity FLOAT` (default `None`), `--sensitivity-file PATH` (default `state/sensitivity.json`), `--control-port INT` (default `9091`, `0` disables).
- Produces `scripts/set_sensitivity.py VALUE [--host 127.0.0.1] [--port 9091]` sending `/sensitivity` via `SimpleUDPClient`.

- [ ] **Step 1: Write failing tests in `tests/test_control.py`**

```python
import asyncio
from pythonosc.udp_client import SimpleUDPClient
from presence.control import SensitivityControl


def test_control_server_forwards_clamped_sensitivity():
    async def scenario():
        received = []
        ctrl = SensitivityControl(received.append, host="127.0.0.1", port=0)
        port = await ctrl.start()
        client = SimpleUDPClient("127.0.0.1", port)
        client.send_message("/sensitivity", 2.5)
        await asyncio.sleep(0.05)
        client.send_message("/sensitivity", 99.0)
        await asyncio.sleep(0.05)
        client.send_message("/sensitivity", 0.01)
        await asyncio.sleep(0.05)
        ctrl.stop()
        return received

    assert asyncio.run(scenario()) == [2.5, 4.0, 0.25]


def test_control_server_ignores_invalid_or_missing_values():
    async def scenario():
        received = []
        ctrl = SensitivityControl(received.append, host="127.0.0.1", port=0)
        port = await ctrl.start()
        client = SimpleUDPClient("127.0.0.1", port)
        client.send_message("/sensitivity", "bad")
        await asyncio.sleep(0.05)
        client.send_message("/sensitivity", float("nan"))
        await asyncio.sleep(0.05)
        client.send_message("/other", 1.0)
        await asyncio.sleep(0.05)
        ctrl.stop()
        return received

    assert asyncio.run(scenario()) == []
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `.venv/bin/python -m pytest tests/test_control.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'presence.control'`.

- [ ] **Step 3: Implement `control.py`, aggregator wiring, and `scripts/set_sensitivity.py`**

In `control.py`, use `pythonosc.dispatcher.Dispatcher` and `pythonosc.osc_server.AsyncIOOSCUDPServer`; `start()` creates the datagram endpoint with the running loop via `create_serve_endpoint()` and returns the bound port; `stop()` closes the transport. Handler rejects empty args, bools, non-numeric, and non-finite values, clamps valid values, and calls the callback.

In `aggregator.py`, after baseline resolution resolve the initial sensitivity with `resolve_sensitivity(args.sensitivity, args.sensitivity_file)`, pass it to both calculators, print `[sensitivity] <value>`, start `SensitivityControl` after `sound` exists when `args.control_port != 0` (catch `OSError`, log warning, continue), and stop it during shutdown. The callback applies `purity.set_sensitivity(value)` and `sound.set_sensitivity(value)`, calls `save_sensitivity(value, args.sensitivity_file)` (catch `OSError`, warn), and prints `[sensitivity] <value>`. `scripts/set_sensitivity.py` parses positional value plus `--host`/`--port` and sends `/sensitivity`.

- [ ] **Step 4: Run tests and a live smoke check**

Run: `.venv/bin/python -m pytest tests/test_control.py tests/test_sensitivity.py -v` and `.venv/bin/python -m pytest -q`
Expected: all pass.

Run a short simulator with control listener on an ephemeral port and send a value:
```bash
.venv/bin/python -m presence.aggregator --simulator --control-port 9191 &
sleep 2
.venv/bin/python scripts/set_sensitivity.py 2.0 --port 9191
sleep 1
kill %1
```
Expected: stderr shows `[sensitivity] 1.0` at startup and `[sensitivity] 2.0` after the send; `state/sensitivity.json` contains `{"sensitivity": 2.0}`.

- [ ] **Step 5: Commit**

```bash
git add src/presence/control.py src/presence/aggregator.py scripts/set_sensitivity.py tests/test_control.py
git commit -m "feat: live OSC sensitivity control listener and aggregator wiring"
```

---

### Task 3: Max patches, `.amxd` builder, and structural tests

**Files:**
- Create: `maxforlive/voice.maxpat`
- Create: `maxforlive/choir_layer.maxpat`
- Create: `scripts/build_max_amxd.py`
- Test: `tests/test_maxplugin.py`
- Modify: `.gitignore` (ignore generated `maxforlive/*.amxd`)

**Interfaces:**
- Consumes: OSC addresses from `osc_bridge.py`; design details in `docs/superpowers/specs/2026-12-17-choir-layer-max-plugin-design.md`.
- Produces: `build_max_amxd.wrap_maxpat(maxpat: dict) -> bytes` returning the plain `ampf` container (`ampf` + uint32 4 + `aaaa` + `meta` + uint32 4 + uint32 0 + `ptch` + uint32 len + JSON); `build_amxd(maxpat_path, output_path) -> Path`; CLI `--check` and `--install`.

- [ ] **Step 1: Write failing structural tests in `tests/test_maxplugin.py`**

Tests must verify:
- `voice.maxpat` parses, has unique ids, every patchline references an existing box and valid outlet/inlet indices, and contains `in 1`, `in~ 2`, `out~ 1`, `thispoly~`, `mtof`, exactly two `cycle~`, `line~`, `select 1 0`, message boxes `1 2500` and `0 5000`, note message boxes `50 53 55 57 60 62 65 67`, and a `*~ 0.1` per-voice gain.
- `choir_layer.maxpat` parses, has unique ids, all patchlines valid, and contains `plugin~ 2`, `plugout~ 2`, `udpreceive 9090`, `poly~ voice 8`, a `route` whose arguments are the exact 16 addresses in order, `select 0 1 2 3 4 5 6 7 8` with 9 gate message boxes each containing 8 `target N` pairs, `onepole~`, two `overdrive~`, two `comb~`, two `tanh~`, two `clip~ -0.9 0.9`, `noise~`, four `live.dial` objects named `voice_level` (0..1 init 1), `shadow_level` (0..1 init 1), `master` (0..1 init 0.9), `sensitivity` (0.25..4 init 1), a `live.toggle` status, `live.thisdevice`, `prepend /sensitivity`, `udpsend 192.168.50.2 9091`, watchdog objects `metro 500`, `timer`, `> 3000`, `select 1`, and gate `f 0`.
- No box text contains `OSC-route`.
- `wrap_maxpat` produces the expected header/chunks and round-trips the patcher JSON.

- [ ] **Step 2: Run tests to verify they fail**

Run: `.venv/bin/python -m pytest tests/test_maxplugin.py -v`
Expected: FAIL because the patch files and builder do not exist.

- [ ] **Step 3: Author `voice.maxpat` and `choir_layer.maxpat` JSON**

Use the exact Max object shapes verified from the bundled Max 9 docs/factory devices (`plugin~ 2`/`plugout~ 2`: 2 inlets/2 signal outlets; `udpreceive`: 1 in/1 out; `udpsend`: 1 in/0 out; `route` with 16 symbol args: 1 inlet/17 outlets; `select` with N args: 1 inlet/N+1 outlets; `comb~`: 5 inlets/1 signal outlet; `line~`: 2 inlets/2 outlets; `scale`: 6 inlets/1 outlet; `live.dial`: 1 inlet/2 outlets; `live.toggle`: 1 inlet/1 outlet; `live.thisdevice`: 1 inlet/3 outlets). Implement the design in the spec:
- `voice.maxpat`: fixed note by `thispoly~` index → `select 1..8` → notes → `mtof` → `sig~` → `+~` with `in~ 2` drift → two `cycle~` (second detuned `+~ 0.1`) → sum → `*~` envelope (`line~` 2500 ms attack / 5000 ms release from `select 1 0` on `in 1`) → `*~ 0.1` → `out~ 1`.
- `choir_layer.maxpat`: full audio graph and OSC/watchdog/sensitivity wiring as specified in the design doc; Sensitivity dial → `prepend /sensitivity` → `udpsend 192.168.50.2 9091`, with `live.thisdevice` → dial bang for load-time sync.

- [ ] **Step 4: Implement `scripts/build_max_amxd.py` and run structural tests**

`wrap_maxpat` serializes the patcher JSON with `json.dumps(..., indent="\t")` (or compact) and prepends the exact `ampf`/`aaaa`/`meta`/`ptch` container. `--check` builds to a temp file and verifies round-trip; `--install` copies `choir_layer.amxd` and `voice.maxpat` to the Ableton User Library device folder and copies `voice.maxpat` to `~/Documents/Max 9/Library/`.

Run: `.venv/bin/python -m pytest tests/test_maxplugin.py -v`, `.venv/bin/python scripts/build_max_amxd.py --check`, and `.venv/bin/python -m pytest -q`
Expected: all pass.

- [ ] **Step 5: Commit**

```bash
git add maxforlive/voice.maxpat maxforlive/choir_layer.maxpat scripts/build_max_amxd.py tests/test_maxplugin.py .gitignore
git commit -m "feat: Max for Live choir layer patches, amxd builder, structural tests"
```

---

### Task 4: Install, documentation, and end-to-end verification

**Files:**
- Modify: `docs/ABLETON.md`
- Modify: `maxforlive/README.md`
- Modify: `docs/RUNBOOK.md`
- Modify: `PLAN.md` (progress note for Task 9 / sensitivity)

- [ ] **Step 1: Update docs**

Document the built files, `build_max_amxd.py --install`, the Sensitivity dial/control path (`/sensitivity` → UDP 9091, persisted in `state/sensitivity.json`, bench override), `udpreceive`+`route` (no `OSC-route`), and the updated verification steps. Add a sensitivity calibration note to the runbook.

- [ ] **Step 2: Install the device and run full verification**

Run:
```bash
.venv/bin/python scripts/build_max_amxd.py --install
.venv/bin/python -m pytest -q
```
Expected: all tests pass; `choir_layer.amxd` + `voice.maxpat` installed in the User Library and `voice.maxpat` in `~/Documents/Max 9/Library/`.

Manual checks (record results; listening acceptance is the user's):
- Open `maxforlive/choir_layer.maxpat` in Max 9 / load the installed device in Ableton; confirm no object errors.
- Run `.venv/bin/python scripts/send_test_osc.py --scenario all --delay 3`; confirm clean → voices → shadow → clean, dry fallback/status after 3 s silence, and no clipping.
- With the simulator/aggregator running, confirm the Sensitivity dial changes the mapped voice count/shadow live and persists to `state/sensitivity.json`.

- [ ] **Step 3: Commit**

```bash
git add docs/ABLETON.md maxforlive/README.md docs/RUNBOOK.md PLAN.md
git commit -m "docs: Max for Live choir plugin and live sensitivity guide"
```
