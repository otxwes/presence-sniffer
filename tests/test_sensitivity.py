import asyncio
import json

import pytest

from presence.baseline import PurityBaseline
from presence.bus import EventBus
from presence.events import PresenceSnapshot
from presence.purity import PurityCalculator
from presence.sensitivity import (
    DEFAULT_SENSITIVITY,
    MAX_SENSITIVITY,
    MIN_SENSITIVITY,
    clamp_sensitivity,
    load_sensitivity,
    resolve_sensitivity,
    save_sensitivity,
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
    snap = PresenceSnapshot(density=40, churn=0.35, proximity=0.44)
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
