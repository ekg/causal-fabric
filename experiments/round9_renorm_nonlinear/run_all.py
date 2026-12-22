from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round9_renorm_nonlinear import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    result = core.run_all()
    data = BASE / "data"
    data.mkdir(exist_ok=True)
    results_path = data / "results.json"
    results_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")

    source_rel = [
        "experiments/round9_renorm_nonlinear/__init__.py",
        "experiments/round9_renorm_nonlinear/core.py",
        "experiments/round9_renorm_nonlinear/run_all.py",
        "experiments/round9_renorm_nonlinear/notes.md",
        "experiments/round9_renorm_nonlinear/claims.tsv",
        "tests/test_round9_renorm_nonlinear.py",
    ]
    source_hashes = {}
    for rel in source_rel:
        path = ROOT / rel
        if path.exists():
            source_hashes[rel] = sha(path)
    manifest = {
        "lane": "round9_renorm_nonlinear",
        "owner": "round9-renorm-nonlinear",
        "round": 9,
        "command": "python3 -m experiments.round9_renorm_nonlinear.run_all",
        "test_command": "python3 -m pytest -q tests/test_round9_renorm_nonlinear.py",
        "results_file": "data/results.json",
        "results_sha256": sha(results_path),
        "source_sha256": source_hashes,
    }
    (BASE / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(
        "round9_renorm_nonlinear checks",
        result["checks"]["total_checks"],
        "failures",
        result["checks"]["total_failures"],
    )


if __name__ == "__main__":
    main()
