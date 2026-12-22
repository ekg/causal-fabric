"""Tensor constructions and exact small-format certificates.

All rational decisions use ``fractions.Fraction`` Gaussian elimination from the
repository's exact linear algebra module.  GF(2) CP ranks are exact finite-field
ranks and are not identified with rational ranks unless a separate mod-2 lower
bound plus an explicit rational upper bound is supplied.
"""

from __future__ import annotations

from fractions import Fraction
from functools import lru_cache
from itertools import combinations

from experiments.r5b_partition.examples import flattening_rank_q
from experiments.r5b_partition.gf2_tensors import (
    canonical_bipartitions,
    exact_rank_table,
    flattening_rank_gf2,
    rank1_terms_qubits,
    support_indices,
    tensor_from_support,
)
from experiments.r5b_partition.graph_tensors import (
    bell_product_tensor,
    graph_cut_size,
)
from experiments.r5b_partition.partitions import set_partitions_masks


def ghz_states(n):
    """Basis states (as bit-index integers) of the unnormalized n-qubit GHZ."""
    return [0, (1 << n) - 1]


def w_states(n):
    """Basis states of the unnormalized n-qubit W state."""
    return [1 << i for i in range(n)]


def packed_mask(states):
    return tensor_from_support(states)


def all_cut_ranks_gf2(mask, n):
    """Exact GF(2) flattening rank for every nonempty proper qubit subset."""
    full = (1 << n) - 1
    return {
        subset: flattening_rank_gf2(mask, n, subset)
        for subset in range(1, full)
    }


@lru_cache(maxsize=None)
def ghz_w_cut_family_checks(max_n=5):
    """Verify GHZ_n and W_n have identical complete cut functions (all rank 2)."""
    rows = {}
    all_ok = True
    for n in range(2, max_n + 1):
        ghz_ranks = all_cut_ranks_gf2(packed_mask(ghz_states(n)), n)
        w_ranks = all_cut_ranks_gf2(packed_mask(w_states(n)), n)
        equal = ghz_ranks == w_ranks
        all_rank_two = set(ghz_ranks.values()) == {2} and set(w_ranks.values()) == {2}
        ok = equal and all_rank_two
        all_ok = all_ok and ok
        rows[str(n)] = {
            "cut_function_equal": equal,
            "all_cut_ranks_equal_two": all_rank_two,
            "canonical_cut_vector": [
                ghz_ranks[s] for s in canonical_bipartitions(n)
            ],
            "num_cuts_checked": len(ghz_ranks),
            "ok": ok,
        }
    return {"max_n": max_n, "all_ok": all_ok, "by_n": rows}


@lru_cache(maxsize=None)
def mask5804_rational_certificate():
    """Explicit 0/1 four-qubit rational tensor with every cut maximal.

    Support states ``[2, 3, 5, 7, 9, 10, 12]``.  All 15 nonempty proper
    flattening ranks are exact over Q: singleton cuts rank 2, pair cuts rank 4,
    triple cuts rank 2.  Hence every 3-block partition (sizes 2+1+1) has a
    pair block of cut rank 4 and CP rank at least 4, while the cut-rank
    minimax itself is 4.
    """
    support = [2, 3, 5, 7, 9, 10, 12]
    tensor = {
        tuple((state >> q) & 1 for q in range(4)): Fraction(1)
        for state in support
    }
    ranks = {}
    for subset in range(1, 15):
        left = [q for q in range(4) if (subset >> q) & 1]
        ranks[subset] = int(flattening_rank_q(tensor, 4, left))
    by_popcount = {}
    for size in (1, 2, 3):
        by_popcount[str(size)] = sorted(
            {rank for subset, rank in ranks.items() if subset.bit_count() == size}
        )
    minimax = {}
    for k in (2, 3, 4):
        minimax[str(k)] = min(
            max(ranks[block] for block in part)
            for part in set_partitions_masks(4, k)
        )
    return {
        "mask": 5804,
        "support_states": support,
        "support_indices": support_indices(5804, 4),
        "cut_ranks_by_subset": {str(s): r for s, r in sorted(ranks.items())},
        "cut_ranks_by_popcount": by_popcount,
        "full_cut_maximal_for_4qubits": (
            by_popcount == {"1": [2], "2": [4], "3": [2]}
        ),
        "min_max_cut_rank_by_k": minimax,
        "log2_min_max_cut_rank_display": {
            "2": 1.0, "3": 2.0, "4": 1.0,
        },
        "cp_lower_bound_k3": minimax["3"],
    }


