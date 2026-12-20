# The Choir — `choir` bench/demo CLI — design

**Date:** 2026-12-20
**Status:** proposed
**Project:** presence-sniffer
**Related:** `docs/NETWORK.md`, `docs/RUNBOOK.md`, `docs/ABLETON.md`

## Intent and why

Setting up the bench and demo currently means remembering a chain of manual
commands across the Mac and the Pi: static IP checks, `ping`, SSH, systemd,
`preflight.sh`, `tcpdump`, `lsof`, plugin build/install, and Live checks. The
operator wants one friendly command that (1) confirms the whole bench is
online and every sensor/OSC path is live over the private Ethernet link, and
(2) prepares the demo so Ableton Live is ready to use `choir_layer`.

## Goals

- Add a single `choir` CLI (also `python -m presence.cli`) installed from the
  repo's venv via `[project.scripts]`.
- `choir check` — grouped PASS/FAIL report covering:
  - Mac private-link adapter has `192.168.50.1/24`; Pi `192.168.50.2` pings
    and accepts SSH.
  - Pi `choir-link` active on `eth0` (`192.168.50.2/24`, autoconnect);
    `presence.target`, `presence-feed`, `presence-wifi-env` active.
  - `OSC_HOST=192.168.50.1` and no placeholders in `/etc/presence.env`;
    baseline present; control listener UDP 9091 bound.
  - Sensors: ALFA `wlan1` monitor mode, both XIAO serial by-id devices
    present, and the live visual state (`/state.json`) fresh and advancing
    with each lane reporting: `density > 0`, `wifi_aps > 0`/`wifi_busy`
    present, and `rf_warmth > 0` within a short settle window.
  - OSC actually traversing the cable: short `tcpdump` on Pi `eth0` sees
    UDP packets to `192.168.50.1:9090` (no reliance on Wi-Fi).
  - Plugin installed and current: `choir_layer.amxd` + `voice.maxpat` in the
    User Library and `~/Documents/Max 9/Library/voice.maxpat` match the repo.
- `choir up` — idempotently bring the bench online: set the Mac adapter
  address if needed, activate Pi `choir-link` if needed, fix `OSC_HOST` (with
  backup) if wrong, start `presence.target`, wait for fresh state, then run
  the full `check`. Optional `--bootstrap-host` lets it SSH over another
  address (e.g. bench Wi-Fi) to run `choir-link.sh up` when `.2` is not yet
  reachable.
- `choir demo` — ensure the plugin is built/installed from the repo, run
  `up`/`check`, launch Ableton Live if it is not running, wait for Live to
  bind UDP 9090 (`choir_layer` loaded), and print the visual URL + next step.
  It does not attempt to inject the device into a Live set.

## Non-goals

- No replacement for the existing Pi scripts (`preflight.sh`,
  `choir-link.sh`, `build_max_amxd.py`, etc.); the CLI reuses them where
  practical.
- No baseline capture, sensitivity control, recording, or test-OSC commands
  in this first version (easy follow-up subcommands later).
- No changes to sensing, OSC protocol, Max patches, or the Pi runtime.
- No committed Ableton session or automatic Live-set editing.

## Anti-goals

- Silent partial setup: every check must print PASS/FAIL with the reason and
  exit non-zero on any FAIL.
- Hiding failures behind Wi-Fi: the OSC verification must prove traffic on
  `eth0` to `192.168.50.1`.
- Destructive config edits: `/etc/presence.env` changes keep a timestamped
  backup; existing user-edited installed `.amxd` is only overwritten by
  `demo` because the repo `.maxpat` is the documented source of truth.

## Constraints

- Runs on the Mac; orchestrates the Pi via SSH (`otxwes@192.168.50.2`) with
  passwordless sudo already configured on the bench.
- Python 3.11+, stdlib only in `cli.py` (no new dependency); existing
  `python-osc`/pytest stay as-is.
- Defaults match docs: Mac `192.168.50.1`, Pi `192.168.50.2`, service
  `"USB 10/100/1000 LAN"`, user `otxwes`, repo checkout on Pi
  `~/presence-bench`; overridable by env vars (`CHOIR_PI_HOST`,
  `CHOIR_PI_USER`, `CHOIR_MAC_IP`, `CHOIR_MAC_SERVICE`).

## Approaches considered

- **A. Python CLI (`src/presence/cli.py` + console script)** — chosen:
  testable, structured checks, conditional fix-then-verify logic, reuses
  Python packaging/venv already in the repo.
- **B. Shell wrapper (`scripts/choir.sh`)** — simple but weak JSON/error
  handling and harder to test.
- **C. Makefile/justfile shortcuts** — minimal but not a real CLI and poor
  diagnostics.

## Design

- **Files:** `src/presence/cli.py` (argparse subcommands `check`, `up`,
  `demo`), `pyproject.toml` (`[project.scripts] choir = "presence.cli:main"`),
  `tests/test_cli.py`, README/RUNBOOK quick-start updates.
- **Structure:** small pure helpers for parsing command/JSON outputs and
  evaluating checks; thin `subprocess` runner injectable for tests; command
  handlers compose probes + actions. Checks are grouped (`Link`, `Pi`,
  `Sensors`, `OSC over cable`, `Plugin`) with PASS/FAIL lines and a summary;
  exit 0 only if all PASS.
- **Output:** human-readable grouped report; actions in `up`/`demo` print
  what they changed (`set en5 to 192.168.50.1/24`, `started presence.target`,
  `installed choir_layer.amxd`, etc.).
- **`demo` Live flow:** compare installed plugin files to repo; run
  `scripts/build_max_amxd.py --install` if missing/different; if Live process
  is absent, `open -a "Ableton Live 12 Suite.app"`; poll
  `lsof -nP -iUDP:9090` (or equivalent) up to ~20 s; if still absent, print
  “load choir_layer on your source track and rerun `choir demo`” and exit 1.
- **Verification:** unit tests with fake runners/fixtures cover pass/fail
  aggregation, state parsing/sensor checks, config checks, and action
  planning; live verification on the bench with `choir check`, `choir up`,
  and `choir demo` (with Live open/closed), plus existing pytest suite.

## Left to the builder

- Exact wording/formatting of the PASS/FAIL report and summary.
- Whether `up` polls up to a fixed timeout (default ~15 s) for fresh state
  and `rf_warmth`.
- Whether `demo` opens the visual URL in a browser (default: print it only).
