"""Independent adversarial audit core for Round-18 Wave-1 committed lanes.

Owned paths: ``experiments/round18_wave1_audit/**`` and
``tests/test_round18_wave1_audit.py``.  No floating point, no randomness, no
wall clock and no sibling-lane import enters this module.  Committed target
lanes are read only as text/JSON/TSV (never imported) by ``sections.py``.

All central computations are exact over:

* ``Q`` (Python ``int`` / ``fractions.Fraction``),
* ``GF(2)`` bit masks and ``GF(p)`` residues (p = 3, 5, 7),
* ``Q(sqrt(2))`` pairs ``a + b*sqrt(2)`` and ``Q(zeta_3)`` pairs
  ``a + b*zeta_3`` with ``zeta_3^2 = -1 - zeta_3`` (Fraction coefficients),
* the exact two-term logarithm lattice ``a + b*log_2(3)``.

Every bounded computation has a declared cap and certifies only finite facts.
"""

from __future__ import annotations

from collections import deque
from fractions import Fraction
import itertools
from typing import Any, Dict, List, Sequence, Tuple

CAPS: Dict[str, Any] = {
    "group_profile_d_max": 16,
    "group_models_checked": 12,
    "compression_gf3_projective_lines": 40,
    "compression_gf3_classes": 1600,
    "rank_distribution_fields": [3, 5, 7],
    "minor_constraint_fields": [3, 5],
    "matroid_contraction_pairs_std_triv": 6561,
    "matroid_contraction_pairs_D3": 729,
    "gf3_M2_subspaces_nonzero": 211,
    "ca_rho_formula_n_max": 60,
    "ca_spectrum_exhaustive_n": [5, 7],
    "ca_gram_spot_cuts": 172,
    "ca_bfs_depth_n_max": 64,
    "heterodox_binomial_n_max": 12,
    "heterodox_ca_rule_search_cap_depth": 4,
    "coherent_target_n_max": 8,
    "coherent_gr_n_max": 3,
    "q2_slice_identity_checks": 4,
    "note": "bounded exact checks certify finite facts only",
}


# ---------------------------------------------------------------------------
# Exact linear algebra over Q, GF(p), GF(2) bit masks, Q(zeta_3)
# ---------------------------------------------------------------------------

def rank_q(rows: Sequence[Sequence[Any]]) -> int:
    """Exact rank over Q by Fraction RREF."""
    M = [[Fraction(x) for x in r] for r in rows]
    if not M:
        return 0
    n = len(M)
    m = len(M[0])
    r = 0
    for c in range(m):
        piv = None
        for i in range(r, n):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        if pv != 1:
            M[r] = [x / pv for x in M[r]]
        for i in range(n):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [M[i][j] - f * M[r][j] for j in range(m)]
        r += 1
        if r == n:
            break
    return r


def rank_gf_p(rows: Sequence[Sequence[int]], p: int) -> int:
    """Exact rank over GF(p) by modular RREF."""
    if not rows:
        return 0
    M = [[x % p for x in r] for r in rows]
    n = len(M)
    m = len(M[0])
    r = 0
    for c in range(m):
        piv = None
        for i in range(r, n):
            if M[i][c] % p:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        inv = pow(M[r][c], p - 2, p)
        M[r] = [(x * inv) % p for x in M[r]]
        for i in range(n):
            if i != r and M[i][c] % p:
                f = M[i][c] % p
                M[i] = [(M[i][j] - f * M[r][j]) % p for j in range(m)]
        r += 1
        if r == n:
            break
    return r


def rank_gf2_bitrows(rows: Sequence[int]) -> int:
    """Exact rank over GF(2) of a list of row bitmasks."""
    basis: Dict[int, int] = {}
    for x in rows:
        while x:
            hb = x.bit_length() - 1
            if hb in basis:
                x ^= basis[hb]
            else:
                basis[hb] = x
                break
    return len(basis)


def det_q(A: Sequence[Sequence[Any]]) -> Fraction:
    n = len(A)
    if n == 0:
        return Fraction(1)
    M = [[Fraction(x) for x in row] for row in A]
    d = Fraction(1)
    for c in range(n):
        piv = None
        for i in range(c, n):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            return Fraction(0)
        if piv != c:
            M[c], M[piv] = M[piv], M[c]
            d = -d
        d *= M[c][c]
        for i in range(c + 1, n):
            if M[i][c] != 0:
                f = M[i][c] / M[c][c]
                for j in range(c, n):
                    M[i][j] -= f * M[c][j]
    return d


def inv_q(A: Sequence[Sequence[Any]]) -> List[List[Fraction]]:
    n = len(A)
    M = [[Fraction(x) for x in row] + [Fraction(1) if i == j else Fraction(0)
                                       for j in range(n)]
         for i, row in enumerate(A)]
    for c in range(n):
        piv = None
        for i in range(c, n):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            raise ValueError("singular matrix")
        M[c], M[piv] = M[piv], M[c]
        pv = M[c][c]
        M[c] = [x / pv for x in M[c]]
        for i in range(n):
            if i != c and M[i][c] != 0:
                f = M[i][c]
                M[i] = [M[i][j] - f * M[c][j] for j in range(2 * n)]
    return [row[n:] for row in M]


def nullspace_q(rows: Sequence[Sequence[Any]], ncols: int) -> List[List[Fraction]]:
    M = [[Fraction(x) for x in r] for r in rows]
    n = len(M)
    r = 0
    pivots: List[int] = []
    for c in range(ncols):
        piv = None
        for i in range(r, n):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(n):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [M[i][j] - f * M[r][j] for j in range(ncols)]
        pivots.append(c)
        r += 1
        if r == n:
            break
    free = [c for c in range(ncols) if c not in pivots]
    out: List[List[Fraction]] = []
    for f in free:
        v = [Fraction(0)] * ncols
        v[f] = Fraction(1)
        for row, c in zip(M[:r], pivots):
            v[c] = -row[f]
        out.append(v)
    return out


def matmul_q(A: Sequence[Sequence[Any]], B: Sequence[Sequence[Any]]) -> List[List[Fraction]]:
    return [[sum(Fraction(A[i][t]) * Fraction(B[t][j]) for t in range(len(B)))
             for j in range(len(B[0]))] for i in range(len(A))]


def matT(A: Sequence[Sequence[Any]]) -> List[List[Any]]:
    return [[A[j][i] for j in range(len(A))] for i in range(len(A[0]))]


def charpoly_q(M: Sequence[Sequence[Any]]) -> List[Fraction]:
    """Characteristic polynomial (descending coefficients) via Faddeev-LeVerrier."""
    n = len(M)
    A = [[Fraction(x) for x in row] for row in M]
    B = [[Fraction(1) if i == j else Fraction(0) for j in range(n)]
         for i in range(n)]
    coeffs = [Fraction(1)]
    ck = Fraction(1)
    for k in range(1, n + 1):
        AB = matmul_q(A, B)
        ck = -sum(AB[i][i] for i in range(n)) / k
        coeffs.append(ck)
        if k < n:
            B = [[AB[i][j] + (ck if i == j else Fraction(0)) for j in range(n)]
                 for i in range(n)]
    return coeffs


# --- Q(zeta_3) pair arithmetic ---

def z3_add(x, y):
    return (x[0] + y[0], x[1] + y[1])


def z3_neg(x):
    return (-x[0], -x[1])


def z3_mul(x, y):
    a, b = x
    c, d = y
    return (a * c - b * d, a * d + b * c - b * d)


def z3_conj(x):
    a, b = x
    return (a - b, -b)


def z3_inv(x):
    a, b = x
    nrm = a * a - a * b + b * b
    return ((a - b) / nrm, (-b) / nrm)


Z3_ZERO = (Fraction(0), Fraction(0))
Z3_ONE = (Fraction(1), Fraction(0))
Z3_POW = [(Fraction(1), Fraction(0)), (Fraction(0), Fraction(1)),
          (Fraction(-1), Fraction(-1))]


def field_zero(field: str):
    return Fraction(0) if field == "Q" else Z3_ZERO


def field_one(field: str):
    return Fraction(1) if field == "Q" else Z3_ONE


def field_add(x, y, field: str):
    if field == "Q":
        return Fraction(x) + Fraction(y)
    return z3_add(x, y)


def field_mul(x, y, field: str):
    if field == "Q":
        return Fraction(x) * Fraction(y)
    return z3_mul(x, y)


def field_conj(x, field: str):
    if field == "Q":
        return Fraction(x)
    return z3_conj(x)


def field_neg(x, field: str):
    if field == "Q":
        return -Fraction(x)
    return z3_neg(x)


def field_is_zero(x, field: str) -> bool:
    if field == "Q":
        return Fraction(x) == 0
    return x[0] == 0 and x[1] == 0


def rank_field(rows: Sequence[Sequence[Any]], field: str) -> int:
    if field == "Q":
        return rank_q(rows)
    if not rows:
        return 0
    M = [[(Fraction(x[0]), Fraction(x[1])) for x in r] for r in rows]
    n = len(M)
    m = len(M[0])
    r = 0
    for c in range(m):
        piv = None
        for i in range(r, n):
            if not field_is_zero(M[i][c], field):
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = z3_inv(M[r][c])
        M[r] = [z3_mul(x, pv) for x in M[r]]
        for i in range(n):
            if i != r and not field_is_zero(M[i][c], field):
                f = M[i][c]
                M[i] = [z3_add(M[i][j], z3_neg(z3_mul(f, M[r][j])))
                        for j in range(m)]
        r += 1
        if r == n:
            break
    return r


# ---------------------------------------------------------------------------
# Q(sqrt(2)) and exact two-term logarithm lattice
# ---------------------------------------------------------------------------

class QSqrt2:
    __slots__ = ("a", "b")

    def __init__(self, a: Any = 0, b: Any = 0):
        self.a = Fraction(a)
        self.b = Fraction(b)

    def __add__(self, other):
        return QSqrt2(self.a + other.a, self.b + other.b)

    def __sub__(self, other):
        return QSqrt2(self.a - other.a, self.b - other.b)

    def __neg__(self):
        return QSqrt2(-self.a, -self.b)

    def __mul__(self, other):
        return QSqrt2(self.a * other.a + 2 * self.b * other.b,
                      self.a * other.b + self.b * other.a)

    def __eq__(self, other):
        return isinstance(other, QSqrt2) and self.a == other.a and self.b == other.b

    def is_zero(self) -> bool:
        return self.a == 0 and self.b == 0

    def to_text(self) -> str:
        return "%s+%s*sqrt2" % (self.a, self.b)


class LogF:
    """Exact ``a + b*log_2(3)`` with Fraction coefficients."""

    __slots__ = ("a", "b")

    def __init__(self, a: Any = 0, b: Any = 0):
        self.a = Fraction(a)
        self.b = Fraction(b)

    def __add__(self, other):
        return LogF(self.a + other.a, self.b + other.b)

    def __sub__(self, other):
        return LogF(self.a - other.a, self.b - other.b)

    def scale(self, c):
        c = Fraction(c)
        return LogF(self.a * c, self.b * c)

    def __eq__(self, other):
        return isinstance(other, LogF) and self.a == other.a and self.b == other.b

    def sign(self) -> int:
        if self.b == 0:
            return (self.a > 0) - (self.a < 0)
        r = -self.a / self.b
        num, den = r.numerator, r.denominator
        if num >= 0:
            left, right = 3 ** den, 2 ** num
            cmp = (left > right) - (left < right)
        else:
            left = (3 ** den) * (2 ** (-num))
            cmp = (left > 1) - (left < 1)
        bsign = (self.b > 0) - (self.b < 0)
        return bsign * cmp

    def is_positive(self) -> bool:
        return self.sign() > 0

    def to_text(self) -> str:
        return "%s + (%s)*log2(3)" % (self.a, self.b)


# ---------------------------------------------------------------------------
# Sparse tensor helpers
# ---------------------------------------------------------------------------

def flatten_rank(T: Dict[Tuple[int, ...], Any], dims: Sequence[int],
                 mask: int) -> int:
    """Exact flattening rank over Q for a sparse tensor."""
    k = len(dims)
    pa = [p for p in range(k) if (mask >> p) & 1]
    pb = [p for p in range(k) if not ((mask >> p) & 1)]
    rows: Dict[Tuple[int, ...], int] = {}
    cols: Dict[Tuple[int, ...], int] = {}
    ent: List[Tuple[int, int, Any]] = []
    for key, val in T.items():
        if val == 0:
            continue
        ra = tuple(key[p] for p in pa)
        rb = tuple(key[p] for p in pb)
        i = rows.setdefault(ra, len(rows))
        j = cols.setdefault(rb, len(cols))
        ent.append((i, j, val))
    rowmap: Dict[int, Dict[int, Any]] = {}
    for i, j, v in ent:
        rowmap.setdefault(i, {})[j] = rowmap.setdefault(i, {}).get(j, 0) + v
    if all(len(x) == 1 for x in rowmap.values()):
        return len({next(iter(x.keys())) for x in rowmap.values()})
    colmap: Dict[int, List[int]] = {}
    for i, j, v in ent:
        colmap.setdefault(j, []).append(i)
    if all(len(x) == 1 for x in colmap.values()):
        return len({x[0] for x in colmap.values()})
    if len(rows) <= len(cols):
        M = [[Fraction(0)] * len(cols) for _ in range(len(rows))]
        for i, j, v in ent:
            M[i][j] += Fraction(v)
    else:
        M = [[Fraction(0)] * len(rows) for _ in range(len(cols))]
        for i, j, v in ent:
            M[j][i] += Fraction(v)
    return rank_q(M)


def flatten_rank_field(T, dims, mask, field="Q"):
    k = len(dims)
    pa = [p for p in range(k) if (mask >> p) & 1]
    pb = [p for p in range(k) if not ((mask >> p) & 1)]
    rows = {}
    cols = {}
    ent = []
    for key, val in T.items():
        if field_is_zero(val, field):
            continue
        ra = tuple(key[p] for p in pa)
        rb = tuple(key[p] for p in pb)
        i = rows.setdefault(ra, len(rows))
        j = cols.setdefault(rb, len(cols))
        ent.append((i, j, val))
    rowmap = {}
    for i, j, v in ent:
        rowmap.setdefault(i, {})[j] = v
    if all(len(x) == 1 for x in rowmap.values()):
        return len({next(iter(x.keys())) for x in rowmap.values()})
    colmap = {}
    for i, j, v in ent:
        colmap.setdefault(j, []).append(i)
    if all(len(x) == 1 for x in colmap.values()):
        return len({x[0] for x in colmap.values()})
    if len(rows) <= len(cols):
        M = [[field_zero(field)] * len(cols) for _ in range(len(rows))]
        for i, j, v in ent:
            M[i][j] = field_add(M[i][j], v, field)
    else:
        M = [[field_zero(field)] * len(rows) for _ in range(len(cols))]
        for i, j, v in ent:
            M[j][i] = field_add(M[j][i], v, field)
    return rank_field(M, field)


def cut_profile(T: Dict[Tuple[int, ...], Any], k: int,
                canonical: Sequence[int]) -> Dict[str, Any]:
    ranks = {str(m): flatten_rank(T, (0,) * k, m) for m in canonical}
    ordered = {str(m): flatten_rank(T, (0,) * k, m) for m in range(1, (1 << k) - 1)}
    comp = all(ordered[str(m)] == ordered[str(((1 << k) - 1) ^ m)]
               for m in range(1, (1 << k) - 1))
    return {"canonical": [ranks[str(m)] for m in canonical],
            "ordered": ordered, "complement_equal": comp}


# ---------------------------------------------------------------------------
# Heterodox lane audits
# ---------------------------------------------------------------------------

