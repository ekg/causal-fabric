#!/usr/bin/env python3
"""Exact symbolic and certified quasi-stationary eigenstructure (Round 2/3 A3).

Two complementary certifications for the transient chain of the symmetric
register world:

(A) **Exact symbolic** (small worlds).  For an irreducible nonnegative rational
    block ``Q_A`` the Perron root ``rho`` is a simple root of the exact
    characteristic polynomial; we isolate it with exact rational root
    isolation, build the number field ``Q(rho)`` from its irreducible minimal
    polynomial, and compute the exact left Perron (quasi-stationary) vector
    ``v`` in ``Q(rho)^T`` by the adjugate/Krylov identity

        adj(x I - Q_A^T) = sum_{k=0}^{T-1} A_k x^k,
        A_{T-1} = I,  A_{k} = Q_A^T A_{k+1} + q_{k+1} I,

    where ``q(x) = det(xI - Q_A) = sum q_j x^j``.  ``v = sum_k A_k e rho^k``
    for a generic rational ``e`` (here all-ones) is then verified *exactly* in
    ``Q(rho)``: ``v^T Q_A = rho v^T`` and ``v > 0`` (via rational interval
    evaluation).  The doomed-class (no active node, positive edges) part of the
    quasi-stationary vector is obtained exactly from
    ``v_D^T = v_A^T C (rho I - Q_D)^{-1}`` with ``Q_D`` nilpotent.  By
    Collatz-Wielandt (Oepomo 2003, Theorem 1.1) a strictly positive vector
    satisfying ``Q_A^T v = rho v`` forces ``rho = rho(Q_A)``.

(B) **Certified enclosures** (all worlds, including K4 at L=2 where the exact
    characteristic polynomial is out of reach).  Given a rational positive
    vector ``x`` (from arbitrary-precision power iteration, rounded), we use

      * Collatz-Wielandt min/max ratios:  m(x) <= rho <= M(x);
      * Birkhoff-Hopf contraction: if ``A`` is strictly positive, then
        ``|lambda_2(A)|/rho(A) <= tau(A) = (R-1)/(R+1)``, ``R = max A/min A``
        (Han-Han 2019, Theorem 1.1, eqs. (2),(7),(8); Hopf 1963 Theorem 4.4)
        and Hilbert-metric contraction yields an exact rational upper bound

            ||x - u||_1 <= exp( log(M/m) / (1 - tau) ) - 1 <= 2E,

        where ``u`` is the normalised left Perron vector and
        ``E = (M/m - 1)/(1 - tau)`` (valid whenever ``E <= 1``).

  All quantities in the final certificates are exact Fractions.
"""
from __future__ import annotations

from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Tuple

from a3_exact import NumberField, charpoly_poly

Sparse = List[Dict[int, Fraction]]


# ---------------------------------------------------------------------------
# Sparse matrix helpers
# ---------------------------------------------------------------------------


def sparse_identity(n: int) -> Sparse:
    return [{i: Fraction(1)} for i in range(n)]


def sparse_scale(a: Sparse, s: Fraction) -> Sparse:
    return [{j: v * s for j, v in row.items()} for row in a]


def sparse_add(a: Sparse, b: Sparse) -> Sparse:
    out: Sparse = []
    for ra, rb in zip(a, b):
        row = dict(ra)
        for j, v in rb.items():
            row[j] = row.get(j, Fraction(0)) + v
        out.append({j: v for j, v in row.items() if v != 0})
    return out


def sparse_compose(a: Sparse, b: Sparse) -> Sparse:
    """Matrix product a*b of sparse rational matrices (same inner dim)."""
    out: Sparse = []
    for row in a:
        acc: Dict[int, Fraction] = {}
        for k, v in row.items():
            if v == 0:
                continue
            for j, w in b[k].items():
                acc[j] = acc.get(j, Fraction(0)) + v * w
        out.append({j: v for j, v in acc.items() if v != 0})
    return out


def sparse_power(a: Sparse, k: int) -> Sparse:
    n = len(a)
    out = sparse_identity(n)
    base = a
    while k:
        if k & 1:
            out = sparse_compose(out, base)
        base = sparse_compose(base, base)
        k >>= 1
    return out


