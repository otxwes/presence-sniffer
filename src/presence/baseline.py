"""Purity baseline: the room's quiet-state reference and its persistence.

The baseline is a *median* of PresenceSnapshots captured while the room is
known to be quiet (no visitors). Later tasks compare live purity against it so
the installation can tell "empty and clean" from "someone walked in".

Nothing here is identity-aware: it stores three aggregate numbers only.
"""
from __future__ import annotations

import asyncio
import json
import statistics
import time
from dataclasses import dataclass
from pathlib import Path

from .bus import EventBus
from .events import PresenceSnapshot

DEFAULT_BASELINE_PATH = Path("state/baseline.json")

_FIELDS = ("density", "churn", "proximity", "captured_at", "sample_count")


@dataclass(frozen=True, slots=True)
class PurityBaseline:
    """Quiet-room reference values, plus when and from how many samples."""

    density: float = 0.0
    churn: float = 0.0
    proximity: float = 0.0
    captured_at: float = 0.0
    sample_count: int = 0

    def to_dict(self) -> dict:
        return {name: getattr(self, name) for name in _FIELDS}

    @classmethod
    def from_dict(cls, data: dict) -> "PurityBaseline":
        if not isinstance(data, dict):
            raise TypeError(f"baseline must be a dict, got {type(data).__name__}")
        values = {}
        for name in _FIELDS:
            value = data[name]  # KeyError on missing field
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError(f"{name} must be numeric, got {value!r}")
            if value < 0:
                raise ValueError(f"{name} must be non-negative, got {value!r}")
            values[name] = value
        return cls(**values)


class BaselineAccumulator:
    """Collects snapshots and reduces them to a median PurityBaseline."""

    def __init__(self) -> None:
        self._samples: list[tuple[float, float, float]] = []

    def add(self, snap: PresenceSnapshot) -> None:
        self._samples.append((snap.density, snap.churn, snap.proximity))

    def result(self) -> PurityBaseline:
        captured_at = time.time()
        if not self._samples:
            return PurityBaseline(
                density=0.0,
                churn=0.0,
                proximity=0.0,
                captured_at=captured_at,
                sample_count=0,
            )
        return PurityBaseline(
            density=float(statistics.median(s[0] for s in self._samples)),
            churn=float(statistics.median(s[1] for s in self._samples)),
            proximity=float(statistics.median(s[2] for s in self._samples)),
            captured_at=captured_at,
            sample_count=len(self._samples),
        )


async def capture_baseline(bus: EventBus, seconds: float) -> PurityBaseline:
    """Collect ``snapshot`` events for ``seconds`` and reduce to a baseline."""
    acc = BaselineAccumulator()

    async def collect(snap: PresenceSnapshot) -> None:
        acc.add(snap)

    bus.subscribe("snapshot", collect)
    try:
        await asyncio.sleep(seconds)
    finally:
        bus.unsubscribe("snapshot", collect)
    return acc.result()


def save_baseline(baseline: PurityBaseline, path: str | Path) -> None:
    """Write the baseline as indented JSON, creating parent directories."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(baseline.to_dict(), indent=2))


def load_baseline(path: str | Path) -> PurityBaseline | None:
    """Read a baseline, or return None if the file is missing/invalid."""
    try:
        data = json.loads(Path(path).read_text())
        return PurityBaseline.from_dict(data)
    except (OSError, ValueError, TypeError, KeyError, json.JSONDecodeError):
        return None


__all__ = [
    "DEFAULT_BASELINE_PATH",
    "BaselineAccumulator",
    "PurityBaseline",
    "capture_baseline",
    "load_baseline",
    "save_baseline",
]