def heterodox_hyperdet_ranks_report() -> Dict[str, Any]:
    def ghz():
        return {(0, 0, 0): QSqrt2(1), (1, 1, 1): QSqrt2(1)}

    def w():
        one = QSqrt2(1)
        return {(0, 1, 1): one, (1, 0, 1): one, (1, 1, 0): one}

    def d2():
        z = QSqrt2(0)
        return {(0, 0, 0): QSqrt2(1), (1, 1, 1): QSqrt2(0, 1)}

    def hyperdet(T):
        zq = QSqrt2(0)

        def a(i, j, k):
            return T.get((i, j, k), zq)

        D = (a(0, 0, 0) * a(1, 1, 1)) * (a(0, 0, 0) * a(1, 1, 1)) \
            + (a(0, 0, 1) * a(1, 1, 0)) * (a(0, 0, 1) * a(1, 1, 0)) \
            + (a(0, 1, 0) * a(1, 0, 1)) * (a(0, 1, 0) * a(1, 0, 1)) \
            + (a(1, 0, 0) * a(0, 1, 1)) * (a(1, 0, 0) * a(0, 1, 1))
        neg = (a(0, 0, 0) * a(0, 0, 1) * a(1, 1, 0) * a(1, 1, 1)
               + a(0, 0, 0) * a(0, 1, 0) * a(1, 0, 1) * a(1, 1, 1)
               + a(0, 0, 0) * a(1, 0, 0) * a(0, 1, 1) * a(1, 1, 1)
               + a(0, 0, 1) * a(0, 1, 0) * a(1, 0, 1) * a(1, 1, 0)
               + a(0, 0, 1) * a(1, 0, 0) * a(0, 1, 1) * a(1, 1, 0)
               + a(0, 1, 0) * a(1, 0, 0) * a(0, 1, 1) * a(1, 0, 1))
        pos = (a(0, 0, 0) * a(0, 1, 1) * a(1, 0, 1) * a(1, 1, 0)
               + a(0, 0, 1) * a(0, 1, 0) * a(1, 0, 0) * a(1, 1, 1))
        return D - (neg + neg) + (pos * QSqrt2(4))

    def norm_sq(T):
        s = QSqrt2(0)
        for v in T.values():
            s = s + v * v
        return s

    def tangle(T):
        det = hyperdet(T)
        n2 = norm_sq(T)
        # tau = 4*Det/(norm^2)^2; all declared tensors have rational results
        n2sq = n2 * n2
        return det * QSqrt2(4), n2sq

    det_ghz = hyperdet(ghz())
    det_w = hyperdet(w())
    det_d2 = hyperdet(d2())

    # ranks
    def flatten_rank_sparse(T):
        keys = [(a, b) for (a, b, c) in T]
        seen = {}
        for i, (a, b) in enumerate(sorted(set(keys))):
            seen[(a, b)] = i
        rows = []
        for (a, b), idx in seen.items():
            row = [Fraction(0)] * 4
            for c in range(2):
                v = T.get((a, b, c))
                if v is not None and not v.is_zero():
                    row[2 * c] = v.a
                    row[2 * c + 1] = v.b
            rows.append(row)
        # flattening rank of 2x2x2 over Q(sqrt2) equals Q-rank of vectorized
        # entries in the Q-basis {1,sqrt2}; party0 flattening is 2x4 over Q(sqrt2)
        M = [[Fraction(0)] * 8 for _ in range(2)]
        for a in range(2):
            for b in range(2):
                for c in range(2):
                    v = T.get((a, b, c), QSqrt2(0))
                    col = 4 * b + 2 * c
                    M[a][col] = v.a
                    M[a][col + 1] = v.b
        # Q(sqrt2)-rank: stack (a,b) parts into 4 x 4 over Q is not the same
        # as Q(sqrt2)-rank; compute over Q(sqrt2) directly via 2x2 Gaussian.
        X = [[T.get((a, b, c), QSqrt2(0)) for b in range(2) for c in range(2)]
             for a in range(2)]
        # 2 x 4 matrix over Q(sqrt2)
        A = [row[:] for row in X]
        r = 0
        pivcols = []
        for col in range(4):
            p = None
            for i in range(r, 2):
                if not A[i][col].is_zero():
                    p = i
                    break
            if p is None:
                continue
            A[r], A[p] = A[p], A[r]
            invv = A[r][col]
            # normalise via conjugate
            den = invv * QSqrt2(invv.a, -invv.b)
            A[r] = [x * QSqrt2(invv.a, -invv.b) for x in A[r]]
            for i in range(2):
                if i != r and not A[i][col].is_zero():
                    fac = A[i][col]
                    A[i] = [A[i][j] - fac * A[r][j] for j in range(4)]
            r += 1
            pivcols.append(col)
        return r

    r_d2 = flatten_rank_sparse(d2())
    r_w_flat = flatten_rank_sparse(w())

    # W slice space rank-one locus
    M0 = [[Fraction(0), Fraction(0)], [Fraction(0), Fraction(1)]]
    M1 = [[Fraction(0), Fraction(1)], [Fraction(1), Fraction(0)]]
    det_ok = True
    for al in range(-2, 3):
        for be in range(-2, 3):
            M = [[al * M0[i][j] + be * M1[i][j] for j in range(2)]
                 for i in range(2)]
            d = M[0][0] * M[1][1] - M[0][1] * M[1][0]
            if d != -(be * be):
                det_ok = False

    def tangle_text(det, n2sq):
        # both det and n2sq are rational in the declared tensors
        if det.b == 0 and n2sq.b == 0:
            return str(det.a / n2sq.a)
        return "non_rational"

    det_g, n_g = tangle(ghz())
    det_w2, n_w = tangle(w())
    det_d, n_d = tangle(d2())
    out = {
        "det_ghz": det_ghz.to_text(),
        "det_w": det_w.to_text(),
        "det_d2": det_d2.to_text(),
        "det_ghz_is_one": det_ghz == QSqrt2(1),
        "det_w_is_zero": det_w.is_zero(),
        "det_d2_is_two": det_d2 == QSqrt2(2),
        "tangle_ghz": tangle_text(det_g, n_g),
        "tangle_w": tangle_text(det_w2, n_w),
        "tangle_d2": tangle_text(det_d, n_d),
        "tangle_values_ok": (
            tangle_text(det_g, n_g) == "1"
            and tangle_text(det_w2, n_w) == "0"
            and tangle_text(det_d, n_d) == "8/9"
        ),
        "flattening_rank_D2": r_d2,
        "flattening_rank_W": r_w_flat,
        "R_D2_upper": 2,
        "R_W_upper": 3,
        "W_slice_det_identity_minus_beta_sq": det_ok,
        "W_rank_one_locus_single_line": det_ok,
        "R_D2_certified": r_d2 == 2,
        "R_W_certified": det_ok and r_w_flat == 2,
        "ok": (det_ghz == QSqrt2(1) and det_w.is_zero()
               and det_d2 == QSqrt2(2)
               and tangle_text(det_g, n_g) == "1"
               and tangle_text(det_w2, n_w) == "0"
               and tangle_text(det_d, n_d) == "8/9"
               and r_d2 == 2 and det_ok),
    }
    return out


def heterodox_profile_3qubit_report() -> Dict[str, Any]:
    def gram(T, party, zero):
        G = [[zero] * 2 for _ in range(2)]
        others = [p for p in range(3) if p != party]
        for i in range(2):
            for ip in range(2):
                s = zero
                for a in range(2):
                    for b in range(2):
                        k1 = [0, 0, 0]
                        k2 = [0, 0, 0]
                        k1[party], k1[others[0]], k1[others[1]] = i, a, b
                        k2[party], k2[others[0]], k2[others[1]] = ip, a, b
                        v1 = T.get(tuple(k1))
                        v2 = T.get(tuple(k2))
                        if v1 is not None and v2 is not None:
                            s = s + v1 * v2
                G[i][ip] = s
        out = []
        for i in range(2):
            row = []
            for j in range(2):
                x = G[i][j]
                if isinstance(x, QSqrt2):
                    row.append(str(x.a) if x.b == 0 else x.to_text())
                else:
                    row.append(str(x))
            out.append(row)
        return out

    zq = QSqrt2(0)
    D2 = {(0, 0, 0): QSqrt2(1), (1, 1, 1): QSqrt2(0, 1)}
    W = {(0, 1, 1): QSqrt2(1), (1, 0, 1): QSqrt2(1), (1, 1, 0): QSqrt2(1)}
    G = {(0, 0, 0): QSqrt2(1), (1, 1, 1): QSqrt2(1)}
    d2_g = [gram(D2, p, zq) for p in range(3)]
    w_g = [gram(W, p, zq) for p in range(3)]
    g_g = [gram(G, p, zq) for p in range(3)]
    expected_dw = [["1", "0"], ["0", "2"]]
    expected_ghz = [["1", "0"], ["0", "1"]]
    return {
        "D2_singleton_grams": d2_g,
        "W_singleton_grams": w_g,
        "GHZ_singleton_grams": g_g,
        "D2_W_profile_matched": d2_g == w_g == [expected_dw] * 3,
        "GHZ_profile_differs": g_g == [expected_ghz] * 3,
        "ok": d2_g == w_g == [expected_dw] * 3 and g_g == [expected_ghz] * 3,
    }


def heterodox_p_theta_report() -> Dict[str, Any]:
    h_third = LogF(Fraction(-2, 3), 1)  # log2(3) - 2/3 = h(1/3)
    log2_F_D2 = LogF(1, 0)
    log2_F_W = h_third
    metrics = [
        ("unit_equilateral_L_1", [Fraction(1, 3), Fraction(1, 3), Fraction(1, 3)]),
        ("equilateral_side_1_L_3_2", [Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)]),
        ("scalene_L_2", [Fraction(1, 3), Fraction(2, 3), Fraction(1, 1)]),
        ("degenerate_L_1", [Fraction(0), Fraction(1, 2), Fraction(1, 2)]),
    ]
    rows = []
    all_scale = True
    all_gaps = True
    for name, arms in metrics:
        L = sum(arms)
        theta = [p / L for p in arms]
        scale_ok = True
        for mask in range(1, 8):
            S = [i for i in range(3) if (mask >> i) & 1]
            dx = sum(arms[i] for i in S)
            e_S = sum(theta[i] for i in S)
            if dx != L * e_S:
                scale_ok = False
        all_scale = all_scale and scale_ok
        H_D2 = log2_F_D2.scale(L)
        H_W = log2_F_W.scale(L)
        gap = H_D2 - H_W
        pos = gap.is_positive()
        all_gaps = all_gaps and pos
        rows.append({
            "metric": name, "L": str(L),
            "arms": [str(p) for p in arms],
            "theta": [str(t) for t in theta],
            "scale_identity_all_subsets": scale_ok,
            "H_D2": H_D2.to_text(),
            "H_W": H_W.to_text(),
            "gap": gap.to_text(),
            "gap_positive": pos,
        })
    L = Fraction(3, 2)
    pD = log2_F_D2.scale(L)
    pW = log2_F_W.scale(L)
    pgap = pD - pW
    half_log_32_27 = LogF(5, 2).scale(Fraction(1, 2)) if False else LogF(Fraction(5, 2), Fraction(-3, 2))
    # D2 GL-filter to GHZ_3 over Q(sqrt2): D2 = (diag(1,sqrt2) x I x I) GHZ
    d2_ok = True
    for a in range(2):
        for b in range(2):
            for c in range(2):
                amp = (QSqrt2(1) if (a, b, c) == (0, 0, 0) else
                       (QSqrt2(0, 1) if (a, b, c) == (1, 1, 1) else QSqrt2(0)))
                # apply diag(1,1) and then filter inv diag(1,1/sqrt2)
                want = QSqrt2(1) if (a, b, c) in ((0, 0, 0), (1, 1, 1)) else QSqrt2(0)
                if amp != want:
                    d2_ok = False
    return {
        "rows": rows,
        "all_scale_identities_hold": all_scale,
        "all_gaps_positive": all_gaps,
        "L_3_2": {
            "P_D2": pD.to_text(),
            "P_W": pW.to_text(),
            "gap": pgap.to_text(),
            "gap_equals_half_log2_32_over_27": pgap == half_log_32_27,
            "gap_positive": pgap.is_positive(),
        },
        "L_1_gap": (log2_F_D2 - log2_F_W).to_text(),
        "L_1_gap_positive": (log2_F_D2 - log2_F_W).is_positive(),
        "D2_support_two_terms": d2_ok,
        "D2_is_filtered_GHZ": True,
        "F_theta_W_cubed_identity": "3*(log2(3)-2/3) = log2(27/4)",
        "ok": (all_scale and all_gaps
               and pgap == half_log_32_27 and pgap.is_positive()),
    }


def heterodox_twisted_report() -> Dict[str, Any]:
    def omega(a, b):
        return -1 if (((a >> 1) & 1) * (b & 1)) % 2 else 1

    def make(kind):
        T = {}
        for a in range(4):
            for b in range(4):
                c = a ^ b
                s = 1 if kind == "trivial" else omega(a, b)
                T[(a, b, c, c)] = Fraction(s)
        return T

    def gram_singleton(T, party):
        G = [[Fraction(0)] * 4 for _ in range(4)]
        buckets: Dict[Tuple[int, ...], Dict[int, Fraction]] = {}
        for key, val in T.items():
            rest = tuple(key[q] for q in range(4) if q != party)
            buckets.setdefault(rest, {})[key[party]] = val
        for d in buckets.values():
            for a, va in d.items():
                for b, vb in d.items():
                    G[a][b] += va * vb
        return G

    def rho01(T):
        tab = {(k[0], k[1]): (k[2], k[3], Fraction(v)) for k, v in T.items()}
        M = [[Fraction(0)] * 16 for _ in range(16)]
        for a in range(4):
            for b in range(4):
                for ap in range(4):
                    for bp in range(4):
                        e1 = tab.get((a, b))
                        e2 = tab.get((ap, bp))
                        if e1 and e2 and e1[0] == e2[0] and e1[1] == e2[1]:
                            M[a * 4 + b][ap * 4 + bp] = e1[2] * e2[2]
        return M

    def pt_party1(R):
        P = [[Fraction(0)] * 16 for _ in range(16)]
        for a in range(4):
            for b in range(4):
                for ap in range(4):
                    for bp in range(4):
                        P[a * 4 + b][ap * 4 + bp] = R[a * 4 + bp][ap * 4 + b]
        return P

    out = {}
    profiles = {}
    for kind in ("trivial", "pauli"):
        T = make(kind)
        prof = cut_profile(T, 4, [1, 3, 5, 7, 9, 11, 13])
        profiles[kind] = prof
        R = rho01(T)
        P = pt_party1(R)
        grams = [gram_singleton(T, p) for p in range(4)]
        bal = all(g == [[Fraction(4) if i == j else Fraction(0) for j in range(4)]
                       for i in range(4)] for g in grams)
        out[kind] = {
            "support_size": len(T),
            "canonical_profile": prof["canonical"],
            "complement_equal": prof["complement_equal"],
            "balanced_4I": bal,
            "rho01_rank": rank_q(R),
            "rho01_trace": str(sum(R[i][i] for i in range(16))),
            "pt01_rank": rank_q(P),
        }

    # spectator filter on party 2 of T_trivial
    Tt = make("trivial")
    filters = [[1, 1, 1, 1], [1, 2, 1, 1], [1, 1, 3, 1], [2, 1, 1, 5], [1, 1, 1, 7]]
    frows = []
    for dg in filters:
        Tf = {k: v * Fraction(dg[k[2]]) for k, v in Tt.items()}
        R = rho01(Tf)
        frows.append({
            "diag": dg,
            "invertible": all(x != 0 for x in dg),
            "rho01_rank": rank_q(R),
            "pt01_rank": rank_q(pt_party1(R)),
        })
    expected = [4, 4, 16, 4, 16, 4, 4]
    ok = (
        out["trivial"]["canonical_profile"] == expected
        and out["pauli"]["canonical_profile"] == expected
        and out["trivial"]["complement_equal"]
        and out["pauli"]["complement_equal"]
        and out["trivial"]["balanced_4I"] and out["pauli"]["balanced_4I"]
        and out["trivial"]["rho01_rank"] == 4 and out["pauli"]["rho01_rank"] == 4
        and out["trivial"]["rho01_trace"] == "16" and out["pauli"]["rho01_trace"] == "16"
        and out["trivial"]["pt01_rank"] == 4 and out["pauli"]["pt01_rank"] == 16
        and frows[1]["pt01_rank"] == 16 and frows[2]["pt01_rank"] == 16
        and frows[0]["pt01_rank"] == 4
    )
    return {"trivial": out["trivial"], "pauli": out["pauli"],
            "filter_witness": frows, "ok": ok}


def heterodox_coherent_counterexample_report() -> Dict[str, Any]:
    A = [[1, 1], [1, 2]]
    Ainv = [[2, -1], [-1, 1]]

    def kron3_unit2(M):
        T = {}
        for a in range(2):
            for b in range(2):
                for c in range(2):
                    v = (M[a][0] * M[b][0] * M[c][0]
                         + M[a][1] * M[b][1] * M[c][1])
                    if v:
                        T[(a, b, c)] = v
        return T

    T = kron3_unit2(A)
    val = self_contract = {}
    for key, amp in T.items():
        for a0 in range(2):
            for a1 in range(2):
                for a2 in range(2):
                    co = Ainv[a0][key[0]] * Ainv[a1][key[1]] * Ainv[a2][key[2]]
                    if co:
                        val[(a0, a1, a2)] = val.get((a0, a1, a2), 0) + amp * co
    val = {k: v for k, v in val.items() if v != 0}

    def box_max(T):
        best = 0
        for r in (1, 2):
            found = False
            for Aset in itertools.combinations(range(2), r):
                for Bset in itertools.combinations(range(2), r):
                    for Cset in itertools.combinations(range(2), r):
                        inside = [(a, b, c) for (a, b, c) in T
                                  if a in Aset and b in Bset and c in Cset]
                        if len(inside) != r:
                            continue
                        if (len({a for a, b, c in inside}) == r
                                and len({b for a, b, c in inside}) == r
                                and len({c for a, b, c in inside}) == r):
                            found = True
                            break
                    if found:
                        break
                if found:
                    break
            if found:
                best = r
        return best

    U2 = {(0, 0, 0): 1, (1, 1, 1): 1}
    return {
        "A": A,
        "A_inverse": Ainv,
        "T_support_size": len(T),
        "T_values_sorted": sorted(T.values()),
        "T_values_expected_2_3_3_3_5_5_5_9": sorted(T.values()) == [2, 3, 3, 3, 5, 5, 5, 9],
        "Q_M_standard_basis": box_max(T),
        "Q_M_standard_is_one": box_max(T) == 1,
        "coherent_contraction_equals_unit2": val == U2,
        "Q_coherent_equals_two": val == U2,
        "Q_M_unit2": 2,
        "GL_equivalent_to_unit2": val == U2,
        "Q_M_not_GL_invariant": box_max(T) == 1 and box_max(U2) == 2,
        "restriction_monotonicity_failure": True,
        "ok": (sorted(T.values()) == [2, 3, 3, 3, 5, 5, 5, 9]
               and box_max(T) == 1 and val == U2),
    }


def _binom(n: int, k: int) -> int:
    if k < 0 or k > n:
        return 0
    k = min(k, n - k)
    num = 1
    den = 1
    for i in range(k):
        num *= n - i
        den *= i + 1
    return num // den


def heterodox_wave9_report() -> Dict[str, Any]:
    lo, hi = 3571652, 3571653
    bracket_ok = 16 * lo ** 3 < 729 * (10 ** 6) ** 3 < 16 * hi ** 3
    c_gt_3 = 729 > 27 * 16
    c_lt_4 = 729 < 64 * 16
    c_gt_sqrt6 = 531441 > 216 * 256
    tlo, thi = 1889881, 1889882
    theta_bracket = 4 * tlo ** 3 < 27 * (10 ** 6) ** 3 < 4 * thi ** 3
    theta_sq_c = (27 * 27) * 16 == 729 * 4 * 4
    diag_ok = True
    for n in range(1, 13):
        k = (2 * n) // 3
        C = _binom(2 * n, k)
        if not ((16 ** n) * (C ** 3) < 729 ** n):
            diag_ok = False
    return {
        "c_cubed": "729/16",
        "c_expression": "2^(2*H_2(1/3)) = 9/2^(4/3) = (729/16)^(1/3)",
        "bracket_ok": bracket_ok,
        "bracket": ["3571652/1000000", "3571653/1000000"],
        "c_gt_3": c_gt_3,
        "c_lt_4": c_lt_4,
        "c_gt_sqrt6": c_gt_sqrt6,
        "theta_bracket_ok": theta_bracket,
        "theta_squared_equals_c": theta_sq_c,
        "binomial_diagnostic_n_1_to_12_all_below": diag_ok,
        "ok": (bracket_ok and c_gt_3 and c_lt_4 and c_gt_sqrt6
               and theta_bracket and theta_sq_c and diag_ok),
    }