def sparse_apply_transpose(a: Sparse, w: Sequence) -> List:
    """Column-vector action of a^T: (a^T w)_i = sum_j a[j][i] w_j."""
    out = [None] * len(w)
    for j, row in enumerate(a):
        wj = w[j]
        for i, v in row.items():
            if out[i] is None:
                out[i] = v * wj
            else:
                out[i] = out[i] + v * wj
    return out


def sparse_apply_row(w: Sequence, a: Sparse) -> List[Fraction]:
    """Row-vector action w^T a: (w^T a)_j = sum_i w_i a[i][j]."""
    n = len(a)
    out = [Fraction(0)] * n
    for i, row in enumerate(a):
        wi = w[i]
        if wi == 0:
            continue
        for j, v in row.items():
            out[j] += wi * v
    return out


def dense_positive_sparse(a: Sparse, n: int) -> bool:
    return all(len(row) == n for row in a)


# ---------------------------------------------------------------------------
# (A) Exact symbolic Perron eigenstructure
# ---------------------------------------------------------------------------


def real_root_interval(poly, ridx: int, eps_digits: int = 60) -> Tuple[Fraction, Fraction]:
    """Exact rational isolating interval for the ``ridx``-th real root."""
    from sympy import Rational

    eps = Rational(1, 10**eps_digits)
    ints = poly.intervals(eps=eps)
    lo, hi = ints[ridx][0]
    return Fraction(int(lo.p), int(lo.q)), Fraction(int(hi.p), int(hi.q))


def interval_eval_bounds(
    coeffs_asc: Sequence[Fraction], lo: Fraction, hi: Fraction
) -> Tuple[Fraction, Fraction]:
    """Rigorous bounds for sum_k c_k t^k over 0 < lo <= t <= hi."""
    assert lo > 0
    d = len(coeffs_asc)
    pow_lo = [Fraction(1)] * d
    pow_hi = [Fraction(1)] * d
    for k in range(1, d):
        pow_lo[k] = pow_lo[k - 1] * lo
        pow_hi[k] = pow_hi[k - 1] * hi
    lower = Fraction(0)
    upper = Fraction(0)
    for k, c in enumerate(coeffs_asc):
        if c >= 0:
            lower += c * pow_lo[k]
            upper += c * pow_hi[k]
        else:
            lower += c * pow_hi[k]
            upper += c * pow_lo[k]
    return lower, upper


