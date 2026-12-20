"""Choir bench/demo CLI.

Run from the repo venv as ``choir check|up|demo`` or ``python -m presence.cli``.
Orchestrates the Mac side locally and the Pi side over SSH.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Callable, Sequence

ROOT = Path(__file__).resolve().parents[2]

DEFAULT_MAC_IP = "192.168.50.1"
DEFAULT_PI_IP = "192.168.50.2"
DEFAULT_PI_USER = "otxwes"
DEFAULT_MAC_SERVICE = "USB 10/100/1000 LAN"
DEFAULT_PI_REPO = "~/presence-bench"
DEFAULT_LIVE_APP = "Ableton Live 12 Suite.app"
DEFAULT_VISUAL_PORT = 8080
DEFAULT_OSC_PORT = 9090
DEFAULT_CONTROL_PORT = 9091


@dataclass(frozen=True)
class Config:
    mac_ip: str = DEFAULT_MAC_IP
    pi_ip: str = DEFAULT_PI_IP
    pi_user: str = DEFAULT_PI_USER
    mac_service: str = DEFAULT_MAC_SERVICE
    pi_repo: str = DEFAULT_PI_REPO
    live_app: str = DEFAULT_LIVE_APP
    visual_port: int = DEFAULT_VISUAL_PORT
    osc_port: int = DEFAULT_OSC_PORT
    control_port: int = DEFAULT_CONTROL_PORT

    @classmethod
    def from_env(cls) -> "Config":
        return cls(
            mac_ip=os.environ.get("CHOIR_MAC_IP", DEFAULT_MAC_IP),
            pi_ip=os.environ.get("CHOIR_PI_HOST", DEFAULT_PI_IP),
            pi_user=os.environ.get("CHOIR_PI_USER", DEFAULT_PI_USER),
            mac_service=os.environ.get("CHOIR_MAC_SERVICE", DEFAULT_MAC_SERVICE),
        )


@dataclass(frozen=True)
class CommandResult:
    returncode: int
    stdout: str
    stderr: str


Runner = Callable[[Sequence[str], str | None, float], CommandResult]


def run_command(
    args: Sequence[str],
    input_text: str | None = None,
    timeout: float = 10.0,
) -> CommandResult:
    try:
        res = subprocess.run(
            list(args),
            input=input_text,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return CommandResult(res.returncode, res.stdout or "", res.stderr or "")
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout if isinstance(exc.stdout, str) else ""
        stderr = exc.stderr if isinstance(exc.stderr, str) else str(exc)
        return CommandResult(124, stdout, stderr)
    except OSError as exc:
        return CommandResult(127, "", str(exc))


@dataclass(frozen=True)
class CheckResult:
    group: str
    name: str
    ok: bool
    detail: str = ""


def format_report(results: Sequence[CheckResult]) -> str:
    lines: list[str] = []
    current_group: str | None = None
    for result in results:
        if result.group != current_group:
            if current_group is not None:
                lines.append("")
            lines.append(f"[{result.group}]")
            current_group = result.group
        status = "PASS" if result.ok else "FAIL"
        detail = f" — {result.detail}" if result.detail else ""
        lines.append(f"  {status}  {result.name}{detail}")
    passed = sum(1 for result in results if result.ok)
    failed = len(results) - passed
    if lines:
        lines.append("")
    lines.append(f"Summary: {passed} passed, {failed} failed")
    return "\n".join(lines)


def parse_networksetup_ip(text: str) -> str | None:
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.lower().startswith("ip address:"):
            value = stripped.split(":", 1)[1].strip()
            if value and value.lower() != "none":
                return value
            return None
    return None


def parse_env(text: str) -> dict[str, str]:
    env: dict[str, str] = {}
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        env[key.strip()] = value.strip()
    return env


def ssh_args(config: Config, remote: str) -> list[str]:
    return [
        "ssh",
        "-o", "BatchMode=yes",
        "-o", "ConnectTimeout=5",
        f"{config.pi_user}@{config.pi_ip}",
        remote,
    ]


def fetch_state(config: Config) -> dict:
    url = f"http://{config.pi_ip}:{config.visual_port}/state.json"
    with urllib.request.urlopen(url, timeout=3) as response:
        return json.loads(response.read().decode("utf-8"))


def open_app(app_name: str) -> None:
    run_command(["open", "-a", app_name])


@dataclass
class CliContext:
    config: Config
    runner: Runner = run_command
    state_fetcher: Callable[[Config], dict] = fetch_state
    sleeper: Callable[[float], None] = time.sleep
    repo_root: Path = ROOT
    home: Path = field(default_factory=Path.home)
    opener: Callable[[str], None] = open_app


def _ssh(ctx: CliContext, remote: str, timeout: float = 10.0) -> CommandResult:
    return ctx.runner(ssh_args(ctx.config, remote), None, timeout)


def _reason(res: CommandResult) -> str:
    return res.stderr.strip() or res.stdout.strip() or f"exit {res.returncode}"


def _port_listening(ss_output: str, port: int) -> bool:
    needle = f":{port}"
    for line in ss_output.splitlines():
        if needle in line:
            tail = line.split(needle, 1)[1]
            if tail == "" or tail[0].isspace():
                return True
    return False


def plugin_check(ctx: CliContext) -> CheckResult:
    check_cmd = [
        sys.executable,
        str(ctx.repo_root / "scripts" / "build_max_amxd.py"),
        "--check",
    ]
    res = ctx.runner(check_cmd, None, 10.0)
    if res.returncode != 0:
        detail = res.stderr.strip() or res.stdout.strip() or "build check failed"
        return CheckResult("Plugin", "choir_layer installed and matches repo", False, detail)

    repo_amxd = ctx.repo_root / "maxforlive" / "choir_layer.amxd"
    repo_voice = ctx.repo_root / "maxforlive" / "voice.maxpat"
    device_dir = (
        ctx.home / "Music" / "Ableton" / "User Library" / "Presets"
        / "Audio Effects" / "Max Audio Effect" / "choir"
    )
    pairs = [
        (repo_amxd, device_dir / "choir_layer.amxd"),
        (repo_voice, device_dir / "voice.maxpat"),
        (repo_voice, ctx.home / "Documents" / "Max 9" / "Library" / "voice.maxpat"),
    ]
    problems: list[str] = []
    for src, dst in pairs:
        if not src.is_file():
            problems.append(f"missing repo {src.name}")
        elif not dst.is_file():
            problems.append(f"missing {dst}")
        elif src.read_bytes() != dst.read_bytes():
            problems.append(f"mismatch {dst}")
    if problems:
        return CheckResult("Plugin", "choir_layer installed and matches repo", False, "; ".join(problems))
    return CheckResult("Plugin", "choir_layer installed and matches repo", True, "installed matches repo")


def run_check(ctx: CliContext) -> list[CheckResult]:
    cfg = ctx.config
    results: list[CheckResult] = []

    # Link
    res = ctx.runner(["networksetup", "-getinfo", cfg.mac_service], None, 10.0)
    ip = parse_networksetup_ip(res.stdout)
    mac_ok = res.returncode == 0 and ip == cfg.mac_ip
    if mac_ok:
        mac_detail = ip
    elif res.returncode != 0:
        mac_detail = f"{cfg.mac_service}: {_reason(res)}"
    else:
        mac_detail = f"found {ip or 'no IP address'} on {cfg.mac_service}"
    results.append(CheckResult(
        "Link", f"Mac adapter has {cfg.mac_ip}/24", mac_ok, mac_detail))

    res = ctx.runner(["ping", "-c", "1", "-W", "1000", cfg.pi_ip], None, 10.0)
    results.append(CheckResult(
        "Link", f"Pi reachable at {cfg.pi_ip}", res.returncode == 0,
        "" if res.returncode == 0 else (res.stderr.strip() or "timeout")))

    res = _ssh(ctx, "hostname")
    ssh_ok = res.returncode == 0 and bool(res.stdout.strip())
    results.append(CheckResult(
        "Link", f"SSH to {cfg.pi_user}@{cfg.pi_ip}", ssh_ok,
        res.stdout.strip() if ssh_ok else (res.stderr.strip() or "ssh failed")))

    # Pi
    res = _ssh(ctx, "ip -4 addr show eth0; nmcli -t -f NAME,TYPE,DEVICE connection show --active")
    link_ok = (
        res.returncode == 0
        and f"inet {cfg.pi_ip}/24" in res.stdout
        and "choir-link:802-3-ethernet:eth0" in res.stdout
    )
    results.append(CheckResult(
        "Pi", f"choir-link active on eth0 ({cfg.pi_ip}/24)", link_ok,
        "" if link_ok else (res.stderr.strip() or "choir-link/eth0 address missing")))

    res = _ssh(ctx, "systemctl is-active presence.target presence-feed presence-wifi-env")
    active_lines = [line.strip() for line in res.stdout.splitlines() if line.strip()]
    services_ok = res.returncode == 0 and active_lines == ["active", "active", "active"]
    results.append(CheckResult(
        "Pi", "services active (presence.target, presence-feed, presence-wifi-env)",
        services_ok, ", ".join(active_lines) or res.stderr.strip()))

    res = _ssh(ctx, "cat /etc/presence.env")
    env = parse_env(res.stdout)
    env_ok = res.returncode == 0 and env.get("OSC_HOST") == cfg.mac_ip and "<" not in res.stdout
    results.append(CheckResult(
        "Pi", f"/etc/presence.env OSC_HOST={cfg.mac_ip}", env_ok,
        f"OSC_HOST={env.get('OSC_HOST', '<unset>')}" if not env_ok else ""))

    res = _ssh(ctx, f"test -s {cfg.pi_repo}/state/baseline.json")
    results.append(CheckResult(
        "Pi", "baseline present", res.returncode == 0,
        "" if res.returncode == 0 else (res.stderr.strip() or "state/baseline.json missing")))

    res = _ssh(ctx, "ss -lun")
    results.append(CheckResult(
        "Pi", f"control listener UDP {cfg.control_port}",
        res.returncode == 0 and _port_listening(res.stdout, cfg.control_port),
        "" if res.returncode == 0 and _port_listening(res.stdout, cfg.control_port)
        else (res.stderr.strip() or "no listener")))

    serial_remote = (
        "bash -c 'set -a; . /etc/presence.env; set +a; "
        "for v in WIFI_PORT BLE_PORT; do p=\"${!v:-}\"; "
        "if [ -n \"$p\" ] && [ -e \"$p\" ]; then echo \"$v=ok\"; else echo \"$v=missing\"; fi; done'"
    )
    res = _ssh(ctx, serial_remote)
    serial_ok = res.returncode == 0 and "WIFI_PORT=ok" in res.stdout and "BLE_PORT=ok" in res.stdout
    results.append(CheckResult(
        "Pi", "serial sensors present (WIFI_PORT, BLE_PORT)", serial_ok,
        "" if serial_ok else (res.stderr.strip() or res.stdout.strip() or "missing")))

    res = _ssh(ctx, "iw dev wlan1 info")
    alfa_ok = res.returncode == 0 and "type monitor" in res.stdout
    results.append(CheckResult(
        "Pi", "ALFA wlan1 in monitor mode", alfa_ok,
        "" if alfa_ok else (res.stderr.strip() or "not in monitor mode")))

    # Signals
    samples: list[dict | None] = []
    fetch_error = ""
    for idx in range(2):
        if idx == 1:
            ctx.sleeper(1.0)
        try:
            data = ctx.state_fetcher(cfg)
            if not isinstance(data, dict):
                raise ValueError("state is not a JSON object")
            samples.append(data)
        except Exception as exc:  # noqa: BLE001 - report probe failure as FAIL
            if not fetch_error:
                fetch_error = str(exc)
            samples.append(None)

    first, second = samples
    fresh_ok = (
        isinstance(first, dict)
        and isinstance(second, dict)
        and not first.get("stale", True)
        and not second.get("stale", True)
        and first.get("ts") != second.get("ts")
    )
    results.append(CheckResult(
        "Signals", "visual state fresh", fresh_ok,
        "" if fresh_ok else (fetch_error or "state stale or unchanged")))

    latest = second if isinstance(second, dict) else (first if isinstance(first, dict) else {})
    density = latest.get("density")
    density_ok = isinstance(density, (int, float)) and density > 0
    results.append(CheckResult(
        "Signals", "presence events detected (density > 0)", density_ok,
        f"density={density}" if density_ok else (fetch_error or f"density={density}")))

    aps = latest.get("wifi_aps")
    busy = latest.get("wifi_busy")
    wifi_ok = isinstance(aps, (int, float)) and aps > 0
    results.append(CheckResult(
        "Signals", "ALFA environment reporting (wifi_aps > 0)", wifi_ok,
        f"aps={aps} busy={busy}" if wifi_ok else (fetch_error or f"aps={aps}")))

    warmth = latest.get("rf_warmth")
    rf_ok = any(
        isinstance(sample, dict)
        and isinstance(sample.get("rf_warmth"), (int, float))
        and sample["rf_warmth"] > 0
        for sample in samples
    )
    results.append(CheckResult(
        "Signals", "RTL-SDR rf_warmth reporting", rf_ok,
        f"rf_warmth={warmth}" if rf_ok else (fetch_error or f"rf_warmth={warmth}")))

    # OSC over cable
    tcpdump_remote = (
        f"sudo -n timeout 8 tcpdump -i eth0 -nn -l -c 1 "
        f"udp and dst host {cfg.mac_ip} and dst port {cfg.osc_port}"
    )
    res = _ssh(ctx, tcpdump_remote, timeout=12.0)
    combined = res.stdout + res.stderr
    cable_ok = res.returncode == 0 and f"{cfg.mac_ip}.{cfg.osc_port}" in combined
    detail = ""
    if cable_ok:
        for line in combined.splitlines():
            if f"{cfg.mac_ip}.{cfg.osc_port}" in line:
                detail = line.strip()
                break
    else:
        detail = res.stderr.strip() or "no OSC packets on eth0"
    results.append(CheckResult("OSC over cable", "OSC packets on eth0 to 192.168.50.1:9090", cable_ok, detail))

    results.append(plugin_check(ctx))
    return results


def ensure_mac_ip(ctx: CliContext) -> str | None:
    cfg = ctx.config
    res = ctx.runner(["networksetup", "-getinfo", cfg.mac_service], None, 10.0)
    ip = parse_networksetup_ip(res.stdout)
    if res.returncode == 0 and ip == cfg.mac_ip:
        return None
    res = ctx.runner(
        ["networksetup", "-setmanual", cfg.mac_service, cfg.mac_ip, "255.255.255.0"],
        None, 10.0)
    if res.returncode == 0:
        return f'set "{cfg.mac_service}" to {cfg.mac_ip}/24'
    return f"failed to set {cfg.mac_service} to {cfg.mac_ip}/24: {_reason(res)}"


def ensure_pi_link(ctx: CliContext, bootstrap_host: str | None = None) -> list[str]:
    cfg = ctx.config
    actions: list[str] = []
    ping_res = ctx.runner(["ping", "-c", "1", "-W", "1000", cfg.pi_ip], None, 10.0)
    if ping_res.returncode != 0 and bootstrap_host:
        remote = "cd ~/presence-bench && ./scripts/choir-link.sh up"
        cmd = [
            "ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5",
            f"{cfg.pi_user}@{bootstrap_host}", remote,
        ]
        res = ctx.runner(cmd, None, 10.0)
        if res.returncode == 0:
            actions.append(f"activated choir-link via bootstrap host {bootstrap_host}")
        else:
            actions.append(
                f"failed to activate choir-link via bootstrap host {bootstrap_host}: {res.stderr.strip()}")
        ctx.sleeper(1.0)

    res = _ssh(ctx, "ip -4 addr show eth0")
    if f"inet {cfg.pi_ip}/24" not in res.stdout:
        res = _ssh(ctx, "cd ~/presence-bench && ./scripts/choir-link.sh up")
        if res.returncode == 0:
            actions.append("activated choir-link on Pi eth0")
        else:
            actions.append(f"failed to activate choir-link on Pi eth0: {res.stderr.strip()}")
    return actions


def ensure_pi_env(ctx: CliContext) -> str | None:
    cfg = ctx.config
    res = _ssh(ctx, "cat /etc/presence.env")
    env = parse_env(res.stdout)
    if res.returncode == 0 and env.get("OSC_HOST") == cfg.mac_ip:
        return None
    remote = (
        "sudo -n cp /etc/presence.env /etc/presence.env.bak.$(date +%Y%m%d-%H%M%S) && "
        f"sudo -n sed -i 's/^OSC_HOST=.*/OSC_HOST={cfg.mac_ip}/' /etc/presence.env"
    )
    res = _ssh(ctx, remote)
    if res.returncode == 0:
        return f"set OSC_HOST={cfg.mac_ip} in /etc/presence.env (backup kept)"
    return f"failed to set OSC_HOST={cfg.mac_ip}: {res.stderr.strip()}"


def ensure_pi_services(ctx: CliContext, *, restart_feed: bool = False) -> list[str]:
    actions: list[str] = []
    res = _ssh(ctx, "systemctl is-active presence.target presence-feed presence-wifi-env")
    lines = [line.strip() for line in res.stdout.splitlines() if line.strip()]
    if res.returncode != 0 or lines != ["active", "active", "active"]:
        res = _ssh(ctx, "sudo -n systemctl start presence.target")
        if res.returncode == 0:
            actions.append("started presence.target")
        else:
            actions.append(f"failed to start presence.target: {res.stderr.strip()}")
    if restart_feed:
        res = _ssh(ctx, "sudo -n systemctl restart presence-feed")
        if res.returncode == 0:
            actions.append("restarted presence-feed to apply OSC_HOST")
        else:
            actions.append(f"failed to restart presence-feed: {res.stderr.strip()}")
    return actions


def wait_for_state(ctx: CliContext, timeout: float = 15.0) -> bool:
    attempts = max(1, int(timeout))
    for attempt in range(attempts):
        try:
            data = ctx.state_fetcher(ctx.config)
        except Exception:  # noqa: BLE001 - keep polling until timeout
            data = None
        if isinstance(data, dict) and not data.get("stale", True):
            return True
        if attempt < attempts - 1:
            ctx.sleeper(1.0)
    return False


def run_up(
    ctx: CliContext,
    bootstrap_host: str | None = None,
) -> tuple[list[str], list[CheckResult]]:
    actions: list[str] = []
    mac_action = ensure_mac_ip(ctx)
    if mac_action:
        actions.append(mac_action)
    actions.extend(ensure_pi_link(ctx, bootstrap_host))
    env_action = ensure_pi_env(ctx)
    if env_action:
        actions.append(env_action)
    actions.extend(ensure_pi_services(ctx, restart_feed=bool(env_action)))
    wait_for_state(ctx)
    return actions, run_check(ctx)


def visual_url(config: Config) -> str:
    return f"http://{config.pi_ip}:{config.visual_port}/"


def ensure_plugin_installed(ctx: CliContext) -> str | None:
    if plugin_check(ctx).ok:
        return None
    res = ctx.runner(
        [sys.executable, str(ctx.repo_root / "scripts" / "build_max_amxd.py"), "--install"],
        None, 30.0)
    if res.returncode == 0:
        return "installed choir_layer.amxd + voice.maxpat from repo"
    return f"failed to install plugin: {res.stderr.strip()}"


def live_bound(ctx: CliContext) -> bool:
    res = ctx.runner(["lsof", "-nP", f"-iUDP:{ctx.config.osc_port}"], None, 10.0)
    return res.returncode == 0 and "Live" in res.stdout and f":{ctx.config.osc_port}" in res.stdout


def ensure_live_loaded(
    ctx: CliContext,
    timeout: float = 20.0,
) -> tuple[list[str], CheckResult]:
    cfg = ctx.config
    name = f"Live bound to UDP {cfg.osc_port} (choir_layer loaded)"
    actions: list[str] = []
    if live_bound(ctx):
        return [], CheckResult("Ableton", name, True, "")
    launched = False
    pgrep = ctx.runner(["pgrep", "-x", "Live"], None, 10.0)
    if pgrep.returncode != 0:
        ctx.opener(cfg.live_app)
        actions.append("launched Ableton Live")
        launched = True
    attempts = max(1, int(timeout))
    for _ in range(attempts):
        ctx.sleeper(1.0)
        if live_bound(ctx):
            return actions, CheckResult("Ableton", name, True, "")
    prefix = "Ableton launched" if launched else "Ableton open"
    detail = f"{prefix}; load choir_layer on your source track and rerun 'choir demo'"
    return actions, CheckResult("Ableton", name, False, detail)


def run_demo(ctx: CliContext) -> tuple[list[str], list[CheckResult]]:
    actions: list[str] = []
    plugin_action = ensure_plugin_installed(ctx)
    if plugin_action:
        actions.append(plugin_action)
    up_actions, results = run_up(ctx)
    actions.extend(up_actions)
    live_actions, live_result = ensure_live_loaded(ctx)
    actions.extend(live_actions)
    results.append(live_result)
    return actions, results


def _fmt_fixed(value: float, places: int) -> str:
    quant = Decimal(1).scaleb(-places)
    return str(Decimal(str(float(value))).quantize(quant, rounding=ROUND_HALF_UP))


def format_feed(state: dict, now: float | None = None) -> str:
    stamp = time.strftime(
        "%H:%M:%S", time.localtime(time.time() if now is None else now))
    status = "stale" if state.get("stale") else "fresh"
    balance = float(state["band_balance"])
    balance_str = ("+" if balance >= 0 else "") + _fmt_fixed(balance, 2)
    lines = [
        f"Choir live — {stamp}   {status}",
        (
            f"presence   density {state['density']}   churn {_fmt_fixed(state['churn'], 2)}"
            f"   proximity {_fmt_fixed(state['proximity'], 2)}"
            f"   balance {balance_str}"
        ),
        f"ALFA env   aps {state['wifi_aps']}   busy {_fmt_fixed(state['wifi_busy'], 1)}",
        f"RTL-SDR    warmth {_fmt_fixed(state['rf_warmth'], 2)}",
        (
            f"purity {_fmt_fixed(state['purity'], 2)}"
            f"   interference {_fmt_fixed(state['interference'], 2)}"
        ),
    ]
    return "\n".join(lines)


def _feed_error(exc: Exception) -> str:
    if isinstance(exc, OSError):
        return f"Choir live — unreachable: {exc}"
    return f"Choir live — error: {exc}"


def run_feed(
    ctx: CliContext,
    *,
    interval: float = 1.0,
    once: bool = False,
    stream=sys.stdout,
    is_tty: bool | None = None,
) -> int:
    tty = stream.isatty() if is_tty is None else is_tty
    if once:
        try:
            block = format_feed(ctx.state_fetcher(ctx.config))
        except KeyboardInterrupt:
            return 0
        except Exception as exc:  # noqa: BLE001 - report probe failure cleanly
            stream.write(_feed_error(exc) + "\n")
            stream.flush()
            return 1
        stream.write(block + "\n")
        stream.flush()
        return 0
    try:
        while True:
            try:
                block = format_feed(ctx.state_fetcher(ctx.config))
            except Exception as exc:  # noqa: BLE001 - keep live view alive
                block = _feed_error(exc)
            if tty:
                stream.write("\x1b[2J\x1b[H" + block + "\n")
            else:
                stream.write(block + "\n\n")
            stream.flush()
            ctx.sleeper(interval)
    except KeyboardInterrupt:
        return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="choir", description="Choir bench/demo CLI")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="verify bench, sensors, OSC over Ethernet, and plugin")
    up_parser = sub.add_parser("up", help="bring the bench link and feed online, then check")
    up_parser.add_argument(
        "--bootstrap-host",
        default=None,
        help="SSH host to run choir-link up when 192.168.50.2 is not yet reachable",
    )
    sub.add_parser("demo", help="prepare the Ableton demo: plugin, feed, and Live")
    feed_parser = sub.add_parser("feed", help="live compact sensor summary")
    feed_parser.add_argument(
        "--interval",
        type=float,
        default=1.0,
        metavar="SECONDS",
        help="poll interval in seconds (default: 1.0)",
    )
    feed_parser.add_argument(
        "--once",
        action="store_true",
        help="print one summary and exit",
    )
    return parser


def main(argv: Sequence[str] | None = None, ctx: CliContext | None = None) -> int:
    args = build_parser().parse_args(argv)
    ctx = ctx or CliContext(Config.from_env())
    if args.command == "check":
        results = run_check(ctx)
        print(format_report(results))
        return 0 if all(r.ok for r in results) else 1
    if args.command == "up":
        actions, results = run_up(ctx, bootstrap_host=args.bootstrap_host)
        for action in actions:
            print(f"ACTION  {action}")
        print(format_report(results))
        return 0 if all(r.ok for r in results) else 1
    if args.command == "demo":
        actions, results = run_demo(ctx)
        for action in actions:
            print(f"ACTION  {action}")
        print(format_report(results))
        if all(r.ok for r in results):
            print(
                "Ready. Open Ableton and load choir_layer on your source track. "
                f"Visual: {visual_url(ctx.config)}")
            return 0
        return 1
    if args.command == "feed":
        if args.interval <= 0:
            print("choir feed: --interval must be > 0", file=sys.stderr)
            return 2
        return run_feed(
            ctx, interval=args.interval, once=args.once, stream=sys.stdout)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
