"""V1 visibility meter: an aggregate-only, instrument-like room display.

The page shows *signals*, never people: density, purity, and the environment
bands are aggregate numbers with no per-device identifiers. A deterministic
canvas field turns density into a ring of anonymous dots — positions are
generated from the dot index, not from any device.
"""
from __future__ import annotations

import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .events import PresenceSnapshot
from .purity import PurityScore

STALE_AFTER = 3.0  # seconds without an update before the meter reports loss


class _Ready:
    """Already-completed awaitable.

    ``on_snapshot`` / ``on_purity`` update state synchronously and return this,
    so they work both as ``EventBus`` handlers (the bus awaits the return
    value) and as plain calls from tests.
    """

    __slots__ = ()

    def __await__(self):
        return iter(())


class VisualState:
    """Latest aggregate snapshot + purity, with a staleness clock."""

    def __init__(self) -> None:
        self.updated_at: float = 0.0
        self._snapshot = PresenceSnapshot(ts=0.0)
        self._purity = PurityScore(ts=0.0, value=1.0, interference=0.0)

    def on_snapshot(self, snap: PresenceSnapshot) -> _Ready:
        self._snapshot = snap
        self.updated_at = time.time()
        return _Ready()

    def on_purity(self, score: PurityScore) -> _Ready:
        self._purity = score
        self.updated_at = time.time()
        return _Ready()

    def to_dict(self, now: float | None = None) -> dict:
        now = time.time() if now is None else now
        snap = self._snapshot
        purity = self._purity
        stale = self.updated_at == 0.0 or now - self.updated_at > STALE_AFTER
        return {
            "ts": self.updated_at,
            "stale": stale,
            "density": snap.density,
            "churn": round(snap.churn, 2),
            "proximity": round(snap.proximity, 3),
            "band_balance": round(snap.band_balance, 3),
            "rf_warmth": round(snap.rf_warmth, 3),
            "wifi_aps": snap.wifi_aps,
            "wifi_busy": round(snap.wifi_busy, 2),
            "purity": round(purity.value, 3),
            "interference": round(purity.interference, 3),
        }


class VisualServer:
    """Serve the meter page and ``/state.json`` from a daemon thread."""

    def __init__(self, state: VisualState, host: str = "0.0.0.0",
                 port: int = 8080) -> None:
        self.state = state
        self.host = host
        self.port = port
        self._server: ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None

    def start(self) -> int:
        state = self.state

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:  # noqa: N802 (stdlib naming)
                if self.path == "/":
                    self._send(200, "text/html; charset=utf-8",
                               PAGE_HTML.encode("utf-8"))
                elif self.path == "/state.json":
                    self._send(200, "application/json",
                               json.dumps(state.to_dict()).encode("utf-8"),
                               cache_control="no-store")
                else:
                    self._send(404, "text/plain; charset=utf-8", b"not found")

            def _send(self, code: int, content_type: str, body: bytes,
                      cache_control: str = "no-store") -> None:
                self.send_response(code)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", cache_control)
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args) -> None:  # noqa: A002
                """Silence per-request logging."""

        server = ThreadingHTTPServer((self.host, self.port), Handler)
        server.daemon_threads = True
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self._server = server
        self._thread = thread
        return server.server_address[1]

    def stop(self) -> None:
        server, thread = self._server, self._thread
        self._server = self._thread = None
        if server is not None:
            server.shutdown()
            server.server_close()
        if thread is not None:
            thread.join(timeout=2.0)