def perron_symbolic(
    qa_rows: Sparse,
    n: int,
    rho_approx: float,
    e_vec: Optional[Sequence[Fraction]] = None,
) -> Dict[str, object]:
    """Exact Perron root and left Perron vector of an irreducible block Q_A.

    Returns a dict containing the sympy charpoly/factor, the minimal polynomial
    coefficients (ascending Fractions, monic), a rational isolating interval
    [rho_lo, rho_hi], the number field, and ``v`` = exact left Perron vector
    (normalised to sum 1) as a list of number-field elements.
    """
    from sympy import RealField, factor_list, real_roots

    T = n
    poly = charpoly_poly(qa_rows, T)
    # descending rational coefficients q_T ... q_0 of det(xI - Q_A)
    q_desc = []
    for k in range(T, -1, -1):
        c = poly.coeff_monomial(poly.gen**k)
        q_desc.append(Fraction(int(c.p), int(c.q)))
    assert q_desc[0] == 1
    fl = factor_list(poly)
    best = None
    for f, mult in fl[1]:
        if f.degree() == 0:
            continue
        rr = real_roots(f)
        for i, r in enumerate(rr):
            val = float(r.evalf(30))
            if val > 0:
                score = abs(val - rho_approx)
                if best is None or score < best[0]:
                    best = (score, f, mult, i)
    if best is None:
        raise ValueError("no positive real root of the characteristic polynomial")
    _, fac, fac_mult, ridx = best
    if fac_mult != 1:
        raise ValueError("Perron factor occurs with multiplicity != 1")
    lo, hi = real_root_interval(fac, ridx)
    # monic minimal polynomial, ascending coefficients
    lc = fac.LC()
    minpoly_desc = [Fraction(int((fac.coeff_monomial(fac.gen**k) / lc).p),
                             int((fac.coeff_monomial(fac.gen**k) / lc).q))
                    for k in range(fac.degree(), -1, -1)]
    assert minpoly_desc[0] == 1
    minpoly_asc = list(reversed(minpoly_desc))
    NF = NumberField(minpoly_asc)
    rho_el = NF.from_poly([Fraction(0), Fraction(1)])  # t (reduced mod m)

    # --- adjugate / Krylov recursion for adj(xI - Q_A^T) e -------------
    if e_vec is None:
        e_vec = [Fraction(1)] * T
    # w[k] = A_k e ; A_{T-1} = I ; A_k = Q_A^T A_{k+1} + q_{k+1} I
    w = [None] * T
    w[T - 1] = [Fraction(v) for v in e_vec]
    for k in range(T - 2, -1, -1):
        # q_{k+1} = coefficient of x^{k+1} in q(x); q_desc index T-(k+1)
        qk1 = q_desc[T - (k + 1)]
        Bw = sparse_apply_transpose(qa_rows, w[k + 1])
        w[k] = [Bw[i] + qk1 * e_vec[i] for i in range(T)]

    # --- v(shape) = sum_k w[k] rho^k, reduced modulo minpoly ----------
    v: List[List[Fraction]] = []
    for i in range(T):
        poly_asc = [w[k][i] for k in range(T)]
        v.append(NF.from_poly(poly_asc))

    # normalise so sum_i v_i = 1
    s = NF.zero()
    for vi in v:
        s = NF.add(s, vi)
    if NF.is_zero(s):
        raise ValueError("adjugate vector vanished (choose another e)")
    sinv = NF.inv(s)
    v = [NF.mul(vi, sinv) for vi in v]

    # --- exact verification: v^T Q_A == rho v^T ------------------------
    ok_eig = True
    for i in range(T):
        lhs = NF.zero()
        for j, row in enumerate(qa_rows):
            coef = row.get(i)
            if coef is not None:
                lhs = NF.add(lhs, NF.scale(v[j], coef))
        if lhs != NF.mul(rho_el, v[i]):
            ok_eig = False
            break
    # --- positivity via rigorous interval evaluation -------------------
    pos_lower = []
    for vi in v:
        lo_i, _ = interval_eval_bounds(vi, lo, hi)
        pos_lower.append(lo_i)
    ok_pos = all(l > 0 for l in pos_lower)

    return {
        "T": T,
        "charpoly_deg": poly.degree(),
        "minpoly_deg": fac.degree(),
        "minpoly_asc": minpoly_asc,
        "factor_mult": fac_mult,
        "real_root_index": ridx,
        "rho_lo": lo,
        "rho_hi": hi,
        "rho_approx": rho_approx,
        "field": NF,
        "rho_element": rho_el,
        "v": v,
        "v_min_lower_bound": min(pos_lower),
        "ok_eigenvector_exact": ok_eig,
        "ok_positive_certified": ok_pos,
        "charpoly": poly,
        "factor": fac,
    }


