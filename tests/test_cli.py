import io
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


def test_check_and_up_report_missing_mac_service_clearly(tmp_path):
    error = "Nonexistent Service is not a recognized network service. / ** Error: The parameters were not valid."

    def runner(args, input_text=None, timeout=10.0):
        args = list(args)
        if args[:2] in (["networksetup", "-getinfo"], ["networksetup", "-setmanual"]):
            return cli.CommandResult(4, error, "")
        return make_runner()(args, input_text, timeout)

    ctx = make_ctx(tmp_path, runner=runner)
    ctx.config = cli.Config(mac_service="Nonexistent Service")
    mac = next(r for r in cli.run_check(ctx) if r.name == "Mac adapter has 192.168.50.1/24")
    assert mac.ok is False
    assert "Nonexistent Service" in mac.detail
    assert "not a recognized network service" in mac.detail

    action = cli.ensure_mac_ip(ctx)
    assert "not a recognized network service" in action


def test_ensure_mac_ip_sets_manual_when_wrong(tmp_path):
    calls = []
    state = {"set": False}

    def runner(args, input_text=None, timeout=10.0):
        args = list(args)
        calls.append(args)
        if args[:2] == ["networksetup", "-getinfo"]:
            ip = "192.168.50.1" if state["set"] else "169.254.1.2"
            return cli.CommandResult(0, f"DHCP Configuration\nIP address: {ip}\n", "")
        if args[:2] == ["networksetup", "-setmanual"]:
            state["set"] = True
            return cli.CommandResult(0, "", "")
        return cli.CommandResult(0, "", "")

    ctx = make_ctx(tmp_path, runner=runner)
    action = cli.ensure_mac_ip(ctx)
    assert action == 'set "USB 10/100/1000 LAN" to 192.168.50.1/24'
    assert ["networksetup", "-setmanual", "USB 10/100/1000 LAN", "192.168.50.1", "255.255.255.0"] in calls

    calls.clear()
    state["set"] = True
    assert cli.ensure_mac_ip(ctx) is None
    assert not any(call[:2] == ["networksetup", "-setmanual"] for call in calls)


def test_ensure_pi_link_activates_choir_link(tmp_path):
    calls = []
    state = {"link": False}

    def runner(args, input_text=None, timeout=10.0):
        args = list(args)
        calls.append(args)
        key = " ".join(args)
        if args[0] == "ping":
            return cli.CommandResult(0, "", "")
        if args[0] == "ssh":
            remote = args[-1]
            if "choir-link.sh up" in remote:
                state["link"] = True
                return cli.CommandResult(0, "Up.", "")
            if remote == "ip -4 addr show eth0":
                out = "inet 192.168.50.2/24\n" if state["link"] else ""
                return cli.CommandResult(0, out, "")
        return cli.CommandResult(0, "", "")

    ctx = make_ctx(tmp_path, runner=runner)
    actions = cli.ensure_pi_link(ctx)
    assert "activated choir-link on Pi eth0" in actions
    assert any(
        args[-1] == "cd ~/presence-bench && ./scripts/choir-link.sh up"
        and args[-2] == "otxwes@192.168.50.2"
        for args in calls if args[0] == "ssh"
    )


def test_ensure_pi_link_uses_bootstrap_host(tmp_path):
    calls = []
    state = {"bootstrap": False, "link": False}

    def runner(args, input_text=None, timeout=10.0):
        args = list(args)
        calls.append(args)
        if args[0] == "ping":
            return cli.CommandResult(0 if state["link"] else 1, "", "")
        if args[0] == "ssh":
            host = args[-2]
            remote = args[-1]
            if "choir-link.sh up" in remote:
                if host == "otxwes@192.168.1.204":
                    state["bootstrap"] = True
                    state["link"] = True
                return cli.CommandResult(0, "Up.", "")
            if remote == "ip -4 addr show eth0":
                out = "inet 192.168.50.2/24\n" if state["link"] else ""
                return cli.CommandResult(0, out, "")
        return cli.CommandResult(0, "", "")

    ctx = make_ctx(tmp_path, runner=runner)
    actions = cli.ensure_pi_link(ctx, bootstrap_host="192.168.1.204")
    assert any("192.168.1.204" in action for action in actions)
    assert any(
        args[-2] == "otxwes@192.168.1.204"
        and args[-1] == "cd ~/presence-bench && ./scripts/choir-link.sh up"
        for args in calls if args[0] == "ssh"
    )


