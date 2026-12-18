"""Aggregator daemon: sensory input -> bus -> normalized PresenceSnapshot stream.

Usage:
    python -m presence.aggregator --simulator --print
"""
from __future__ import annotations

import argparse
import asyncio
import logging
import signal
import sys
import time
from typing import Optional

from .baseline import (
    DEFAULT_BASELINE_PATH,
    PurityBaseline,
    capture_baseline,
    load_baseline,
    save_baseline,
)
from .bus import EventBus
from .control import SensitivityControl
from .events import PresenceEvent, PresenceSnapshot
from .osc_bridge import OscBridge
from .simulator import DeviceSimulator
from .threat import SurveillanceScorer
from .purity import PurityCalculator
from .sensors.rf_sensor import RfReading
from .sensors.wifi_env import WifiEnvironment
from .sensitivity import (
    DEFAULT_SENSITIVITY_PATH,
    resolve_sensitivity,
    save_sensitivity,
)
from .session_log import SessionLogger
from .sound import SoundMapper
from .visual import VisualServer, VisualState

SNAPSHOT_INTERVAL = 0.5  # seconds; feeds audio/viz at 2 Hz
DEFAULT_RSSI_FLOOR = -80.0  # dBm; farther devices are room-scale noise
ENV_STALE_SECONDS = 10.0  # drop ALFA wifi-environment values after this gap
RF_STALE_SECONDS = 10.0  # drop SDR rf_warmth after this gap


class Aggregator:
    """Folds a stream of PresenceEvents into PresenceSnapshots and publishes them."""

    WINDOW_SECONDS = 6.0  # presence window for density/churn

    def __init__(self, bus: EventBus, print_events: bool = False,
                 rssi_floor: float = DEFAULT_RSSI_FLOOR) -> None:
        self.bus = bus
        self.print_events = print_events
        self.rssi_floor = rssi_floor
        self._seen: dict[str, PresenceEvent] = {}
        self._arrivals: list[float] = []
        self._latest: PresenceSnapshot = PresenceSnapshot()
        self._wifi_aps: int = 0
        self._wifi_busy: float = 0.0
        self._rf_warmth: float = 0.0
        self._env_ts: float = 0.0
        self._rf_ts: float = 0.0

    async def on_event(self, event: PresenceEvent) -> None:
        if event.rssi < self.rssi_floor:
            return
        prev = self._seen.get(event.device_id)
        if prev is None:
            self._arrivals.append(event.ts)
        self._seen[event.device_id] = event  # keep strongest/latest observation
        if self.print_events:
            print(f"[event] {event.device_class:12s} rssi={event.rssi:6.1f} "
                  f"prox={event.proximity:4.2f} id={event.device_id}", file=sys.stderr)

    async def on_environment(self, env: WifiEnvironment) -> None:
        self._wifi_aps = env.aps
        self._wifi_busy = env.busy
        self._env_ts = time.time()
        if self.print_events:
            print(f"[env] aps={env.aps} busy={env.busy:.1f}", file=sys.stderr)

    async def on_rf(self, rf: RfReading) -> None:
        self._rf_warmth = rf.warmth
        self._rf_ts = time.time()
        if self.print_events:
            print(f"[rf] warmth={rf.warmth:.2f} floor={rf.floor:.1f} "
                  f"peak={rf.peak:.1f}", file=sys.stderr)

    def _make_snapshot(self, now: float | None = None) -> PresenceSnapshot:
        now = time.time() if now is None else now
        env_stale = now - self._env_ts > ENV_STALE_SECONDS
        rf_stale = now - self._rf_ts > RF_STALE_SECONDS
        events = [e for e in self._seen.values() if now - e.ts <= self.WINDOW_SECONDS]
        self._seen = {e.device_id: e for e in events}
        self._arrivals = [t for t in self._arrivals if now - t <= self.WINDOW_SECONDS]

        density = len(events)
        churn = len(self._arrivals) / self.WINDOW_SECONDS
        proximity = max((e.proximity for e in events), default=0.0)
        wifi = sum(1 for e in events if e.band in ("2.4g", "5g"))
        ble = sum(1 for e in events if e.band == "ble")
        band_balance = 0.0 if (wifi + ble) == 0 else (ble - wifi) / (wifi + ble)
        by_class: dict[str, int] = {}
        for e in events:
            by_class[e.device_class] = by_class.get(e.device_class, 0) + 1

        return PresenceSnapshot(
            ts=now, density=density, churn=churn, proximity=proximity,
            band_balance=band_balance,
            rf_warmth=0.0 if rf_stale else self._rf_warmth,
            wifi_aps=0 if env_stale else self._wifi_aps,
            wifi_busy=0.0 if env_stale else self._wifi_busy,
            by_class=by_class,
        )

    async def snapshot_loop(self) -> None:
        while True:
            await asyncio.sleep(SNAPSHOT_INTERVAL)
            self._latest = self._make_snapshot()
            await self.bus.publish("snapshot", self._latest)
            if self.print_events:
                d = self._latest.to_dict()
                print(f"[snapshot] density={d['density']} churn={d['churn']} "
                      f"prox={d['proximity']} aps={d['wifi_aps']} "
                      f"busy={d['wifi_busy']} warmth={d['rf_warmth']}",
                      file=sys.stderr)


