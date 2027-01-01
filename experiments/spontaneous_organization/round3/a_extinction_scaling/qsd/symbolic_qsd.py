#!/usr/bin/env python3
"""Exact symbolic and rational-interval-certified QSD analysis.

Given an exact rational characteristic polynomial and exact QSD left-eigenvector
polynomials, this module:

1. isolates all real roots with sympy's exact rational isolation and
   independently verifies the isolating interval with a Fraction Sturm chain;
2. selects the Perron root (smallest positive for CTMC, largest in (0,1) for
   UES) and identifies the irreducible factor of the characteristic polynomial
   containing it;
3. represents the normalised QSD weights and moments exactly in the number
   field Q(lambda) = Q[x]/(f), with exact polynomial-remainder verification of
   normalisation and of every eigenvector equation;
4. evaluates guaranteed rational interval enclosures of lambda, 1/lambda,
   moments, variance, spectral gap and QSD survival exp(-lambda*t) from the
   exact algebraic representation.

Exactness labels in returned dictionaries:
* ``exact_kind == "rational"``: all reported QSD quantities are exact Fractions.
* ``exact_kind == "algebraic"``: quantities are exact elements of Q(lambda)
  represented by rational polynomials modulo the minimal polynomial; interval
  brackets are independently certified rational enclosures.
"""
from __future__ import annotations

from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Tuple

import sympy as sp

from poly_interval import (
    F,
    IV,
    check_isolating_interval,
    count_roots_open,
    exp_neg_interval,
    fmt_frac,
    p_inverse_mod,
    padd,
    pdivmod,
    pderiv,
    pgcd,
    pmul,
    pmod,
    poly_eval_iv,
    poly_from_sympy,
    poly_to_str,
    pscale,
    psub,
    ptrim,
)
import poly_interval as PI

X = sp.symbols("x")

INTERVAL_BITS = 44  # width <= 2^-44 ~ 5.7e-14


def _fraction_pairs_from_intervals(intervals) -> List[Tuple[F, F]]:
    out = []
    for (lo, hi), mult in intervals:
        if mult != 1:
            raise ValueError(f"characteristic polynomial is not square-free (multiplicity {mult})")
        out.append((F(int(lo.p), int(lo.q)), F(int(hi.p), int(hi.q))))
    out.sort(key=lambda ab: (ab[0] + ab[1]) / 2)
    return out


def _select_root(
    intervals: List[Tuple[F, F]], kind: str
) -> Tuple[int, Tuple[F, F]]:
    """Select principal root and its index in sorted intervals."""
    if kind == "ctmc":
        cand = [
            (i, ab)
            for i, ab in enumerate(intervals)
            if (ab[0] + ab[1]) / 2 > 0
        ]
        if not cand:
            raise ValueError("no positive root")
        return cand[0]
    if kind == "ues":
        cand = [
            (i, ab)
            for i, ab in enumerate(intervals)
            if 0 < (ab[0] + ab[1]) / 2 < 1
        ]
        if not cand:
            raise ValueError("no root in (0,1)")
        return cand[-1]
    raise ValueError(f"unknown root selection kind {kind!r}")


def _rational_radical_or_root(f_coeffs: List[F], decimal: float, var: str) -> Optional[str]:
    """Return exact rational/quadratic radical string when available."""
    f_coeffs = ptrim(f_coeffs)
    deg = len(f_coeffs) - 1
    if deg == 1:
        r = -f_coeffs[0] / f_coeffs[1]
        return fmt_frac(r)
    if deg == 2:
        a, b, c = f_coeffs[2], f_coeffs[1], f_coeffs[0]
        disc = b * b - 4 * a * c
        if disc < 0:
            return None
        # choose the root closest to decimal value
        roots = []
        # irrational root expressed symbolically
        sdisc = sp.sqrt(sp.Rational(disc.numerator, disc.denominator))
        for sign in (1, -1):
            expr = sp.simplify((-sp.Rational(b.numerator, b.denominator) + sign * sdisc) /
                               (2 * sp.Rational(a.numerator, a.denominator)))
            roots.append((float(expr.evalf(30)), expr))
        roots.sort(key=lambda t: abs(t[0] - decimal))
        return str(roots[0][1]).replace("sqrt", "√")
    return None


