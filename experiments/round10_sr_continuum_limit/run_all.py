"""Run the Round-10 `sr-continuum-limit` lane and write deterministic results.

Usage from repo root:
    python3 -m experiments.round10_sr_continuum_limit.run_all
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "experiments/round10_sr_continuum_limit"
DATA_DIR = BASE / "data"
RESULTS_PATH = DATA_DIR / "results.json"
MANIFEST_PATH = BASE / "manifest.json"
LANE = "round10-sr-continuum-limit"
COMMAND = "python3 -m experiments.round10_sr_continuum_limit.run_all"

SOURCE_PATHS = [
    "experiments/round10_sr_continuum_limit/core.py",
    "experiments/round10_sr_continuum_limit/run_all.py",
    "experiments/round10_sr_continuum_limit/notes.md",
    "experiments/round10_sr_continuum_limit/claims.tsv",
    "tests/test_round10_sr_continuum_limit.py",
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    results = core.run_all()
    DATA_DIR.mkdir(exist_ok=True)
    RESULTS_PATH.write_text(
        json.dumps(results, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    source_hashes = {}
    for rel in SOURCE_PATHS:
        path = ROOT / rel
        if path.exists():
            source_hashes[rel] = sha256(path)
    manifest = {
        "lane": LANE,
        "results_file": "data/results.json",
        "results_sha256": sha256(RESULTS_PATH),
        "source_sha256": source_hashes,
        "command": COMMAND,
        "deterministic": True,
    }
    MANIFEST_PATH.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    t = results["totals"]
    print(
        "round10_sr_continuum_limit:",
        "symbol_failures", t["symbol_certificate_failures"],
        "cyclotomic_failures", t["cyclotomic_failures"],
        "finite_ring_failures", t["finite_ring_failures"],
        "scaling_ok", t["scaling_box_conditions_ok"] and t["scaling_exact_cancellation_through_a4"],
        "group_velocity_ok", t["group_velocity_identity_ok"],
        "boost_residual_nonzero", t["poincare_boost_residual_nonzero"],
        "numerical_available", t["numerical_support_available"],
    )


if __name__ == "__main__":
    main()
