import json
from pathlib import Path
import pytest
from presence import cli


def test_config_from_env_defaults_and_overrides(monkeypatch):
    for key in ("CHOIR_PI_HOST", "CHOIR_PI_USER", "CHOIR_MAC_IP", "CHOIR_MAC_SERVICE"):
        monkeypatch.delenv(key, raising=False)
    cfg = cli.Config.from_env()
    assert (cfg.pi_ip, cfg.pi_user, cfg.mac_ip, cfg.mac_service) == (
        "192.168.50.2", "otxwes", "192.168.50.1", "USB 10/100/1000 LAN")
    monkeypatch.setenv("CHOIR_PI_HOST", "10.0.0.9")
    monkeypatch.setenv("CHOIR_MAC_SERVICE", "USB LAN")
    cfg = cli.Config.from_env()
    assert (cfg.pi_ip, cfg.mac_service) == ("10.0.0.9", "USB LAN")


def test_format_report_groups_and_summary():
    out = cli.format_report([
        cli.CheckResult("Link", "Mac adapter", True, "192.168.50.1/24"),
        cli.CheckResult("Link", "Ping Pi", False, "timeout"),
        cli.CheckResult("Plugin", "installed", True),
    ])
    assert out == (
        "[Link]\n"
        "  PASS  Mac adapter — 192.168.50.1/24\n"
        "  FAIL  Ping Pi — timeout\n\n"
        "[Plugin]\n"
        "  PASS  installed\n\n"
        "Summary: 2 passed, 1 failed")


def test_parse_networksetup_ip_and_env():
    assert cli.parse_networksetup_ip("DHCP Configuration\nIP address: 169.254.1.2\n") == "169.254.1.2"
    assert cli.parse_networksetup_ip("Manual Configuration\nRouter: (null)\n") is None
    env = cli.parse_env("OSC_HOST=192.168.50.1\nWIFI_PORT=/dev/x\n# c\n")
    assert env == {"OSC_HOST": "192.168.50.1", "WIFI_PORT": "/dev/x"}


def make_plugin_tree(tmp_path, *, installed_voice=b"voice", installed_amxd=b"amxd",
                     repo_amxd=b"amxd", repo_voice=b"voice"):
    repo = tmp_path / "repo"
    (repo / "maxforlive").mkdir(parents=True, exist_ok=True)
    (repo / "maxforlive" / "choir_layer.amxd").write_bytes(repo_amxd)
    (repo / "maxforlive" / "voice.maxpat").write_bytes(repo_voice)
    home = tmp_path / "home"
    device = (home / "Music" / "Ableton" / "User Library" / "Presets" /
              "Audio Effects" / "Max Audio Effect" / "choir")
    device.mkdir(parents=True, exist_ok=True)
    (device / "choir_layer.amxd").write_bytes(installed_amxd)
    (device / "voice.maxpat").write_bytes(installed_voice)
    maxlib = home / "Documents" / "Max 9" / "Library"
    maxlib.mkdir(parents=True, exist_ok=True)
    (maxlib / "voice.maxpat").write_bytes(installed_voice)
    return repo, home


def make_runner(overrides=None):
    overrides = overrides or {}

    def runner(args, input_text=None, timeout=10.0):
        args = list(args)
        key = " ".join(args)
        for pattern, result in overrides.items():
            if pattern in key:
                value = result(args) if callable(result) else result
                if isinstance(value, cli.CommandResult):
                    return value
                return cli.CommandResult(*value)
        if args[0] == "networksetup" and "-getinfo" in args:
            return cli.CommandResult(0, "Manual Configuration\nIP address: 192.168.50.1\n", "")
        if args[0] == "ping":
            return cli.CommandResult(0, "1 packets transmitted, 1 packets received", "")
        if args[0] == "ssh":
            remote = args[-1]
            if remote == "hostname":
                return cli.CommandResult(0, "sniffer\n", "")
            if "ip -4 addr show eth0" in remote:
                return cli.CommandResult(0, "inet 192.168.50.2/24\nchoir-link:802-3-ethernet:eth0\n", "")
            if "systemctl is-active" in remote:
                return cli.CommandResult(0, "active\nactive\nactive\n", "")
            if remote == "cat /etc/presence.env":
                return cli.CommandResult(0, "OSC_HOST=192.168.50.1\nWIFI_PORT=/dev/w\nBLE_PORT=/dev/b\n", "")
            if "for v in WIFI_PORT BLE_PORT" in remote:
                return cli.CommandResult(0, "WIFI_PORT=ok\nBLE_PORT=ok\n", "")
            if remote == "iw dev wlan1 info":
                return cli.CommandResult(0, "Interface wlan1\n\ttype monitor\n", "")
            if "baseline.json" in remote:
                return cli.CommandResult(0, "", "")
            if remote == "ss -lun":
                return cli.CommandResult(0, "UNCONN 0 0 0.0.0.0:9091 0.0.0.0:*\n", "")
            if "tcpdump" in remote:
                return cli.CommandResult(0, "", "17:00:00.000000 IP 192.168.50.2.50000 > 192.168.50.1.9090: UDP, length 20\n")
            return cli.CommandResult(0, "", "")
        if "build_max_amxd.py" in key:
            return cli.CommandResult(0, "OK\n", "")
        return cli.CommandResult(0, "", "")

    return runner