def test_ensure_pi_env_updates_osc_host_with_backup(tmp_path):
    calls = []
    state = {"fixed": False}

    def runner(args, input_text=None, timeout=10.0):
        args = list(args)
        calls.append(args)
        if args[0] == "ssh":
            remote = args[-1]
            if remote == "cat /etc/presence.env":
                host = "192.168.50.1" if state["fixed"] else "192.168.1.156"
                return cli.CommandResult(0, f"OSC_HOST={host}\nWIFI_PORT=/dev/w\n", "")
            if "presence.env.bak." in remote:
                state["fixed"] = True
                return cli.CommandResult(0, "", "")
        return cli.CommandResult(0, "", "")

    ctx = make_ctx(tmp_path, runner=runner)
    action = cli.ensure_pi_env(ctx)
    assert action == "set OSC_HOST=192.168.50.1 in /etc/presence.env (backup kept)"
    fix_cmd = next(args[-1] for args in calls if args[0] == "ssh" and "presence.env.bak." in args[-1])
    assert "cp /etc/presence.env /etc/presence.env.bak." in fix_cmd
    assert "sudo -n sed -i" in fix_cmd
    assert "OSC_HOST=192.168.50.1" in fix_cmd

    calls.clear()
    assert cli.ensure_pi_env(ctx) is None


def test_ensure_pi_services_starts_and_restarts(tmp_path):
    calls = []
    state = {"started": False, "restarted": False}

    def runner(args, input_text=None, timeout=10.0):
        args = list(args)
        calls.append(args)
        if args[0] == "ssh":
            remote = args[-1]
            if "systemctl is-active" in remote:
                out = "active\nactive\nactive\n" if state["started"] else "inactive\nactive\nactive\n"
                return cli.CommandResult(0 if state["started"] else 3, out, "")
            if "systemctl start presence.target" in remote:
                state["started"] = True
                return cli.CommandResult(0, "", "")
            if "systemctl restart presence-feed" in remote:
                state["restarted"] = True
                return cli.CommandResult(0, "", "")
        return cli.CommandResult(0, "", "")

    ctx = make_ctx(tmp_path, runner=runner)
    actions = cli.ensure_pi_services(ctx)
    assert "started presence.target" in actions
    assert any("systemctl start presence.target" in args[-1] for args in calls if args[0] == "ssh")

    actions = cli.ensure_pi_services(ctx, restart_feed=True)
    assert "restarted presence-feed to apply OSC_HOST" in actions
    assert any("systemctl restart presence-feed" in args[-1] for args in calls if args[0] == "ssh")


def test_wait_for_state_polls_until_fresh(tmp_path):
    sleeps = []
    stale = {"ts": 100.0, "stale": True, "density": 12, "wifi_aps": 7, "wifi_busy": 5.0, "rf_warmth": 0.4}
    fresh = {"ts": 101.0, "stale": False, "density": 12, "wifi_aps": 7, "wifi_busy": 5.0, "rf_warmth": 0.4}
    ctx = make_ctx(tmp_path, samples=[stale, fresh])
    ctx.sleeper = sleeps.append
    assert cli.wait_for_state(ctx) is True
    assert sleeps == [1.0]

    sleeps.clear()
    ctx2 = make_ctx(tmp_path, samples=[stale, stale, stale])
    ctx2.sleeper = sleeps.append
    assert cli.wait_for_state(ctx2, timeout=3) is False
    assert len(sleeps) <= 3


