"""Unit tests for the purity baseline model and its JSON persistence."""
import asyncio
import json
import time

import pytest

from presence.baseline import (
    DEFAULT_BASELINE_PATH,
    BaselineAccumulator,
    PurityBaseline,
    capture_baseline,
    load_baseline,
    save_baseline,
)
from presence.bus import EventBus
from presence.events import PresenceSnapshot


def test_purity_baseline_fields_default_to_zero():
    b = PurityBaseline()
    assert (b.density, b.churn, b.proximity, b.captured_at, b.sample_count) == (
        0.0, 0.0, 0.0, 0.0, 0)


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


def test_baseline_accumulator_empty_returns_zeroes():
    before = time.time()
    b = BaselineAccumulator().result()
    after = time.time()
    assert (b.density, b.churn, b.proximity) == (0.0, 0.0, 0.0)
    assert b.sample_count == 0
    assert before <= b.captured_at <= after


def test_baseline_accumulator_single_sample():
    acc = BaselineAccumulator()
    acc.add(PresenceSnapshot(density=7, churn=0.4, proximity=0.6))
    b = acc.result()
    assert (b.density, b.churn, b.proximity) == (7, 0.4, 0.6)
    assert b.sample_count == 1


def test_load_baseline_rejects_bad_shapes_and_values(tmp_path):
    cases = {
        "array.json": [],
        "not_object.json": "not a dict",
        "missing_fields.json": {"density": 1.0},
        "boolean.json": {
            "density": True, "churn": 0.1, "proximity": 0.2,
            "captured_at": 1.0, "sample_count": 1,
        },
        "non_numeric.json": {
            "density": "1", "churn": 0.1, "proximity": 0.2,
            "captured_at": 1.0, "sample_count": 1,
        },
        "negative.json": {
            "density": -1, "churn": 0.1, "proximity": 0.2,
            "captured_at": 1.0, "sample_count": 1,
        },
        "garbage.json": "{not json",
    }
    for name, payload in cases.items():
        path = tmp_path / name
        path.write_text(payload if isinstance(payload, str) else json.dumps(payload))
        assert load_baseline(path) is None, name


def test_save_baseline_creates_parent_directories(tmp_path):
    path = tmp_path / "nested" / "dir" / "baseline.json"
    b = PurityBaseline(density=1, churn=0.1, proximity=0.2,
                       captured_at=5.0, sample_count=2)
    save_baseline(b, path)
    assert path.is_file()
    assert json.loads(path.read_text()) == b.to_dict()


def test_from_dict_rejects_boolean_and_negative():
    good = {
        "density": 1.0, "churn": 0.1, "proximity": 0.2,
        "captured_at": 1.0, "sample_count": 1,
    }
    PurityBaseline.from_dict(good)  # sanity: valid shape accepted
    for key in ("density", "churn", "proximity", "captured_at", "sample_count"):
        with pytest.raises((TypeError, ValueError)):
            PurityBaseline.from_dict({**good, key: True})
        with pytest.raises((TypeError, ValueError)):
            PurityBaseline.from_dict({**good, key: -1})


def test_default_baseline_path_is_repo_relative():
    from pathlib import Path

    assert DEFAULT_BASELINE_PATH == Path("state/baseline.json")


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
