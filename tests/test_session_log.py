"""Unit tests for the JSONL session logger."""
import asyncio
import json
import time

from presence.events import PresenceSnapshot
from presence.purity import PurityScore
from presence.session_log import SessionLogger
from presence.sound import SoundState


def test_session_logger_writes_jsonl_records(tmp_path):
    logger = SessionLogger(tmp_path, clock=lambda: 1_700_000_000.0)
    asyncio.run(logger.on_snapshot(PresenceSnapshot(density=3)))
    asyncio.run(logger.on_purity(PurityScore(value=0.9, interference=0.1)))
    asyncio.run(logger.on_sound(SoundState(ts=1.0, voice_count=2)))
    logger.close()
    lines = [json.loads(line) for line in logger.path.read_text().splitlines()]
    assert [r["kind"] for r in lines] == ["snapshot", "purity", "sound"]
    assert lines[0]["density"] == 3
    assert logger.path.name.startswith("session-") and logger.path.suffix == ".jsonl"


def test_session_logger_close_is_idempotent_and_writes_stop(tmp_path):
    logger = SessionLogger(tmp_path, clock=lambda: 1_700_000_000.0)
    asyncio.run(logger.on_snapshot(PresenceSnapshot(density=1)))
    logger.close()
    logger.close()
    asyncio.run(logger.on_snapshot(PresenceSnapshot(density=2)))
    lines = [json.loads(line) for line in logger.path.read_text().splitlines()]
    assert [r["density"] for r in lines] == [1]


def test_session_logger_filename_uses_clock(tmp_path):
    ts = 1_700_000_000.0
    logger = SessionLogger(tmp_path, clock=lambda: ts)
    logger.close()
    stamp = time.strftime("%Y%m%d-%H%M%S", time.localtime(ts))
    assert logger.path.name == f"session-{stamp}.jsonl"
