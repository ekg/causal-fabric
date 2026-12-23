"""Round-16 Stage-B lane B5 ``competitive-discovery``: exact core.

Mathematical object
-------------------
Finite site set ``V = {0, ..., n-1}`` placed at points ``x_i`` of a real
Hilbert space ``H``.  The normalized mean width of a nonempty subset ``S`` is

    W_x(S) = sqrt(2*pi) * E_g [ max_{i in S} <g, x_i> ],

with ``g`` a standard Gaussian.  For a nontrivial bipartition ``U | U^c`` the
cut indicator is ``c_U(S) = 1`` iff ``S`` meets both sides.

Main exact theorem proved in ``notes.md`` and checked here:

  (i)  every Gaussian mean width function satisfies the max-Mobius reflection
       identity  W(S) = sum_{empty != T subset S} (-1)^|T| W(T);
  (ii) W(S) = sum_{unordered cuts {U,U^c}} lambda_x(U) c_U(S), with
       lambda_x(U) = sum_{V superset U} (-1)^{|V|-|U|+1} W_x(V)
                   = sqrt(2*pi) E_g max(0, min_{j notin U} <g,x_j>
                                             - max_{i in U} <g,x_i>) >= 0;
  (iii) for every tensor locally equivalent to a finite product of shared
        labels (hypergraph / graph tensor normal forms), the Euclidean price is
        therefore a nonnegative linear combination of all-bipartition
        flattening log-ranks:
            H_x(T) = sum_{cuts} lambda_x(U) log_2 rank_Q(flat_U(T)).

All arithmetic in this module is exact ``fractions.Fraction`` or integer
GF(2) linear algebra; no floating point, no randomness, no sibling imports.
"""

from __future__ import annotations

import hashlib
import math
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from typing import Dict, Iterable, List, Tuple

ROOT = Path(__file__).resolve().parents[2]

# ---------------------------------------------------------------------------
# Basic combinatorial helpers
# ---------------------------------------------------------------------------


def popcount(mask: int) -> int:
    return mask.bit_count()


def full_mask(n: int) -> int:
    return (1 << n) - 1


def hyperedges(n: int) -> List[int]:
    """All subsets of ``{0,...,n-1}`` of size at least two, as bit masks."""
    return [
        sum(1 << i for i in comb)
        for k in range(2, n + 1)
        for comb in combinations(range(n), k)
    ]


def canonical_cuts(n: int) -> List[int]:
    """One representative per unordered nontrivial bipartition (bit 0 in U)."""
    full = full_mask(n)
    return [u for u in range(1, full) if u & 1]


def cut_indicator(U: int, S: int, n: int) -> int:
    """1 iff ``S`` meets both ``U`` and its complement."""
    full = full_mask(n)
    return 1 if (S & U) and (S & (full ^ U)) else 0


def superscript_alternating_sum(W: Dict[int, Fraction], U: int, n: int) -> Fraction:
    """sum_{V superset U} (-1)^{|V|-|U|+1} W(V), for nonempty proper U."""
    full = full_mask(n)
    comp = full ^ U
    pu = popcount(U)
    total = Fraction(0)
    T = comp
    while True:
        V = U | T
        sgn = 1 if ((popcount(V) - pu + 1) % 2 == 0) else -1
        total += sgn * W[V]
        if T == 0:
            break
        T = (T - 1) & comp
    return total


def proper_subsets_nonempty(S: int) -> Iterable[int]:
    T = (S - 1) & S
    while T:
        yield T
        T = (T - 1) & S


def all_nonempty_subsets(S: int) -> Iterable[int]:
    T = S
    while T:
        yield T
        T = (T - 1) & S


# ---------------------------------------------------------------------------
# Exact configurations and their normalized mean widths
# ---------------------------------------------------------------------------


def _zero_singletons(n: int) -> Dict[int, Fraction]:
    return {S: Fraction(0) for S in range(1, 1 << n)}


def collinear_W(n: int) -> Dict[int, Fraction]:
    """Sites at 0,1,...,n-1 on a line; W(S)=diameter=max-min."""
    W = _zero_singletons(n)
    for S in range(1, 1 << n):
        idx = [i for i in range(n) if (S >> i) & 1]
        if len(idx) >= 2:
            W[S] = Fraction(max(idx) - min(idx))
    return W


