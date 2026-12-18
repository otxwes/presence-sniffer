import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import send_test_osc  # noqa: E402
from presence.osc_test import build_scenario  # noqa: E402


class FakeClock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t

    def sleep(self, dt):
        self.t += dt


class FakeClient:
    def __init__(self):
        self.sent = []

    def send_message(self, address, value):
        self.sent.append((address, value))


def test_send_scenario_without_hold_sends_one_pass():
    client = FakeClient()
    clock = FakeClock()
    out = []
    send_test_osc.send_scenario(
        client, "arrive", delay=0.1, hold=0.0,
        sleep=clock.sleep, clock=clock, echo=out.append)
    assert client.sent == build_scenario("arrive")
    assert out[0] == "[arrive]"
    assert len(out) == 1 + len(build_scenario("arrive"))


def test_send_scenario_hold_repeats_until_duration():
    client = FakeClient()
    clock = FakeClock()
    out = []
    send_test_osc.send_scenario(
        client, "clean", delay=0.5, hold=4.0,
        sleep=clock.sleep, clock=clock, echo=out.append)
    # One pass is 7 messages * 0.5 s = 3.5 s; a second pass reaches 7.0 s.
    assert len(client.sent) == 14
    assert client.sent[:7] == build_scenario("clean")
    assert client.sent[7:] == build_scenario("clean")
    assert clock.t >= 4.0
    assert out.count("[clean]") == 1
    assert len(out) == 1 + 7
