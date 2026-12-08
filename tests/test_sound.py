"""Unit tests for the derived sensor-to-sound mapping."""
import asyncio

import pytest

from presence.baseline import PurityBaseline
from presence.bus import EventBus
from presence.events import PresenceSnapshot
from presence.purity import PurityScore
from presence.sound import SoundMapper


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
