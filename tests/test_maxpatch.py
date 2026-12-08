"""Structural tests for the Max for Live OSC route patch.

The patch is hand-edited JSON, so these tests guard the invariants Max relies
on: one outlet per route argument plus the trailing unmatched/delegation
outlet, and patchlines that point at real boxes and valid outlets.
"""
import json
from pathlib import Path

PATCH = Path(__file__).resolve().parents[1] / "maxforlive" / "presence_osc.maxpat"

EXPECTED_ADDRESSES = [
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


def _patcher():
    return json.loads(PATCH.read_text())["patcher"]


def _boxes():
    return {b["box"]["id"]: b["box"] for b in _patcher()["boxes"]}


def test_osc_route_declares_all_sixteen_addresses():
    route = _boxes()["obj-3"]["text"].split()[1:]
    assert route == EXPECTED_ADDRESSES
    assert "/dry_wet" in route


def test_route_boxes_declare_argument_plus_delegation_outlet():
    boxes = _boxes()
    for box_id in ("obj-2", "obj-3"):
        box = boxes[box_id]
        addresses = box["text"].split()[1:]
        assert box["numoutlets"] == len(addresses) + 1, box_id
        assert len(box["outlettype"]) == len(addresses) + 1, box_id


def test_patchlines_reference_existing_boxes_and_valid_outlets():
    boxes = _boxes()
    for line in _patcher()["lines"]:
        pl = line["patchline"]
        source, dest = pl["source"], pl["destination"]
        assert source[0] in boxes, source
        assert dest[0] in boxes, dest
        assert source[1] < boxes[source[0]]["numoutlets"], pl
        assert dest[1] < boxes[dest[0]]["numinlets"], pl


def test_new_values_have_prepend_and_display_chains():
    boxes = _boxes()
    lines = [line["patchline"] for line in _patcher()["lines"]]
    prepends = [bid for bid, box in boxes.items()
                if box.get("text") == "prepend set"]
    assert len(prepends) == 9

    displays = {bid for bid, box in boxes.items()
                if box.get("maxclass") in ("number", "flonum")}
    for prepend_id in prepends:
        outgoing = [pl["destination"] for pl in lines
                    if pl["source"][0] == prepend_id]
        assert len(outgoing) == 1, prepend_id
        assert outgoing[0][0] in displays, prepend_id
