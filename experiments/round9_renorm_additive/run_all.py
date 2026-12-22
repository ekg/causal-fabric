from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round9_renorm_additive import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SOURCE_FILES = [
    "experiments/round9_renorm_additive/core.py",
    "experiments/round9_renorm_additive/run_all.py",
    "experiments/round9_renorm_additive/notes.md",
    "experiments/round9_renorm_additive/claims.tsv",
    "tests/test_round9_renorm_additive.py",
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    results = core.run_all()
    data_dir = BASE / "data"
    data_dir.mkdir(exist_ok=True)
    results_path = data_dir / "results.json"
    results_path.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")

    source_sha256 = {}
    for rel in SOURCE_FILES:
        path = ROOT / rel
        if path.exists():
            source_sha256[rel] = sha256(path)

    manifest = {
        "lane": "round9_renorm_additive",
        "results_file": "data/results.json",
        "results_sha256": sha256(results_path),
        "source_sha256": source_sha256,
        "command": "python3 -m experiments.round9_renorm_additive.run_all",
    }
    (BASE / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")

    summary = results["summary"]
    print(
        "round9_renorm_additive",
        "rank_checks", summary["theorem_rank_checks"],
        "rank_failures", summary["theorem_rank_failures"],
        "mealy_checks", summary["mealy_checks"],
        "mealy_failures", summary["mealy_failures"],
        "mealy_infinite_checks", summary["mealy_infinite_checks"],
        "mealy_infinite_failures", summary["mealy_infinite_failures"],
        "submult_checks", summary["submultiplicativity_checks"],
        "submult_failures", summary["submultiplicativity_failures"],
    )


if __name__ == "__main__":
    main()
