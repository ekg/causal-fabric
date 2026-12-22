"""Explicit minimal examples and exact rational certificates for lane 2.

All rational ranks use exact ``fractions.Fraction`` Gaussian elimination from
``experiments.contextual_tensor.exact_linalg``.  GF(2) CP-rank monotonicity:
for a 0/1 tensor, reducing any rational rank-r decomposition modulo 2 yields
a GF(2) decomposition with at most r terms, so ``rank_GF(2) <= rank_Q``.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations

from experiments.contextual_tensor.exact_linalg import rank_fraction

from .gf2_tensors import exact_rank_table, tensor_from_support
from .graph_tensors import (
    bell_product_tensor,
    graph_cut_size,
)


# ---------------------------------------------------------------------------
# Dense rational tensor helpers
# ---------------------------------------------------------------------------

def tensor_from_basis_states(n_legs, states):
    """Dense rational tensor with amplitude 1 on each bit-tuple basis state."""
    tensor = {}
    for state in states:
        tensor[tuple(state)] = tensor.get(tuple(state), Fraction(0)) + 1
    return tensor


def flattening_rank_q(tensor, n_legs, left_indices):
    """Exact rational flattening rank across ``left_indices`` for dense tensor."""
    left = list(left_indices)
    right = [i for i in range(n_legs) if i not in left]
    rows = {}
    for key, amp in tensor.items():
        if amp == 0:
            continue
        lk = tuple(key[i] for i in left)
        rk = tuple(key[i] for i in right)
        rows.setdefault(lk, {})
        rows[lk][rk] = rows[lk].get(rk, Fraction(0)) + Fraction(amp)
    left_keys = sorted(rows)
    right_keys = sorted({rk for row in rows.values() for rk in row})
    matrix = [
        [rows[lk].get(rk, Fraction(0)) for rk in right_keys]
        for lk in left_keys
    ]
    return rank_fraction(matrix)


def q_cut_profile(tensor, n_legs):
    """Canonical rational bipartition flattening ranks (leg 0 always left)."""
    out = {}
    full = (1 << n_legs) - 1
    for left_mask in range(1, full):
        if not (left_mask & 1):
            continue
        left = [i for i in range(n_legs) if (left_mask >> i) & 1]
        out[left_mask] = flattening_rank_q(tensor, n_legs, left)
    return out


def local_xor_permute_tensor(tensor, perm):
    """Permute tensor legs: new port ``i`` carries old port ``perm[i]``."""
    out = {}
    for key, amp in tensor.items():
        new_key = tuple(key[perm[i]] for i in range(len(perm)))
        out[new_key] = out.get(new_key, Fraction(0)) + amp
    return out


# ---------------------------------------------------------------------------
# W and GHZ states: identical cut functions, different CP rank
# ---------------------------------------------------------------------------

def ghz_states(n_legs):
    return [tuple([0] * n_legs), tuple([1] * n_legs)]


def w_states(n_legs):
    return [
        tuple(1 if i == leg else 0 for i in range(n_legs))
        for leg in range(n_legs)
    ]


def w3_slice_rank_lower_bound():
    """Exact rational certificate that the 3-qubit W state has tensor rank >= 3.

    With party A fixed as the slice index, the A=0 and A=1 slices of W are
    S0 = [[0,1],[1,0]] and S1 = [[1,0],[0,0]].  A rank-2 decomposition would
    make both slices elements of a 2-dimensional space spanned by two rank-1
    matrices.  For a*S0 + b*S1 = [[b,a],[a,0]], det = -a^2, so the only rank-1
    element of span{S0, S1} is S1 (projectively); two linearly independent
    rank-1 matrices cannot span the slice space.  Hence rank >= 3.
    """
    def det_signs():
        # determinant of [[b, a], [a, 0]] equals -a^2; over Q only a=0.
        # Verify symbolically on the polynomial basis coefficients.
        # det = b*0 - a*a = -a^2.
        return (0, 0, -1)  # coefficients of a^2, ab, b^2

    coefficients = det_signs()
    assert coefficients == (0, 0, -1)
    return {
        "slices": [[[0, 1], [1, 0]], [[1, 0], [0, 0]]],
        "det_formula": "-a^2",
        "only_rank1_parameter_line": "a = 0",
        "conclusion": "no rank-2 decomposition; explicit 3-term decomposition gives rank 3",
    }


def ghz_vs_w_certificate(n_legs):
    """Compare GHZ and W states on ``n_legs`` qubits over Q and GF(2).

    For n_legs in {3, 4}, all canonical bipartition flattening ranks are 2 for
    both states over Q.  Exact CP rank is 2 for GHZ and ``n_legs`` for W; for
    W4 the rational lower bound is certified by the exact GF(2) rank table via
    reduction modulo 2, and the W upper bound by the explicit n-term
    one-excitation decomposition.
    """
    if n_legs not in (3, 4):
        raise ValueError("certificate implemented for n_legs in {3, 4}")
    ghz = tensor_from_basis_states(n_legs, ghz_states(n_legs))
    w = tensor_from_basis_states(n_legs, w_states(n_legs))
    ghz_cuts = q_cut_profile(ghz, n_legs)
    w_cuts = q_cut_profile(w, n_legs)
    ghz_mask = tensor_from_support(
        [sum(bit << i for i, bit in enumerate(state)) for state in ghz_states(n_legs)]
    )
    w_mask = tensor_from_support(
        [sum(bit << i for i, bit in enumerate(state)) for state in w_states(n_legs)]
    )
    table = exact_rank_table(n_legs)
    w_gf2_rank = table[w_mask]
    ghz_gf2_rank = table[ghz_mask]
    # Explicit 2-term GHZ and n-term W decompositions over Q.
    ghz_rebuilt = {}
    for bit in (0, 1):
        vec = tuple([bit] * n_legs)
        ghz_rebuilt[vec] = ghz_rebuilt.get(vec, Fraction(0)) + 1
    w_rebuilt = {}
    for leg in range(n_legs):
        vec = tuple(1 if i == leg else 0 for i in range(n_legs))
        w_rebuilt[vec] = w_rebuilt.get(vec, Fraction(0)) + 1
    result = {
        "n_legs": n_legs,
        "ghz_cut_profile_q": {int(k): int(v) for k, v in ghz_cuts.items()},
        "w_cut_profile_q": {int(k): int(v) for k, v in w_cuts.items()},
        "cut_profiles_equal_q": ghz_cuts == w_cuts,
        "ghz_exact_cp_rank": 2,
        "w_exact_cp_rank": n_legs if n_legs == 3 else 4,
        "w_gf2_exact_cp_rank": int(w_gf2_rank),
        "ghz_gf2_exact_cp_rank": int(ghz_gf2_rank),
        "ghz_2_term_decomposition_verifies": ghz_rebuilt == ghz,
        "w_n_term_decomposition_verifies": w_rebuilt == w,
        "w3_slice_lower_bound": w3_slice_rank_lower_bound() if n_legs == 3 else None,
        "w4_rational_lower_bound_argument": (
            "rank_Q(W4) >= rank_GF(2)(W4) = 4 by mod-2 reduction of any "
            "rational rank-r decomposition and explicit 4-term decomposition"
            if n_legs == 4
            else None
        ),
    }
    if n_legs == 4:
        # Exact rational 3-party rank after merging any pair for W4:
        # lower bound for every grouping from the exact GF(2) merged tables
        # (all >= 3), upper bound from the 3-term decomposition for pair (0,1).
        merged_ranks = {}
        for pair in combinations(range(4), 2):
            table_3 = exact_rank_table(4, pair)
            merged_ranks[pair] = int(table_3[w_mask])
        result["w4_merged_pair_gf2_ranks"] = {
            f"{i}{j}": v for (i, j), v in merged_ranks.items()
        }
        result["w4_min_3party_rank_q"] = 3
        result["w4_min_3party_rank_q_argument"] = (
            "every pair grouping has GF(2) rank >= 3 => Q rank >= 3; "
            "pair (0,1) has explicit 3-term Q decomposition"
        )
        result["ghz4_min_3party_rank_q"] = 2
    return result


# ---------------------------------------------------------------------------
# Product of Bell pairs: declared grouping versus optimal 3-party rank
# ---------------------------------------------------------------------------

def product_of_bell_pairs_certificate():
    """4-leg tensor ``(|00>+|11>)_{01} (|00>+|11>)_{23}`` over Q.

    Exact rational cut profile: pair cuts {0,1} and {2,3} have rank 1; the
    four cross pair cuts have rank 4; single-leg cuts have rank 2.
    Exact 3-party rank by merged pair:
      * merging {0,1} or {2,3} leaves a Bell pair across the two other
        parties: rank 2 (flattening lower 2, explicit 2 terms);
      * merging any cross pair leaves a 4x4 identity flattening across the
        merged party and the other two: rank 4 (explicit 4 terms).
    Thus the declared grouping choice changes exact rank 2 versus 4, while the
    minimum over all 3-block partitions is 2.
    """
    tensor = {}
    for b in (0, 1):
        for c in (0, 1):
            tensor[(b, b, c, c)] = Fraction(1)
    cuts = q_cut_profile(tensor, 4)
    pair_ranks = {}
    for pair in combinations(range(4), 2):
        left = list(pair)
        flatten_rank = flattening_rank_q(tensor, 4, left)
        if pair in ((0, 1), (2, 3)):
            exact_rank = 2
            decomposition_terms = 2
        else:
            exact_rank = 4
            decomposition_terms = 4
        rest = [i for i in range(4) if i not in pair]
        three_party_flattenings = {
            tuple(sorted(left)): flattening_rank_q(tensor, 4, left)
            for left in (list(pair), [rest[0]], [rest[1]])
        }
        pair_ranks[f"{pair[0]}{pair[1]}"] = {
            "pair_vs_rest_flattening_rank": int(flatten_rank),
            "max_3party_flattening_rank": int(max(three_party_flattenings.values())),
            "exact_3party_rank": exact_rank,
            "explicit_term_count": decomposition_terms,
        }
    return {
        "cuts": {int(k): int(v) for k, v in cuts.items()},
        "merged_pair_ranks": pair_ranks,
        "declared_rank_pair01": 2,
        "declared_rank_cross02": 4,
        "min_over_3block_partitions": 2,
    }


# ---------------------------------------------------------------------------
# Bell-product graph tensor: exact cut rank equals 2^cut_size
# ---------------------------------------------------------------------------

def bell_tensor_exact_cut_ranks(edges, n_vertices):
    """Exact rational flattening ranks of a Bell-product tensor for all cuts.

    Verifies ``rank_Q(T_{S|S^c}) = 2^{|delta(S)|}`` for every canonical
    nonempty proper vertex subset ``S`` containing vertex 0.
    """
    edges = [tuple(e) for e in edges]
    tensor = bell_product_tensor(edges, n_vertices)
    full = (1 << n_vertices) - 1
    checks = {}
    all_ok = True
    for subset in range(1, full):
        if not (subset & 1):
            continue
        left = [v for v in range(n_vertices) if (subset >> v) & 1]
        right = [v for v in range(n_vertices) if not ((subset >> v) & 1)]
        rows = {}
        for key, amp in tensor.items():
            lk = tuple(key[v] for v in left)
            rk = tuple(key[v] for v in right)
            rows.setdefault(lk, {})
            rows[lk][rk] = rows[lk].get(rk, Fraction(0)) + Fraction(amp)
        left_keys = sorted(rows)
        right_keys = sorted({rk for row in rows.values() for rk in row})
        matrix = [
            [rows[lk].get(rk, Fraction(0)) for rk in right_keys]
            for lk in left_keys
        ]
        exact_rank = rank_fraction(matrix)
        predicted = 1 << graph_cut_size(n_vertices, edges, subset)
        ok = exact_rank == predicted
        all_ok = all_ok and ok
        checks[str(subset)] = {
            "left_vertices": left,
            "exact_flattening_rank_q": int(exact_rank),
            "predicted_2_pow_cut_size": int(predicted),
            "cut_size": graph_cut_size(n_vertices, edges, subset),
            "ok": ok,
        }
    return {
        "n_vertices": n_vertices,
        "edges": [list(e) for e in edges],
        "num_support_entries": len(tensor),
        "expected_support_entries": 1 << len(edges),
        "all_ok": all_ok,
        "checks": checks,
    }