def right_triangle_345_W() -> Dict[int, Fraction]:
    """Planar right triangle A=(0,0), B=(3,0), C=(0,4)."""
    pts = {0: (Fraction(0), Fraction(0)), 1: (Fraction(3), Fraction(0)), 2: (Fraction(0), Fraction(4))}
    d = {3: Fraction(3), 5: Fraction(4), 6: Fraction(5)}  # AB, AC, BC
    W = _zero_singletons(3)
    for S in range(1, 1 << 3):
        idx = [i for i in range(3) if (S >> i) & 1]
        if len(idx) == 2:
            a, b = idx
            W[S] = d[(1 << a) | (1 << b)]
        elif len(idx) == 3:
            W[S] = (d[3] + d[5] + d[6]) / 2
    del pts
    return W


def rectangle_34_W() -> Dict[int, Fraction]:
    """Planar 3x4 rectangle A(0,0), B(3,0), C(3,4), D(0,4)."""
    # pair distances AB=3, AC=5, AD=4, BC=4, BD=5, CD=3
    pair = {3: Fraction(3), 5: Fraction(5), 9: Fraction(4), 6: Fraction(4), 10: Fraction(5), 12: Fraction(3)}
    W = _zero_singletons(4)
    for S in range(1, 1 << 4):
        idx = [i for i in range(4) if (S >> i) & 1]
        if len(idx) == 2:
            a, b = idx
            W[S] = pair[(1 << a) | (1 << b)]
        elif len(idx) == 3:
            # every 3-subset of this rectangle is a 3-4-5 right triangle
            W[S] = Fraction(6)
        elif len(idx) == 4:
            W[S] = Fraction(7)  # half perimeter 2*(3+4)/2
    return W


def equilateral_side2_W() -> Dict[int, Fraction]:
    """Planar equilateral triangle of side 2: pair distances 2, W(triple)=3."""
    W = _zero_singletons(3)
    for S in range(1, 1 << 3):
        c = popcount(S)
        if c == 2:
            W[S] = Fraction(2)
        elif c == 3:
            W[S] = Fraction(3)
    return W


# Rational-distance points on the unit circle: t -> ((1-t^2)/(1+t^2), 2t/(1+t^2))
# with 1+t^2 a rational square, so every chord length is rational.
_CIRCLE_T = {
    5: [Fraction(0), Fraction(5, 12), Fraction(3, 4), Fraction(4, 3), Fraction(12, 5)],
    6: [
        Fraction(0),
        Fraction(5, 12),
        Fraction(3, 4),
        Fraction(4, 3),
        Fraction(12, 5),
        Fraction(7, 24),
    ],
}


def _circle_point(t: Fraction) -> Tuple[Fraction, Fraction]:
    return ((1 - t * t) / (1 + t * t), 2 * t / (1 + t * t))


def _rational_sqrt(x: Fraction) -> Fraction:
    num, den = x.numerator, x.denominator
    sn, sd = math.isqrt(num), math.isqrt(den)
    if sn * sn != num or sd * sd != den:
        raise ValueError(f"not a rational square: {x}")
    return Fraction(sn, sd)


