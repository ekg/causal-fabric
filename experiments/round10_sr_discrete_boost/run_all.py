"""Run the round10_sr_discrete_boost lane; write data/results.json and manifest.json."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round10_sr_discrete_boost import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    result = core.run_all()
    data_dir = BASE / "data"
    data_dir.mkdir(exist_ok=True)
    results_path = data_dir / "results.json"
    results_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")

    source_rel = [
        "experiments/round10_sr_discrete_boost/__init__.py",
        "experiments/round10_sr_discrete_boost/core.py",
        "experiments/round10_sr_discrete_boost/run_all.py",
        "experiments/round10_sr_discrete_boost/notes.md",
        "experiments/round10_sr_discrete_boost/claims.tsv",
        "tests/test_round10_sr_discrete_boost.py",
    ]
    source_hashes = {}
    for rel in source_rel:
        path = ROOT / rel
        if path.exists():
            source_hashes[rel] = sha256(path)

    manifest = {
        "lane": "round10_sr_discrete_boost",
        "owner": "round10-sr-discrete-boost",
        "results_file": "data/results.json",
        "results_sha256": sha256(results_path),
        "source_sha256": source_hashes,
        "command": "python3 -m experiments.round10_sr_discrete_boost.run_all",
        "test_command": "python3 -m pytest tests/test_round10_sr_discrete_boost.py -q",
    }
    (BASE / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")

    summary = result["summary"]
    print(
        "round10_sr_discrete_boost:",
        "failures", summary["total_failures"],
        "cone_checks", result["cone_equivalence_scan"]["cone_equivalence_checks"],
        "boost_law_checks", result["rational_boost_scan"]["law_matrix_checks"]
        + result["rational_boost_scan"]["law_point_checks"],
        "integral_lorentz_matches_exact", result["integral_lorentz_scan"]["matches_exact"],
        "modular_bijections", result["modular_boost_scan"]["bijection_checks"],
        "galilean_witness_changes", sum(1 for w in result["galilean_contrast_scan"]["witnesses"] if w["cone_changed"]),
    )


if __name__ == "__main__":
    main()
