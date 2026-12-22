"""Run all Round-8 lane B3 exact checks and write results + manifest."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import checks as c
from . import reductions as rd
from . import theorems as th

ROOT = Path(__file__).resolve().parent


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def collect() -> dict:
    return {
        "lane": "round8_nonlinear_hardness",
        "status_labels": (
            "proved, independently reproduced, numerically supported, "
            "conjectural, refuted"
        ),
        "cost_units": (
            "exact finite CA/TM/SLP/table enumeration; integer counts and "
            "Boolean checks; no floating point, wall-clock timing, or "
            "asymptotic exponent fitted to finite sizes"
        ),
        "theorems": th.collect_theorems(),
        "reduction_catalog": rd.reduction_catalog(),
        "checks": c.collect_checks(),
    }


def main() -> None:
    results = collect()
    out_dir = ROOT / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "results.json"
    out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    manifest = {
        "command": "python3 -m experiments.round8_nonlinear_hardness.run_all",
        "results_file": "results.json",
        "results_sha256": _sha256(out),
        "results_bytes": out.stat().st_size,
        "parameters": {
            "block_encoding_q2_rules_all": 256,
            "block_encoding_q2_widths": [1, 2, 3],
            "block_encoding_q2_steps": [0, 1, 2],
            "block_encoding_selected_q": [3, 4, 5, 8],
            "block_encoding_q3_widths": [1, 2, 3],
            "block_encoding_q4_widths": [1, 2, 3],
            "block_encoding_q5_widths": [1, 2],
            "block_encoding_q8_widths": [1, 2],
            "table_size_q_values": [2, 3, 4, 5, 6, 7, 8, 14, 30, 64, 66],
            "direct_bound_q_values": [3, 4, 5, 8],
            "no_go_q_exhaustive": [3, 4],
            "no_go_code_width_exhaustive": 2,
            "no_go_binary_rules": 256,
            "no_go_q5_width3_encodings": 3,
            "no_go_q8_width3_encodings": 2,
            "cvp_circuits": 5,
            "cvp_circuit_instances": 22,
            "wang_width_height_max": [3, 3],
            "compressed_word_dfas": 2,
            "compressed_word_explicit_words": 6,
            "compressed_word_compressed_grammars": 3,
            "compressed_word_instances": 18,
            "seed_padding_block_width_blocks_exponent": 30,
            "seed_padding_seed_length": 3,
            "rule30_finite_ring_max_N": 6,
        },
    }
    (ROOT / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