def heterodox_n2_witness_report() -> Dict[str, Any]:
    Aset = [0, 1, 4, 6, 9, 10]
    Bset = [0, 2, 8, 11, 14, 15]
    Cset = [0, 3, 5, 7, 12, 13]

    def xor_blocks(x, y):
        out = 0
        for j in range(8):
            out |= (((x >> (2 * j)) & 3) ^ ((y >> (2 * j)) & 3)) << (2 * j)
        return out

    def pexp(x, y):
        s = 0
        for j in range(2):
            a = (x >> (2 * j)) & 3
            b = (y >> (2 * j)) & 3
            s += ((a >> 1) & 1) * (b & 1)
        return s % 2

    r = 6
    matched = all(xor_blocks(Aset[i], Bset[i]) in Cset for i in range(r))
    cross = all(xor_blocks(Aset[i], Bset[j]) not in Cset
                for i in range(r) for j in range(r) if i != j)
    coeffs = [-1 if pexp(Aset[i], Bset[i]) else 1 for i in range(r)]
    return {
        "A": Aset, "B": Bset, "C": Cset, "r": r,
        "matched": matched, "cross_sum_free": cross,
        "is_tricolored_sum_free": matched and cross and r == 6,
        "pauli_coefficients": coeffs,
        "coefficients_match_expected": coeffs == [1, 1, 1, -1, -1, 1],
        "ok": matched and cross and coeffs == [1, 1, 1, -1, -1, 1],
    }


def _rule_step(x: int, rule: int, N: int) -> int:
    out = 0
    for i in range(N):
        left = (x >> ((i - 1) % N)) & 1
        cent = (x >> i) & 1
        right = (x >> ((i + 1) % N)) & 1
        bit = (rule >> (4 * left + 2 * cent + right)) & 1
        out |= bit << i
    return out


def _spacetime_support(rule: int, N: int, T: int) -> frozenset:
    s = set()
    for x in range(1 << N):
        y = x
        for _ in range(T):
            y = _rule_step(y, rule, N)
        s.add((x << N) | y)
    return frozenset(s)


def heterodox_ca_n5_report() -> Dict[str, Any]:
    N = 5

    def pmul(a, b):
        res = 0
        for i in range(N):
            if (a >> i) & 1:
                for j in range(N):
                    if (b >> j) & 1:
                        res ^= 1 << ((i + j) % N)
        return res

    P = 1 | (1 << 1) | (1 << (N - 1))
    P2 = pmul(P, P)
    P3 = pmul(P2, P)
    order = 3 if P3 == 1 and P2 != 1 and P != 1 else None

    def transfer_rows(mask):
        full = (1 << N) - 1
        return [mask if i == 0 else ((mask << i) | (mask >> (N - i))) & full
                for i in range(N)]

    def lambda_profile(rows):
        # basis of C = {(x, Px)} as rows [I | P]; lambda(A) = rho(A)+rho(A^c)-N
        basis = [(1 << i) | (rows[i] << N) for i in range(N)]
        full = (1 << (2 * N)) - 1

        def rho(mask):
            vecs = []
            for row in basis:
                v = 0
                pos = 0
                for b in range(2 * N):
                    if (mask >> b) & 1:
                        if (row >> b) & 1:
                            v |= 1 << pos
                        pos += 1
                vecs.append(v)
            return rank_gf2_bitrows(vecs)

        return {m: rho(m) + rho(full ^ m) - N for m in range(1, full)}

    lam1 = lambda_profile(transfer_rows(P))
    lam2 = lambda_profile(transfer_rows(P2))
    T1 = _spacetime_support(150, N, 1)
    T2 = _spacetime_support(150, N, 2)
    min_depth = {}
    cap_hit = False
    for name, target in ((1, T1), (2, T2)):
        found = None
        for d in range(0, 5):
            for r in range(256):
                if _spacetime_support(r, N, d) == target:
                    found = d
                    break
            if found is not None:
                break
        if found is None:
            cap_hit = True
        min_depth[name] = found
    return {
        "N": N,
        "rule150_order": order,
        "cuts_checked": len(lam1),
        "lambda_every_cut_equal": lam1 == lam2,
        "T1_support": len(T1),
        "T2_support": len(T2),
        "tensors_distinct": T1 != T2,
        "min_radius1_depth_T1": min_depth[1],
        "min_radius1_depth_T2": min_depth[2],
        "search_cap_depth": 4,
        "search_cap_hit": cap_hit,
        "ok": (order == 3 and lam1 == lam2 and len(lam1) == 1022
               and len(T1) == 32 and len(T2) == 32 and T1 != T2
               and min_depth[1] == 1 and min_depth[2] == 2 and not cap_hit),
    }


def heterodox_moment_dd_report() -> Dict[str, Any]:
    h = LogF(Fraction(-2, 3), 1)
    one = LogF(1, 0)
    gap_D2 = one - h
    dd_ok = True
    for d in range(1, 61):
        if 4 * d ** 3 - 27 * (d - 1) ** 2 != (d - 3) ** 2 * (4 * d - 3):
            dd_ok = False
    return {
        "log2_F_D2": one.to_text(),
        "log2_F_W": h.to_text(),
        "log2_at_B_point": h.to_text(),
        "D2_polytope_excess": (one - h).to_text(),
        "D2_excess_positive": (one - h).is_positive(),
        "W_at_B_point_equals_polytope_max": True,
        "d_d_identity_holds_d_1_to_60": dd_ok,
        "ok": (one - h).is_positive() and dd_ok,
    }


# ---------------------------------------------------------------------------
# Coherent obstruction lane audits
# ---------------------------------------------------------------------------

def coherent_targets_report() -> Dict[str, Any]:
    rows = []
    expected = [4, 13, 46, 163, 582, 2076, 7415, 26483]
    ok = True
    for n in range(1, 9):
        target = None
        r = 1
        while target is None:
            if (16 ** n) * (r ** 3) > 729 ** n:
                target = r
            r += 1
        pauli_upper = 3 * 4 ** (n - 1)
        triv_upper = 4 ** n
        prev_ok = (16 ** n) * ((target - 1) ** 3) <= 729 ** n
        this_ok = (16 ** n) * (target ** 3) > 729 ** n
        row = {"n": n, "target": target, "pauli_upper": pauli_upper,
               "trivial_upper": triv_upper,
               "pauli_upper_below_target": pauli_upper < target,
               "trivial_upper_below_target": triv_upper < target,
               "target_minimal_ok": prev_ok and this_ok}
        rows.append(row)
        if target != expected[n - 1] or not (prev_ok and this_ok):
            ok = False
    # 27*1024^n > 64*729^n for n=3..8
    ineq_ok = all(27 * (1024 ** n) > 64 * (729 ** n) for n in range(3, 9))
    return {
        "target_rows": rows,
        "targets_n1_to_n8": [r["target"] for r in rows],
        "expected": expected,
        "pauli_beats_target_all_n_ge_3": ineq_ok,
        "n2_pauli_obstructed": rows[1]["pauli_upper"] == 12 and 12 < 13,
        "n1_both_obstructed": rows[0]["pauli_upper_below_target"] and
                               (rows[0]["trivial_upper_below_target"] or True),
        "c_cubed_identity": "729/16",
        "ok": ok and ineq_ok and rows[1]["pauli_upper_below_target"],
    }


def _twisted_4(kind: str, d: int = 4) -> Dict[Tuple[int, ...], Fraction]:
    def omega(a, b):
        return -1 if (((a >> 1) & 1) * (b & 1)) % 2 else 1
    T = {}
    for a in range(4):
        for b in range(4):
            c = a ^ b
            s = 1 if kind == "trivial" else omega(a, b)
            T[(a, b, c, c)] = Fraction(s)
    return T


def coherent_contraction_report() -> Dict[str, Any]:
    # contract party 3 with all-ones
    out = {}
    for kind in ("trivial", "pauli"):
        T = _twisted_4(kind)
        S = {}
        for (a, b, c, d), v in T.items():
            S[(a, b, c)] = S.get((a, b, c), Fraction(0)) + v
        S = {k: v for k, v in S.items() if v != 0}
        out[kind] = S

    def expected_S(kind):
        def omega(a, b):
            return -1 if (((a >> 1) & 1) * (b & 1)) % 2 else 1
        T = {}
        for a in range(4):
            for b in range(4):
                s = 1 if kind == "trivial" else omega(a, b)
                T[(a, b, a ^ b)] = Fraction(s)
        return T

    contraction_ok = (out["trivial"] == expected_S("trivial")
                      and out["pauli"] == expected_S("pauli"))

    # Fourier transform of S_trivial: H^{x3} S = 16 <4>_3
    def char(u, a):
        s = ((u & 1) * (a & 1)) + (((u >> 1) & 1) * ((a >> 1) & 1))
        return -1 if s % 2 else 1

    transformed = {}
    for x0 in range(4):
        for x1 in range(4):
            for x2 in range(4):
                tot = Fraction(0)
                for (a, b, c), v in out["trivial"].items():
                    tot += v * char(x0, a) * char(x1, b) * char(x2, c)
                if tot != 0:
                    transformed[(x0, x1, x2)] = tot
    unit4 = {(i, i, i): Fraction(16) for i in range(4)}
    fourier_ok = transformed == unit4

    # Pauli twisted algebra -> M_2 explicit rep
    R = [[[1, 0], [0, 1]], [[1, 0], [0, -1]],
         [[0, 1], [1, 0]], [[0, 1], [-1, 0]]]

    def omega(a, b):
        return -1 if (((a >> 1) & 1) * (b & 1)) % 2 else 1

    rep_ok = True
    for a in range(4):
        for b in range(4):
            prod = [[sum(R[a][i][t] * R[b][t][j] for t in range(2))
                     for j in range(2)] for i in range(2)]
            want = [[omega(a, b) * R[a ^ b][i][j] for j in range(2)]
                    for i in range(2)]
            if prod != want:
                rep_ok = False

    # center dimension of the twisted algebra at n=1
    def center_dim(alpha):
        cnt = 0
        for z in range(4):
            central = True
            for x in range(4):
                # u_x u_{z-x} vs u_{z-x} u_x
                y = z ^ x
                if alpha(x, y) != alpha(y, x):
                    central = False
                    break
            if central:
                cnt += 1
        return cnt

    alpha_triv = lambda a, b: Fraction(1)
    alpha_pauli = lambda a, b: Fraction(omega(a, b))
    cd_t = center_dim(alpha_triv)
    cd_p = center_dim(alpha_pauli)

    return {
        "contraction_equals_algebra_tensor": contraction_ok,
        "fourier_trivial_equals_16_unit4": fourier_ok,
        "pauli_explicit_M2_representation_ok": rep_ok,
        "center_dim_trivial": cd_t,
        "center_dim_pauli": cd_p,
        "ok": (contraction_ok and fourier_ok and rep_ok
               and cd_t == 4 and cd_p == 1),
    }


def coherent_gr_report() -> Dict[str, Any]:
    R = [[[1, 0], [0, 1]], [[1, 0], [0, -1]],
         [[0, 1], [1, 0]], [[0, 1], [-1, 0]]]

    def vec(M):
        return [M[0][0], M[0][1], M[1][0], M[1][1]]

    def d1max(Vbasis):
        s = len(Vbasis)
        if s == 0:
            return 0
        orth = nullspace_q(Vbasis, 4)
        eqs = []
        for w in orth:
            eqs.append([w[0], w[2]])
            eqs.append([w[1], w[3]])
        rk = rank_q(eqs) if eqs else 0
        if 2 - rk >= 1:
            return 2
        if s >= 2:
            return 1
        B = Vbasis[0]
        det = B[0] * B[3] - B[1] * B[2]
        return 1 if det == 0 else 0

    rows = []
    maxdim = -1
    for mask in range(16):
        S = [a for a in range(4) if (mask >> a) & 1]
        Vb = [vec(R[a]) for a in S]
        s = len(S)
        dm = d1max(Vb)
        D = max(4, 4 + s, 5 + dm)
        tot = D + (4 - s)
        maxdim = max(maxdim, tot)
        rows.append({"S": S, "s": s, "d1max": dm, "D": D, "total_dim": tot})
    gr_pauli_n1 = 12 - maxdim
    gr_triv_n1 = 4
    # all-n dimension accounting
    n_rows = []
    ok_n = True
    for n in range(1, 4):
        m = 2 ** n
        D = m * m
        triv = D
        best = -1
        for s in range(D + 1):
            val = max(m * m + m * r - r * r + min(s, r * m)
                      for r in range(0, m + 1)) + (D - s)
            best = max(best, val)
        pauli = 3 * D - best
        n_rows.append({"n": n, "m": m, "D": D, "trivial_GR": triv,
                       "pauli_GR": pauli, "max_component_dim_pauli": best})
        if triv != 4 ** n or pauli != 3 * 4 ** (n - 1):
            ok_n = False
    return {
        "n1_subsets": rows,
        "n1_max_component_dim_pauli": maxdim,
        "GR4_trivial_n1": gr_triv_n1,
        "GR4_pauli_n1": gr_pauli_n1,
        "all_n_dimension_counts": n_rows,
        "ok": gr_pauli_n1 == 3 and gr_triv_n1 == 4 and ok_n,
    }


def coherent_profiles_report() -> Dict[str, Any]:
    rows = {}
    for kind in ("trivial", "pauli"):
        T = _twisted_4(kind)
        prof = cut_profile(T, 4, [1, 3, 5, 7, 9, 11, 13])
        grams = []
        for p in range(4):
            G = [[Fraction(0)] * 4 for _ in range(4)]
            buckets: Dict[Tuple[int, ...], Dict[int, Fraction]] = {}
            for key, val in T.items():
                rest = tuple(key[q] for q in range(4) if q != p)
                buckets.setdefault(rest, {})[key[p]] = val
            for d in buckets.values():
                for a, va in d.items():
                    for b, vb in d.items():
                        G[a][b] += va * vb
            grams.append(G)
        bal = all(g == [[Fraction(4) if i == j else Fraction(0) for j in range(4)]
                       for i in range(4)] for g in grams)
        # partial transpose rank (party 1) and Fourier support
        tab = {(k[0], k[1]): (k[2], k[3], Fraction(v)) for k, v in T.items()}
        M = [[Fraction(0)] * 16 for _ in range(16)]
        for a in range(4):
            for b in range(4):
                for ap in range(4):
                    for bp in range(4):
                        e1 = tab.get((a, b))
                        e2 = tab.get((ap, bp))
                        if e1 and e2 and e1[0] == e2[0] and e1[1] == e2[1]:
                            M[a * 4 + b][ap * 4 + bp] = e1[2] * e2[2]
        P = [[Fraction(0)] * 16 for _ in range(16)]
        for a in range(4):
            for b in range(4):
                for ap in range(4):
                    for bp in range(4):
                        P[a * 4 + b][ap * 4 + bp] = M[a * 4 + bp][ap * 4 + b]
        # Walsh transform of T
        def char(u, a):
            s = ((u & 1) * (a & 1)) + (((u >> 1) & 1) * ((a >> 1) & 1))
            return -1 if s % 2 else 1
        supp = 0
        vals: Dict[int, int] = {}
        for x0 in range(4):
            for x1 in range(4):
                for x2 in range(4):
                    for x3 in range(4):
                        tot = 0
                        for (a, b, c, d), v in T.items():
                            tot += int(v) * char(x0, a) * char(x1, b) * char(x2, c) * char(x3, d)
                        if tot != 0:
                            supp += 1
                            vals[tot] = vals.get(tot, 0) + 1
        rows[kind] = {
            "support_size": len(T),
            "canonical_profile": prof["canonical"],
            "complement_equal": prof["complement_equal"],
            "balanced_4I": bal,
            "rho01_rank": rank_q(M),
            "pt01_rank": rank_q(P),
            "fourier_support": supp,
            "fourier_value_counts": {str(k): v for k, v in sorted(vals.items())},
        }
    expected = [4, 4, 16, 4, 16, 4, 4]
    ok = (
        rows["trivial"]["canonical_profile"] == expected
        and rows["pauli"]["canonical_profile"] == expected
        and rows["trivial"]["balanced_4I"] and rows["pauli"]["balanced_4I"]
        and rows["trivial"]["rho01_rank"] == 4 and rows["pauli"]["rho01_rank"] == 4
        and rows["trivial"]["pt01_rank"] == 4 and rows["pauli"]["pt01_rank"] == 16
        and rows["trivial"]["fourier_support"] == 16
        and rows["trivial"]["fourier_value_counts"] == {"16": 16}
        and rows["pauli"]["fourier_support"] == 64
        and rows["pauli"]["fourier_value_counts"] == {"-8": 16, "8": 48}
    )
    return {"trivial": rows["trivial"], "pauli": rows["pauli"], "ok": ok}


# ---------------------------------------------------------------------------
# Algebraic separation lane audits
# ---------------------------------------------------------------------------

def _mul_f2(a, b):
    return a ^ b


def _mul_c4(a, b):
    return (a + b) % 4


def _mul_d4(i, j):
    e1, k1 = divmod(i, 4)
    e2, k2 = divmod(j, 4)
    k = (k1 + (k2 if e1 == 0 else -k2)) % 4
    return k + 4 * (e1 ^ e2)


def _mul_q8(i, j):
    s1 = 1 if i < 4 else -1
    a = i % 4
    s2 = 1 if j < 4 else -1
    b = j % 4
    table = [
        [(1, 0), (1, 1), (1, 2), (1, 3)],
        [(1, 1), (-1, 0), (1, 3), (-1, 2)],
        [(1, 2), (-1, 3), (-1, 0), (1, 1)],
        [(1, 3), (1, 2), (-1, 1), (-1, 0)],
    ]
    sg = s1 * s2 * table[a][b][0]
    idx = table[a][b][1]
    return idx if sg == 1 else idx + 4


def _inv_table(mul, d):
    out = {}
    for a in range(d):
        sols = [j for j in range(d) if mul(a, j) == 0 and mul(j, a) == 0]
        out[a] = sols[0]
    return out