def build_serial_sensors(
    bus: EventBus,
    serial_wifi: Optional[str],
    serial_ble: Optional[str],
    simulator: bool,
) -> list:
    """Resolve CLI sensor configuration into concrete sensor instances.

    The simulator consumes the whole pipeline exclusively; multiple serial
    sensors run concurrently on the same bus (one ESP32 per radio role).
    """
    if simulator:
        return []
    sensors = []
    if serial_wifi:
        from .sensors.serial_wifi import SerialWifiSensor

        sensors.append(SerialWifiSensor(bus, port=serial_wifi))
    if serial_ble:
        from .sensors.ble_sensor import SerialBleSensor

        sensors.append(SerialBleSensor(bus, port=serial_ble))
    return sensors


def build_environment_sensors(
    bus: EventBus,
    wifi_env_port: int,
    rf_warmth: bool,
    rf_band: str = "88M:108M:200k",
    rf_interval: float = 2.0,
    rf_gain: int = 42,
) -> list:
    """Resolve the ALFA WiFi-environment and Nooelec rf sensors."""
    sensors = []
    if wifi_env_port:
        from .sensors.wifi_env import UdpWifiEnvSensor

        sensors.append(UdpWifiEnvSensor(bus, port=wifi_env_port))
    if rf_warmth:
        from .sensors.rf_sensor import RfWarmthSensor

        sensors.append(RfWarmthSensor(bus, band=rf_band,
                                      interval=rf_interval, gain=rf_gain))
    return sensors


def _sensor_label(sensor) -> str:
    if hasattr(sensor, "port"):
        return f"{sensor.source}={sensor.port}"
    if hasattr(sensor, "band"):
        return f"{sensor.source}={sensor.band}"
    return sensor.source


def wire_threat_lane(bus: EventBus, osc: OscBridge,
                     enabled: bool = True) -> SurveillanceScorer | None:
    """Wire the surveillance-proxy lane unless the caller disables it.

    The Choir installation does not use this research lane; the aggregator
    keeps it available for the Phase 2b experiments.
    """
    if not enabled:
        return None
    scorer = SurveillanceScorer(bus)
    bus.subscribe("event", scorer.on_event)
    bus.subscribe("snapshot", scorer.on_snapshot)
    bus.subscribe("threat", osc.on_threat)
    return scorer


