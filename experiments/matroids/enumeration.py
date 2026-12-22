"""Exact small-case enumerations for lane 2 (matroids and stabilizers).

Run from the repository root:

    python3 experiments/matroids/enumeration.py

The script prints a JSON summary and can also write it to a file with
``--out``.  Every assertion uses exact GF(2), integer, or Fraction arithmetic.
"""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import combinations, product
import json

import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from experiments.matroids import ca_families, gf2, linear_codes, matroids, stabilizer


def enumerate_all_subspaces(n):
    """All subspaces of GF(2)^n as canonical RREF bases."""
    out = []
    for k in range(n + 1):
        for piv_cols in combinations(range(n), k):
            pivot_set = set(piv_cols)
            free_info = []
            total = 0
            for p in piv_cols:
                free_cols = [c for c in range(p + 1, n) if c not in pivot_set]
                free_info.append((p, free_cols, total))
                total += len(free_cols)
            for bits in range(1 << total):
                rows = []
                for p, free_cols, start in free_info:
                    r = 1 << p
                    for j, c in enumerate(free_cols):
                        if (bits >> (start + j)) & 1:
                            r |= 1 << c
                    rows.append(r)
                out.append(gf2.rref_basis(rows))
    return tuple(out)


def summarize_subspace_flattenings():
    summary = {}
    for n in (3, 4):
        subspaces = enumerate_all_subspaces(n)
        cuts_checked = 0
        flat_ok = 0
        coset_ok = 0
        for basis in subspaces:
            for mask in range(1, (1 << n) - 1):
                fl = linear_codes.flattening_support_matrix(basis, mask, n)
                lam = fl["lambda"]
                eta = 1 << lam
                assert fl["distinct_rows"] == eta
                assert gf2.rank(fl["packed_rows"]) == eta
                assert linear_codes.rational_rank_int_rows(
                    fl["packed_rows"], fl["num_cols"]
                ) == eta
                assert linear_codes.flat_spectrum_check(fl)
                linear_codes.coset_grouping_check(fl)
                cuts_checked += 1
                flat_ok += 1
                coset_ok += 1
        summary[f"n={n}"] = {
            "subspaces": len(subspaces),
            "nonempty_proper_cuts_checked": cuts_checked,
            "flat_spectrum_certified": flat_ok,
            "coset_grouping_verified": coset_ok,
        }
    return summary


def summarize_stabilizer_lagrangians():
    summary = {}
    parties_by_n = {3: ((0,), (1,), (2,)), 4: ((0, 1), (2,), (3,))}
    for n in (3, 4):
        parties = parties_by_n[n]
        bases = stabilizer.enumerate_lagrangian_subspaces(n)
        classes = Counter()
        matroid_reconstructed = 0
        intersection_formula_ok = 0
        naive_ie_is_dim = 0
        for L in bases:
            assert stabilizer.is_lagrangian(L, n)
            counts = stabilizer.tripartite_counts(L, parties, n)
            assert counts.g >= 0
            assert min(counts.e_tuple) >= 0
            assert min(counts.l_tuple) >= 0
            classes[(counts.g,) + counts.e_tuple + counts.s_tuple + counts.l_tuple] += 1
            # Matroid recovery from full labeled Pauli matroid.
            recon, counts_recon = matroids.recover_g_from_pauli_matroid(L, parties, n)
            assert recon == L
            assert counts_recon.g == counts.g
            matroid_reconstructed += 1
            # Cheap intersection formula and naive inclusion-exclusion.
            assert matroids.intersection_formula_g(L, parties, n) == counts.g
            intersection_formula_ok += 1
            ie = matroids.naive_inclusion_exclusion(L, parties, n)
            assert ie["inclusion_exclusion"] == ie["dim_L"] == n
            assert ie["triple_intersection"] == 0
            naive_ie_is_dim += 1
        # n=3 full local-Clifford orbit reconstruction check.
        orbits_ok = None
        if n == 3:
            by_counts = {}
            for L in bases:
                c = stabilizer.tripartite_counts(L, parties, n)
                by_counts.setdefault((c.g,) + c.e_tuple, set()).add(L)
            covered = set()
            for key, states in by_counts.items():
                g, e_AB, e_AC, e_BC = key
                rec = stabilizer.reconstruct_normal_form(1, 1, 1, g, e_AB, e_AC, e_BC)
                c = stabilizer.tripartite_counts(rec["basis"], rec["party_qubits"], n)
                assert (c.g,) + c.e_tuple == key
                assert tuple(c.e_tuple) == (e_AB, e_AC, e_BC)
                for party_idx, qs in enumerate(rec["party_qubits"]):
                    rr = stabilizer.support_flattening_rational_rank(
                        rec["support"], qs, rec["n_qubits"]
                    )
                    assert rr == 1 << c.s_tuple[party_idx]
                orb = stabilizer.local_clifford_orbit(rec["basis"], (1, 1, 1))
                assert orb == frozenset(states)
                assert covered.isdisjoint(orb)
                covered.update(orb)
            assert len(covered) == len(bases)
            orbits_ok = True
        else:
            for L in bases:
                c = stabilizer.tripartite_counts(L, parties, n)
                rec = stabilizer.reconstruct_normal_form(
                    2, 1, 1, c.g, c.e_AB, c.e_AC, c.e_BC
                )
                c2 = stabilizer.tripartite_counts(rec["basis"], rec["party_qubits"], n)
                assert (c2.g,) + c2.e_tuple == (c.g,) + c.e_tuple
                for party_idx, qs in enumerate(rec["party_qubits"]):
                    rr = stabilizer.support_flattening_rational_rank(
                        rec["support"], qs, rec["n_qubits"]
                    )
                    assert rr == 1 << c.s_tuple[party_idx]

        summary[f"n={n}"] = {
            "states": len(bases),
            "count_classes": len(classes),
            "counts": [
                {
                    "g": key[0],
                    "e_AB": key[1],
                    "e_AC": key[2],
                    "e_BC": key[3],
                    "s_A": key[4],
                    "s_B": key[5],
                    "s_C": key[6],
                    "l_A": key[7],
                    "l_B": key[8],
                    "l_C": key[9],
                    "multiplicity": mult,
                }
                for key, mult in sorted(classes.items())
            ],
            "full_labeled_matroid_reconstructed": matroid_reconstructed,
            "intersection_formula_verified": intersection_formula_ok,
            "naive_inclusion_exclusion_equals_dim_L": naive_ie_is_dim,
            "local_clifford_orbits_verified": orbits_ok,
        }
    return summary


