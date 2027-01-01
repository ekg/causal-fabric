#!/usr/bin/env python3
"""Deterministic exact certificate run for Round-2 Program G3.

Writes data/results.json. Read-only re-use of prior lane evidence is cited
separately in data/sources.json; no prior file is modified.
"""
from __future__ import annotations

import json
import sys
from fractions import Fraction
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import g3_core as g  # noqa: E402


def frac_record(x: Fraction) -> dict:
    x = Fraction(x)
    return {"numerator": x.numerator, "denominator": x.denominator, "decimal_12dp": f"{float(x):.12f}"}


def example_record(C, n: int, *, compute_repair: bool = False, repair_sites=None) -> dict:
    C = frozenset(C)
    ranks = g.all_cut_ranks(C, n)
    mps_bonds = g.mps_bond_profile(C, n)
    cores, bonds_built = g.tensor_to_mps(C, n)
    contraction = g.contract_mps(cores)
    all_tuples = set(product((0, 1), repeat=n))
    mps_ok = all((contraction.get(t, Fraction(0)) == (1 if t in C else 0)) for t in all_tuples)
    rec = {
        "size": len(C),
        "tuples": [list(t) for t in sorted(C)],
        "all_cut_ranks": ranks,
        "mps_bond_profile": list(mps_bonds),
        "mps_bonds_built": bonds_built,
        "mps_contraction_exact": mps_ok,
        "projection_loss": g.projection_loss(C, n),
        "loss_profile": {str(k): v for k, v in g.loss_profile(C, n).items()},
        "uniform_tc": g.log2_dict(g.uniform_tc_exact(C, n)),
        "boolean_rank": g.boolean_rank(C, n),
        "code_distance": g.code_distance(C),
        "difference_support_masks": sorted(g.difference_supports(C)),
        "adversarial_erasure_tolerance": g.adversarial_erasure_tolerance(C, n),
        "decodable_size_profile": g.decodable_size_profile(C, n),
        "survival_p_half": frac_record(g.survival_probability(C, n, Fraction(1, 2))),
        "expected_rounds_to_extinction_p_half": frac_record(
            g.expected_rounds_to_extinction(C, n, Fraction(1, 2))
        ),
        "survival_p_quarter": frac_record(g.survival_probability(C, n, Fraction(1, 4))),
    }
    if compute_repair:
        sites = list(range(n)) if repair_sites is None else list(repair_sites)
        costs = {}
        decodable = set(g.decodable_erasure_subsets(C, n))
        for i in sites:
            single = 1 << i
            try:
                cost = g.minimal_repair_events_bfs(C, n, i) if single in decodable else None
            except ValueError:
                cost = None
            costs[str(i)] = cost
        rec["minimal_repair_events_by_erased_site"] = costs
    return rec


def box_family_check(domains):
    """Exhaustively check all nondegenerate Cartesian boxes on given alphabets."""
    n = len(domains)
    subsets_per_coord = []
    for q in domains:
        opts = []
        for r in range(2, q + 1):
            for c in __import__("itertools").combinations(range(q), r):
                opts.append(c)
        subsets_per_coord.append(opts)
    checked = 0
    violations = []
    for choice in product(*subsets_per_coord):
        C = frozenset(product(*choice))
        checked += 1
        d = g.code_distance(C)
        if n >= 2 and d != 1:
            violations.append({"domains": list(domains), "box": [list(c) for c in choice], "d": d})
    return {"domains": list(domains), "boxes_checked": checked, "violations": violations}


def singleton_bound_table_n4():
    """Exact enumeration over all nonempty binary relations on 4 sites."""
    n = 4
    tups = list(product((0, 1), repeat=n))
    N = len(tups)
    max_size = {}
    for mask in range(1, 1 << N):
        C = frozenset(tups[i] for i in range(N) if (mask >> i) & 1)
        t = g.adversarial_erasure_tolerance(C, n)
        max_size[t] = max(max_size.get(t, 0), len(C))
    rows = {}
    all_bounds_hold = True
    for t in range(0, n + 1):
        bound = 2 ** (n - t)
        actual = max_size.get(t, 0)
        if actual > bound:
            all_bounds_hold = False
        rows[str(t)] = {
            "max_size": actual,
            "singleton_bound_q_pow_n_minus_t": bound,
            "bound_tight": actual == bound,
        }
    return {"n": n, "max_size_by_tolerance": rows, "singleton_bound_holds": all_bounds_hold}


