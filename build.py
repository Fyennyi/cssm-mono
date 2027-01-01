#!/usr/bin/env python3
"""Build CSSM Mono from the original Noto Mono."""

import hashlib
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "build"

# Noto Mono 1.00, pinned to tag v2017-10-24-phase3-second-cleanup
SOURCE_URL = (
    "https://raw.githubusercontent.com/notofonts/noto-fonts/"
    "8ef14e6c606a7a0ef3943b9ca01fd49445620d79/hinted/NotoMono-Regular.ttf"
)
SOURCE_SHA256 = "41fd7ccc82375e2a1e47f0cc2c941c14d7c99ba2f57cf69c9f738d07fb257686"


def fetch_source():
    """Return the path to the verified source font, downloading it if needed."""
    path = CACHE / "NotoMono-Regular.ttf"
    if path.exists():
        data = path.read_bytes()
    else:
        with urllib.request.urlopen(SOURCE_URL, timeout=60) as response:
            data = response.read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != SOURCE_SHA256:
        raise SystemExit(f"Checksum mismatch for {path.name}: {digest}")
    CACHE.mkdir(exist_ok=True)
    path.write_bytes(data)
    return path


def main():
    print(f"Source: {fetch_source()}")


if __name__ == "__main__":
    main()
