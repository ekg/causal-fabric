from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round9_renorm_selfsimilar import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SOURCE_FILES = [
    "experiments/round9_renorm_selfsimilar/__init__.py",
    "experiments/round9_renorm_selfsimilar/core.py",
    "experiments/round9_renorm_selfsimilar/run_all.py",
    "experiments/round9_renorm_selfsimilar/notes.md",
    "experiments/round9_renorm_selfsimilar/claims.tsv",
    "tests/test_round9_renorm_selfsimilar.py",
]

PARAMETERS = {
    "frobenius_ring": {
        "widths": [2, 3, 4, 5, 6, 7, 8, 9, 12, 16, 17],
        "k": "0..4 with 2^k<=N",
    },
    "frobenius_line": {"k": "0..6", "T": "2^k"},
    "open_block_anomaly": {
        "widths": [2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 16],
        "k": "1..5 with 2^k<=w",
    },
    "open_block_affine_offset": {"widths": [2, 4, 8], "k": [1, 2]},
    "rank_formula_grid": {"rules": 16, "w": "1..8", "T": "0..6"},
    "doubling_defect": {"widths": [1, 2, 3, 4, 5, 6, 8], "T": "0..4"},
    "scaled_profile": {
        "rhos": ["1/4", "1/2", "1", "2"],
        "k": "0..10",
        "w": "2^k",
        "T": "floor(rho*w)",
    },
    "ring_decimation_operator": {
        "widths": [2, 3, 4, 5, 6, 8, 9, 12, 16],
        "k": "0..4 with 2^k|N",
    },
    "ring_decimation_transition_factor": {
        "widths": [2, 4, 6, 8],
        "k": "1..3 with 2^k|N",
    },
    "ring_state_dimension_sequence": {"N": 16, "k": "0..4"},
    "within_alpha_table_stats": {"N": [3, 4]},
    "reflection_symmetry": {"N": [3, 4, 5, 8], "pairs": 4},
}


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
        "lane": "round9_renorm_selfsimilar",
        "results_file": "data/results.json",
        "results_sha256": sha256(results_path),
        "source_sha256": source_sha256,
        "command": "python3 -m experiments.round9_renorm_selfsimilar.run_all",
        "parameters": PARAMETERS,
    }
    (BASE / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )

    s = results["summary"]
    print(
        "round9_renorm_selfsimilar",
        "frobenius_ring_checks", s["frobenius_ring_operator_checks"],
        "frobenius_ring_failures", s["frobenius_ring_operator_failures"],
        "frobenius_line_checks", s["frobenius_line_support_checks"],
        "frobenius_line_failures", s["frobenius_line_support_failures"],
        "open_zero_anomaly_checks", s["open_zero_anomaly_checks"],
        "open_zero_anomaly_failures", s["open_zero_anomaly_failures"],
        "open_two_sided_anomaly_checks", s["open_two_sided_anomaly_checks"],
        "open_two_sided_anomaly_failures",
        s["open_two_sided_anomaly_pattern_failures"],
        "rank_formula_checks", s["rank_formula_checks"],
        "rank_formula_failures", s["rank_formula_failures"],
        "doubling_defect_checks", s["doubling_defect_checks"],
        "doubling_defect_failures", s["doubling_defect_failures"],
        "ring_decimation_operator_checks", s["ring_decimation_operator_checks"],
        "ring_decimation_operator_failures", s["ring_decimation_operator_failures"],
        "ring_transition_state_checks", s["ring_transition_state_checks"],
        "ring_transition_failures", s["ring_transition_failures"],
        "refutation_count", s["refutation_count"],
    )


if __name__ == "__main__":
    main()