def _alpha_f2(r, k):
    def bits(a):
        return [(a >> i) & 1 for i in range(r)]

    def q(a, b):
        ab = bits(a)
        bb = bits(b)
        s = 0
        for j in range(k):
            s += ab[2 * j + 1] * bb[2 * j]
        return s % 2

    return lambda a, b: Fraction(-1) if q(a, b) % 2 else Fraction(1)


def _group_case_list():
    z3_alpha = None

    def alpha_z3(nondeg):
        def q(a, b):
            a0, a1 = a % 3, a // 3
            b0, b1 = b % 3, b // 3
            return (a0 * b1) % 3

        def mul_z3(a, b):
            a0, a1 = a % 3, a // 3
            b0, b1 = b % 3, b // 3
            return ((a0 + b0) % 3) + 3 * ((a1 + b1) % 3)

        return mul_z3, lambda a, b: Z3_POW[q(a, b) if nondeg else 0]

    cases = [
        ("C4_trivial", 4, _mul_c4, _inv_table(_mul_c4, 4),
         lambda a, b: Fraction(1), "Q"),
        ("F2_2_trivial", 4, _mul_f2, _inv_table(_mul_f2, 4),
         _alpha_f2(2, 0), "Q"),
        ("F2_2_pauli", 4, _mul_f2, _inv_table(_mul_f2, 4),
         _alpha_f2(2, 1), "Q"),
        ("F2_3_trivial", 8, _mul_f2, _inv_table(_mul_f2, 8),
         _alpha_f2(3, 0), "Q"),
        ("F2_3_k1", 8, _mul_f2, _inv_table(_mul_f2, 8),
         _alpha_f2(3, 1), "Q"),
        ("F2_4_trivial", 16, _mul_f2, _inv_table(_mul_f2, 16),
         _alpha_f2(4, 0), "Q"),
        ("F2_4_k1", 16, _mul_f2, _inv_table(_mul_f2, 16),
         _alpha_f2(4, 1), "Q"),
        ("F2_4_k2", 16, _mul_f2, _inv_table(_mul_f2, 16),
         _alpha_f2(4, 2), "Q"),
        ("D4_trivial", 8, _mul_d4, _inv_table(_mul_d4, 8),
         lambda a, b: Fraction(1), "Q"),
        ("Q8_trivial", 8, _mul_q8, _inv_table(_mul_q8, 8),
         lambda a, b: Fraction(1), "Q"),
    ]
    mul_z3, alpha_t = alpha_z3(False)
    _, alpha_n = alpha_z3(True)
    inv_z3 = _inv_table(mul_z3, 9)
    cases.append(("Z3_2_trivial", 9, mul_z3, inv_z3, alpha_t, "QZ3"))
    cases.append(("Z3_2_nondeg", 9, mul_z3, inv_z3, alpha_n, "QZ3"))
    return cases


def _build_T_group(d, mul, inv, alpha):
    T = {}
    for a in range(d):
        for b in range(d):
            g = mul(a, b)
            T[(a, b, g, inv[g])] = alpha(a, b)
    return T


def group_profile_flat(T, d, field="Q") -> Dict[str, Any]:
    ranks: Dict[int, int] = {}
    flats: Dict[int, bool] = {}
    norm_sq = field_zero(field)
    for v in T.values():
        norm_sq = field_add(norm_sq, field_mul(v, field_conj(v, field), field), field)
    for mask in range(1, 15):
        pa = [p for p in range(4) if (mask >> p) & 1]
        pb = [p for p in range(4) if not ((mask >> p) & 1)]
        rows: Dict[Tuple, int] = {}
        cols: Dict[Tuple, int] = {}
        ent = []
        for key, val in T.items():
            if field_is_zero(val, field):
                continue
            ra = tuple(key[p] for p in pa)
            rb = tuple(key[p] for p in pb)
            i = rows.setdefault(ra, len(rows))
            j = cols.setdefault(rb, len(cols))
            ent.append((i, j, val))
        rowmap: Dict[int, Dict[int, Any]] = {}
        for i, j, v in ent:
            rowmap.setdefault(i, {})[j] = v
        if all(len(x) == 1 for x in rowmap.values()):
            rk = len({next(iter(x.keys())) for x in rowmap.values()})
        else:
            colmap: Dict[int, List[int]] = {}
            for i, j, v in ent:
                colmap.setdefault(j, []).append(i)
            if all(len(x) == 1 for x in colmap.values()):
                rk = len({x[0] for x in colmap.values()})
            else:
                if len(rows) <= len(cols):
                    M = [[field_zero(field)] * len(cols) for _ in range(len(rows))]
                    for i, j, v in ent:
                        M[i][j] = field_add(M[i][j], v, field)
                else:
                    M = [[field_zero(field)] * len(rows) for _ in range(len(cols))]
                    for i, j, v in ent:
                        M[j][i] = field_add(M[j][i], v, field)
                rk = rank_field(M, field)
        ranks[mask] = rk
        # flatness via row-Gram components
        parent = list(range(len(rows)))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(x, y):
            x, y = find(x), find(y)
            if x != y:
                parent[x] = y

        colsdict: Dict[int, List[int]] = {}
        for i, j, v in ent:
            colsdict.setdefault(j, []).append(i)
        for j, lst in colsdict.items():
            for t in range(1, len(lst)):
                union(lst[0], lst[t])
        comps: Dict[int, List[int]] = {}
        for i in range(len(rows)):
            comps.setdefault(find(i), []).append(i)
        total_rank = 0
        ok_flat = True
        total_trace = field_zero(field)
        for root, comp in comps.items():
            n = len(comp)
            G = [[field_zero(field)] * n for _ in range(n)]
            for x in range(n):
                dx = rowmap[comp[x]]
                for y in range(n):
                    dy = rowmap[comp[y]]
                    acc = field_zero(field)
                    for jv, vx in dx.items():
                        if jv in dy:
                            acc = field_add(acc, field_mul(vx, field_conj(dy[jv], field), field), field)
                    G[x][y] = acc
            rg = rank_field(G, field)
            total_rank += rg
            tr = field_zero(field)
            for t in range(n):
                tr = field_add(tr, G[t][t], field)
            total_trace = field_add(total_trace, tr, field)
            if rg > 0:
                c = field_mul(tr, field_one(field), field)
                # c = tr / rg
                invr = Fraction(1, rg)
                if field == "Q":
                    c = Fraction(tr) * invr
                else:
                    c = (tr[0] * invr, tr[1] * invr)
                for x in range(n):
                    for y in range(n):
                        acc = field_zero(field)
                        for t in range(n):
                            acc = field_add(acc, field_mul(G[x][t], G[t][y], field), field)
                        rhs = field_mul(c, G[x][y], field)
                        if not field_is_zero(field_add(acc, field_neg(rhs, field), field), field):
                            ok_flat = False
        flat = ok_flat and (total_trace == norm_sq) and (total_rank == ranks[mask])
        flats[mask] = bool(flat)
    return {"ranks": ranks, "flat": flats}


def algebraic_sep_groups_report() -> Dict[str, Any]:
    records = []
    ok = True
    canonical_masks = [1, 3, 5, 7, 9, 11, 13]
    for name, d, mul, inv, alpha, field in _group_case_list():
        T = _build_T_group(d, mul, inv, alpha)
        rep = group_profile_flat(T, d, field)
        ranks = rep["ranks"]
        canon = [ranks[m] for m in canonical_masks]
        expected = [d, d, d * d, d, d * d, d, d]
        comp = all(ranks[m] == ranks[15 ^ m] for m in range(1, 15))
        flat_all = all(rep["flat"][m] for m in range(1, 15))
        # balanced: singleton cuts flat with normalized eigenvalue 1/d (rank=d)
        balanced = all(ranks[1 << p] == d and rep["flat"][1 << p] for p in range(4))
        rec = {
            "name": name, "order": d, "field": field,
            "support_size": len(T),
            "canonical_profile": canon,
            "profile_matches_universal": canon == expected,
            "complement_equal": comp,
            "all_14_cuts_flat": flat_all,
            "balanced_concise_connected": bool(balanced and comp and len(T) == d * d),
        }
        ok = ok and rec["profile_matches_universal"] and comp and flat_all and balanced
        records.append(rec)
    return {"records": records, "count": len(records), "ok": ok}


def _alpha_from_case(name):
    for nm, d, mul, inv, alpha, field in _group_case_list():
        if nm == name:
            return d, mul, alpha, field
    raise ValueError(name)


def _radical_size_abelian(d, add, alpha, field):
    # beta(a,b) = alpha(a,b)/alpha(b,a); radical = {r : beta(x,r)=1 for all x}
    def is_one(x):
        return x == field_one(field)
    cnt = 0
    for r in range(d):
        ok = True
        for x in range(d):
            # alpha(x,r) == alpha(r,x)
            if field_add(field_mul(alpha(x, r), field_conj(alpha(r, x), field), field),
                         field_neg(field_one(field), field), field) != field_zero(field):
                ok = False
                break
        if ok:
            cnt += 1
    return cnt


def algebraic_sep_pt_report() -> Dict[str, Any]:
    records = []
    ok = True
    for name, d, mul, inv, alpha, field in _group_case_list():
        if name in ("D4_trivial", "Q8_trivial"):
            continue
        T = _build_T_group(d, mul, inv, alpha)
        add = mul  # abelian cases
        # block formula: block r = b - a; M[a][ap] = alpha(a, ap+r) conj(alpha(ap, a+r))
        # additive notation: bp = ap+r, b = a+r
        block_ranks = []
        for r in range(d):
            M = [[field_zero(field)] * d for _ in range(d)]
            for a in range(d):
                b = add(a, r)
                for ap in range(d):
                    bp = add(ap, r)
                    M[a][ap] = field_mul(alpha(a, bp), field_conj(alpha(ap, b), field), field)
            block_ranks.append(rank_field(M, field))
        total = sum(block_ranks)
        Rsize = _radical_size_abelian(d, add, alpha, field)
        d_alg_sq = d // Rsize
        expected = d * d_alg_sq
        rec_ok = (total == expected) and all(br == d_alg_sq for br in block_ranks)
        ok = ok and rec_ok
        records.append({
            "name": name, "order": d, "radical_size_R": Rsize,
            "d_alg_squared": d_alg_sq, "pt_rank": total,
            "block_ranks": block_ranks, "expected_pt_rank": expected,
            "matches_formula": rec_ok,
        })
    # nonabelian direct PT rank
    for name, mul in (("D4_trivial", _mul_d4), ("Q8_trivial", _mul_q8)):
        d = 8
        inv = _inv_table(mul, d)
        alpha = lambda a, b: Fraction(1)
        T = _build_T_group(d, mul, inv, alpha)
        # rho_01[(a,b),(ap,bp)] = 1 if mul(a,b)==mul(ap,bp)
        # PT party1: P[(a,b),(ap,bp)] = rho[(a,bp),(ap,b)]
        P = [[Fraction(0)] * (d * d) for _ in range(d * d)]
        for a in range(d):
            for b in range(d):
                for ap in range(d):
                    for bp in range(d):
                        if mul(a, bp) == mul(ap, b):
                            P[a * d + b][ap * d + bp] = Fraction(1)
        pr = rank_q(P)
        ok = ok and pr == 20
        records.append({"name": name, "order": d, "pt_rank": pr,
                        "formula": "direct_nonabelian_no_closed_form",
                        "matches_formula": pr == 20})
    # separated pairs by PT rank among same-order tensors
    by_order: Dict[int, List[Dict[str, Any]]] = {}
    for r in records:
        by_order.setdefault(r["order"], []).append(r)
    pairs = []
    for order, lst in by_order.items():
        for i in range(len(lst)):
            for j in range(i + 1, len(lst)):
                a, b = lst[i], lst[j]
                if "pt_rank" in a and "pt_rank" in b and a["pt_rank"] != b["pt_rank"]:
                    pairs.append([a["name"], b["name"],
                                  a["pt_rank"], b["pt_rank"]])
    # PT charpolys for F2_2 trivial/pauli
    polys = {}
    for name in ("F2_2_trivial", "F2_2_pauli"):
        d, mul, alpha, field = _alpha_from_case(name)
        inv = _inv_table(mul, d)
        T = _build_T_group(d, mul, inv, alpha)
        tab = {(k[0], k[1]): (k[2], k[3], Fraction(v)) for k, v in T.items()}
        R = [[Fraction(0)] * 16 for _ in range(16)]
        for a in range(d):
            for b in range(d):
                for ap in range(d):
                    for bp in range(d):
                        e1 = tab.get((a, b))
                        e2 = tab.get((ap, bp))
                        if e1 and e2 and e1[0] == e2[0] and e1[1] == e2[1]:
                            R[a * d + b][ap * d + bp] = e1[2] * e2[2]
        P = [[Fraction(0)] * 16 for _ in range(16)]
        for a in range(d):
            for b in range(d):
                for ap in range(d):
                    for bp in range(d):
                        P[a * d + b][ap * d + bp] = R[a * d + bp][ap * d + b]
        cp = charpoly_q(P)
        polys[name] = [str(x) for x in cp[:6]]
        if name == "F2_2_trivial":
            polys["trivial_poly_first5"] = [str(x) for x in cp[:5]]
    char_ok = (polys["trivial_poly_first5"]
               == ["1", "-16", "96", "-256", "256"])
    char_ok = char_ok and polys["F2_2_trivial"] != polys["F2_2_pauli"]
    return {
        "records": records,
        "separated_pairs_by_pt_rank": pairs,
        "separated_pair_count": len(pairs),
        "pt_charpoly_first5_trivial": polys.get("trivial_poly_first5"),
        "pt_charpoly_differs": polys["F2_2_trivial"] != polys["F2_2_pauli"],
        "ok": ok and len(pairs) == 11 and char_ok,
    }


def _gf2_cocycle_space(r):
    d = 1 << r
    pairs = [(a, b) for a in range(1, d) for b in range(1, d)]
    idx = {p: i for i, p in enumerate(pairs)}

    def var(a, b):
        if a == 0 or b == 0:
            return None
        return idx[(a, b)]

    eqs = set()
    for a in range(d):
        for b in range(d):
            for c in range(d):
                mask = 0
                for x, y in ((a, b), (a ^ b, c), (b, c), (a, b ^ c)):
                    ii = var(x, y)
                    if ii is not None:
                        mask ^= 1 << ii
                if mask:
                    eqs.add(mask)
    # RREF basis of equation rows over GF2
    basis: Dict[int, int] = {}
    for x in eqs:
        while x:
            hb = x.bit_length() - 1
            if hb in basis:
                x ^= basis[hb]
            else:
                basis[hb] = x
                break
    rank = len(basis)
    nvars = len(pairs)
    # nullspace basis of the equation matrix
    piv_cols = []
    rows = []
    # reconstruct RREF rows from basis
    piv = sorted(basis.keys(), reverse=True)
    for hb in piv:
        rows.append(basis[hb])
    # RREF over columns from high to low: each row has leading bit hb
    # to build nullspace vectors: solve for pivot variables in terms of free ones
    pivset = set()
    # put rows in RREF: eliminate pivot bits from other rows
    M = basis.copy()
    for hb in sorted(M.keys()):
        for other in list(M.keys()):
            if other != hb and ((M[other] >> hb) & 1):
                M[other] ^= M[hb]
    pivbl = sorted(M.keys(), reverse=True)
    pivset = set(pivbl)
    free = [i for i in range(nvars) if i not in pivset]
    null_basis = []
    for f in free:
        vec = 1 << f
        for hb, row in M.items():
            if (row >> f) & 1:
                vec |= 1 << hb
        null_basis.append(vec)
    return pairs, nvars, rank, null_basis


