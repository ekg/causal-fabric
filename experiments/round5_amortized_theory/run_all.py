#!/usr/bin/env python3
"""Regenerate deterministic lane-1 results and manifest.

Run with:
    python3 -m experiments.round5_amortized_theory.run_all
"""

from __future__ import annotations

import hashlib
import itertools
import json
from fractions import Fraction
from pathlib import Path
from typing import Any

from . import boolean as B
from . import model as M
from . import witnesses as W

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent


def encode(obj: Any) -> Any:
    """Deterministic JSON encoder with exact Fraction records."""
    if isinstance(obj, Fraction):
        return {"num": obj.numerator, "den": obj.denominator}
    if isinstance(obj, dict):
        return {str(k): encode(v) for k, v in sorted(obj.items(), key=lambda kv: str(kv[0]))}
    if isinstance(obj, (list, tuple)):
        return [encode(v) for v in obj]
    if isinstance(obj, (set, frozenset)):
        raise TypeError(f"unserializable set in results: {obj!r}")
    if isinstance(obj, (int, str, bool)) or obj is None:
        return obj
    raise TypeError(f"unserializable object {type(obj)!r}: {obj!r}")


def model_identity_certificate() -> dict:
    """Exhaustive small-grid verification of the affine model identities."""
    reps = [
        M.Representation("r0", program_bits=6, state_bits=1),
        M.Representation("r1", program_bits=8, state_bits=1, table_bits=8),
        M.Representation(
            "r2",
            program_bits=4,
            shared_encoder_bits=2,
            state_bits=2,
            copy_encoder_bits=3,
            runtime_ops=Fraction(2),
            compile_ops=Fraction(3),
        ),
        M.Representation(
            "r3",
            program_bits=10,
            state_bits=1,
            table_bits=5,
            runtime_ops=Fraction(1, 3),
            compile_ops=Fraction(5),
        ),
    ]
    checks = 0
    threshold_grid_checks = 0
    weights = [Fraction(0), Fraction(1, 2), Fraction(1), Fraction(2)]
    horizons = [0, 1, 2, 3]
    for rep in reps:
        for T in horizons:
            for w in weights:
                A, Bv = M.affine_components(rep, T, w)
                for n in range(0, 9):
                    c = M.weighted_cost(rep, n, T, w)
                    assert c == A + n * Bv
                    assert c == M.storage_bits(rep, n) + w * M.pure_work_ops(rep, n, T)
                    if n >= 1:
                        assert M.marginal_cost(rep, T, w) == c - M.weighted_cost(rep, n - 1, T, w)
                        assert M.normalized_cost(rep, n, T, w) * n == c
                    checks += 1
    # Pairwise threshold summary versus brute force for n=1..60.
    for a, b in itertools.combinations(reps, 2):
        for T in (0, 2):
            for w in (Fraction(0), Fraction(1)):
                summary = M.threshold_summary(a, b, T, w)
                for n in range(1, 61):
                    actual = M.compare_at(a, b, n, T, w)
                    dP = summary["delta_program_bits"]
                    dS = summary["delta_copy_saving_bits"]
                    predicted = "A" if n * dS > dP else ("B" if n * dS < dP else "tie")
                    assert actual == predicted
                    threshold_grid_checks += 1
                marginal_a = M.weighted_cost(a, 1, T, w) - M.weighted_cost(a, 0, T, w)
                marginal_b = M.weighted_cost(b, 1, T, w) - M.weighted_cost(b, 0, T, w)
                assert marginal_a + summary["delta_copy_saving_bits"] == marginal_b
    # Relocation identity on small X.
    relocation_checks = 0
    for rep in reps:
        for x in range(0, rep.program_bits + 1):
            moved = M.relocate_shared_to_copy(rep, x)
            for n in range(1, 7):
                assert M.storage_bits(moved, n) - M.storage_bits(rep, n) == M.relocation_delta(n, x) == (n - 1) * x
                relocation_checks += 1
    # MDL pure-storage correspondence identity.
    mdl_checks = 0
    for rep in reps:
        for n in range(1, 7):
            lm, ld = M.mdl_affine_matches_storage(rep, n)
            assert lm + ld == M.storage_bits(rep, n)
            mdl_checks += 1
    # Independent per-rule threshold theorem sanity check.
    multi_checks = 0
    for multiplicity, table, program in itertools.product((1, 2, 3, 4), (4, 8), (0, 8, 16)):
        rec = M.per_rule_independent_choice(multiplicity, table, program)
        predicted = (
            "A"
            if multiplicity * table > program
            else ("tie" if multiplicity * table == program else "B")
        )
        assert rec["winner"] == predicted
        multi_checks += 1
    # Lower-envelope tie-broken slope monotonicity on a grid.
    slope_checks = 0
    for T in (0, 2):
        w = Fraction(1)
        rows = M.argmin_schedule(reps, range(1, 40), T, w)
        slopes = M.lower_envelope_slope_sequence(rows, reps, T, w)
        assert all(slopes[i] >= slopes[i + 1] for i in range(len(slopes) - 1))
        slope_checks += 1
    return {
        "affine_identity_checks": checks,
        "threshold_bruteforce_checks": threshold_grid_checks,
        "relocation_checks": relocation_checks,
        "mdl_identity_checks": mdl_checks,
        "multi_rule_checks": multi_checks,
        "lower_envelope_slope_checks": slope_checks,
    }


