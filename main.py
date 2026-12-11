#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M. — make.fun entry.

The artwork (fridge.png, 1024x1024) is rendered deterministically by
scene.py in this repository (PIL, 2x supersampling, fixed seed) and ships
next to this script. This program writes it to
$MAKEFUN_OUTPUT_DIR/entry.png (or /output/entry.png when the variable is
not set) using only the Python standard library, and verifies the result
against the competition gate before it exits:

  * the file is a whole PNG (signature + IEND trailer);
  * the IHDR dimensions are 1024x1024, inside the 1024x1024 cap;
  * the written file is byte-identical to the source and under the
    gate's 1 MiB (1,048,576 byte) cap.

No network access and no environment secrets are used. Paths are resolved
relative to this script, so the program works from any working directory.
"""

import os
import struct
import sys

SOURCE_NAME = "fridge.png"
OUTPUT_NAME = "entry.png"
MAX_BYTES = 1_048_576
MAX_DIM = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def png_dimensions(data):
    """Return (width, height) from the IHDR chunk of a PNG byte string."""
    if len(data) < 33 or not data.startswith(PNG_SIGNATURE):
        raise ValueError("not a PNG file (bad signature)")
    ihdr_len = struct.unpack(">I", data[8:12])[0]
    if data[12:16] != b"IHDR" or ihdr_len < 13:
        raise ValueError("not a PNG file (missing IHDR)")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def validate(data, label):
    """Check one PNG byte string against the gate; return (width, height)."""
    width, height = png_dimensions(data)
    if not data.rstrip(b"\x00").endswith(b"IEND\xaeB`\x82"):
        raise ValueError(f"{label}: truncated PNG (missing IEND)")
    if width > MAX_DIM or height > MAX_DIM:
        raise ValueError(f"{label}: {width}x{height} exceeds {MAX_DIM}x{MAX_DIM}")
    if len(data) > MAX_BYTES:
        raise ValueError(f"{label}: {len(data)} bytes exceeds {MAX_BYTES}")
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source_path = os.path.join(here, SOURCE_NAME)
    with open(source_path, "rb") as fh:
        data = fh.read()
    width, height = validate(data, SOURCE_NAME)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, OUTPUT_NAME)
    with open(out_path, "wb") as fh:
        fh.write(data)

    with open(out_path, "rb") as fh:
        written = fh.read()
    if written != data:
        raise ValueError("written entry.png differs from the source image")
    validate(written, OUTPUT_NAME)
    print(f"wrote {out_path}: {width}x{height} PNG, {len(written)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
