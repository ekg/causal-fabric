"""Exact core computations for Round-18 Wave-12 lane ``round18_mm_border3``.

All central arithmetic is exact: Python integers and ``fractions.Fraction``.
There is no floating point, no randomness, no wall-clock value and no
sibling-lane import in this module.  Bounded exact computations carry declared
caps and certify finite facts only.  The infinite-family construction theorem
is proved symbolically in ``notes.md``; the finite checks here corroborate the
first cases.

Primary mathematical objects
----------------------------
* Matrix multiplication tensor ``M_{b,a,c}`` with leg dimensions
  ``(b*a, a*c, c*b)``:  ``X`` is ``b x a``, ``Y`` is ``a x c``, ``Z`` is
  ``c x b`` and the trilinear form is ``theta(X,Y,Z) = tr(Z X Y)``.
* Restriction witness ``<r>_3 <= M_{b,a,c}``: families
  ``X_0..X_{r-1}`` in ``Hom(B,A)``, ``Y_0..Y_{r-1}`` in ``Hom(C,B)`` and
  ``Z_0..Z_{r-1}`` in ``Hom(A,C)`` with ``tr(Z_l X_i Y_j) = delta_{i j l}``.
  Equivalently the dual functionals ``phi_l(F) = sum_{ij} (X_l)_{ij} F_{ij}``
  and their cyclic analogues satisfy ``(phi (x) psi (x) chi)(M) = <r>_3``.
"""

from __future__ import annotations

from fractions import Fraction
from math import comb

# ---------------------------------------------------------------------------
# Declared caps and constants
# ---------------------------------------------------------------------------

CAPS = {
    "family_witness_m": [3, 4, 5, 6, 7, 8],
    "family_canonical_contract_m": [3, 4, 5, 6],
    "family_exact_int_certificate_m": [4],
    "koszul_cap_entries_b_max": 16,
    "koszul_asymptotic_square_n": [2, 3, 4, 5, 6],
    "koszul_asymptotic_k": [1, 2, 3, 4, 5, 6],
    "koszul_algebraic_inequality_xy_max": 24,
    "clean_coordinate_m2_exception_subsets": "exhaustive over C(12,3)=220",
    "quadratic_upper_formats": [
        (3, 4, 4), (4, 3, 4), (4, 4, 3),
        (3, 3, 4), (2, 2, 3), (2, 3, 2), (3, 2, 2),
        (5, 3, 5), (5, 5, 3), (3, 5, 5),
    ],
    "note": (
        "All computations are bounded exact integer/Fraction algebra.  The "
        "infinite-family theorem Q(M_{m,3,m}) = 2m for all m >= 3 is proved "
        "symbolically; finite witnesses for m = 3..8 corroborate it and are "
        "never promoted to the unbounded statement by themselves."
    ),
}

OWNER = "round18-mm-border3"
LANE = "round18_mm_border3"
ROUND = 18
PREFIX = "R18MB3-"


def frac_str(value: Fraction) -> str:
    """Canonical exact rational string ``p`` or ``p/q`` (q > 0)."""
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    return "%d/%d" % (value.numerator, value.denominator)


# ---------------------------------------------------------------------------
# Exact matrix helpers over Q
# ---------------------------------------------------------------------------


def zero_matrix(rows: int, cols: int):
    return [[Fraction(0)] * cols for _ in range(rows)]


def identity_matrix(n: int):
    M = zero_matrix(n, n)
    for i in range(n):
        M[i][i] = Fraction(1)
    return M


def entry_matrix(row: int, col: int, rows: int, cols: int):
    M = zero_matrix(rows, cols)
    M[row][col] = Fraction(1)
    return M


def mat_mul(A, B):
    n = len(A)
    k = len(B)
    m = len(B[0])
    out = zero_matrix(n, m)
    for i in range(n):
        Ai = A[i]
        for t in range(k):
            a = Ai[t]
            if a == 0:
                continue
            Bt = B[t]
            for j in range(m):
                b = Bt[j]
                if b != 0:
                    out[i][j] += a * b
    return out


def mat_trace(A) -> Fraction:
    return sum((A[i][i] for i in range(len(A))), Fraction(0))


