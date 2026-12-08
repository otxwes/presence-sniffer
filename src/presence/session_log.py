"""JSONL session log: append aggregate states to a per-run file.

The installation runs unattended, so one file per process captures the
snapshot / purity / sound lanes for later review. Records hold only the
downstream aggregate values from ``to_dict()`` — no identifiers or content.

    {"kind": "snapshot", "ts": ..., "density": ...}
    {"kind": "purity", "ts": ..., "purity": ...}
    {"kind": "sound", "ts": ..., "voice_count": ...}
"""
from __future__ import annotations

import json
import time
from pathlib import Path


class SessionLogger:
    """Subscribe directly to the bus; each call appends one flushed JSON line."""

    def __init__(self, log_dir: str | Path, clock=time.time) -> None:
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        stamp = time.strftime("%Y%m%d-%H%M%S", time.localtime(clock()))
        self.path = self.log_dir / f"session-{stamp}.jsonl"
        self._file = self.path.open("a", encoding="utf-8")
        self._closed = False

    def _write(self, kind: str, payload: dict) -> None:
        if self._closed:
            return
        record = {"kind": kind, **payload}
        self._file.write(json.dumps(record, separators=(",", ":")) + "\n")
        self._file.flush()

    async def on_snapshot(self, snap) -> None:
        self._write("snapshot", snap.to_dict())

    async def on_purity(self, score) -> None:
        self._write("purity", score.to_dict())

    async def on_sound(self, state) -> None:
        self._write("sound", state.to_dict())

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        self._file.close()


__all__ = ["SessionLogger"]
