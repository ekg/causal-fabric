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


def verify_generic(base_rel: str, key: str) -> int:
    base = ROOT / base_rel
    manifest = json.loads((base / "manifest.json").read_text())
    n = 0
    for name, meta in manifest[key].items():
        got = sha256(base / name)
        want = meta["sha256"] if isinstance(meta, dict) else meta
        if got != want:
            raise SystemExit(f"hash mismatch {base_rel}/{name}: {got} != {want}")
        n += 1
    return n


def verify_context4_ca_partial() -> int:
    base = ROOT / "experiments/context4_ca_partial/data"
    manifest = json.loads((base / "manifest.json").read_text())
    name = manifest["results_file"]
    got = sha256(base / name)
    want = manifest["results_sha256"]
    if got != want:
        raise SystemExit(f"hash mismatch context4_ca_partial/{name}: {got} != {want}")
    return 1


def main() -> None:
    counts = {
        "ring_atlas": verify_ring_atlas(),
        "frames": verify_frames(),
        "contextual_ca": verify_generic("experiments/contextual_ca/data", "data_files"),
        "contextual_use": verify_generic("experiments/contextual_use", "files"),
        "context4_use": verify_generic("experiments/context4_use", "files"),
        "context4_ca_partial": verify_context4_ca_partial(),
    }
    print("Manifest hashes verified:", ", ".join(f"{k}={v}" for k, v in counts.items()))


if __name__ == "__main__":
    main()
