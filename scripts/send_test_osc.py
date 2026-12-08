#!/usr/bin/env python3
"""Send canned derived-sound OSC scenarios to the Max patch / instrument.

Usage:
    python scripts/send_test_osc.py --scenario arrive
    python scripts/send_test_osc.py --scenario all --host 127.0.0.1 --port 9090

Scenarios: clean, arrive, shadow, deactivate, or all (the four, in order).
"""
from __future__ import annotations

import argparse
import time

from pythonosc.udp_client import SimpleUDPClient

from presence.osc_test import SCENARIOS, build_scenario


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
    args = parser.parse_args()

    names = list(SCENARIOS) if args.scenario == "all" else [args.scenario]
    client = SimpleUDPClient(args.host, args.port)
    print(f"sending OSC -> {args.host}:{args.port}")

    for name in names:
        print(f"[{name}]")
        for address, value in build_scenario(name):
            client.send_message(address, value)
            print(f"  {address} {value}")
            time.sleep(args.delay)


if __name__ == "__main__":
    main()
