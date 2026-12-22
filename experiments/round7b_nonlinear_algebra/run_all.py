"""Bounded exact validation and JSON summary for Round 7B lane 4.

Run with:  python -m experiments.round7b_nonlinear_algebra.run_all
Writes experiments/round7b_nonlinear_algebra/data/results.json.
No unbounded loops or claimed asymptotic timings are used.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from . import algebra, query
from .slp import from_bits, from_pattern, row_length

LANE = Path(__file__).resolve().parent


def _brute_step(rule: int, x: int, N: int) -> int:
    tab = algebra.truth_table(rule)
    y = 0
    for j in range(N):
        l = (x >> ((j - 1) % N)) & 1
        c = (x >> j) & 1
        h = (x >> ((j + 1) % N)) & 1
        if tab[(l << 2) | (c << 1) | h]:
            y |= 1 << j
    return y


def validate_queries() -> Dict[str, int]:
    """Bounded exhaustive check: all covered nonlinear rules, N=3 rows, T=0..4."""
    D = algebra.classify_all()
    covered = D["covered_nonlinear"]
    checks = 0
    failures = 0
    for r in covered:
        N = 3
        for x in range(1 << N):
            slp = from_bits([(x >> k) & 1 for k in range(N)])
            # cache brute trajectory per row
            states = [x]
            for _ in range(4):
                states.append(_brute_step(r, states[-1], N))
            for T in range(5):
                for i in range(N):
                    checks += 1
                    got = query.query_cell(slp, r, i, T)
                    exp = (states[T] >> i) & 1
                    if got != exp:
                        failures += 1
    # compressed SLP representative checks (N=56, g small)
    pattern = [1, 0, 0, 1, 1, 0, 1]
    repeats = 8
    slp = from_pattern(pattern, repeats)
    N = row_length(slp)
    row = pattern * repeats
    reps = [232, 23, 234, 248, 168, 224, 128, 238, 30, 2, 10, 3, 4, 8, 36, 55, 1]
    for r in reps:
        if query.query_class(r) is None:
            continue
        y = row[:]
        for T in (0, 13, 57):
            if T > 0:
                # recompute from row for each T (bounded)
                y = row[:]
                for _ in range(T):
                    y = [
                        algebra.rule_value(r, y[(j - 1) % N], y[j], y[(j + 1) % N])
                        for j in range(N)
                    ]
            for i in (0, 7, 31, 55):
                checks += 1
                if query.query_cell(slp, r, i, T) != y[i]:
                    failures += 1
    return {"checks": checks, "failures": failures, "covered_rules": len(covered)}


def build_results() -> Dict[str, object]:
    D = algebra.classify_all()
    formula_dist: Dict[str, List[int]] = {}
    for r, c in D["formula_costs"].items():
        formula_dist.setdefault(str(c), []).append(r)
    # exact ring bijectivity summary N=3..8
    ring_bij: Dict[str, List[int]] = {}
    ring_selected: Dict[str, Dict[str, object]] = {}
    selected_rules = [1, 2, 3, 7, 8, 10, 21, 23, 30, 31, 34, 45, 55, 87, 110,
                      128, 160, 168, 224, 232, 234, 248, 254]
    for N in range(3, 9):
        bij = [r for r in range(256) if algebra.ring_stats(r, N)["bijective"]]
        ring_bij[str(N)] = bij
    for r in selected_rules:
        ring_selected[str(r)] = {
            str(N): algebra.ring_stats(r, N) for N in (3, 4, 5, 6, 7, 8)
        }
    block_tab = algebra.nonlinear_permutive_block_table()
    block_stats = {
        str(M): algebra.block_ring_stats(block_tab, M) for M in (2, 3, 4, 5)
    }
    s4_hits = algebra.s4_block_affine_conjugacy_hits()
    # NPN / CR orbit counts
    npn_orbits = sorted({algebra.npn_orbit(r) for r in range(256)})
    cr_orbits = sorted({algebra.cr_orbit(r) for r in range(256)})
    # exact witness for majority-vs-window-threshold counterexample at t=2
    # R_232^2 compared with majority of the 5-bit window
    R2 = algebra.local_rule_table(232, 2)
    maj_mismatches = []
    for w in range(32):
        pop = w.bit_count()
        maj = 1 if pop >= 3 else 0
        if R2[w] != maj:
            maj_mismatches.append(w)
    # obstruction witnesses for Rule 30 (uncovered, left-permutive, formula size 5)
    r30_tables = algebra.local_rule_tables(30, 6)
    r30_eventual_witness = []
    for total in range(1, 7):
        for t0 in range(0, total):
            p = total - t0
            mask0 = (1 << (2 * t0 + 1)) - 1
            wbad = next(
                (
                    w
                    for w, v in enumerate(r30_tables[t0 + p])
                    if v != r30_tables[t0][(w >> p) & mask0]
                ),
                None,
            )
            r30_eventual_witness.append(
                {"t0": t0, "p": p, "witness": wbad, "identity_holds": wbad is None}
            )
    results = {
        "rule_convention": "f_r(l,c,h)=(r>>(4*l+2*c+h))&1 on periodic rings",
        "counts": {
            "affine": len(D["affine"]),
            "nonlinear": len(D["nonlinear"]),
            "degree_counts": {str(k): len(v) for k, v in D["degree_counts"].items()},
            "monotone": len(D["monotone"]),
            "antitone": len(D["antitone"]),
            "pure_range": len(D["pure_range"]),
            "pure_range_nonlinear": len(D["pure_range"] & set(D["nonlinear"])),
            "left_permutive": len(D["left_permutive"]),
            "right_permutive": len(D["right_permutive"]),
            "bipermutive": len(D["bipermutive"]),
            "eventually_periodic": len(D["eventual_set"]),
            "nilpotent": len(D["nilpotent_set"]),
            "finite_order": len(D["finite_order_set"]),
            "idempotent": len(D["idempotent"]),
            "shift_idempotent": len(D["shiftidem_set"]),
            "block_affine": len(D["block_affine"]),
            "block_permutive": len(D["block_permutive"]),
            "s4_block_conjugate_affine_hits": len(s4_hits),
            "covered_nonlinear": len(D["covered_nonlinear"]),
            "uncovered_nonlinear": len(D["uncovered_nonlinear"]),
            "npn_orbits": len(npn_orbits),
            "cr_orbits": len(cr_orbits),
        },
        "affine_rules": D["affine"],
        "monotone_rules": D["monotone"],
        "antitone_rules": D["antitone"],
        "pure_range_nonlinear_rules": sorted(D["pure_range"] & set(D["nonlinear"])),
        "left_permutive_rules": D["left_permutive"],
        "right_permutive_rules": D["right_permutive"],
        "bipermutive_rules": D["bipermutive"],
        "eventual_rules": [
            {"rule": r, "t0": D["eventual"][r][0], "p": D["eventual"][r][1]}
            for r in D["eventual_set"]
        ],
        "nilpotent_rules": [
            {"rule": r, "t": D["nilpotent"][r][0], "value": D["nilpotent"][r][1]}
            for r in D["nilpotent_set"]
        ],
        "finite_order_rules": [
            {"rule": r, "order": D["order"][r]} for r in D["finite_order_set"]
        ],
        "idempotent_rules": D["idempotent"],
        "shift_idempotent_rules": [
            {"rule": r, "shifts": list(D["shiftidem"][r])} for r in D["shiftidem_set"]
        ],
        "block_affine_rules": D["block_affine"],
        "block_permutive_rules": D["block_permutive"],
        "block_nonlinear_permutive_example_stats": block_stats,
        "block_nonlinear_permutive_is_affine": algebra.is_affine_vector_map(
            block_tab, 6, 2
        ),
        "formula_cost_distribution": {
            k: sorted(v) for k, v in sorted(formula_dist.items(), key=lambda kv: int(kv[0]))
        },
        "easy_partition_sizes": {
            k: len(v) for k, v in D["easy_partition"].items()
        },
        "easy_partition": D["easy_partition"],
        "covered_nonlinear_rules": D["covered_nonlinear"],
        "uncovered_nonlinear_rules": D["uncovered_nonlinear"],
        "uncovered_antitone_nonlinear_rules": sorted(
            (set(D["antitone"]) & set(D["nonlinear"])) - set(D["covered_nonlinear"])
        ),
        "ring_bijective_rules": ring_bij,
        "ring_selected_stats": ring_selected,
        "majority_rule232_t2_vs_5window_majority_mismatches": maj_mismatches,
        "rule30_eventual_witness_by_total": r30_eventual_witness,
        "query_validation": validate_queries(),
    }
    return results


def main() -> None:
    results = build_results()
    out = LANE / "data" / "results.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    print("wrote", out)
    print("query validation", results["query_validation"])


if __name__ == "__main__":
    main()