def extend_qsd_to_transient(
    qsd_a: Dict[str, object],
    q: "object",
    qa_orbits: Sequence[int],
    da_orbits: Sequence[int],
) -> Dict[str, object]:
    """Extend the active-class left Perron vector to the full transient QSD.

    The transient orbit quotient has block form ``[[Q_A, C], [0, Q_D]]`` with
    ``Q_D`` nilpotent (the doomed no-active-node class strictly decreases rank).
    A left eigenvector is ``(v_A, v_D)`` with
    ``v_D^T = v_A^T C (rho I - Q_D)^{-1}``; we evaluate the finite power series
    ``(rho I - Q_D)^{-1} = sum_{j>=0} rho^{-j-1} Q_D^j`` exactly in Q(rho).
    """
    from a3_world import integer_block, rational_block

    NF: NumberField = qsd_a["field"]
    rho = qsd_a["rho_element"]
    rho_inv = NF.inv(rho)
    vA = list(qsd_a["v"])
    nA = len(vA)
    nD = len(da_orbits)
    trans_rows = q.transient_orbits
    # C = Q[A, D], Q_D = Q[D, D]
    C = rational_block(q, qa_orbits, da_orbits)
    QD = rational_block(q, da_orbits, da_orbits)
    # y0 = v_A^T C  (row over D)
    y = [NF.zero() for _ in range(nD)]
    for i, row in enumerate(C):
        for j, v in row.items():
            y[j] = NF.add(y[j], NF.scale(vA[i], v))
    # v_D = sum_{j>=0} rho^{-(j+1)} y_j  with y_{j+1} = y_j Q_D ; stop when 0
    vD = [NF.zero() for _ in range(nD)]
    factor = rho_inv
    yj = y
    steps = 0
    while True:
        for j in range(nD):
            vD[j] = NF.add(vD[j], NF.mul(factor, yj[j]))
        # yj <- yj Q_D
        ynext = [NF.zero() for _ in range(nD)]
        for i, row in enumerate(QD):
            for j, v in row.items():
                ynext[j] = NF.add(ynext[j], NF.scale(yj[i], v))
        steps += 1
        if all(NF.is_zero(v) for v in ynext):
            break
        if steps > 5 * nD + 10:
            raise RuntimeError("doomed-class power series did not terminate")
        yj = ynext
        factor = NF.mul(factor, rho_inv)
    # full vector in the order of q.transient_orbits
    order = {o: k for k, o in enumerate(trans_rows)}
    v_full = [None] * len(trans_rows)
    for k, o in enumerate(qa_orbits):
        v_full[order[o]] = vA[k]
    for k, o in enumerate(da_orbits):
        v_full[order[o]] = vD[k]
    # normalise on the full transient set
    s = NF.zero()
    for vi in v_full:
        s = NF.add(s, vi)
    sinv = NF.inv(s)
    v_full = [NF.mul(vi, sinv) for vi in v_full]
    # exact verification: v_full^T Q_transient == rho v_full^T
    QT = rational_block(q, trans_rows, trans_rows)
    ok = True
    for i in range(len(trans_rows)):
        lhs = NF.zero()
        for j, row in enumerate(QT):
            coef = row.get(i)
            if coef is not None:
                lhs = NF.add(lhs, NF.scale(v_full[j], coef))
        if lhs != NF.mul(rho, v_full[i]):
            ok = False
            break
    lo = qsd_a["rho_lo"]
    hi = qsd_a["rho_hi"]
    lowers = [interval_eval_bounds(vi, lo, hi)[0] for vi in v_full]
    return {
        "field": NF,
        "rho": rho,
        "v_full": v_full,
        "ok_full_eigenvector_exact": ok,
        "ok_full_positive_certified": all(l > 0 for l in lowers),
        "full_min_lower_bound": min(lowers),
        "doomed_series_steps": steps,
        "doomed_mass": NF.sub(NF.one(), _nf_sum(NF, vA)),
    }


def _nf_sum(NF: NumberField, vec):
    s = NF.zero()
    for v in vec:
        s = NF.add(s, v)
    return s


def nf_moments(
    NF: NumberField, v_full: Sequence, weights: Sequence[int]
) -> List[Fraction]:
    """Exact ``sum_i v_i * w_i`` as a number-field element."""
    acc = NF.zero()
    for vi, w in zip(v_full, weights):
        if w:
            acc = NF.add(acc, NF.scale(vi, Fraction(int(w))))
    return acc


# ---------------------------------------------------------------------------
# (B) Certified enclosures: mpmath power iteration, CW bounds, Hilbert bound
# ---------------------------------------------------------------------------


def mp_perron_vector(
    rows: Sparse,
    n: int,
    prec: int = 140,
    periodic: bool = False,
    max_iter: int = 4000,
    tol_digits: int = 90,
) -> List[object]:
    """Arbitrary-precision power iteration for the left Perron vector.

    ``periodic=True`` applies two steps per iteration (Q^2), since for L<=2 the
    chain is bipartite and Q itself has the eigenvalue -rho.  Pure mpmath
    arithmetic; the result is only used to build a *rational* candidate whose
    certification is done exactly elsewhere.
    """
    import mpmath as mp

    with mp.workdps(prec):
        x = [mp.mpf(1) / n for _ in range(n)]
        rmp = [[(j, mp.mpf(v.numerator) / mp.mpf(v.denominator)) for j, v in row.items()]
               for row in rows]
        tol = mp.mpf(10) ** (-tol_digits)

        def step(vec):
            out = [mp.mpf(0)] * n
            for i, row in enumerate(rmp):
                xi = vec[i]
                if xi == 0:
                    continue
                for j, v in row:
                    out[j] += xi * v
            tot = mp.fsum(out)
            return [v / tot for v in out]

        steps_per_iter = 2 if periodic else 1
        for _ in range(max_iter):
            y = x
            for _ in range(steps_per_iter):
                y = step(y)
            diff = mp.fsum(abs(a - b) for a, b in zip(x, y))
            x = y
            if diff < tol:
                return list(x)
        raise RuntimeError("mp power iteration did not converge")