def summarize_linear_maps_N3():
    classes = Counter()
    for f in range(512):
        rows = []
        for i in range(3):
            r = 0
            for j in range(3):
                if (f >> (3 * i + j)) & 1:
                    r |= 1 << j
            rows.append(r)
        counts = ca_families.graph_state_counts(rows, 3)
        classes[(counts.s_tuple, counts.g, counts.e_tuple, counts.l_tuple)] += 1
    return {
        "total_maps": 512,
        "count_classes": len(classes),
        "classes": [
            {
                "s": list(key[0]),
                "g": key[1],
                "e": list(key[2]),
                "l": list(key[3]),
                "multiplicity": mult,
            }
            for key, mult in sorted(classes.items())
        ],
    }


def summarize_ca_families(max_t=16):
    periodic = {}
    open_interval = {}
    for rule in (90, 102, 170):
        per_rows = []
        open_rows = []
        for t in range(1, max_t + 1):
            N = 3 * t
            c = ca_families.periodic_graph_counts(N, t, rule)
            rank = ca_families.map_rank(ca_families.periodic_map_rows(N, rule, t), N)
            assert rank == ca_families.periodic_rank_closed_N3t(rule, t)
            per_rows.append({
                "t": t, "N": N, "map_rank": rank,
                "s": list(c.s_tuple), "g": c.g, "e": list(c.e_tuple),
            })
            c = ca_families.open_graph_counts(N, t, rule)
            rank = ca_families.map_rank(ca_families.open_map_rows_rule(N, rule, t), N)
            assert rank == ca_families.open_rank_closed(N, rule, t)
            open_rows.append({
                "t": t, "N": N, "map_rank": rank,
                "s": list(c.s_tuple), "g": c.g, "e": list(c.e_tuple),
            })
        periodic[f"rule_{rule}"] = per_rows
        open_interval[f"rule_{rule}"] = open_rows
    return {"periodic_N_eq_3t": periodic, "open_interval_N_eq_3t": open_interval}


def block_rank_counterexample():
    # GHZ^2 vs triangle of three EPR pairs, n_A=n_B=n_C=2 (6 qubits).
    n = 6
    ghz_rows = []
    for c in range(2):
        a, b, cc = c, 2 + c, 4 + c
        ghz_rows.append((1 << a) | (1 << b) | (1 << cc))
        ghz_rows.append(((1 << a) | (1 << b)) << n)
        ghz_rows.append(((1 << b) | (1 << cc)) << n)
    L_ghz = gf2.rref_basis(ghz_rows)
    bell_rows = []
    for u, v in ((0, 2), (1, 4), (3, 5)):
        bell_rows.append((1 << u) | (1 << v))
        bell_rows.append(((1 << u) | (1 << v)) << n)
    L_bell = gf2.rref_basis(bell_rows)
    parties = ((0, 1), (2, 3), (4, 5))
    c_ghz = stabilizer.tripartite_counts(L_ghz, parties, n)
    c_bell = stabilizer.tripartite_counts(L_bell, parties, n)
    rank_ghz = matroids.pauli_block_rank_profile(L_ghz, parties, n)
    rank_bell = matroids.pauli_block_rank_profile(L_bell, parties, n)
    assert rank_ghz == rank_bell
    x_mask = (1 << n) - 1
    return {
        "block_ranks_GHZ2": rank_ghz,
        "block_ranks_Bell3": rank_bell,
        "g_GHZ2": c_ghz.g,
        "g_Bell3": c_bell.g,
        "s_GHZ2": list(c_ghz.s_tuple),
        "s_Bell3": list(c_bell.s_tuple),
        "e_GHZ2": list(c_ghz.e_tuple),
        "e_Bell3": list(c_bell.e_tuple),
        "rank_all_X_coords_GHZ2": gf2.projection_dim(L_ghz, x_mask),
        "rank_all_X_coords_Bell3": gf2.projection_dim(L_bell, x_mask),
    }


def run_all(max_t=16):
    return {
        "subspace_flattenings": summarize_subspace_flattenings(),
        "stabilizer_lagrangians": summarize_stabilizer_lagrangians(),
        "linear_maps_N3": summarize_linear_maps_N3(),
        "block_rank_counterexample": block_rank_counterexample(),
        "ca_families": summarize_ca_families(max_t=max_t),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=None)
    parser.add_argument("--max-t", type=int, default=16)
    args = parser.parse_args()
    summary = run_all(max_t=args.max_t)
    text = json.dumps(summary, indent=2, sort_keys=True)
    if args.out:
        with open(args.out, "w") as fh:
            fh.write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