PAGE_HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>THE CHOIR</title>
<style>
  :root {
    --bg: #080a0b;
    --ink: #d8d2c4;
    --dim: #6f6a60;
    --line: #23262a;
    --warm: #c9a227;
    --cool: #7fa6a0;
  }
  * { box-sizing: border-box; }
  html, body { height: 100%; margin: 0; }
  body {
    background: radial-gradient(circle at 50% 32%, #111518 0%, var(--bg) 72%);
    color: var(--ink);
    font-family: "SFMono-Regular", "IBM Plex Mono", Menlo, monospace;
    display: flex; align-items: center; justify-content: center;
    letter-spacing: 0.04em;
  }
  main { width: min(92vw, 860px); padding: 5vh 0; }
  h1 {
    font-size: clamp(2rem, 7vw, 4.2rem); font-weight: 400;
    letter-spacing: 0.28em; margin: 0 0 0.5rem;
  }
  .sub {
    color: var(--dim); font-size: 0.72rem; letter-spacing: 0.34em;
    text-transform: uppercase;
  }
  .meter { margin: 2.6rem 0 2rem; }
  .meter-head {
    display: flex; justify-content: space-between; align-items: baseline;
    font-size: 0.68rem; color: var(--dim); letter-spacing: 0.24em;
    text-transform: uppercase; margin-bottom: 0.7rem;
  }
  .bar {
    height: 10px; border: 1px solid var(--line); background: #0d1012;
    position: relative; overflow: hidden;
  }
  .bar > i {
    position: absolute; inset: 0 auto 0 0; width: 100%;
    background: linear-gradient(90deg, #4c5b57, var(--warm));
    transition: width 450ms ease;
  }
  .density { font-size: clamp(1.8rem, 4vw, 2.6rem); font-weight: 400; }
  .density small {
    font-size: 0.68rem; color: var(--dim); letter-spacing: 0.28em;
    margin-left: 0.7rem; text-transform: uppercase;
  }
  .bands { display: grid; gap: 0.9rem; margin: 2.2rem 0 0; }
  .band {
    display: grid; grid-template-columns: 7rem 1fr 4rem; gap: 0.9rem;
    align-items: center; font-size: 0.66rem; color: var(--dim);
    letter-spacing: 0.18em; text-transform: uppercase;
  }
  .band .track { height: 2px; background: #1a1e21; position: relative; }
  .band .track > i {
    position: absolute; inset: 0 auto 0 0; width: 0%;
    background: var(--cool); transition: width 450ms ease;
  }
  .band b { font-weight: 400; color: var(--ink); text-align: right; }
  .field-wrap { border-top: 1px solid var(--line); margin-top: 2.8rem; padding-top: 1.6rem; }
  canvas { display: block; width: 100%; height: 260px; }
  .status {
    min-height: 1.2rem; margin-top: 1.4rem; font-size: 0.7rem;
    letter-spacing: 0.26em; text-transform: uppercase; color: var(--dim);
  }
  .foot {
    margin-top: 2.6rem; color: var(--dim); font-size: 0.68rem;
    letter-spacing: 0.3em; text-transform: uppercase;
  }
</style>
</head>
<body>
<main>
  <h1>THE CHOIR</h1>
  <div class="sub">room signal instrument</div>

  <section class="meter">
    <div class="meter-head"><span>purity</span><span id="purity-num">1.000</span></div>
    <div class="bar"><i id="purity-bar"></i></div>
  </section>

  <section class="meter">
    <div class="meter-head"><span>density</span><span>signals in window</span></div>
    <div class="density"><span id="density-num">0</span><small>devices</small></div>
  </section>

  <section class="bands">
    <div class="band">
      <span>access points</span>
      <div class="track"><i id="band-aps"></i></div>
      <b id="aps-num">0</b>
    </div>
    <div class="band">
      <span>busy</span>
      <div class="track"><i id="band-busy"></i></div>
      <b id="busy-num">0</b>
    </div>
    <div class="band">
      <span>warmth</span>
      <div class="track"><i id="band-warmth"></i></div>
      <b id="warmth-num">0.00</b>
    </div>
  </section>

  <section class="field-wrap">
    <canvas id="field"></canvas>
    <div class="status" id="status"></div>
  </section>

  <div class="foot">signals, not people</div>
</main>
<script>
  const $ = (id) => document.getElementById(id);
  const canvas = $('field');
  const ctx = canvas.getContext('2d');
  const GOLDEN = Math.PI * (3 - Math.sqrt(5));
  let last = null;

  function resize() {
    const dpr = window.devicePixelRatio || 1;
    const rect = canvas.getBoundingClientRect();
    canvas.width = Math.max(1, Math.round(rect.width * dpr));
    canvas.height = Math.max(1, Math.round(rect.height * dpr));
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  function drawField(density, stale) {
    const rect = canvas.getBoundingClientRect();
    const w = rect.width;
    const h = rect.height;
    const cx = w / 2;
    const cy = h / 2;
    const maxR = Math.min(w, h) * 0.44;
    ctx.clearRect(0, 0, w, h);

    ctx.strokeStyle = 'rgba(127, 166, 160, 0.10)';
    ctx.lineWidth = 1;
    for (let ring = 1; ring <= 3; ring++) {
      ctx.beginPath();
      ctx.arc(cx, cy, (maxR * ring) / 3, 0, Math.PI * 2);
      ctx.stroke();
    }

    const n = Math.max(0, Math.min(260, density | 0));
    for (let i = 0; i < n; i++) {
      const r = maxR * Math.sqrt((i + 0.5) / Math.max(n, 1));
      const a = i * GOLDEN;
      const x = cx + Math.cos(a) * r;
      const y = cy + Math.sin(a) * r;
      const dot = 1.5 + 1.4 * (1 - r / maxR);
      ctx.beginPath();
      ctx.arc(x, y, dot, 0, Math.PI * 2);
      ctx.fillStyle = stale
        ? 'rgba(216, 210, 196, 0.16)'
        : 'rgba(201, 162, 39, 0.72)';
      ctx.fill();
    }
  }

  function render(s) {
    last = s;
    const stale = !!s.stale;
    const purity = stale ? 1.0 : Math.max(0, Math.min(1, Number(s.purity)));
    const density = Math.max(0, Number(s.density) || 0);
    const aps = Math.max(0, Number(s.wifi_aps) || 0);
    const busy = Math.max(0, Number(s.wifi_busy) || 0);
    const warmth = Math.max(0, Math.min(1, Number(s.rf_warmth) || 0));

    $('purity-bar').style.width = (purity * 100).toFixed(1) + '%';
    $('purity-num').textContent = purity.toFixed(3);
    $('density-num').textContent = String(density);
    $('aps-num').textContent = String(aps);
    $('busy-num').textContent = busy.toFixed(0);
    $('warmth-num').textContent = warmth.toFixed(2);

    $('band-aps').style.width = Math.min(100, (aps / 40) * 100) + '%';
    $('band-busy').style.width = Math.min(100, busy) + '%';
    $('band-warmth').style.width = (warmth * 100) + '%';

    $('status').textContent = stale ? 'signal lost — room at baseline' : '';
    drawField(density, stale);
  }

  async function poll() {
    try {
      const resp = await fetch('/state.json', { cache: 'no-store' });
      if (!resp.ok) throw new Error('status ' + resp.status);
      render(await resp.json());
    } catch (err) {
      render({ stale: true, density: 0, purity: 1.0 });
    }
  }

  resize();
  poll();
  setInterval(poll, 500);
  window.addEventListener('resize', () => {
    resize();
    if (last) render(last);
  });
</script>
</body>
</html>
"""


__all__ = ["PAGE_HTML", "STALE_AFTER", "VisualServer", "VisualState"]