def make_up_bench(tmp_path):
    state = {"mac_set": False, "link": False, "env_fixed": False, "started": False}
    calls = []

    def runner(args, input_text=None, timeout=10.0):
        args = list(args)
        calls.append(args)
        key = " ".join(args)
        if args[:2] == ["networksetup", "-getinfo"]:
            ip = "192.168.50.1" if state["mac_set"] else "169.254.1.2"
            return cli.CommandResult(0, f"Manual Configuration\nIP address: {ip}\n", "")
        if args[:2] == ["networksetup", "-setmanual"]:
            state["mac_set"] = True
            return cli.CommandResult(0, "", "")
        if args[0] == "ping":
            return cli.CommandResult(0 if state["link"] else 1, "", "")
        if args[0] == "ssh":
            remote = args[-1]
            if remote == "hostname":
                return cli.CommandResult(0, "sniffer\n", "")
            if "choir-link.sh up" in remote:
                state["link"] = True
                return cli.CommandResult(0, "Up.", "")
            if remote.startswith("ip -4 addr show eth0"):
                out = "inet 192.168.50.2/24\nchoir-link:802-3-ethernet:eth0\n" if state["link"] else ""
                return cli.CommandResult(0, out, "")
            if remote == "cat /etc/presence.env":
                host = "192.168.50.1" if state["env_fixed"] else "192.168.1.156"
                return cli.CommandResult(0, f"OSC_HOST={host}\nWIFI_PORT=/dev/w\nBLE_PORT=/dev/b\n", "")
            if "presence.env.bak." in remote:
                state["env_fixed"] = True
                return cli.CommandResult(0, "", "")
            if "systemctl is-active" in remote:
                out = "active\nactive\nactive\n" if state["started"] else "inactive\nactive\nactive\n"
                return cli.CommandResult(0 if state["started"] else 3, out, "")
            if "systemctl start presence.target" in remote:
                state["started"] = True
                return cli.CommandResult(0, "", "")
            if "systemctl restart presence-feed" in remote:
                return cli.CommandResult(0, "", "")
            return make_runner()(args, input_text, timeout)
        if "build_max_amxd.py" in key:
            return cli.CommandResult(0, "OK\n", "")
        return cli.CommandResult(0, "", "")

    samples = [
        {"ts": 100.0, "stale": False, "density": 12, "wifi_aps": 7, "wifi_busy": 5.0, "rf_warmth": 0.4},
        {"ts": 101.0, "stale": False, "density": 12, "wifi_aps": 7, "wifi_busy": 5.0, "rf_warmth": 0.4},
        {"ts": 102.0, "stale": False, "density": 12, "wifi_aps": 7, "wifi_busy": 5.0, "rf_warmth": 0.4},
    ]
    ctx = make_ctx(tmp_path, runner=runner, samples=samples)
    return ctx, calls


def test_run_up_returns_actions_and_check_results(tmp_path, capsys):
    ctx, calls = make_up_bench(tmp_path)
    actions, results = cli.run_up(ctx)
    assert 'set "USB 10/100/1000 LAN" to 192.168.50.1/24' in actions
    assert "activated choir-link on Pi eth0" in actions
    assert "set OSC_HOST=192.168.50.1 in /etc/presence.env (backup kept)" in actions
    assert "started presence.target" in actions
    assert "restarted presence-feed to apply OSC_HOST" in actions
    assert all(r.ok for r in results), results

    ctx2, _ = make_up_bench(tmp_path)
    assert cli.main(["up"], ctx=ctx2) == 0
    out = capsys.readouterr().out
    assert "ACTION  " in out
    assert out.index("ACTION  ") < out.index("[Link]")


FRESH = {"ts": 100.0, "stale": False, "density": 12, "wifi_aps": 7, "wifi_busy": 5.0, "rf_warmth": 0.4}
LIVE_LSOF = "Live    123 jackhuang 144u IPv4 0x0 0t0 UDP *:9090\n"


