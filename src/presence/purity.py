"""Exhibition mode: derive a single /purity lane from PresenceSnapshots.

Concept (visitor-facing): the room's audio is pristine when the RF
environment is clean — clean = baseline, not zero. A room sitting at its
quiet-state baseline is pristine; only the *delta* above that baseline
degrades purity. This is a *presence* incentive, not an identity penalty:
nothing here knows or shows who.

Scoring (each term is the positive delta above the baseline, normalized)
    interference = 0.55*proximity_delta  (closest device dominates audibly)
                 + 0.30*density_delta    (crowd saturation, half-life ramp)
                 + 0.15*churn_delta      (restlessness / new arrivals)
    purity = 1 - interference, smoothed with an asymmetric envelope:
        - fast attack  (0.4s tau)   - walking in degrades immediately
        - slow release (8s tau)     - leaving lets the room *recover*
                                      audibly, rewarding the no-device goal
"""
from __future__ import annotations

import math
import time
from dataclasses import dataclass, field

from .baseline import PurityBaseline
from .events import PresenceSnapshot
from .sensitivity import DEFAULT_SENSITIVITY, clamp_sensitivity

DENSITY_DELTA_SATURATE = 8.0  # density above baseline at which term hits 1.0
CHURN_DELTA_SATURATE = 2.0    # churn above baseline at which term hits 1.0
PROXIMITY_DELTA_SATURATE = 0.5  # proximity above baseline at which term hits 1.0
ATTACK_TAU = 0.4
RELEASE_TAU = 8.0


@dataclass(slots=True)
class PurityScore:
    ts: float = field(default_factory=time.time)
    value: float = 1.0          # 1 pristine .. 0 saturated
    interference: float = 0.0   # the raw inverse, for viz/tuning

    def to_dict(self) -> dict:
        return {"ts": self.ts, "purity": round(self.value, 3),
                "interference": round(self.interference, 3)}


class PurityCalculator:
    """Smoothing + weighting layer over PresenceSnapshot -> PurityScore.

    Deterministic given the same snapshot sequence (clock injected) — same
    pattern as SurveillanceScorer.
    """

    W_PROXIMITY = 0.55
    W_DENSITY = 0.30
    W_CHURN = 0.15

    def __init__(self, clock=time.time,
                 baseline: PurityBaseline | None = None,
                 sensitivity: float = DEFAULT_SENSITIVITY) -> None:
        self._clock = clock
        self._baseline = baseline or PurityBaseline()
        self._sensitivity = clamp_sensitivity(sensitivity)
        self._last_ts: float | None = None
        self._interference_raw = 0.0
        self._interference = 0.0

    def set_sensitivity(self, value: float) -> float:
        """Update the delta scale live without restarting smoothing."""
        self._sensitivity = clamp_sensitivity(value)
        return self._sensitivity

    def set_baseline(self, baseline: PurityBaseline) -> None:
        """Adopt a new quiet-room reference and restart smoothing."""
        self._baseline = baseline
        self._last_ts = None
        self._interference = 0.0

    def _capture_interference(self, snap: PresenceSnapshot) -> float:
        """Pure function: a snapshot -> instantaneous interference 0..1.

        Only the positive delta above the baseline contributes, so a room
        resting at its quiet-state baseline reads as pristine. Sensitivity
        scales those deltas before saturation.
        """
        b = self._baseline
        s = self._sensitivity
        density_term = min(max(0.0, snap.density - b.density) * s
                           / DENSITY_DELTA_SATURATE, 1.0)
        churn_term = min(max(0.0, snap.churn - b.churn) * s
                         / CHURN_DELTA_SATURATE, 1.0)
        proximity_term = min(max(0.0, snap.proximity - b.proximity) * s
                             / PROXIMITY_DELTA_SATURATE, 1.0)
        return max(0.0, min(1.0, (
            self.W_PROXIMITY * proximity_term
            + self.W_DENSITY * density_term
            + self.W_CHURN * churn_term
        )))

    async def on_snapshot(self, snap: PresenceSnapshot, bus) -> None:
        now = self._clock()
        self._interference_raw = self._capture_interference(snap)

        if self._last_ts is None:
            dt = 0.5
        else:
            dt = min(2.0, now - self._last_ts)
        self._last_ts = now

        tau = ATTACK_TAU if self._interference_raw > self._interference else RELEASE_TAU
        target = self._interference_raw
        self._interference = target - (target - self._interference) * math.exp(-dt / tau)

        out = PurityScore(
            ts=now,
            value=max(0.0, min(1.0, 1.0 - self._interference)),
            interference=max(0.0, min(1.0, self._interference)),
        )
        await bus.publish("purity", out)

    def reset(self) -> None:
        """Clear smoothing while keeping the current baseline."""
        self._last_ts = None
        self._interference = 0.0


__all__ = [
    "ATTACK_TAU",
    "CHURN_DELTA_SATURATE",
    "DENSITY_DELTA_SATURATE",
    "PROXIMITY_DELTA_SATURATE",
    "RELEASE_TAU",
    "PurityCalculator",
    "PurityScore",
]
