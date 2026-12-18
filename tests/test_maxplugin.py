"""Structural tests for the Choir Max for Live patches and .amxd builder."""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_max_amxd  # noqa: E402

VOICE = ROOT / "maxforlive" / "voice.maxpat"
CHOIR = ROOT / "maxforlive" / "choir_layer.maxpat"

ADDRESSES = [
    "/density",
    "/churn",
    "/proximity",
    "/band_balance",
    "/rf_warmth",
    "/wifi_aps",
    "/wifi_busy",
    "/purity",
    "/interference",
    "/voice_count",
    "/voice_brightness",
    "/articulation",
    "/shadow",
    "/texture",
    "/color",
    "/dry_wet",
]


def _patcher(path):
    return json.loads(Path(path).read_text())["patcher"]


def _boxes(patcher):
    return {b["box"]["id"]: b["box"] for b in patcher["boxes"]}


def _edges(patcher):
    return [
        (line["patchline"]["source"], line["patchline"]["destination"])
        for line in patcher["lines"]
    ]


def _has_edge(edges, src, src_out, dst, dst_in):
    return ([src, src_out], [dst, dst_in]) in edges


def _check_patchlines(patcher):
    boxes = _boxes(patcher)
    for source, dest in _edges(patcher):
        assert source[0] in boxes, source
        assert dest[0] in boxes, dest
        assert source[1] < boxes[source[0]]["numoutlets"], (source, boxes[source[0]])
        assert dest[1] < boxes[dest[0]]["numinlets"], (dest, boxes[dest[0]])


def test_voice_patch_structure():
    patcher = _patcher(VOICE)
    boxes = _boxes(patcher)
    assert len(boxes) == len(patcher["boxes"]), "duplicate box ids"
    _check_patchlines(patcher)
    texts = [b.get("text", "") for b in boxes.values()]

    for required in ("in 1", "in~ 2", "out~ 1", "thispoly~", "mtof", "line~ 0",
                     "select 1 0", "select 1 2 3 4 5 6 7 8", "1 2500",
                     "0 5000", "*~ 0.1"):
        assert required in texts, required
    assert texts.count("cycle~") == 2
    for note in ("50", "53", "55", "57", "60", "62", "65", "67"):
        assert note in texts, note


def test_choir_patch_structure_and_osc_route():
    patcher = _patcher(CHOIR)
    boxes = _boxes(patcher)
    assert len(boxes) == len(patcher["boxes"]), "duplicate box ids"
    _check_patchlines(patcher)
    texts = [b.get("text", "") for b in boxes.values()]

    for required in ("plugin~", "plugout~", "udpreceive 9090",
                     "poly~ voice 8", "live.thisdevice",
                     "prepend /sensitivity", "udpsend 192.168.50.2 9091",
                     "metro 500", "timer", "> 3000", "select 1", "f 0",
                     "noise~", "*~ 0.06", "clip~ -0.9 0.9"):
        assert required in texts, required
    assert "plugin~ 2" not in texts
    assert "plugout~ 2" not in texts
    assert "* 1." in texts
    assert "*" not in texts
    assert texts.count("overdrive~ 1") == 2
    assert texts.count("comb~ 50 8. 0.8 0.5 0.3") == 2
    assert texts.count("tanh~") == 2
    assert texts.count("clip~ -0.9 0.9") == 2
    assert any(t.startswith("onepole~") for t in texts)

    routes = [t for t in texts if t.startswith("route ")]
    assert len(routes) == 1
    assert routes[0].split()[1:] == ADDRESSES
    route_box = next(b for b in boxes.values() if b.get("text") == routes[0])
    assert route_box["numoutlets"] == 17

    assert not any("OSC-route" in t for t in texts)


def test_choir_voice_count_gate_sequences():
    patcher = _patcher(CHOIR)
    boxes = _boxes(patcher)
    edges = _edges(patcher)
    poly_id = next(bid for bid, b in boxes.items()
                   if b.get("text") == "poly~ voice 8")
    gate_msgs = [bid for bid, b in boxes.items()
                 if b.get("maxclass") == "message"
                 and b.get("text", "").startswith("target 1,")]
    assert len(gate_msgs) == 9
    for n, bid in enumerate(gate_msgs):
        pairs = re.findall(r"target (\d+), ([01])", boxes[bid]["text"])
        assert pairs == [(str(i), "1" if i <= n else "0")
                         for i in range(1, 9)], (n, pairs)
        assert _has_edge(edges, bid, 0, poly_id, 0)
    vc_sel = next(bid for bid, b in boxes.items()
                  if b.get("text") == "select 0 1 2 3 4 5 6 7 8")
    for n, bid in enumerate(gate_msgs):
        assert _has_edge(edges, vc_sel, n, bid, 0)