def rationalise_vector(
    vec, denominator_power: int = 60, prec: int = 160
) -> List[Fraction]:
    """Round an mpmath/rational vector to exact positive Fractions summing to 1."""
    import mpmath as mp

    N = 10**denominator_power
    ints: List[int] = []
    with mp.workdps(prec):
        for v in vec:
            if isinstance(v, Fraction):
                val = mp.mpf(v.numerator) / mp.mpf(v.denominator)
            else:
                val = mp.mpf(v)
            q = int(mp.nint(val * N))
            ints.append(max(1, q))
    tot = sum(ints)
    return [Fraction(q, tot) for q in ints]


def cw_bounds(x: Sequence[Fraction], rows: Sparse) -> Tuple[Fraction, Fraction]:
    """Collatz-Wielandt min/max ratios for left action ``x^T A``."""
    y = sparse_apply_row(x, rows)
    ratios = [y[i] / x[i] for i in range(len(x))]
    return min(ratios), max(ratios)


def cw_bounds_from_int_power(
    x: Sequence[Fraction], int_mat: Sequence[Sequence[int]], denom: int
) -> Tuple[Fraction, Fraction]:
    """Collatz-Wielandt ratios for ``x^T (N / denom)`` with integer ``N``.

    ``int_mat`` is ``N`` (rows of Python ints) and ``A**k = N / denom``.
    Exact rational arithmetic; avoids Fraction explosion in the matrix itself.
    """
    n = len(x)
    # common denominator for x
    Dx = 1
    for v in x:
        Dx = (Dx * v.denominator) // __import__("math").gcd(Dx, v.denominator)
    X = [int(v * Dx) for v in x]
    ratios: List[Fraction] = []
    for j in range(n):
        s = 0
        for i in range(n):
            s += X[i] * int_mat[i][j]
        ratios.append(Fraction(s, denom * X[j]))
    return min(ratios), max(ratios)


def hilbert_tau(rows: Sparse, n: int) -> Fraction:
    """Birkhoff-Hopf contraction coefficient ``tau = (R-1)/(R+1)``.

    Requires ``A`` strictly positive (every entry present and > 0).
    """
    vals = []
    for row in rows:
        if len(row) != n:
            raise ValueError("Hilbert bound needs a strictly positive matrix")
        vals.extend(row.values())
    if len(vals) != n * n or any(v <= 0 for v in vals):
        raise ValueError("Hilbert bound needs a strictly positive matrix")
    R = max(vals) / min(vals)
    return (R - 1) / (R + 1)


def hilbert_certificate(x: Sequence[Fraction], rows: Sparse, n: int) -> Dict[str, Fraction]:
    """Certified enclosure of the left Perron vector ``u`` and root ``theta``.

    Returns exact rationals ``theta_lo``, ``theta_hi`` (Collatz-Wielandt), the
    contraction coefficient ``tau``, the Hilbert-distance upper bound ``E``
    (using ``log(1+s) <= s``) and the L1 error bound ``eta`` with
    ``||x - u||_1 <= eta`` (valid if ``E <= 1``).
    """
    m, M = cw_bounds(x, rows)
    tau = hilbert_tau(rows, n)
    E = (M / m - 1) / (1 - tau)
    if E <= 1:
        eta = 2 * E
    else:
        eta = None
    return {
        "theta_lo": m,
        "theta_hi": M,
        "tau": tau,
        "E": E,
        "eta": eta,
        "certified": eta is not None,
    }


def spectral_gap_certificate(
    rows: Sparse, n: int, power: int = 1, allow_zero_entries: bool = False
) -> Dict[str, Fraction]:
    """Certified upper bound on ``|lambda_2| / rho`` from Birkhoff-Hopf.

    Applies Hopf's inequality to ``A = rows**power`` (which must be strictly
    positive): ``|lambda|^power / rho^power <= tau(A)`` for every eigenvalue
    ``lambda`` with ``lambda**power != rho**power``, hence
    ``|lambda|/rho <= tau**(1/power) <= 1 - (1-tau)/power``.
    """
    A = sparse_power(rows, power) if power > 1 else rows
    tau = hilbert_tau(A, n)
    gamma = 1 - (1 - tau) / power  # >= tau^{1/power} by Bernoulli
    return {"power": power, "tau": tau, "gamma": gamma}
