"""Run the round9_renorm_frame lane, write data/results.json and manifest.json."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round9_renorm_frame import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    result = core.run_all()
    data_dir = BASE / "data"
    data_dir.mkdir(exist_ok=True)
    results_path = data_dir / "results.json"
    results_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")

    source_rel = [
        "experiments/round9_renorm_frame/__init__.py",
        "experiments/round9_renorm_frame/core.py",
        "experiments/round9_renorm_frame/run_all.py",
        "experiments/round9_renorm_frame/notes.md",
        "experiments/round9_renorm_frame/claims.tsv",
        "tests/test_round9_renorm_frame.py",
    ]
    source_hashes = {}
    for rel in source_rel:
        path = ROOT / rel
        if path.exists():
            source_hashes[rel] = sha(path)
    manifest = {
        "lane": "round9_renorm_frame",
        "results_file": "data/results.json",
        "results_sha256": sha(results_path),
        "source_sha256": source_hashes,
        "command": "python3 -m experiments.round9_renorm_frame.run_all",
        "test_command": "python3 -m pytest tests/test_round9_renorm_frame.py -q",
    }
    (BASE / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(
        "round9_renorm_frame: mirror_symmetric",
        result["mirror_classification"]["symmetric_count"],
        "cg_nonconstant",
        result["coarse_grain_commutation_scan"]["nonconstant_count"],
        "cost_checks",
        result["cost_transformation_check"]["checks"],
    )


if __name__ == "__main__":
    main()
