"""Named exact examples/witnesses for Round-8 lane A1 (additive theory)."""

from __future__ import annotations

from itertools import product
from typing import Any, Dict, List

from . import core as c


def mask_slp_stats_table() -> List[Dict[str, Any]]:
    """Exact transposed 4-state mask-SLP construction stats for small H."""
    rows: List[Dict[str, Any]] = []
    for H in range(1, 5):
        for i, T in ((0, 0), (0, (1 << H) - 1), (1 % (1 << H), (1 << H) - 2)):
            if i < 0 or T < 0:
                continue
            slp, _, stats = c.rule102_mask_slp(H, i, T)
            rows.append(
                {
                    "H": H,
                    "i": i,
                    "T": T,
                    "distinct_state_level_pairs": stats["distinct_state_level_pairs"],
                    "nodes_created": stats["nodes_created"],
                    "mask_length": slp.length,
                }
            )
    return rows


def subset_sum_reduction_example() -> Dict[str, Any]:
    """Small exact Rule-102 query reduction final step and its table."""
    k = 3
    L = 1 << k
    weights = [1, 1, 2]
    slp, stats = c.build_subset_sum_slp(weights, k)
    N = slp.length
    H = 0
    while (1 << H) < N + L + 1:
        H += 1
    T = (1 << H) - L
    word = slp.expand()
    positions = [j for j, b in enumerate(word) if b == 1]
    query_rows = []
    for B in range(L):
        got = c.rule102_query_via_two_slps(slp, B, T)["answer"]
        expected = c.parity_subsets_congruent(weights, B, k)
        query_rows.append(
            {"B": B, "query": got, "parity_subsets_mod_L": expected}
        )
    return {
        "k": k,
        "L": L,
        "weights": weights,
        "N": N,
        "H": H,
        "T": T,
        "g": stats["slp_nodes"],
        "shifts": stats["shifts"],
        "pads": stats["pads"],
        "position_count": len(positions),
        "position_residues": c.position_residues(word, k),
        "subset_sums_mod_L": c.subset_sums_mod(weights, k),
        "query_rows": query_rows,
    }


