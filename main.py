#!/usr/bin/env python3
"""Deliver the committed artwork for news-image-20261129.

entry.png beside this file was drawn offline by gen_image.py from
29 November 2026 reporting. This program copies those exact bytes to
the grader output directory so both runs are byte-identical.
Standard library only. Output: $MAKEFUN_OUTPUT_DIR or /output.
"""

import hashlib
import os
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ART = HERE / "entry.png"
SIG = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1 << 20
MAX_EDGE = 1024


def check_png(data):
    if len(data) > MAX_BYTES:
        return f"image is {len(data)} bytes; cap is {MAX_BYTES}"
    if len(data) < 24 or data[:8] != SIG:
        return "image does not start with the PNG signature"
    if data[12:16] != b"IHDR":
        return "first chunk is not IHDR"
    w, h = struct.unpack(">II", data[16:24])
    if w > MAX_EDGE or h > MAX_EDGE:
        return f"image is {w}x{h}; cap is {MAX_EDGE}x{MAX_EDGE}"
    return None


def main():
    if not ART.is_file():
        print(f"missing artwork: {ART}", file=sys.stderr)
        return 1
    data = ART.read_bytes()
    problem = check_png(data)
    if problem:
        print(problem, file=sys.stderr)
        return 1
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out.mkdir(parents=True, exist_ok=True)
    dest = out / "entry.png"
    dest.write_bytes(data)
    if hashlib.sha256(dest.read_bytes()).digest() != hashlib.sha256(data).digest():
        print("output bytes differ from validated artwork", file=sys.stderr)
        return 1
    w, h = struct.unpack(">II", data[16:24])
    print(f"entry.png: {w}x{h}, {len(data)} bytes -> {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