def _matrix_residuals_mod(
    weights: List[List[F]],
    matrix: List[List[F]],
    mode: str,
    modulus: List[F],
) -> List[List[F]]:
    """Exact residual vector w^T M +/- x w^T reduced modulo modulus."""
    n = len(weights)
    residuals: List[List[F]] = []
    for j in range(n):
        # sum_i w_i M_{i,j}
        expr: List[F] = []
        for i in range(n):
            mij = matrix[i][j]
            if mij:
                expr = padd(expr, pscale(weights[i], mij))
        xwj = [F(0)] + list(weights[j])  # x * w_j(x)
        if mode == "ctmc":
            # w^T Q + x w^T = 0
            full = padd(expr, xwj)
        elif mode == "ues":
            # w^T P - x w^T = 0
            full = psub(expr, xwj)
        else:
            raise ValueError(mode)
        residuals.append(pmod(full, modulus))
    return residuals


def _matrix_residuals_rational(
    weights: List[F],
    matrix: List[List[F]],
    mode: str,
    r: F,
) -> List[F]:
    n = len(weights)
    res = []
    for j in range(n):
        acc = F(0)
        for i in range(n):
            acc += weights[i] * matrix[i][j]
        acc += r * weights[j] if mode == "ctmc" else -r * weights[j]
        res.append(acc)
    return res


def _sum_polys(polys: Sequence[Sequence[F]]) -> List[F]:
    out: List[F] = []
    for p in polys:
        out = padd(out, p)
    return ptrim(out)


