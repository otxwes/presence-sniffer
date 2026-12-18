#!/usr/bin/env python3
"""Send canned derived-sound OSC scenarios to the Max patch / instrument.

Usage:
    python scripts/send_test_osc.py --scenario arrive
    python scripts/send_test_osc.py --scenario all --host 127.0.0.1 --port 9090
    python scripts/send_test_osc.py --scenario all --delay 0.2 --hold 10

Scenarios: clean, arrive, shadow, deactivate, or all (the four, in order).
"""
from __future__ import annotations

import argparse
import time

from pythonosc.udp_client import SimpleUDPClient

from presence.osc_test import SCENARIOS, build_scenario


def send_scenario(client, name: str, *, delay: float, hold: float = 0.0,
                  sleep=time.sleep, clock=time.monotonic, echo=print) -> None:
    """Send one scenario; when hold > 0, resend until it has lasted that long."""
    pairs = build_scenario(name)
    echo(f"[{name}]")
    started = clock()
    first_pass = True
    while True:
        for address, value in pairs:
            client.send_message(address, value)
            if first_pass:
                echo(f"  {address} {value}")
            sleep(delay)
        first_pass = False
        if hold <= 0 or clock() - started >= hold:
            break


def main() -> None:
    parser = argparse.ArgumentParser(description="send test OSC sound scenarios")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=9090)
    parser.add_argument(
        "--scenario",
        default="arrive",
        choices=[*SCENARIOS, "all"],
        help="scenario to send (all = every scenario in order)",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=0.1,
        metavar="SECONDS",
        help="pause between individual OSC messages",
    )
    parser.add_argument(
        "--hold",
        type=float,
        default=0.0,
        metavar="SECONDS",
        help="keep each scenario active at least this long, resending messages "
             "to keep the Max watchdog alive (0 = one pass)",
    )
    args = parser.parse_args()
    if args.hold > 0 and args.delay <= 0:
        parser.error("--delay must be > 0 when --hold is used")

    names = list(SCENARIOS) if args.scenario == "all" else [args.scenario]
    client = SimpleUDPClient(args.host, args.port)
    print(f"sending OSC -> {args.host}:{args.port}")

    for name in names:
        send_scenario(client, name, delay=args.delay, hold=args.hold)


if __name__ == "__main__":
    main()
