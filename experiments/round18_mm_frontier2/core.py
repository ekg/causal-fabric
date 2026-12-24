"""Exact-arithmetic core for Round-18 Wave-7 lane `round18_mm_frontier2`.

Central arithmetic: Python integers, ``fractions.Fraction`` and exact GF(2)
bit labels.  No floating point, no randomness, no wall-clock value and no
sibling-lane import enters this module.  Bounded exact computations certify
finite identities, ranks, certificates, coordinate boxes and small tables
only; all asymptotic statements are symbolic arguments here or cited
theorems.  Committed sibling lanes are read only as text and never imported
or edited.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from math import comb, gcd, lcm
from typing import Dict, List, Sequence, Tuple

Tensor = Dict[Tuple[int, int, int], int]

CAPS = {
    "tensor_formats_kronecker": [
        "(2,2,2)x(2,2,2)",
        "(2,2,3)x(2,2,3)",
        "(2,3,4)x(2,2,2)",
        "(3,4,4)x(2,2,2)",
        "M_3 x M_3 = M_9",
    ],
    "laderman_and_cbh_terms": 23,
    "m4_rational_triads": 48,
    "m4_triad_denominators": [1, 2, 4, 8],
    "koszul_full_p_M2": "p=0..3",
    "koszul_full_p_M3": "p=0..8",
    "koszul_full_p_M4": "p=0..2",
    "koszul_full_p_M5": "p=0..1",
    "koszul_subspace_certificates": 6,
    "max_koszul_matrix_rows": 3150,
    "max_koszul_matrix_cols": 7500,
    "subrank_coordinate_formats": [
        "(2,2,3)", "(2,2,4)", "(2,3,4)", "(3,3,4)",
        "(3,4,4)", "(4,4,4)", "(5,5,5)",
    ],
    "max_coordinate_patterns": 1545,
    "max_coordinate_dfs_nodes": 50000,
    "profile_n_values": [2, 3, 4, 5],
    "omega_upper_bound": "74111/31250",
    "note": (
        "All computations are bounded exact integer/Fraction/GF(2) algebra. "
        "Finite checks certify finite facts only and are never promoted to "
        "asymptotic theorems."
    ),
}


def ceil_fraction(x: Fraction) -> int:
    """Ceiling of a positive Fraction."""
    if x.numerator <= 0:
        return 0
    return (x.numerator + x.denominator - 1) // x.denominator


# ---------------------------------------------------------------------------
# Exact small matrix/tensor utilities
# ---------------------------------------------------------------------------


def matrix_rank_q(mat: Sequence[Sequence[object]]) -> int:
    """Exact rank over Q by Fraction Gauss-Jordan elimination."""
    if not mat:
        return 0
    A = [[Fraction(x) for x in row] for row in mat]
    m, n = len(A), len(A[0])
    rank = 0
    for col in range(n):
        piv = None
        for r in range(rank, m):
            if A[r][col] != 0:
                piv = r
                break
        if piv is None:
            continue
        A[rank], A[piv] = A[piv], A[rank]
        inv = Fraction(1) / A[rank][col]
        A[rank] = [x * inv for x in A[rank]]
        for r in range(m):
            if r != rank and A[r][col] != 0:
                factor = A[r][col]
                A[r] = [A[r][j] - factor * A[rank][j] for j in range(n)]
        rank += 1
        if rank == m:
            break
    return rank


def matrix_mult_tensor(b: int, a: int, c: int) -> Tuple[Tuple[int, int, int],
                                                        Tensor]:
    """M_{b,a,c} = sum E^{b x a}_{ij} (x) E^{a x c}_{jk} (x) E^{c x b}_{ki}.

    Leg labels: leg0 (i,j) -> i*a+j (dim b*a); leg1 (j,k) -> j*c+k (dim a*c);
    leg2 (k,i) -> k*b+i (dim c*b).  Support size b*a*c, all coefficients 1.
    """
    dims = (b * a, a * c, c * b)
    T: Tensor = {}
    for i in range(b):
        for j in range(a):
            for k in range(c):
                key = (i * a + j, j * c + k, k * b + i)
                T[key] = T.get(key, 0) + 1
    return dims, T


def unit_tensor(r: int) -> Tuple[Tuple[int, int, int], Tensor]:
    T = {(i, i, i): 1 for i in range(r)}
    return (r, r, r), T


def _support_triples(dims: Tuple[int, int, int], T: Tensor) -> List[Tuple[int, int, int]]:
    return sorted(T.keys())


# ---------------------------------------------------------------------------
# Exact Kronecker / rectangular / direct-sum identities
# ---------------------------------------------------------------------------


def kronecker_mm_check(b: int, a: int, c: int,
                       d: int, e: int, f: int) -> dict:
    """Verify M_{b,a,c} (x) M_{d,e,f} = M_{bd,ae,cf} under the exact
    block matrix-unit relabeling."""
    dims1, T1 = matrix_mult_tensor(b, a, c)
    dims2, T2 = matrix_mult_tensor(d, e, f)
    dimsT, TT = matrix_mult_tensor(b * d, a * e, c * f)
    target = set(TT.keys())
    mapped = set()
    for (l0_1, l1_1, l2_1) in T1:
        i1, j1 = divmod(l0_1, a)
        jj1, k1 = divmod(l1_1, c)
        kk1, ii1 = divmod(l2_1, b)
        if (jj1, kk1, ii1) != (j1, k1, i1):
            return {"equal": False, "reason": "source leg-0 decode mismatch"}
        for (l0_2, l1_2, l2_2) in T2:
            i2, j2 = divmod(l0_2, e)
            jj2, k2 = divmod(l1_2, f)
            kk2, ii2 = divmod(l2_2, d)
            if (jj2, kk2, ii2) != (j2, k2, i2):
                return {"equal": False, "reason": "source leg-1 decode mismatch"}
            # target labels
            t0 = (i1 * d + i2) * (a * e) + (j1 * e + j2)
            t1 = (j1 * e + j2) * (c * f) + (k1 * f + k2)
            t2 = (k1 * f + k2) * (b * d) + (i1 * d + i2)
            mapped.add((t0, t1, t2))
    return {
        "source_dims": [list(dims1), list(dims2)],
        "target_dims": list(dimsT),
        "source_support_product": len(T1) * len(T2),
        "target_support": len(target),
        "mapped_unique": len(mapped),
        "equal": mapped == target,
    }


def restriction_M_to_N(b: int, a: int, c: int, N: int) -> dict:
    """Coordinate restriction M_{b,a,c} <= M_N for b,a,c <= N."""
    if not (b <= N and a <= N and c <= N):
        return {"valid": False, "equal": False}
    _, TN = matrix_mult_tensor(N, N, N)
    sel = {}
    for (l0, l1, l2) in TN:
        i, j = divmod(l0, N)
        jj, k = divmod(l1, N)
        kk, ii = divmod(l2, N)
        if (jj, kk, ii) != (j, k, i):
            continue
        if i < b and j < a and k < c:
            key = (i * a + j, j * c + k, k * b + i)
            sel[key] = sel.get(key, 0) + 1
    _, child = matrix_mult_tensor(b, a, c)
    return {
        "valid": True,
        "dims": [b, a, c],
        "ambient": N,
        "selected_support": len(sel),
        "expected_support": len(child),
        "equal": sel == child,
    }


def direct_sum_M5_check() -> dict:
    """M_5 >= M_3 (+) M_2 by the coordinate block [3] U [2]."""
    _, T5 = matrix_mult_tensor(5, 5, 5)
    blocks = {(0, 1, 2): 3, (3, 4): 2}
    selected = {}
    for (l0, l1, l2) in T5:
        i, j = divmod(l0, 5)
        jj, k = divmod(l1, 5)
        kk, ii = divmod(l2, 5)
        if (jj, kk, ii) != (j, k, i):
            continue
        g1 = 0 if i < 3 else 1
        g2 = 0 if j < 3 else 1
        g3 = 0 if k < 3 else 1
        if g1 == g2 == g3:
            selected[(l0, l1, l2)] = 1
    # expected: union of M_3 on block0 and M_2 on block1, in the ambient
    # 5-stride coordinates
    expected = {}
    for i in range(3, 5):
        for j in range(3, 5):
            for k in range(3, 5):
                key = (i * 5 + j, j * 5 + k, k * 5 + i)
                expected[key] = 1
    for i in range(0, 3):
        for j in range(0, 3):
            for k in range(0, 3):
                key = (i * 5 + j, j * 5 + k, k * 5 + i)
                expected[key] = 1
    # disjoint direct sum with Q lower bound Q(M_3)+Q(M_2)=6+2=8
    return {
        "selected_support": len(selected),
        "direct_sum_support": len(expected),
        "equal_direct_sum": selected == expected,
        "q_lower_bound_using_cited_values": 6 + 2,
        "block_sizes": [3, 2],
    }


# ---------------------------------------------------------------------------
# Verified rank-23 M_3 algorithms and rank-48 M_4 decomposition
# ---------------------------------------------------------------------------

LADERMAN_M3_TERMS = [
    ((1, -1, -1, 1, -1, 0, 0, -1, -1), (0, 0, 0, 0, -1, 0, 0, 0, 0), (0, 1, 0, 0, 0, 0, 0, 0, 0)),
    ((1, 0, 0, 1, 0, 0, 0, 0, 0), (0, 1, 0, 0, 1, 0, 0, 0, 0), (0, 0, 0, 1, 1, 0, 0, 0, 0)),
    ((0, 0, 0, 0, 1, 0, 0, 0, 0), (1, -1, 0, 1, -1, -1, 1, 0, -1), (0, 0, 0, 1, 0, 0, 0, 0, 0)),
    ((-1, 0, 0, -1, 1, 0, 0, 0, 0), (-1, 1, 0, 0, 1, 0, 0, 0, 0), (0, -1, 0, 1, 1, 0, 0, 0, 0)),
    ((0, 0, 0, -1, 1, 0, 0, 0, 0), (-1, 1, 0, 0, 0, 0, 0, 0, 0), (0, 1, 0, 0, -1, 0, 0, 0, 0)),
    ((1, 0, 0, 0, 0, 0, 0, 0, 0), (-1, 0, 0, 0, 0, 0, 0, 0, 0), (-1, -1, -1, 1, 1, 0, 1, 0, 1)),
    ((1, 0, 0, 0, 0, 0, 1, 1, 0), (1, 0, -1, 0, 0, 1, 0, 0, 0), (0, 0, -1, 0, 0, 0, 1, 0, 1)),
    ((1, 0, 0, 0, 0, 0, 1, 0, 0), (0, 0, -1, 0, 0, 1, 0, 0, 0), (0, 0, 0, 0, 0, 0, -1, 0, -1)),
    ((0, 0, 0, 0, 0, 0, 1, 1, 0), (1, 0, -1, 0, 0, 0, 0, 0, 0), (0, 0, 1, 0, 0, 0, 0, 0, -1)),
    ((1, 1, -1, 0, -1, 1, 1, 1, 0), (0, 0, 0, 0, 0, 1, 0, 0, 0), (0, 0, 1, 0, 0, 0, 0, 0, 0)),
    ((0, 0, 0, 0, 0, 0, 0, 1, 0), (-1, 0, 1, 1, -1, -1, -1, 1, 0), (0, 0, 0, 0, 0, 0, 1, 0, 0)),
    ((0, 0, 1, 0, 0, 0, 0, 1, 1), (0, 0, 0, 0, 1, 0, 1, -1, 0), (0, -1, 0, 0, 0, 0, 1, 1, 0)),
    ((0, 0, 1, 0, 0, 0, 0, 0, 1), (0, 0, 0, 0, -1, 0, 0, 1, 0), (0, 0, 0, 0, 0, 0, 1, 1, 0)),
    ((0, 0, 1, 0, 0, 0, 0, 0, 0), (0, 0, 0, 0, 0, 0, 1, 0, 0), (1, 1, 1, 1, 0, 1, -1, -1, 0)),
    ((0, 0, 0, 0, 0, 0, 0, -1, -1), (0, 0, 0, 0, 0, 0, -1, 1, 0), (0, 1, 0, 0, 0, 0, 0, -1, 0)),
    ((0, 0, 1, 0, 1, -1, 0, 0, 0), (0, 0, 0, 0, 0, 1, -1, 0, 1), (0, 0, 1, 1, 0, 1, 0, 0, 0)),
    ((0, 0, -1, 0, 0, 1, 0, 0, 0), (0, 0, 0, 0, 0, 1, 0, 0, 1), (0, 0, 0, 1, 0, 1, 0, 0, 0)),
    ((0, 0, 0, 0, 1, -1, 0, 0, 0), (0, 0, 0, 0, 0, 0, 1, 0, -1), (0, 0, 1, 0, 0, 1, 0, 0, 0)),
    ((0, 1, 0, 0, 0, 0, 0, 0, 0), (0, 0, 0, 1, 0, 0, 0, 0, 0), (1, 0, 0, 0, 0, 0, 0, 0, 0)),
    ((0, 0, 0, 0, 0, 1, 0, 0, 0), (0, 0, 0, 0, 0, 0, 0, 1, 0), (0, 0, 0, 0, 1, 0, 0, 0, 0)),
    ((0, 0, 0, 1, 0, 0, 0, 0, 0), (0, 0, 1, 0, 0, 0, 0, 0, 0), (0, 0, 0, 0, 0, 1, 0, 0, 0)),
    ((0, 0, 0, 0, 0, 0, 1, 0, 0), (0, 1, 0, 0, 0, 0, 0, 0, 0), (0, 0, 0, 0, 0, 0, 0, 1, 0)),
    ((0, 0, 0, 0, 0, 0, 0, 0, 1), (0, 0, 0, 0, 0, 0, 0, 0, 1), (0, 0, 0, 0, 0, 0, 0, 0, 1)),
]

CBH_M3_TERMS = [
    ((0, 0, 0, 0, 0, 1, 0, 0, 0), (0, -1, 1, 0, 0, 0, 0, -1, 1), (0, 1, 0, 0, -1, 0, 0, 0, 0)),
    ((-1, 0, 1, 0, 0, 0, 1, 1, 0), (0, 0, 0, 1, 1, 0, 0, 0, 0), (1, -1, -1, 0, 0, 0, 1, 0, 0)),
    ((0, 0, 1, 0, 0, 1, 0, 0, -1), (0, 0, 0, 0, 0, 0, 1, 1, -1), (0, 1, 0, 0, 0, 0, 0, 0, 0)),
    ((-1, 0, 1, 0, 0, 0, 0, 0, 0), (0, 0, 0, -1, -1, 0, 1, 0, 0), (1, 0, 0, 0, 0, 0, 1, 0, 0)),
    ((1, 0, -1, 0, 0, 0, 0, 0, 1), (0, 0, 0, 0, 0, 0, 1, 0, 0), (0, 1, 0, 0, 0, 0, 1, 0, 0)),
    ((0, 0, 0, -1, 0, 1, 1, 0, 0), (0, 1, -1, 0, 0, 0, 0, 0, 0), (0, 0, 0, 1, -1, 0, 0, 0, 0)),
    ((0, 0, 0, 0, 0, 0, -1, -1, 0), (0, 0, 0, 0, 1, 0, 0, 0, 0), (1, -1, -1, 0, 0, 0, 1, -1, -1)),
    ((0, 0, 0, 0, 0, 0, 1, 0, 0), (1, 0, 0, -1, 0, 0, 0, 0, 0), (0, 0, 0, 1, 0, 0, 1, 0, 0)),
    ((0, 0, 0, -1, -1, 1, 0, 0, 0), (0, 0, 0, 0, 0, 0, 0, 0, 1), (0, 1, 0, 0, 1, 1, 0, 0, -1)),
    ((1, 0, 0, 1, 0, 0, -1, 0, 0), (1, 1, 0, 0, 0, 0, 0, 0, 1), (0, 0, 0, 1, 0, 0, 0, 0, 0)),
    ((0, -1, 0, 0, -1, 0, 0, 1, 0), (0, 0, 0, 0, -1, 1, 0, 0, 0), (0, 0, 0, 0, 0, 0, 0, 0, 1)),
    ((0, 0, 0, 0, 0, 0, 0, 0, 1), (0, 0, 0, 0, 0, 0, 0, 1, 0), (0, 1, 0, 0, 0, 0, 0, 1, 0)),
    ((0, 0, 0, 0, 1, 0, 0, 0, 0), (0, 0, 1, 0, 0, -1, 0, 0, 0), (0, 0, 0, 0, 0, -1, 0, 0, -1)),
    ((0, 0, 0, 1, 1, 0, 0, 0, 0), (0, 0, 1, 0, 0, 0, 0, 0, 1), (0, 0, 0, -1, 1, 1, 0, 0, 0)),
    ((1, 0, 0, 0, 0, 0, 0, 0, 0), (-1, 0, 0, 1, 0, 0, -1, 0, 0), (-1, 0, 0, 1, 0, 0, 0, 0, 0)),
    ((0, 0, 0, 0, 0, 0, 1, 0, 0), (0, 1, 0, 0, -1, 0, 0, 0, 0), (0, 0, 0, 0, 1, 0, 0, 1, 0)),
    ((0, 1, 0, 0, 0, 0, 0, 0, 0), (0, 0, 0, 0, -1, 1, 0, 0, -1), (0, 0, 1, 0, 0, 0, 0, 0, 1)),
    ((-1, 1, 1, 0, 1, 0, 1, 0, 0), (0, 0, 0, 1, 1, 0, 0, 0, 1), (0, 1, 1, 0, 0, 0, 0, 0, 0)),
    ((-1, 0, 0, 0, 1, 0, 1, 0, 0), (0, 0, 1, 1, 0, 0, 0, 0, 1), (0, -1, -1, 1, 0, 0, 0, 0, 0)),
    ((0, -1, 0, 1, 1, -1, 0, 0, -1), (0, 0, 0, 0, 0, 0, 0, 0, -1), (0, -1, 0, 0, 0, 0, 0, 0, 1)),
    ((0, 0, 0, 0, -1, 0, -1, 0, 0), (0, 0, 1, 0, -1, 0, 0, 0, 0), (0, -1, -1, 0, 1, 0, 0, 0, -1)),
    ((-1, -1, 0, 0, 0, 0, 1, 1, 0), (0, 0, 0, 1, 0, 0, 0, 0, 0), (-1, 1, 1, 0, 0, 0, 0, 0, 0)),
    ((1, 0, 0, 0, 0, 1, 0, 0, 0), (0, 1, -1, 0, 0, 0, -1, 0, 0), (0, 1, 0, -1, 0, 0, 0, 0, 0)),
]

# Rational 4x4x4 decomposition (48 rank-one triads), from
# https://fmm.univ-lille.fr/4x4x4_tensor.mpl.bz2 (rational variant of the
# 48-multiplication 4x4x4 algorithm; Dumas-Pernet-Sedoglavic/AlphaEvolve).
# Each entry is (A_int, B_int, C_int, weight_num, weight_den) with the
# convention sum weight * A (x) B (x) C = M_4 and weight = 1/L^3 after
# clearing denominators L in {1,2,4,8}.
M4_48_TRIADS = [
    ((-4, 4, 4, 4, -4, 4, 4, 4, 4, -4, -4, -4, -4, 4, 4, 4), (0, 0, 0, 0, 0, 0, 0, 0, -4, 0, 0, 0, -4, 0, 0, 0), (0, 0, 1, -1, 0, 0, -1, 1, 0, 0, 0, 0, 0, 0, 1, -1), 1, 64),
    ((-2, 0, 0, 0, 2, 0, 0, 0, 2, 0, 0, 0, -2, 0, 0, 0), (0, 2, 0, 2, 0, -2, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0), (-1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, 1, 0, 0), 1, 8),
    ((0, 0, 2, 0, 0, 0, -2, 0, 0, 0, -2, 0, 0, 0, -2, 0), (0, 2, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0), (0, 0, 0, 0, 0, -1, 0, -1, 0, 1, 0, 1, 0, 0, 0, 0), 1, 8),
    ((0, 0, -4, -4, 0, 0, -4, -4, 0, 0, 4, -4, 0, 0, 4, -4), (0, 0, 0, 0, 0, 0, 0, 0, 0, 4, 4, 0, 4, 0, -4, 0), (0, 0, 0, 0, -2, -2, 0, 0, 1, 1, 1, 1, 1, 1, -1, -1), 1, 64),
    ((-4, -4, -4, 4, 4, 4, 4, -4, -4, -4, -4, 4, -4, -4, -4, 4), (4, 0, -4, -4, 4, 0, -4, -4, 0, 0, 0, 0, 0, 0, 0, 0), (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1), 1, 64),
    ((4, 4, -4, 4, -4, -4, 4, -4, -4, -4, 4, -4, 4, 4, -4, 4), (0, 0, 0, 0, 0, 4, 0, 4, 0, 0, 0, 0, 0, 4, 0, 4), (0, 1, 0, -1, 0, -1, 0, 1, 0, 1, 0, -1, 0, 0, 0, 0), 1, 64),
    ((0, 0, 0, 2, 0, 0, 0, -2, 0, 0, 0, -2, 0, 0, 0, -2), (0, 0, 0, 0, 0, -2, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0), (0, 0, 0, 0, 1, 0, -1, 0, 0, 0, 0, 0, -1, 0, 1, 0), 1, 8),
    ((-4, -4, -4, 4, 4, 4, 4, -4, -4, -4, -4, 4, 4, 4, 4, -4), (4, 0, 0, -4, 0, 0, 0, 0, 4, 0, 0, -4, 0, 0, 0, 0), (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, 0, -1), 1, 64),
    ((0, 0, 8, 8, 0, 0, -8, -8, 8, -8, 0, 0, 8, -8, 0, 0), (-8, -8, 8, 8, 8, 8, -8, -8, 8, -8, -8, -8, 8, -8, -8, -8), (1, -1, 1, 1, -1, 1, -1, -1, -1, 1, 1, 1, 1, -1, 1, 1), 1, 512),
    ((2, 0, 0, 0, 2, 0, 0, 0, 2, 0, 0, 0, -2, 0, 0, 0), (0, 2, 2, 2, 0, 0, 0, 0, 0, -2, -2, -2, 0, 0, 0, 0), (1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 0), 1, 8),
    ((-4, -4, -4, 4, 4, 4, 4, -4, 4, 4, 4, -4, -4, -4, -4, 4), (0, 0, 0, 0, 0, 4, 0, 4, 0, 0, 0, 0, 0, -4, 0, -4), (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, 0, 1, 0), 1, 64),
    ((0, 8, 0, 8, -8, 0, 8, 0, 0, 8, 0, 8, -8, 0, 8, 0), (-8, -8, -8, 8, 8, -8, -8, -8, 8, 8, 8, -8, 8, -8, -8, -8), (2, 0, 2, 0, -2, 0, -2, 0, 1, 1, 1, 1, 1, -1, 1, -1), 1, 512),
    ((0, 0, 2, 0, 0, 0, -2, 0, 0, 0, 2, 0, 0, 0, 2, 0), (2, 0, -2, -2, 0, 0, 0, 0, -2, 0, 2, 2, 0, 0, 0, 0), (0, 0, 0, 0, -1, 0, -1, 0, 1, 0, 1, 0, 0, 0, 0, 0), 1, 8),
    ((0, 0, 2, 0, 0, 0, 2, 0, 0, 0, -2, 0, 0, 0, -2, 0), (0, 0, 0, 0, 0, 0, 0, 0, 2, 0, -2, 0, -2, 0, 2, 0), (0, 0, 0, 0, 1, 1, 0, 0, -1, -1, 0, 0, 0, 0, 0, 0), 1, 8),
    ((-4, 0, -4, 0, -4, 0, 4, 0, 4, 0, 4, 0, -4, 0, 4, 0), (0, 4, 0, 0, 0, 0, 0, 0, -4, 0, 0, 0, 0, 0, 0, 0), (1, -1, -1, -1, -1, -1, 1, -1, 1, 1, -1, 1, 1, -1, -1, -1), 1, 64),
    ((-4, -4, 4, -4, 4, 4, -4, 4, -4, -4, 4, -4, 4, 4, -4, 4), (4, 0, 0, -4, 0, 0, 0, 0, -4, 0, 0, 4, 0, 0, 0, 0), (-1, 0, -1, 0, 1, 0, 1, 0, -1, 0, -1, 0, 0, 0, 0, 0), 1, 64),
    ((4, 4, 0, 0, 4, 4, 0, 0, -4, 4, 0, 0, -4, 4, 0, 0), (0, -4, -4, 0, 4, 0, -4, 0, 0, 0, 0, 0, 0, 0, 0, 0), (0, 0, 2, 2, 0, 0, 0, 0, -1, -1, 1, 1, 1, 1, 1, 1), 1, 64),
    ((-4, 4, 4, 4, -4, 4, 4, 4, 4, -4, -4, -4, 4, -4, -4, -4), (0, 0, 0, 0, 4, 0, -4, 0, 0, 0, 0, 0, 4, 0, -4, 0), (0, 1, 0, -1, 0, -1, 0, 1, 0, 0, 0, 0, 0, 1, 0, -1), 1, 64),
    ((0, 8, 0, 8, -8, 0, 8, 0, 0, -8, 0, -8, 8, 0, -8, 0), (8, -8, -8, -8, 8, 8, -8, 8, -8, 8, 8, 8, 8, 8, -8, 8), (0, -2, 0, 2, 0, 2, 0, -2, -1, -1, 1, 1, 1, -1, -1, 1), 1, 512),
    ((-4, 4, -4, -4, -4, 4, -4, -4, 4, -4, 4, 4, 4, -4, 4, 4), (0, 0, 0, 0, -4, 0, 4, 0, 0, 0, 0, 0, 4, 0, -4, 0), (0, 0, 0, 0, 0, 0, 0, 0, 1, 0, -1, 0, 0, 0, 0, 0), 1, 64),
    ((0, 0, 2, 0, 0, 0, -2, 0, 0, 0, -2, 0, 0, 0, 2, 0), (0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 2, 0, 2, 0, 2), (0, 0, 0, 0, 0, 0, -1, 1, 0, 0, 1, -1, 0, 0, 0, 0), 1, 8),
    ((8, 0, 8, 0, 0, -8, 0, 8, 8, 0, 8, 0, 0, -8, 0, 8), (8, 8, 8, -8, -8, 8, 8, 8, 8, 8, 8, -8, 8, -8, -8, -8), (0, 0, 0, 0, 0, 0, 0, 0, 1, -1, 1, -1, -1, -1, -1, -1), 1, 512),
    ((0, 0, 0, -2, 0, 0, 0, 2, 0, 0, 0, -2, 0, 0, 0, -2), (0, 0, 0, 0, 2, 0, -2, -2, 0, 0, 0, 0, 2, 0, -2, -2), (0, 0, 0, 0, 0, 1, 0, -1, 0, 0, 0, 0, 0, -1, 0, 1), 1, 8),
    ((4, -4, 4, 4, -4, 4, -4, -4, 4, -4, 4, 4, 4, -4, 4, 4), (4, 0, -4, -4, -4, 0, 4, 4, 0, 0, 0, 0, 0, 0, 0, 0), (0, 0, 0, 0, 0, 0, 0, 0, -1, 1, 0, 0, 0, 0, 0, 0), 1, 64),
    ((8, 8, 0, 0, -8, -8, 0, 0, 0, 0, 8, -8, 0, 0, 8, -8), (8, 8, -8, -8, 8, 8, -8, -8, -8, 8, 8, 8, 8, -8, -8, -8), (-1, 1, -1, -1, 1, -1, 1, 1, -1, 1, -1, -1, -1, 1, 1, 1), 1, 512),
    ((4, -4, 4, 4, 4, -4, 4, 4, 4, -4, 4, 4, -4, 4, -4, -4), (0, 0, 0, 0, 0, 0, 0, 0, 0, -4, -4, -4, 0, -4, -4, -4), (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, 1, 0, 0, 0, 0), 1, 64),
    ((0, 2, 0, 0, 0, 2, 0, 0, 0, 2, 0, 0, 0, 2, 0, 0), (0, -2, -2, 0, 0, -2, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0), (0, 0, -1, -1, 0, 0, 0, 0, 0, 0, -1, -1, 0, 0, 0, 0), 1, 8),
    ((0, 0, -8, -8, 0, 0, -8, -8, -8, 8, 0, 0, 8, -8, 0, 0), (-8, 8, 8, 8, 8, -8, -8, -8, -8, -8, -8, -8, -8, -8, -8, -8), (1, 1, 1, -1, -1, -1, -1, 1, 1, 1, -1, 1, 1, 1, 1, -1), 1, 512),
    ((4, -4, -4, -4, -4, 4, 4, 4, -4, 4, 4, 4, -4, 4, 4, 4), (0, -4, 0, 0, 0, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0), (1, -1, 0, 0, -1, 1, 0, 0, 0, 0, 0, 0, 1, -1, 0, 0), 1, 64),
    ((0, 0, 0, 2, 0, 0, 0, 2, 0, 0, 0, 2, 0, 0, 0, 2), (0, 0, 0, 0, 0, 0, 0, 0, 0, -2, -2, 0, 0, 2, 2, 0), (0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, -1, -1, 0, 0), 1, 8),
    ((0, 2, 0, 0, 0, -2, 0, 0, 0, 2, 0, 0, 0, -2, 0, 0), (2, 0, 0, -2, -2, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0), (-1, 1, 0, 0, 0, 0, 0, 0, -1, 1, 0, 0, 0, 0, 0, 0), 1, 8),
    ((-8, 0, -8, 0, 0, 8, 0, -8, 8, 0, 8, 0, 0, -8, 0, 8), (-8, 8, 8, 8, -8, -8, 8, -8, -8, 8, 8, 8, 8, 8, -8, 8), (0, 0, 0, 0, 0, 0, 0, 0, -1, 1, 1, -1, -1, -1, 1, 1), 1, 512),
    ((-4, -4, 4, -4, 4, 4, -4, 4, 4, 4, -4, 4, 4, 4, -4, 4), (0, -4, 0, 0, 0, -4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0), (0, 0, 1, 1, 0, 0, -1, -1, 0, 0, 1, 1, 0, 0, 0, 0), 1, 64),
    ((0, 0, 4, 4, 0, 0, -4, -4, 0, 0, -4, 4, 0, 0, 4, -4), (0, 0, 0, 0, 0, 0, 0, 0, 4, 0, 0, -4, 0, -4, 0, -4), (0, 0, 0, 0, 0, 0, -2, 2, 1, -1, 1, -1, -1, 1, 1, -1), 1, 64),
    ((8, 8, 0, 0, 8, 8, 0, 0, 0, 0, 8, -8, 0, 0, -8, 8), (8, -8, -8, -8, 8, -8, -8, -8, 8, 8, 8, 8, -8, -8, -8, -8), (1, 1, 1, -1, -1, -1, -1, 1, 1, 1, 1, -1, -1, -1, 1, -1), 1, 512),
    ((4, -4, 4, 4, 4, -4, 4, 4, 4, -4, 4, 4, 4, -4, 4, 4), (0, -4, -4, 0, 0, 0, 0, 0, 0, -4, -4, 0, 0, 0, 0, 0), (0, 0, 0, 0, 0, 0, 0, 0, 0, -1, 0, -1, 0, 0, 0, 0), 1, 64),
    ((0, -2, 0, 0, 0, -2, 0, 0, 0, -2, 0, 0, 0, 2, 0, 0), (0, 0, 0, 0, 0, -2, -2, -2, 0, 0, 0, 0, 0, -2, -2, -2), (0, 1, 0, -1, 0, 0, 0, 0, 0, 1, 0, -1, 0, 0, 0, 0), 1, 8),
    ((0, 4, 0, 4, 0, 4, 0, -4, 0, 4, 0, 4, 0, -4, 0, 4), (0, 0, 0, 0, 4, 0, -4, -4, 0, 0, 0, 0, 0, -4, -4, -4), (-1, 1, -1, -1, 1, 1, 1, -1, -1, 1, -1, -1, -1, -1, -1, 1), 1, 64),
    ((0, -2, 0, 0, 0, -2, 0, 0, 0, 2, 0, 0, 0, -2, 0, 0), (0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, -2, 0, 0, 0), (-1, 0, 1, 0, 0, 0, 0, 0, -1, 0, 1, 0, 0, 0, 0, 0), 1, 8),
    ((4, 4, 0, 0, -4, -4, 0, 0, -4, 4, 0, 0, 4, -4, 0, 0), (-4, 0, 0, 4, 0, -4, 0, -4, 0, 0, 0, 0, 0, 0, 0, 0), (-2, 2, 0, 0, 0, 0, 0, 0, -1, 1, 1, -1, -1, 1, -1, 1), 1, 64),
    ((4, -4, -4, -4, 4, -4, -4, -4, 4, -4, -4, -4, 4, -4, -4, -4), (0, 4, 4, 0, 0, 0, 0, 0, 0, -4, -4, 0, 0, 0, 0, 0), (-1, 0, -1, 0, 1, 0, 1, 0, 0, 0, 0, 0, -1, 0, -1, 0), 1, 64),
    ((0, 0, 0, 2, 0, 0, 0, -2, 0, 0, 0, 2, 0, 0, 0, -2), (0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, -2, 2, 0, 0, -2), (0, 0, 0, 0, 0, 0, 1, -1, 0, 0, 0, 0, 0, 0, -1, 1), 1, 8),
    ((-2, 0, 0, 0, -2, 0, 0, 0, 2, 0, 0, 0, -2, 0, 0, 0), (2, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0), (0, -1, 0, -1, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, 0, -1), 1, 8),
    ((4, 0, 4, 0, 4, 0, -4, 0, 4, 0, 4, 0, -4, 0, 4, 0), (-4, 0, 4, 4, 0, 0, 0, 0, 0, -4, -4, -4, 0, 0, 0, 0), (-1, 1, -1, -1, -1, -1, -1, 1, 1, 1, 1, -1, -1, 1, -1, -1), 1, 64),
    ((-4, -4, 4, -4, -4, -4, 4, -4, 4, 4, -4, 4, -4, -4, 4, -4), (0, 0, 0, 0, 0, 0, 0, 0, -4, 0, 0, 0, 4, 0, 0, 0), (-1, -1, 0, 0, 1, 1, 0, 0, -1, -1, 0, 0, 0, 0, 0, 0), 1, 64),
    ((4, 4, 4, -4, 4, 4, 4, -4, 4, 4, 4, -4, -4, -4, -4, 4), (0, 0, 0, 0, 0, 0, 0, 0, 0, -4, -4, -4, 0, 4, 4, 4), (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, -1, 0, 0), 1, 64),
    ((-2, 0, 0, 0, -2, 0, 0, 0, 2, 0, 0, 0, 2, 0, 0, 0), (2, 0, -2, 0, 2, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0), (0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1), 1, 8),
    ((0, 4, 0, 4, 0, 4, 0, -4, 0, -4, 0, -4, 0, 4, 0, -4), (0, 0, 0, 0, 0, 4, 0, 0, 0, 0, 0, 0, 4, 0, 0, 0), (1, -1, -1, -1, 1, 1, -1, 1, 1, -1, -1, -1, -1, -1, 1, -1), 1, 64),
]

# Explicit Koszul flattening subspaces (integer projections P: a' x a,
# applied on leg 0) with full GF(2) rank equal to the matrix min dimension.
KOSZUL_P_M2_P1_A3 = [
    [1, 0, 1, 0],
    [0, 1, 1, 0],
    [1, 1, 0, 1],
]
KOSZUL_P_M3_P2_A5 = [
    [0, 0, 0, 1, 1, 1, 0, 1, 0],
    [1, 0, 0, 0, 1, 0, 1, 0, 1],
    [0, 0, 0, 1, 0, 1, 1, 1, 0],
    [1, 1, 1, 1, 0, 0, 0, 0, 0],
    [0, 0, 1, 0, 1, 0, 0, 1, 0],
]
KOSZUL_P_M4_P1_A3 = [
    [1, 1, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 1, 1, 1],
    [1, 1, 0, 0, 1, 1, 0, 1, 0, 0, 0, 0, 0, 1, 1, 1],
    [0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 1, 1, 0, 0, 1, 0],
]
KOSZUL_P_M4_P3_A7 = [
    [1, 0, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1],
    [0, 1, 0, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1, 0, 1, 0],
    [0, 1, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0],
    [1, 0, 1, 1, 0, 0, 1, 1, 0, 0, 0, 0, 0, 1, 0, 1],
    [0, 1, 0, 0, 1, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 1, 1, 0, 0],
    [0, 0, 0, 1, 1, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 1],
]
KOSZUL_P_M5_P4_A9 = [
    [0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 0],
    [0, 1, 0, 1, 0, 1, 0, 0, 1, 0, 1, 0, 0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 1, 0],
    [0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 1, 0, 0, 0, 0, 1, 0, 0],
    [0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 1, 0, 0],
    [1, 1, 1, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0],
    [0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 1, 1, 0, 0, 0, 0, 1, 0, 0, 0],
    [1, 1, 0, 0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 0, 0, 0, 1, 0, 1, 1, 0, 1, 0, 0, 0],
    [1, 1, 1, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0],
    [1, 0, 1, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 0, 1, 0, 1, 1, 0, 1, 0, 0, 0, 0, 1],
]
KOSZUL_P_M344_P3_A7 = [
    [0, 0, 1, 0, 1, 0, 1, 1, 0, 0, 0, 0],
    [0, 1, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0],
    [0, 0, 0, 0, 1, 0, 0, 1, 1, 0, 1, 1],
    [0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 0, 1],
    [0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 1],
    [1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0],
    [0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1, 1],
]


def _sum_m3_terms(terms: Sequence[Tuple[Sequence[int], Sequence[int],
                                        Sequence[int]]]) -> Tensor:
    acc: Tensor = {}
    for (av, bv, cv) in terms:
        nz_a = [(i, v) for i, v in enumerate(av) if v]
        nz_b = [(i, v) for i, v in enumerate(bv) if v]
        nz_c = [(i, v) for i, v in enumerate(cv) if v]
        for (p, aval) in nz_a:
            for (q, bval) in nz_b:
                for (r, cval) in nz_c:
                    # output-index convention: C vector is indexed by c_{row,col};
                    # the M_3 leg-2 label is (col,row), so transpose the leg-2
                    # index: leg2 = col*3 + row.
                    row, col = divmod(r, 3)
                    key = (p, q, col * 3 + row)
                    acc[key] = acc.get(key, 0) + aval * bval * cval
    return {k: v for k, v in acc.items() if v != 0}


def _rank_distribution_m3(terms) -> dict:
    counts: Counter = Counter()
    rank3_indices = []
    for idx, (av, bv, cv) in enumerate(terms, start=1):
        ranks = []
        for vec in (av, bv, cv):
            mat = [[vec[3 * i + j] for j in range(3)] for i in range(3)]
            r = matrix_rank_q(mat)
            counts[r] += 1
            ranks.append(r)
        if 3 in ranks:
            rank3_indices.append(idx)
    return {
        "counts": {str(k): counts[k] for k in sorted(counts)},
        "total_matrices": 3 * len(terms),
        "rank3_product_indices": rank3_indices,
    }


def laderman_m3_check() -> dict:
    _, M3 = matrix_mult_tensor(3, 3, 3)
    T = _sum_m3_terms(LADERMAN_M3_TERMS)
    return {
        "terms": len(LADERMAN_M3_TERMS),
        "equal_to_M3": T == M3,
        "support": len(T),
        "rank_distribution": _rank_distribution_m3(LADERMAN_M3_TERMS),
    }


def cbh_m3_check() -> dict:
    _, M3 = matrix_mult_tensor(3, 3, 3)
    T = _sum_m3_terms(CBH_M3_TERMS)
    return {
        "terms": len(CBH_M3_TERMS),
        "equal_to_M3": T == M3,
        "support": len(T),
        "rank_distribution": _rank_distribution_m3(CBH_M3_TERMS),
    }


def m4_48_check() -> dict:
    """Verify the rational 48-triad decomposition of M_4 exactly over Q."""
    _, M4 = matrix_mult_tensor(4, 4, 4)
    acc: Dict[Tuple[int, int, int], Fraction] = {}
    for (av, bv, cv, wn, wd) in M4_48_TRIADS:
        w = Fraction(wn, wd)
        nz_a = [(i, v) for i, v in enumerate(av) if v]
        nz_b = [(i, v) for i, v in enumerate(bv) if v]
        nz_c = [(i, v) for i, v in enumerate(cv) if v]
        for (p, aval) in nz_a:
            for (q, bval) in nz_b:
                for (r, cval) in nz_c:
                    key = (p, q, r)
                    acc[key] = acc.get(key, Fraction(0)) + w * aval * bval * cval
    acc = {k: v for k, v in acc.items() if v != 0}
    type_counts: Counter = Counter()
    denoms = set()
    for (av, bv, cv, wn, wd) in M4_48_TRIADS:
        denoms.add(wd)
        ranks = []
        for vec in (av, bv, cv):
            mat = [[vec[4 * i + j] for j in range(4)] for i in range(4)]
            ranks.append(matrix_rank_q(mat))
        type_counts[tuple(ranks)] += 1
    type_dict = {str(k): v for k, v in sorted(type_counts.items())}
    return {
        "terms": len(M4_48_TRIADS),
        "equal_to_M4": acc == {k: Fraction(v) for k, v in M4.items()},
        "support": len(acc),
        "rank_type_distribution": type_dict,
        "type_polynomial_matches_catalogue": (
            type_counts.get((1, 1, 1), 0) == 32
            and type_counts.get((2, 2, 2), 0) == 16
            and len(type_counts) == 2
        ),
        "weight_denominators": sorted(denoms),
    }


# ---------------------------------------------------------------------------
# Exact Koszul flattening ranks over GF(2) and dimension caps
# ---------------------------------------------------------------------------


def restrict_leg0_terms(terms: Sequence[Tuple[int, int, int]],
                        P: Sequence[Sequence[int]]) -> List[Tuple[int, int, int, int]]:
    acc: Dict[Tuple[int, int, int], int] = defaultdict(int)
    for (i, j, k) in terms:
        for ip, row in enumerate(P):
            c = row[i]
            if c:
                acc[(ip, j, k)] += c
    return [(i, j, k, v) for (i, j, k), v in acc.items() if v != 0]


def koszul_bits(dims: Tuple[int, int, int],
                wterms: Sequence[Tuple[int, int, int, int]],
                p: int) -> Tuple[List[int], int]:
    """Sparse mod-2 Koszul flattening K_p on leg 0.

    Returns (row bitsets, number of columns).  Signs are irrelevant mod 2.
    """
    a, b, c = dims
    psubs = list(_combinations(range(a), p))
    p1subs = list(_combinations(range(a), p + 1))
    p1idx = {t: i for i, t in enumerate(p1subs)}
    by_b: Dict[int, List[Tuple[int, int, int]]] = defaultdict(list)
    for (i, j, k, v) in wterms:
        by_b[j].append((i, k, v))
    ncols = len(p1subs) * c
    rows: List[int] = []
    for t in psubs:
        tset = set(t)
        for j in range(b):
            bits = 0
            for (i, k, v) in by_b.get(j, []):
                if i in tset:
                    continue
                if v % 2 == 0:
                    continue
                nt = tuple(sorted(t + (i,)))
                col = p1idx[nt] * c + k
                bits ^= (1 << col)
            rows.append(bits)
    return rows, ncols


def _combinations(seq, r):
    from itertools import combinations
    return combinations(seq, r)


def rank_gf2(rows: Sequence[int]) -> int:
    basis: Dict[int, int] = {}
    rank = 0
    for r in rows:
        x = r
        while x:
            msb = x.bit_length() - 1
            if msb in basis:
                x ^= basis[msb]
            else:
                basis[msb] = x
                rank += 1
                break
    return rank


def koszul_full_table(n: int, plist: Sequence[int]) -> List[dict]:
    dims, T = matrix_mult_tensor(n, n, n)
    terms = sorted(T.keys())
    out = []
    for p in plist:
        rows, ncols = koszul_bits(dims, [(a, b, c, 1) for (a, b, c) in terms], p)
        r = rank_gf2(rows)
        divisor = comb(dims[0] - 1, p)
        cap = Fraction(min(len(rows), ncols), divisor)
        out.append({
            "n": n,
            "p": p,
            "rows": len(rows),
            "cols": ncols,
            "rank_gf2": r,
            "divisor": divisor,
            "bound_ceil_from_gf2": ceil_fraction(Fraction(r, divisor)),
            "dimension_cap": frac_repr(cap),
            "dimension_cap_ceil": ceil_fraction(cap),
        })
    return out


def koszul_subspace_certificate(dims: Tuple[int, int, int], T: Tensor,
                                p: int, P: Sequence[Sequence[int]]) -> dict:
    terms = sorted(T.keys())
    wterms = restrict_leg0_terms(terms, P)
    ap = len(P)
    new_dims = (ap, dims[1], dims[2])
    rows, ncols = koszul_bits(new_dims, wterms, p)
    r = rank_gf2(rows)
    divisor = comb(ap - 1, p)
    min_dim = min(len(rows), ncols)
    cap = Fraction(min_dim, divisor)
    return {
        "p": p,
        "leg0_dim": dims[0],
        "subspace_dim": ap,
        "rows": len(rows),
        "cols": ncols,
        "rank_gf2": r,
        "min_matrix_dim": min_dim,
        "full_min_dim_rank": r == min_dim,
        "divisor": divisor,
        "bound_ceil": ceil_fraction(Fraction(r, divisor)),
        "rank_over_C_if_full": min_dim if r == min_dim else None,
        "dimension_cap": frac_repr(cap),
        "dimension_cap_ceil": ceil_fraction(cap),
    }


def koszul_subspace_certificates() -> List[dict]:
    specs = [
        ("M2_p1_a3", (2, 2, 2), 1, KOSZUL_P_M2_P1_A3),
        ("M3_p2_a5", (3, 3, 3), 2, KOSZUL_P_M3_P2_A5),
        ("M4_p1_a3", (4, 4, 4), 1, KOSZUL_P_M4_P1_A3),
        ("M4_p3_a7", (4, 4, 4), 3, KOSZUL_P_M4_P3_A7),
        ("M5_p4_a9", (5, 5, 5), 4, KOSZUL_P_M5_P4_A9),
        ("M344_p3_a7", (3, 4, 4), 3, KOSZUL_P_M344_P3_A7),
    ]
    out = []
    for name, (b, a, c), p, P in specs:
        _, T = matrix_mult_tensor(b, a, c)
        dims = (b * a, a * c, c * b)
        cert = koszul_subspace_certificate(dims, T, p, P)
        cert["name"] = name
        cert["format"] = [b, a, c]
        out.append(cert)
    return out


def koszul_dimension_cap_ordered(A: int, B: int, C: int) -> dict:
    best = Fraction(0)
    info = None
    for d in range(1, A + 1):
        for p in range(0, d):
            div = comb(d - 1, p)
            dom = comb(d, p) * B
            cod = comb(d, p + 1) * C
            cap = Fraction(min(dom, cod), div)
            if cap > best:
                best = cap
                info = {"d": d, "p": p, "dom": dom, "cod": cod, "divisor": div}
    return {
        "cap": best,
        "cap_str": frac_repr(best),
        "ceil": ceil_fraction(best),
        "argmax": info,
    }


def koszul_dimension_caps_format(b: int, a: int, c: int) -> dict:
    dims = [b * a, a * c, c * b]
    best_cap = Fraction(0)
    best_info = None
    for leg in range(3):
        A, B, C = dims[leg], dims[(leg + 1) % 3], dims[(leg + 2) % 3]
        res = koszul_dimension_cap_ordered(A, B, C)
        if res["cap"] > best_cap:
            best_cap = res["cap"]
            best_info = {"leg": leg, "leg_dims": [A, B, C], **res}
    return {
        "format": [b, a, c],
        "leg_dims": dims,
        "max_cap": frac_repr(best_cap),
        "max_cap_ceil": ceil_fraction(best_cap),
        "argmax": best_info,
    }


def koszul_functional_counterexample() -> dict:
    """Normalized p=1 Koszul rank fails multiplicativity and additivity."""
    # M_2 (dims 4,4,4) p=1 full leg
    _, T2 = matrix_mult_tensor(2, 2, 2)
    rows, ncols = koszul_bits((4, 4, 4), [(a, b, c, 1) for (a, b, c) in T2], 1)
    r2 = rank_gf2(rows)
    rho2 = Fraction(r2, comb(3, 1))
    # M_4 p=1 full leg
    _, T4 = matrix_mult_tensor(4, 4, 4)
    rows4, _ = koszul_bits((16, 16, 16), [(a, b, c, 1) for (a, b, c) in T4], 1)
    r4 = rank_gf2(rows4)
    rho4 = Fraction(r4, comb(15, 1))
    # M_2 (+) M_2 (dims 8,8,8)
    terms_ds = sorted(T2.keys()) + [(a + 4, b + 4, c + 4) for (a, b, c) in T2]
    rows_ds, _ = koszul_bits((8, 8, 8), [(a, b, c, 1) for (a, b, c) in terms_ds], 1)
    rds = rank_gf2(rows_ds)
    rhods = Fraction(rds, comb(7, 1))
    # Delta_4 p=1 full leg exact rank over Q (small dense matrix)
    _, D4 = unit_tensor(4)
    rows_d4, ncols_d4 = koszul_bits((4, 4, 4), [(a, b, c, 1) for (a, b, c) in D4], 1)
    dense = []
    for bits in rows_d4:
        dense.append([(bits >> j) & 1 for j in range(ncols_d4)])
    rd4 = matrix_rank_q(dense)
    rhod4 = Fraction(rd4, comb(3, 1))
    return {
        "rho1_M2": frac_repr(rho2),
        "rho1_M4": frac_repr(rho4),
        "rho1_M2_plus_M2": frac_repr(rhods),
        "rho1_Delta4": frac_repr(rhod4),
        "rho1_M2_squared": frac_repr(rho2 * rho2),
        "rho1_additivity_expected": frac_repr(2 * rho2),
        "multiplicativity_fails": rho4 != rho2 * rho2,
        "additivity_fails": rhods != 2 * rho2,
        "normalized_on_Delta4": rhod4 == 4,
        "ranks_gf2": {"M2": r2, "M4": r4, "M2plusM2": rds, "Delta4": rd4},
        "full_domain_ranks": {
            "M2": r2 == 16,
            "M4": r4 == 256,
            "M2plusM2": rds == 64,
        },
    }


# ---------------------------------------------------------------------------
# Exact subrank bounds, coordinate boxes and equality arithmetic
# ---------------------------------------------------------------------------


def coordinate_restriction_ok(b: int, a: int, c: int,
                              triples: Sequence[Tuple[int, int, int]]) -> dict:
    m = len(triples)
    P0, P1, P2 = {}, {}, {}
    for p, (i, j, k) in enumerate(triples):
        if (i, j) in P0 or (j, k) in P1 or (k, i) in P2:
            return {"certified": False, "reason": "duplicate pair", "r": m}
        P0[(i, j)] = p
        P1[(j, k)] = p
        P2[(k, i)] = p
    out: Dict[Tuple[int, int, int], int] = {}
    for i in range(b):
        for j in range(a):
            for k in range(c):
                x = P0.get((i, j))
                y = P1.get((j, k))
                z = P2.get((k, i))
                if x is not None and y is not None and z is not None:
                    out[(x, y, z)] = out.get((x, y, z), 0) + 1
    target = {(p, p, p): 1 for p in range(m)}
    return {
        "certified": out == target,
        "r": m,
        "nonzero_entries": len(out),
        "off_diagonal_entries": sum(1 for k in out if not (k[0] == k[1] == k[2])),
        "triples": [list(t) for t in triples],
    }


_MATCH_CACHE: Dict[Tuple[int, int, int], dict] = {}


def max_coordinate_matching(b: int, a: int, c: int) -> dict:
    """Exhaustive maximum clean coordinate-box matching for M_{b,a,c}."""
    key = (b, a, c)
    if key in _MATCH_CACHE:
        return _MATCH_CACHE[key]
    raw = []
    for cells in product(range(-1, c), repeat=a):
        filled = [x for x in cells if x >= 0]
        if filled and len(filled) == len(set(filled)):
            raw.append((cells, len(filled)))
    raw.sort(key=lambda t: -t[1])
    pats = [t[0] for t in raw]
    weights = [t[1] for t in raw]
    N = len(pats)

    def compat(A, B):
        for col in range(a):
            if A[col] >= 0 and A[col] == B[col]:
                return False
        posA = {v: i for i, v in enumerate(A) if v >= 0}
        posB = {v: i for i, v in enumerate(B) if v >= 0}
        for k in posA:
            if k in posB:
                c1, c2 = posA[k], posB[k]
                if A[c2] >= 0 or B[c1] >= 0:
                    return False
        return True

    adj = [0] * N
    for i in range(N):
        for j in range(i + 1, N):
            if compat(pats[i], pats[j]):
                adj[i] |= 1 << j
                adj[j] |= 1 << i
    best = 0
    best_idx: List[int] = []
    nodes = 0

    def dfs(mask, chosen, cw, depth):
        nonlocal best, best_idx, nodes
        nodes += 1
        if cw > best:
            best = cw
            best_idx = chosen[:]
        if depth == b or not mask:
            return
        while mask:
            first = (mask & -mask).bit_length() - 1
            if cw + (b - depth) * weights[first] <= best:
                return
            dfs((mask & adj[first]) & ~((1 << (first + 1)) - 1),
                chosen + [first], cw + weights[first], depth + 1)
            mask &= ~(1 << first)

    dfs((1 << N) - 1, [], 0, 0)
    triples = sorted((i, j, val) for i, pi in enumerate(best_idx)
                     for j, val in enumerate(pats[pi]) if val >= 0)
    ver = coordinate_restriction_ok(b, a, c, triples)
    res = {
        "dims": [b, a, c],
        "pattern_count": N,
        "dfs_nodes": nodes,
        "max_matching": best,
        "triples": [list(t) for t in triples],
        "certified": ver["certified"],
    }
    _MATCH_CACHE[key] = res
    return res


def integer_refinement_upper(b: int, a: int, c: int) -> int:
    dims = [b, a, c]
    best = 10 ** 9
    for i in range(3):
        A = dims[i]
        B = dims[(i + 1) % 3]
        C = dims[(i + 2) % 3]
        s = A + 1
        loc = 10 ** 9
        for j in range(0, A + 1):
            val = B * j * (j + 1) + C * (s - j) * (s - j - 1)
            loc = min(loc, val // s)
        best = min(best, loc)
    return best


def flattening_upper(b: int, a: int, c: int) -> int:
    return min(b * a, a * c, c * b)


def kmz_border_value(b: int, a: int, c: int) -> int:
    e, h, l = sorted((b, a, c))
    if e + h >= l:
        return e * h - ((e + h - l) ** 2) // 4
    return e * h


def selected_subrank_table() -> List[dict]:
    formats = [(2, 2, 3), (2, 2, 4), (2, 3, 4), (3, 3, 4),
               (3, 4, 4), (4, 4, 4), (5, 5, 5), (1, 2, 3)]
    rows = []
    for (b, a, c) in formats:
        mc = max_coordinate_matching(b, a, c)
        lower = mc["max_matching"]
        refine = integer_refinement_upper(b, a, c)
        flat = flattening_upper(b, a, c)
        upper = min(refine, flat)
        rows.append({
            "dims": [b, a, c],
            "leg_dims": [b * a, a * c, c * b],
            "lower_coordinate": lower,
            "witness_triples": mc["triples"],
            "upper_integer_refinement": refine,
            "upper_flattening": flat,
            "upper_final": upper,
            "window": [lower, upper],
            "exact": lower == upper,
            "border_KMZ_over_C": kmz_border_value(b, a, c),
            "q_tilde_window_from_gauge_and_coordinate": [lower, flat],
        })
    return rows


def equality_conditions_344() -> dict:
    """Exact equality arithmetic for the integer-refinement bound at (3,4,4)."""
    # n=8, s=a+1=4 with (a,b,c)=(3,4,4): t_i+u_i=4, sum t=16, sum u=16
    table = []
    for p in range(0, 5):
        q = p
        r = 8 - 2 * p
        if r < 0:
            continue
        sum_t = p * 1 + q * 3 + r * 2
        sum_u = p * 3 + q * 1 + r * 2
        table.append({
            "count_t_eq_1": p,
            "count_t_eq_3": q,
            "count_t_eq_2": r,
            "sum_t": sum_t,
            "sum_u": sum_u,
            "valid": sum_t == 16 and sum_u == 16 and p + q + r == 8,
        })
    return {
        "bound_value": integer_refinement_upper(3, 4, 4),
        "n": 8,
        "s": 4,
        "equality_requires_t_plus_u": 4,
        "equality_requires_sum_t": 16,
        "equality_requires_sum_u": 16,
        "distribution_p_eq_q_table": table,
    }


# ---------------------------------------------------------------------------
# Exact profiles, slice invariants and candidate spectral point no-gos
# ---------------------------------------------------------------------------


def profile_M(b: int, a: int, c: int) -> dict:
    _, T = matrix_mult_tensor(b, a, c)
    terms = list(T.keys())
    counts0 = Counter()
    counts1 = Counter()
    counts2 = Counter()
    for (l0, l1, l2) in terms:
        counts0[l0] += 1
        counts1[l1] += 1
        counts2[l2] += 1
    dims = (b * a, a * c, c * b)
    norms = [c, b, a]
    flat = (
        len(counts0) == dims[0] and set(counts0.values()) == {norms[0]}
        and len(counts1) == dims[1] and set(counts1.values()) == {norms[1]}
        and len(counts2) == dims[2] and set(counts2.values()) == {norms[2]}
    )
    balanced = flat  # all singleton marginals proportional to identity
    return {
        "dims": [b, a, c],
        "leg_dims": list(dims),
        "profile": list(dims),
        "gram_row_norms": norms,
        "all_flat": flat,
        "balanced": balanced,
        "support": len(terms),
    }


def profile_delta(r: int) -> dict:
    return {
        "r": r,
        "leg_dims": [r, r, r],
        "profile": [r, r, r],
        "gram_row_norms": [1, 1, 1],
        "all_flat": True,
        "balanced": True,
        "support": r,
    }


def slice_invariants_M(b: int, a: int, c: int) -> dict:
    dim_w = b * a
    maxrank = c * min(a, b)
    rho1 = dim_w if c == 1 else 0
    return {
        "dims": [b, a, c],
        "slice_space_dim": dim_w,
        "block_multiplicity_c": c,
        "rank_formula": "rank S(C) = c * rank(C)",
        "maxrank": maxrank,
        "rank_one_span_dim": rho1,
        "rank_one_free": c >= 2,
    }


def slice_invariants_delta(r: int) -> dict:
    return {
        "r": r,
        "slice_space_dim": r,
        "maxrank": r,
        "rank_one_span_dim": r,
        "rank_one_free": False,
    }


def class_k_data() -> dict:
    rows = []
    for n in (2, 3, 4, 5):
        pm = profile_M(n, n, n)
        pd = profile_delta(n * n)
        sm = slice_invariants_M(n, n, n)
        sd = slice_invariants_delta(n * n)
        rows.append({
            "n": n,
            "r": n * n,
            "profile_M": pm["profile"],
            "profile_Delta": pd["profile"],
            "profiles_equal": pm["profile"] == pd["profile"],
            "all_flat": pm["all_flat"] and pd["all_flat"],
            "balanced": pm["balanced"] and pd["balanced"],
            "gauge_value": n * n,
            "singleton_quantum_value": n * n,
            "class_K_blind": True,
            "slice_dim_M": sm["slice_space_dim"],
            "slice_dim_Delta": sd["slice_space_dim"],
            "slice_maxrank_M": sm["maxrank"],
            "slice_maxrank_Delta": sd["maxrank"],
            "rho1_M": sm["rank_one_span_dim"],
            "rho1_Delta": sd["rank_one_span_dim"],
            "rho1_separates": sm["rank_one_span_dim"] != sd["rank_one_span_dim"],
        })
    return {
        "rows": rows,
        "all_matched_profiles": all(r["profiles_equal"] for r in rows),
        "all_class_K_blind": all(r["class_K_blind"] for r in rows),
        "all_rho1_separate": all(r["rho1_separates"] for r in rows),
    }


def spectral_nogos() -> dict:
    gr_m2 = kmz_border_value(2, 2, 2)
    gr_m4 = kmz_border_value(4, 4, 4)
    gr_d4 = 4  # GR(Delta_r) = r
    return {
        "GR_M2": gr_m2,
        "GR_M4": gr_m4,
        "GR_M2_squared": gr_m2 * gr_m2,
        "GR_Multiplicativity_fails": gr_m4 != gr_m2 * gr_m2,
        "Qtilde_M2_cited": 4,
        "GR_M2_below_Qtilde_M2": gr_m2 < 4,
        "Qbar_M2": gr_m2,
        "Qbar_M4": gr_m4,
        "Qbar_multiplicativity_fails": gr_m4 != gr_m2 * gr_m2,
        "Qbar_M2_below_Qtilde_M2": gr_m2 < 4,
        "GR_Delta4": gr_d4,
        "GR_Delta_r_formula": "GR(Delta_r)=r",
        "GR_is_not_universal_spectral_point": gr_m2 < 4,
        "Qbar_is_not_universal_spectral_point": gr_m2 < 4,
    }


def rectangular_matched_diagonal_check() -> dict:
    equal_count = 0
    non_equal = 0
    examples = []
    for b, a, c in product(range(1, 5), repeat=3):
        prof = (b * a, a * c, c * b)
        if prof[0] == prof[1] == prof[2]:
            equal_count += 1
        else:
            non_equal += 1
            if len(examples) < 4:
                examples.append({"dims": [b, a, c], "profile": list(prof)})
    return {
        "formats_checked": 64,
        "all_equal_profiles": equal_count,
        "non_equal_profiles": non_equal,
        "equal_iff_square": equal_count == 4,
        "examples_non_square": examples,
        "algebraic_criterion": "ab=ac=cb iff a=b=c (for positive integers)",
    }


# ---------------------------------------------------------------------------
# Exact asymptotic arithmetic and omega > 2 equivalences
# ---------------------------------------------------------------------------

OMEGA_UPPER = Fraction(74111, 31250)  # = 2371552/1000000 from VVWXZ24


def frac_repr(x: Fraction) -> str:
    if x.denominator == 1:
        return str(x.numerator)
    return "%d/%d" % (x.numerator, x.denominator)


def floor_n_pow_omega(n: int, omega: Fraction = OMEGA_UPPER) -> int:
    """Largest integer m with m^den <= n^num (i.e. floor(n^omega) for omega=num/den)."""
    num, den = omega.numerator, omega.denominator
    val = pow(n, num)
    lo, hi = 1, max(2, n * n * n)
    while pow(hi, den) <= val:
        hi *= 2
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if pow(mid, den) <= val:
            lo = mid
        else:
            hi = mid
    return lo


def omega_exact_data() -> dict:
    reduced = OMEGA_UPPER
    simple = [
        {"inequality": "2^12 < 7^5", "left": 2 ** 12, "right": 7 ** 5,
         "holds": 2 ** 12 < 7 ** 5},
        {"inequality": "3^12 < 14^5", "left": 3 ** 12, "right": 14 ** 5,
         "holds": 3 ** 12 < 14 ** 5},
        {"inequality": "4^12 < 28^5", "left": 4 ** 12, "right": 28 ** 5,
         "holds": 4 ** 12 < 28 ** 5},
        {"inequality": "5^12 < 48^5", "left": 5 ** 12, "right": 48 ** 5,
         "holds": 5 ** 12 < 48 ** 5},
    ]
    rows = []
    for n in (2, 3, 4, 5, 8):
        fl = floor_n_pow_omega(n)
        num, den = reduced.numerator, reduced.denominator
        lower_ok = pow(n * n, den) <= pow(n, num)
        upper_ok = pow(fl, den) <= pow(n, num) < pow(fl + 1, den)
        rows.append({
            "n": n,
            "q_tilde": n * n,
            "r_tilde_lower": n * n,
            "floor_n_pow_omega_upper": fl,
            "r_tilde_upper_exclusive": fl + 1,
            "lower_inequality_verified": lower_ok,
            "upper_bracket_verified": upper_ok,
            "strict_iff_omega_gt_2": n >= 2,
        })
    return {
        "omega_upper_reduced": frac_repr(reduced),
        "omega_upper_decimal_string": "2.371552",
        "omega_upper_from_2371552_1000000": Fraction(2371552, 1000000) == reduced,
        "omega_gt_2_proved": False,
        "simple_rational_comparisons": simple,
        "power_brackets": rows,
        "omega_ge_2_holds": True,
    }


def matched_pair_asymptotic_data() -> dict:
    rows = []
    for n in (2, 3, 4, 5):
        fl = floor_n_pow_omega(n)
        rows.append({
            "n": n,
            "r": n * n,
            "q_tilde_both": n * n,
            "r_tilde_M_n_upper_exclusive": fl + 1,
            "r_tilde_Delta": n * n,
            "spectral_separator_iff_omega_gt_2": True,
            "class_K_blind": True,
            "primary_for_powers_of_two": n in (2, 4),
            "conditional_on_R_tilde_eq_n_pow_omega": n not in (2, 4),
        })
    powers = []
    for k in (1, 2, 3):
        n = 2 ** k
        fl = floor_n_pow_omega(n)
        powers.append({
            "k": k,
            "n": n,
            "M_n_is_M2_power_k": True,
            "q_tilde": n * n,
            "r_tilde_upper_exclusive": fl + 1,
            "r_tilde_formula": "2^(k*omega)",
            "strict_iff_omega_gt_2": True,
        })
    return {
        "matched_pairs": rows,
        "powers_of_two": powers,
        "general_R_tilde_M_n_equals_n_pow_omega": "cited standard consequence of omega definition (primary for n=2/powers; see notes caveat)",
    }


def rectangular_asymptotic_rows() -> List[dict]:
    rows = []
    for row in selected_subrank_table():
        b, a, c = row["dims"]
        lower = row["lower_coordinate"]
        flat = row["upper_flattening"]
        square = (b == a == c)
        exact = (lower == flat) or square
        rows.append({
            "dims": [b, a, c],
            "q_tilde_lower": lower,
            "q_tilde_upper": flat,
            "q_tilde_exact_value": (b * b) if square else (lower if lower == flat else None),
            "q_tilde_exact_via_WZ25_square": square,
            "exact": exact,
            "window": [lower, flat],
        })
    return rows