def make_state_fetcher(samples):
    items = iter(samples)

    def fetch(config):
        item = next(items)
        if isinstance(item, Exception):
            raise item
        return dict(item)

    return fetch


def make_ctx(tmp_path, *, runner=None, samples=None, repo=None, home=None):
    if repo is None or home is None:
        repo, home = make_plugin_tree(tmp_path)
    if samples is None:
        samples = [
            {"ts": 100.0, "stale": False, "density": 12, "wifi_aps": 7, "wifi_busy": 5.0, "rf_warmth": 0.4},
            {"ts": 101.0, "stale": False, "density": 12, "wifi_aps": 7, "wifi_busy": 5.0, "rf_warmth": 0.4},
        ]
    return cli.CliContext(
        config=cli.Config(),
        runner=runner or make_runner(),
        state_fetcher=make_state_fetcher(samples),
        sleeper=lambda _seconds: None,
        repo_root=repo,
        home=home,
    )


def test_check_passes_with_fake_bench(tmp_path):
    ctx = make_ctx(tmp_path)
    results = cli.run_check(ctx)
    assert all(r.ok for r in results), results
    assert {r.group for r in results} >= {"Link", "Pi", "Signals", "OSC over cable", "Plugin"}
    names = {r.name for r in results}
    assert "OSC packets on eth0 to 192.168.50.1:9090" in names
    assert "RTL-SDR rf_warmth reporting" in names


def test_check_fails_cleanly_when_pi_and_state_unreachable(tmp_path):
    runner = make_runner({
        "ssh": (255, "", "ssh: connect to host failed"),
        "ping": (1, "", "timeout"),
    })
    ctx = make_ctx(tmp_path, runner=runner, samples=[OSError("down"), OSError("down")])
    results = cli.run_check(ctx)
    assert any(not r.ok for r in results)
    pi = [r for r in results if r.group == "Pi"]
    assert pi and all(not r.ok for r in pi)
    assert all(not r.ok for r in results if r.group == "Signals")
    ctx2 = make_ctx(tmp_path, runner=runner, samples=[OSError("down"), OSError("down")])
    assert cli.main(["check"], ctx=ctx2) == 1


def test_check_fails_when_rf_warmth_or_cable_missing(tmp_path, capsys):
    runner = make_runner({"tcpdump": (124, "", "")})
    samples = [
        {"ts": 100.0, "stale": False, "density": 12, "wifi_aps": 7, "wifi_busy": 5.0, "rf_warmth": 0.0},
        {"ts": 101.0, "stale": False, "density": 12, "wifi_aps": 7, "wifi_busy": 5.0, "rf_warmth": 0.0},
    ]
    ctx = make_ctx(tmp_path, runner=runner, samples=samples)
    results = {r.name: r for r in cli.run_check(ctx)}
    assert results["RTL-SDR rf_warmth reporting"].ok is False
    assert results["OSC packets on eth0 to 192.168.50.1:9090"].ok is False
    assert cli.main(["check"], ctx=make_ctx(tmp_path, runner=runner, samples=samples)) == 1
    assert "FAIL" in capsys.readouterr().out


def test_check_plugin_detects_mismatch(tmp_path):
    repo, home = make_plugin_tree(tmp_path, installed_voice=b"edited")
    ctx = make_ctx(tmp_path, repo=repo, home=home)
    result = cli.plugin_check(ctx)
    assert result.name == "choir_layer installed and matches repo"
    assert result.ok is False
    assert "mismatch" in result.detail.lower() or "voice.maxpat" in result.detail


def test_check_rejects_stale_or_malformed_state(tmp_path):
    stale = [
        {"ts": 100.0, "stale": True, "density": 12, "wifi_aps": 7, "wifi_busy": 5.0, "rf_warmth": 0.4},
        {"ts": 101.0, "stale": True, "density": 12, "wifi_aps": 7, "wifi_busy": 5.0, "rf_warmth": 0.4},
    ]
    ctx = make_ctx(tmp_path, samples=stale)
    results = {r.name: r for r in cli.run_check(ctx)}
    assert results["visual state fresh"].ok is False

    bad = json.JSONDecodeError("bad", "", 0)
    ctx = make_ctx(tmp_path, samples=[bad, bad])
    results = {r.name: r for r in cli.run_check(ctx)}
    assert results["visual state fresh"].ok is False
