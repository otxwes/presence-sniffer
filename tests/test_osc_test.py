"""Unit tests for the OSC test scenarios used to exercise the Max patch."""
from presence.osc_test import build_scenario


def test_test_scenarios_cover_clean_arrive_shadow_deactivate():
    assert build_scenario("clean")[0][0] == "/voice_count"
    assert dict(build_scenario("arrive"))["/voice_count"] > 0
    assert dict(build_scenario("shadow"))["/shadow"] > 0.7
    assert dict(build_scenario("deactivate"))["/voice_count"] == 0
