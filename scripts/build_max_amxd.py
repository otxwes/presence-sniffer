#!/usr/bin/env python3
"""Wrap a .maxpat into a Max for Live audio-effect .amxd and optionally install it.

The plain ampf container matches Ableton's shipped "Max Audio Effect" template:
    ampf + u32(4) + "aaaa" + "meta" + u32(4) + u32(0) + "ptch" + u32(len) + JSON
"""
from __future__ import annotations

import argparse
import json
import shutil
import struct
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MAXPAT = ROOT / "maxforlive" / "choir_layer.maxpat"
DEFAULT_OUTPUT = ROOT / "maxforlive" / "choir_layer.amxd"
DEFAULT_VOICE = ROOT / "maxforlive" / "voice.maxpat"
DEFAULT_USER_LIBRARY = Path.home() / "Music" / "Ableton" / "User Library"
DEFAULT_MAX_LIBRARY = Path.home() / "Documents" / "Max 9" / "Library"


def wrap_maxpat(maxpat: dict) -> bytes:
    payload = json.dumps(maxpat, indent="\t").encode("utf-8")
    return (
        b"ampf"
        + struct.pack("<I", 4)
        + b"aaaa"
        + b"meta"
        + struct.pack("<I", 4)
        + struct.pack("<I", 0)
        + b"ptch"
        + struct.pack("<I", len(payload))
        + payload
    )


def unwrap_maxpat(data: bytes) -> dict:
    if data[:4] != b"ampf":
        raise ValueError("not an ampf file")
    if struct.unpack_from("<I", data, 4)[0] != 4:
        raise ValueError("unsupported ampf version")
    if data[8:12] != b"aaaa":
        raise ValueError("not an audio-effect device (expected aaaa)")
    offset = 12
    patcher = None
    while offset < len(data):
        if offset + 8 > len(data):
            raise ValueError("truncated chunk header")
        tag = data[offset:offset + 4]
        length = struct.unpack_from("<I", data, offset + 4)[0]
        payload = data[offset + 8:offset + 8 + length]
        if len(payload) != length:
            raise ValueError("truncated chunk payload")
        if tag == b"ptch":
            patcher = json.loads(payload.decode("utf-8"))
        offset += 8 + length
    if patcher is None:
        raise ValueError("missing ptch chunk")
    return patcher


def build_amxd(maxpat_path: Path, output_path: Path) -> Path:
    maxpat = json.loads(Path(maxpat_path).read_text())
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(wrap_maxpat(maxpat))
    return output_path


def install(
    amxd_path: Path,
    voice_path: Path,
    user_library: Path = DEFAULT_USER_LIBRARY,
    max_library: Path = DEFAULT_MAX_LIBRARY,
) -> list[Path]:
    device_dir = user_library / "Presets" / "Audio Effects" / "Max Audio Effect" / "choir"
    device_dir.mkdir(parents=True, exist_ok=True)
    installed_amxd = device_dir / Path(amxd_path).name
    installed_voice = device_dir / "voice.maxpat"
    shutil.copy2(amxd_path, installed_amxd)
    shutil.copy2(voice_path, installed_voice)
    max_library.mkdir(parents=True, exist_ok=True)
    installed_max_voice = max_library / "voice.maxpat"
    shutil.copy2(voice_path, installed_max_voice)
    return [installed_amxd, installed_voice, installed_max_voice]


def main() -> int:
    parser = argparse.ArgumentParser(description="build/install the choir_layer.amxd device")
    parser.add_argument("--maxpat", default=str(DEFAULT_MAXPAT))
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT))
    parser.add_argument("--voice", default=str(DEFAULT_VOICE))
    parser.add_argument("--user-library", default=str(DEFAULT_USER_LIBRARY))
    parser.add_argument("--max-library", default=str(DEFAULT_MAX_LIBRARY))
    parser.add_argument("--check", action="store_true",
                        help="build to a temp file and verify the container round-trip")
    parser.add_argument("--install", action="store_true",
                        help="install the .amxd and voice.maxpat into the User/Max libraries")
    args = parser.parse_args()

    maxpat_path = Path(args.maxpat)
    output_path = Path(args.output)
    try:
        source = json.loads(maxpat_path.read_text())
        if args.check:
            with tempfile.TemporaryDirectory() as tmp:
                tmp_out = Path(tmp) / "choir_layer.amxd"
                build_amxd(maxpat_path, tmp_out)
                roundtrip = unwrap_maxpat(tmp_out.read_bytes())
            if roundtrip != source:
                print(f"FAIL round-trip mismatch for {maxpat_path}", file=sys.stderr)
                return 1
            print(f"OK {maxpat_path} -> valid ampf container ({len(source['patcher']['boxes'])} boxes)")
            return 0

        build_amxd(maxpat_path, output_path)
        print(f"built {output_path}")
        if args.install:
            installed = install(
                output_path,
                Path(args.voice),
                Path(args.user_library),
                Path(args.max_library),
            )
            for path in installed:
                print(f"installed {path}")
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
