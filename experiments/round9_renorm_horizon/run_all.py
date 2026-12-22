"""Regenerate data/results.json and manifest.json for the renorm-horizon lane."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round9_renorm_horizon import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SOURCE_FILES = [
    "experiments/round9_renorm_horizon/core.py",
    "experiments/round9_renorm_horizon/run_all.py",
    "experiments/round9_renorm_horizon/__init__.py",
    "experiments/round9_renorm_horizon/notes.md",
    "experiments/round9_renorm_horizon/claims.tsv",
    "tests/test_round9_renorm_horizon.py",
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    results = core.run_all()
    data_dir = BASE / "data"
    data_dir.mkdir(exist_ok=True)
    results_path = data_dir / "results.json"
    results_path.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    source_hashes = {}
    for rel in SOURCE_FILES:
        path = ROOT / rel
        if not path.exists():
            raise SystemExit(f"missing expected owned file: {rel}")
        source_hashes[rel] = sha256(path)
    manifest = {
        "lane": "round9_renorm_horizon",
        "command": "python3 -m experiments.round9_renorm_horizon.run_all",
        "results_file": "data/results.json",
        "results_sha256": sha256(results_path),
        "source_sha256": source_hashes,
        "parameters": results["parameters"],
    }
    (BASE / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(
        "renorm_horizon formula_checks",
        results["formula_rank_scan"]["total_checks"],
        "failures",
        len(results["formula_rank_scan"]["failures"]),
        "blocking_checks",
        results["temporal_blocking_scan"]["rank_checks"],
        "compression_checks",
        results["compression_scan"]["checks"],
    )


if __name__ == "__main__":
    main()