async def main() -> None:
    parser = argparse.ArgumentParser(description="presence-sniffer aggregator")
    parser.add_argument("--simulator", action="store_true", help="use built-in device simulator")
    parser.add_argument("--print", dest="print_events", action="store_true")
    parser.add_argument("--osc-host", default="127.0.0.1")
    parser.add_argument("--osc-port", type=int, default=9090)
    parser.add_argument(
        "--no-threat",
        action="store_true",
        help="do not run the surveillance-proxy research lane",
    )
    parser.add_argument(
        "--visual-port",
        type=int,
        default=8080,
        help="serve the visibility meter HTTP page on this port (0 disables)",
    )
    parser.add_argument(
        "--serial-wifi",
        metavar="PORT",
        help="read ESP32 probe-request JSON from this serial port",
    )
    parser.add_argument(
        "--serial-ble",
        metavar="PORT",
        help="read ESP32 BLE advert JSON from this serial port",
    )
    parser.add_argument(
        "--wifi-env-port",
        type=int,
        default=0,
        help="listen for ALFA WiFi-environment JSON on 127.0.0.1:PORT",
    )
    parser.add_argument(
        "--rf-warmth",
        action="store_true",
        help="run the Nooelec rtl_power rf_warmth sensor",
    )
    parser.add_argument("--rf-band", default="88M:108M:200k")
    parser.add_argument("--rf-interval", type=float, default=2.0)
    parser.add_argument("--rf-gain", type=int, default=42)
    parser.add_argument(
        "--rssi-floor",
        type=float,
        default=DEFAULT_RSSI_FLOOR,
        help="ignore events weaker than this RSSI in dBm (-100 disables)",
    )
    parser.add_argument(
        "--baseline",
        default=str(DEFAULT_BASELINE_PATH),
        help="path to the quiet-room baseline JSON",
    )
    parser.add_argument(
        "--capture-baseline",
        type=float,
        default=0.0,
        metavar="SECONDS",
        help="capture a new baseline with the room empty (0 disables)",
    )
    parser.add_argument(
        "--log-dir",
        default="",
        help="append snapshot/purity/sound JSONL records to this directory (off when empty)",
    )
    parser.add_argument(
        "--sensitivity",
        type=float,
        default=None,
        metavar="FACTOR",
        help="initial presence sensitivity 0.25-4.0 (default: persisted value or 1.0)",
    )
    parser.add_argument(
        "--sensitivity-file",
        default=str(DEFAULT_SENSITIVITY_PATH),
        help="path to the persisted live sensitivity JSON",
    )
    parser.add_argument(
        "--control-port",
        type=int,
        default=9091,
        help="listen for live OSC control (/sensitivity) on this UDP port (0 disables)",
    )
    args = parser.parse_args()

    logging_setup()
    bus = EventBus()

    # Optional run log: aggregate lanes only, closed in the shutdown block.
    session_logger: SessionLogger | None = None
    if args.log_dir:
        try:
            session_logger = SessionLogger(args.log_dir)
        except OSError as exc:
            logging.getLogger(__name__).warning(
                "session log disabled (open failed): %s", exc)
        else:
            bus.subscribe("snapshot", session_logger.on_snapshot)
            bus.subscribe("purity", session_logger.on_purity)
            bus.subscribe("sound", session_logger.on_sound)
            print(f"aggregator: session log -> {session_logger.path}",
                  file=sys.stderr)

    aggregator = Aggregator(bus, print_events=args.print_events,
                            rssi_floor=args.rssi_floor)
    osc = OscBridge(host=args.osc_host, port=args.osc_port)
    bus.subscribe("event", aggregator.on_event)
    bus.subscribe("environment", aggregator.on_environment)
    bus.subscribe("rf", aggregator.on_rf)
    bus.subscribe("snapshot", osc.on_snapshot)
    wire_threat_lane(bus, osc, enabled=not args.no_threat)

    # Aggregate-only visibility meter; identical state feeds the page and JSON.
    visual = VisualState()
    bus.subscribe("snapshot", visual.on_snapshot)
    bus.subscribe("purity", visual.on_purity)
    visual_server: VisualServer | None = None
    if args.visual_port:
        visual_server = VisualServer(visual, port=args.visual_port)
        try:
            visual_port = visual_server.start()
        except OSError as exc:
            visual_server = None
            logging.getLogger(__name__).warning(
                "visual meter disabled (bind failed): %s", exc)
        else:
            print(f"aggregator: visual meter -> http://127.0.0.1:{visual_port}",
                  file=sys.stderr)

    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, stop.set)

    print("aggregator: bus up, OSC -> "
          f"{args.osc_host}:{args.osc_port} (Ctrl-C to stop)", file=sys.stderr)

    tasks: list[asyncio.Task] = [asyncio.create_task(aggregator.snapshot_loop())]

    if args.simulator:
        sim = DeviceSimulator(seed=None)

        async def pump() -> None:
            async for batch in sim.events():
                for ev in batch:
                    await bus.publish("event", ev)

        tasks.append(asyncio.create_task(pump()))
        print("aggregator: simulator running", file=sys.stderr)
    else:
        sensors = build_serial_sensors(
            bus,
            serial_wifi=args.serial_wifi,
            serial_ble=args.serial_ble,
            simulator=args.simulator,
        )
        sensors += build_environment_sensors(
            bus,
            wifi_env_port=args.wifi_env_port,
            rf_warmth=args.rf_warmth,
            rf_band=args.rf_band,
            rf_interval=args.rf_interval,
            rf_gain=args.rf_gain,
        )
        if not sensors:
            print(
                "aggregator: no sensor wired yet - run with --simulator, "
                "--serial-wifi, --serial-ble, --wifi-env-port, or --rf-warmth",
                file=sys.stderr,
            )
        else:
            for sensor in sensors:
                tasks.append(asyncio.create_task(sensor.run()))
            print(
                "aggregator: sensors "
                + ", ".join(_sensor_label(s) for s in sensors),
                file=sys.stderr,
            )

    # Resolve the quiet-room reference after the snapshot stream is running so
    # --simulator --capture-baseline has real samples to collect.
    if args.capture_baseline > 0:
        captured = await capture_baseline(bus, args.capture_baseline)
        if captured.sample_count > 0:
            save_baseline(captured, args.baseline)
            baseline = captured
            print(f"[baseline] captured {captured.sample_count} samples -> "
                  f"{args.baseline}", file=sys.stderr)
        else:
            print("aggregator: baseline capture produced no samples; "
                  "keeping the existing baseline", file=sys.stderr)
            baseline = load_baseline(args.baseline)
            if baseline is None:
                print("aggregator: no baseline file; using zero baseline",
                      file=sys.stderr)
                baseline = PurityBaseline()
    else:
        baseline = load_baseline(args.baseline)
        if baseline is None:
            print("aggregator: no baseline file; using zero baseline",
                  file=sys.stderr)
            baseline = PurityBaseline()

    print(f"[baseline] density={baseline.density} churn={baseline.churn} "
          f"proximity={baseline.proximity} "
          f"sample_count={baseline.sample_count}", file=sys.stderr)

    sensitivity = resolve_sensitivity(args.sensitivity, args.sensitivity_file)
    print(f"[sensitivity] {sensitivity:.2f} (range 0.25-4.0)", file=sys.stderr)

    purity = PurityCalculator(baseline=baseline, sensitivity=sensitivity)
    bus.subscribe("purity", osc.on_purity)

    # Derived control lane: snapshots set the amount, purity sets the character;
    # on_purity publishes the single ``sound`` state per purity tick.
    sound = SoundMapper(bus, baseline=baseline, sensitivity=sensitivity)
    bus.subscribe("snapshot", sound.on_snapshot)
    bus.subscribe("purity", sound.on_purity)
    bus.subscribe("sound", osc.on_sound)

    control_server: SensitivityControl | None = None
    if args.control_port:
        def _apply_sensitivity(value: float) -> None:
            purity.set_sensitivity(value)
            sound.set_sensitivity(value)
            try:
                save_sensitivity(value, args.sensitivity_file)
            except OSError as exc:
                logging.getLogger(__name__).warning(
                    "sensitivity not persisted: %s", exc)
            print(f"[sensitivity] {value:.2f}", file=sys.stderr)

        control_server = SensitivityControl(
            _apply_sensitivity, host="0.0.0.0", port=args.control_port)
        try:
            control_port = await control_server.start()
        except OSError as exc:
            control_server = None
            logging.getLogger(__name__).warning(
                "control listener disabled (bind failed): %s", exc)
        else:
            print(f"aggregator: control -> udp {control_port} "
                  "(/sensitivity)", file=sys.stderr)

    async def _purity_loop() -> None:
        """Purity feeds off the same snapshot cadence as the scorer."""
        while True:
            await asyncio.sleep(SNAPSHOT_INTERVAL)
            await purity.on_snapshot(aggregator._latest, bus)

    tasks.append(asyncio.create_task(_purity_loop()))

    await stop.wait()
    for t in tasks:
        t.cancel()
        try:
            await t
        except asyncio.CancelledError:
            pass
        except Exception as exc:  # noqa: BLE001
            print(f"task error: {exc!r}", file=sys.stderr)
        else:
            pass

    if session_logger is not None:
        session_logger.close()

    if visual_server is not None:
        visual_server.stop()

    if control_server is not None:
        control_server.stop()


def logging_setup() -> None:
    import logging
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")


if __name__ == "__main__":
    asyncio.run(main())
