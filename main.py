#!/usr/bin/env python3
"""Entry for 'The Cat Clearly Did Not Knock Over That Mug'.

The picture: a bow-tied orange tabby sits bolt upright on the kitchen
table, wide-eyed and deadpan, one paw raised as if swearing an oath of
innocence -- except that paw is stained brown with coffee. Beside him a
red mug lies on its side in a glossy spill, and a trail of coffee paw
prints leads from the puddle straight back to the cat.

The program writes that picture to /output/entry.png. It ships in this
repository as cat.jpg (a 1024x1024 JPEG); the gate accepts a whole PNG
or JPEG at the output path, at most 1 MiB and 1024 by 1024 pixels, so
the program validates the shipped file against those caps, copies its
bytes over unchanged, then re-reads the result and checks the digest so
what lands in /output is byte-for-byte the image that was reviewed.
OUTPUT_DIR overrides the destination directory for local testing.
"""

import hashlib
import os
import struct
import sys

MAX_BYTES = 1_048_576
MAX_SIDE = 1024
HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "cat.jpg")


def jpeg_size(data):
    """Return (width, height) parsed from a JPEG byte string, or None."""
    if len(data) < 4 or data[0] != 0xFF or data[1] != 0xD8:
        return None
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            return None
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # start-of-frame segments
            height = struct.unpack(">H", data[i + 5 : i + 7])[0]
            width = struct.unpack(">H", data[i + 7 : i + 9])[0]
            return width, height
        length = struct.unpack(">H", data[i + 2 : i + 4])[0]
        if length < 2:
            return None
        i += 2 + length
    return None


def check(data):
    """Validate the image bytes against the gate caps; return (w, h)."""
    size = jpeg_size(data)
    if size is None:
        sys.exit("cat.jpg is not a readable JPEG")
    width, height = size
    if width != height:
        sys.exit(f"image is {width}x{height}, not square")
    if width > MAX_SIDE or height > MAX_SIDE:
        sys.exit(f"image is {width}x{height}, over the {MAX_SIDE}px cap")
    if len(data) > MAX_BYTES:
        sys.exit(f"image is {len(data)} bytes, over the 1 MiB cap")
    return width, height


def main():
    with open(SOURCE, "rb") as fh:
        data = fh.read()
    width, height = check(data)
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    with open(dest, "wb") as fh:
        fh.write(data)
    with open(dest, "rb") as fh:
        written = fh.read()
    if hashlib.sha256(written).digest() != hashlib.sha256(data).digest():
        sys.exit("written file does not match the shipped image")
    print(f"wrote {dest}: {width}x{height}, {len(data)} bytes, sha256 verified")


if __name__ == "__main__":
    main()
