"""Unit tests for room-scale RSSI gating and stale environment decay."""
import asyncio
import time

import pytest

from presence.aggregator import Aggregator, wire_threat_lane
from presence.bus import EventBus
from presence.events import PresenceEvent
from presence.sensors.rf_sensor import RfReading
from presence.sensors.wifi_env import WifiEnvironment


def test_rssi_floor_excludes_far_devices():
    agg = Aggregator(EventBus(), rssi_floor=-80.0)
    asyncio.run(agg.on_event(PresenceEvent("far", "ble", rssi=-90)))
    asyncio.run(agg.on_event(PresenceEvent("near", "ble", rssi=-60)))
    snap = agg._make_snapshot()
    assert snap.density == 1
    assert snap.proximity == pytest.approx(PresenceEvent("x", "ble", rssi=-60).proximity)


def test_threat_lane_can_be_disabled_for_the_installation():
    bus = EventBus()
    sent = []

    class FakeOsc:
        async def on_threat(self, threat):
            sent.append(threat)

    wire_threat_lane(bus, FakeOsc(), enabled=False)
    asyncio.run(bus.publish("threat", object()))
    assert sent == []


def test_threat_lane_forwards_when_enabled():
    bus = EventBus()
    sent = []

    class FakeOsc:
        async def on_threat(self, threat):
            sent.append(threat)

    wire_threat_lane(bus, FakeOsc(), enabled=True)
    payload = object()
    asyncio.run(bus.publish("threat", payload))
    assert sent == [payload]


def test_environment_and_rf_decay_when_stale():
    agg = Aggregator(EventBus())
    now = time.time()
    asyncio.run(agg.on_environment(WifiEnvironment(ts=now, aps=8, busy=20.0)))
    asyncio.run(agg.on_rf(RfReading(ts=now, warmth=0.5, floor=-90, peak=-60, occupancy=0.1)))
    fresh = agg._make_snapshot(now=now + 1.0)
    assert (fresh.wifi_aps, fresh.rf_warmth) == (8, 0.5)
    stale = agg._make_snapshot(now=now + 11.0)
    assert (stale.wifi_aps, stale.wifi_busy, stale.rf_warmth) == (0, 0.0, 0.0)