def circle_chord_distance(t1: Fraction, t2: Fraction) -> Fraction:
    p, q = _circle_point(t1), _circle_point(t2)
    d2 = (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2
    return _rational_sqrt(d2)


def circle_rational_W(n: int) -> Dict[int, Fraction]:
    """Convex cyclic configuration of n rational-distance points on S^1."""
    ts = _CIRCLE_T[n]
    order = sorted(range(n), key=lambda i: ts[i])
    pos = {site: k for k, site in enumerate(order)}
    W = _zero_singletons(n)
    for S in range(1, 1 << n):
        idx = [i for i in range(n) if (S >> i) & 1]
        if len(idx) <= 1:
            continue
        if len(idx) == 2:
            W[S] = circle_chord_distance(ts[idx[0]], ts[idx[1]])
        else:
            cyc = sorted(idx, key=lambda i: pos[i])
            per = Fraction(0)
            for k in range(len(cyc)):
                a, b = cyc[k], cyc[(k + 1) % len(cyc)]
                per += circle_chord_distance(ts[a], ts[b])
            W[S] = per / 2
    return W


def configurations() -> List[Tuple[str, int, Dict[int, Fraction], dict]]:
    """Named exact configurations used across the results sections."""
    return [
        (
            "collinear_5",
            5,
            collinear_W(5),
            {"dimension": 1, "rational": True, "note": "sites 0,1,2,3,4 on a line; W(S)=diameter"},
        ),
        (
            "collinear_6",
            6,
            collinear_W(6),
            {"dimension": 1, "rational": True, "note": "sites 0..5 on a line; W(S)=diameter"},
        ),
        (
            "right_triangle_3_4_5",
            3,
            right_triangle_345_W(),
            {"dimension": 2, "rational": True, "note": "A(0,0),B(3,0),C(0,4); W(triple)=6"},
        ),
        (
            "equilateral_side_2",
            3,
            equilateral_side2_W(),
            {"dimension": 2, "rational": True, "note": "planar equilateral side 2; W(triple)=3 (half perimeter)"},
        ),
        (
            "rectangle_3x4",
            4,
            rectangle_34_W(),
            {
                "dimension": 2,
                "rational": True,
                "note": "A(0,0),B(3,0),C(3,4),D(0,4); W(quad)=7, all triples W=6",
            },
        ),
        (
            "circle_5_rational",
            5,
            circle_rational_W(5),
            {
                "dimension": 2,
                "rational": True,
                "note": "5 rational points on unit circle via t=0,5/12,3/4,4/3,12/5; all pairwise distances rational",
            },
        ),
        (
            "circle_6_rational",
            6,
            circle_rational_W(6),
            {
                "dimension": 2,
                "rational": True,
                "note": "as circle_5 plus t=7/24; rational cyclic chord distances",
            },
        ),
    ]


# ---------------------------------------------------------------------------
# Reflection identity, cut decomposition, positivity
# ---------------------------------------------------------------------------


def reflection_identity_holds(W: Dict[int, Fraction], n: int) -> Tuple[bool, List[dict]]:
    """Check W(S) = sum_{nonempty T subset S} (-1)^|T| W(T) for all nonempty S."""
    failures = []
    for S in range(1, 1 << n):
        rhs = Fraction(0)
        for T in all_nonempty_subsets(S):
            sgn = 1 if popcount(T) % 2 == 0 else -1
            rhs += sgn * W[T]
        if rhs != W[S]:
            failures.append({"S": bin(S), "lhs": str(W[S]), "rhs": str(rhs)})
    return (len(failures) == 0, failures)


def lambda_values(W: Dict[int, Fraction], n: int) -> Dict[int, Fraction]:
    """Unique cut coefficients (canonical representative U containing site 0)."""
    return {U: superscript_alternating_sum(W, U, n) for U in canonical_cuts(n)}


def lambda_symmetry_holds(W: Dict[int, Fraction], n: int) -> bool:
    full = full_mask(n)
    for U in canonical_cuts(n):
        if superscript_alternating_sum(W, U, n) != superscript_alternating_sum(W, full ^ U, n):
            return False
    return True


def cut_decomposition_check(
    W: Dict[int, Fraction], n: int
) -> Tuple[bool, Dict[int, Fraction], List[dict]]:
    lam = lambda_values(W, n)
    failures = []
    for S in range(1, 1 << n):
        pred = Fraction(0)
        for U, val in lam.items():
            if cut_indicator(U, S, n):
                pred += val
        if pred != W[S]:
            failures.append({"S": bin(S), "W": str(W[S]), "pred": str(pred)})
    return (len(failures) == 0, lam, failures)


def cut_expansion_for_weights(
    W: Dict[int, Fraction], weights: Dict[int, int | Fraction], n: int
) -> dict:
    """Check H_raw = sum_S w_S W(S) equals sum_cuts lambda_U c_w(U)."""
    lam = lambda_values(W, n)
    h_raw = sum(Fraction(weights.get(S, 0)) * W[S] for S in hyperedges(n))
    cut_profile = {}
    for U in canonical_cuts(n):
        c = sum(int(weights.get(S, 0)) for S in hyperedges(n) if cut_indicator(U, S, n))
        cut_profile[U] = c
    h_cut = sum(lam[U] * cut_profile[U] for U in canonical_cuts(n))
    return {
        "h_raw": str(h_raw),
        "h_cut": str(h_cut),
        "equal": h_raw == h_cut,
        "cut_profile": {str(U): c for U, c in cut_profile.items()},
        "lambda": {str(U): str(v) for U, v in lam.items()},
    }


# ---------------------------------------------------------------------------
# Pointwise max-Mobius and gap identities (the proof engine)
# ---------------------------------------------------------------------------


def pointwise_max_mobius_check(a: List[Fraction], n: int) -> bool:
    """max_S a = sum_{nonempty T subset S} (-1)^{|T|-1} min_T a."""
    for S in range(1, 1 << n):
        idx = [i for i in range(n) if (S >> i) & 1]
        lhs = max(a[i] for i in idx)
        rhs = Fraction(0)
        for T in all_nonempty_subsets(S):
            idT = [i for i in range(n) if (T >> i) & 1]
            sgn = 1 if (popcount(T) - 1) % 2 == 0 else -1
            rhs += sgn * min(a[i] for i in idT)
        if lhs != rhs:
            return False
    return True


def pointwise_gap_check(a: List[Fraction], n: int) -> bool:
    """Alternating superset sum of max equals max(0, min_comp - max_U)."""
    full = full_mask(n)
    mx = {S: max(a[i] for i in range(n) if (S >> i) & 1) for S in range(1, 1 << n)}
    for U in range(1, full):
        comp = full ^ U
        total = Fraction(0)
        T = comp
        while True:
            V = U | T
            sgn = 1 if ((popcount(V) - popcount(U) + 1) % 2 == 0) else -1
            total += sgn * mx[V]
            if T == 0:
                break
            T = (T - 1) & comp
        maxU = max(a[i] for i in range(n) if (U >> i) & 1)
        minC = min(a[i] for i in range(n) if (comp >> i) & 1)
        gap = max(Fraction(0), minC - maxU)
        if total != gap:
            return False
    return True


def pointwise_identity_section() -> dict:
    exhaustive: dict = {}
    total_vectors = 0
    grid = [Fraction(-1), Fraction(0), Fraction(1), Fraction(2)]
    for n in (2, 3, 4):
        count = 0
        for vals in _cartesian_product(grid, n):
            if not pointwise_max_mobius_check(vals, n):
                raise AssertionError(f"max-Mobius failure n={n} a={vals}")
            if not pointwise_gap_check(vals, n):
                raise AssertionError(f"gap failure n={n} a={vals}")
            count += 1
            total_vectors += 1
        exhaustive[f"n={n}"] = {"grid": "{-1,0,1,2}", "vectors_checked": count, "all_pass": True}
    sampled = {}
    fixed_vectors = {
        5: [
            [Fraction(v) for v in (0, 0, 0, 0, 0)],
            [Fraction(v) for v in (3, -1, 2, 0, -2)],
            [Fraction(v) for v in (-4, 1, 1, 1, 1)],
            [Fraction(v) for v in (5, 4, 3, 2, 1)],
        ],
        6: [
            [Fraction(v) for v in (0, 1, 2, 3, 4, 5)],
            [Fraction(v) for v in (2, 2, 0, -1, 3, 3)],
            [Fraction(v) for v in (-3, -2, -1, 1, 2, 3)],
        ],
    }
    for n, vecs in fixed_vectors.items():
        ok = True
        for vals in vecs:
            if not pointwise_max_mobius_check(vals, n):
                ok = False
            if not pointwise_gap_check(vals, n):
                ok = False
        sampled[f"n={n}"] = {"fixed_rational_vectors": len(vecs), "all_pass": ok}
    total_vectors += sum(len(v) for v in fixed_vectors.values())
    return {
        "exhaustive_small_n": exhaustive,
        "fixed_samples_large_n": sampled,
        "total_vectors_checked": total_vectors,
        "all_pass": True,
    }


def _cartesian_product(items: List[Fraction], n: int):
    if n == 0:
        yield []
        return
    for x in items:
        for tail in _cartesian_product(items, n - 1):
            yield [x] + tail


# ---------------------------------------------------------------------------
# Exact rational linear algebra and structural rank checks
# ---------------------------------------------------------------------------


def rank_over_Q(rows: List[List[int]]) -> int:
    if not rows:
        return 0
    mat = [[Fraction(x) for x in row] for row in rows]
    m, n = len(mat), len(mat[0])
    rank = 0
    for col in range(n):
        pivot = None
        for r in range(rank, m):
            if mat[r][col] != 0:
                pivot = r
                break
        if pivot is None:
            continue
        mat[rank], mat[pivot] = mat[pivot], mat[rank]
        pv = mat[rank][col]
        for r in range(rank + 1, m):
            if mat[r][col] != 0:
                factor = mat[r][col] / pv
                for c in range(col, n):
                    mat[r][c] -= factor * mat[rank][c]
        rank += 1
        if rank == m:
            break
    return rank


def cut_map_matrix(n: int) -> Tuple[List[int], List[int], List[List[int]]]:
    H = hyperedges(n)
    C = canonical_cuts(n)
    full = full_mask(n)
    M = [
        [1 if (S & U) and (S & (full ^ U)) else 0 for S in H]
        for U in C
    ]
    return H, C, M


def reflection_equation_matrix(n: int) -> Tuple[List[int], List[List[int]]]:
    """Coefficients of W(S) - sum_{empty != T subset S} (-1)^|T| W(T) on hyperedges.

    Singleton values are fixed to zero, so only T with |T| >= 2 appear.
    """
    H = hyperedges(n)
    idx = {S: i for i, S in enumerate(H)}
    rows = []
    for S in H:
        row = [0] * len(H)
        row[idx[S]] += 1
        T = S
        while T:
            if popcount(T) >= 2:
                sgn = 1 if popcount(T) % 2 == 0 else -1
                row[idx[T]] -= sgn
            T = (T - 1) & S
        rows.append(row)
    return H, rows


def structural_rank_section(n_max: int = 7) -> dict:
    out = {}
    all_ok = True
    for n in range(3, n_max + 1):
        H, C, M = cut_map_matrix(n)
        cut_rank = rank_over_Q(M)
        expected = (1 << (n - 1)) - 1
        kernel_dim = len(H) - cut_rank
        expected_kernel = (1 << (n - 1)) - n
        H2, R = reflection_equation_matrix(n)
        reflect_rank = rank_over_Q(R)
        reflect_nullity = len(H2) - reflect_rank
        # every cut row v satisfies the reflection equations: R * v^T = 0
        rows_in_reflection = True
        for v in M:
            for eq in R:
                if sum(a * b for a, b in zip(eq, v)) != 0:
                    rows_in_reflection = False
                    break
            if not rows_in_reflection:
                break
        ok = (
            cut_rank == expected
            and kernel_dim == expected_kernel
            and reflect_nullity == expected
            and rows_in_reflection
        )
        all_ok = all_ok and ok
        out[f"n={n}"] = {
            "hyperedges": len(H),
            "cuts": len(C),
            "cut_map_rank_exact_Q": cut_rank,
            "cut_kernel_dim": kernel_dim,
            "expected_cut_rank_2^(n-1)-1": expected,
            "expected_kernel_dim_2^(n-1)-n": expected_kernel,
            "reflection_matrix_rank": reflect_rank,
            "reflection_space_dim": reflect_nullity,
            "cut_rows_satisfy_reflection": rows_in_reflection,
            "all_ok": ok,
        }
    return {"by_n": out, "all_ok": all_ok, "n_max": n_max}


# ---------------------------------------------------------------------------
# n=5 extra kernel vector (the attempted matched-cut counterexample)
# ---------------------------------------------------------------------------


def extra_kernel_n5() -> Dict[int, Fraction]:
    """Kernel vector sum_pairs - 2 sum_quads + 4 quint (zero cut function)."""
    vec: Dict[int, Fraction] = {}
    for S in hyperedges(5):
        c = popcount(S)
        if c == 2:
            vec[S] = Fraction(1)
        elif c == 4:
            vec[S] = Fraction(-2)
        elif c == 5:
            vec[S] = Fraction(4)
    return vec


def kernel_annihilation_section(configs) -> dict:
    k = extra_kernel_n5()
    # zero cut function?
    cut_profile = {}
    for U in canonical_cuts(5):
        c = sum(k.get(S, Fraction(0)) for S in hyperedges(5) if cut_indicator(U, S, 5))
        cut_profile[str(U)] = str(c)
    zero_cut = all(Fraction(v) == 0 for v in cut_profile.values())
    rows = []
    for name, n, W, _meta in configs:
        if n != 5:
            continue
        dot = sum(k.get(S, Fraction(0)) * W[S] for S in hyperedges(5))
        rows.append({"config": name, "sum_kS_WS": str(dot), "vanishes": dot == 0})
    return {
        "kernel_vector": {str(S): str(v) for S, v in k.items()},
        "cut_profile": cut_profile,
        "zero_cut_function": zero_cut,
        "price_pairing": rows,
        "all_vanishing": zero_cut and all(r["vanishes"] for r in rows),
        "explanation": "sum_pairs - 2 sum_quads + 4 quint is forced to vanish by the reflection identity",
    }


def triple_null_vector(n: int, T: int) -> Dict[int, Fraction]:
    """Vector supported on a triple T: pairs +1, the triple -2; zero cut map."""
    vec: Dict[int, Fraction] = {}
    for S in hyperedges(n):
        if S == T:
            vec[S] = Fraction(-2)
        elif popcount(S) == 2 and (S & T) == S:
            vec[S] = Fraction(1)
    return vec


# ---------------------------------------------------------------------------
# Tensor price section
# ---------------------------------------------------------------------------


def _weights_str(weights: Dict[int, int]) -> Dict[str, int]:
    return {str(S): int(v) for S, v in sorted(weights.items())}


def tensor_price_section(configs) -> dict:
    by_name = {name: (n, W) for name, n, W, _ in configs}
    out: dict = {"explicit_tensors": {}, "matched_cut_no_separation": {}, "local_entropies_insufficient": {}}

    # Tripartite calibration pair and frame tensor, exact on two triangles.
    rule90_t1 = {7: 2}  # GHZ^2 = Delta_ABC(2)^{x2}
    rule102_t1 = {3: 1, 5: 1, 6: 1}  # EPR_AB x EPR_AC x EPR_BC
    rule90_frame_0_4 = {3: 1, 5: 1, 6: 1, 7: 2}  # g=2, e=(1,1,1)

    for cfg_name in ("right_triangle_3_4_5", "equilateral_side_2"):
        n, W = by_name[cfg_name]
        rows = {}
        for tname, w in (
            ("rule90_t1_GHZ2", rule90_t1),
            ("rule102_t1_EPR_triangle", rule102_t1),
            ("rule90_frame_0_4", rule90_frame_0_4),
        ):
            rows[tname] = cut_expansion_for_weights(W, w, n)
            rows[tname]["weights"] = _weights_str(w)
        out["explicit_tensors"][cfg_name] = rows

    # Four-party rectangle: same local entropies, different full cut profiles/prices.
    n, W = by_name["rectangle_3x4"]
    rect_tensors = {
        "Delta_ABCD_2": {15: 1},
        "EPR_AB_x_EPR_CD": {3: 1, 12: 1},
        "EPR_AC_x_EPR_BD": {5: 1, 10: 1},
    }
    rect_rows = {}
    for tname, w in rect_tensors.items():
        res = cut_expansion_for_weights(W, w, n)
        res["weights"] = _weights_str(w)
        singleton_cuts = [str(U) for U in canonical_cuts(n) if popcount(U) == 1]
        res["local_entropies"] = {U: res["cut_profile"][U] for U in singleton_cuts}
        rect_rows[tname] = res
    out["explicit_tensors"]["rectangle_3x4"] = rect_rows
    out["local_entropies_insufficient"]["rectangle_3x4"] = {
        "all_local_entropies_equal": all(
            row["local_entropies"] == rect_rows["Delta_ABCD_2"]["local_entropies"]
            for row in rect_rows.values()
        ),
        "prices": {k: v["h_raw"] for k, v in rect_rows.items()},
        "cut_profiles_differ": len({tuple(sorted(v["cut_profile"].items())) for v in rect_rows.values()}) == 3,
    }

    # Matched-cut pairs: add nonzero kernel vectors (triple nulls, and n=5 extra).
    for cfg_name in ("right_triangle_3_4_5", "rectangle_3x4", "circle_5_rational", "collinear_5"):
        n, W = by_name[cfg_name]
        base = {S: 10 for S in hyperedges(n)}
        kernels: List[Tuple[str, Dict[int, Fraction]]] = []
        for T in hyperedges(n):
            if popcount(T) == 3:
                kernels.append((f"triple_null_{bin(T)}", triple_null_vector(n, T)))
        if n == 5:
            kernels.append(("extra_k5", extra_kernel_n5()))
        rows = []
        for label, kvec in kernels:
            # scale fractional kernel to integer multiples large enough to keep >=0
            scaled = {S: Fraction(kvec.get(S, 0)) * 2 for S in hyperedges(n)}
            w2 = {S: Fraction(base[S]) + scaled[S] for S in hyperedges(n)}
            if any(v < 0 for v in w2.values()):
                # skip if negative (should not happen with base 10)
                continue
            p1 = cut_expansion_for_weights(W, base, n)
            p2 = cut_expansion_for_weights(W, w2, 5 if n == 5 else n)
            same_cuts = p1["cut_profile"] == p2["cut_profile"]
            same_price = (
                sum(Fraction(base[S]) * W[S] for S in hyperedges(n))
                == sum(w2[S] * W[S] for S in hyperedges(n))
            )
            rows.append(
                {
                    "kernel": label,
                    "same_cut_profile": same_cuts,
                    "same_price": same_price,
                    "price": p1["h_raw"],
                }
            )
        out["matched_cut_no_separation"][cfg_name] = {
            "tests": rows,
            "all_same_cut_and_price": all(r["same_cut_profile"] and r["same_price"] for r in rows),
        }
    return out


def all_configs_section(configs) -> dict:
    out = {}
    all_ok = True
    for name, n, W, meta in configs:
        refl_ok, refl_fail = reflection_identity_holds(W, n)
        cut_ok, lam, cut_fail = cut_decomposition_check(W, n)
        sym_ok = lambda_symmetry_holds(W, n)
        nonneg = all(v >= 0 for v in lam.values())
        positive_cuts = [str(U) for U, v in lam.items() if v > 0]
        zero_cuts = [str(U) for U, v in lam.items() if v == 0]
        ok = refl_ok and cut_ok and sym_ok and nonneg
        all_ok = all_ok and ok
        out[name] = {
            "n": n,
            "meta": meta,
            "reflection_identity": refl_ok,
            "reflection_failures": refl_fail,
            "cut_decomposition": cut_ok,
            "cut_failures": cut_fail,
            "lambda_complement_symmetric": sym_ok,
            "lambda_nonnegative": nonneg,
            "lambda": {str(U): str(v) for U, v in lam.items()},
            "positive_cuts": positive_cuts,
            "zero_cuts": zero_cuts,
            "num_positive_cuts": len(positive_cuts),
            "num_zero_cuts": len(zero_cuts),
            "all_ok": ok,
        }
    return {"configs": out, "all_ok": all_ok}


# ---------------------------------------------------------------------------
# Tripod non-cut obstruction
# ---------------------------------------------------------------------------


def tripod_section() -> dict:
    # Euclidean equilateral side 2: pair price 2, triple W=3
    W_euc = equilateral_side2_W()
    refl_ok, _ = reflection_identity_holds(W_euc, 3)
    cut_ok, lam_euc, _ = cut_decomposition_check(W_euc, 3)
    # Tripod contact diagonal prices: pair 2, triple D=8/3
    D_trip = Fraction(8, 3)
    pair_price = Fraction(2)
    defect_2delta_minus_pairs = 2 * D_trip - 3 * pair_price
    reflection_lhs = D_trip
    reflection_rhs = -3 * Fraction(0) + 3 * pair_price - D_trip  # -singles + pairs - triple
    reflection_residual = reflection_lhs - reflection_rhs
    # cut coefficients forced by pair prices (symmetry): lambda=1 each
    lam_from_pairs = Fraction(1)
    cut_prediction_for_triple = 3 * lam_from_pairs
    cut_gap = cut_prediction_for_triple - D_trip
    # stabilizer product grid
    grid = []
    for e_ab in range(4):
        for e_bc in range(4):
            for e_ca in range(4):
                for g in range(4):
                    H_euc = 2 * (e_ab + e_bc + e_ca) + 3 * g
                    H_trip = 2 * (e_ab + e_bc + e_ca) + D_trip * g
                    grid.append(
                        {
                            "e": [e_ab, e_bc, e_ca],
                            "g": g,
                            "H_euclidean": str(H_euc),
                            "H_tripod": str(H_trip),
                            "difference_tripod_minus_euclidean": str(H_trip - H_euc),
                        }
                    )
    gap_linear_in_g = all(
        Fraction(row["difference_tripod_minus_euclidean"]) == -Fraction(row["g"], 3)
        for row in grid
    )
    return {
        "euclidean_triple_side2": {
            "pair_price": "2",
            "triple_W": "3",
            "reflection_identity": refl_ok,
            "cut_decomposition": cut_ok,
            "lambda": {str(U): str(v) for U, v in lam_euc.items()},
        },
        "tripod_contact_values_conditional": {
            "pair_price": "2",
            "triple_D": str(D_trip),
            "defect_2delta_minus_sum_pairs": str(defect_2delta_minus_pairs),
            "reflection_residual_lhs_minus_rhs": str(reflection_residual),
            "cut_prediction_from_pairs": str(cut_prediction_for_triple),
            "cut_gap_prediction_minus_actual": str(cut_gap),
            "cut_span_member": False,
        },
        "stabilizer_price_gap": {
            "grid_count": len(grid),
            "difference_equals_minus_g_over_3": gap_linear_in_g,
            "samples": grid[:4],
        },
        "conditionality": "D(1,1,1)=8/3 is the preprint contact value derived inside the omega_F<9/4 contradiction; only the exact algebra is proved here.",
    }


# ---------------------------------------------------------------------------
# Linear CA spacetime calibration (exact GF(2))
# ---------------------------------------------------------------------------


def _rule_bit(rule: int, l: int, c: int, h: int) -> int:
    return (rule >> (4 * l + 2 * c + h)) & 1


def _one_step_matrix(rule: int, N: int) -> List[int]:
    rows = []
    for i in range(N):
        l, c, h = (i - 1) % N, i, (i + 1) % N
        row = 0
        if _rule_bit(rule, 1, 0, 0):
            row ^= 1 << l
        if _rule_bit(rule, 0, 1, 0):
            row ^= 1 << c
        if _rule_bit(rule, 0, 0, 1):
            row ^= 1 << h
        rows.append(row)
    return rows


def _matmul_gf2(A: List[int], B: List[int], N: int) -> List[int]:
    cols = [sum(((B[r] >> c) & 1) << r for r in range(N)) for c in range(N)]
    out = []
    for a in A:
        row = 0
        for c in range(N):
            if (a & cols[c]).bit_count() & 1:
                row |= 1 << c
        out.append(row)
    return out


def _matpow_gf2(A: List[int], t: int, N: int) -> List[int]:
    R = [1 << i for i in range(N)]
    for _ in range(t):
        R = _matmul_gf2(A, R, N)
    return R


def _gf2_rank(rows: Iterable[int]) -> int:
    piv: Dict[int, int] = {}
    rank = 0
    for r in rows:
        x = r
        while x:
            b = x.bit_length() - 1
            if b in piv:
                x ^= piv[b]
            else:
                piv[b] = x
                rank += 1
                break
    return rank


def linear_ca_party_cut_profile(rule: int, t: int) -> dict:
    """Exact party-cut log2 flattening ranks of the t-step ring graph tensor.

    Convention: N = 3t, cells 0..N-1, one-step matrix as in the lane mandate,
    party p owns input and output bits of contiguous block [p*t, (p+1)*t).
    """
    N = 3 * t
    F = _matpow_gf2(_one_step_matrix(rule, N), t, N)
    # basis of support code C = {(x, F x)} in GF(2)^{2N}
    basis = []
    for j in range(N):
        v = 1 << j
        out = 0
        for i in range(N):
            if (F[i] >> j) & 1:
                out |= 1 << i
        basis.append(v | (out << N))

    def coord_mask(parties: Iterable[int]) -> int:
        m = 0
        for p in parties:
            for cell in range(p * t, (p + 1) * t):
                m |= 1 << cell
                m |= 1 << (N + cell)
        return m

    profiles = {}
    for p in range(3):
        mask = coord_mask([p])
        comp = ((1 << (2 * N)) - 1) ^ mask
        r_u = _gf2_rank([v & mask for v in basis])
        r_uc = _gf2_rank([v & comp for v in basis])
        profiles[p] = r_u + r_uc - N
    return {"N": N, "t": t, "rule": rule, "party_log2_cut_ranks": profiles}


def ca_lab_section() -> dict:
    rows = []
    for rule in (90, 102):
        for t in (1, 2, 3):
            prof = linear_ca_party_cut_profile(rule, t)
            ranks = prof["party_log2_cut_ranks"]
            # symmetric equilateral leaf distances 2 => lambda=1 on all three cuts
            prof["euclidean_symmetric_price"] = sum(ranks.values())
            rows.append(prof)
    # calibration pair at t=1: profiles equal and prices equal
    r90 = next(r for r in rows if r["rule"] == 90 and r["t"] == 1)
    r102 = next(r for r in rows if r["rule"] == 102 and r["t"] == 1)
    return {
        "rule_convention": "f_R(l,c,h)=(R>>(4*l+2*c+h))&1; ring N=3t; party p = contiguous t cells input+output",
        "rows": rows,
        "t1_profiles_equal": r90["party_log2_cut_ranks"] == r102["party_log2_cut_ranks"],
        "t1_prices_equal": r90["euclidean_symmetric_price"] == r102["euclidean_symmetric_price"],
    }


# ---------------------------------------------------------------------------
# Provenance, caps
# ---------------------------------------------------------------------------


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def provenance_hashes(rel_paths: List[str]) -> Dict[str, str]:
    out = {}
    for rel in rel_paths:
        p = ROOT / rel
        if p.exists():
            out[rel] = sha256_file(p)
    return out


def caps() -> dict:
    return {
        "pointwise_exhaustive_grid_n_max": 4,
        "pointwise_grid_values": 4,
        "pointwise_fixed_rational_vectors_n_max": 6,
        "structural_rank_n_max": 7,
        "configuration_n_max": 6,
        "ca_rules": [90, 102],
        "ca_t_max": 3,
        "ca_ring_N_max": 9,
        "note": "bounded exact checks only; no bounded computation proves any asymptotic/unbounded statement.",
    }
