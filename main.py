#!/usr/bin/env python3
"""Entrypoint for news-image-20261129 (Python 3.13, standard library only).

The image itself is drawn locally by gen_image.py and committed as entry.png
beside this file. This program copies those exact bytes to the output
directory: /output in the grader sandbox, or $MAKEFUN_OUTPUT_DIR when run
locally. Two runs therefore write identical bytes.
"""

import hashlib
import os
import shutil
import sys

MAX_BYTES = 1048576
MAX_W = 1024
MAX_H = 1024


def png_size(path):
    """Return (width, height) from a PNG's IHDR chunk, or None if not a PNG."""
    with open(path, "rb") as f:
        head = f.read(24)
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        return None
    width = int.from_bytes(head[16:20], "big")
    height = int.from_bytes(head[20:24], "big")
    return width, height


def jpeg_size(path):
    """Return (width, height) from a JPEG's first frame header, or None."""
    with open(path, "rb") as f:
        data = f.read(1 << 20)
    if len(data) < 4 or data[0] != 0xFF or data[1] != 0xD8:
        return None
    at = 2
    while at + 9 <= len(data) and data[at] == 0xFF:
        marker = data[at + 1]
        if marker == 0xFF:
            at += 1
        elif marker == 0x01 or 0xD0 <= marker <= 0xD8:
            at += 2
        elif 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height = int.from_bytes(data[at + 5:at + 7], "big")
            width = int.from_bytes(data[at + 7:at + 9], "big")
            return width, height
        elif marker in (0xD9, 0xDA):
            return None
        else:
            at += 2 + int.from_bytes(data[at + 2:at + 4], "big")
    return None


def picture_size(path):
    return png_size(path) or jpeg_size(path)


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)

    # Local sanity report on stderr; the gate makes the real call.
    size = os.path.getsize(src)
    dims = picture_size(src)
    problems = []
    if size > MAX_BYTES:
        problems.append(f"entry.png is {size} bytes (max {MAX_BYTES})")
    if dims is None:
        problems.append("entry.png is not a PNG or JPEG whose size can be read")
    elif dims[0] > MAX_W or dims[1] > MAX_H:
        problems.append(f"entry.png is {dims[0]}x{dims[1]} pixels (max {MAX_W}x{MAX_H})")
    for p in problems:
        print(f"picture cap: {p}", file=sys.stderr)
    if not problems and dims:
        print(f"entry.png: {size} bytes, {dims[0]}x{dims[1]} pixels — within gate limits", file=sys.stderr)
    if sha256_of(src) != sha256_of(dst):
        print("warning: copied bytes differ from the committed entry.png", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