def test_demo_installs_plugin_when_missing(tmp_path):
    repo = tmp_path / "repo"
    (repo / "maxforlive").mkdir(parents=True)
    (repo / "maxforlive" / "choir_layer.amxd").write_bytes(b"amxd")
    (repo / "maxforlive" / "voice.maxpat").write_bytes(b"voice")
    home = tmp_path / "home"
    home.mkdir()

    def install(args, input_text=None, timeout=10.0):
        device = (home / "Music" / "Ableton" / "User Library" / "Presets" /
                  "Audio Effects" / "Max Audio Effect" / "choir")
        device.mkdir(parents=True, exist_ok=True)
        (device / "choir_layer.amxd").write_bytes(b"amxd")
        (device / "voice.maxpat").write_bytes(b"voice")
        maxlib = home / "Documents" / "Max 9" / "Library"
        maxlib.mkdir(parents=True, exist_ok=True)
        (maxlib / "voice.maxpat").write_bytes(b"voice")
        return cli.CommandResult(0, "installed\n", "")

    runner = make_runner({
        "--install": install,
        "lsof": (0, LIVE_LSOF, ""),
    })
    ctx = make_ctx(tmp_path, runner=runner, samples=[dict(FRESH, ts=float(i)) for i in range(3)],
                   repo=repo, home=home)
    actions, results = cli.run_demo(ctx)
    assert "installed choir_layer.amxd + voice.maxpat from repo" in actions
    plugin = next(r for r in results if r.name == "choir_layer installed and matches repo")
    assert plugin.ok is True


def test_demo_launches_live_when_not_running(tmp_path):
    opened = []
    live = {"up": False}

    def runner(args, input_text=None, timeout=10.0):
        args = list(args)
        if args[0] == "lsof":
            return cli.CommandResult(0, LIVE_LSOF if live["up"] else "", "")
        if args[0] == "pgrep":
            return cli.CommandResult(1, "", "")
        return make_runner()(args, input_text, timeout)

    def opener(app):
        opened.append(app)
        live["up"] = True

    ctx = make_ctx(tmp_path, runner=runner)
    ctx.opener = opener
    actions, result = cli.ensure_live_loaded(ctx)
    assert opened == ["Ableton Live 12 Suite.app"]
    assert "launched Ableton Live" in actions
    assert result.name == "Live bound to UDP 9090 (choir_layer loaded)"
    assert result.ok is True


def test_demo_fails_when_live_never_binds_9090(tmp_path, capsys):
    def runner(args, input_text=None, timeout=10.0):
        args = list(args)
        if args[0] == "lsof":
            return cli.CommandResult(0, "", "")
        if args[0] == "pgrep":
            return cli.CommandResult(0, "123\n", "")
        return make_runner()(args, input_text, timeout)

    ctx = make_ctx(tmp_path, runner=runner)
    _, result = cli.ensure_live_loaded(ctx, timeout=3)
    assert result.ok is False
    assert "load choir_layer" in result.detail

    ctx2 = make_ctx(tmp_path, runner=runner,
                    samples=[dict(FRESH, ts=float(i)) for i in range(3)])
    assert cli.main(["demo"], ctx=ctx2) == 1
    assert "FAIL" in capsys.readouterr().out


def test_main_demo_prints_ready_and_visual_url(tmp_path, capsys):
    runner = make_runner({"lsof": (0, LIVE_LSOF, "")})
    ctx = make_ctx(tmp_path, runner=runner,
                   samples=[dict(FRESH, ts=float(i)) for i in range(3)])
    assert cli.main(["demo"], ctx=ctx) == 0
    out = capsys.readouterr().out
    assert "Ready" in out
    assert "http://192.168.50.2:8080/" in out


def test_format_feed_compact_summary():
    state = {
        "ts": 100.0, "stale": False, "density": 17, "churn": 0.17,
        "proximity": 0.575, "band_balance": 1.0, "rf_warmth": 0.574,
        "wifi_aps": 9, "wifi_busy": 3.2, "purity": 0.679, "interference": 0.321,
    }
    out = cli.format_feed(state, now=0.0)
    assert out.startswith("Choir live — ")
    assert "fresh" in out
    for piece in ("density 17", "churn 0.17", "proximity 0.58", "balance +1.00",
                  "aps 9", "busy 3.2", "warmth 0.57", "purity 0.68", "interference 0.32"):
        assert piece in out, (piece, out)
    assert "stale" in cli.format_feed(dict(state, stale=True), now=0.0)


