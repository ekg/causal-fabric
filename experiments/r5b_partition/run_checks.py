"""Deterministic certificate runner for Round 5B lane 2.

Usage:
    python3 -m experiments.r5b_partition.run_checks

Writes ``experiments/r5b_partition/data/results.json`` with exact finite-field
and rational certificates, exhaustive scan summaries, and code hashes.
"""

from __future__ import annotations

import itertools
import json
import time
from pathlib import Path

from . import ca_partition, examples, optimize
from .gf2_tensors import (
    apply_local_gl2,
    canonical_bipartitions,
    cut_vector_gf2,
    full_cut_function_gf2,
    local_gl2_matrices,
    port_permute_mask,
    sorted_cut_signature,
)

HERE = Path(__file__).resolve().parent
DATA_DIR = HERE / "data"


def _sha256_file(path: Path) -> str:
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _jsonify(obj):
    if isinstance(obj, dict):
        return {str(k): _jsonify(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_jsonify(v) for v in obj]
    return obj


def local_gl_and_port_relabeling_checks():
    """Exact local-GL cut invariance and port-permutation covariance checks."""
    matrices = local_gl2_matrices()
    checks_3 = 0
    mismatches_3 = 0
    for mask in range(1 << 8):
        cv = cut_vector_gf2(mask, 3)
        for leg in range(3):
            for matrix in matrices:
                transformed = apply_local_gl2(mask, leg, matrix, 3)
                checks_3 += 1
                if cut_vector_gf2(transformed, 3) != cv:
                    mismatches_3 += 1
    masks_4 = list(range(0, 1 << 16, 331)) + [20, 278, 384, 27606]
    checks_4 = 0
    mismatches_4 = 0
    for mask in masks_4:
        cv = cut_vector_gf2(mask, 4)
        for leg in range(4):
            for matrix in matrices:
                transformed = apply_local_gl2(mask, leg, matrix, 4)
                checks_4 += 1
                if cut_vector_gf2(transformed, 4) != cv:
                    mismatches_4 += 1
    # Port relabeling covariance on all 24 permutations of 4 legs and a
    # deterministic tensor sample: lambda_{pi T}(B) = lambda_T(pi^{-1} B).
    perms = list(itertools.permutations(range(4)))
    relabel_checks = 0
    relabel_mismatches = 0
    sig_mismatches = 0
    sample_masks = [0, 20, 278, 384, 1000, 27606, 40001, 65535]
    for mask in sample_masks:
        old_cuts = full_cut_function_gf2(mask, 4)
        for perm in perms:
            new_mask = port_permute_mask(mask, perm, 4)
            new_cuts = full_cut_function_gf2(new_mask, 4)
            for subset in range(1, 15):
                old_subset = 0
                for i in range(4):
                    if (subset >> i) & 1:
                        old_subset |= 1 << perm[i]
                relabel_checks += 1
                if new_cuts[subset] != old_cuts[old_subset]:
                    relabel_mismatches += 1
            old_sig = sorted_cut_signature(tuple(old_cuts[s] for s in canonical_bipartitions(4)))
            new_sig = sorted_cut_signature(
                tuple(new_cuts[s] for s in canonical_bipartitions(4))
            )
            if old_sig != new_sig:
                sig_mismatches += 1
    return {
        "local_gl2_3qubit": {
            "transformations_checked": checks_3,
            "mismatches": mismatches_3,
        },
        "local_gl2_4qubit_sample": {
            "sample_size": len(masks_4),
            "transformations_checked": checks_4,
            "mismatches": mismatches_4,
        },
        "port_relabeling_4qubit_all_24_perms": {
            "tensors_checked": len(sample_masks),
            "subset_checks": relabel_checks,
            "mismatches": relabel_mismatches,
            "sorted_signature_mismatches": sig_mismatches,
        },
        "all_ok": (
            mismatches_3 == 0
            and mismatches_4 == 0
            and relabel_mismatches == 0
            and sig_mismatches == 0
        ),
    }


def bell_product_checks():
    graphs = [
        ("path_P4", [(0, 1), (1, 2), (2, 3)], 4),
        ("star_K13", [(0, 1), (0, 2), (0, 3)], 4),
        ("cycle_C4", [(0, 1), (1, 2), (2, 3), (3, 0)], 4),
        ("path_P6", [(i, i + 1) for i in range(5)], 6),
    ]
    out = {}
    for name, edges, n in graphs:
        out[name] = examples.bell_tensor_exact_cut_ranks(edges, n)
    out["all_ok"] = all(v["all_ok"] for k, v in out.items() if k != "all_ok")
    return out


def main() -> dict:
    t0 = time.time()
    res = {
        "local_gl_and_port_relabeling": local_gl_and_port_relabeling_checks(),
        "examples_q_and_gf2": {
            "ghz_vs_w_3qubits": examples.ghz_vs_w_certificate(3),
            "ghz_vs_w_4qubits": examples.ghz_vs_w_certificate(4),
            "product_of_bell_pairs_4legs": examples.product_of_bell_pairs_certificate(),
        },
        "bell_product_graph_tensor_exact_checks": bell_product_checks(),
        "exhaustive_3qubit_gf2": optimize.exhaustive_3qubit_gf2(),
        "exhaustive_4qubit_gf2": optimize.exhaustive_4qubit_gf2(),
        "graph_partition_panel_n6": optimize.graph_partition_panel(6, include_treewidth=True),
        "ca_t1_partition_scan": ca_partition.ca_t1_partition_scan(),
        "ca_t3_cell_partition_scan": ca_partition.ca_t3_cell_partition_scan(),
        "ca_t3_equal_qubit_partition_scan": ca_partition.ca_t3_equal_qubit_partition_scan(),
        "ca_t3_unrestricted_qubit_collapse": ca_partition.ca_t3_unrestricted_qubit_collapse(),
        "ca_port_permutation_and_frame_certificates": (
            ca_partition.ca_port_permutation_and_frame_certificates()
        ),
    }
    # concise collapse summary extracted from exact scans
    ex4 = res["exhaustive_4qubit_gf2"]
    unres = res["ca_t3_unrestricted_qubit_collapse"]
    eq = res["ca_t3_equal_qubit_partition_scan"]
    cell = res["ca_t3_cell_partition_scan"]
    res["collapse_bounds_summary"] = {
        "4qubit_gf2_max_R2_min": max(int(k) for k in ex4["rank2_min_distribution"]),
        "4qubit_gf2_max_R3_min": max(int(k) for k in ex4["rank3_min_distribution"]),
        "4qubit_gf2_max_R4": max(int(k) for k in ex4["rank4_distribution"]),
        "N9_t3_unrestricted_qubit_3block_min_max_lambda": {
            rule: unres[rule]["exact_unrestricted_min_max_lambda"]
            for rule in ("90", "102")
        },
        "N9_t3_equal_6_6_6_qubit_min_max_lambda": {
            rule: eq[rule]["min_max_lambda"] for rule in ("90", "102")
        },
        "N9_t3_cell_3block_min_max_s": {
            rule: cell[rule]["min_max_s"] for rule in ("90", "102")
        },
        "N9_t3_cell_equal_3_3_3_min_max_s": {
            rule: cell[rule]["equal_3_3_3_min_max_s"] for rule in ("90", "102")
        },
    }

    metadata = {
        "schema": "r5b-partition-lane2-v1",
        "created_by": "experiments.r5b_partition.run_checks",
        "arithmetic": "exact GF(2) ranks and exact Q Fractions; no numerical SVD",
        "code_sha256": {
            name: _sha256_file(HERE / name)
            for name in [
                "__init__.py",
                "gf2_tensors.py",
                "partitions.py",
                "graph_tensors.py",
                "examples.py",
                "optimize.py",
                "ca_partition.py",
                "run_checks.py",
            ]
        },
        "runtime_seconds": round(time.time() - t0, 2),
    }
    out = {"metadata": metadata, "results": _jsonify(res)}
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    path = DATA_DIR / "results.json"
    path.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    return out


if __name__ == "__main__":
    result = main()
    print(json.dumps({
        "path": "experiments/r5b_partition/data/results.json",
        "runtime_seconds": result["metadata"]["runtime_seconds"],
        "all_gl_checks_ok": result["results"]["local_gl_and_port_relabeling"]["all_ok"],
        "all_bell_checks_ok": result["results"]["bell_product_graph_tensor_exact_checks"]["all_ok"],
    }, indent=1))