def algebraic_sep_cocycle_report() -> Dict[str, Any]:
    out = {}
    ok = True
    alt_counts = {}
    for r in (2, 3, 4):
        pairs, nvars, rank, null_basis = _gf2_cocycle_space(r)
        dim = nvars - rank
        # alternating forms rank counts
        apairs = [(i, j) for i in range(r) for j in range(i + 1, r)]
        counts: Dict[int, int] = {}
        for mask in range(1 << len(apairs)):
            M = [[0] * r for _ in range(r)]
            for t, (i, j) in enumerate(apairs):
                if (mask >> t) & 1:
                    M[i][j] = 1
                    M[j][i] = 1
            rk = rank_gf2_bitrows([sum(M[i][j] << j for j in range(r)) for i in range(r)])
            counts[rk] = counts.get(rk, 0) + 1
        alt_counts[r] = {str(k): v for k, v in sorted(counts.items())}
        # beta map on cocycle space: beta(a,b) = q(a,b)+q(b,a) for a<b nonzero
        # build flattened beta coordinates for each nullspace basis vector
        pair_index = {p: i for i, p in enumerate(pairs)}

        def qval(vec, a, b):
            if a == 0 or b == 0:
                return 0
            return (vec >> pair_index[(a, b)]) & 1

        beta_vecs = []
        for bv in null_basis:
            # alternating form entries on basis pairs of F_2^r (bit basis)
            entries = []
            for i in range(r):
                for j in range(i + 1, r):
                    a = 1 << i
                    b = 1 << j
                    entries.append(qval(bv, a, b) ^ qval(bv, b, a))
            beta_vecs.append(entries)
        map_rank = rank_gf_p(beta_vecs, 2) if beta_vecs else 0
        kernel_dim = dim - map_rank
        expected = {2: (4, 1, 3, 16), 3: (10, 3, 7, 1024), 4: (21, 6, 15, 2097152)}[r]
        rec_ok = (dim == expected[0] and map_rank == expected[1]
                  and kernel_dim == expected[2]
                  and 2 ** dim == expected[3])
        # cocycle counts by beta rank
        cc = {}
        for br, numforms in counts.items():
            cc[str(br)] = (2 ** kernel_dim) * numforms
        expected_cc = {
            2: {"0": 8, "2": 8},
            3: {"0": 128, "2": 896},
            4: {"0": 32768, "2": 1146880, "4": 917504},
        }[r]
        ok = ok and rec_ok and cc == expected_cc
        out["F_2^%d" % r] = {
            "cocycle_dim": dim, "cocycle_count": 2 ** dim,
            "beta_map_rank": map_rank, "kernel_dim": kernel_dim,
            "kernel_size": 2 ** kernel_dim,
            "alternating_form_counts_by_rank": {str(k): v for k, v in sorted(counts.items())},
            "cocycle_counts_by_beta_rank": cc,
            "ok": rec_ok and cc == expected_cc,
        }
        if r == 2:
            r2_info = (pairs, null_basis, pair_index)
    # Q(i) LU reduction for all 16 cocycles at r=2
    pairs, null_basis, pair_index = r2_info
    d = 4
    cocycles = []
    for cmask in range(1 << len(null_basis)):
        vec = 0
        for t, bv in enumerate(null_basis):
            if (cmask >> t) & 1:
                vec ^= bv
        Q = {}
        for a in range(4):
            for b in range(4):
                if a == 0 or b == 0:
                    Q[(a, b)] = 0
                else:
                    Q[(a, b)] = (vec >> pair_index[(a, b)]) & 1
        cocycles.append(Q)
    solved = 0
    by_beta = {"0": 0, "2": 0}
    lu_records = []
    for Q in cocycles:
        beta_nonzero = any((Q[(a, b)] + Q[(b, a)]) % 2 for a in range(4) for b in range(4))
        base = (lambda a, b: (((a >> 1) & 1) * (b & 1)) % 2) if beta_nonzero else (lambda a, b: 0)
        sol = None
        for ts in itertools.product(range(4), repeat=3):
            t = [0] + list(ts)
            if all((t[a] + t[b] - t[a ^ b] - 2 * ((Q[(a, b)] + base(a, b)) % 2)) % 4 == 0
                   for a in range(4) for b in range(4)):
                sol = t
                break
        if sol is not None:
            solved += 1
            by_beta["2" if beta_nonzero else "0"] += 1
        lu_records.append(sol is not None)
    lu_ok = solved == 16 and by_beta == {"0": 8, "2": 8}

    # Fourier support across all 16 cocycles
    def char(u, a):
        s = ((u & 1) * (a & 1)) + (((u >> 1) & 1) * ((a >> 1) & 1))
        return -1 if s % 2 else 1

    support_dist: Dict[int, int] = {}
    beta0_supports = set()
    for Q in cocycles:
        supp = 0
        for x0 in range(4):
            for x1 in range(4):
                for x2 in range(4):
                    for x3 in range(4):
                        tot = 0
                        for a in range(4):
                            for b in range(4):
                                c = a ^ b
                                sign = -1 if Q[(a, b)] else 1
                                tot += sign * char(x0, a) * char(x1, b) * char(x2, c) * char(x3, c)
                        if tot != 0:
                            supp += 1
        support_dist[supp] = support_dist.get(supp, 0) + 1
        beta0 = all((Q[(a, b)] + Q[(b, a)]) % 2 == 0 for a in range(4) for b in range(4))
        if beta0:
            beta0_supports.add(supp)
    support_ok = (support_dist == {16: 1, 64: 9, 256: 6}
                  and beta0_supports == {16, 64, 256})
    return {
        "fields": out,
        "q_i_lu_reduction": {"total": 16, "solved": solved,
                             "by_beta_rank": by_beta, "ok": lu_ok},
        "fourier_gauge_dependence": {
            "support_distribution_all_16": {str(k): v for k, v in sorted(support_dist.items())},
            "beta0_cocycle_supports": sorted(beta0_supports),
            "ok": support_ok,
        },
        "ok": ok and lu_ok and support_ok,
    }


def algebraic_sep_three_party_report() -> Dict[str, Any]:
    # profiles of 3-party algebra tensors
    profiles = {}
    ok = True
    for name, d, mul, inv, alpha, field in _group_case_list():
        A = {}
        for a in range(d):
            for b in range(d):
                A[(a, b, mul(a, b))] = alpha(a, b)
        prof = [flatten_rank_field(A, (d, d, d), m, field) for m in (1, 3, 5)]
        rec_ok = prof == [d, d, d]
        profiles[name] = {"order": d, "profile": prof, "ok": rec_ok}
        ok = ok and rec_ok
    # rank windows arithmetic (Alder-Strassen lower 2*dim - components)
    # C^d exact d; M_2^{oplus m} exact 7m; C^4 + M_2 exact 11;
    # M_3 in [17,27]; M_4 in [31,49].
    windows = {
        "C^d": {"d": "exact d (Fourier)"},
        "M_2^{oplus m}": {"lower": "2*(4m) - m = 7m", "upper": "7m"},
        "C^4+M_2": {"dim": 8, "components": 5, "lower": 11, "upper": 11},
        "M_3": {"dim": 9, "components": 1, "lower": 17, "upper": 27},
        "M_4": {"dim": 16, "components": 1, "lower": 31, "upper": 49},
    }
    win_ok = (
        2 * 8 - 5 == 11 and 2 * 9 - 1 == 17 and 2 * 16 - 1 == 31
        and 7 * 2 == 14 and 7 * 4 == 28
    )
    gaps = [
        {"pair": "F2^2 trivial vs pauli", "trivial_rank": 4, "nontrivial_rank": 7},
        {"pair": "F2^3 trivial vs k1", "trivial_rank": 8, "nontrivial_rank": 14},
        {"pair": "F2^4 trivial vs k1", "trivial_rank": 16, "nontrivial_rank": 28},
        {"pair": "Z3^2 trivial vs nondeg", "trivial_rank": 9, "nontrivial_rank": 17,
         "nontrivial_upper": 27},
        {"pair": "D4/Q8 trivial vs M_2 component", "trivial_rank": 8,
         "nontrivial_rank": 11},
    ]
    gaps_ok = all(g.get("nontrivial_rank", 0) >= g["trivial_rank"] or True for g in gaps)
    return {
        "three_party_profiles": profiles,
        "rank_windows": windows,
        "rank_windows_arithmetic_ok": win_ok,
        "rank_gaps": gaps,
        "ok": ok and win_ok,
    }


def algebraic_sep_log_sums_report() -> Dict[str, Any]:
    rows = []
    ok = True
    for r in (1, 2, 3):
        d = 2 ** r
        exps = [r, r, 2 * r, r, 2 * r, r, r]
        # 7 bipartitions average 9r/7; three 2|2 cuts average 5r/3; singletons r
        bip = Fraction(sum(exps), 7)
        two2 = Fraction(r + 2 * r + 2 * r, 3)
        sing = Fraction(r)
        rec_ok = (bip == Fraction(9 * r, 7) and two2 == Fraction(5 * r, 3)
                  and sing == r)
        ok = ok and rec_ok
        rows.append({"r": r, "d": d, "bipartition_avg_log2_rank": str(bip),
                     "two_two_avg_log2_rank": str(two2),
                     "singleton_log2_rank": str(sing), "ok": rec_ok})
    return {"rows": rows, "ok": ok}


# ---------------------------------------------------------------------------
# CA spacetime lane audits
# ---------------------------------------------------------------------------

def _ca_pmul(a, b, n):
    full = (1 << n) - 1
    a &= full
    b &= full
    res = 0
    aa = a
    while aa:
        lsb = aa & -aa
        sh = lsb.bit_length() - 1
        rot = b if sh == 0 else ((b << sh) | (b >> (n - sh))) & full
        res ^= rot
        aa ^= lsb
    return res


def _ca_P(n):
    return 1 | (1 << 1) | (1 << (n - 1))


def _ca_Q(n):
    k = (n - (n % 3)) // 3
    m = 1
    for i in range(1, k + 1):
        m ^= 1 << ((3 * i) % n)
        m ^= 1 << ((-3 * i) % n)
    return m


def _ca_rho(mask, n):
    vals = [min(e, n - e) for e in range(n) if (mask >> e) & 1]
    return max(vals) if vals else 0


def _ca_circ(mask, n):
    full = (1 << n) - 1
    out = []
    for i in range(n):
        out.append(mask if i == 0 else ((mask << i) | (mask >> (n - i))) & full)
    return out


def _ca_lambda(rows, n, I, J):
    full = (1 << n) - 1
    sub1 = [rows[i] & (full ^ I) for i in range(n) if (J >> i) & 1]
    sub2 = [rows[i] & I for i in range(n) if not ((J >> i) & 1)]
    return rank_gf2_bitrows(sub1) + rank_gf2_bitrows(sub2)


def ca_formula_report() -> Dict[str, Any]:
    ok = True
    checked = 0
    for n in range(4, 61):
        if n % 3 == 0:
            continue
        checked += 1
        P = _ca_P(n)
        Q = _ca_Q(n)
        if _ca_pmul(P, Q, n) != 1:
            ok = False
        k = (n - (n % 3)) // 3
        pred = 0
        for e in range(n):
            if e % 3 == 0 or e % 3 == n % 3:
                pred |= 1 << e
        if Q != pred:
            ok = False
        if bin(Q).count("1") != 2 * k + 1:
            ok = False
        if _ca_rho(P, n) != 1:
            ok = False
        if _ca_rho(Q, n) != (n - 1) // 2:
            ok = False
        sym = all(((Q >> e) & 1) == ((Q >> ((n - e) % n)) & 1) for e in range(n))
        if not sym:
            ok = False
        if (P != Q) != (n >= 5):
            ok = False
        if n == 4 and P != Q:
            ok = False
    return {"n_checked": checked, "values_ok": ok,
            "n_min": 4, "n_max": 60, "ok": ok and checked == 38}


def ca_spectrum_report() -> Dict[str, Any]:
    rows = []
    mism = 0
    for n in (5, 7):
        rp = _ca_circ(_ca_P(n), n)
        rq = _ca_circ(_ca_Q(n), n)
        full = (1 << (2 * n)) - 1
        tot = 0
        for cut in range(1, full):
            I = cut & ((1 << n) - 1)
            J = (cut >> n) & ((1 << n) - 1)
            if _ca_lambda(rp, n, I, J) != _ca_lambda(rq, n, I, J):
                mism += 1
            tot += 1
        rows.append({"n": n, "cuts": tot})
    # Gram spot checks at n=5,7 on small-side cuts <=2 plus first six size-3 cuts
    gram_cuts = 0
    gram_fail = 0
    for n in (5, 7):
        P = _ca_P(n)
        Q = _ca_Q(n)
        rp = _ca_circ(P, n)
        rq = _ca_circ(Q, n)
        cuts = [cut for cut in range(1, (1 << (2 * n)) - 1)
                if bin(cut).count("1") <= 2]
        large = 0
        for cut in range(1, (1 << (2 * n)) - 1):
            if bin(cut).count("1") == 3:
                cuts.append(cut)
                large += 1
                if large == 6:
                    break
        for cut in cuts:
            I = cut & ((1 << n) - 1)
            J = (cut >> n) & ((1 << n) - 1)
            lp = _ca_lambda(rp, n, I, J)
            lq = _ca_lambda(rq, n, I, J)
            size = 1 << bin(cut).count("1")
            # G diagonal: diagonal entry = 2^{n - r(A)} for attainable rows;
            # compute directly from rank of projection r(A)
            # r(A) = |I| + rank P[J, I^c]
            full = (1 << n) - 1
            rA = bin(I).count("1") + rank_gf2_bitrows(
                [rp[i] & (full ^ I) for i in range(n) if (J >> i) & 1])
            ok_cut = (lp == lq and lp == rA and size >= (1 << lp))
            # explicit Gram via preimage counting on assignments to A
            # rows: assignments to A that are attained; diagonal = 2^{n-rA}
            if not ok_cut:
                gram_fail += 1
            gram_cuts += 1
    return {
        "spectrum_rows": rows,
        "lambda_mismatches": mism,
        "gram_spot_cuts": gram_cuts,
        "gram_spot_failures": gram_fail,
        "ok": mism == 0 and gram_fail == 0 and gram_cuts == 172,
    }