def test_feed_once_prints_summary_and_exits_zero(tmp_path):
    state = {"ts": 100.0, "stale": False, "density": 17, "churn": 0.17,
             "proximity": 0.575, "band_balance": 1.0, "rf_warmth": 0.574,
             "wifi_aps": 9, "wifi_busy": 3.2, "purity": 0.679, "interference": 0.321}
    ctx = make_ctx(tmp_path, samples=[state])
    stream = io.StringIO()
    assert cli.run_feed(ctx, once=True, stream=stream, is_tty=False) == 0
    assert "density 17" in stream.getvalue()
    assert "fresh" in stream.getvalue()


def test_feed_once_unreachable_returns_one(tmp_path):
    ctx = make_ctx(tmp_path, samples=[OSError("down")])
    stream = io.StringIO()
    assert cli.run_feed(ctx, once=True, stream=stream, is_tty=False) == 1
    out = stream.getvalue()
    assert "unreachable" in out.lower() and "down" in out


def test_feed_once_handles_ctrl_c(tmp_path):
    ctx = make_ctx(tmp_path)

    def interrupted(_config):
        raise KeyboardInterrupt

    ctx.state_fetcher = interrupted
    stream = io.StringIO()
    assert cli.run_feed(ctx, once=True, stream=stream, is_tty=False) == 0
    assert stream.getvalue() == ""


def test_feed_once_malformed_state_returns_one(tmp_path):
    ctx = make_ctx(tmp_path, samples=[{"stale": False}])
    stream = io.StringIO()
    assert cli.run_feed(ctx, once=True, stream=stream, is_tty=False) == 1
    out = stream.getvalue()
    assert "error" in out.lower()


def test_feed_live_retries_errors_and_handles_ctrl_c(tmp_path):
    state = {"ts": 100.0, "stale": False, "density": 17, "churn": 0.17,
             "proximity": 0.575, "band_balance": 1.0, "rf_warmth": 0.574,
             "wifi_aps": 9, "wifi_busy": 3.2, "purity": 0.679, "interference": 0.321}
    ctx = make_ctx(tmp_path, samples=[OSError("down"), state])
    sleeps = []

    def sleeper(seconds):
        sleeps.append(seconds)
        if len(sleeps) == 2:
            raise KeyboardInterrupt

    ctx.sleeper = sleeper
    stream = io.StringIO()
    assert cli.run_feed(ctx, interval=0.5, stream=stream, is_tty=False) == 0
    out = stream.getvalue()
    assert "unreachable" in out.lower()
    assert "density 17" in out
    assert sleeps == [0.5, 0.5]
    assert "\x1b[" not in out


def test_feed_live_tty_uses_ansi_redraw(tmp_path):
    state = {"ts": 100.0, "stale": False, "density": 17, "churn": 0.17,
             "proximity": 0.575, "band_balance": 1.0, "rf_warmth": 0.574,
             "wifi_aps": 9, "wifi_busy": 3.2, "purity": 0.679, "interference": 0.321}
    ctx = make_ctx(tmp_path, samples=[state])
    ctx.sleeper = lambda _s: (_ for _ in ()).throw(KeyboardInterrupt)
    stream = io.StringIO()
    assert cli.run_feed(ctx, stream=stream, is_tty=True) == 0
    out = stream.getvalue()
    assert out.startswith("\x1b[2J\x1b[H")
    assert "density 17" in out


def test_main_feed_once_and_interval_validation(tmp_path, capsys):
    state = {"ts": 100.0, "stale": False, "density": 17, "churn": 0.17,
             "proximity": 0.575, "band_balance": 1.0, "rf_warmth": 0.574,
             "wifi_aps": 9, "wifi_busy": 3.2, "purity": 0.679, "interference": 0.321}
    ctx = make_ctx(tmp_path, samples=[state])
    assert cli.main(["feed", "--once"], ctx=ctx) == 0
    assert "density 17" in capsys.readouterr().out

    ctx2 = make_ctx(tmp_path, samples=[state])
    assert cli.main(["feed", "--once", "--interval", "0"], ctx=ctx2) == 2
    assert "must be > 0" in capsys.readouterr().err
