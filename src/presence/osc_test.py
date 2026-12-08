"""Canned OSC scenarios for poking the Max patch / instrument by hand.

Each scenario is a fixed-order list of ``(address, value)`` pairs so the
sender and the tests agree on exactly what the room would emit.  The values
are control values, never audio: they mirror what ``SoundMapper`` publishes
on the ``sound`` channel.
"""
from __future__ import annotations

# Fixed send order: one entry per derived sound address from osc_bridge.py.
ADDRESSES = (
    "/voice_count",
    "/voice_brightness",
    "/articulation",
    "/shadow",
    "/texture",
    "/color",
    "/dry_wet",
)

# name -> values in ADDRESSES order
SCENARIOS: dict[str, tuple[int | float, ...]] = {
    "clean": (0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
    "arrive": (3, 0.5, 0.0, 0.25, 0.3, 0.4, 0.25),
    "shadow": (8, 0.9, 0.0, 0.9, 0.85, -0.6, 0.9),
    "deactivate": (0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
}


def build_scenario(name: str) -> list[tuple[str, float | int]]:
    """Return the fixed-order ``(address, value)`` pairs for ``name``."""
    try:
        values = SCENARIOS[name]
    except KeyError:
        known = ", ".join(SCENARIOS)
        raise ValueError(f"unknown scenario {name!r} (choose from {known})") from None
    return [(address, value) for address, value in zip(ADDRESSES, values)]


__all__ = ["ADDRESSES", "SCENARIOS", "build_scenario"]