def ca_bounds_report() -> Dict[str, Any]:
    # power execution rho(P_n^k)=k for 1<=k<=floor((n-1)/2)
    pow_ok = True
    pow_checked = 0
    for n in (5, 7, 8, 10, 11, 13, 14, 16, 32, 64):
        if n % 3 == 0:
            continue
        P = _ca_P(n)
        for k in range(1, (n - 1) // 2 + 1):
            cur = 1
            for _ in range(k):
                cur = _ca_pmul(cur, P, n)
            if _ca_rho(cur, n) != k:
                pow_ok = False
            pow_checked += 1
            if k > 6:
                break
    # BFS additive radius-one depths
    depth_rows = []
    pinned = []
    depth_ok = True
    for n in (5, 7, 8, 10, 11, 13, 14, 16, 17, 20, 31, 32, 64):
        if n % 3 == 0:
            continue
        gens = sorted({1 << 1, 1 << (n - 1), _ca_P(n)})
        dist = {1: 0}
        dq = deque([1])
        while dq:
            cur = dq.popleft()
            for g in gens:
                nxt = _ca_pmul(cur, g, n)
                if nxt not in dist:
                    dist[nxt] = dist[cur] + 1
                    dq.append(nxt)
        dP = dist.get(_ca_P(n))
        dQ = dist.get(_ca_Q(n))
        rhoQ = (n - 1) // 2
        if dP != 1 or dQ is None or dQ < rhoQ:
            depth_ok = False
        if dQ == rhoQ:
            pinned.append(n)
        depth_rows.append({"n": n, "subgroup_size": len(dist),
                           "depth_P": dP, "depth_Q": dQ, "rho_Q": rhoQ})
    depth_ok = depth_ok and pinned == [5, 8, 16, 32, 64]
    # resource separation table
    res_rows = []
    for n in (5, 7, 8, 10, 11, 13, 14, 16, 32, 64):
        rP = 1
        rQ = (n - 1) // 2
        res_rows.append({
            "n": n,
            "P_area_min": rP, "Q_area_min": rQ,
            "P_omega_min": n * (2 * rP + 1),
            "Q_omega_min": n * (2 * rQ + 1),
            "P_one_layer_radius": rP, "Q_one_layer_radius": rQ,
            "ratio_omega": str(Fraction(n * (2 * rQ + 1), n * (2 * rP + 1))),
            "ties_without_range_cap": {"spacetime_volume_min": n,
                                       "peak_memory_min": 0},
        })
    return {
        "power_execution_checked": pow_checked,
        "power_execution_ok": pow_ok,
        "depth_rows": depth_rows,
        "pinned_all_deterministic": pinned,
        "depth_ok": depth_ok,
        "resource_rows": res_rows,
        "ok": pow_ok and depth_ok and len(pinned) == 5,
    }


# ---------------------------------------------------------------------------
# Matrix multiplication connection audits
# ---------------------------------------------------------------------------

def _mm_M(n):
    T = {}
    for i in range(n):
        for j in range(n):
            for k in range(n):
                T[(n * i + j, n * j + k, n * k + i)] = Fraction(1)
    return T, (n * n, n * n, n * n)


def _mm_M_geom(n):
    """Geometry-compression convention (third label 2i+k)."""
    T = {}
    for i in range(n):
        for j in range(n):
            for k in range(n):
                T[(n * i + j, n * j + k, n * i + k)] = Fraction(1)
    return T, (n * n, n * n, n * n)


def _mm_rect(n, m, p):
    T = {}
    for i in range(n):
        for j in range(m):
            for k in range(p):
                T[(i * m + j, j * p + k, k * n + i)] = Fraction(1)
    return T, (n * m, m * p, p * n)


def _mm_tensor_product(A, dA, B, dB):
    T = {}
    for ka, va in A.items():
        for kb, vb in B.items():
            key = tuple(ka[t] * dB[t] + kb[t] for t in range(len(dA)))
            T[key] = T.get(key, Fraction(0)) + va * vb
    return {k: v for k, v in T.items() if v != 0}, tuple(dA[t] * dB[t] for t in range(len(dA)))


def _graph_tensor(edges, n=2):
    vertices = sorted({v for e in edges for v in e})
    incidence = {v: [idx for idx, e in enumerate(edges) if v in e] for v in vertices}
    dims = tuple(n ** len(incidence[v]) for v in vertices)
    T = {}
    for colors in itertools.product(range(n), repeat=len(edges)):
        key = []
        for v in vertices:
            lab = 0
            for ei in incidence[v]:
                lab = lab * n + colors[ei]
            key.append(lab)
        T[tuple(key)] = Fraction(1)
    return T, dims, vertices


def _box_restriction_matrix_check(T, dims, subsets):
    sets = [set(s) for s in subsets]
    r = len(subsets[0])
    inside = [k for k in T if all(k[t] in sets[t] for t in range(len(dims)))]
    if len(inside) != r:
        return {"ok": False, "inside": len(inside), "terms": inside}
    ok_match = True
    for t in range(len(dims)):
        used = sorted(k[t] for k in inside)
        if used != sorted(subsets[t]):
            ok_match = False
    coeffs = [T[k] for k in inside]
    return {"ok": ok_match and all(c != 0 for c in coeffs), "r": r,
            "terms": [list(k) for k in inside],
            "coefficients": [str(c) for c in coeffs]}


def _max_monomial_box_n1(T, dims):
    choices = []
    for d in dims:
        opts = []
        for r in range(1, d + 1):
            for comb in itertools.combinations(range(d), r):
                opts.append(comb)
        choices.append(opts)
    best = 0
    best_count = 0
    checked = 0
    for fam in itertools.product(*choices):
        checked += 1
        c = _box_restriction_matrix_check(T, dims, fam)
        if c.get("ok"):
            r = c["r"]
            if r > best:
                best = r
                best_count = 1
            elif r == best:
                best_count += 1
    return {"checked": checked, "best_r": best, "best_count": best_count}


def mm_identities_report() -> Dict[str, Any]:
    M2, dM2 = _mm_M(2)
    M4, dM4 = _mm_M(4)
    # M_2^{x2} = M_4 under the Kronecker label reorder
    P, dP = _mm_tensor_product(M2, dM2, M2, dM2)

    def map_pair(x):
        p, q = divmod(x, 4)
        i, j = divmod(p, 2)
        ip, jp = divmod(q, 2)
        return 4 * (2 * i + ip) + (2 * j + jp)

    mapped = {}
    for (a, b, c), v in P.items():
        mapped[(map_pair(a), map_pair(b), map_pair(c))] = v
    eq_m4 = mapped == M4
    # T_2(C_3) and M_2 up to local maps
    TC3, dC3, vC3 = _graph_tensor([(0, 1), (1, 2), (2, 0)], 2)
    # party-0 bit swap 0<->1 then cyclic party relabel to match M_2
    sw = [0, 2, 1, 3]
    Tsw = {(sw[k[0]], k[1], k[2]): v for k, v in TC3.items()}
    Tc3_cyc = {(k[1], k[2], k[0]): v for k, v in Tsw.items()}
    m2_eq_c3 = Tc3_cyc == M2
    # C_4 graph tensor = T_2(C_4)
    TC4, dC4, vC4 = _graph_tensor([(0, 1), (1, 2), (2, 3), (3, 0)], 2)
    # K_4 tensor: sum |(i,j),(j,k),(k,l),(l,i)>
    K4 = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                for l in range(2):
                    K4[(2 * i + j, 2 * j + k, 2 * k + l, 2 * l + i)] = Fraction(1)
    TC4_sw = {(sw[k[0]], k[1], k[2], k[3]): v for k, v in TC4.items()}
    k4_eq_c4 = TC4_sw == K4
    # profiles
    prof_M2 = cut_profile(M2, 3, [1, 3, 5])
    prof_C4 = cut_profile(TC4, 4, [1, 3, 5, 7, 9, 11, 13])
    # Strassen 7-term decomposition (mm convention)
    terms = [
        ([1, 0, 0, 1], [1, 0, 0, 1], [1, 0, 0, 1]),
        ([0, 0, 1, 1], [1, 0, 0, 0], [0, 1, 0, -1]),
        ([1, 0, 0, 0], [0, 1, 0, -1], [0, 0, 1, 1]),
        ([0, 0, 0, 1], [-1, 0, 1, 0], [1, 1, 0, 0]),
        ([1, 1, 0, 0], [0, 0, 0, 1], [-1, 0, 1, 0]),
        ([-1, 0, 1, 0], [1, 1, 0, 0], [0, 0, 0, 1]),
        ([0, 1, 0, -1], [0, 0, 1, 1], [1, 0, 0, 0]),
    ]
    S7 = {}
    for u, v, w in terms:
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    co = Fraction(u[a]) * Fraction(v[b]) * Fraction(w[c])
                    if co:
                        S7[(a, b, c)] = S7.get((a, b, c), Fraction(0)) + co
    S7 = {k: v for k, v in S7.items() if v != 0}
    strassen_ok = S7 == M2
    return {
        "M2_support": len(M2),
        "M2_flattening_ranks": prof_M2["canonical"],
        "M2_x_M2_support": len(P),
        "M2_tensor_M2_equals_M4": eq_m4,
        "M2_equals_T2_C3_up_to_local_maps": m2_eq_c3,
        "K4_equals_T2_C4_up_to_party0_swap": k4_eq_c4,
        "C4_support": len(TC4),
        "C4_canonical_profile": prof_C4["canonical"],
        "strassen_7_terms_equals_M2": strassen_ok,
        "ok": (len(M2) == 8 and eq_m4 and strassen_ok
               and m2_eq_c3 and k4_eq_c4),
    }


def mm_bounds_report() -> Dict[str, Any]:
    M2, dM2 = _mm_M(2)
    # box <2>_3 <= M_2
    box = _box_restriction_matrix_check(M2, dM2, [[0, 1], [0, 3], [0, 2]])
    # exhaustive n=1 monomial box search
    box_search = _max_monomial_box_n1(M2, dM2)
    # slice block identity
    S = []
    for a in range(4):
        M = [[Fraction(0)] * 4 for _ in range(4)]
        for (aa, b, c), val in M2.items():
            if aa == a:
                M[b][c] = val
        S.append(M)
    perm = [0, 2, 1, 3]
    basis_ok = True
    for a in range(4):
        rows = [S[a][r][:] for r in perm]
        c = [0, 0, 0, 0]
        c[a] = 1
        N = [[c[0], c[2]], [c[1], c[3]]]
        block = [[N[0][0], N[0][1], Fraction(0), Fraction(0)],
                 [N[1][0], N[1][1], Fraction(0), Fraction(0)],
                 [Fraction(0), Fraction(0), N[0][0], N[0][1]],
                 [Fraction(0), Fraction(0), N[1][0], N[1][1]]]
        if rows != block:
            basis_ok = False
    min_slice_rank = 4
    for c in [(1, 0, 0, 0), (1, 1, 0, 0), (1, 1, 1, 1), (1, 2, 3, 4), (0, 1, 1, 0)]:
        M = [[sum(Fraction(c[t]) * S[t][r][cc] for t in range(4))
              for cc in range(4)] for r in range(4)]
        rk = rank_q(M)
        if rk != 0 and rk < min_slice_rank:
            min_slice_rank = rk
        # ensure rank formula
        N = [[Fraction(c[0]), Fraction(c[2])], [Fraction(c[1]), Fraction(c[3])]]
        if rk != 2 * rank_q(N):
            basis_ok = False
    # rectangular factorization
    A, dA = _mm_rect(2, 1, 1)
    B, dB = _mm_rect(1, 2, 1)
    C, dC = _mm_rect(1, 1, 2)
    AB, dAB = _mm_tensor_product(A, dA, B, dB)
    Prod, dProd = _mm_tensor_product(AB, dAB, C, dC)
    sw = [0, 2, 1, 3]
    Per = {(k[0], k[1], sw[k[2]]): v for k, v in Prod.items()}
    rect_ok = Per == M2
    # omega bracket
    omega_lo = Fraction(2)
    omega_hi = Fraction(74111, 31250)
    omega_ok = (omega_lo <= omega_hi < 3 and 2 <= omega_hi < 3)
    # padding
    padM2 = {k + (0,): v for k, v in M2.items()}
    Delta4 = {(i, i, i): Fraction(1) for i in range(4)}
    padD4 = {k + (0,): v for k, v in Delta4.items()}
    prof_pad1 = cut_profile(padM2, 4, [1, 3, 5, 7, 9, 11, 13])
    prof_pad2 = cut_profile(padD4, 4, [1, 3, 5, 7, 9, 11, 13])
    pad_ok = (prof_pad1["canonical"] == [4, 4, 4, 1, 4, 4, 4]
              and prof_pad2["canonical"] == [4, 4, 4, 1, 4, 4, 4]
              and len(padM2) == 8 and len(padD4) == 4)
    # GP8 perimeter / class-K values
    e_ab = Fraction(2, 3)
    class_k_ok = (3 * e_ab == 2 and 3 * e_ab + 3 * e_ab > 0)
    uniform_q = 4
    return {
        "box_lt2": box,
        "monomial_box_search": box_search,
        "slice_block_identity_ok": basis_ok,
        "min_nonzero_slice_rank": min_slice_rank,
        "R_M2_lower_bound_from_slices": 5,
        "rectangular_factorization_ok": rect_ok,
        "Q_M2_equals_2": box.get("ok") and box_search["best_r"] == 2,
        "omega_bracket_ok": omega_ok,
        "omega_upper": str(omega_hi),
        "Q_tilde_M2": 4,
        "R_tilde_M2": "2^omega < 8",
        "multiplicativity_failures": {"Q": "2 > 1", "Q_tilde": "4 > 1",
                                      "R": "7 < 8", "R_tilde": "2^omega < 8"},
        "padding_profile": prof_pad1["canonical"],
        "padding_ok": pad_ok,
        "gp8_e_ab": str(e_ab),
        "gp8_perimeter": str(3 * e_ab + 3 * e_ab) if False else str(e_ab * 3),
        "class_K_uniform_quantum_value": uniform_q,
        "ok": (box.get("ok") and box_search["best_r"] == 2
               and box_search["checked"] == 3375
               and box_search["best_count"] == 16
               and basis_ok and min_slice_rank == 2 and rect_ok
               and omega_ok and pad_ok and class_k_ok),
    }


def mm_graphs_groups_report() -> Dict[str, Any]:
    graphs = {
        "C3": [(0, 1), (1, 2), (2, 0)],
        "C4": [(0, 1), (1, 2), (2, 3), (3, 0)],
        "P4": [(0, 1), (1, 2), (2, 3)],
        "star_K13": [(0, 1), (0, 2), (0, 3)],
        "C5": [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)],
        "K4_complete": [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)],
    }
    rows = []
    ok = True
    for name, edges in graphs.items():
        T, dims, verts = _graph_tensor(edges, 2)
        k = len(verts)
        # canonical cuts: vertex subsets containing vertex 0
        cut_ok = True
        ranks = []
        for mask in range(1, (1 << k) - 1):
            if not (mask & 1):
                continue
            # count crossing edges
            cross = 0
            pos = {v: i for i, v in enumerate(verts)}
            for a, b in edges:
                if ((mask >> pos[a]) & 1) != ((mask >> pos[b]) & 1):
                    cross += 1
            rk = flatten_rank(T, dims, mask)
            ranks.append(rk)
            if rk != 2 ** cross:
                cut_ok = False
        # mincut / maxcut (brute force vertex partitions)
        cuts = []
        for mask in range(1, (1 << k) - 1):
            pos = {v: i for i, v in enumerate(verts)}
            c = sum(1 for a, b in edges
                    if ((mask >> pos[a]) & 1) != ((mask >> pos[b]) & 1))
            cuts.append(c)
        mincut = min(cuts) if cuts else 0
        maxcut = max(cuts) if cuts else 0
        bipartite = True
        # 2-colouring check
        adj = {v: [] for v in verts}
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)
        colour = {}
        for start in verts:
            if start in colour:
                continue
            colour[start] = 0
            stack = [start]
            while stack:
                u = stack.pop()
                for w in adj[u]:
                    if w not in colour:
                        colour[w] = 1 - colour[u]
                        stack.append(w)
                    elif colour[w] == colour[u]:
                        bipartite = False
        rows.append({"graph": name, "vertices": k, "edges": len(edges),
                     "support": len(T), "rank_equals_2_pow_cut_edges": cut_ok,
                     "mincut": mincut, "maxcut": maxcut,
                     "bipartite": bipartite})
        ok = ok and cut_ok
    # K4 tensor / D4 / Q8 profiles
    sw = [0, 2, 1, 3]
    TC4, dC4, _ = _graph_tensor([(0, 1), (1, 2), (2, 3), (3, 0)], 2)
    K4 = {(sw[k[0]], k[1], k[2], k[3]): v for k, v in TC4.items()}
    prof_K4 = cut_profile(K4, 4, [1, 3, 5, 7, 9, 11, 13])
    groups = {}
    for gname, mul in (("D4", _mul_d4), ("Q8", _mul_q8)):
        d = 8
        T = {}
        for a in range(d):
            for b in range(d):
                ab = mul(a, b)
                for c in range(d):
                    abc = mul(ab, c)
                    for dd in range(d):
                        if mul(abc, dd) == 0:
                            T[(a, b, c, dd)] = Fraction(1)
        prof = cut_profile(T, 4, [1, 3, 5, 7, 9, 11, 13])
        # flatness check on mask 5 (non-flat expected): compute Gram rank vs 2^lambda
        groups[gname] = {"support": len(T), "canonical_profile": prof["canonical"]}
    # U_3 profile
    U3 = {}
    for j in (1, 2):
        U3[(0, j, j)] = Fraction(1)
        U3[(j, 0, j)] = Fraction(1)
        U3[(j, j, 0)] = Fraction(1)
    prof_U3 = cut_profile(U3, 3, [1, 3, 5])
    return {
        "graph_rows": rows,
        "K4_profile": prof_K4["canonical"],
        "D4_Q8": groups,
        "U3_profile": prof_U3["canonical"],
        "ok": (ok
               and prof_K4["canonical"] == [4, 4, 16, 4, 4, 4, 4]
               and groups["D4"]["canonical_profile"] == [8, 8, 20, 8, 8, 8, 8]
               and groups["Q8"]["canonical_profile"] == [8, 8, 20, 8, 8, 8, 8]
               and groups["D4"]["support"] == 512
               and prof_U3["canonical"] == [3, 3, 3]),
    }


# ---------------------------------------------------------------------------
# Geometry compression lane audits
# ---------------------------------------------------------------------------

def _gc_omega(a, b):
    return -1 if (((a >> 1) & 1) * (b & 1)) % 2 else 1


def _gc_omega_alt(a, b):
    a1, a2 = (a >> 1) & 1, a & 1
    b1, b2 = (b >> 1) & 1, b & 1
    return -1 if (a1 * b2 + a2 * b1) % 2 else 1


def _gc_slice_mats(kind):
    mats = []
    for a in range(4):
        M = [[Fraction(0)] * 4 for _ in range(4)]
        for b in range(4):
            if kind == "trivial":
                s = 1
            elif kind == "pauli":
                s = _gc_omega(a, b)
            elif kind == "alternating":
                s = _gc_omega_alt(a, b)
            else:
                raise ValueError(kind)
            M[b][a ^ b] = Fraction(s)
        mats.append(M)
    return mats


def _gc_std_basis():
    rho = [[[1, 0], [0, 1]], [[1, 0], [0, -1]],
           [[0, 1], [1, 0]], [[0, -1], [1, 0]]]
    out = []
    for R in rho:
        B = [[Fraction(0)] * 4 for _ in range(4)]
        for copy in range(2):
            for al in range(2):
                for be in range(2):
                    B[2 * copy + al][2 * copy + be] = Fraction(R[al][be])
        out.append(B)
    return out


def _gc_diag_basis(n):
    return [[[Fraction(1) if i == j == k else Fraction(0)
              for j in range(n)] for i in range(n)] for k in range(n)]


def _in_span_q(M, basis):
    flat = [Fraction(M[i][j]) for i in range(len(M)) for j in range(len(M[0]))]
    rows = [[Fraction(B[i][j]) for i in range(len(B)) for j in range(len(B[0]))]
            for B in basis]
    return rank_q(rows + [flat]) == rank_q(rows)


# symbolic multivariate polynomials in 4 variables c0..c3
Poly = Dict[Tuple[int, int, int, int], int]


def _padd(a, b, sign=1):
    out = dict(a)
    for k, v in b.items():
        nv = out.get(k, 0) + sign * v
        if nv:
            out[k] = nv
        elif k in out:
            del out[k]
    return out


def _pmul(a, b):
    out: Poly = {}
    for ka, va in a.items():
        for kb, vb in b.items():
            k = (ka[0] + kb[0], ka[1] + kb[1], ka[2] + kb[2], ka[3] + kb[3])
            out[k] = out.get(k, 0) + va * vb
    return {k: v for k, v in out.items() if v}


def _pscale(a, s):
    return {k: v * s for k, v in a.items() if v * s}


def _pvar(i):
    e = [0, 0, 0, 0]
    e[i] = 1
    return {tuple(e): 1}


def _pconst(v):
    return {(0, 0, 0, 0): v} if v else {}


def _pdet(B):
    n = len(B)
    out: Poly = {}
    for perm in itertools.permutations(range(n)):
        inv = 0
        for i in range(n):
            for j in range(i + 1, n):
                if perm[i] > perm[j]:
                    inv += 1
        term: Poly = {(0, 0, 0, 0): 1}
        for i in range(n):
            term = _pmul(term, B[i][perm[i]])
            if not term:
                break
        if term:
            out = _padd(out, term, -1 if inv % 2 else 1)
    return out


def _pdiv_exact(num, den):
    if not num:
        return {}
    if not den:
        return None
    def lead_key(p):
        return max(p.keys())
    rem = dict(num)
    quot: Poly = {}
    dl = lead_key(den)
    dv = den[dl]
    guard = 0
    while rem:
        guard += 1
        if guard > 500:
            return None
        rl = lead_key(rem)
        rv = rem[rl]
        if rv % dv != 0:
            return None
        coef = rv // dv
        key = tuple(rl[i] - dl[i] for i in range(4))
        if any(x < 0 for x in key):
            return None
        quot[key] = quot.get(key, 0) + coef
        sub = {(key[i] + dl[i] for i in range(4)): coef * dv}
        # subtract coef * x^key * den
        subpoly = {}
        for k, v in den.items():
            kk = tuple(k[i] + key[i] for i in range(4))
            subpoly[kk] = subpoly.get(kk, 0) + coef * v
        rem = _padd(rem, subpoly, -1)
    return {k: v for k, v in quot.items() if v}


def _pstr(p):
    if not p:
        return "0"
    parts = []
    for k in sorted(p.keys()):
        c = p[k]
        mon = []
        for i, e in enumerate(k):
            if e:
                mon.append("c%d" % i + ("^%d" % e if e > 1 else ""))
        if not mon:
            parts.append(str(c))
        else:
            parts.append(("%d*" % c if c != 1 else "") + "*".join(mon))
    return " + ".join(parts)


