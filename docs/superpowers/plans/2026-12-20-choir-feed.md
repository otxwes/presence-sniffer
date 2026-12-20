# Choir Feed Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add `choir feed`, a compact live terminal summary of the Pi sensor state polled from `/state.json`.

**Architecture:** Extend `src/presence/cli.py` with `format_feed`, `run_feed`, and a `feed` subparser using the existing `CliContext`/`fetch_state`; redraw in place only on a TTY, print plain blocks otherwise. Tests inject fake `state_fetcher`/`sleeper` and `io.StringIO` streams.

**Tech Stack:** Python 3.11+ stdlib only (`argparse`, `time`, `io`, ANSI escape codes), pytest, existing `choir` entry point.

**Spec:** `docs/superpowers/specs/2026-12-20-choir-feed-design.md`

## Global Constraints

- Runs on the Mac in the repo venv via existing `choir` console script; reuses `Config`, `fetch_state`, `CliContext`.
- Polls `http://192.168.50.2:8080/state.json` over HTTP at `--interval` seconds (default 1.0); no Pi changes and no per-refresh SSH.
- Options: `--interval SECONDS` (must be > 0) and `--once`.
- Compact block fields: local time + fresh/stale, presence (density, churn, proximity, balance), ALFA env (aps, busy), RTL-SDR (warmth), purity (purity, interference).
- ANSI clear/home only when stdout is a TTY; plain sequential blocks when piped or `--once`.
- Unreachable/malformed state: clear error line, no traceback; live mode retries, `--once` exits 1; Ctrl-C exits 0.
- No new dependencies; no changes to Pi runtime/OSC/session logging.

## Review Focus

- `/state.json` unreachable or malformed JSON/missing fields: clear error line, no traceback, `--once` exits 1, live loop keeps polling.
- Stale state (`stale: true`): header clearly shows `stale` (not `fresh`).
- Non-TTY output (pipe/file): no ANSI escapes; blocks are readable sequentially.
- Ctrl-C during polling/sleep: exits cleanly with 0 and no traceback.
- Non-positive `--interval`: rejected with a clear message/exit 2 instead of busy-looping.

---

### Task 1: `choir feed` compact live summary

**Files:**
- Modify: `src/presence/cli.py`
- Modify: `tests/test_cli.py`
- Modify: `README.md`, `docs/RUNBOOK.md`
- Include: `docs/superpowers/specs/2026-12-20-choir-feed-design.md` and `docs/superpowers/plans/2026-12-20-choir-feed.md`

**Interfaces:**
- Consumes: existing `CliContext`, `Config`, `fetch_state`, `main`, `build_parser` in `src/presence/cli.py`.
- Produces:
  - `format_feed(state: dict, now: float | None = None) -> str`
  - `run_feed(ctx: CliContext, *, interval: float = 1.0, once: bool = False, stream=sys.stdout, is_tty: bool | None = None) -> int`
  - `feed` subparser in `build_parser()` with `--interval` (float, default 1.0) and `--once` (store_true); `main` dispatch with non-positive interval rejection returning 2.

- [ ] **Step 1: Write failing `format_feed` / `run_feed` tests**

Add to `tests/test_cli.py` (import `io` at top):

```python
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
```

- [ ] **Step 2: Run tests and verify they fail**

Run: `.venv/bin/python -m pytest tests/test_cli.py -q`
Expected: FAIL for missing `format_feed`/`run_feed`/`feed` subcommand.

- [ ] **Step 3: Implement `format_feed`, `run_feed`, and `feed` subcommand**

- `format_feed(state: dict, now: float | None = None) -> str`:
  - `stamp = time.strftime("%H:%M:%S", time.localtime(time.time() if now is None else now))`
  - `status = "stale" if state.get("stale") else "fresh"`
  - Return exactly these five lines joined by `\n`:
    ```
    Choir live — {stamp}   {status}
    presence   density {state['density']}   churn {float(state['churn']):.2f}   proximity {float(state['proximity']):.2f}   balance {float(state['band_balance']):+.2f}
    ALFA env   aps {state['wifi_aps']}   busy {float(state['wifi_busy']):.1f}
    RTL-SDR    warmth {float(state['rf_warmth']):.2f}
    purity     {float(state['purity']):.2f}   interference {float(state['interference']):.2f}
    ```
  - Missing keys raise `KeyError`/`ValueError` naturally (caught by `run_feed`).
- `run_feed(ctx, *, interval=1.0, once=False, stream=sys.stdout, is_tty=None) -> int`:
  - `tty = stream.isatty() if is_tty is None else is_tty`
  - Helper `_feed_error(exc: Exception) -> str`: return `f"Choir live — unreachable: {exc}"` for `OSError`, else `f"Choir live — error: {exc}"`.
  - `once`: try `state = ctx.state_fetcher(ctx.config)` and `block = format_feed(state)`; write `block + "\n"`, flush, return 0. On `Exception as exc`: write `_feed_error(exc) + "\n"`, flush, return 1.
  - live: wrap loop in `try: ... except KeyboardInterrupt: return 0`. Each iteration: try fetch+format; on `Exception as exc`, block = `_feed_error(exc)`. If `tty`: write `"\x1b[2J\x1b[H"` then `block + "\n"`; else write `block + "\n\n"`. Flush; `ctx.sleeper(interval)`.
- `build_parser`: add `feed` subparser with `--interval` (type float, default 1.0, metavar "SECONDS") and `--once` (`action="store_true"`).
- `main`: for `feed`, if `args.interval <= 0`: print `"choir feed: --interval must be > 0"` to `sys.stderr` and return 2; else `return run_feed(ctx, interval=args.interval, once=args.once)`.
- Docs: add `choir feed` line to README quick-start block and a short mention in `docs/RUNBOOK.md` (e.g. step 5 Visual or step 1) showing `choir feed` for a compact live terminal summary.

- [ ] **Step 4: Run tests and verify all pass**

Run: `.venv/bin/python -m pytest tests/test_cli.py -q && .venv/bin/python -m pytest -q`
Expected: all tests pass (existing + new feed tests), only the pre-existing `test_core.py` warning.

- [ ] **Step 5: Verify CLI live**

Run:
```bash
.venv/bin/choir feed --help
.venv/bin/choir feed --once
```
Expected: `--help` lists `--interval` and `--once`; `feed --once` prints the compact five-line block with fresh state and exits 0. Optionally run `.venv/bin/choir feed` briefly and Ctrl-C to confirm in-place redraw and clean exit.

- [ ] **Step 6: Commit**

```bash
git add src/presence/cli.py tests/test_cli.py README.md docs/RUNBOOK.md docs/superpowers/specs/2026-12-20-choir-feed-design.md docs/superpowers/plans/2026-12-20-choir-feed.md
git commit -m "feat: add choir feed live sensor summary"
```
