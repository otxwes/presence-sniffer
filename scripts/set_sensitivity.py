#!/usr/bin/env python3
"""Send a live /sensitivity value to the installation control port.

Usage:
    python scripts/set_sensitivity.py 2.0
    python scripts/set_sensitivity.py 0.5 --host 192.168.50.2 --port 9091
"""
from __future__ import annotations

import argparse

from pythonosc.udp_client import SimpleUDPClient


def main() -> None:
    parser = argparse.ArgumentParser(description="set live sensitivity on the aggregator")
    parser.add_argument("value", type=float, help="sensitivity factor 0.25-4.0")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=9091)
    args = parser.parse_args()

    client = SimpleUDPClient(args.host, args.port)
    client.send_message("/sensitivity", args.value)
    print(f"sensitivity {args.value} -> {args.host}:{args.port}")


if __name__ == "__main__":
    main()
