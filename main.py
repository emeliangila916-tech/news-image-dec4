# A news-image-daily entry (Python 3.13, standard library only): the image
# is the entry.png next to this file, and the program writes it to
# /output/entry.png. The gate accepts one whole PNG or JPEG of at most
# 1 MiB and 1024 by 1024 pixels, and the judge sees exactly the bytes
# written out.
#
# Outside the grader's container, MAKEFUN_OUTPUT_DIR takes the place of
# /output:
#   mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
#
# Deterministic by construction: a straight byte-for-byte copy, no network,
# no clock, no randomness, so two runs write identical bytes. The output
# file is left world-readable (mode 0644) so the grader, which reads it as
# another user, can read it.

import argparse
import hashlib
import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
DST_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
DST = os.path.join(DST_DIR, "entry.png")


def picture_refusals(path):
    """Each gate limit the picture at `path` breaks, one line each, or [].

    Follows the starter's pictureRefusals: the byte cap, PNG/JPEG detection
    and pixel size read from the PNG IHDR (or the JPEG frame header). Passing
    here promises nothing -- the gate checks the whole file itself -- but a
    local run surfaces a refusal before you submit.
    """
    name = os.path.basename(path)
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        head = f.read(min(size, 4 * 1024 * 1024))
    dims = picture_size(head)
    found = []
    if size > MAX_BYTES:
        found.append(
            "picture cap: %s is %s bytes (max %s)"
            % (name, f"{size:,}", f"{MAX_BYTES:,}")
        )
    if dims is None:
        found.append(
            "picture: %s is neither a PNG nor a JPEG whose size can be read "
            "(from its first bytes, whatever its name claims)" % name
        )
    elif dims[0] > MAX_WIDTH or dims[1] > MAX_HEIGHT:
        found.append(
            "picture cap: %s is %dx%d pixels (max %dx%d)"
            % (name, dims[0], dims[1], MAX_WIDTH, MAX_HEIGHT)
        )
    elif dims[0] < 1 or dims[1] < 1:
        found.append(
            "picture cap: %s is %dx%d pixels (min 1x1)" % (name, dims[0], dims[1])
        )
    if not found:
        return []
    facts = (
        "%s bytes" % f"{size:,}"
        if dims is None
        else "%s bytes, %dx%d pixels" % (f"{size:,}", dims[0], dims[1])
    )
    lines = [
        "main.py: copied %s (%s), but the gate refuses it (%d reason%s):"
        % (name, facts, len(found), "" if len(found) == 1 else "s")
    ]
    lines.extend("  " + line for line in found)
    return lines


def picture_size(head):
    """A PNG's or a JPEG's (width, height) from its first bytes, else None."""
    png_sig = b"\x89PNG\r\n\x1a\n"
    if len(head) >= 24 and head[:8] == png_sig and head[12:16] == b"IHDR":
        width, height = struct.unpack(">II", head[16:24])
        return (width, height)
    if len(head) < 3 or head[0] != 0xFF or head[1] != 0xD8 or head[2] != 0xFF:
        return None
    # A JPEG: walk the segments to the first frame header (SOF0-SOF15,
    # except DHT, JPG and DAC).
    at = 2
    while at + 9 <= len(head) and head[at] == 0xFF:
        marker = head[at + 1]
        if marker == 0xFF:
            at += 1
        elif marker == 0x01 or 0xD0 <= marker <= 0xD8:
            at += 2
        else:
            length = struct.unpack(">H", head[at + 2 : at + 4])[0]
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                height, width = struct.unpack(">HH", head[at + 5 : at + 9])
                return (width, height)
            at += 2 + length
    return None


def sha256_of(path):
    """The SHA-256 hex digest of the file at `path`, read in 1 MiB chunks."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(
        description="Copy entry.png to the output directory."
    )
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="check the source image and report, without copying",
    )
    args = parser.parse_args()
    if not os.path.isfile(SRC):
        print("main.py: no source image at %s" % SRC, file=sys.stderr)
        sys.exit(1)
    refusals = picture_refusals(SRC)
    for line in refusals:
        print(line, file=sys.stderr)
    if refusals:
        sys.exit(1)
    if args.verify_only:
        print(
            "main.py: %s passes the gate" % os.path.basename(SRC),
            file=sys.stderr,
        )
        return
    os.makedirs(DST_DIR, exist_ok=True)
    shutil.copyfile(SRC, DST)
    os.chmod(DST, 0o644)
    # A copy can stop halfway (disk full, interrupted write) and still leave
    # a file behind, so check the output matches the source byte for byte
    # before calling it done; a mismatch is a hard failure, not a warning.
    if sha256_of(SRC) != sha256_of(DST):
        print(
            "main.py: copied %s but the output does not match the source"
            % os.path.basename(SRC),
            file=sys.stderr,
        )
        sys.exit(1)
    print(
        "main.py: wrote %s (%s bytes, sha256 %s...)"
        % (DST, f"{os.path.getsize(DST):,}", sha256_of(DST)[:12]),
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()
