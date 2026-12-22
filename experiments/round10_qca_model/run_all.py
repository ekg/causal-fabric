from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round10_qca_model import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SOURCE_FILES = [
    "experiments/round10_qca_model/__init__.py",
    "experiments/round10_qca_model/core.py",
    "experiments/round10_qca_model/run_all.py",
    "experiments/round10_qca_model/notes.md",
    "experiments/round10_qca_model/claims.tsv",
    "tests/test_round10_qca_model.py",
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    res = core.run_all()
    data = BASE / "data"
    data.mkdir(exist_ok=True)
    results_path = data / "results.json"
    results_path.write_text(json.dumps(res, indent=2, sort_keys=True) + "\n")

    source_sha256 = {}
    for rel in SOURCE_FILES:
        p = ROOT / rel
        if p.exists():
            source_sha256[rel] = sha256(p)
    manifest = {
        "lane": "round10-qca-model",
        "command": "python3 -m experiments.round10_qca_model.run_all",
        "results_file": "data/results.json",
        "results_sha256": sha256(results_path),
        "source_sha256": source_sha256,
    }
    (BASE / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    t = res["totals"]
    print(
        "round10_qca_model checks",
        {
            "unitarity": res["exact_checks"]["unitarity"]["checks"],
            "symbol": res["exact_checks"]["symbol"]["checks"],
            "path_sum": res["exact_checks"]["path_sum"]["checks"],
            "reduced_state": res["exact_checks"]["reduced_state"]["checks"],
            "light_cone": res["exact_checks"]["light_cone"]["checks"],
            "heisenberg": res["exact_checks"]["heisenberg"]["checks"],
            "bridge": t["bridge_checks"],
        },
    )


if __name__ == "__main__":
    main()