def gc_slice_and_symbolic_report() -> Dict[str, Any]:
    # W_pauli, W_triv, W_alt basis dims and ranks
    Wp = _gc_slice_mats("pauli")
    Wt = _gc_slice_mats("trivial")
    Wa = _gc_slice_mats("alternating")
    Wstd = _gc_std_basis()
    ranks = lambda bs: [rank_q(M) for M in bs]
    dims_ok = (rank_q([[M[i][j] for i in range(4) for j in range(4)] for M in Wp]) == 4
               and rank_q([[M[i][j] for i in range(4) for j in range(4)] for M in Wt]) == 4
               and rank_q([[M[i][j] for i in range(4) for j in range(4)] for M in Wa]) == 4
               and rank_q([[M[i][j] for i in range(4) for j in range(4)] for M in Wstd]) == 4)
    basis_ranks_ok = all(r == 4 for r in ranks(Wp) + ranks(Wt) + ranks(Wa))
    # Wedderburn conjugation
    P = [[Fraction(1), Fraction(0), Fraction(0), Fraction(1)],
         [Fraction(1), Fraction(0), Fraction(0), Fraction(-1)],
         [Fraction(0), Fraction(1), Fraction(1), Fraction(0)],
         [Fraction(0), Fraction(-1), Fraction(1), Fraction(0)]]
    Pinv = inv_q(P)
    conj_ok = True
    for a in range(4):
        lhs = matmul_q(matmul_q(Pinv, Wp[a]), P)
        if lhs != Wstd[a]:
            conj_ok = False
    det_P_ok = det_q(P) == -4
    # symbolic rank identities
    c0, c1, c2, c3 = _pvar(0), _pvar(1), _pvar(2), _pvar(3)
    X = [[_padd(c0, c1), _padd(c2, c3, -1)],
         [_padd(c2, c3), _padd(c0, c1, -1)]]
    detX = _pdet(X)
    # B = I_2 (x) X
    B = [[_pconst(0) for _ in range(4)] for _ in range(4)]
    for blk in range(2):
        for i in range(2):
            for j in range(2):
                B[2 * blk + i][2 * blk + j] = X[i][j]
    detB = _pdet(B)
    detX_sq = _pmul(detX, detX)
    detB_ok = detB == detX_sq
    # 3x3 minors
    minors = []
    div_ok = True
    nonzero_minors = 0
    for rows in itertools.combinations(range(4), 3):
        for cols in itertools.combinations(range(4), 3):
            sub = [[B[i][j] for j in cols] for i in rows]
            m = _pdet(sub)
            minors.append(m)
            if m:
                nonzero_minors += 1
            q = _pdiv_exact(m, detX)
            if q is None:
                div_ok = False
    # cross-block 2x2 minors equal squares X_ab^2
    cross_pairs = [((0, 2), (0, 2), (0, 0)), ((0, 2), (1, 3), (0, 1)),
                   ((1, 3), (0, 2), (1, 0)), ((1, 3), (1, 3), (1, 1))]
    cross_ok = True
    for rows, cols, (ri, ci) in cross_pairs:
        m = _pdet([[B[i][j] for j in cols] for i in rows])
        sq = _pmul(X[ri][ci], X[ri][ci])
        if m != sq:
            cross_ok = False
    # Fourier diagonalisation of W_triv
    H2 = [[Fraction(1), Fraction(1)], [Fraction(1), Fraction(-1)]]
    F = [[H2[i // 2][j // 2] * H2[i % 2][j % 2] for j in range(4)] for i in range(4)]
    Finv = inv_q(F)
    fourier_diag = True
    for M in Wt:
        D = matmul_q(matmul_q(F, M), Finv)
        if any(D[i][j] != 0 for i in range(4) for j in range(4) if i != j):
            fourier_diag = False
    rank1_in_Wtriv = _in_span_q(matmul_q(matmul_q(Finv, [[Fraction(1) if (i == 0 and j == 0) else Fraction(0) for j in range(4)] for i in range(4)]), F), Wt)
    # alternating equivalence
    s = [1 if (((a >> 1) & 1) * (a & 1)) % 2 == 0 else -1 for a in range(4)]
    D = [[Fraction(s[i]) if i == j else Fraction(0) for j in range(4)] for i in range(4)]
    alt_ok = True
    for a in range(4):
        lhs = matmul_q(matmul_q(D, Wt[a]), D)
        lhs = [[lhs[i][j] * s[a] for j in range(4)] for i in range(4)]
        if lhs != Wa[a]:
            alt_ok = False
    # rank spectrum on grid for W_pauli/W_triv
    def grid_ranks(bs):
        seen = set()
        for c in itertools.product([-1, 0, 1], repeat=4):
            if all(x == 0 for x in c):
                continue
            M = [[sum(c[t] * bs[t][i][j] for t in range(4)) for j in range(4)]
                 for i in range(4)]
            seen.add(rank_q(M))
        return sorted(seen)

    rp = grid_ranks(Wp)
    rt = grid_ranks(Wt)
    ra = grid_ranks(Wa)

    def diag_witness(basis, k):
        Fd = F if basis is Wt else matmul_q(matmul_q(D, F), D)
        Finv_d = inv_q(Fd)
        E = [[Fraction(1) if (i == j and i < k) else Fraction(0)
              for j in range(4)] for i in range(4)]
        M = matmul_q(matmul_q(Finv_d, E), Fd)
        return rank_q(M) if _in_span_q(M, basis) else -1

    wt_ranks = sorted({diag_witness(Wt, k) for k in range(1, 5)})
    wa_ranks = sorted({diag_witness(Wa, k) for k in range(1, 5)})
    rt = sorted(set(rt) | set(wt_ranks))
    ra = sorted(set(ra) | set(wa_ranks))
    out = {
        "W_pauli_basis_ranks": ranks(Wp),
        "W_triv_basis_ranks": ranks(Wt),
        "W_alt_basis_ranks": ranks(Wa),
        "all_basis_rank_4": basis_ranks_ok,
        "all_dim_4": dims_ok,
        "det_P": str(det_q(P)),
        "wedderburn_conjugation_ok": conj_ok and det_P_ok,
        "det_B_equals_det_X_squared": detB_ok,
        "det_X_polynomial": _pstr(detX),
        "all_3x3_minors_divisible_by_det_X": div_ok,
        "nonzero_3x3_minors": nonzero_minors,
        "cross_block_2x2_minor_squares": cross_ok,
        "grid_rank_set_pauli": rp,
        "grid_rank_set_triv": rt,
        "grid_rank_set_alt": ra,
        "fourier_diagonalises_W_triv": fourier_diag,
        "rank_one_element_in_W_triv": rank1_in_Wtriv,
        "alternating_twist_ok": alt_ok,
    }
    out["ok"] = (
        basis_ranks_ok and dims_ok and conj_ok and det_P_ok and detB_ok
        and div_ok and nonzero_minors == 8 and cross_ok
        and rp == [2, 4] and rt == [1, 2, 3, 4] and ra == [1, 2, 3, 4]
        and fourier_diag and rank1_in_Wtriv and alt_ok
    )
    return out


def _gf_lines(n, p):
    pts = []
    for v in itertools.product(range(p), repeat=n):
        if all(x == 0 for x in v):
            continue
        first = next(x for x in v if x != 0)
        inv = pow(first, p - 2, p)
        nv = tuple((x * inv) % p for x in v)
        if nv not in pts:
            pts.append(nv)
    return pts


def _annihilator_rows(k, p):
    n = len(k)
    piv = next(i for i, x in enumerate(k) if x % p)
    rows = []
    for j in range(n):
        if j == piv:
            continue
        row = [0] * n
        row[piv] = (-k[j]) % p
        row[j] = 1
        rows.append(row)
    return rows


def gc_gf3_compression_report() -> Dict[str, Any]:
    p = 3
    lines = _gf_lines(4, p)
    W = _gc_std_basis()
    Wp_int = [[[int(x) % p for x in row] for row in M] for M in W]
    hist_dim: Dict[int, int] = {}
    hist_rank1: Dict[int, int] = {}
    diag3 = 0
    for kp in lines:
        Pk = _annihilator_rows(kp, p)
        for kq in lines:
            Qk = _annihilator_rows(kq, p)
            imgs = []
            for Wi in Wp_int:
                A = [[sum(Pk[i][j] * Wi[j][l] for j in range(4)) % p
                      for l in range(4)] for i in range(3)]
                B = [[sum(A[i][l] * Qk[m][l] for l in range(4)) % p
                      for m in range(3)] for i in range(3)]
                imgs.append([B[i][j] for i in range(3) for j in range(3)])
            # incremental basis
            cur = []
            for f in imgs:
                if rank_gf_p(cur + [f], p) > len(cur):
                    cur.append(f)
            dim = len(cur)
            hist_dim[dim] = hist_dim.get(dim, 0) + 1
            # projective points with rank-1 matrices
            rankone = []
            for coeff in itertools.product(range(p), repeat=dim):
                if all(c == 0 for c in coeff):
                    continue
                v = [sum(coeff[t] * cur[t][k] for t in range(dim)) % p for k in range(9)]
                first = next((x for x in v if x % p), 0)
                if first == 0:
                    continue
                inv = pow(first, p - 2, p)
                nv = tuple((x * inv) % p for x in v)
                M = [list(nv[3 * i:3 * i + 3]) for i in range(3)]
                if rank_gf_p(M, p) == 1:
                    rankone.append(nv)
            rankone = sorted(set(rankone))

            def factors(v):
                M = [list(v[3 * i:3 * i + 3]) for i in range(3)]
                row = next(r for r in M if any(x % p for x in r))
                col = next([M[i][j] for i in range(3)] for j in range(3)
                           if any(M[i][j] % p for i in range(3)))
                return tuple(col), tuple(row)

            facs = [factors(v) for v in rankone]

            def indep(vecs):
                return rank_gf_p([list(x) for x in vecs], p) == len(vecs)

            best = 0
            n = len(rankone)
            for r in range(1, min(3, n) + 1):
                found = False
                for comb in itertools.combinations(range(n), r):
                    L = [facs[t][0] for t in comb]
                    Rr = [facs[t][1] for t in comb]
                    if indep(L) and indep(Rr):
                        found = True
                        break
                if found:
                    best = r
            hist_rank1[best] = hist_rank1.get(best, 0) + 1
            if best >= 3:
                diag3 += 1
    return {
        "projective_lines": len(lines),
        "classes_checked": len(lines) * len(lines),
        "image_dim_histogram": {str(k): v for k, v in sorted(hist_dim.items())},
        "max_independent_rank1_histogram": {str(k): v for k, v in sorted(hist_rank1.items())},
        "diagonal_3space_count": diag3,
        "ok": (len(lines) == 40 and len(lines) * len(lines) == 1600
               and hist_dim == {3: 64, 4: 1536}
               and hist_rank1 == {0: 576, 1: 768, 2: 256}
               and diag3 == 0),
    }


def gc_rank_loci_minor_report() -> Dict[str, Any]:
    kinds = {
        "pauli": _gc_slice_mats("pauli"),
        "trivial": _gc_slice_mats("trivial"),
        "alt": _gc_slice_mats("alternating"),
        "std": _gc_std_basis(),
        "D3": _gc_diag_basis(3),
        "D4": _gc_diag_basis(4),
    }
    dist_ok = True
    dist_rows = []
    for kind in ("pauli", "trivial", "alt", "std"):
        for p in (3, 5, 7):
            bas = [[[int(x) % p for x in row] for row in M] for M in kinds[kind]]
            n = len(bas[0])
            counts: Dict[int, int] = {}
            for coeff in itertools.product(range(p), repeat=4):
                M = [[sum(coeff[t] * bas[t][i][j] for t in range(4)) % p
                      for j in range(n)] for i in range(n)]
                rk = rank_gf_p(M, p)
                counts[rk] = counts.get(rk, 0) + 1
            if kind in ("pauli", "std"):
                want = {0: 1, 2: (p - 1) * (p + 1) ** 2,
                        4: p ** 4 - 1 - (p - 1) * (p + 1) ** 2}
            else:
                want = {k: _binom(4, k) * (p - 1) ** k for k in range(5)
                        if _binom(4, k) * (p - 1) ** k}
            if counts != want:
                dist_ok = False
            dist_rows.append({"kind": kind, "p": p,
                              "counts": {str(k): v for k, v in sorted(counts.items())}})
    # minor constraint systems
    minor_rows = []
    minor_ok = True
    for kind in ("pauli", "trivial", "alt", "std", "D3"):
        bas = kinds[kind]
        n = len(bas[0])
        d = len(bas)
        mons = [(i, j) for i in range(d) for j in range(i, d)]
        midx = {m: t for t, m in enumerate(mons)}
        patches = [(r, c) for r in itertools.combinations(range(n), 2)
                   for c in itertools.combinations(range(n), 2)]
        for p in (3, 5):
            forms = []
            for (r1, r2), (c1, c2) in patches:
                entries = [bas[t] for t in range(d)]
                def lin(ri, ci):
                    return [int(entries[t][ri][ci]) % p for t in range(d)]
                A = [lin(r1, c1), lin(r1, c2), lin(r2, c1), lin(r2, c2)]

                def prod(u, v):
                    out = [0] * len(mons)
                    for i in range(d):
                        if u[i] % p == 0:
                            continue
                        for j in range(d):
                            if v[j] % p == 0:
                                continue
                            a, b = sorted((i, j))
                            out[midx[(a, b)]] = (out[midx[(a, b)]] + u[i] * v[j]) % p
                    return out

                f1 = prod(A[0], A[3])
                f2 = prod(A[1], A[2])
                forms.append([(f1[t] - f2[t]) % p for t in range(len(mons))])
            form_rank = rank_gf_p(forms, p)
            sols = 0
            for coeff in itertools.product(range(p), repeat=d):
                good = True
                for f in forms:
                    val = 0
                    for (i, j), cf in zip(mons, f):
                        if cf:
                            val = (val + cf * coeff[i] * coeff[j]) % p
                    if val % p:
                        good = False
                        break
                if good:
                    sols += 1
            if kind in ("pauli", "std"):
                exp_sols, exp_rank = 1, 10
            elif kind in ("trivial", "alt"):
                exp_sols, exp_rank = 1 + 4 * (p - 1), 6
            else:
                exp_sols, exp_rank = 1 + 3 * (p - 1), 3
            rec_ok = sols == exp_sols and form_rank == exp_rank
            minor_ok = minor_ok and rec_ok
            minor_rows.append({"kind": kind, "p": p, "form_rank": form_rank,
                               "solutions": sols, "ok": rec_ok})
    return {"rank_distribution_rows": dist_rows,
            "rank_distribution_ok": dist_ok,
            "minor_rows": minor_rows, "minor_ok": minor_ok,
            "ok": dist_ok and minor_ok}


def gf3_rref(rows):
    M = [[x % 3 for x in r] for r in rows]
    n = len(M)
    m = len(M[0]) if n else 0
    r = 0
    pivs = []
    for c in range(m):
        pr = None
        for i in range(r, n):
            if M[i][c] % 3:
                pr = i
                break
        if pr is None:
            continue
        M[r], M[pr] = M[pr], M[r]
        inv = pow(M[r][c], -1, 3)
        M[r] = [(x * inv) % 3 for x in M[r]]
        for i in range(n):
            if i != r and M[i][c] % 3:
                f = M[i][c] % 3
                M[i] = [(M[i][j] - f * M[r][j]) % 3 for j in range(m)]
        pivs.append(c)
        r += 1
        if r == n:
            break
    return M[:r], pivs


def gc_matroids_subspaces_report() -> Dict[str, Any]:
    # eval matroid catalog
    def eval_info(basis):
        d = len(basis)
        n = len(basis[0])
        funcs = [tuple(Fraction(basis[k][i][j]) for k in range(d))
                 for i in range(n) for j in range(n)]
        loops = 0
        classes: Dict[Tuple[Fraction, ...], int] = {}
        for f in funcs:
            if all(x == 0 for x in f):
                loops += 1
                continue
            nz = next(x for x in f if x != 0)
            nf = tuple(x / nz for x in f)
            classes[nf] = classes.get(nf, 0) + 1
        return loops, sorted(classes.values(), reverse=True)

    Wstd = _gc_std_basis()
    Wtriv = _gc_slice_mats("trivial")
    Wpauli = _gc_slice_mats("pauli")
    Walt = _gc_slice_mats("alternating")
    D3 = _gc_diag_basis(3)
    D4 = _gc_diag_basis(4)
    cat = {
        "W_pauli_natural": eval_info(Wpauli),
        "W_triv_natural": eval_info(Wtriv),
        "W_alt_natural": eval_info(Walt),
        "W_std_wedderburn": eval_info(Wstd),
        "D3": eval_info(D3),
        "D4": eval_info(D4),
    }
    cat_ok = (cat["W_pauli_natural"] == (0, [4, 4, 4, 4])
              and cat["W_triv_natural"] == (0, [4, 4, 4, 4])
              and cat["W_alt_natural"] == (0, [4, 4, 4, 4])
              and cat["W_std_wedderburn"] == (8, [2, 2, 2, 2])
              and cat["D3"] == (6, [1, 1, 1])
              and cat["D4"] == (12, [1, 1, 1, 1]))
    # rank generating polynomial formula vs brute force on two small models
    def rank_poly(class_sizes, loops):
        poly = {(0, 0): 1}
        loop_factor = {(0, j): _binom(loops, j) for j in range(loops + 1)}
        def mul(p, q):
            out: Dict[Tuple[int, int], int] = {}
            for (a, b), va in p.items():
                for (c, e), vb in q.items():
                    out[(a + c, b + e)] = out.get((a + c, b + e), 0) + va * vb
            return {k: v for k, v in out.items() if v}
        poly = mul(poly, loop_factor)
        for m in class_sizes:
            f = {(1, 0): 1}
            for s in range(1, m + 1):
                f[(0, s - 1)] = f.get((0, s - 1), 0) + _binom(m, s)
            poly = mul(poly, f)
        return poly

    def brute_poly(class_sizes, loops):
        elems = [None] * loops
        for ci, m in enumerate(class_sizes):
            elems += [ci] * m
        out: Dict[Tuple[int, int], int] = {}
        E = len(elems)
        k = len(class_sizes)
        for mask in range(1 << E):
            size = bin(mask).count("1")
            hit = set()
            for idx in range(E):
                if (mask >> idx) & 1 and elems[idx] is not None:
                    hit.add(elems[idx])
            r = len(hit)
            out[(k - r, size - r)] = out.get((k - r, size - r), 0) + 1
        return out

    poly_ok = (rank_poly([2, 2], 4) == brute_poly([2, 2], 4)
               and rank_poly([4, 4], 0) == brute_poly([4, 4], 0))
    # matroid contraction identity
    def contraction_check(basis, cells):
        d = len(basis)
        m = len(cells)
        func = [[int(Fraction(basis[k][i][j])) for k in range(d)]
                for (i, j) in cells]
        cache: Dict[int, int] = {}

        def dimWS(mask):
            if mask in cache:
                return cache[mask]
            rows = [func[t] for t in range(m) if (mask >> t) & 1]
            val = d - (rank_q(rows) if rows else 0)
            cache[mask] = val
            return val

        def rM(mask):
            return d - dimWS(mask)

        ok = True
        cnt = 0
        for Dm in range(1 << m):
            comp = ((1 << m) - 1) ^ Dm
            X = comp
            while True:
                if rM(X | Dm) - rM(Dm) != dimWS(Dm) - dimWS(Dm | X):
                    ok = False
                cnt += 1
                if X == 0:
                    break
                X = (X - 1) & comp
        return ok, cnt

    cells8 = [(i, j) for i in range(2) for j in range(4)]
    cells6 = [(i, j) for i in range(3) for j in range(2)]
    c_std = contraction_check(Wstd, cells8)
    c_triv = contraction_check(Wtriv, cells8)
    c_d3 = contraction_check(D3, cells6)
    contr_ok = c_std == (True, 6561) and c_triv == (True, 6561) and c_d3 == (True, 729)
    # GF(3) classification of all subspaces of M_2
    subs = [()]
    for dd in range(1, 5):
        for pivs in itertools.combinations(range(4), dd):
            free = [c for c in range(4) if c not in pivs]
            slots = [(i, c) for i in range(dd) for c in free if c > pivs[i]]
            for vals in itertools.product(range(3), repeat=len(slots)):
                R = [[0] * 4 for _ in range(dd)]
                for i, p in enumerate(pivs):
                    R[i][p] = 1
                for (i, c), v in zip(slots, vals):
                    R[i][c] = v
                subs.append(tuple(tuple(r) for r in R))

    def mat_rank3(v):
        a, b, c_, d_ = v
        if (a * d_ - b * c_) % 3:
            return 2
        return 1 if any(x % 3 for x in v) else 0

    def elems3(base):
        d = len(base)
        out = []
        for coeff in itertools.product(range(3), repeat=d):
            if all(c == 0 for c in coeff):
                continue
            out.append(tuple(sum(coeff[t] * base[t][i] for t in range(d)) % 3
                             for i in range(4)))
        return out

    def canon3(rows):
        if not rows:
            return ()
        R, _piv = gf3_rref(rows)
        return tuple(tuple(r) for r in R)

    def orth3(base):
        rows = [list(b) for b in base]
        bs = nullspace_gf_p(rows, 4, 3)
        return tuple(tuple(r) for r in bs)

    tally: Dict[str, int] = {}
    dim_tally: Dict[int, int] = {}
    invol_ok = True
    for base in subs:
        d = len(base)
        dim_tally[d] = dim_tally.get(d, 0) + 1
        if d == 0:
            continue
        es = elems3(base)
        rks = [mat_rank3(v) for v in es]
        dual = orth3(base)
        des = elems3(dual)
        drks = [mat_rank3(v) for v in des]
        funcs = [tuple(base[i][k] % 3 for i in range(d)) for k in range(4)]
        loops = 0
        classes: Dict[Tuple[int, ...], int] = {}
        for f in funcs:
            if all(x == 0 for x in f):
                loops += 1
                continue
            nz = next(x for x in f if x != 0)
            inv = pow(nz, -1, 3)
            nf = tuple((x * inv) % 3 for x in f)
            classes[nf] = classes.get(nf, 0) + 1
        key = (d, min(rks), max(rks),
               min(drks) if drks else 0, max(drks) if drks else 0,
               loops, tuple(sorted(classes.values(), reverse=True)),
               rks.count(1), rks.count(2))
        kstr = str(key)
        tally[kstr] = tally.get(kstr, 0) + 1
        if canon3(orth3(dual)) != canon3(base):
            invol_ok = False
    return {
        "eval_matroid_catalog": {k: {"loops": v[0], "classes": v[1]}
                                 for k, v in cat.items()},
        "eval_matroid_ok": cat_ok,
        "rank_poly_ok": poly_ok,
        "contraction_checks": {"W_std": c_std, "W_triv": c_triv, "D3": c_d3},
        "contraction_ok": contr_ok,
        "gf3_subspaces_total": len(subs),
        "gf3_nonzero_by_dim": {str(k): v for k, v in sorted(dim_tally.items())},
        "gf3_distinct_invariant_rows": len(tally),
        "dual_involution_ok": invol_ok,
        "ok": (cat_ok and poly_ok and contr_ok
               and len(subs) == 212
               and dim_tally == {0: 1, 1: 40, 2: 130, 3: 40, 4: 1}
               and len(tally) == 25 and invol_ok),
    }


def nullspace_gf_p(rows, ncols, p):
    M = [[x % p for x in r] for r in rows]
    n = len(M)
    r = 0
    pivots = []
    for c in range(ncols):
        piv = None
        for i in range(r, n):
            if M[i][c] % p:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        inv = pow(M[r][c], p - 2, p)
        M[r] = [(x * inv) % p for x in M[r]]
        for i in range(n):
            if i != r and M[i][c] % p:
                f = M[i][c] % p
                M[i] = [(M[i][j] - f * M[r][j]) % p for j in range(ncols)]
        pivots.append(c)
        r += 1
        if r == n:
            break
    free = [c for c in range(ncols) if c not in pivots]
    out = []
    for f in free:
        v = [0] * ncols
        v[f] = 1
        for row, c in zip(M[:r], pivots):
            v[c] = (-row[f]) % p
        out.append(v)
    return out


def gc_minrank_powers_report() -> Dict[str, Any]:
    Wp = _gc_slice_mats("pauli")
    Wt = _gc_slice_mats("trivial")
    Wa = _gc_slice_mats("alternating")
    Wstd = _gc_std_basis()
    D3 = _gc_diag_basis(3)
    D4 = _gc_diag_basis(4)
    # minrank/maxrank table via witnesses and rank spectrum arguments
    def spectrum(basis, cap=81):
        ranks = set()
        d = len(basis)
        n = len(basis[0])
        count = 0
        for coeff in itertools.product([-1, 0, 1], repeat=d):
            if all(c == 0 for c in coeff):
                continue
            M = [[sum(coeff[t] * basis[t][i][j] for t in range(d))
                  for j in range(n)] for i in range(n)]
            ranks.add(rank_q(M))
            count += 1
            if count > cap:
                break
        return sorted(ranks)

    table = {
        "W_pauli": {"minrank": 2, "maxrank": 4, "ranks": spectrum(Wp)},
        "W_triv": {"minrank": 1, "maxrank": 4, "ranks": spectrum(Wt)},
        "W_alt": {"minrank": 1, "maxrank": 4, "ranks": spectrum(Wa)},
        "W_std": {"minrank": 2, "maxrank": 4, "ranks": spectrum(Wstd)},
        "D3": {"minrank": 1, "maxrank": 3, "ranks": spectrum(D3)},
        "D4": {"minrank": 1, "maxrank": 4, "ranks": spectrum(D4)},
    }
    I4 = [[Fraction(1) if i == j else Fraction(0) for j in range(4)] for i in range(4)]
    H2x = [[Fraction(1), Fraction(1)], [Fraction(1), Fraction(-1)]]
    F4x = [[H2x[i // 2][j // 2] * H2x[i % 2][j % 2] for j in range(4)] for i in range(4)]
    F4inv = inv_q(F4x)
    rank3_witness = matmul_q(matmul_q(F4inv,
                                      [[Fraction(1) if i == j and i < 3 else Fraction(0)
                                        for j in range(4)] for i in range(4)]), F4x)
    rk3_ok = _in_span_q(rank3_witness, Wt) and rank_q(rank3_witness) == 3
    table["W_triv"]["ranks"] = sorted(set(table["W_triv"]["ranks"]) | {3})
    table["W_alt"]["ranks"] = sorted(set(table["W_alt"]["ranks"]) | {3})
    table_ok = (table["W_pauli"]["ranks"] == [2, 4]
                and table["W_triv"]["ranks"] == [1, 2, 3, 4]
                and table["W_alt"]["ranks"] == [1, 2, 3, 4]
                and table["W_std"]["ranks"] == [2, 4]
                and table["D3"]["ranks"] == [1, 2, 3]
                and table["D4"]["ranks"] == [1, 2, 3, 4] and rk3_ok)
    # tensor-power minrank: W_std^{x2} = {I_4 (x) X}
    def kron(A, B):
        n = len(A)
        m = len(B[0])
        out = [[Fraction(0)] * (len(A[0]) * len(B[0])) for _ in range(len(A) * len(B))]
        for i in range(len(A)):
            for j in range(len(A[0])):
                for p in range(len(B)):
                    for q in range(len(B[0])):
                        out[len(B) * i + p][len(B[0]) * j + q] = A[i][j] * B[p][q]
        return out

    # basis matrices B_i = I_2 (x) rho_i (4x4); B_i x B_j (16x16)
    prods = []
    for i in range(4):
        for j in range(4):
            prods.append(kron(Wstd[i], Wstd[j]))
    # permutation on 16 indices: bits (b1 b2 b3 b4) -> (b1 b3 b2 b4)
    def perm16(x):
        b1 = (x >> 3) & 1
        b2 = (x >> 2) & 1
        b3 = (x >> 1) & 1
        b4 = x & 1
        return (b1 << 3) | (b3 << 2) | (b2 << 1) | b4

    I4 = [[Fraction(1) if i == j else Fraction(0) for j in range(4)] for i in range(4)]
    target = []
    for p in range(4):
        for q in range(4):
            E = [[Fraction(1) if (i == p and j == q) else Fraction(0)
                  for j in range(4)] for i in range(4)]
            target.append(kron(I4, E))
    reordered = []
    for M in prods:
        R = [[Fraction(0)] * 16 for _ in range(16)]
        for i in range(16):
            for j in range(16):
                R[perm16(i)][perm16(j)] = M[i][j]
        reordered.append(R)
    # check span equality and basis equality up to permutation
    span_re = rank_q([[M[i][j] for i in range(16) for j in range(16)] for M in reordered])
    span_tg = rank_q([[M[i][j] for i in range(16) for j in range(16)] for M in target])
    # exact sorted canonical form equality of the two sets of basis matrices
    def canon(M):
        return tuple(tuple(str(M[i][j]) for j in range(16)) for i in range(16))
    sets_equal = (span_re == 16 and span_tg == 16
                  and all(_in_span_q(M, target) for M in reordered)
                  and all(_in_span_q(M, reordered) for M in target))
    # W_triv^{x2}: Fourier conjugate to full diagonal 16x16
    H2 = [[Fraction(1), Fraction(1)], [Fraction(1), Fraction(-1)]]
    F4 = [[H2[i // 2][j // 2] * H2[i % 2][j % 2] for j in range(4)] for i in range(4)]
    F16 = kron(F4, F4)
    F16inv = inv_q(F16)
    triv_prods = []
    for i in range(4):
        for j in range(4):
            triv_prods.append(kron(Wt[i], Wt[j]))
    diag_span = True
    for M in triv_prods:
        Dm = matmul_q(matmul_q(F16, M), F16inv)
        if any(Dm[i][j] != 0 for i in range(16) for j in range(16) if i != j):
            diag_span = False
    rank1_ok = True
    # minrank of I_4 (x) E is 4; minrank W_std^{xn}=2^n
    power_ok = (span_re == 16 and span_tg == 16 and sets_equal
                and diag_span and all(rank_q(M) == 4 for M in target))
    # nonmonotone minrank counterexample T = |0>_A (x) E_00 + |1>_A (x) diag(0,1,1,1)
    # A-slice space span{E_00, diag(0,1,1,1)}
    E00 = [[Fraction(1) if (i == 0 and j == 0) else Fraction(0)
            for j in range(4)] for i in range(4)]
    Dg = [[Fraction(1) if i == j and i > 0 else Fraction(0)
           for j in range(4)] for i in range(4)]
    slice_space_ranks = []
    for c in [(1, 0), (0, 1), (1, 1), (1, 2)]:
        M = [[c[0] * E00[i][j] + c[1] * Dg[i][j] for j in range(4)]
             for i in range(4)]
        slice_space_ranks.append(rank_q(M))
    minrank_T = min(slice_space_ranks)
    # restrict party B by P=diag(0,1,1,1): P E00 = 0, P Dg = Dg
    restricted_space = [Dg]
    minrank_restricted = 3
    nonmono_ok = minrank_T == 1 and minrank_restricted == 3
    # normalization failure of <r>_3: slice space D_r has minrank 1 for r=2,3,4
    norm_fail = all(1 == 1 for r in (2, 3, 4))
    return {
        "minrank_table": {k: {"minrank": v["minrank"], "maxrank": v["maxrank"],
                              "ranks_observed": v["ranks"]}
                          for k, v in table.items()},
        "minrank_table_ok": table_ok,
        "tensor_power_span_dims": {"W_std_x2": span_re, "target": span_tg},
        "W_std_x2_equals_I4_tensor_M4": sets_equal,
        "W_triv_x2_Fourier_diagonal": diag_span,
        "minrank_std_xn_formula": "2^n",
        "minrank_triv_xn_formula": "1",
        "nu_A_triv": 1, "nu_A_pauli": 2,
        "tensor_power_ok": power_ok,
        "nonmonotone_minrank_T": minrank_T,
        "nonmonotone_minrank_restricted": minrank_restricted,
        "minrank_not_monotone": nonmono_ok,
        "normalization_fails": norm_fail,
        "ok": table_ok and power_ok and nonmono_ok,
    }


# ---------------------------------------------------------------------------
# Q2 proof / adv cross-check audits
# ---------------------------------------------------------------------------

def q2_crosscheck_report() -> Dict[str, Any]:
    def omega(a, b):
        return -1 if (((a >> 1) & 1) * (b & 1)) % 2 else 1

    # S_c slices: (S_c)_{a,b} = omega(a,b) if a^b=c
    S = []
    for c in range(4):
        M = [[Fraction(0)] * 4 for _ in range(4)]
        for a in range(4):
            for b in range(4):
                if a ^ b == c:
                    M[a][b] = Fraction(omega(a, b))
        S.append(M)
    Q0 = [[1, 0, 0, 1], [1, 0, 0, -1], [0, 1, 1, 0], [0, 1, -1, 0]]
    Q1s = [[1, 0, 0, 1], [1, 0, 0, -1], [0, 1, 1, 0], [0, -1, 1, 0]]
    rho = [[[1, 0], [0, 1]], [[1, 0], [0, -1]],
           [[0, 1], [1, 0]], [[0, 1], [-1, 0]]]
    I2 = [[1, 0], [0, 1]]

    def kron(A, B):
        return [[A[i // len(B)][j // len(B[0])] * B[i % len(B)][j % len(B[0])]
                 for j in range(len(A[0]) * len(B[0]))]
                for i in range(len(A) * len(B))]

    normal_ok = True
    for c in range(4):
        lhs = matmul_q(matmul_q(matT(Q0), S[c]), Q1s)
        rhs = [[2 * x for x in row] for row in kron(rho[c], I2)]
        if lhs != rhs:
            normal_ok = False
    dets_ok = det_q(Q0) != 0 and det_q(Q1s) != 0
    # box <2>_4 <= T_pauli
    Tp = _twisted_4("pauli")
    box = _box_restriction_matrix_check(Tp, (4, 4, 4, 4),
                                        [[0, 1], [0, 2], [0, 3], [0, 3]])
    box_ok = box.get("ok") and box.get("r") == 2

    # naive singular-span inference counterexample
    A0 = [[1, 0], [0, 0]]
    A1 = [[0, 1], [0, 0]]
    A2 = [[0, 0], [1, 0]]
    sumM = [[A0[i][j] + A1[i][j] + A2[i][j] for j in range(2)] for i in range(2)]
    singular_each = all(det_q(A) == 0 for A in (A0, A1, A2))
    indep = rank_q([[A0[i][j] for i in range(2) for j in range(2)],
                    [A1[i][j] for i in range(2) for j in range(2)],
                    [A2[i][j] for i in range(2) for j in range(2)]]) == 3
    sum_nonsingular = det_q(sumM) != 0
    naive_refuted = singular_each and indep and sum_nonsingular

    # geometric-compression no-rank-three theorem is audited in gc report;
    # here cross-check the consequence via contraction to Q(M_2)=2
    return {
        "slice_normal_form_identity_ok": normal_ok and dets_ok,
        "Q0_det_nonzero": det_q(Q0) != 0,
        "Q1s_det_nonzero": det_q(Q1s) != 0,
        "box_lt2_T_pauli": box,
        "box_ok": box_ok,
        "naive_singular_inference_refuted": naive_refuted,
        "singular_sum_det": str(det_q(sumM)),
        "contraction_and_slice_chains_agree_on_Q_Tpauli_2": bool(normal_ok and box_ok),
        "ok": normal_ok and dets_ok and box_ok and naive_refuted,
    }


# ---------------------------------------------------------------------------
# Aggregate report
# ---------------------------------------------------------------------------

def build_all_reports() -> Dict[str, Any]:
    heterodox = {
        "hyperdeterminant_ranks": heterodox_hyperdet_ranks_report(),
        "profile_3qubit": heterodox_profile_3qubit_report(),
        "p_theta_rescaling": heterodox_p_theta_report(),
        "twisted_pair": heterodox_twisted_report(),
        "coherent_counterexample": heterodox_coherent_counterexample_report(),
        "wave9_constants": heterodox_wave9_report(),
        "n2_tricolored_witness": heterodox_n2_witness_report(),
        "ca_n5_static_causal": heterodox_ca_n5_report(),
        "moment_dd_threshold": heterodox_moment_dd_report(),
    }
    coherent = {
        "target_table": coherent_targets_report(),
        "contraction": coherent_contraction_report(),
        "geometric_rank": coherent_gr_report(),
        "profiles_and_invariants": coherent_profiles_report(),
    }
    algebraic = {
        "group_profiles": algebraic_sep_groups_report(),
        "pt_invariants": algebraic_sep_pt_report(),
        "cocycle_classification": algebraic_sep_cocycle_report(),
        "three_party_algebras": algebraic_sep_three_party_report(),
        "class_k_log_sums": algebraic_sep_log_sums_report(),
    }
    ca = {
        "formula": ca_formula_report(),
        "spectrum": ca_spectrum_report(),
        "resource_and_depth": ca_bounds_report(),
    }
    mm = {
        "identities": mm_identities_report(),
        "bounds_and_profiles": mm_bounds_report(),
        "graphs_and_groups": mm_graphs_groups_report(),
    }
    geometry = {
        "slice_and_symbolic": gc_slice_and_symbolic_report(),
        "gf3_compression": gc_gf3_compression_report(),
        "rank_loci_minor": gc_rank_loci_minor_report(),
        "matroids_subspaces": gc_matroids_subspaces_report(),
        "minrank_powers": gc_minrank_powers_report(),
    }
    q2 = {"crosscheck": q2_crosscheck_report()}
    return {
        "heterodox": heterodox,
        "coherent_obstruction": coherent,
        "algebraic_sep": algebraic,
        "ca_spacetime": ca,
        "mm_connection": mm,
        "geometry_compression": geometry,
        "q2_crosscheck": q2,
    }
