"""Live sensitivity: scale baseline-relative presence deltas.

Sensitivity multiplies positive deltas above the quiet-room baseline before
the purity and sound mappings saturate. 1.0 preserves the original mapping;
higher values make fewer devices feel strong, lower values make them subtler.
The value can be changed live over OSC and is persisted between feed restarts.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

MIN_SENSITIVITY = 0.25
MAX_SENSITIVITY = 4.0
DEFAULT_SENSITIVITY = 1.0
DEFAULT_SENSITIVITY_PATH = Path("state/sensitivity.json")


def clamp_sensitivity(value: float) -> float:
    """Clamp a numeric sensitivity into the supported range.

    Non-numeric and non-finite inputs raise rather than silently choosing a
    value; callers that read untrusted input (files, OSC) catch and default.
    """
    v = float(value)
    if not math.isfinite(v):
        raise ValueError("sensitivity must be finite")
    return max(MIN_SENSITIVITY, min(MAX_SENSITIVITY, v))


def load_sensitivity(path: str | Path = DEFAULT_SENSITIVITY_PATH) -> float:
    """Read a persisted sensitivity, falling back to the default on error."""
    try:
        data = json.loads(Path(path).read_text())
    except (OSError, ValueError, json.JSONDecodeError):
        return DEFAULT_SENSITIVITY
    if not isinstance(data, dict):
        return DEFAULT_SENSITIVITY
    value = data.get("sensitivity")
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return DEFAULT_SENSITIVITY
    try:
        return clamp_sensitivity(value)
    except (TypeError, ValueError):
        return DEFAULT_SENSITIVITY


def save_sensitivity(
    value: float, path: str | Path = DEFAULT_SENSITIVITY_PATH
) -> float:
    """Persist a clamped sensitivity and return the stored value."""
    clamped = clamp_sensitivity(value)
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps({"sensitivity": clamped}, indent=2))
    return clamped


def resolve_sensitivity(
    value: float | None, path: str | Path = DEFAULT_SENSITIVITY_PATH
) -> float:
    """Initial sensitivity: explicit CLI value, else persisted file, else 1.0."""
    if value is not None:
        return clamp_sensitivity(value)
    return load_sensitivity(path)


__all__ = [
    "DEFAULT_SENSITIVITY",
    "DEFAULT_SENSITIVITY_PATH",
    "MAX_SENSITIVITY",
    "MIN_SENSITIVITY",
    "clamp_sensitivity",
    "load_sensitivity",
    "resolve_sensitivity",
    "save_sensitivity",
]