@lru_cache(maxsize=None)
def graph_tensor_rational_cut_certificates():
    """Exact rational checks of ``rank_Q = 2^{|delta(S)|}`` on small graphs."""
    cases = {
        "star_K14": (5, [(0, 1), (0, 2), (0, 3), (0, 4)]),
        "complete_K4": (4, [(i, j) for i in range(4) for j in range(i + 1, 4)]),
    }
    out = {}
    all_ok = True
    for name, (n, edges) in cases.items():
        tensor = bell_product_tensor(edges, n)
        full = (1 << n) - 1
        checks = {}
        case_ok = True
        for subset in range(1, full):
            if not (subset & 1):
                continue
            left = [v for v in range(n) if (subset >> v) & 1]
            exact_rank = int(flattening_rank_q(tensor, n, left))
            cut_size = graph_cut_size(n, edges, subset)
            predicted = 1 << cut_size
            ok = exact_rank == predicted
            case_ok = case_ok and ok
            checks[str(subset)] = {
                "cut_size": cut_size,
                "exact_rank_q": exact_rank,
                "predicted_2_pow_cut_size": predicted,
                "ok": ok,
            }
        all_ok = all_ok and case_ok
        out[name] = {
            "n_vertices": n,
            "edges": [list(e) for e in edges],
            "support_entries": len(tensor),
            "all_ok": case_ok,
            "checks": checks,
        }
    return {"all_ok": all_ok, "cases": out}


@lru_cache(maxsize=None)
def w5_gf2_cp_rank_certificate():
    """Exact GF(2) CP rank of the five-qubit W state via meet-in-the-middle.

    Rank 1 terms are the 3^5 = 243 nonzero product vectors.  We verify that
    W5 is not a sum of at most four distinct terms (pair-sum matching) and
    record the explicit five-term product decomposition given by its support.
    """
    terms = rank1_terms_qubits(5)
    term_set = set(terms)
    w_mask = packed_mask(w_states(5))
    pair_sums = {0}
    for i in range(len(terms)):
        ti = terms[i]
        for j in range(i + 1, len(terms)):
            pair_sums.add(ti ^ terms[j])
    rank_le_1 = w_mask in term_set
    rank_le_2 = w_mask in pair_sums
    rank_le_3 = any((w_mask ^ term) in pair_sums for term in terms)
    rank_le_4_witness = None
    for value in pair_sums:
        if (w_mask ^ value) in pair_sums:
            rank_le_4_witness = value
            break
    exact_rank = 5 if not rank_le_4_witness and not rank_le_3 else None
    return {
        "num_rank1_terms": len(terms),
        "num_pair_sums": len(pair_sums),
        "rank_le_1": rank_le_1,
        "rank_le_2": rank_le_2,
        "rank_le_3": rank_le_3,
        "rank_le_4": rank_le_4_witness is not None,
        "rank_le_4_intermediate_xor": rank_le_4_witness,
        "explicit_support_decomposition_length": 5,
        "exact_cp_rank_gf2": exact_rank,
    }


@lru_cache(maxsize=None)
def w4_ghz4_named_certificate():
    """Exact GF(2) full and 3-block partition ranks for W4 and GHZ4."""
    table4 = exact_rank_table(4)
    pairs = list(combinations(range(4), 2))
    pair_tables = {pair: exact_rank_table(4, pair) for pair in pairs}
    out = {}
    for name, states in (("ghz4", ghz_states(4)), ("w4", w_states(4))):
        mask = packed_mask(states)
        cut_ranks = all_cut_ranks_gf2(mask, 4)
        out[name] = {
            "mask": mask,
            "support_states": states,
            "cut_ranks": {str(s): r for s, r in sorted(cut_ranks.items())},
            "complete_cut_function_all_two": set(cut_ranks.values()) == {2},
            "R4": int(table4[mask]),
            "R3_min": min(int(pair_tables[pair][mask]) for pair in pairs),
            "R2_min": min(cut_ranks.values()),
        }
    out["same_complete_cut_function"] = (
        out["ghz4"]["cut_ranks"] == out["w4"]["cut_ranks"]
    )
    return out
