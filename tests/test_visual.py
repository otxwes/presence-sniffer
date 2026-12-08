"""Unit tests for the V1 visibility meter state and HTTP server."""
import json
import urllib.request

import pytest

from presence.events import PresenceSnapshot
from presence.purity import PurityScore
from presence.visual import VisualServer, VisualState


def test_visual_state_is_fresh_then_stale():
    state = VisualState()
    state.on_snapshot(PresenceSnapshot(density=4, wifi_aps=6, wifi_busy=12.0))
    state.on_purity(PurityScore(value=0.8, interference=0.2))
    fresh = state.to_dict(now=state.updated_at + 1.0)
    assert fresh["stale"] is False
    assert fresh["density"] == 4
    assert fresh["purity"] == pytest.approx(0.8)
    assert state.to_dict(now=state.updated_at + 4.0)["stale"] is True


def test_visual_server_serves_state_and_page():
    state = VisualState()
    state.on_snapshot(PresenceSnapshot(density=2))
    server = VisualServer(state, host="127.0.0.1", port=0)
    port = server.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/state.json") as resp:
            assert json.loads(resp.read())["density"] == 2
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/") as resp:
            html = resp.read().decode()
            assert "signals, not people" in html
            assert 'id="purity-bar"' in html
    finally:
        server.stop()
