"""Deterministic certificate runner for Round 6 lane 4.

Usage:
    python3 -m experiments.round6_partitions.run_checks

Writes ``experiments/round6_partitions/data/results.json`` with exact
combinatorial, finite-field, rational, and graph-cut certificates.
"""

from __future__ import annotations

import hashlib
import json
import math
import time
from pathlib import Path

from . import exhaustive, tensors, theory

HERE = Path(__file__).resolve().parent
DATA_DIR = HERE / "data"
OWNED_FILES = [
    "experiments/round6_partitions/__init__.py",
    "experiments/round6_partitions/theory.py",
    "experiments/round6_partitions/tensors.py",
    "experiments/round6_partitions/exhaustive.py",
    "experiments/round6_partitions/run_checks.py",
]


def _jsonify(obj):
    if isinstance(obj, dict):
        return {str(k): _jsonify(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_jsonify(v) for v in obj]
    return obj


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def theorem_parameter_examples():
    examples = []
    for n, d, k in (
        (3, 2, 2),
        (3, 2, 3),
        (4, 2, 2),
        (4, 2, 3),
        (4, 2, 4),
        (9, 2, 3),
        (9, 4, 3),
        (18, 2, 3),
        (10, 2, 4),
        (12, 2, 5),
    ):
        m = theory.simple_cut_minimax_exponent(n, k)
        examples.append({
            "n_ports": n,
            "local_dim": d,
            "k_parties": k,
            "m_n_k": m,
            "universal_min_max_log2_cut_rank_upper": m * math.log2(d),
            "universal_min_max_cut_rank_upper": d ** m,
            "sum_log_bound_bits": theory.simple_sum_bound_exponent(n, k) * math.log2(d),
            "cp_universal_upper_local_dim_d": d ** (2 * k - 3),
            "cp_generic_lower_if_full_cut": d ** m,
        })
    return examples


def build_results():
    start = time.time()
    root = HERE.parents[1]
    results = {
        "combinatorial_lemmas": theory.combinatorial_lemma_checks(max_n=10),
        "graph_formula_panel": theory.graph_formula_panel(max_n=7),
        "theorem_parameter_examples": theorem_parameter_examples(),
        "rational_certificates": {
            "mask5804_full_cut_tensor": tensors.mask5804_rational_certificate(),
            "graph_tensor_cut_rank_formula": (
                tensors.graph_tensor_rational_cut_certificates()
            ),
        },
        "ghz_w_family": tensors.ghz_w_cut_family_checks(max_n=5),
        "w4_ghz4_named_gf2": tensors.w4_ghz4_named_certificate(),
        "w5_gf2_cp_rank": tensors.w5_gf2_cp_rank_certificate(),
        "exhaustive_n3_gf2": exhaustive.exhaustive_n3_gf2_partition_costs(),
        "exhaustive_n4_gf2": exhaustive.exhaustive_n4_gf2_partition_costs(),
        "summary": {
            "cut_log_rank_unrestricted_saturates_simple_invariant": True,
            "cp_rank_unrestricted_saturates_simple_invariant": False,
            "prescribed_size_cut_partition_hard_via_bell_graph_tensor": True,
            "uniform_qubit_k3_tight_bound_for_n_ge_4_bits": 2.0,
            "gf2_n4_k3_exact_max_min_max_cut_rank": 3,
            "q_n4_k3_explicit_min_max_cut_rank": 4,
        },
    }
    elapsed = time.time() - start
    payload = {
        "metadata": {
            "schema": "round6-partitions-lane4-v1",
            "generated_by": "experiments.round6_partitions.run_checks",
            "elapsed_seconds": round(elapsed, 3),
            "code_sha256": {
                rel: _sha256(root / rel) for rel in OWNED_FILES
            },
        },
        "results": _jsonify(results),
    }
    return payload


def main():
    payload = build_results()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    out_path = DATA_DIR / "results.json"
    out_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    print(f"wrote {out_path}")
    print(f"elapsed {payload['metadata']['elapsed_seconds']} s")
    res = payload["results"]
    print("combinatorial all_ok:", res["combinatorial_lemmas"]["all_ok"])
    print("graph formulas all_ok:", res["graph_formula_panel"]["all_ok"])
    print("mask5804 maximal cuts:", res["rational_certificates"]["mask5804_full_cut_tensor"]["full_cut_maximal_for_4qubits"])
    print("n4 max cut_min:", res["exhaustive_n4_gf2"]["max_cut_min"])
    print("n4 max cp_min:", res["exhaustive_n4_gf2"]["max_cp_min"])
    print("W5 GF2 rank:", res["w5_gf2_cp_rank"]["exact_cp_rank_gf2"])


if __name__ == "__main__":
    main()
