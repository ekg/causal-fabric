"""Exact-arithmetic core for the Round-17 Wave-9 audit lane
``round17_tcsf_audit`` (prefix ``R17TCSFA-``).

This module is an independent adversarial audit of the claimed
tri-colored-sum-free / Kleinberg frontier for the four-party tensors

    T_trivial = sum_{a,b in F_2^2} |a,b,a+b,a+b>,
    T_pauli   = sum_{a,b in F_2^2} (-1)^{a_1 b_2} |a,b,a+b,a+b>

and their tensor powers.  It is written from scratch; it never imports any
sibling lane.  All arithmetic is exact: Python ``int``, ``fractions.Fraction``,
exact GF(2) labels via bitwise xor, exact rational powers and integer
comparisons for entropy inequalities.  No floating point, randomness, wall
clock or third-party numerical library is used anywhere in this lane.
Bounded finite searches have a declared node cap and certify finite
statements only.

Bit convention (declared): a label x in {0,...,2^m-1} encodes an element of
F_2^m.  For tensor powers of T (n copies), m = 2n and the label is split into
n blocks of 2 bits, most significant block first.  In block j (0-indexed from
the most significant block) the two bits are (a_{j,1}, a_{j,2}) with a_{j,1}
the more significant bit.  The Pauli factor of block j is
(-1)^{a_{j,1} b_{j,2}}; the T_pauli^{x n} coefficient is the product over the
n blocks.  For n=1 this is a = 2 a_1 + a_2, b = 2 b_1 + b_2 and coefficient
(-1)^{a_1 b_2}.  Addition in F_2^m is bitwise xor.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations
from math import comb
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

Tensor = Dict[Tuple[int, int, int, int], int]

# Declared caps (finite certificates only)
SEARCH_NODE_CAP = 300000
BINOMIAL_CHECK_M_MAX = 80


# ---------------------------------------------------------------------------
# GF(2) labels, support and tensors
# ---------------------------------------------------------------------------


def pauli_sign(n: int, a: int, b: int) -> int:
    """Product of (-1)^{a_{j,1} b_{j,2}} over the n two-bit blocks."""
    parity = 0
    for j in range(n):
        shift = 2 * (n - 1 - j)
        parity ^= ((a >> (shift + 1)) & 1) & ((b >> shift) & 1)
    return -1 if parity else 1


def make_tensor(n: int, kind: str = "trivial") -> Tuple[Tensor, Tuple[int, ...]]:
    """Return (T_trivial or T_pauli)^{x n} on local dimensions 4^n.

    For n=0 the tensor is the scalar unit represented on local dimensions
    (1,1,1,1) with the single support coordinate (0,0,0,0) and coefficient 1.
    """
    if kind not in ("trivial", "pauli"):
        raise ValueError("kind must be 'trivial' or 'pauli'")
    m = 2 * n
    N = 1 << m
    T: Tensor = {}
    for a in range(N):
        for b in range(N):
            c = a ^ b
            key = (a, b, c, c)
            val = 1 if kind == "trivial" else pauli_sign(n, a, b)
            T[key] = T.get(key, 0) + val
    T = {k: v for k, v in T.items() if v != 0}
    return T, (N, N, N, N)


def tensor_square(T: Tensor, base_dim: int = 4) -> Tuple[Tensor, Tuple[int, ...]]:
    """Tensor square with pair labels first_copy * base_dim + second_copy."""
    out: Tensor = {}
    for k1, v1 in T.items():
        for k2, v2 in T.items():
            key = tuple(k1[i] * base_dim + k2[i] for i in range(4))
            out[key] = out.get(key, 0) + v1 * v2
    out = {k: v for k, v in out.items() if v != 0}
    d = base_dim * base_dim
    return out, (d, d, d, d)


def support_is_graph_form(n: int, T: Optional[Tensor] = None) -> Dict[str, Any]:
    """Verify support(T^{x n}) = {(a,b,a^b,a^b): a,b in F_2^{2n}} exactly."""
    if T is None:
        T, dims = make_tensor(n, "trivial")
    N = 1 << (2 * n)
    expected: Set[Tuple[int, int, int, int]] = set()
    for a in range(N):
        for b in range(N):
            c = a ^ b
            expected.add((a, b, c, c))
    actual = set(T.keys())
    return {
        "n": n,
        "local_dim": N,
        "expected_support_size": len(expected),
        "actual_support_size": len(actual),
        "support_equals_graph_form": bool(actual == expected),
        "all_coords_in_range": bool(
            all(0 <= x < N for coord in actual for x in coord)
        ),
    }


def coefficient_report(T: Tensor) -> Dict[str, Any]:
    counts: Dict[int, int] = {}
    for v in T.values():
        counts[v] = counts.get(v, 0) + 1
    return {
        "support_size": len(T),
        "coefficient_counts": {str(k): counts[k] for k in sorted(counts)},
        "all_coefficients_in_pm1": bool(all(v in (-1, 1) for v in T.values())),
        "all_coefficients_nonzero": bool(all(v != 0 for v in T.values())),
    }


# ---------------------------------------------------------------------------
# Exact flattening ranks and cut profiles
# ---------------------------------------------------------------------------


def flattening_rows(T: Tensor, dims: Sequence[int], mask: int) -> Dict[int, Dict[int, int]]:
    k = len(dims)
    left = [i for i in range(k) if (mask >> i) & 1]
    right = [i for i in range(k) if not ((mask >> i) & 1)]
    rows: Dict[int, Dict[int, int]] = {}
    for coord, coeff in T.items():
        li = 0
        for p in left:
            li = li * dims[p] + coord[p]
        ri = 0
        for p in right:
            ri = ri * dims[p] + coord[p]
        row = rows.setdefault(li, {})
        row[ri] = row.get(ri, 0) + coeff
    return rows


def sparse_rank_fraction(rows: Dict[int, Dict[int, int]]) -> int:
    """Exact rank over Q of a sparse matrix given as row -> {col: value}."""
    items: List[Dict[int, Fraction]] = []
    for _, row in sorted(rows.items()):
        cur = {c: Fraction(v) for c, v in row.items() if v != 0}
        if cur:
            items.append(cur)
    pivots: Dict[int, Dict[int, Fraction]] = {}
    rank = 0
    for row in items:
        cur = dict(row)
        while cur:
            col = min(cur)
            if col in pivots:
                fac = cur[col]
                prow = pivots[col]
                for cc, vv in prow.items():
                    nv = cur.get(cc, Fraction(0)) - fac * vv
                    if nv == 0:
                        cur.pop(cc, None)
                    else:
                        cur[cc] = nv
            else:
                pv = cur[col]
                cur = {cc: vv / pv for cc, vv in cur.items()}
                pivots[col] = cur
                rank += 1
                break
    return rank


def canonical_masks(k: int) -> List[int]:
    full = (1 << k) - 1
    return [m for m in range(1, full) if m & 1]


def cut_profile_exact(T: Tensor, dims: Sequence[int]) -> List[int]:
    return [
        sparse_rank_fraction(flattening_rows(T, dims, m))
        for m in canonical_masks(len(dims))
    ]


def profile_formula(n: int) -> List[int]:
    """Predicted profile in canonical mask order [1,3,5,7,9,11,13]:

    mask 1=A, 3=AB, 5=AC, 7=ABC, 9=AD, 11=ABD, 13=ACD.
    Ranks: singleton cuts and AB|CD give 4^n; AC|BD and AD|BC give 16^n.
    """
    return [4 ** n, 4 ** n, 16 ** n, 4 ** n, 16 ** n, 4 ** n, 4 ** n]


def min_singleton_cut_rank(T: Tensor, dims: Sequence[int]) -> int:
    singleton_masks = [1, 2, 4, 8]
    return min(
        sparse_rank_fraction(flattening_rows(T, dims, m))
        for m in singleton_masks
    )


def singleton_gram_report(T: Tensor, dims: Sequence[int]) -> Dict[str, Any]:
    """Exact singleton reduced Gram matrices of T (unnormalised)."""
    k = len(dims)
    out: Dict[str, Any] = {}
    for p in range(k):
        mask = 1 << p
        rows = flattening_rows(T, dims, mask)
        # Gram matrix entries G[r][r'] = sum_c M[r][c] M[r'][c]
        dim = dims[p]
        G = [[0] * dim for _ in range(dim)]
        for r, row in rows.items():
            for r2, row2 in rows.items():
                common = set(row) & set(row2)
                if common:
                    val = sum(row[c] * row2[c] for c in common)
                    G[r][r2] += val
        out["party_%d" % p] = {
            "matrix": G,
            "is_scalar_identity": bool(
                all(G[i][j] == (G[0][0] if i == j else 0)
                    for i in range(dim) for j in range(dim))
            ),
            "diagonal": [G[i][i] for i in range(dim)],
        }
    return out


def tensor_norm_sq(T: Tensor) -> int:
    return sum(v * v for v in T.values())


# ---------------------------------------------------------------------------
# Tri-colored sum-free sets: definitions, checks, boxes, search
# ---------------------------------------------------------------------------


def is_tcs(m: int, triples: Sequence[Tuple[int, int, int]]) -> bool:
    """Exact check of the tri-colored sum-free condition in F_2^m.

    Each triple (a,b,c) must satisfy a+b+c=0 (char 2, i.e. c=a^b), the
    projections onto each colour must be injective (perfect matching), and
    the only solution to a+b+c=0 in A x B x C must be the matched triples
    (Kleinberg Definition 1 / BCCGNU Definition 3.1).
    """
    N = 1 << m
    triples = list(triples)
    if any(not (0 <= a < N and 0 <= b < N and 0 <= c < N) for a, b, c in triples):
        return False
    if len({a for a, _, _ in triples}) != len(triples):
        return False
    if len({b for _, b, _ in triples}) != len(triples):
        return False
    if len({c for _, _, c in triples}) != len(triples):
        return False
    for a, b, c in triples:
        if (a ^ b) != c:
            return False
    A = {a for a, _, _ in triples}
    B = {b for _, b, _ in triples}
    C = {c for _, _, c in triples}
    M = set(triples)
    for a in A:
        for b in B:
            for c in C:
                if (a ^ b ^ c) == 0 and (a, b, c) not in M:
                    return False
    return True


def is_matching(inside_coords: Sequence[Tuple[int, ...]], r: int, k: int) -> bool:
    if len(inside_coords) != r:
        return False
    for leg in range(k):
        if len({coord[leg] for coord in inside_coords}) != r:
            return False
    return True


def box_certificate(T: Tensor, dims: Sequence[int],
                    subsets: Sequence[Sequence[int]]) -> Dict[str, Any]:
    """Exact monomial box certificate: inside support exactly r matching terms.

    The fourth (last) leg is rescaled by 1/coefficient at each distinct label.
    """
    k = len(dims)
    r = len(subsets[0])
    shape_ok = all(len(s) == r for s in subsets) and all(
        0 <= x < dims[i] for i, s in enumerate(subsets) for x in s
    )
    sets = [set(s) for s in subsets]
    inside: Dict[Tuple[int, int, int, int], int] = {}
    for coord, coeff in T.items():
        if all(coord[i] in sets[i] for i in range(k)):
            inside[coord] = coeff
    terms = sorted(inside.items())
    coords = [t[0] for t in terms]
    matching = bool(shape_ok and is_matching(coords, r, k))
    all_nonzero = all(v != 0 for _, v in terms)
    scaling: Dict[str, str] = {}
    exact_unit = False
    if matching and all_nonzero:
        for coord, coeff in terms:
            scaling[str(coord[k - 1])] = str(Fraction(1, 1) / Fraction(coeff))
        exact_unit = all(
            Fraction(coeff) * Fraction(1, 1) / Fraction(coeff) == 1
            for _, coeff in terms
        )
    return {
        "r": r,
        "shape_ok": bool(shape_ok),
        "inside_count": len(terms),
        "inside_terms": [[list(coord), coeff] for coord, coeff in terms],
        "matching": matching,
        "all_coefficients_nonzero": bool(all_nonzero),
        "certified": bool(matching and all_nonzero),
        "last_leg_scaling": scaling,
        "exact_unit_after_last_leg_scaling": bool(exact_unit),
        "C_equals_D": bool(subsets[2] == subsets[3]) if k == 4 else None,
    }


def subsets_from_triples(triples: Sequence[Tuple[int, int, int]]) -> List[List[int]]:
    A = sorted(a for a, _, _ in triples)
    B = sorted(b for _, b, _ in triples)
    C = sorted(c for _, _, c in triples)
    return [A, B, C, C]


def search_tcs(m: int, r: int, node_cap: int = SEARCH_NODE_CAP) -> Dict[str, Any]:
    """Exact bounded DFS for tri-colored sum-free sets of size r in F_2^m.

    Normalisation used (sound, possibly non-unique):
      * translation symmetry (a,b,c) -> (a+g, b+h, c+g+h) lets the first
        matched triple have a=0;
      * GL(m,2) acting simultaneously on all three colours lets a second
        matched a-value be mapped to 1.
    Remaining a-values are taken in increasing order from 2..N-1.  Every set
    has a representative in this search space, so an exhaustive zero-solution
    result at size r implies no set of size r exists; subset monotonicity then
    rules out all larger sizes.
    """
    N = 1 << m
    nodes = 0
    sols: List[Tuple[Tuple[int, int, int], ...]] = []

    def rec(pairs: List[Tuple[int, int, int]], Amask: int, Bmask: int,
            Cmask: int, Offmask: int, next_a: int) -> None:
        nonlocal nodes
        nodes += 1
        if nodes > node_cap:
            return
        if len(pairs) == r:
            sols.append(tuple(pairs))
            return
        if len(pairs) == 0:
            cand_a: Tuple[int, ...] = (0,)
        elif len(pairs) == 1:
            cand_a = (1,) if N > 1 else ()
        else:
            cand_a = tuple(a for a in range(next_a, N) if not (Amask >> a) & 1)
        for a in cand_a:
            for b in range(N):
                if (Bmask >> b) & 1:
                    continue
                c = a ^ b
                if ((Cmask >> c) & 1) or ((Offmask >> c) & 1):
                    continue
                new_off = 0
                ok = True
                for (aa, bb, _cc) in pairs:
                    s1 = a ^ bb
                    s2 = aa ^ b
                    if (s1 == c or s2 == c
                            or ((Cmask >> s1) & 1) or ((Cmask >> s2) & 1)):
                        ok = False
                        break
                    new_off |= (1 << s1) | (1 << s2)
                if not ok:
                    continue
                pairs.append((a, b, c))
                rec(pairs, Amask | (1 << a), Bmask | (1 << b),
                    Cmask | (1 << c), Offmask | new_off, a + 1)
                pairs.pop()
                if nodes > node_cap:
                    return

    rec([], 0, 0, 0, 0, 0)
    witness = [list(t) for t in sols[0]] if sols else None
    return {
        "m": m,
        "r": r,
        "nodes": nodes,
        "node_cap": node_cap,
        "node_cap_hit": bool(nodes > node_cap),
        "exhaustive": bool(nodes <= node_cap),
        "num_solutions_normalised": len(sols),
        "witness": witness,
        "witness_valid": bool(witness is not None and is_tcs(m, [tuple(x) for x in witness])),
    }


# ---------------------------------------------------------------------------
# Declared box witnesses and counterexample certificates
# ---------------------------------------------------------------------------

N1_BOX_TRIPLES = [(0, 0, 0), (1, 2, 3)]  # in F_2^2: <2>_4 <= T
N2_BOX_TRIPLES = [
    (0, 0, 0), (1, 2, 3), (4, 8, 12),
    (6, 11, 13), (9, 14, 7), (10, 15, 5),
]  # in F_2^4, first witness of search_tcs(4,6); <6>_4 <= T^{x2}
COMMITTED_N2_BOX_TRIPLES = [
    (0, 0, 0), (1, 6, 7), (2, 9, 11),
    (4, 14, 10), (8, 13, 5), (15, 12, 3),
]  # committed Wave-8 box, independently re-certified here


def repeated_label_gauge_obstruction() -> Dict[str, Any]:
    """Two T_pauli terms sharing a c-value cannot be gauge-fixed on the D leg.

    Terms (2,1,3) and (0,3,3) have distinct a-values {2,0}, distinct b-values
    {1,3}, but repeated c=3.  Their Pauli signs are -1 and +1 respectively,
    so no single scaling of the D-leg basis vector at label 3 can make both
    coefficients +1.  Such a selection is not a diagonal matching.
    """
    t1 = (2, 1, 3)
    t2 = (0, 3, 3)
    s1 = pauli_sign(1, t1[0], t1[1])
    s2 = pauli_sign(1, t2[0], t2[1])
    coeffs = [s1, s2]
    can_gauge = []
    for lam in (1, -1):
        can_gauge.append(all(s * lam == 1 for s in coeffs))
    return {
        "terms": [list(t1), list(t2)],
        "a_values": [t1[0], t2[0]],
        "b_values": [t1[1], t2[1]],
        "c_values": [t1[2], t2[2]],
        "a_distinct": bool(len({t1[0], t2[0]}) == 2),
        "b_distinct": bool(len({t1[1], t2[1]}) == 2),
        "c_distinct": bool(len({t1[2], t2[2]}) == 2),
        "pauli_coefficients": coeffs,
        "shared_D_label": t1[2] == t2[2],
        "single_D_leg_scaling_exists": bool(any(can_gauge)),
        "is_matching": bool(is_tcs(2, [t1, t2])),
    }


def extra_terms_box_counterexample() -> Dict[str, Any]:
    """Box with extra off-diagonal support terms (n=1, A=B=C=D={0,1})."""
    T, dims = make_tensor(1, "trivial")
    subsets = [[0, 1], [0, 1], [0, 1], [0, 1]]
    cert = box_certificate(T, dims, subsets)
    return {
        "subsets": subsets,
        "r": cert["r"],
        "inside_count": cert["inside_count"],
        "inside_terms": cert["inside_terms"],
        "matching": cert["matching"],
        "certified": cert["certified"],
        "explanation": (
            "Inside support has 4 terms: (0,0,0,0),(0,1,1,1),(1,0,1,1),(1,1,0,0) "
            "with repeated projections on each leg.  Monomial local maps are "
            "injective on every leg, so distinct support terms map to distinct "
            "output coordinates; extra off-diagonal terms cannot cancel."
        ),
    }


def equivalence_check_n1() -> List[Dict[str, Any]]:
    """Exhaustive finite check of TCS <-> monomial box equivalence for n=1.

    F_2^2: all r-subsets of the 16 support triples are compared with all
    coordinate boxes A x B x C x D (D=C) of size r.
    """
    m = 2
    N = 4
    support = [(a, b, a ^ b) for a in range(N) for b in range(N)]
    rows: List[Dict[str, Any]] = []
    for r in (1, 2, 3, 4):
        tcs_sets: Set[Tuple[Tuple[int, int, int], ...]] = set()
        for combi in combinations(support, r):
            if is_tcs(m, combi):
                tcs_sets.add(tuple(sorted(combi)))
        box_sets: Set[Tuple[Tuple[int, int, int], ...]] = set()
        for A in combinations(range(N), r):
            Aset = set(A)
            for B in combinations(range(N), r):
                Bset = set(B)
                for C in combinations(range(N), r):
                    Cset = set(C)
                    inside = []
                    for a in A:
                        for b in B:
                            c = a ^ b
                            if c in Cset:
                                inside.append((a, b, c))
                    if len(inside) != r:
                        continue
                    if (len({x[0] for x in inside}) != r
                            or len({x[1] for x in inside}) != r
                            or len({x[2] for x in inside}) != r):
                        continue
                    box_sets.add(tuple(sorted(inside)))
        rows.append({
            "r": r,
            "num_tcs_subsets": len(tcs_sets),
            "num_valid_boxes": len(box_sets),
            "sets_equal": bool(tcs_sets == box_sets),
        })
    return rows


def subset_monotonicity_witness() -> Dict[str, Any]:
    """Deleting matched triples from a TCS set preserves the TCS property."""
    full = [tuple(x) for x in N2_BOX_TRIPLES]
    checks = []
    for keep in (1, 2, 3, 4, 5, 6):
        sub = full[:keep]
        checks.append({"size": keep, "is_tcs": bool(is_tcs(4, sub))})
    return {"full_is_tcs": bool(is_tcs(4, full)), "prefixes": checks}


# ---------------------------------------------------------------------------
# Exact arithmetic: H_2(1/3), 9/2^(4/3), comparisons, binomial entropy
# ---------------------------------------------------------------------------


def arithmetic_report() -> Dict[str, Any]:
    """Exact algebraic identities and inequalities for 2^{2 H_2(1/3)}."""
    # x = 2^{2 H_2(1/3)} = 3^2 / 2^{4/3}; x^3 = 729/16.
    x3_num, x3_den = 729, 16
    # exact comparisons via powers
    cmp_4 = {"x3_vs_64": [x3_num, 64 * x3_den], "x_lt_4": bool(x3_num < 64 * x3_den)}
    cmp_3 = {"x3_vs_27": [x3_num, 27 * x3_den], "x_gt_3": bool(x3_num > 27 * x3_den)}
    # vs 5/2: x^3 vs 125/8 -> 729/16 vs 250/16
    cmp_52 = {"x3_vs_125_8": [x3_num, 250], "x_gt_5_2": bool(x3_num > 250)}
    # vs sqrt(5): x^6 vs 125
    x6_num, x6_den = x3_num ** 2, x3_den ** 2
    cmp_sqrt5 = {"x6_vs_125": [x6_num, 125 * x6_den],
                 "x_gt_sqrt5": bool(x6_num > 125 * x6_den)}
    # vs sqrt(6): x^6 vs 216
    cmp_sqrt6 = {"x6_vs_216": [x6_num, 216 * x6_den],
                 "x_gt_sqrt6": bool(x6_num > 216 * x6_den)}
    # rational bracket with denominator 10^6
    scale = 10 ** 6
    lo, hi = 3571652, 3571653
    lo_ok = 16 * lo ** 3 < 729 * scale ** 3
    hi_ok = 16 * hi ** 3 > 729 * scale ** 3
    return {
        "H2_1_3_exact": "log_2 3 - 2/3",
        "two_power_H2_exact": "3 / 2^(2/3)",
        "two_power_2H2_exact": "9 / 2^(4/3)",
        "cube_exact": "729/16",
        "cube_identity_9pow3_over_2pow4": bool(9 ** 3 == 729 and 2 ** 4 == 16),
        "strassen_theta_q2_exact": "3 / 2^(2/3) = 2^{H_2(1/3)}",
        "J_2_exact": "3 / 2^(5/3)",
        "qJ_at_q2_equals_theta": "2 * (3/2^(5/3)) = 3/2^(2/3)",
        "comparisons": {
            "x_gt_3": cmp_3,
            "x_lt_4": cmp_4,
            "x_gt_5_2": cmp_52,
            "x_gt_sqrt5": cmp_sqrt5,
            "x_gt_sqrt6": cmp_sqrt6,
        },
        "decimal_string_nonevidence": "3.571652...",
        "rational_bracket": {
            "lower": "%d/%d" % (lo, scale),
            "upper": "%d/%d" % (hi, scale),
            "lower_ok": bool(lo_ok),
            "upper_ok": bool(hi_ok),
            "comparison_integers": {
                "lo_cube_lhs": 16 * lo ** 3,
                "rhs": 729 * scale ** 3,
                "hi_cube_lhs": 16 * hi ** 3,
            },
        },
    }


def binomial_entropy_report() -> Dict[str, Any]:
    """Exact integer form of C(m,k) <= 2^{m H_2(k/m)} <= (m+1) C(m,k).

    For 0<p<1, C(m, pm) <= 2^{m H_2(p)} <= (m+1) C(m, pm) is checked
    exactly via C(m,k) k^k (m-k)^{m-k} <= m^m and
    (m+1) C(m,k) k^k (m-k)^{m-k} >= m^m.  Finitely verified for m <= 80;
    the general inequalities are elementary for all m.
    """
    upper_failures: List[List[int]] = []
    lower_failures: List[List[int]] = []
    pairs_checked = 0
    for m in range(0, BINOMIAL_CHECK_M_MAX + 1):
        for k in range(0, m + 1):
            pairs_checked += 1
            if m == 0:
                continue
            kk = pow(k, k) if k > 0 else 1
            mm = pow(m - k, m - k) if (m - k) > 0 else 1
            lhs_u = comb(m, k) * kk * mm
            rhs = pow(m, m)
            if lhs_u > rhs:
                upper_failures.append([m, k])
            lhs_l = (m + 1) * comb(m, k) * kk * mm
            if lhs_l < rhs:
                lower_failures.append([m, k])
    # exact checks at m=30,60 with 2^{m H2(1/3)} = 3^m / 2^{2m/3}
    exponent_checks = []
    for m in (30, 60):
        k = m // 3
        e = 2 * m // 3
        two_power = pow(3, m)
        scaled = comb(m, k) * (1 << e)
        exponent_checks.append({
            "m": m, "k": k, "two_exp_den": e,
            "upper_ok": bool(scaled <= two_power),
            "lower_ok": bool((m + 1) * scaled >= two_power),
            "C_2pow_cmp_3pow": [scaled, two_power],
        })
    return {
        "m_max": BINOMIAL_CHECK_M_MAX,
        "pairs_checked": pairs_checked,
        "upper_bound_failures": upper_failures,
        "lower_bound_failures": lower_failures,
        "all_exact_checks_passed": bool(not upper_failures and not lower_failures),
        "rate_squeeze": (
            "2^{m H_2(floor(m/3)/m)}/(m+1) <= C(m,floor(m/3)) <= "
            "2^{m H_2(floor(m/3)/m)} and H_2 continuous imply "
            "C(m,floor(m/3))^{1/m} -> 2^{H_2(1/3)}"
        ),
        "specific_exponent_checks": exponent_checks,
    }


def kleinberg_bound_report() -> Dict[str, Any]:
    """Exact finite table and sanity checks for Kleinberg's bounds."""
    table = []
    for m in range(0, 13):
        val = 6 * comb(m, m // 3)
        table.append({
            "m": m,
            "floor_m_over_3": m // 3,
            "six_binom": val,
            "two_pow_m": 1 << m,
            "below_trivial": bool(val < (1 << m)),
        })
    first_below = None
    for m in range(0, BINOMIAL_CHECK_M_MAX + 1):
        if 6 * comb(m, m // 3) < (1 << m):
            first_below = m
            break
    # known exact maxima M(0..4) compared to 6 C(m, floor m/3)
    known = {0: 1, 1: 1, 2: 2, 3: 2, 4: 6}
    known_ok = {str(m): bool(v <= 6 * comb(m, m // 3)) for m, v in known.items()}
    return {
        "upper_bound_statement": "|TCS in F_2^m| <= 6 C(m, floor(m/3))",
        "lower_bound_statement": (
            "for all sufficiently large m: |TCS| > C(m,floor(m/3)) * "
            "2^{-sqrt(16 m/3)} (proved for 3|m, padded otherwise)"
        ),
        "table_m_0_12": table,
        "first_m_with_six_binom_below_2powm": first_below,
        "known_maxima": {str(k): v for k, v in known.items()},
        "known_maxima_satisfy_upper_bound": known_ok,
        "all_known_satisfy": bool(all(known_ok.values())),
    }
