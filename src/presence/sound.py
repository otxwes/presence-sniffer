"""Derived sound mapping: presence facts -> control values for the instrument.

The mapper is a pure translation layer between what the room senses and what
the audio system plays. It never touches audio and never sees identities:

    density / churn / proximity   -> voice count, brightness, articulation
    band balance                  -> stereo color
    purity + environment          -> shadow, dry-wet, texture

"Environment = character, presence = amount": interference casts the shadow
(how much of the room is masked), while RF warmth / Wi-Fi activity color the
texture. Values are smoothed so the instrument moves like a room, not a sensor.
"""
from __future__ import annotations

import math
import time
from dataclasses import dataclass

from .baseline import PurityBaseline
from .bus import EventBus
from .events import PresenceSnapshot
from .purity import PurityScore
from .sensitivity import DEFAULT_SENSITIVITY, clamp_sensitivity

VOICE_CAP = 8
DEVICES_PER_VOICE = 2.0
BRIGHTNESS_DELTA_FULL = 0.5
CHURN_ARTICULATION_THRESHOLD = 0.25
ARTICULATION_MIN_INTERVAL = 0.25
BUSY_FULL = 50.0
APS_FULL = 20.0

BRIGHTNESS_TAU = 1.0
COLOR_TAU = 2.0


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


@dataclass(slots=True)
class SoundState:
    """One tick of derived control values published on the ``sound`` channel."""

    ts: float
    voice_count: int = 0
    brightness: float = 0.0
    articulation: float = 0.0
    shadow: float = 0.0
    texture: float = 0.0
    color: float = 0.0
    dry_wet: float = 0.0

    def to_dict(self) -> dict:
        return {
            "ts": self.ts,
            "voice_count": self.voice_count,
            "brightness": round(self.brightness, 3),
            "articulation": round(self.articulation, 3),
            "shadow": round(self.shadow, 3),
            "texture": round(self.texture, 3),
            "color": round(self.color, 3),
            "dry_wet": round(self.dry_wet, 3),
        }


class SoundMapper:
    """Maps snapshots (amount) and purity scores (character) to SoundState.

    ``on_snapshot`` only updates internal targets and the articulation pulse;
    ``on_purity`` publishes exactly one state per purity tick, so the sound
    channel stays in lockstep with the purity lane rather than firing twice.
    """

    def __init__(self, bus: EventBus, baseline: PurityBaseline | None = None,
                 clock=time.time,
                 sensitivity: float = DEFAULT_SENSITIVITY) -> None:
        self._bus = bus
        self._baseline = baseline or PurityBaseline()
        self._clock = clock
        self._sensitivity = clamp_sensitivity(sensitivity)
        self._snapshot = PresenceSnapshot()
        self._voice_count = 0
        self._brightness = 0.0
        self._color = 0.0
        self._articulation = 0.0
        self._last_pulse_ts: float | None = None
        self._last_smooth_ts: float | None = None

    def set_sensitivity(self, value: float) -> float:
        """Update the delta scale live without resetting smoothing."""
        self._sensitivity = clamp_sensitivity(value)
        return self._sensitivity

    async def on_snapshot(self, snap: PresenceSnapshot) -> None:
        now = self._clock()
        self._snapshot = snap
        b = self._baseline
        s = self._sensitivity

        density_delta = max(0.0, snap.density - b.density) * s
        self._voice_count = (
            0 if density_delta < 1
            else min(VOICE_CAP, math.ceil(density_delta / DEVICES_PER_VOICE))
        )

        brightness_tgt = _clamp(
            (snap.proximity - b.proximity) * s / BRIGHTNESS_DELTA_FULL,
            0.0, 1.0)
        color_tgt = _clamp(snap.band_balance, -1.0, 1.0)
        if self._last_smooth_ts is None:
            self._brightness = brightness_tgt
            self._color = color_tgt
        else:
            dt = max(0.0, now - self._last_smooth_ts)
            self._brightness += (brightness_tgt - self._brightness) * (
                1.0 - math.exp(-dt / BRIGHTNESS_TAU))
            self._color += (color_tgt - self._color) * (
                1.0 - math.exp(-dt / COLOR_TAU))
        self._last_smooth_ts = now

        churn_delta = max(0.0, snap.churn - b.churn) * s
        if (
            churn_delta > CHURN_ARTICULATION_THRESHOLD
            and (
                self._last_pulse_ts is None
                or now - self._last_pulse_ts >= ARTICULATION_MIN_INTERVAL
            )
        ):
            self._articulation = 1.0
            self._last_pulse_ts = now
        else:
            self._articulation = 0.0

    async def on_purity(self, score: PurityScore) -> None:
        snap = self._snapshot
        shadow = 1.0 - score.value
        texture = _clamp(
            0.5 * min(snap.wifi_busy / BUSY_FULL, 1.0)
            + 0.3 * min(snap.wifi_aps / APS_FULL, 1.0)
            + 0.2 * snap.rf_warmth,
            0.0, 1.0,
        )
        state = SoundState(
            ts=self._clock(),
            voice_count=self._voice_count,
            brightness=self._brightness,
            articulation=self._articulation,
            shadow=shadow,
            texture=texture,
            color=self._color,
            dry_wet=shadow,
        )
        await self._bus.publish("sound", state)
        self._articulation = 0.0

    def set_baseline(self, baseline: PurityBaseline) -> None:
        """Adopt a new quiet-room reference and restart smoothing."""
        self._baseline = baseline
        self._reset_smoothing()

    def reset(self) -> None:
        """Clear the snapshot and all derived state while keeping the baseline."""
        self._snapshot = PresenceSnapshot()
        self._voice_count = 0
        self._reset_smoothing()

    def _reset_smoothing(self) -> None:
        self._brightness = 0.0
        self._color = 0.0
        self._articulation = 0.0
        self._last_pulse_ts = None
        self._last_smooth_ts = None


__all__ = [
    "APS_FULL",
    "ARTICULATION_MIN_INTERVAL",
    "BRIGHTNESS_DELTA_FULL",
    "BUSY_FULL",
    "CHURN_ARTICULATION_THRESHOLD",
    "DEVICES_PER_VOICE",
    "SoundMapper",
    "SoundState",
    "VOICE_CAP",
]