def shift_span_table() -> List[Dict[str, Any]]:
    """Cyclic shift-span ranks of subcube masks vs the formula N - T."""
    rows: List[Dict[str, Any]] = []
    for H in range(1, 5):
        N = 1 << H
        for T in sorted(set([0, 1, N // 2, N - 1])):
            if T < 0 or T >= N:
                continue
            word = c.subcube_indicator_word(H, T)
            rank = c.cyclic_shift_span_rank(word)
            rows.append(
                {
                    "H": H,
                    "N": N,
                    "T": T,
                    "shift_span_rank": rank,
                    "N_minus_T": N - T,
                }
            )
    return rows


def all_residues_table() -> List[Dict[str, Any]]:
    """Named all-residues SLP family sizes and residue coverage."""
    rows: List[Dict[str, Any]] = []
    for k in range(1, 6):
        fam = c.all_residues_node_family(k)
        slp: c.SLP1 = fam["slp"]
        word = slp.expand(cap=1_000_000)
        ones = [j for j, b in enumerate(word) if b == 1]
        rows.append(
            {
                "k": k,
                "L": fam["L"],
                "g": fam["g"],
                "length": fam["length"],
                "one_count": len(ones),
                "distinct_residues": len(set(j % fam["L"] for j in ones)),
                "all_residues_covered": sorted(set(j % fam["L"] for j in ones))
                == list(range(fam["L"])),
                "canonical_dyadic": c.is_canonical_dyadic_slp(slp),
            }
        )
    return rows


def _buggy_linear_system_from_circuit(
    n_inputs: int, gates, output_var: int
):
    """Deliberately buggy surrogate allocator (selector ids collide with gate
    output ids when gate outputs were pre-assigned).  Kept only as a rejected
    prototype witness; the corrected allocator starts after max variable id."""
    eqs = []
    next_var = n_inputs  # BUG: should be max_var + 1
    for typ, ins, out in gates:
        if typ == "NOT":
            (x,) = ins
            s0, s1 = next_var, next_var + 1
            next_var += 2
            eqs.append(({s0: 1, s1: 1}, 1))
            eqs.append(({x: 1, s1: -1}, 0))
            eqs.append(({out: 1, s0: -1}, 0))
        else:
            raise ValueError("buggy witness only covers NOT")
    eqs.append(({output_var: 1}, 1))
    return eqs, next_var


def surrogate_collision_witness() -> Dict[str, Any]:
    """Exact negative-result witness: a prototype ID collision, not a theorem
    counterexample.  Corrected allocator agrees with brute circuit parity."""
    n_inputs = 2
    gates = [("NOT", (1,), 2), ("NOT", (0,), 3)]
    output_var = 3
    circuit_parity = c.parity_satisfying_circuit(n_inputs, gates, output_var)
    # buggy allocator
    bug_eqs, bug_nv = _buggy_linear_system_from_circuit(
        n_inputs, gates, output_var
    )
    bug_w, bug_t, _, _ = c.subset_sum_from_equations(bug_eqs, bug_nv)
    bug_parity = c.parity_subsets_bounded(bug_w, bug_t, max_items=16)
    # corrected allocator
    good_eqs, good_nv = c.linear_system_from_circuit(
        n_inputs, gates, output_var
    )
    good_w, good_t, _, _ = c.subset_sum_from_equations(good_eqs, good_nv)
    good_parity = c.parity_subsets_bounded(good_w, good_t, max_items=16)
    return {
        "circuit": {
            "n_inputs": n_inputs,
            "gates": [[t, list(ins), out] for t, ins, out in gates],
            "output_var": output_var,
        },
        "circuit_parity": circuit_parity,
        "buggy_allocator": {
            "num_vars": bug_nv,
            "items": len(bug_w),
            "subset_parity": bug_parity,
            "agrees_with_circuit": bug_parity == circuit_parity,
        },
        "corrected_allocator": {
            "num_vars": good_nv,
            "items": len(good_w),
            "subset_parity": good_parity,
            "agrees_with_circuit": good_parity == circuit_parity,
        },
    }


def circuit_reduction_example() -> Dict[str, Any]:
    """Compact circuit -> linear system -> subset sum -> Rule-102 query chain.

    Uses the 1-input NOT circuit output=1 (parity 1): 8 subset items and
    bounded Frobenius support so the final Rule-102 query can be evaluated
    independently by SLP point queries without expansion.
    """
    n_inputs = 1
    gates = [("NOT", (0,), 1)]
    output_var = 1
    circuit_parity = c.parity_satisfying_circuit(n_inputs, gates, output_var)
    eqs, nv = c.linear_system_from_circuit(n_inputs, gates, output_var)
    weights, target, B, neq = c.subset_sum_from_equations(eqs, nv)
    subset_parity = c.parity_subsets_bounded(weights, target, max_items=16)
    k = max(target.bit_length(), sum(weights).bit_length()) + 1
    slp, stats = c.build_subset_sum_slp(weights, k)
    N = slp.length
    H = 0
    while (1 << H) < N + (1 << k) + 1:
        H += 1
    T = (1 << H) - (1 << k)
    qres = c.rule102_query_via_support_queries(slp, target, T, cap=100_000)
    query = qres["answer"]
    return {
        "n_inputs": n_inputs,
        "gates": [["NOT", [0], 1]],
        "output_var": output_var,
        "num_linear_vars": nv,
        "num_linear_equations": neq,
        "num_subset_items": len(weights),
        "subset_base": B,
        "subset_target": target,
        "k": k,
        "slp_g": stats["slp_nodes"],
        "slp_length": N,
        "H": H,
        "log2_slp_length": N.bit_length(),
        "T_bit_length": T.bit_length(),
        "submask_support_size": qres["submask_support_size"],
        "circuit_parity": circuit_parity,
        "subset_parity": subset_parity,
        "rule102_query": query,
    }


def collect_examples() -> Dict[str, Any]:
    return {
        "mask_slp_stats_table": mask_slp_stats_table(),
        "subset_sum_reduction_example": subset_sum_reduction_example(),
        "shift_span_table": shift_span_table(),
        "all_residues_table": all_residues_table(),
        "surrogate_collision_witness": surrogate_collision_witness(),
        "circuit_reduction_example": circuit_reduction_example(),
    }
