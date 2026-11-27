#!/usr/bin/env python3
"""Entry program for make.fun news-image-20261126 (b19, numbers, V17).

Copies the pre-rendered image ``entry.png`` (built at build time by
``gen.py`` with Pillow) into the grader output directory.  This program
uses only the Python standard library: the grader runs it in a sandbox
with no third-party packages installed, so importing PIL or numpy here
would fail the run.  The copy is byte-exact and deterministic: both
grader runs must produce identical bytes, so the source file is read
once, hashed, and written unchanged.

Layout of the image (V17): masthead with the date (Thursday 26 November
2026), a two-line DATE CHECK listing events that are NOT 26 Nov news, a
thin timeline strip, ten story cards in two rows of five, a world map
with numbered pins beside an ALSO list of 37 more stories, three hero
stories in a horizontal row at the bottom (Macy's 100th parade delayed
by the storm, the IRGC tanker-mine claim in Hormuz, the global market
rebound on the tariff news), and a sources footer.

The output path honours MAKEFUN_OUTPUT_DIR when the grader sets it and
falls back to a local ``out`` directory otherwise.  The file is always
written as ``entry.png`` inside that directory, never next to this
program, because the repository is mounted read-only at grade time.
"""
import hashlib
import os
import shutil
import sys

# Name of the image inside this repository (next to this program).
SOURCE_NAME = "entry.png"

# Fallback output directory when MAKEFUN_OUTPUT_DIR is not set.
DEFAULT_OUTPUT_DIR = "out"

# Maximum size the competition allows for the entry image (1 MiB).
MAX_BYTES = 1024 * 1024


def source_path():
    """Absolute path of the image shipped in this repository."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, SOURCE_NAME)


def output_dir():
    """Grader output directory: MAKEFUN_OUTPUT_DIR, else ``out``."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR", DEFAULT_OUTPUT_DIR)


def output_path():
    """Full destination path for the copied image."""
    return os.path.join(output_dir(), SOURCE_NAME)


def sha256_of(path):
    """SHA-256 hex digest of a file, read in 64 KiB chunks."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(65536)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def check_source(path):
    """Refuse to run when the shipped image is missing or too large."""
    if not os.path.isfile(path):
        raise SystemExit(f"missing source image: {path}")
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise SystemExit(f"source image too large: {size} bytes")
    return size


def main():
    """Copy entry.png to the output directory and verify the copy."""
    src = source_path()
    size = check_source(src)
    before = sha256_of(src)
    dest = output_path()
    if os.path.abspath(dest) == os.path.abspath(src):
        # Output directory is the repository itself: nothing to copy.
        print(f"already in place: {dest} ({size} bytes, sha256 {before})")
        return 0
    dest_dir = output_dir()
    os.makedirs(dest_dir, exist_ok=True)
    shutil.copyfile(src, dest)
    after = sha256_of(dest)
    if after != before:
        raise SystemExit("copy mismatch: output hash differs from source")
    if os.path.getsize(dest) != size:
        raise SystemExit("copy mismatch: output size differs from source")
    print(f"wrote {dest} ({size} bytes, sha256 {after})")
    print(f"source sha256 {before} verified against output")
    return 0


if __name__ == "__main__":
    sys.exit(main())