def analyze_exact_system(
    charpoly: Sequence[F],
    qsd_polys: Sequence[Sequence[F]],
    matrix: Sequence[Sequence[F]],
    mode: str,
    var: str = "λ",
) -> Dict:
    """Exact + interval-certified QSD analysis of one declared small chain."""
    charpoly = ptrim(charpoly)
    n = len(charpoly) - 1
    if n != len(qsd_polys):
        raise ValueError("characteristic polynomial degree and QSD vector length disagree")
    if len(pgcd(charpoly, pderiv(charpoly))) > 1:
        raise ValueError("characteristic polynomial is not square-free")

    # --- exact rational root isolation (sympy) ---
    p_expr = sum(
        sp.Rational(c.numerator, c.denominator) * X ** k for k, c in enumerate(charpoly)
    )
    p_sym = sp.Poly(p_expr, X, domain=sp.QQ)
    eps = sp.Rational(1, 2 ** INTERVAL_BITS)
    intervals = _fraction_pairs_from_intervals(p_sym.intervals(eps=eps))
    if len(intervals) != n:
        raise ValueError(f"expected {n} real roots, isolated {len(intervals)}")

    # --- independent Sturm total count on (0, B) ---
    # All CTMC roots are positive; UES roots can include a simple zero and
    # negative roots.  Strip a simple zero root if present, then verify the
    # positive root count by an independent Fraction Sturm chain.
    zmult = 0
    while zmult < len(charpoly) and charpoly[zmult] == 0:
        zmult += 1
    if zmult > 1:
        raise ValueError("zero root has multiplicity > 1")
    pos_poly = ptrim(charpoly[zmult:]) if zmult else charpoly
    B = max(ab[1] for ab in intervals) + 1
    if PI.peval(pos_poly, F(0)) == 0:
        raise ValueError("unexpected zero constant term after stripping zero roots")
    pos_count_sturm = count_roots_open(pos_poly, F(0), F(B))
    pos_intervals = [ab for ab in intervals if (ab[0] + ab[1]) / 2 > 0]
    if pos_count_sturm != len(pos_intervals):
        raise ValueError("Sturm total count disagrees with sympy isolation")

    idx2 = None
    idx1, (a, b) = _select_root(intervals, mode)
    # second root in same ordering: for ctmc next positive; for ues next lower root
    if mode == "ctmc":
        pos_sorted = [ab for ab in intervals if (ab[0] + ab[1]) / 2 > 0]
        if len(pos_sorted) >= 2:
            second_interval = pos_sorted[1]
        else:
            second_interval = None
    else:
        # second largest root (could be negative or positive) for convergence ratio
        if len(intervals) >= 2:
            # largest is intervals[-1]; second largest is intervals[-2]
            second_interval = intervals[-2]
        else:
            second_interval = None

    # certify principal isolating interval by own Sturm routine
    degenerate = (a == b)
    if not degenerate:
        if not check_isolating_interval(charpoly, a, b, expect_one=True):
            raise ValueError("principal isolating interval failed independent Sturm certificate")

    # second root interval certificate if nondegenerate
    if second_interval is not None and second_interval[0] != second_interval[1]:
        if not check_isolating_interval(charpoly, second_interval[0], second_interval[1], True):
            raise ValueError("second root isolating interval failed Sturm certificate")

    result: Dict = {
        "degree": n,
        "charpoly_ascending": [fmt_frac(c) for c in charpoly],
        "charpoly_expr": poly_to_str(charpoly, var),
        "root_count": n,
        "positive_root_count": len(pos_intervals),
        "var": var,
        "mode": mode,
        "all_roots_isolated": True,
        "squarefree": True,
    }

    # ------------------------------------------------------------------
    # Rational principal root
    # ------------------------------------------------------------------
    if degenerate:
        r = a
        vals = [PI.peval(pk, r) for pk in qsd_polys]
        if any(v < 0 for v in vals):
            raise ValueError("QSD weight negative at rational principal root")
        S = sum(vals, F(0))
        if S <= 0:
            raise ValueError("nonpositive QSD normalisation")
        weights = [v / S for v in vals]
        moments = sum((F(k + 1) * w for k, w in enumerate(weights)), F(0))
        m2 = sum((F((k + 1) ** 2) * w for k, w in enumerate(weights)), F(0))
        variance = m2 - moments * moments
        resid = _matrix_residuals_rational(weights, matrix, mode, r)
        if any(x != 0 for x in resid):
            raise ValueError("rational QSD eigenvector residual nonzero")
        if sum(weights, F(0)) != 1:
            raise ValueError("rational QSD weights do not normalise")
        iv_lam = IV.point(r)
        if mode == "ctmc":
            inv_iv = IV.point(F(1) / r)
            mean_lifetime_name = "1/lambda1"
        else:
            inv_iv = IV.point(F(1) / (F(1) - r)) if r != 1 else None
            mean_lifetime_name = "1/(1-rho1)"
        # second root / gap
        gap_iv = None
        second_info = None
        if second_interval is not None:
            c, d = second_interval
            second_info = {
                "isolating_interval": IV(c, d).to_json(),
                "degenerate_rational": (c == d),
            }
            if mode == "ctmc":
                gap_iv = IV(c - r, d - r)
                if gap_iv.lo <= 0:
                    raise ValueError("nonpositive spectral gap")
        result.update(
            {
                "exact_kind": "rational",
                "principal_root_exact": fmt_frac(r),
                "principal_root_decimal": float(r),
                "principal_interval": iv_lam.to_json(),
                "minpoly_ascending": [fmt_frac(-r), "1"],
                "minpoly_expr": f"{var} - {fmt_frac(r)}",
                "radical": _rational_radical_or_root([-r, F(1)], float(r), var),
                "qsd_weights_exact": [fmt_frac(w) for w in weights],
                "qsd_weights_intervals": [IV.point(w).to_json() for w in weights],
                "first_moment_exact": fmt_frac(moments),
                "second_moment_exact": fmt_frac(m2),
                "variance_exact": fmt_frac(variance),
                "first_moment_interval": IV.point(moments).to_json(),
                "variance_interval": IV.point(variance).to_json(),
                "exact_normalization_one": True,
                "exact_residual_all_zero": True,
                "qsd_mean_lifetime_name": mean_lifetime_name,
                "qsd_mean_lifetime_interval": inv_iv.to_json() if inv_iv else None,
                "second_root": second_info,
                "spectral_gap_interval": gap_iv.to_json() if gap_iv else None,
                "qsd_survival_brackets": _survival_brackets(iv_lam, mode),
            }
        )
        return result

    # ------------------------------------------------------------------
    # Algebraic principal root
    # ------------------------------------------------------------------
    # identify irreducible factor containing the selected root
    fl = sp.factor_list(p_expr, X)
    factor_coeffs: List[List[F]] = []
    for fac_expr, mult in fl[1]:
        fc = poly_from_sympy(fac_expr, X)
        factor_coeffs.append(fc)
    containing = []
    for fc in factor_coeffs:
        if count_roots_open(fc, a, b) == 1:
            containing.append(fc)
    if len(containing) != 1:
        raise ValueError(f"expected exactly one irreducible factor in isolating interval, got {len(containing)}")
    f = containing[0]  # ascending Fractions, monic because sympy factors over QQ are monic
    fdeg = len(f) - 1
    if fdeg < 2:
        raise ValueError("nondegenerate isolating interval but factor has degree <2")

    # exact QSD weights in Q[x]/(f)
    S_poly = _sum_polys(qsd_polys)
    invS = p_inverse_mod(S_poly, f)
    weights_mod = [pmod(pmul(pk, invS), f) for pk in qsd_polys]

    # exact normalization and eigenvector residuals modulo f
    norm_mod = pmod(_sum_polys(weights_mod), f)
    if norm_mod != [F(1)]:
        raise ValueError("exact algebraic QSD weights do not sum to 1 modulo f")
    residuals = _matrix_residuals_mod(weights_mod, matrix, mode, f)
    if any(r != [] for r in residuals):
        raise ValueError("exact algebraic QSD eigenvector residual nonzero modulo f")

    m1_mod = ptrim(
        [
            sum((F(k + 1) * (weights_mod[k][deg] if deg < len(weights_mod[k]) else F(0))
                 for k in range(n)), F(0))
            for deg in range(fdeg)
        ]
    )
    m2_mod = ptrim(
        [
            sum((F((k + 1) ** 2) * (weights_mod[k][deg] if deg < len(weights_mod[k]) else F(0))
                 for k in range(n)), F(0))
            for deg in range(fdeg)
        ]
    )
    # reduce polynomials of degree >= fdeg (weights_mod already degree < fdeg)
    m1_mod = pmod(m1_mod, f)
    m2_mod = pmod(m2_mod, f)
    var_mod = pmod(psub(m2_mod, pmul(m1_mod, m1_mod)), f)

    iv_lam = IV(a, b)
    if mode == "ctmc":
        if a <= 0:
            raise ValueError("CTMC lambda1 interval contains zero")
        inv_iv = IV(F(1) / b, F(1) / a)
        mean_lifetime_name = "1/lambda1"
    else:
        if b >= 1:
            raise ValueError("UES rho1 interval reaches 1")
        inv_iv = IV(F(1) / (F(1) - a), F(1) / (F(1) - b))
        mean_lifetime_name = "1/(1-rho1)"

    weight_ivs = [poly_eval_iv(w, iv_lam) for w in weights_mod]
    if any(iv.lo <= 0 for iv in weight_ivs):
        raise ValueError("certified QSD weight interval not strictly positive")
    m1_iv = poly_eval_iv(m1_mod, iv_lam)
    var_iv = poly_eval_iv(var_mod, iv_lam)

    gap_iv = None
    second_info = None
    if second_interval is not None:
        c, d = second_interval
        second_info = {
            "isolating_interval": IV(c, d).to_json(),
            "degenerate_rational": (c == d),
        }
        if mode == "ctmc":
            gap_iv = IV(c - b, d - a)
            if gap_iv.lo <= 0:
                raise ValueError("certified spectral gap interval not positive")

    decimal = float((a + b) / 2)
    # higher precision numeric root for readability (not load-bearing)
    try:
        roots_num = [complex(r) for r in p_sym.nroots(n=40, maxsteps=300)]
        roots_num = sorted(
            [r for r in roots_num if abs(r.imag) < 1e-12],
            key=lambda z: z.real,
        )
        # find numeric root inside [a,b] if possible
        inside = [r.real for r in roots_num if float(a) - 1e-9 <= r.real <= float(b) + 1e-9]
        if inside:
            decimal = float(inside[0])
    except Exception:
        pass

    result.update(
        {
            "exact_kind": f"algebraic_degree_{fdeg}",
            "principal_root_decimal": decimal,
            "principal_interval": iv_lam.to_json(),
            "minpoly_ascending": [fmt_frac(c) for c in f],
            "minpoly_expr": poly_to_str(f, var),
            "radical": _rational_radical_or_root(f, decimal, var),
            "qsd_weights_exact_mod_minpoly": [
                {"ascending": [fmt_frac(c) for c in w], "expr": poly_to_str(w, var)}
                for w in weights_mod
            ],
            "qsd_weights_intervals": [iv.to_json() for iv in weight_ivs],
            "first_moment_exact_mod_minpoly": {
                "ascending": [fmt_frac(c) for c in m1_mod],
                "expr": poly_to_str(m1_mod, var),
            },
            "second_moment_exact_mod_minpoly": {
                "ascending": [fmt_frac(c) for c in m2_mod],
                "expr": poly_to_str(m2_mod, var),
            },
            "variance_exact_mod_minpoly": {
                "ascending": [fmt_frac(c) for c in var_mod],
                "expr": poly_to_str(var_mod, var),
            },
            "first_moment_interval": m1_iv.to_json(),
            "variance_interval": var_iv.to_json(),
            "exact_normalization_one": True,
            "exact_residual_all_zero": True,
            "qsd_mean_lifetime_name": mean_lifetime_name,
            "qsd_mean_lifetime_interval": inv_iv.to_json(),
            "second_root": second_info,
            "spectral_gap_interval": gap_iv.to_json() if gap_iv else None,
            "qsd_survival_brackets": _survival_brackets(iv_lam, mode),
        }
    )
    return result


def _survival_brackets(iv_lam: IV, mode: str) -> List[Dict]:
    """Certified brackets for QSD survival at t=1,2,4.

    CTMC: P_pi(T>t)=exp(-lambda t).  UES: P_pi(T>t)=rho^t.
    """
    out = []
    for t in (1, 2, 4):
        if mode == "ctmc":
            iv = exp_neg_interval(iv_lam * IV.point(F(t)))
        else:
            iv = iv_lam ** t
        out.append({"t": t, "survival_interval": iv.to_json()})
    return out


def check_ues_r1_chebyshev_identity(n_max: int = 10) -> bool:
    """Verify det(rI - P_n) = 2^{1-n} T_n(r) for UES critical R_n(1)."""
    from models import make_rates, ues_transition_matrix, ues_charpoly_sympy

    r = sp.symbols("r")
    ok = True
    for n in range(2, n_max + 1):
        b, d = make_rates("R", "1", n)
        P = ues_transition_matrix(n, b, d)
        ch = ues_charpoly_sympy(n, P).as_expr()
        rhs = sp.expand(sp.chebyshevt(n, r) / sp.Integer(2) ** (n - 1))
        if sp.expand(ch - rhs) != 0:
            ok = False
            break
    return ok