def test_choir_dials_and_sensitivity_wiring():
    patcher = _patcher(CHOIR)
    boxes = _boxes(patcher)
    edges = _edges(patcher)

    dials = {b.get("varname"): b for b in boxes.values()
             if b.get("maxclass") == "live.dial"}
    expected = {
        "voice_level": (0.0, 1.0, 1.0),
        "shadow_level": (0.0, 1.0, 1.0),
        "master": (0.0, 1.0, 0.9),
        "sensitivity": (0.25, 4.0, 1.0),
    }
    assert set(expected) <= set(dials)
    for name, (lo, hi, init) in expected.items():
        attrs = dials[name]["saved_attribute_attributes"]["valueof"]
        assert attrs["parameter_mmin"] == lo
        assert attrs["parameter_mmax"] == hi
        assert attrs["parameter_initial"] == [init]

    sens_id = next(bid for bid, b in boxes.items()
                   if b.get("varname") == "sensitivity")
    prepend_id = next(bid for bid, b in boxes.items()
                      if b.get("text") == "prepend /sensitivity")
    send_id = next(bid for bid, b in boxes.items()
                   if b.get("text") == "udpsend 192.168.50.2 9091")
    ltd_id = next(bid for bid, b in boxes.items()
                  if b.get("text") == "live.thisdevice")
    assert _has_edge(edges, sens_id, 0, prepend_id, 0)
    assert _has_edge(edges, prepend_id, 0, send_id, 0)
    assert _has_edge(edges, ltd_id, 0, sens_id, 0)
    assert any(b.get("maxclass") == "live.toggle" and b.get("varname") == "feed_status"
               for b in boxes.values())


def test_choir_watchdog_wiring():
    patcher = _patcher(CHOIR)
    boxes = _boxes(patcher)
    edges = _edges(patcher)
    by_text = {}
    for bid, b in boxes.items():
        by_text.setdefault(b.get("text", ""), []).append(bid)

    udp = by_text["udpreceive 9090"][0]
    trig = by_text["t b"][0]
    timer = by_text["timer"][0]
    metro = by_text["metro 500"][0]
    gt = by_text["> 3000"][0]
    sel = by_text["select 1"][0]
    gate = by_text["f 0"][0]
    mul = by_text["* 1."][0]
    assert _has_edge(edges, udp, 0, trig, 0)
    assert _has_edge(edges, trig, 0, timer, 0)
    assert _has_edge(edges, metro, 0, timer, 1)
    assert _has_edge(edges, timer, 0, gt, 0)
    assert _has_edge(edges, gt, 0, sel, 0)
    assert _has_edge(edges, sel, 0, by_text["0"][0], 0)
    assert _has_edge(edges, by_text["0"][0], 0, gate, 0)
    assert _has_edge(edges, by_text["1"][0], 0, gate, 0)
    assert _has_edge(edges, gate, 0, mul, 1)
    assert _has_edge(edges, by_text["f 0"][1], 0, mul, 0)


def test_amxd_container_roundtrip(tmp_path):
    source = json.loads(CHOIR.read_text())
    data = build_max_amxd.wrap_maxpat(source)
    assert data[:8] == b"ampf\x04\x00\x00\x00"
    assert data[8:12] == b"aaaa"
    assert data[12:16] == b"meta"
    assert data[24:28] == b"ptch"
    assert build_max_amxd.unwrap_maxpat(data) == source

    out = tmp_path / "choir_layer.amxd"
    build_max_amxd.build_amxd(CHOIR, out)
    assert build_max_amxd.unwrap_maxpat(out.read_bytes()) == source

    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "build_max_amxd.py"), "--check"],
        capture_output=True, text=True, cwd=ROOT)
    assert result.returncode == 0, result.stderr
    assert "OK" in result.stdout


def test_install_copies_device_and_voice(tmp_path):
    out = tmp_path / "choir_layer.amxd"
    build_max_amxd.build_amxd(CHOIR, out)
    user_lib = tmp_path / "User Library"
    max_lib = tmp_path / "Max Library"
    installed = build_max_amxd.install(out, VOICE, user_lib, max_lib)
    device_dir = user_lib / "Presets" / "Audio Effects" / "Max Audio Effect" / "choir"
    assert installed == [
        device_dir / "choir_layer.amxd",
        device_dir / "voice.maxpat",
        max_lib / "voice.maxpat",
    ]
    for path in installed:
        assert path.is_file(), path
    assert (device_dir / "choir_layer.amxd").read_bytes() == out.read_bytes()
    assert (max_lib / "voice.maxpat").read_text() == VOICE.read_text()
