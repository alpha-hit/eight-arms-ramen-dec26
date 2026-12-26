#!/usr/bin/env python3
"""Gate checks for the eight-arms-ramen entry: one square PNG, exactly
1024x1024 pixels and at most 1 MiB, written deterministically."""

import hashlib
import os
import struct
import subprocess
import sys
import tempfile
from pathlib import Path


def run_once(tmp):
    env = dict(os.environ, MAKEFUN_OUTPUT_DIR=tmp)
    subprocess.run([sys.executable, str(Path(__file__).parent / "main.py")],
                   capture_output=True, text=True, env=env, check=True)
    return (Path(tmp) / "entry.png").read_bytes()


def test_entry_png():
    with tempfile.TemporaryDirectory() as tmp:
        first = run_once(tmp)
        second = run_once(tmp)
    assert first[:8] == b"\x89PNG\r\n\x1a\n", "entry.png is not a PNG"
    width, height = struct.unpack(">II", first[16:24])
    assert (width, height) == (1024, 1024), f"image is {width}x{height}"
    assert width == height, "image must be square"
    assert len(first) <= 1048576, f"image is {len(first)} bytes, gate is 1 MiB"
    assert hashlib.sha256(first).digest() == hashlib.sha256(second).digest(), \
        "two runs must produce identical bytes"
    print(f"OK: {width}x{height} PNG, {len(first)} bytes (gate 1 MiB), "
          "deterministic across two runs")


if __name__ == "__main__":
    test_entry_png()