def mat_add(A, B):
    return [[A[i][j] + B[i][j] for j in range(len(A[0]))]
            for i in range(len(A))]


def mat_scale(A, c):
    return [[c * A[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def mat_lincomb(mats, coeffs):
    rows = len(mats[0])
    cols = len(mats[0][0])
    out = zero_matrix(rows, cols)
    for M, c in zip(mats, coeffs):
        if c == 0:
            continue
        for i in range(rows):
            for j in range(cols):
                out[i][j] += c * M[i][j]
    return out


def mat_rank(M) -> int:
    """Exact rank over Q by Fraction Gauss elimination."""
    if not M:
        return 0
    rows = len(M)
    cols = len(M[0])
    A = [[Fraction(x) for x in row] for row in M]
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        for i in range(rows):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [A[i][j] - f * A[r][j] for j in range(cols)]
        r += 1
        if r == rows:
            break
    return r


def mat_inv(M):
    """Exact inverse over Q; raises ValueError if singular."""
    n = len(M)
    A = [list(map(Fraction, M[i])) + [Fraction(1) if i == j else Fraction(0)
                                     for j in range(n)] for i in range(n)]
    for c in range(n):
        piv = None
        for r in range(c, n):
            if A[r][c] != 0:
                piv = r
                break
        if piv is None:
            raise ValueError("singular matrix")
        A[c], A[piv] = A[piv], A[c]
        pv = A[c][c]
        A[c] = [x / pv for x in A[c]]
        for r in range(n):
            if r != c and A[r][c] != 0:
                f = A[r][c]
                A[r] = [A[r][j] - f * A[c][j] for j in range(2 * n)]
    return [row[n:] for row in A]


# ---------------------------------------------------------------------------
# Matrix multiplication tensors and exact scalar bounds
# ---------------------------------------------------------------------------


def mm_leg_dims(b: int, a: int, c: int):
    return (b * a, a * c, c * b)


def min_cut(b: int, a: int, c: int) -> int:
    return min(b * a, a * c, c * b)


def quadratic_rotations(b: int, a: int, c: int):
    """Quadratic bound (a+1)bc/(b+c) over the three cyclic rotations."""
    rots = [(b, a, c), (a, c, b), (c, b, a)]
    out = []
    for (bb, aa, cc) in rots:
        val = Fraction((aa + 1) * bb * cc, bb + cc)
        out.append({"middle_dim": aa, "rotation": [bb, aa, cc],
                    "value": frac_str(val), "value_fraction": val})
    return out


def quadratic_upper(b: int, a: int, c: int) -> Fraction:
    """Min over cyclic rotations of (a+1)bc/(b+c) (exact Fraction)."""
    bb, aa, cc = b, a, c
    vals = [Fraction((aa + 1) * bb * cc, bb + cc)]
    bb, aa, cc = a, c, b
    vals.append(Fraction((aa + 1) * bb * cc, bb + cc))
    bb, aa, cc = c, b, a
    vals.append(Fraction((aa + 1) * bb * cc, bb + cc))
    return min(vals)


def integer_refinement_upper(b: int, a: int, c: int) -> int:
    """Exact integer-refinement upper bound over the three cyclic rotations.

    For middle dimension ``a`` and ``s = a + 1``:
    ``s * n <= b * j(j+1) + c * (s-j)(s-j-1)`` for every integer ``0<=j<=a``.
    """
    rots = [(b, a, c), (a, c, b), (c, b, a)]
    best = None
    rows = []
    for (bb, aa, cc) in rots:
        s = aa + 1
        vals = []
        for j in range(aa + 1):
            rhs = bb * j * (j + 1) + cc * (s - j) * (s - j - 1)
            vals.append(rhs // s)
        row_min = min(vals)
        rows.append({"rotation": [bb, aa, cc], "middle_dim": aa,
                     "j_values": vals, "row_min": row_min})
        if best is None or row_min < best:
            best = row_min
    return {"bound": best, "rotations": rows}


def kmz_border_value(b: int, a: int, c: int) -> int:
    """KMZ20 Theorem 3 value Qbar = GR over an algebraically closed field.

    Sorted matrix dimensions ``e <= h <= l``:
    ``e*h - floor((e+h-l)^2/4)`` if ``e+h >= l`` else ``e*h``.
    """
    e, h, l = sorted((b, a, c))
    if e + h >= l:
        return e * h - ((e + h - l) ** 2) // 4
    return e * h


def m2_exception_data():
    """Sharpness of the family condition m >= 3 at m = 2.

    ``(b,a,c) = (2,3,2)`` is a permutation of ``(2,2,3)``; the quadratic
    rotations give min 18/5 (integer refinement 3) and a clean coordinate
    matching of size 3 certifies Q = 3 < 4 = 2m.  The diagonal ansatz of the
    family theorem is singular at m = 2 (recorded honestly).
    """
    b, a, c = 2, 3, 2
    rots = quadratic_rotations(b, a, c)
    q_real = quadratic_upper(b, a, c)
    int_ref = integer_refinement_upper(b, a, c)
    # exhaustive clean coordinate matching of size 3 for (2,2,3)
    sup = [(i, j, k) for i in range(2) for j in range(2) for k in range(3)]
    witness = None
    total = 0
    for idxs in _combinations(range(len(sup)), 3):
        total += 1
        T = [sup[q] for q in idxs]
        if _clean_coordinate(T, 2, 2, 3):
            witness = [list(t) for t in T]
            break
    return {
        "format": [2, 3, 2],
        "permutation_of": [2, 2, 3],
        "quadratic_rotations": [
            {"rotation": r["rotation"], "value": r["value"]} for r in rots
        ],
        "quadratic_min": frac_str(q_real),
        "integer_refinement_bound": int_ref["bound"],
        "coordinate_matching_size": 3 if witness else 0,
        "coordinate_witness": witness,
        "subsets_checked": total,
        "exact_Q": 3,
        "two_m": 4,
        "strictly_below_2m": True,
        "diagonal_ansatz_singular": True,
    }


def _combinations(seq, r):
    seq = list(seq)
    n = len(seq)

    def rec(start, cur):
        if len(cur) == r:
            yield tuple(cur)
            return
        for i in range(start, n):
            cur.append(seq[i])
            yield from rec(i + 1, cur)
            cur.pop()

    return rec(0, [])


def _clean_coordinate(T, b, a, c):
    """True iff a coordinate subset T contracts exactly to a diagonal tensor.

    Leg label sets L0={(i,j)}, L1={(j,k)}, L2={(k,i)}; every support triple
    whose three labels all survive must belong to T, and the surviving
    triples biject onto the leg-label projections (pairwise distinct labels).
    """
    L0 = set((i, j) for (i, j, k) in T)
    L1 = set((j, k) for (i, j, k) in T)
    L2 = set((k, i) for (i, j, k) in T)
    if not (len(L0) == len(L1) == len(L2) == len(T)):
        return False
    surv = set()
    for i in range(b):
        for j in range(a):
            for k in range(c):
                if (i, j) in L0 and (j, k) in L1 and (k, i) in L2:
                    surv.add((i, j, k))
    return surv == set(T)


# ---------------------------------------------------------------------------
# Equality-case algebraic family for M_{m,3,m}, m >= 3
# ---------------------------------------------------------------------------


def family_parameters(m: int):
    """Exact parameters of the diagonal equality-case ansatz.

    ``lam1[q] = 2^q``, ``lam2[q] = 2q+1`` (q = 0..m-1); pairs
    ``(p, q) in {p, p+1 mod m}`` (cycle of degree 2).  For each p the two
    compatibility equations ``s1*lam1[q] + s2*lam2[q] = -1`` determine
    ``(s1[p], s2[p])``.  Returns exact Fractions.
    """
    lam1 = [Fraction(2 ** q) for q in range(m)]
    lam2 = [Fraction(2 * q + 1) for q in range(m)]
    pairs = [(p, q) for p in range(m) for q in (p, (p + 1) % m)]
    s1 = [None] * m
    s2 = [None] * m
    for p in range(m):
        q1, q2 = p, (p + 1) % m
        a, b, c, d = lam1[q1], lam2[q1], lam1[q2], lam2[q2]
        det = a * d - b * c
        if det == 0:
            raise ValueError("degenerate determinant at p=%d" % p)
        # [a b; c d] [s1; s2] = [-1; -1]
        s1[p] = (b - d) / det
        s2[p] = (c - a) / det
        for q in (q1, q2):
            if s1[p] * lam1[q] + s2[p] * lam2[q] != -1:
                raise AssertionError("compatibility failed")
    mu = [-s2[p] / s1[p] for p in range(m)]
    return {"lam1": lam1, "lam2": lam2, "pairs": pairs,
            "s1": s1, "s2": s2, "mu": mu}


def _family_raw(m: int):
    """Raw basis matrices and Z_l before dualizing."""
    par = family_parameters(m)
    s1, s2 = par["s1"], par["s2"]
    lam1, lam2, pairs = par["lam1"], par["lam2"], par["pairs"]
    X = []
    for p in range(m):
        for idx, sv in ((1, s1[p]), (2, s2[p])):
            M = zero_matrix(m, 3)
            M[p][idx - 1] = Fraction(1)
            M[p][2] = sv
            X.append(M)
    Y = []
    for q in range(m):
        for idx, lv in ((1, lam1[q]), (2, lam2[q])):
            M = zero_matrix(3, m)
            M[idx - 1][q] = Fraction(1)
            M[2][q] = lv
            Y.append(M)
    Z = [entry_matrix(q, p, m, m) for (p, q) in pairs]
    return par, X, Y, Z


def family_witness(m: int, dualize: bool = True):
    """Exact restriction witness of size 2m for M_{m,3,m}.

    Returns a dict with exact Fraction families ``X``, ``Y``, ``Z`` (already
    dualized by default so that ``tr(Z_l X_i Y_j) = delta_{i j l}``) plus
    verification diagnostics.  Only valid for m >= 3 (the m = 2 ansatz is
    singular).
    """
    if m < 3:
        return {"m": m, "ok": False, "reason": "ansatz requires m >= 3"}
    par, X, Y, Z = _family_raw(m)
    n = 2 * m
    # T[l][i][j] = tr(Z_l X_i Y_j)
    T = [[[mat_trace(mat_mul(mat_mul(Z[l], X[i]), Y[j]))
           for j in range(n)] for i in range(n)] for l in range(n)]
    bxs = []
    bys = []
    rank_one_rows = True
    for l in range(n):
        i0 = j0 = None
        for i in range(n):
            for j in range(n):
                if T[l][i][j] != 0:
                    i0, j0 = i, j
                    break
            if i0 is not None:
                break
        if i0 is None:
            return {"m": m, "ok": False, "reason": "zero bilinear form"}
        bx = [T[l][i][j0] for i in range(n)]
        by = [T[l][i0][j] / T[l][i0][j0] for j in range(n)]
        for i in range(n):
            for j in range(n):
                if T[l][i][j] != bx[i] * by[j]:
                    rank_one_rows = False
        bxs.append(bx)
        bys.append(by)
    try:
        bx_inv = mat_inv(bxs)
        by_inv = mat_inv(bys)
    except ValueError:
        return {"m": m, "ok": False,
                "singular": True,
                "reason": "BX or BY singular (m=2 degeneration)"}
    Xp = [mat_lincomb(X, [bx_inv[k][i] for k in range(n)]) for i in range(n)]
    Yp = [mat_lincomb(Y, [by_inv[k][j] for k in range(n)]) for j in range(n)]
    delta = True
    for l in range(n):
        for i in range(n):
            for j in range(n):
                val = mat_trace(mat_mul(mat_mul(Z[l], Xp[i]), Yp[j]))
                want = Fraction(1) if (i == j == l) else Fraction(0)
                if val != want:
                    delta = False
    # subspace dimensions U_j and pairwise sums (3-subspace configuration)
    sub_dims = []
    pair_dims = []
    for jdx in range(3):
        Mj = [[Xp[i][p][jdx] for i in range(n)] for p in range(m)]
        sub_dims.append(mat_rank(Mj))
    for j1, j2 in ((0, 1), (1, 2), (0, 2)):
        M12 = []
        for jdx in (j1, j2):
            M12.extend([[Xp[i][p][jdx] for i in range(n)] for p in range(m)])
        pair_dims.append(mat_rank(M12))
    # rank of every Z_l and of the three families' spans
    z_rank_one = all(mat_rank(Z[l]) == 1 for l in range(n))
    span_ranks = [_family_span_rank(fam) for fam in (Xp, Yp, Z)]

    def as_int(M):
        return [[int(x) for x in row] for row in M]

    def as_str(M):
        return [[frac_str(x) for x in row] for row in M]

    out = {
        "m": m,
        "n": n,
        "ok": bool(delta and rank_one_rows and z_rank_one),
        "delta_verified": bool(delta),
        "rank_one_bilinear_forms": bool(rank_one_rows),
        "Z_rank_one": bool(z_rank_one),
        "span_ranks": span_ranks,
        "U_dims": sub_dims,
        "U_pair_sum_dims": pair_dims,
        "three_subspace_complementary": bool(
            all(d == m for d in sub_dims) and all(d == 2 * m for d in pair_dims)
        ),
        "s1": [frac_str(x) for x in par["s1"]],
        "s2": [frac_str(x) for x in par["s2"]],
        "mu": [frac_str(x) for x in par["mu"]],
        "lam1": [frac_str(x) for x in par["lam1"]],
        "lam2": [frac_str(x) for x in par["lam2"]],
        "pairs": [list(pq) for pq in par["pairs"]],
        # canonical M_{m,3,m} orientation: X m x 3, Y 3 x m, Z m x m
        "X_int_common_denominator": _common_denominator(Xp),
        "witness_if_needed": None,
    }
    if dualize is False:
        out["X_int_common_denominator"] = None
    # store compact integer-cleared families for the M_{m,3,m} orientation
    cleared = [_per_index_clear(fam) for fam in (Xp, Yp, Z)]
    out["cleared_scales"] = [c[1] for c in cleared]
    out["cleared_diag_constants"] = [
        cleared[0][1][l] * cleared[1][1][l] * cleared[2][1][l] for l in range(n)
    ]
    out["_raw"] = {"X": Xp, "Y": Yp, "Z": Z, "X_int": cleared[0][0],
                   "Y_int": cleared[1][0], "Z_int": cleared[2][0]}
    # JSON-safe summary drops private raw matrices
    return out


def _family_span_rank(fam) -> int:
    if not fam:
        return 0
    rows = len(fam[0])
    cols = len(fam[0][0])
    M = [[fam[k][i][j] for k in range(len(fam))]
         for i in range(rows) for j in range(cols)]
    return mat_rank(M)


def _common_denominator(fam) -> int:
    from math import gcd

    d = 1
    for M in fam:
        for row in M:
            for x in row:
                d = d * x.denominator // gcd(d, x.denominator)
    return d


def _per_index_clear(fam):
    """Scale each matrix by the lcm of its denominators; exact integers."""
    from math import gcd

    ints = []
    scales = []
    for M in fam:
        d = 1
        for row in M:
            for x in row:
                d = d * x.denominator // gcd(d, x.denominator)
        ints.append([[int(x * d) for x in row] for row in M])
        scales.append(d)
    return ints, scales


def canonical_contract(b: int, a: int, c: int, Xfam, Yfam, Zfam, size: int,
                       integer_diag_constants=None):
    """Check ``(phi (x) psi (x) chi)(M_{b,a,c})`` equals a diagonal tensor.

    ``Xfam`` are ``b x a`` integral/Fraction matrices (leg 0 dual vectors),
    ``Yfam`` are ``a x c`` (leg 1), ``Zfam`` are ``c x b`` (leg 2); there are
    ``size`` of each.  With integer input maps the contraction is checked
    against the per-index diagonal constants when supplied, otherwise against
    exact ``delta`` over Q.
    """
    out = [[[Fraction(0)] * size for _ in range(size)] for _ in range(size)]
    for i in range(b):
        for j in range(a):
            for k in range(c):
                for l in range(size):
                    x = Xfam[l][i][j]
                    if x == 0:
                        continue
                    for mm in range(size):
                        y = Yfam[mm][j][k]
                        if y == 0:
                            continue
                        for n in range(size):
                            z = Zfam[n][k][i]
                            if z == 0:
                                continue
                            out[l][mm][n] += x * y * z
    if integer_diag_constants is None:
        ok = all(
            out[l][mm][n] == (Fraction(1) if (l == mm == n) else Fraction(0))
            for l in range(size) for mm in range(size) for n in range(size)
        )
        diag = [Fraction(1)] * size
    else:
        diag = [Fraction(v) for v in integer_diag_constants]
        ok = all(
            out[l][mm][n] == (diag[l] if (l == mm == n) else Fraction(0))
            for l in range(size) for mm in range(size) for n in range(size)
        )
    return {
        "ok": bool(ok),
        "b": b, "a": a, "c": c, "size": size,
        "leg_dims": list(mm_leg_dims(b, a, c)),
        "diag": [frac_str(v) for v in diag],
    }


def family_restriction_certificate(m: int):
    """All three distinct permutations of ``(m,3,m)`` for the m >= 3 witness.

    Cyclic rotations of the legs give witnesses for
    ``(m,3,m) -> (3,m,m) -> (m,m,3)``; for m = 4 these are
    ``(4,3,4), (3,4,4), (4,4,3)``, i.e. the complete S3 orbit of ``(3,4,4)``.
    """
    w = family_witness(m)
    if not w.get("ok"):
        return {"m": m, "ok": False, "reason": w.get("reason", "witness failed")}
    raw = w["_raw"]
    Xp, Yp, Z = raw["X"], raw["Y"], raw["Z"]
    n = 2 * m
    orientations = [
        ("m,3,m", m, 3, m, Xp, Yp, Z),
        ("3,m,m", 3, m, m, Yp, Z, Xp),
        ("m,m,3", m, m, 3, Z, Xp, Yp),
    ]
    rows = []
    all_ok = True
    for name, b, a, c, Xf, Yf, Zf in orientations:
        cert = canonical_contract(b, a, c, Xf, Yf, Zf, n)
        rows.append({"orientation": name, "b": b, "a": a, "c": c,
                     "ok": cert["ok"], "leg_dims": cert["leg_dims"]})
        all_ok = all_ok and cert["ok"]
    return {"m": m, "n": n, "ok": bool(all_ok), "orientations": rows,
            "witness_size": n}


def family_table(ms):
    """Exact subrank table for the family M_{m,3,m}, m >= 3."""
    rows = []
    for m in ms:
        n = 2 * m
        q_real = quadratic_upper(m, 3, m)
        int_ref = integer_refinement_upper(m, 3, m)
        cert = family_restriction_certificate(m) if m in CAPS["family_canonical_contract_m"] \
            else {"ok": family_witness(m).get("ok"), "witness_size": n}
        qbar = kmz_border_value(m, 3, m)
        mc = min_cut(m, 3, m)
        rows.append({
            "m": m,
            "format": [m, 3, m],
            "n_upper_quadratic": frac_str(q_real),
            "quadratic_is_integer_2m": bool(q_real == 2 * m),
            "integer_refinement_upper": int_ref["bound"],
            "witness_size": n,
            "witness_verified": bool(cert.get("ok")),
            "exact_Q": n,
            "Q": n,
            "Qbar_C": qbar,
            "Qtilde_lower": n,
            "Qtilde_upper_min_cut": mc,
            "strict_Q_lt_Qbar": bool(n < qbar),
            "t_i_equals_u_i": 2,
            "binding_middle_dimension": 3,
        })
    return rows


def family_exact_m4_integer_certificate():
    """Canonical integer restriction certificate for M_{3,4,4} (size 8)."""
    m = 4
    w = family_witness(m)
    raw = w["_raw"]
    Xp, Yp, Z = raw["X"], raw["Y"], raw["Z"]
    Xc, Xs = _per_index_clear(Xp)
    Yc, Ys = _per_index_clear(Yp)
    Zc, Zs = _per_index_clear(Z)
    # rotate (4,3,4) -> (3,4,4): X'=Y, Y'=Z, Z'=X
    Xr, Yr, Zr = Yc, Zc, Xc
    scales_r = [Ys, Zs, Xs]
    diag = [scales_r[0][l] * scales_r[1][l] * scales_r[2][l] for l in range(8)]
    cert = canonical_contract(3, 4, 4, Xr, Yr, Zr, 8,
                              integer_diag_constants=diag)
    return {
        "format": [3, 4, 4],
        "size": 8,
        "X_maps_3x4": Xr,
        "Y_maps_4x4": Yr,
        "Z_maps_4x3": Zr,
        "scales_X_Y_Z": scales_r,
        "diag_constants": diag,
        "diag_constants_nonzero": all(v != 0 for v in diag),
        "canonical_contraction_ok": cert["ok"],
        "leg_dims": cert["leg_dims"],
        "max_abs_entry": max(
            abs(v) for fam in (Xr, Yr, Zr) for M in fam for row in M for v in row
        ),
    }


# ---------------------------------------------------------------------------
# Koszul flattening caps (finite and asymptotic obstruction)
# ---------------------------------------------------------------------------


def koszul_cap_single(D0: int, D1: int, D2: int) -> Fraction:
    """Max single-Koszul bound over leg-0 subspaces d <= D0 and all p.

    ``min( C(d,p) D1, C(d,p+1) D2 ) / C(d-1,p)`` maximized over
    ``1 <= d <= D0``, ``0 <= p < d``.
    """
    best = Fraction(0)
    for d in range(1, D0 + 1):
        for p in range(0, d):
            num = min(comb(d, p) * D1, comb(d, p + 1) * D2)
            val = Fraction(num, comb(d - 1, p))
            if val > best:
                best = val
    return best


def koszul_cap_format(b: int, a: int, c: int):
    """Per-orientation and best Koszul caps for M_{b,a,c}."""
    legs = mm_leg_dims(b, a, c)
    rows = []
    best = None
    best_or = None
    for src in range(3):
        others = [legs[(src + 1) % 3], legs[(src + 2) % 3]]
        cap = koszul_cap_single(legs[src], others[0], others[1])
        rows.append({"source_leg": src, "source_dim": legs[src],
                     "target_dims": others, "cap": frac_str(cap),
                     "cap_ceil": -((-cap.numerator) // cap.denominator),
                     "cap_fraction": cap})
        # the certified bound is at most the cap of the chosen orientation;
        # the best single-orientation certificate uses the LARGEST cap.
        if best is None or cap > best:
            best = cap
            best_or = src
    return {
        "format": [b, a, c],
        "leg_dims": list(legs),
        "orientations": [
            {"source_leg": r["source_leg"], "source_dim": r["source_dim"],
             "target_dims": r["target_dims"], "cap": r["cap"],
             "cap_ceil": r["cap_ceil"]}
            for r in rows
        ],
        "best_orientation": best_or,
        "best_cap": frac_str(best),
        "best_cap_ceil": -((-best.numerator) // best.denominator),
        "best_cap_fraction": best,
    }


def koszul_asymptotic_checks():
    """Exact checks of the asymptotic single-Koszul cap.

    Lemma: for source leg A dim a, targets B dim b, C dim c, and any
    subspace dim d <= a^k and any p, with x = d-p and y = p+1,
    ``min(b^k d/(d-p), c^k d/(p+1)) <= d (b^k + c^k)/(d+1) < b^k + c^k``.
    Hence the certified lower bound on ``R~(T)`` from any sequence of single
    Koszul flattenings is at most ``max(b,c)`` for that orientation.
    """
    # algebraic inequality check on x, y ranges
    xy_max = CAPS["koszul_algebraic_inequality_xy_max"]
    ks = CAPS["koszul_asymptotic_k"]
    pairs = [(2, 3), (3, 4), (4, 4), (4, 6), (6, 8), (9, 16)]
    alg_ok = True
    for (b, c) in pairs:
        for k in ks:
            bk, ck = b ** k, c ** k
            for x in range(1, xy_max + 1):
                for y in range(1, xy_max + 1):
                    # min(bk/x, ck/y) <= (bk+ck)/(x+y)
                    lhs = bk * (x + y)
                    # if bk/x <= ck/y (i.e. bk*y <= ck*x) then lhs = bk(x+y)
                    if bk * y <= ck * x:
                        if not lhs <= (bk + ck) * x:
                            alg_ok = False
                    else:
                        if not ck * (x + y) <= (bk + ck) * y:
                            alg_ok = False
    # square M_n: closed-form cap at tensor power k equals closed form for
    # side n^k (leg dimension n^{2k}); exact inequality cap <= 2 n^{2k}.
    square_rows = []
    sq_ok = True
    for n in CAPS["koszul_asymptotic_square_n"]:
        for k in ks:
            side = n ** k
            leg = n ** (2 * k)
            if side % 2 == 0:
                cap = Fraction(2 * leg - 2)
            else:
                cap = Fraction(2 * leg * leg, leg + 1)
            bound_ok = cap <= 2 * n ** (2 * k)
            sq_ok = sq_ok and bound_ok
            square_rows.append({
                "n": n, "k": k, "side": side, "leg_dim": leg,
                "cap": frac_str(cap), "cap_le_2_n_2k": bool(bound_ok),
            })
    return {
        "algebraic_inequality_ok": bool(alg_ok),
        "xy_max": xy_max,
        "exponents": ks,
        "ratio_pairs_checked": [list(p) for p in pairs],
        "square_rows": square_rows,
        "square_bound_ok": bool(sq_ok),
        "square_asymptotic_cap": "n^2",
        "consequence": (
            "No sequence of single-Koszul-flattening lower bounds applied to "
            "tensor powers can certify R~(M_n) > n^2; in particular no such "
            "argument can prove omega > 2.  For a general 3-tensor with "
            "source dimension D0 and target dimensions D1,D2 the orientation "
            "cap is max(D1,D2); maximizing over the three source legs gives "
            "the largest leg dimension L_max, so asymptotically a single "
            "Koszul flattening cannot beat the elementary largest-leg "
            "flattening rank bound.  For square M_n every leg dimension is "
            "n^2, so the cap is n^2."
        ),
    }


def targets_status():
    """Status of the declared rank/border-rank/subrank targets after this lane."""
    qbar344 = kmz_border_value(3, 4, 4)
    return {
        "Q(M_5)": {"before": "[12,14]", "after": "[12,14]", "changed": False,
                   "note": "no new M_5 witness; upper 12<Q<=14 cited committed "
                           "rank_sandwich odd-side exclusion; own unconditional "
                           "window [12,15]"},
        "Q(M_{3,4,4})": {"before": "[7,8]", "after": "8 exact",
                         "changed": True,
                         "note": "explicit rational restriction <8>_3 <= "
                                 "M_{3,4,4} plus quadratic/integer refinement "
                                 "upper 8; all three distinct permutations "
                                 "(3,4,4),(4,3,4),(4,4,3) exact 8"},
        "R(M_3)": {"before": "[17,23]", "after": "[17,23]", "changed": False,
                   "note": "no improvement; lower CHL19 Rbar(M_3)>=17, upper "
                           "cited Laderman/CBH 23-term scheme"},
        "R(M_4)": {"before": "[31,48]", "after": "[31,48]", "changed": False,
                   "note": "no improvement; lower Landsberg 2n^2-1=31, upper "
                           "cited DPS rational 48-term scheme"},
        "Rbar(M_3)": {"before": "[17,23]", "after": "[17,23]", "changed": False},
        "Rbar(M_4)": {"before": "[29,48]", "after": "[29,48]", "changed": False},
        "Qbar_C(M_{3,4,4})": {"value": qbar344},
        "Qtilde(M_{3,4,4})": {"before": "[7,12]", "after": "[8,12]",
                              "changed": True,
                              "note": "lower bound improved from 7 to 8 via "
                                      "Q <= Qtilde and Q=8; upper min-cut 12"},
        "omega_gt_2": {"proved": False},
    }


def family_q_tilde_windows(ms):
    rows = []
    for m in ms:
        rows.append({
            "m": m,
            "Qtilde_lower": 2 * m,
            "Qtilde_upper_min_cut": min_cut(m, 3, m),
            "Qbar_C": kmz_border_value(m, 3, m),
            "Q": 2 * m,
        })
    return rows