def main():
    R4 = g.repetition_code(4)
    P4 = g.even_parity_code(4)
    C1 = frozenset({(0, 0, 0, 0), (0, 0, 0, 1), (0, 1, 1, 0)})
    C2 = frozenset({(0, 0, 0, 0), (0, 0, 1, 1), (0, 1, 0, 1)})

    examples = {
        "repetition4": example_record(R4, 4, compute_repair=True),
        "even_parity4": example_record(P4, 4, compute_repair=True),
        "same_geometry_d1": example_record(C1, 4, compute_repair=True),
        "same_geometry_d2": example_record(C2, 4, compute_repair=True),
    }

    repair_family = {}
    for n in (3, 4):
        for name, C in (("repetition", g.repetition_code(n)), ("even_parity", g.even_parity_code(n))):
            repair_family[f"{name}{n}"] = {
                "minimal_repair_events_by_erased_site": {
                    str(i): g.minimal_repair_events_bfs(C, n, i) for i in range(n)
                },
                "formula": "1 for repetition; max(1,n-2) for even parity (n>=3 checked here; pairwise XOR chain)",
            }

    diagonal_family = []
    for m in range(2, 7):
        D = g.diagonal_matching(m)
        diagonal_family.append(
            {
                "m": m,
                "projection_loss": g.projection_loss(D, 2),
                "uniform_tc": g.log2_dict(g.uniform_tc_exact(D, 2)),
                "flatten_rank": g.flatten_rank(D, 2, (0,)),
                "boolean_rank": g.boolean_rank(D, 2),
                "code_distance": g.code_distance(D),
                "adversarial_erasure_tolerance": g.adversarial_erasure_tolerance(D, 2),
                "survival_p_half": frac_record(g.survival_probability(D, 2, Fraction(1, 2))),
            }
        )

    out = {
        "schema": "round2_g3_exact_v1",
        "examples": examples,
        "repair_family": repair_family,
        "diagonal_matching_family": diagonal_family,
        "theorem_checks": {
            "nontrivial_box_implies_distance_1": [
                box_family_check((2, 2)),
                box_family_check((2, 2, 2)),
                box_family_check((3, 3)),
                box_family_check((2, 2, 3)),
            ],
            "singleton_bound_n4": singleton_bound_table_n4(),
        },
        "headline_pairs": {
            "repetition4_vs_even_parity4": {
                "same_all_cut_flattening_ranks": examples["repetition4"]["all_cut_ranks"]
                == examples["even_parity4"]["all_cut_ranks"],
                "same_minimal_mps_bond_profile": examples["repetition4"]["mps_bond_profile"]
                == examples["even_parity4"]["mps_bond_profile"],
                "distance": [examples["repetition4"]["code_distance"], examples["even_parity4"]["code_distance"]],
                "survival_p_half": [
                    examples["repetition4"]["survival_p_half"],
                    examples["even_parity4"]["survival_p_half"],
                ],
                "expected_rounds_p_half": [
                    examples["repetition4"]["expected_rounds_to_extinction_p_half"],
                    examples["even_parity4"]["expected_rounds_to_extinction_p_half"],
                ],
                "uniform_tc": [examples["repetition4"]["uniform_tc"], examples["even_parity4"]["uniform_tc"]],
                "projection_loss": [
                    examples["repetition4"]["projection_loss"],
                    examples["even_parity4"]["projection_loss"],
                ],
                "boolean_rank": [examples["repetition4"]["boolean_rank"], examples["even_parity4"]["boolean_rank"]],
            },
            "same_geometry_d1_vs_d2": {
                "same_all_cut_flattening_ranks": examples["same_geometry_d1"]["all_cut_ranks"]
                == examples["same_geometry_d2"]["all_cut_ranks"],
                "same_minimal_mps_bond_profile": examples["same_geometry_d1"]["mps_bond_profile"]
                == examples["same_geometry_d2"]["mps_bond_profile"],
                "same_size": examples["same_geometry_d1"]["size"] == examples["same_geometry_d2"]["size"],
                "same_projection_loss": examples["same_geometry_d1"]["projection_loss"]
                == examples["same_geometry_d2"]["projection_loss"],
                "same_uniform_tc": examples["same_geometry_d1"]["uniform_tc"]
                == examples["same_geometry_d2"]["uniform_tc"],
                "distance": [
                    examples["same_geometry_d1"]["code_distance"],
                    examples["same_geometry_d2"]["code_distance"],
                ],
                "survival_p_half": [
                    examples["same_geometry_d1"]["survival_p_half"],
                    examples["same_geometry_d2"]["survival_p_half"],
                ],
                "decodable_profile": [
                    examples["same_geometry_d1"]["decodable_size_profile"],
                    examples["same_geometry_d2"]["decodable_size_profile"],
                ],
            },
        },
    }

    data_dir = HERE / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / "results.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print("wrote", data_dir / "results.json")
    # concise console summary
    for name in ("repetition4", "even_parity4", "same_geometry_d1", "same_geometry_d2"):
        e = examples[name]
        print(
            name,
            "size", e["size"],
            "ranks", sorted(set(e["all_cut_ranks"].values())),
            "mps", e["mps_bond_profile"],
            "L1", e["projection_loss"],
            "d", e["code_distance"],
            "surv(1/2)", e["survival_p_half"]["numerator"], "/", e["survival_p_half"]["denominator"],
        )


if __name__ == "__main__":
    main()
