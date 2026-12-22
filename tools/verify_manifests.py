#!/usr/bin/env python3
"""Verify SHA-256 hashes recorded in the committed data manifests."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_ring_atlas() -> int:
    base = ROOT / "experiments/ring_atlas/data"
    manifest = json.loads((base / "manifest.json").read_text())
    n = 0
    for name, meta in manifest["files"].items():
        path = base / name
        got = sha256(path)
        want = meta["sha256"]
        if got != want:
            raise SystemExit(f"ring_atlas hash mismatch {name}: {got} != {want}")
        n += 1
    return n


def verify_frames() -> int:
    base = ROOT / "experiments/frames/results"
    manifest = json.loads((base / "manifest.json").read_text())
    n = 0
    for name, want in manifest["sha256"].items():
        got = sha256(base / name)
        if got != want:
            raise SystemExit(f"frames hash mismatch {name}: {got} != {want}")
        n += 1
    return n


def main() -> None:
    n1 = verify_ring_atlas()
    n2 = verify_frames()
    print(f"Manifest hashes verified: ring_atlas={n1}, frames={n2}")


if __name__ == "__main__":
    main()