def build_results() -> dict:
    c3 = W.circuit3_table()
    c2 = W.circuit2_table()
    bdd3 = W.bdd3_table()

    circuit_dist = {}
    for g in sorted(set(c3["min_gates"].values())):
        circuit_dist[str(g)] = sum(1 for v in c3["min_gates"].values() if v == g)
    circuit2_dist = {}
    for g in sorted(set(c2["min_gates"].values())):
        circuit2_dist[str(g)] = sum(1 for v in c2["min_gates"].values() if v == g)
    bdd_dist = {}
    for v in bdd3.values():
        key = str(v["min_nodes"])
        bdd_dist[key] = bdd_dist.get(key, 0) + 1

    key_rules = [0, 23, 27, 60, 90, 92, 102, 128, 150, 170, 204, 232, 240]

    return {
        "lane": "round5_amortized_theory",
        "round": 5,
        "model": {
            "cost_form": "C(n,T,w) = A(T,w) + n*B(T,w)",
            "A": "program_bits + shared_encoder_bits + w*compile_ops",
            "B": "state_bits + table_bits + copy_config_bits + copy_encoder_bits + w*T*runtime_ops",
            "pure_storage": "w=0",
            "runtime_and_compile_units": "separate declared operations; combined only under explicit w",
            "threshold_identity": "C_A(n) < C_B(n) iff n*(B_B-B_A) > A_A-A_B",
        },
        "model_identity_certificate": model_identity_certificate(),
        "circuit_minima": {
            "basis": ["NOT", "AND", "OR", "XOR"],
            "free_leaves": ["inputs", "0", "1"],
            "variables": 3,
            "rule_convention": "f_r(l,c,h)=(r>>(4*l+2*c+h))&1; rule integer equals truth table integer",
            "min_gates_by_rule": [c3["min_gates"][r] for r in range(256)],
            "distribution": circuit_dist,
            "metadata": c3["metadata"],
            "key_rules_gates": {str(r): c3["min_gates"][r] for r in key_rules},
            "two_variable": {
                "min_gates_by_table": {str(k): v for k, v in sorted(c2["min_gates"].items())},
                "distribution": circuit2_dist,
                "metadata": c2["metadata"],
            },
        },
        "bdd_catalogue": {
            "variables": 3,
            "variable_index_names": list(B.RULE_VAR_NAMES),
            "min_nodes_by_rule": [bdd3[r]["min_nodes"] for r in range(256)],
            "distribution": bdd_dist,
            "key_rules": {str(r): bdd3[r] for r in key_rules},
            "rule90_node_subset_rule150_under_shared_order": W.rule90_rule150_bdd_example()[
                "rule90_node_set_subset_of_rule150"
            ],
        },
        "sharing_identical_table": W.sharing_identical_table_examples(),
        "state_machine_witness": W.build_state_machine_witness(),
        "state_machine_accounting": W.state_machine_accounting_variants(),
        "flat_table_k_switch": W.flat_table_k_switch(),
        "multi_rule_independent": W.multi_rule_independent_example(),
        "rule90_rule150_bdd": W.rule90_rule150_bdd_example(),
        "complement_pair_circuit": W.complement_pair_circuit_example(),
        "affine_family_bdd": W.affine_family_bdd_example(),
        "indicator_family_k_switch": W.indicator_family_k_switch(),
        "order_mismatch_counterexample": W.order_mismatch_counterexample(),
        "runtime_and_compile": W.runtime_and_compile_examples(),
        "mdl_comparison": W.mdl_comparison_examples(),
        "accounting_vs_tradeoff": W.accounting_vs_tradeoff_classification(),
    }


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    results = build_results()
    encoded = encode(results)
    results_path = LANE_DIR / "results.json"
    text = json.dumps(encoded, indent=2, sort_keys=True) + "\n"
    results_path.write_text(text, encoding="utf-8")

    source_files = [
        "__init__.py",
        "model.py",
        "boolean.py",
        "witnesses.py",
        "run_all.py",
    ]
    manifest = {
        "results.json": sha256_file(results_path),
        "sources": {
            name: sha256_file(LANE_DIR / name) for name in source_files
        },
    }
    manifest_path = LANE_DIR / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(f"wrote {results_path} ({len(text)} bytes)")
    print(f"wrote {manifest_path}")


if __name__ == "__main__":
    main()
