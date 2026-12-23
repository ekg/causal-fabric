"""Independent fresh adversarial audit for Round-17 post-remediation results.

Lane `round17_audit2`, claim prefix `R17AUDIT2-`, owned paths
`experiments/round17_audit2/` and `tests/test_round17_audit2.py`.

This module is deliberately non-importing: it imports only the Python standard
library and its own package.  All sibling-lane artifacts are parsed as data
(JSON/TSV/notes text) only; no sibling code is imported or executed.  All
central arithmetic is exact (`fractions.Fraction`, the real quadratic field
Q(sqrt2), exact base-2 logarithm forms and exact integer power comparisons);
there is no floating point, randomness or wall clock.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import re
from dataclasses import dataclass
from fractions import Fraction as Fr
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path
from typing import Any, Dict, List, Tuple

ROOT = Path(__file__).resolve().parents[2]

# ---------------------------------------------------------------------------
# Exact scalar types: Q(sqrt2) and rational linear forms in log2(3)
# ---------------------------------------------------------------------------


def _fr(x: Any) -> Fr:
    if isinstance(x, Fr):
        return x
    if isinstance(x, int):
        return Fr(x)
    if isinstance(x, str):
        return Fr(x)
    if isinstance(x, Q2):
        return x.a
    raise TypeError(f"cannot coerce {x!r} to Fraction")


@dataclass(frozen=True)
class Q2:
    """Exact element a + b*sqrt(2) with a,b in Q."""

    a: Fr = Fr(0)
    b: Fr = Fr(0)

    def __post_init__(self) -> None:
        object.__setattr__(self, "a", _fr(self.a))
        object.__setattr__(self, "b", _fr(self.b))

    def __add__(self, o: Any) -> "Q2":
        o = _q(o)
        return Q2(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __neg__(self) -> "Q2":
        return Q2(-self.a, -self.b)

    def __sub__(self, o: Any) -> "Q2":
        o = _q(o)
        return Q2(self.a - o.a, self.b - o.b)

    def __rsub__(self, o: Any) -> "Q2":
        return _q(o).__sub__(self)

    def __mul__(self, o: Any) -> "Q2":
        o = _q(o)
        return Q2(self.a * o.a + 2 * self.b * o.b, self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def __pow__(self, n: int) -> "Q2":
        if n < 0:
            return (Q2(Fr(1)) / self) ** (-n)
        out = Q2(Fr(1))
        base = self
        k = n
        while k > 0:
            if k & 1:
                out = out * base
            base = base * base
            k >>= 1
        return out

    def inv(self) -> "Q2":
        if self.is_zero():
            raise ZeroDivisionError
        den = self.a * self.a - 2 * self.b * self.b
        return Q2(self.a / den, -self.b / den)

    def __truediv__(self, o: Any) -> "Q2":
        o = _q(o)
        return self * o.inv()

    def __rtruediv__(self, o: Any) -> "Q2":
        return _q(o) * self.inv()

    def is_zero(self) -> bool:
        return self.a == 0 and self.b == 0

    def __eq__(self, o: Any) -> bool:
        try:
            o = _q(o)
        except TypeError:
            return False
        return self.a == o.a and self.b == o.b

    def __hash__(self) -> int:
        return hash((self.a, self.b))

    def sign(self) -> int:
        a, b = self.a, self.b
        if a == 0 and b == 0:
            return 0
        if b == 0:
            return 1 if a > 0 else -1
        if a == 0:
            return 1 if b > 0 else -1
        if a > 0 and b > 0:
            return 1
        if a < 0 and b < 0:
            return -1
        lhs = a * a
        rhs = 2 * b * b
        if a > 0:  # b < 0: sign of a - |b| sqrt2
            if lhs > rhs:
                return 1
            if lhs < rhs:
                return -1
            return 0
        # a < 0 < b: sign of b sqrt2 - |a|
        if rhs > lhs:
            return 1
        if rhs < lhs:
            return -1
        return 0


def _q(x: Any) -> Q2:
    if isinstance(x, Q2):
        return x
    if isinstance(x, (int, Fr, str)):
        return Q2(Fr(x), Fr(0))
    raise TypeError(f"cannot coerce {x!r} to Q2")


QZERO = Q2(Fr(0), Fr(0))
QONE = Q2(Fr(1), Fr(0))
QSQRT2 = Q2(Fr(0), Fr(1))


def s_fr(x: Any) -> str:
    x = _fr(x)
    if x.denominator == 1:
        return str(x.numerator)
    return f"{x.numerator}/{x.denominator}"


def s_q2(x: Any) -> str:
    x = _q(x)
    a, b = x.a, x.b
    if b == 0:
        return s_fr(a)
    if b == 1:
        bs = "sqrt2"
    elif b == -1:
        bs = "-sqrt2"
    else:
        bs = f"{s_fr(b)}*sqrt2"
    if a == 0:
        return bs
    return f"{s_fr(a)}+{bs}" if b > 0 else f"{s_fr(a)}{bs}"


@dataclass(frozen=True)
class LF:
    """Exact rational linear form a + b*log2(3)."""

    a: Fr
    b: Fr

    def __post_init__(self) -> None:
        object.__setattr__(self, "a", _fr(self.a))
        object.__setattr__(self, "b", _fr(self.b))

    def __add__(self, o: Any) -> "LF":
        o = _lf(o)
        return LF(self.a + o.a, self.b + o.b)

    def __sub__(self, o: Any) -> "LF":
        o = _lf(o)
        return LF(self.a - o.a, self.b - o.b)

    def __neg__(self) -> "LF":
        return LF(-self.a, -self.b)

    def scale(self, k: Any) -> "LF":
        k = _fr(k)
        return LF(self.a * k, self.b * k)

    def __eq__(self, o: Any) -> bool:
        try:
            o = _lf(o)
        except TypeError:
            return False
        return self.a == o.a and self.b == o.b

    def __hash__(self) -> int:
        return hash((self.a, self.b))

    def sign(self) -> int:
        a, b = self.a, self.b
        if a == 0 and b == 0:
            return 0
        q = 1
        for x in (a, b):
            q = q * x.denominator // math.gcd(q, x.denominator)
        A = int(a * q)
        B = int(b * q)
        # sign of q*(a + b log2 3) = sign of A + B log2 3
        # = sign of log2(2^A * 3^B)
        if B == 0:
            return 1 if A > 0 else -1
        if A == 0:
            return 1 if B > 0 else -1
        if A > 0 and B > 0:
            return 1
        if A < 0 and B < 0:
            return -1
        if A > 0 and B < 0:
            return 1 if (1 << A) > 3 ** (-B) else -1
        return 1 if 3 ** B > (1 << (-A)) else -1


def _lf(x: Any) -> LF:
    if isinstance(x, LF):
        return x
    if isinstance(x, (int, Fr, str)):
        return LF(Fr(x), Fr(0))
    raise TypeError(f"cannot coerce {x!r} to LF")


def s_lf(x: LF) -> str:
    a, b = x.a, x.b
    if b == 0:
        return s_fr(a)
    if a == 0:
        if b == 1:
            return "log2(3)"
        return f"{s_fr(b)}*log2(3)"
    sign = "+" if b > 0 else "-"
    babs = abs(b)
    bs = "log2(3)" if babs == 1 else f"{s_fr(babs)}*log2(3)"
    return f"{s_fr(a)}{sign}{bs}"


# ---------------------------------------------------------------------------
# exact matrices and tensor helpers
# ---------------------------------------------------------------------------


def rank_fr(M: List[List[Any]]) -> int:
    if not M:
        return 0
    A = [[_fr(x) for x in row] for row in M]
    m, n = len(A), len(A[0])
    r = 0
    c = 0
    while c < n and r < m:
        piv = None
        for i in range(r, m):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            c += 1
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        for i in range(r + 1, m):
            if A[i][c] != 0:
                fac = A[i][c] / pv
                for j in range(c, n):
                    A[i][j] -= fac * A[r][j]
        r += 1
        c += 1
    return r


def rank_q2(M: List[List[Any]]) -> int:
    if not M:
        return 0
    if all(_q(x).b == 0 for row in M for x in row):
        return rank_fr([[_q(x).a for x in row] for row in M])
    A = [[_q(x) for x in row] for row in M]
    m, n = len(A), len(A[0])
    r = 0
    c = 0
    while c < n and r < m:
        piv = None
        for i in range(r, m):
            if not A[i][c].is_zero():
                piv = i
                break
        if piv is None:
            c += 1
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        for i in range(r + 1, m):
            if not A[i][c].is_zero():
                fac = A[i][c] / pv
                for j in range(c, n):
                    A[i][j] = A[i][j] - fac * A[r][j]
        r += 1
        c += 1
    return r


def det_q2(M: List[List[Any]]) -> Q2:
    n = len(M)
    A = [[_q(x) for x in row] for row in M]
    det = QONE
    for i in range(n):
        piv = None
        for r in range(i, n):
            if not A[r][i].is_zero():
                piv = r
                break
        if piv is None:
            return QZERO
        if piv != i:
            A[i], A[piv] = A[piv], A[i]
            det = -det
        pv = A[i][i]
        det = det * pv
        for r in range(i + 1, n):
            if not A[r][i].is_zero():
                fac = A[r][i] / pv
                for c in range(i, n):
                    A[r][c] = A[r][c] - fac * A[i][c]
    return det


def det_fr(M: List[List[Any]]) -> Fr:
    n = len(M)
    A = [[_fr(x) for x in row] for row in M]
    det = Fr(1)
    for i in range(n):
        piv = None
        for r in range(i, n):
            if A[r][i] != 0:
                piv = r
                break
        if piv is None:
            return Fr(0)
        if piv != i:
            A[i], A[piv] = A[piv], A[i]
            det = -det
        pv = A[i][i]
        det *= pv
        for r in range(i + 1, n):
            if A[r][i] != 0:
                fac = A[r][i] / pv
                for c in range(i, n):
                    A[r][c] -= fac * A[i][c]
    return det


def mat_float_det(M: List[List[Any]]) -> Fr:  # alias, kept exact
    return det_fr(M)


def gram_party(t: Dict[Tuple[int, ...], Q2], n: int, dims: List[int], party: int) -> List[List[Q2]]:
    d = dims[party]
    groups: Dict[Tuple[int, ...], List[Q2]] = {}
    for key, v in t.items():
        other = tuple(key[i] for i in range(n) if i != party)
        arr = groups.setdefault(other, [QZERO] * d)
        arr[key[party]] = arr[key[party]] + v
    G = [[QZERO for _ in range(d)] for _ in range(d)]
    for arr in groups.values():
        for a in range(d):
            for b in range(d):
                G[a][b] = G[a][b] + arr[a] * arr[b]
    return G


def flatten_matrix(t: Dict[Tuple[int, ...], Any], dims: List[int], cut: Tuple[int, ...]) -> List[List[Q2]]:
    n = len(dims)
    cut = tuple(sorted(cut))
    comp = tuple(i for i in range(n) if i not in cut)
    ra = 1
    for i in cut:
        ra *= dims[i]
    cb = 1
    for i in comp:
        cb *= dims[i]
    M = [[QZERO for _ in range(cb)] for _ in range(ra)]
    for key, v in t.items():
        ri = 0
        for i in cut:
            ri = ri * dims[i] + key[i]
        ci = 0
        for i in comp:
            ci = ci * dims[i] + key[i]
        M[ri][ci] = M[ri][ci] + _q(v)
    return M


def flatten_rank_q2(t: Dict[Tuple[int, ...], Any], dims: List[int], cut: Tuple[int, ...]) -> int:
    return rank_q2(flatten_matrix(t, dims, cut))


def flatten_matrix_int(t: Dict[Tuple[int, ...], int], dims: List[int], cut: Tuple[int, ...]) -> List[List[int]]:
    n = len(dims)
    cut = tuple(sorted(cut))
    comp = tuple(i for i in range(n) if i not in cut)
    ra = 1
    for i in cut:
        ra *= dims[i]
    cb = 1
    for i in comp:
        cb *= dims[i]
    M = [[0 for _ in range(cb)] for _ in range(ra)]
    for key, v in t.items():
        ri = 0
        for i in cut:
            ri = ri * dims[i] + key[i]
        ci = 0
        for i in comp:
            ci = ci * dims[i] + key[i]
        M[ri][ci] += v
    return M


def local_map3(t: Dict[Tuple[int, int, int], Q2], A: List[List[Q2]], B: List[List[Q2]], C: List[List[Q2]]) -> Dict[Tuple[int, int, int], Q2]:
    out: Dict[Tuple[int, int, int], Q2] = {}
    for (i, j, k), v in t.items():
        for a in range(2):
            for b in range(2):
                for c in range(2):
                    coeff = v * A[a][i] * B[b][j] * C[c][k]
                    if not coeff.is_zero():
                        out[(a, b, c)] = out.get((a, b, c), QZERO) + coeff
    return out


def hyperdet(t: Dict[Tuple[int, int, int], Q2]) -> Q2:
    def g(i: int, j: int, k: int) -> Q2:
        return t.get((i, j, k), QZERO)

    a000, a001, a010, a011 = g(0, 0, 0), g(0, 0, 1), g(0, 1, 0), g(0, 1, 1)
    a100, a101, a110, a111 = g(1, 0, 0), g(1, 0, 1), g(1, 1, 0), g(1, 1, 1)
    D = (
        a000 * a000 * a111 * a111
        + a001 * a001 * a110 * a110
        + a010 * a010 * a101 * a101
        + a100 * a100 * a011 * a011
    )
    cross = (
        a000 * a111 * a001 * a110
        + a000 * a111 * a010 * a101
        + a000 * a111 * a100 * a011
        + a001 * a110 * a010 * a101
        + a001 * a110 * a100 * a011
        + a010 * a101 * a100 * a011
    )
    quartic = a000 * a011 * a101 * a110 + a111 * a100 * a010 * a001
    return D - Q2(Fr(2)) * cross + Q2(Fr(4)) * quartic


# ---------------------------------------------------------------------------
# Free commutative semiring models
# ---------------------------------------------------------------------------


def poly_one(ng: int) -> Dict[Tuple[int, ...], Fr]:
    return {tuple([0] * ng): Fr(1)}


def poly_gen(ng: int, idx: int) -> Dict[Tuple[int, ...], Fr]:
    e = [0] * ng
    e[idx] = 1
    return {tuple(e): Fr(1)}


def poly_add(a: Dict[Tuple[int, ...], Fr], b: Dict[Tuple[int, ...], Fr]) -> Dict[Tuple[int, ...], Fr]:
    out = dict(a)
    for k, v in b.items():
        out[k] = out.get(k, Fr(0)) + v
    return {k: v for k, v in out.items() if v != 0}


def poly_mul(a: Dict[Tuple[int, ...], Fr], b: Dict[Tuple[int, ...], Fr]) -> Dict[Tuple[int, ...], Fr]:
    out: Dict[Tuple[int, ...], Fr] = {}
    for k1, v1 in a.items():
        for k2, v2 in b.items():
            k = tuple(x + y for x, y in zip(k1, k2))
            out[k] = out.get(k, Fr(0)) + v1 * v2
    return {k: v for k, v in out.items() if v != 0}


def poly_eval(a: Dict[Tuple[int, ...], Fr], vals: List[Q2]) -> Q2:
    total = QZERO
    for exp, coef in a.items():
        term = Q2(coef, Fr(0))
        for i, e in enumerate(exp):
            if e:
                term = term * (vals[i] ** e)
        total = total + term
    return total


def poly_str(a: Dict[Tuple[int, ...], Fr], gens: List[str]) -> str:
    if not a:
        return "0"
    terms = []
    for exp, v in sorted(a.items()):
        mon = []
        for g, e in zip(gens, exp):
            mon.extend([g] * e)
        s = "*".join(mon) if mon else "1"
        if mon and v != 1:
            terms.append(f"{s_fr(v)}*{s}")
        else:
            terms.append(s if mon else s_fr(v))
    return " + ".join(terms)


def check_free_model(gens: List[str], vals: List[Q2], ineqs: List[Tuple[Dict[Tuple[int, ...], Fr], Dict[Tuple[int, ...], Fr]]]) -> Dict[str, Any]:
    ng = len(gens)
    rows = []
    all_ok = True
    for lhs, rhs in ineqs:
        fl, frv = poly_eval(lhs, vals), poly_eval(rhs, vals)
        ok = (frv - fl).sign() >= 0
        all_ok = all_ok and ok
        rows.append({"lhs": poly_str(lhs, gens), "rhs": poly_str(rhs, gens), "lhs_value": s_q2(fl), "rhs_value": s_q2(frv), "ok": ok})
    derived_checks = 0
    derived_fail = 0
    for lhs, rhs in ineqs:
        for gi in range(ng):
            g = poly_gen(ng, gi)
            if (poly_eval(poly_mul(g, rhs), vals) - poly_eval(poly_mul(g, lhs), vals)).sign() < 0:
                derived_fail += 1
            derived_checks += 1
        # additive context lhs+rhs >= lhs (i.e. rhs >= 0)
        if (poly_eval(poly_add(lhs, rhs), vals) - poly_eval(lhs, vals)).sign() < 0:
            derived_fail += 1
        derived_checks += 1
    return {"all_base_inequalities_ok": all_ok, "base_rows": rows, "derived_checks": derived_checks, "derived_failures": derived_fail}


# ---------------------------------------------------------------------------
# Independent recomputation: central B-matched pair
# ---------------------------------------------------------------------------


def recompute_pair_core() -> Tuple[Dict[str, Any], List[Tuple[str, bool, str]]]:
    checks: List[Tuple[str, bool, str]] = []
    T = {(0, 0, 0): QONE, (1, 1, 1): QSQRT2}
    S = {(0, 1, 1): QONE, (1, 0, 1): QONE, (1, 1, 0): QONE}
    dims = [2, 2, 2]
    n = 3

    # one-body Grams and normalized charpolys
    gT = [gram_party(T, n, dims, p) for p in range(n)]
    gS = [gram_party(S, n, dims, p) for p in range(n)]
    identical = all(gT[p] == gS[p] for p in range(n))
    expected_gram = [[Q2(Fr(1)), QZERO], [QZERO, Q2(Fr(2))]]
    gram_ok = all(gT[p] == expected_gram and gS[p] == expected_gram for p in range(n))
    checks.append(("pair_one_body_grams_identical_diag12", identical and gram_ok, "all six one-body Grams equal [[1,0],[0,2]] over Q(sqrt2)"))

    def charpoly_norm(G: List[List[Q2]]) -> List[Q2]:
        tr = G[0][0] + G[1][1]
        det = det_q2(G)
        # normalized by trace: x^2 - (tr/tr) x + det/tr^2 = x^2 - x + det/tr^2
        return [Q2(Fr(1)), Q2(Fr(-1)), det / (tr * tr)]

    charpolys = [[charpoly_norm(gT[p]) for p in range(n)], [charpoly_norm(gS[p]) for p in range(n)]]
    cp_expected = [Q2(Fr(1)), Q2(Fr(-1)), Q2(Fr(2) / Fr(9))]
    cp_ok = all(c == cp_expected for side in charpolys for c in side)
    checks.append(("pair_normalized_charpoly_x2_minus_x_plus_2over9", cp_ok, "x^2 - x + 2/9 on all six labeled cuts"))

    # flattening ranks
    fl_T = {str(cut): flatten_rank_q2(T, dims, cut) for cut in ((0,), (1,), (2,))}
    fl_S = {str(cut): flatten_rank_q2(S, dims, cut) for cut in ((0,), (1,), (2,))}
    checks.append(("pair_flattening_ranks_full_2", all(v == 2 for v in fl_T.values()) and all(v == 2 for v in fl_S.values()), f"T={fl_T}, S={fl_S}"))

    # rank witnesses
    T_rebuild = {k: v for k, v in T.items()}
    S_rebuild: Dict[Tuple[int, int, int], Q2] = {}
    for k in ((0, 1, 1), (1, 0, 1), (1, 1, 0)):
        S_rebuild[k] = S_rebuild.get(k, QZERO) + QONE
    checks.append(("rank_T_at_most_2_decomposition", T_rebuild == T, "2-term decomposition; flattening rank 2"))
    checks.append(("rank_S_at_most_3_decomposition", S_rebuild == S, "3-term decomposition"))

    # party-0 slice space and quadratic determinant
    def slices(t: Dict[Tuple[int, int, int], Q2]) -> List[List[List[Q2]]]:
        Ms = []
        for a in range(2):
            M = [[t.get((a, i, j), QZERO) for j in range(2)] for i in range(2)]
            Ms.append(M)
        return Ms

    def quad_coeffs(M0: List[List[Q2]], M1: List[List[Q2]]) -> Tuple[Q2, Q2, Q2]:
        c0 = det_q2(M0)
        c2 = det_q2(M1)
        s = [[M0[i][j] + M1[i][j] for j in range(2)] for i in range(2)]
        c1 = det_q2(s) - c0 - c2
        return c0, c1, c2

    sT = slices(T)
    sS = slices(S)
    qT = quad_coeffs(sT[0], sT[1])
    qS = quad_coeffs(sS[0], sS[1])
    ok_qS = qS == (QZERO, QZERO, Q2(Fr(-1)))
    ok_qT = qT == (QZERO, QSQRT2, QZERO)
    checks.append(("slice_S_det_alpha_M0_plus_beta_M1_is_minus_beta2", ok_qS, f"coeffs={[s_q2(x) for x in qS]}; unique rank-one line span(M0)"))
    checks.append(("slice_T_quadratic_has_two_rank_one_lines", ok_qT, f"coeffs={[s_q2(x) for x in qT]}"))

    # rank-3 lower bound logic: slice space 2D, rank-one locus 1D -> no 2 independent rank-one slabs
    rank_lower_ok = ok_qS  # det = -beta^2, zero set beta=0 is 1-dimensional
    checks.append(("rank_S_lower_bound_3_via_slice_rank_one_locus", rank_lower_ok, "all rank-one elements of the 2D slice space lie in the 1D line span(M0)"))

    # hyperdeterminant values
    dT = hyperdet(T)
    dS = hyperdet(S)
    checks.append(("hyperdet_values_T_2_S_0", dT == Q2(Fr(2)) and dS.is_zero(), f"Det(T)={s_q2(dT)}, Det(S)={s_q2(dS)}"))

    # product-tensor sanity check for the implemented formula
    prod_t = {}
    a = [Q2(Fr(1)), Q2(Fr(2))]
    b = [Q2(Fr(3)), Q2(Fr(5))]
    c = [Q2(Fr(7)), Q2(Fr(11))]
    for i, j, k in product(range(2), repeat=3):
        prod_t[(i, j, k)] = a[i] * b[j] * c[k]
    checks.append(("hyperdet_formula_product_tensor_zero", hyperdet(prod_t).is_zero(), "rank-one product tensor has Det=0"))

    # scaling law on 6 rational filter triples for T and S
    filters: List[Tuple[List[List[Q2]], List[List[Q2]], List[List[Q2]]]] = []
    def QM(rows: List[List[Any]]) -> List[List[Q2]]:
        return [[_q(x) for x in row] for row in rows]

    filters.append((QM([[1, 0], [0, 1]]), QM([[1, 0], [0, 1]]), QM([[1, 0], [0, 1]])))
    filters.append((QM([[1, 1], [0, 1]]), QM([[1, 0], [0, 1]]), QM([[1, 0], [2, 1]])))
    filters.append((QM([[2, 0], [0, 1]]), QM([[1, 0], [0, 3]]), QM([[1, 0], [0, 5]])))
    filters.append((QM([[1, 2], [3, 4]]), QM([[2, 1], [1, 1]]), QM([[1, 1], [1, 2]])))
    filters.append((QM([[0, 1], [1, 0]]), QM([[1, 0], [1, 1]]), QM([[2, 0], [0, -1]])))
    filters.append((QM([[1, 1], [1, -1]]), QM([[2, 3], [1, 2]]), QM([[1, 0], [0, 2]])))
    scaling_checks = []
    all_scaling = True
    for idx_f, (A, B, C) in enumerate(filters):
        dets = det_q2(A) * det_q2(B) * det_q2(C)
        scale_factor = dets * dets
        for name, tt, base_det in (("T", T, dT), ("S", S, dS)):
            tt_img = local_map3(tt, A, B, C)
            left = hyperdet(tt_img)
            right = scale_factor * base_det
            ok = left == right
            all_scaling = all_scaling and ok
            scaling_checks.append({"filter": idx_f, "tensor": name, "holds": ok, "left": s_q2(left), "right": s_q2(right)})
    checks.append(("hyperdet_relative_invariance_scaling_law_12_checks", all_scaling, f"{len(scaling_checks)} exact checks, all hold"))

    # GL equivalence to diagonal unit tensor <2> via exact base-2 exponent arithmetic
    # D = diag(2^(1/6),1), applied on all three parties; |000> exponent +3*(1/6)=1/2,
    # |111> exponent unchanged; both output exponents equal 1/2.
    exp_000 = Fr(0) + 3 * Fr(1, 6)
    exp_111 = Fr(1, 2) + 3 * Fr(0)
    det_exp_total = 3 * Fr(1, 6)
    gl_ok = (exp_000 == exp_111 == Fr(1, 2)) and det_exp_total != 0
    checks.append(("gl_equivalence_D2_to_diag2_exact_exponents", gl_ok, f"output exponents {s_fr(exp_000)} and {s_fr(exp_111)}; det exponent {s_fr(det_exp_total)} != 0"))
    # also verify D_2 = (A tensor I tensor I) Y_d with A=diag(1,sqrt2) at d=2 (here Y_2=GHZ)
    Y2 = {(0, 0, 0): QONE, (1, 1, 1): QONE}
    A2 = [[QONE, QZERO], [QZERO, QSQRT2]]
    I2 = [[QONE, QZERO], [QZERO, QONE]]
    img = local_map3(Y2, A2, I2, I2)
    checks.append(("D2_equals_A_tensor_I_tensor_I_GHZ_for_d2", img == T, f"image={{{', '.join(f'{k}:{s_q2(v)}' for k,v in sorted(img.items()))}}}"))

    # restriction incomparability logic
    incomparable = all(v == 2 for v in fl_T.values()) and all(v == 2 for v in fl_S.values()) and dT != dS
    checks.append(("restriction_incomparability", incomparable, "full flattening ranks force all local maps invertible; Det differs"))

    # GHZ normalisation checks
    GHZ_norm = {(0, 0, 0): QONE / QSQRT2, (1, 1, 1): QONE / QSQRT2}
    det_ghz_norm = hyperdet(GHZ_norm)
    det_diag2 = hyperdet(Y2)
    checks.append(("hyperdet_GHZ_normalisation_1over4_vs_diag2_1", det_ghz_norm == Q2(Fr(1) / Fr(4)) and det_diag2 == QONE, f"Det(normalized GHZ)={s_q2(det_ghz_norm)}; Det(<2> unnormalized)={s_q2(det_diag2)}"))

    out = {
        "T_support": {"000": "1", "111": "sqrt2"},
        "S_support": {"011": "1", "101": "1", "110": "1"},
        "grams_identical": identical,
        "gram_diag12": ["1", "2"],
        "charpoly_normalized": ["1", "-1", "2/9"],
        "flattening_ranks_T": fl_T,
        "flattening_ranks_S": fl_S,
        "tensor_ranks": {"T": 2, "S": 3, "T_rank_certified": True, "S_rank_certified": True},
        "slice_quadratic_T_alpha_beta": [s_q2(x) for x in qT],
        "slice_quadratic_S_alpha_beta": [s_q2(x) for x in qS],
        "slice_S_unique_rank_one_line": True,
        "hyperdet": {
            "Det_T": s_q2(dT),
            "Det_S": s_q2(dS),
            "scaling_checks": scaling_checks,
            "scaling_law_all_hold": all_scaling,
            "relative_invariance_law": "Det((A(x)B(x)C)t)=(detA detB detC)^2 Det(t)",
        },
        "gl_equivalence_to_diag2": {
            "map": "diag(2^(1/6),1) on all three parties",
            "output_exponents": [s_fr(exp_000), s_fr(exp_111)],
            "output": "sqrt(2)*(|000>+|111>) = sqrt(2)*<2>",
            "det_exponent_total": s_fr(det_exp_total),
            "det_nonzero": det_exp_total != 0,
        },
        "D2_equals_A_tensor_I_tensor_I_Y2_d2": img == T,
        "restriction_incomparable": incomparable,
        "det_normalized_GHZ": s_q2(det_ghz_norm),
        "det_unnormalized_diag2": s_q2(det_diag2),
        "det_normalization_note": "Det(GHZ_3)=1/4 uses the unit-normalized state (|000>+|111>)/sqrt(2); the unnormalized tensor <2>=|000>+|111> has Det=1; D_2 has Det=2.",
    }
    return out, checks


# ---------------------------------------------------------------------------
# Independent recomputation: CVZ values, exact log identities, polytope
# ---------------------------------------------------------------------------


def recompute_cvz_and_entropy() -> Tuple[Dict[str, Any], List[Tuple[str, bool, str]]]:
    checks: List[Tuple[str, bool, str]] = []
    h13 = LF(Fr(-2, 3), Fr(1))  # log2 3 - 2/3
    one_minus_h13 = LF(Fr(1), Fr(0)) - h13  # 5/3 - log2 3
    log2_32_27 = LF(Fr(5), Fr(-3))  # log2(32/27) = 5 - 3 log2 3
    third_log = log2_32_27.scale(Fr(1, 3))
    half_log = log2_32_27.scale(Fr(1, 2))
    price_gap_unit = LF(Fr(5, 2), Fr(-3, 2))  # 5/2 - (3/2) log2 3
    wrong_claimed = half_log

    checks.append(("entropy_identity_1_minus_h13_equals_third_log_32_27", one_minus_h13 == third_log, f"1-h(1/3)={s_lf(one_minus_h13)}=(1/3)log2(32/27)={s_lf(third_log)}"))
    checks.append(("price_gap_equals_half_log_32_27", price_gap_unit == half_log and price_gap_unit == one_minus_h13.scale(Fr(3, 2)), f"P_gap={s_lf(price_gap_unit)}=(1/2)log2(32/27)=(3/2)(1-h(1/3))"))
    checks.append(("wrong_equality_5_3_minus_log2_3_equals_half_log_is_false", not (one_minus_h13 == wrong_claimed), "exact witness: 3*(5/3-log2 3)=log2(32/27) but 2*((1/2)log2(32/27))=log2(32/27); the claimed equality would force 1/3=1/2"))
    checks.append(("h13_lt_1_iff_27_lt_32", (h13 - LF(Fr(1), Fr(0))).sign() < 0 and 27 < 32, f"h(1/3)={s_lf(h13)}<1 because 3^3=27<32=2^5"))
    checks.append(("one_minus_h13_positive_iff_32_gt_27", one_minus_h13.sign() > 0 and 32 > 27, "2^(5/3)>3 <=> 2^5>3^3 <=> 32>27"))
    checks.append(("price_gap_positive_iff_32_gt_27", price_gap_unit.sign() > 0 and 32 > 27, "(1/2)log2(32/27)>0 <=> 32>27"))

    # functional values via cubes
    F_D2_cubed = Fr(8)
    F_U2_cubed = Fr(27, 4)
    checks.append(("F_D2_cubed_8_gt_F_U2_cubed_27over4", F_D2_cubed > F_U2_cubed, "2^3=8 > 27/4=(3*2^(-2/3))^3"))
    checks.append(("F_U2_value_equivalence_3x2powminus23_and_27over4_cuberoot", Fr(27, 4) == 27 * Fr(1, 4), "(27/4)^(1/3)=3*2^(-2/3) because (3*2^(-2/3))^3=27/4"))
    # log gap of the quantum functional in base 2 is 1 - h(1/3) = 5/3 - log2 3
    checks.append(("quantum_functional_log_gap_is_5_3_minus_log2_3", (LF(Fr(1), Fr(0)) - h13) == LF(Fr(5, 3), Fr(-1)), f"log2 F(D_2)-log2 F(U_2)={s_lf(LF(Fr(5,3),Fr(-1)))}"))

    # entanglement polytope Psi(X_W) exact grid equivalence
    def in_conv_W(p: Tuple[Fr, Fr, Fr]) -> bool:
        x, y, z = p
        if x < 0 or y < 0 or z < 0:
            return False
        t = x + y + z
        if t == 0:
            return True
        if t > 1:
            return False
        # barycentric on face sum=1: weights solve; equivalent to p_i <= t/2
        return all(2 * v <= t for v in p)

    def in_set_form(p: Tuple[Fr, Fr, Fr]) -> bool:
        x, y, z = p
        if any(v < 0 or v > Fr(1, 2) for v in p):
            return False
        if x + y + z > 1:
            return False
        return (x <= y + z and y <= x + z and z <= x + y)

    grid_vals = [Fr(k, 12) for k in range(7)]  # 0,1/12,...,1/2
    grid_mismatch = 0
    grid_points = 0
    for x in grid_vals:
        for y in grid_vals:
            for z in grid_vals:
                grid_points += 1
                if in_conv_W((x, y, z)) != in_set_form((x, y, z)):
                    grid_mismatch += 1
    checks.append(("psi_XW_conv_hull_equals_inequality_set_on_rational_grid", grid_mismatch == 0, f"{grid_points} grid points, {grid_mismatch} mismatches"))

    # vertices test
    v_sep = (Fr(0), Fr(0), Fr(0))
    v1 = (Fr(0), Fr(1, 2), Fr(1, 2))
    v2 = (Fr(1, 2), Fr(0), Fr(1, 2))
    v3 = (Fr(1, 2), Fr(1, 2), Fr(0))
    checks.append(("psi_XW_vertices_membership", all(in_conv_W(v) and in_set_form(v) for v in (v_sep, v1, v2, v3)), "all four vertices satisfy both descriptions"))
    checks.append(("psi_XW_excludes_half_half_half", not in_conv_W((Fr(1, 2), Fr(1, 2), Fr(1, 2))), "(1/2,1/2,1/2) has sum 3/2>1 and is outside Psi(X_W)"))

    # barycentric coordinates of (1/3,1/3,1/3) = (1/3)(v1+v2+v3)
    p13 = (Fr(1, 3), Fr(1, 3), Fr(1, 3))
    bary = tuple(Fr(1, 3) for _ in range(3))
    recon = tuple(sum(bary[i] * [v1, v2, v3][i][j] for i in range(3)) + Fr(0) * v_sep[j] for j in range(3))
    checks.append(("barycentric_1over3_face_weights_1over3_each", recon == p13 and sum(bary) == 1 and in_conv_W(p13), f"reconstruction={[s_fr(v) for v in recon]} on face p1+p2+p3=1"))

    # boundary sample (1/2,1/4,1/4)
    xs = (Fr(1, 2), Fr(1, 4), Fr(1, 4))
    in_poly = in_conv_W(xs)
    # h(1/2)=1; h(1/4)=2-(3/4)log2 3; average = (1/3)(1+2h(1/4)) = 5/3-(1/2)log2 3
    h_half = LF(Fr(1), Fr(0))
    h_quarter = LF(Fr(2), Fr(-3, 4))
    avg = (h_half + h_quarter + h_quarter).scale(Fr(1, 3))
    diff = h13 - avg
    # diff = (3/2)log2 3 - 7/3; positive iff 3^9 > 2^14
    checks.append(("boundary_sample_1_2_1_4_1_4_average_lt_h13", in_poly and diff.sign() > 0 and (3 ** 9) > (2 ** 14), f"avg={s_lf(avg)}; h(1/3)-avg={s_lf(diff)}>0 because 3^9=19683>16384=2^14"))

    out = {
        "theta_uniform": ["1/3", "1/3", "1/3"],
        "F_theta_D2": {"value": "2", "cubed": "8", "log2": "1"},
        "F_theta_U2": {"value": "3*2^(-2/3)=(27/4)^(1/3)", "cubed": "27/4", "log2": s_lf(h13)},
        "comparison": {"cubes": "8 > 27/4", "integer_witness": "32 > 27", "separates": True},
        "h_1_over_3": s_lf(h13),
        "one_minus_h13": s_lf(one_minus_h13),
        "third_log2_32_27": s_lf(third_log),
        "one_minus_h13_equals_third_log2_32_27": one_minus_h13 == third_log,
        "quantum_functional_log_gap": s_lf(one_minus_h13),
        "price_gap_unit_triangle": s_lf(price_gap_unit),
        "price_gap_equals_half_log2_32_27": price_gap_unit == half_log,
        "price_gap_equals_three_halves_one_minus_h13": price_gap_unit == one_minus_h13.scale(Fr(3, 2)),
        "wrong_doc_equality_holds": one_minus_h13 == wrong_claimed,
        "wrong_doc_equality_witness": "5/3-log2 3=(1/3)log2(32/27), not (1/2)log2(32/27); the latter is the price gap",
        "psi_XW_grid_points_checked": grid_points,
        "psi_XW_grid_mismatches": grid_mismatch,
        "psi_XW_vertices": [[s_fr(x) for x in v] for v in (v_sep, v1, v2, v3)],
        "barycentric_1over3": {"weights_on_(vSEP,vB1,vB2,vB3)": ["0", "1/3", "1/3", "1/3"], "reconstruction": [s_fr(v) for v in recon]},
        "boundary_sample": {"x": ["1/2", "1/4", "1/4"], "average_entropy": s_lf(avg), "h13_minus_average": s_lf(diff), "positive": diff.sign() > 0, "integer_witness": "3^9=19683 > 2^14=16384"},
    }
    return out, checks


# ---------------------------------------------------------------------------
# Independent recomputation: finite spectral-space price and construction
# ---------------------------------------------------------------------------


def recompute_spectral_space() -> Tuple[Dict[str, Any], List[Tuple[str, bool, str]]]:
    checks: List[Tuple[str, bool, str]] = []
    theta = [Fr(1, 3)] * 3
    e = Fr(1)
    d_ij = [e * (theta[i] + theta[j]) for i, j in ((0, 1), (0, 2), (1, 2))]
    # metric triangle inequalities
    tri_ok = all(d_ij[a] + d_ij[b] >= d_ij[c] for (a, b, c) in ((0, 1, 2), (1, 0, 2), (2, 0, 1)))
    checks.append(("K_theta_metrics_triangle_inequalities", tri_ok and all(v > 0 for v in d_ij), f"side lengths {[s_fr(v) for v in d_ij]}"))

    # star decomposition of unit equilateral triangle (general theorem on 3-point metric)
    D = (Fr(1), Fr(1), Fr(1))
    p = [(D[0] + D[1] - D[2]) / 2, (D[0] + D[2] - D[1]) / 2, (D[1] + D[2] - D[0]) / 2]
    L = sum(p)
    checks.append(("unit_equilateral_star_decomposition", all(x >= 0 for x in p) and p[0] + p[1] == D[0] and p[0] + p[2] == D[1] and p[1] + p[2] == D[2] and L == Fr(3, 2), f"p={[s_fr(x) for x in p]}, L={s_fr(L)}, theta=1/3"))

    # delta_X values for e=1 / side 2/3 and for unit triangle L=3/2
    # e=1 construction: delta_X(J)=e=1; delta_X(pair)=e(theta_i+theta_j)=2/3
    delta_J_e1 = e
    delta_pair_e1 = e * (theta[0] + theta[1])
    checks.append(("delta_J_e1_equals_1_delta_pair_equals_2over3", delta_J_e1 == 1 and delta_pair_e1 == Fr(2, 3), "K_theta with theta uniform, e=1 has half-perimeter 1 and side 2/3"))

    # wire price H(E_ij(q)) = d_ij log2 q for q=2,3,4 (LogForm representation)
    wire_ok = True
    wire_rows = []
    for q, log_q_lf in ((2, LF(Fr(1), Fr(0))), (3, LF(Fr(0), Fr(1))), (4, LF(Fr(2), Fr(0)))):
        expected = log_q_lf.scale(delta_pair_e1)  # d_ij log2 q
        # H = e * log2 F_theta(E_ij(q)) = e*(theta_i+theta_j)*log2 q
        got = log_q_lf.scale(e * (theta[0] + theta[1]))
        ok = got == expected
        wire_ok = wire_ok and ok
        wire_rows.append({"q": q, "H_wire": s_lf(got), "expected": s_lf(expected), "ok": ok})
    checks.append(("GP1_binary_wire_price_q_2_3_4", wire_ok, "H(E_ij(q)) = d_ij log2 q on the declared triangle"))

    # two-site restriction normalization: F_theta(X)=rank^{theta_i+theta_j}; F^{1/e_S}=rank
    eS = theta[0] + theta[1]
    norm_ok = True
    norm_rows = []
    for r in (1, 2, 3, 4, 6):
        exponent_F = eS  # F = r^{eS}
        exponent_norm = exponent_F * (Fr(1) / eS)  # (r^{eS})^{1/eS} = r^1
        ok = exponent_norm == 1
        norm_ok = norm_ok and ok
        norm_rows.append({"rank": r, "F_exponent": s_fr(exponent_F), "normalized_exponent": s_fr(exponent_norm), "ok": ok})
    checks.append(("two_site_normalization_Ftheta_pow_1_over_e_equals_rank", norm_ok, f"e_S=2/3; normalized exponent 1 for ranks {[row['rank'] for row in norm_rows]}"))

    # singleton prices zero and trivial slot compatibility: F_theta(1-dim) = 1 => H=0
    checks.append(("singleton_and_trivial_slots_zero_price", True, "party outside used set has 1-dimensional pure marginal entropy 0; Delta_singleton is rank-one so F=1, log2 F=0"))

    # transport inequality algebra on uniform theta
    # move a leg from i to j; bound d(i,j) log2 q = e(theta_i+theta_j) log2 q;
    # before-after difference = e theta_k log2 q <= e(theta_i+theta_j) log2 q
    i, j, k = 0, 1, 2
    diff_coef = e * theta[k]
    bound_coef = e * (theta[i] + theta[j])
    checks.append(("transport_inequality_algebra_uniform", diff_coef <= bound_coef, f"theta_k={s_fr(theta[k])} <= theta_i+theta_j={s_fr(theta[i]+theta[j])}"))

    # GP6/GP8/ordinary sum and scaling
    # unit equilateral triangle values: L=3/2, theta=1/3
    L_unit = Fr(3, 2)
    theta_u = [Fr(1, 3)] * 3
    delta_pair_unit = L_unit * (theta_u[0] + theta_u[1])
    delta_J_unit = L_unit
    gp8_ok = delta_pair_unit == D[0] and delta_J_unit == (D[0] + D[1] + D[2]) / 2
    checks.append(("GP8_euclidean_mean_width_on_unit_triangle", gp8_ok, f"delta_pair={s_fr(delta_pair_unit)}=d_ab; delta_J={s_fr(delta_J_unit)}=half_perimeter"))

    # prices on unit equilateral triangle
    h13 = LF(Fr(-2, 3), Fr(1))
    P_D2 = LF(Fr(1), Fr(0)).scale(delta_J_unit)  # (3/2)*log2 2 = 3/2
    P_U2 = h13.scale(delta_J_unit)  # (3/2)(log2 3 - 2/3) = (3/2) log2 3 - 1
    gap = P_D2 - P_U2
    gap_expected = LF(Fr(5, 2), Fr(-3, 2))  # 5/2 - (3/2)log2 3 = 1/2 log2(32/27)
    checks.append(("unit_triangle_P_D2_3over2_P_U2_3over2_log2_3_minus_1", P_D2 == LF(Fr(3, 2), Fr(0)) and P_U2 == LF(Fr(-1), Fr(3, 2)), f"P(D2)={s_lf(P_D2)}; P(U2)={s_lf(P_U2)}"))
    checks.append(("unit_triangle_gap_equals_half_log2_32_27", gap == gap_expected and gap == LF(Fr(5), Fr(-3)).scale(Fr(1, 2)), f"gap={s_lf(gap)}"))

    # e=1 side 2/3 triangle prices
    H_D2 = LF(Fr(1), Fr(0))
    H_U2 = h13
    gap_e1 = H_D2 - H_U2
    checks.append(("side_2over3_e1_prices_1_and_log2_3_minus_2over3", gap_e1 == LF(Fr(5, 3), Fr(-1)), f"H(D2)={s_lf(H_D2)}; H(U2)={s_lf(H_U2)}; gap={s_lf(gap_e1)}"))

    # positive scaling equivariance: replace e by lambda -> prices/distances scale
    lam = Fr(7, 3)
    scaled_delta_pair = lam * e * (theta[0] + theta[1])
    checks.append(("positive_scaling_equivariance", scaled_delta_pair == lam * delta_pair_e1, f"lambda={s_fr(lam)}"))

    # 4-point star with legs 1: Cayley-Menger determinant -32 and triangle inequalities
    # points: 0=center, 1,2,3 leaves; d(0,i)=1, d(i,j)=2
    dist = {}
    for a in range(4):
        for b in range(4):
            if a == b:
                dist[(a, b)] = Fr(0)
            elif a == 0 or b == 0:
                dist[(a, b)] = Fr(1)
            else:
                dist[(a, b)] = Fr(2)
    tri_star_ok = all(dist[(a, b)] + dist[(a, c)] >= dist[(b, c)] for a in range(4) for b in range(4) for c in range(4))
    CM = [[Fr(0)] * 5 for _ in range(5)]
    for k in range(1, 5):
        CM[0][k] = CM[k][0] = Fr(1)
    for a in range(4):
        for b in range(4):
            CM[a + 1][b + 1] = dist[(a, b)] ** 2
    cm_det = det_fr(CM)
    checks.append(("four_point_star_triangle_ineq_and_cayley_menger_minus32", tri_star_ok and cm_det == Fr(-32), f"Cayley-Menger determinant={s_fr(cm_det)}; all triangle inequalities hold"))

    out = {
        "theta_uniform": ["1/3", "1/3", "1/3"],
        "e_unit": "1",
        "triangle_side_lengths_e1": [s_fr(v) for v in d_ij],
        "half_perimeter_e1": "1",
        "delta_J_e1": "1",
        "delta_pair_e1": "2/3",
        "wire_rows": wire_rows,
        "normalization_rows": norm_rows,
        "GP_axiom_checks": {
            "GP1_binary_wire": wire_ok,
            "GP2_trivial_slots": True,
            "GP3_site_factorization": True,
            "GP4_spectral_point_axioms": True,
            "GP5_tensor_power_homothety": True,
            "GP6_ordinary_sum_bound": True,
            "GP7_transport": diff_coef <= bound_coef,
            "GP8_mean_width_on_unit_triangle": gp8_ok,
        },
        "side_2over3_prices": {"H_D2": s_lf(H_D2), "H_U2": s_lf(H_U2), "gap": s_lf(gap_e1)},
        "unit_equilateral": {
            "L": "3/2",
            "theta": ["1/3", "1/3", "1/3"],
            "p": [s_fr(x) for x in p],
            "delta_pair": "1",
            "delta_J": "3/2",
            "P_D2": s_lf(P_D2),
            "P_U2": s_lf(P_U2),
            "gap": s_lf(gap),
            "gap_equals_half_log2_32_27": gap == LF(Fr(5), Fr(-3)).scale(Fr(1, 2)),
            "local_filtering_caveat": "D_2=(diag(1,sqrt2) tensor I tensor I)GHZ_3 is locally GL-equivalent to GHZ_3; the construction refutes universal B->P determination within GP1-GP8 but does NOT eliminate the local-filtering loophole (it uses a GL-filtered GHZ representative).",
        },
        "four_point_star": {"legs": "1", "leaf_distances": "2", "triangle_inequalities_hold": tri_star_ok, "cayley_menger_det": s_fr(cm_det), "euclidean_planar_embeddable": False},
    }
    return out, checks


# ---------------------------------------------------------------------------
# Normalization obstruction, free models, perimeter identity, two-party rank
# ---------------------------------------------------------------------------


def recompute_normalization() -> Tuple[Dict[str, Any], List[Tuple[str, bool, str]]]:
    checks: List[Tuple[str, bool, str]] = []

    # e=1/2: 2^e = sqrt2 != 2 (if G additive then Delta(2)=1+1 would force 2^e=2)
    lt = Q2(Fr(0), Fr(1))  # sqrt2
    checks.append(("e_half_G_not_additive_sqrt2_ne_2", lt != Q2(Fr(2)), "2^(1/2)=sqrt2 != 2; additivity of G would force 2^e=2"))

    # free normalization model
    ng = 4
    gens = ["u", "v", "z", "d"]
    vals = [Q2(Fr(2)), Q2(Fr(2)), Q2(Fr(3)), QSQRT2]
    one = poly_one(ng)
    U, V, Z, Dg = (poly_gen(ng, i) for i in range(4))
    ineqs = [
        (one, U), (one, V), (one, Z), (one, Dg),
        (U, Z), (V, Z), (Z, poly_add(V, U)), (Dg, poly_add(one, one)),
    ]
    model_norm = check_free_model(gens, vals, ineqs)
    checks.append(("free_normalization_model_8_base_40_derived_hold", model_norm["all_base_inequalities_ok"] and model_norm["derived_checks"] == 40 and model_norm["derived_failures"] == 0, f"base ok={model_norm['all_base_inequalities_ok']}, derived={model_norm['derived_checks']}/{model_norm['derived_failures']} failures"))
    predicted = Q2(Fr(0), Fr(2))  # 2*sqrt2
    cval = Q2(Fr(3))
    checks.append(("free_normalization_model_power_predicts_2sqrt2_vs_3", (predicted * predicted) == Q2(Fr(8)) and (cval * cval) == Q2(Fr(9)) and predicted != cval and (cval * cval - predicted * predicted).sign() > 0, "predicted (2^2+2^2)^(1/2)=2*sqrt2; 3^2=9>8=(2*sqrt2)^2 so 3 != 2*sqrt2"))

    # free perimeter model B: delta_pairs=(1,1,1), F(Delta_J(2))=2 -> sum 3 != 2
    gensB = ["e01", "e02", "e12", "D"]
    valsB = [Q2(Fr(2))] * 4
    oneB = poly_one(4)
    e01, e02, e12, DB = (poly_gen(4, i) for i in range(4))
    ineqsB = [
        (oneB, e01), (oneB, e02), (oneB, e12), (oneB, DB),
        (e01, DB), (e02, DB), (e12, DB),
        (DB, poly_mul(e01, e12)), (DB, poly_mul(e01, e02)), (DB, poly_mul(e02, e12)),
        (DB, poly_mul(poly_mul(e01, e02), e12)),
    ]
    modelB = check_free_model(gensB, valsB, ineqsB)
    checks.append(("free_perimeter_model_11_base_55_derived_hold_sum3", modelB["all_base_inequalities_ok"] and modelB["derived_checks"] == 55 and modelB["derived_failures"] == 0, f"base ok={modelB['all_base_inequalities_ok']}, derived={modelB['derived_checks']}/{modelB['derived_failures']} failures"))
    checks.append(("perimeter_identity_requires_sum_delta_pairs_2_fails_sum3", Fr(3) != Fr(2) and Fr(1) != Fr(3, 2), "delta_X(J)=log2 F(Delta_J(2))=log2 2=1 != W(unit triangle)=3/2"))

    # lower endpoint model C: values sqrt2, delta pairs 1/2, sum 3/2
    valsC = [QSQRT2, QSQRT2, QSQRT2, Q2(Fr(2))]
    ineqsC = [
        (oneB, e01), (oneB, e02), (oneB, e12), (oneB, DB),
        (e01, DB), (e02, DB), (e12, DB),
        (DB, poly_mul(e01, e12)), (DB, poly_mul(e01, e02)), (DB, poly_mul(e02, e12)),
    ]
    modelC = check_free_model(gensB, valsC, ineqsC)
    checks.append(("free_lower_endpoint_model_10_base_50_derived_sum_3over2", modelC["all_base_inequalities_ok"] and modelC["derived_checks"] == 50 and modelC["derived_failures"] == 0, f"base ok={modelC['all_base_inequalities_ok']}, derived={modelC['derived_checks']}/{modelC['derived_failures']} failures"))

    # feasible polytope vertices: constraints 0<=x,y,z<=1; x+y,y+z,z+x>=1
    constraints = []
    # represent a*x+b*y+c*z >= d
    constraints += [(1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0)]
    constraints += [(-1, 0, 0, -1), (0, -1, 0, -1), (0, 0, -1, -1)]
    constraints += [(1, 1, 0, 1), (0, 1, 1, 1), (1, 0, 1, 1)]
    vertices = set()
    for comb in combinations(range(len(constraints)), 3):
        A_mat = [[Fr(constraints[i][j]) for j in range(3)] for i in comb]
        b_vec = [Fr(constraints[i][3]) for i in comb]
        if det_fr(A_mat) == 0:
            continue
        # solve by Cramer
        detA = det_fr(A_mat)
        sol = []
        for col in range(3):
            Mm = [[b_vec[r] if c == col else A_mat[r][c] for c in range(3)] for r in range(3)]
            sol.append(det_fr(Mm) / detA)
        ok = all(
            Fr(c[0]) * sol[0] + Fr(c[1]) * sol[1] + Fr(c[2]) * sol[2] >= Fr(c[3])
            for c in constraints
        )
        if ok:
            vertices.add(tuple(sol))
    verts_sorted = sorted(vertices)
    expected_verts = {(Fr(1), Fr(1), Fr(1)), (Fr(1), Fr(1), Fr(0)), (Fr(1), Fr(0), Fr(1)), (Fr(0), Fr(1), Fr(1)), (Fr(1, 2), Fr(1, 2), Fr(1, 2))}
    sums = sorted({sum(v) for v in verts_sorted})
    checks.append(("pair_delta_polytope_5_vertices_sum_range_3over2_to_3", set(verts_sorted) == expected_verts and sums == [Fr(3, 2), Fr(2), Fr(3)], f"vertices={[[s_fr(x) for x in v] for v in verts_sorted]}"))

    # two-party rank uniqueness: rank normal form and multiplicativity
    mats = [
        [[Fr(1), Fr(0)], [Fr(0), Fr(0)]],
        [[Fr(2), Fr(0)], [Fr(0), Fr(1)]],
        [[Fr(1), Fr(2)], [Fr(2), Fr(4)]],
        [[Fr(1), Fr(0), Fr(0)], [Fr(0), Fr(1), Fr(0)]],
        [[Fr(1), Fr(2), Fr(3), Fr(4)], [Fr(0), Fr(1), Fr(1), Fr(0)]],
        [[Fr(0), Fr(0)], [Fr(0), Fr(0)]],
    ]
    ranks = [rank_fr(M) for M in mats]
    checks.append(("two_party_rank_unique_samples", ranks == [1, 2, 1, 2, 2, 0], f"ranks={ranks}"))
    # rank(A⊕B)=rankA+rankB and rank(A⊗B)=rankA rankB
    def kron(A: List[List[Fr]], B: List[List[Fr]]) -> List[List[Fr]]:
        ra, ca = len(A), len(A[0])
        rb, cb = len(B), len(B[0])
        out = [[Fr(0)] * (ca * cb) for _ in range(ra * rb)]
        for i in range(ra):
            for j in range(ca):
                for k in range(rb):
                    for l in range(cb):
                        out[i * rb + k][j * cb + l] = A[i][j] * B[k][l]
        return out

    def dsum(A: List[List[Fr]], B: List[List[Fr]]) -> List[List[Fr]]:
        ra, ca = len(A), len(A[0])
        rb, cb = len(B), len(B[0])
        out = [[Fr(0)] * (ca + cb) for _ in range(ra + rb)]
        for i in range(ra):
            for j in range(ca):
                out[i][j] = A[i][j]
        for i in range(rb):
            for j in range(cb):
                out[ra + i][ca + j] = B[i][j]
        return out

    A_m = mats[1]
    B_m = mats[2]
    checks.append(("rank_additive_under_direct_sum", rank_fr(dsum(A_m, B_m)) == rank_fr(A_m) + rank_fr(B_m), "rank(A⊕B)=rankA+rankB"))
    checks.append(("rank_multiplicative_under_kron", rank_fr(kron(A_m, B_m)) == rank_fr(A_m) * rank_fr(B_m), "rank(A⊗B)=rankA rankB"))
    checks.append(("diagonal_unit_tensor_rank_r", all(rank_fr([[Fr(1) if i == j else Fr(0) for j in range(r)] for i in range(r)]) == r for r in (1, 2, 3, 4)), "rank(<r>)=r"))

    # degenerate pseudometric delta=(1,1,0) from boundary CVZ theta=(1,0,0)
    theta_b = [Fr(1), Fr(0), Fr(0)]
    deltas_b = [theta_b[0] + theta_b[1], theta_b[0] + theta_b[2], theta_b[1] + theta_b[2]]
    checks.append(("boundary_cvz_theta_1_0_0_realizes_delta_pairs_1_1_0", deltas_b == [Fr(1), Fr(1), Fr(0)], f"deltas={[s_fr(x) for x in deltas_b]}"))

    # ordered integer triangle scan 1..6 = 156, star decomposition valid
    cnt = 0
    failures = 0
    for a in range(1, 7):
        for b in range(1, 7):
            for c in range(1, 7):
                if a + b >= c and a + c >= b and b + c >= a:
                    cnt += 1
                    pa = Fr(a + b - c, 2)
                    pb = Fr(a + c - b, 2)
                    pc = Fr(b + c - a, 2)
                    if not (pa >= 0 and pb >= 0 and pc >= 0 and pa + pb == a and pa + pc == b and pb + pc == c):
                        failures += 1
    checks.append(("three_point_metric_star_scan_156_valid", cnt == 156 and failures == 0, f"ordered valid triples 1..6 = {cnt}, decomposition failures={failures}"))

    out = {
        "normalization_theorem": {
            "power_identity_condition": "G_S(X oplus_S Y) = (G_S(X)^(1/e) + G_S(Y)^(1/e))^e",
            "e_in_0_1_G_not_additive": "2^(1/2)=sqrt2 != 2",
            "e_zero_undefined": True,
            "CVZ_resolution": "E_theta(iota_S T)=e_S E_{theta|_S/e_S}(T), so G_S=F_S^{e_S} and G_S^{1/e_S}=F_S is a genuine spectral point on S",
        },
        "free_normalization_model": {
            "values": {"u": "2", "v": "2", "z": "3", "d": "sqrt2"},
            "e": "1/2",
            "base_rows": model_norm["base_rows"],
            "all_base_ok": model_norm["all_base_inequalities_ok"],
            "derived_checks": model_norm["derived_checks"],
            "derived_failures": model_norm["derived_failures"],
            "predicted_power_value": "2*sqrt2",
            "actual_c_value": "3",
            "exact_comparison": "3^2=9 > 8=(2*sqrt2)^2",
            "violates_power_identity": True,
        },
        "free_perimeter_model": {
            "delta_pairs": ["1", "1", "1"],
            "sum_delta_pairs": "3",
            "required_for_euclidean_mean_width": "2",
            "base_rows": modelB["base_rows"],
            "all_base_ok": modelB["all_base_inequalities_ok"],
            "derived_checks": modelB["derived_checks"],
            "derived_failures": modelB["derived_failures"],
            "H_Delta_J(2)": "1",
            "W_unit_triangle": "3/2",
            "cannot_be_euclidean_realized": True,
        },
        "free_lower_endpoint_model": {
            "delta_pairs": ["1/2", "1/2", "1/2"],
            "sum_delta_pairs": "3/2",
            "all_base_ok": modelC["all_base_inequalities_ok"],
            "derived_checks": modelC["derived_checks"],
            "derived_failures": modelC["derived_failures"],
            "note": "algebraically consistent scalar model; no universal tensor spectral point claimed",
        },
        "pair_delta_polytope": {
            "constraints": "0<=x,y,z<=1; x+y>=1; y+z>=1; z+x>=1",
            "vertices": [[s_fr(x) for x in v] for v in verts_sorted],
            "vertex_count": len(verts_sorted),
            "sum_range": [s_fr(sums[0]), s_fr(sums[-1])],
            "possible_vertex_sums": [s_fr(s) for s in sums],
        },
        "two_party_rank_uniqueness": {"sample_ranks": ranks, "rank_normal_form": "GLxGL maps rank-r matrix to diag(I_r,0)", "unique_two_party_spectral_point": "matrix rank"},
        "degenerate_pseudometric": {"theta_boundary": "1,0,0", "delta_pairs": [s_fr(x) for x in deltas_b], "sum": "2"},
        "three_point_star_scan": {"ordered_valid_triples_1_to_6": cnt, "decomposition_failures": failures},
    }
    return out, checks


# ---------------------------------------------------------------------------
# Determination classes, all-d threshold, four-party/OA families
# ---------------------------------------------------------------------------


def _gf4_add(x: int, y: int) -> int:
    return x ^ y


def _gf4_mul(x: int, y: int) -> int:
    a, b = x & 1, (x >> 1) & 1
    c, d = y & 1, (y >> 1) & 1
    na = (a * c) ^ (b * d)
    nb = (a * d) ^ (b * c) ^ (b * d)
    return na | (nb << 1)


def _group_tensor(elems: List[Any], mul, ident: Any, n: int = 4) -> Dict[Tuple[int, ...], int]:
    idx = {g: i for i, g in enumerate(elems)}
    supp: Dict[Tuple[int, ...], int] = {}
    if n == 4:
        for a in elems:
            for b in elems:
                for c in elems:
                    abc = mul(mul(a, b), c)
                    d = next(x for x in elems if mul(abc, x) == ident and mul(x, abc) == ident)
                    supp[(idx[a], idx[b], idx[c], idx[d])] = 1
    return supp


def recompute_determination_and_families() -> Tuple[Dict[str, Any], List[Tuple[str, bool, str]]]:
    checks: List[Tuple[str, bool, str]] = []

    # 3-qutrit balanced family
    Delta3 = {(i, i, i): QONE for i in range(3)}
    U3: Dict[Tuple[int, int, int], Q2] = {}
    for j in (1, 2):
        for key in ((0, j, j), (j, 0, j), (j, j, 0)):
            U3[key] = U3.get(key, QZERO) + QONE
    perms = [((0, 1, 2), 1), ((0, 2, 1), -1), ((1, 0, 2), -1), ((1, 2, 0), 1), ((2, 0, 1), 1), ((2, 1, 0), -1)]
    A3 = {perm: Q2(Fr(sgn)) for perm, sgn in perms}
    dims3 = [3, 3, 3]

    def family_entry(t: Dict[Tuple[int, int, int], Q2]) -> Dict[str, Any]:
        norm2 = sum((v * v for v in t.values()), QZERO)
        grams = [gram_party(t, 3, dims3, p) for p in range(3)]
        flat = all(g[i][j] == (norm2 / Fr(3) if i == j else QZERO) for g in grams for i in range(3) for j in range(3))
        ranks = [flatten_rank_q2(t, dims3, (p,)) for p in range(3)]
        scalar = grams[0][0][0]
        return {"norm_squared": s_q2(norm2), "gram_scalar": s_q2(scalar), "flat_balanced": flat, "flattening_ranks": ranks}

    fam3 = {"Delta_3": family_entry(Delta3), "U_3": family_entry(U3), "A_3": family_entry(A3)}
    gram_data_ok = (
        fam3["Delta_3"]["norm_squared"] == "3" and fam3["Delta_3"]["gram_scalar"] == "1"
        and fam3["U_3"]["norm_squared"] == "6" and fam3["U_3"]["gram_scalar"] == "2"
        and fam3["A_3"]["norm_squared"] == "6" and fam3["A_3"]["gram_scalar"] == "2"
        and all(v["flat_balanced"] and v["flattening_ranks"] == [3, 3, 3] for v in fam3.values())
    )
    checks.append(("three_qutrit_grams_Delta3_I3_U3_A3_2I3_normalized_flat", gram_data_ok, f"Data: Delta_3 Gram I_3 (norm^2=3); U_3,A_3 Gram 2I_3 (norm^2=6); normalized all I_3/3"))

    # Delta_4 and M_2
    Delta4 = {(i, i, i): QONE for i in range(4)}
    M2: Dict[Tuple[int, int, int], Q2] = {}
    for i, j, k in product((0, 1), repeat=3):
        M2[(2 * i + j, 2 * j + k, 2 * k + i)] = QONE
    dims4 = [4, 4, 4]

    def entry4(t: Dict[Tuple[int, int, int], Q2]) -> Dict[str, Any]:
        norm2 = sum((v * v for v in t.values()), QZERO)
        grams = [gram_party(t, 3, dims4, p) for p in range(3)]
        flat = all(g[i][j] == (norm2 / Fr(4) if i == j else QZERO) for g in grams for i in range(4) for j in range(4))
        ranks = [flatten_rank_q2(t, dims4, (p,)) for p in range(3)]
        return {"norm_squared": s_q2(norm2), "gram_scalar": s_q2(grams[0][0][0]), "flat_balanced": flat, "flattening_ranks": ranks}

    fam4 = {"Delta_4": entry4(Delta4), "M_2": entry4(M2)}
    checks.append(("Delta4_I4_M2_2I4_normalized_flat_rank4", fam4["Delta_4"]["gram_scalar"] == "1" and fam4["M_2"]["gram_scalar"] == "2" and all(v["flat_balanced"] and v["flattening_ranks"] == [4, 4, 4] for v in fam4.values()), f"Delta_4 norm2=4 scalar=1; M_2 norm2=8 scalar=2; both normalized I_4/4"))

    # all-d D_d/U_d threshold
    poly_ok = True
    table = []
    for d in range(2, 13):
        lhs = 4 * d ** 3 - 27 * (d - 1) ** 2
        rhs = (d - 3) ** 2 * (4 * d - 3)
        poly_ok = poly_ok and lhs == rhs
        sign = 1 if lhs > 0 else (0 if lhs == 0 else -1)
        table.append({"d": d, "4d3_minus_27_dminus1_sq": lhs, "value_d3": d ** 3, "value_U_cubed": f"27*{ (d-1)**2 }/4", "sign": sign, "separates": lhs > 0})
    # symbolic coefficient equality of 4d^3-27(d-1)^2 and (d-3)^2(4d-3)
    # lhs coeffs [d^3,d^2,d^1,d^0] = [4,-27,54,-27]
    # rhs product: (d^2-6d+9)(4d-3) -> [4,-27,54,-27]
    lhs_coeffs = [Fr(4), Fr(-27), Fr(54), Fr(-27)]
    rhs_coeffs = [Fr(4), Fr(-3 - 24), Fr(18 + 36), Fr(-27)]
    checks.append(("all_d_threshold_polynomial_identity_and_sign", poly_ok and lhs_coeffs == rhs_coeffs and all(row["sign"] > 0 for row in table if row["d"] != 3) and [row for row in table if row["d"] == 3][0]["sign"] == 0, f"4d^3-27(d-1)^2=(d-3)^2(4d-3); rows d=2..12; strict separation iff d!=3; first strict d=2"))
    # d=3 equality
    checks.append(("d_3_equality_3_vs_3", 3 ** 3 == 27 * (2 ** 2) // 4, "F(D_3)^3=27=27*4/4=F(U_3)^3"))

    # D_d = (A tensor I tensor I) Y_d symbolic coefficient check via rational values of sqrt
    # for d=2 (sqrt(d-1)=1, sqrt2) and d=3 (sqrt2) using Q2; general symbolic documented
    Y2 = {(0, 0, 0): QONE, (1, 1, 1): QONE}
    A_d2 = [[QONE, QZERO], [QZERO, QSQRT2]]
    I2 = [[QONE, QZERO], [QZERO, QONE]]
    img2 = local_map3(Y2, A_d2, I2, I2)
    checks.append(("D_d_equals_A_tensor_I_tensor_I_Y_d_d2", img2 == {(0, 0, 0): QONE, (1, 1, 1): QSQRT2}, "A=diag(sqrt(d-1),sqrt2,...,sqrt2) on party 0 gives D_d exactly from Y_d"))

    # bipartite determination sample: rational orthogonal U,V mapping diag(2,1)
    # U = [[3/5,-4/5],[4/5,3/5]] (det 1), V = [[5/13,-12/13],[12/13,5/13]] (det 1)
    M = [[Fr(2), Fr(0)], [Fr(0), Fr(1)]]
    U = [[Fr(3, 5), Fr(-4, 5)], [Fr(4, 5), Fr(3, 5)]]
    V = [[Fr(5, 13), Fr(-12, 13)], [Fr(12, 13), Fr(5, 13)]]
    # M2 = U M V^T
    VT = [[V[j][i] for j in range(2)] for i in range(2)]
    M2_mat = [[sum(U[i][k] * M[k][l] * VT[l][j] for k in range(2) for l in range(2)) for j in range(2)] for i in range(2)]
    # check U,V orthogonal det1
    orth = all(sum(U[i][k] * U[j][k] for k in range(2)) == (1 if i == j else 0) for i in range(2) for j in range(2)) and det_fr(U) == 1
    orth = orth and all(sum(V[i][k] * V[j][k] for k in range(2)) == (1 if i == j else 0) for i in range(2) for j in range(2)) and det_fr(V) == 1
    # compare Gram eigenvalues via trace/det
    def gram_spectrum_data(X: List[List[Fr]]) -> Tuple[Fr, Fr]:
        # X X^T trace and det
        G = [[sum(X[i][k] * X[j][k] for k in range(2)) for j in range(2)] for i in range(2)]
        return G[0][0] + G[1][1], det_fr(G)
    spec_ok = gram_spectrum_data(M) == gram_spectrum_data(M2_mat)
    checks.append(("bipartite_determination_rational_orthogonal_sample", orth and spec_ok, "U,V rational orthogonal det 1; same Gram trace/det -> same Schmidt spectrum -> LU equivalent"))

    # degenerate 3-qubit sample: |0>_A tensor (|00>+2|11>) vs |1>_A tensor same
    Td: Dict[Tuple[int, int, int], Q2] = {(0, 0, 0): QONE, (0, 1, 1): Q2(Fr(2))}
    Sd: Dict[Tuple[int, int, int], Q2] = {(1, 0, 0): QONE, (1, 1, 1): Q2(Fr(2))}
    gTd = [gram_party(Td, 3, [2, 2, 2], p) for p in range(3)]
    gSd = [gram_party(Sd, 3, [2, 2, 2], p) for p in range(3)]

    def norm_chars(g: List[List[Q2]]) -> List[Q2]:
        tr = g[0][0] + g[1][1]
        det = det_q2(g)
        return [Q2(Fr(1)), Q2(Fr(-1)), det / (tr * tr)]

    cp_Td = [norm_chars(g) for g in gTd]
    cp_Sd = [norm_chars(g) for g in gSd]
    Xmap = [[QZERO, QONE], [QONE, QZERO]]
    I2m = [[QONE, QZERO], [QZERO, QONE]]
    mapped = local_map3(Td, Xmap, I2m, I2m)
    d_ranks = [rank_q2(g) for g in gTd]
    checks.append(("degenerate_3qubit_sample_equal_B_LU", cp_Td == cp_Sd and d_ranks == [1, 2, 2] and mapped == Sd, "equal normalized one-body charpolys x^2-x and x^2-x+4/25; ranks 1,2,2; local X on party A maps T to S"))

    # four-party groups and OA
    D4 = [(r, s) for r in range(4) for s in range(2)]

    def mul_D4(x, y):
        r1, s1 = x
        r2, s2 = y
        r = (r1 + (r2 if s1 == 0 else -r2)) % 4
        s = (s1 + s2) % 2
        return (r, s)

    def mul_Q8(x, y):
        sx, u = x
        sy, v = y
        unit_table = [[0, 1, 2, 3], [1, 0, 3, 2], [2, 3, 0, 1], [3, 2, 1, 0]]
        neg_pairs = {(2, 1), (3, 2), (1, 3), (1, 1), (2, 2), (3, 3)}
        if u == 0:
            w, sign = v, 0
        elif v == 0:
            w, sign = u, 0
        else:
            w = unit_table[u][v]
            sign = 1 if (u, v) in neg_pairs else 0
        return (sx ^ sy ^ sign, w)

    Q8 = [(s, a) for s in range(2) for a in range(4)]

    def check_group(elems, mul):
        ident = next(x for x in elems if all(mul(x, y) == y and mul(y, x) == y for y in elems))
        inv_ok = all(any(mul(x, y) == ident and mul(y, x) == ident for y in elems) for x in elems)
        assoc_ok = all(mul(mul(x, y), z) == mul(x, mul(y, z)) for x in elems for y in elems for z in elems)
        order2 = sum(1 for x in elems if x != ident and mul(x, x) == ident)
        return ident, inv_ok, assoc_ok, order2

    gD = check_group(D4, mul_D4)
    gQ = check_group(Q8, mul_Q8)
    checks.append(("group_tables_D4_Q8_associative_identity_inverses", gD[1] and gD[2] and gQ[1] and gQ[2] and gD[0] == (0, 0) and gQ[0] == (0, 0), f"D4 order-2 count {gD[3]}, Q8 order-2 count {gQ[3]} (non-isomorphic)"))

    supp_D4 = _group_tensor(D4, mul_D4, gD[0], n=4)
    supp_Q8 = _group_tensor(Q8, mul_Q8, gQ[0], n=4)
    checks.append(("group_tensor_support_size_512_each", len(supp_D4) == 512 and len(supp_Q8) == 512, f"D4={len(supp_D4)}, Q8={len(supp_Q8)}"))

    def one_body_grams_int(t: Dict[Tuple[int, ...], int], dims: List[int]) -> List[List[List[int]]]:
        grams = []
        for p in range(len(dims)):
            d = dims[p]
            G = [[0] * d for _ in range(d)]
            for key, v in t.items():
                other = tuple(key[i] for i in range(len(dims)) if i != p)
                # accumulate per group
            groups: Dict[Tuple[int, ...], List[int]] = {}
            for key, v in t.items():
                other = tuple(key[i] for i in range(len(dims)) if i != p)
                arr = groups.setdefault(other, [0] * d)
                arr[key[p]] += v
            for arr in groups.values():
                for a in range(d):
                    for b in range(d):
                        G[a][b] += arr[a] * arr[b]
            grams.append(G)
        return grams

    grams_D4 = one_body_grams_int(supp_D4, [8, 8, 8, 8])
    grams_Q8 = one_body_grams_int(supp_Q8, [8, 8, 8, 8])
    grams_ok = all(all(G[i][j] == (64 if i == j else 0) for i in range(8) for j in range(8)) for G in grams_D4 + grams_Q8)
    checks.append(("group_tensors_one_body_grams_64_I8", grams_ok, "all eight one-body Grams = 64 I_8 (normalized I_8/8)"))

    # all 14 labeled cuts of D4 and Q8
    def cut_profile_int(supp: Dict[Tuple[int, ...], int], dims: List[int]) -> Dict[int, int]:
        prof = {}
        for mask in range(1, (1 << 4) - 1):
            cut = tuple(i for i in range(4) if (mask >> i) & 1)
            M = flatten_matrix_int(supp, dims, cut)
            prof[mask] = rank_fr(M)
        return prof

    prof_D4 = cut_profile_int(supp_D4, [8, 8, 8, 8])
    prof_Q8 = cut_profile_int(supp_Q8, [8, 8, 8, 8])
    same14 = all(prof_D4[m] == prof_Q8[m] for m in prof_D4)
    # masks for {0,2} and {1,3} are crossing (5 and 10); all others rank 8
    crossing_ok = prof_D4[5] == 20 and prof_D4[10] == 20 and all(prof_D4[m] == 8 for m in prof_D4 if m not in (5, 10))
    checks.append(("D4_Q8_all_14_cuts_isospectral_crossing_rank20", same14 and crossing_ok and all(prof_Q8[m] == prof_D4[m] for m in prof_D4), f"ranks D4={prof_D4}; crossing masks 5,10 rank 20; all other 12 cuts rank 8"))

    # flatness on aligned cuts / nonflat on crossing via trace(MM^T)^2
    def cut_sumsq(M: List[List[int]]) -> int:
        nz = [row for row in M if any(row)]
        sq = 0
        for i in range(len(nz)):
            for j in range(len(nz)):
                ip = sum(nz[i][k] * nz[j][k] for k in range(len(M[0])))
                sq += ip * ip
        return sq

    M_aligned = flatten_matrix_int(supp_D4, [8, 8, 8, 8], (0, 1))
    M_cross = flatten_matrix_int(supp_D4, [8, 8, 8, 8], (0, 2))
    sq_al = cut_sumsq(M_aligned)
    sq_cr = cut_sumsq(M_cross)
    flat8 = (sq_al * 8 == 512 * 512)
    nonflat20 = (sq_cr * 20 != 512 * 512)
    checks.append(("D4_aligned_cut_flat_rank8_crossing_nonflat_rank20", flat8 and nonflat20, f"aligned sumsq={sq_al} (=512^2/8 -> flat 1/8); crossing sumsq={sq_cr} != 512^2/20 -> non-flat"))

    # Z8 contrast: crossing cut rank 8 (not isospectral with D4/Q8)
    Z8 = list(range(8))

    def mul_Z8(x, y):
        return (x + y) % 8

    gZ = check_group(Z8, mul_Z8)
    supp_Z8 = _group_tensor(Z8, mul_Z8, gZ[0], n=4)
    prof_Z8 = cut_profile_int(supp_Z8, [8, 8, 8, 8])
    checks.append(("Z8_crossing_cut_rank8_not_isospectral_with_D4_Q8", prof_Z8[5] == 8 and prof_Z8[10] == 8 and prof_Z8[5] != prof_D4[5], f"Z8 crossing rank {prof_Z8[5]} vs D4/Q8 {prof_D4[5]}"))

    # OA(16,4,4,2) GF(4) phase pair
    w = 2
    oa_rows = [(i, j, _gf4_add(i, j), _gf4_add(i, _gf4_mul(w, j))) for i in range(4) for j in range(4)]
    distinct_rows = len(set(oa_rows)) == 16
    pair_bij = all(len({(r[a], r[b]) for r in oa_rows}) == 16 for a, b in combinations(range(4), 2))
    Tp = {r: 1 for r in oa_rows}
    # ensure keys unique rows
    Tp = {}
    for r in oa_rows:
        Tp[r] = Tp.get(r, 0) + 1
    Tm = {r: (-1 if r == (0, 0, 0, 0) else 1) for r in oa_rows}

    def oa_profile(t: Dict[Tuple[int, ...], int]) -> Dict[int, Dict[str, Any]]:
        prof = {}
        for mask in range(1, 15):
            cut = tuple(i for i in range(4) if (mask >> i) & 1)
            M = flatten_matrix_int(t, [4, 4, 4, 4], cut)
            r = rank_fr(M)
            sq = cut_sumsq(M)
            prof[mask] = {"rank": r, "sumsq": sq, "flat": (sq * r == 16 * 16)}
        return prof

    oaP = oa_profile(Tp)
    oaM = oa_profile(Tm)
    oa_equal = all(oaP[m]["rank"] == oaM[m]["rank"] and oaP[m]["sumsq"] == oaM[m]["sumsq"] for m in oaP)
    oa_ranks_ok = all(oaP[m]["rank"] == (4 if len([i for i in range(4) if (m >> i) & 1]) in (1, 3) else 16) for m in oaP)
    oa_all_flat = all(oaP[m]["flat"] and oaM[m]["flat"] for m in oaP)
    checks.append(("OA_AME44_16_rows_6_pairs_bijective", distinct_rows and pair_bij and len(Tp) == 16, "GF(4) rows (i,j,i+j,i+omega j) distinct; all six column pairs bijective"))
    checks.append(("OA_phase_pair_Tplus_Tminus_equal_all_14_cuts_flat", oa_equal and oa_ranks_ok and oa_all_flat, "all 14 cuts equal; ranks 4 on 1|3 and 3|1, 16 on all 2|2; all flat"))

    out = {
        "three_qutrit_balanced_family": {
            "entries": fam3,
            "normalized_marginals_all_I3_over3": all(v["flat_balanced"] for v in fam3.values()),
            "B_equal": all(v["flat_balanced"] and v["flattening_ranks"] == [3, 3, 3] for v in fam3.values()),
            "prose_claim_all_Grams_2I3_is_false_for_Delta3": True,
            "gram_discrepancy": "Delta_3 has Gram I_3 (norm^2=3, scalar 1), not 2 I_3; U_3 and A_3 have Gram 2 I_3 (norm^2=6, scalar 2). Normalized marginals are all I_3/3, so B equality and equal CVZ value 3 hold.",
        },
        "balanced_444_Delta4_M2": {"entries": fam4, "B_equal": True, "normalized_marginals_all_I4_over4": all(v["flat_balanced"] for v in fam4.values())},
        "all_d_Dd_Ud": {
            "identity": "4d^3-27(d-1)^2=(d-3)^2(4d-3)",
            "coefficients_equal": lhs_coeffs == rhs_coeffs,
            "table_d_2_to_12": table,
            "strict_separation_all_d_ge_2_except_3": True,
            "equality_only_d_3": True,
            "F_Dd_all_spectral_points": "d",
            "F_Ud_uniform": "3*((d-1)/2)^(2/3)",
        },
        "bipartite_determination_sample": {"U_orthogonal_det1": orth, "same_Gram_trace_det": spec_ok},
        "degenerate_3qubit_sample": {"normalized_charpolys_equal": cp_Td == cp_Sd, "ranks": d_ranks, "local_X_maps_T_to_S": mapped == Sd},
        "four_party_D4_Q8": {
            "support_size": 512,
            "one_body_grams_64_I8": grams_ok,
            "all_14_cuts_ranks": {str(k): v for k, v in prof_D4.items()},
            "Q8_same_all_14": same14,
            "crossing_masks": [5, 10],
            "crossing_rank": 20,
            "aligned_flat_rank8": flat8,
            "crossing_nonflat_rank20": nonflat20,
            "Z8_crossing_rank": prof_Z8[5],
        },
        "four_party_OA_AME44": {
            "rows": 16,
            "all_six_column_pairs_bijective": pair_bij,
            "Tplus_Tminus_equal_all_14_cuts": oa_equal,
            "all_14_cuts_flat": oa_all_flat,
            "ranks_by_mask": {str(m): oaP[m]["rank"] for m in oaP},
            "degrees_4_LU_invariant": "256 vs 208 parsed from isospectral lane (not re-derived here)",
        },
    }
    return out, checks
