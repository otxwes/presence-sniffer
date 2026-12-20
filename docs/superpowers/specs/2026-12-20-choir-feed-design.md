# The Choir — `choir feed` live sensor summary — design

**Date:** 2026-12-20
**Status:** approved 2026-12-20
**Project:** presence-sniffer
**Related:** `docs/superpowers/specs/2026-12-20-choir-cli-design.md`

## Intent and why

The operator can verify the bench with `choir check`/`up`/`demo`, but there is
no compact way to watch the room's sensor lanes live from the terminal while
setting up or running the demo. The raw journal stream is noisy; a compact,
refreshing summary of the existing aggregate state is easier to read.

## Goals

- Add `choir feed` subcommand with `--interval SECONDS` (default 1.0) and
  `--once`.
- Poll the existing Pi `http://192.168.50.2:8080/state.json` over HTTP at the
  interval; no Pi code changes and no SSH per refresh.
- Show a compact block with:
  - header: local time + `fresh`/`stale` status
  - `presence`: density, churn, proximity, band_balance
  - `ALFA env`: wifi_aps, wifi_busy
  - `RTL-SDR`: rf_warmth
  - `purity`: purity, interference
- Redraw in place on a TTY (clear screen/home) using ANSI codes; print plain
  sequential blocks when stdout is not a TTY or with `--once`.
- On unreachable/malformed `/state.json`: show a clear error line and keep
  retrying in live mode; `--once` exits 1. Ctrl-C exits cleanly (0).
- Unit tests for formatting, fresh/stale/unreachable/error handling, `--once`,
  interval/loop behavior with injected fetcher/sleeper; README/RUNBOOK mention.

## Non-goals

- No changes to Pi aggregator, visual server, OSC, or session logging.
- No raw per-device event stream or journal tailing.
- No sound-lane display (`/state.json` does not include sound fields).
- No new dependencies; stdlib only.

## Anti-goals

- Freezing/crashing when the Pi or visual server is down; no traceback.
- Unreadable output in a pipe/log; ANSI only on a TTY.

## Constraints

- Runs on the Mac in the repo venv; reuses `Config`, `fetch_state`,
  `CliContext`, and the existing `choir` console entry point.
- Default `--interval` must be > 0; tests use injected `state_fetcher` and
  `sleeper` so they do not sleep or hit the network.

## Approaches considered

- **A. Poll `/state.json` and render a compact summary (chosen):** already
  aggregates every sensor lane at 2 Hz, fast, no SSH, easy to test.
- **B. Tail `journalctl -u presence-feed -f` over SSH:** shows raw
  `[event]`/`[env]`/`[rf]`/`[snapshot]` lines; noisy and not compact.
- **C. Tail the session JSONL log over SSH:** structured snapshots/purity/
  sound but lags/changes file per service restart and needs SSH polling.

## Design

- `src/presence/cli.py`: add `feed` subparser (`--interval` float default 1.0,
  `--once` flag), pure `format_feed(state: dict, now: float | None = None) -> str`,
  `run_feed(ctx, *, interval: float = 1.0, once: bool = False, stream=sys.stdout, is_tty=None) -> int`.
  Live loop catches fetch/JSON errors, prints the error block/line, sleeps via
  `ctx.sleeper(interval)`, repeats until `KeyboardInterrupt` → return 0.
  `--once` prints one block (or error) and returns 0/1.
- TTY redraw: ANSI clear/home only when `is_tty` true (default
  `stream.isatty()`); non-TTY prints blocks separated by a blank line.
- Formatting helpers for numbers: keep existing `/state.json` values readable
  (e.g. `balance` with sign, `proximity` 2 decimals, purity/interference 2–3).
- Tests in `tests/test_cli.py` with fake `state_fetcher`/`sleeper` and
  `io.StringIO` streams; docs in `README.md` and `docs/RUNBOOK.md`.

## Left to the builder

- Exact block layout/padding (as long as fields are labeled and compact).
- Whether live TTY mode clears the whole screen (`\x1b[2J\x1b[H`) or just homes
  the cursor; clear+home is simplest and acceptable.
- Whether to print a short footer hint (`Ctrl-C to stop`) in live mode.
