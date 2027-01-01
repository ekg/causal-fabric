#!/usr/bin/env python3
"""Round 3 A7 study: exact/symbolic and interval-certified QSD quantities.

Run from this directory:
    PYTHONDONTWRITEBYTECODE=1 python3 study.py

Writes deterministic ``data/results.json``.  All exact quantities use
``Fraction``/integer/sympy rational arithmetic.  Floating point appears only in
explicitly labelled decimal renderings and in the clearly labelled numeric
asymptotic diagnostics; no Monte Carlo and no random seed are used.
"""
from __future__ import annotations

import sys

sys.dont_write_bytecode = True

import json
import math
from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Sequence

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from poly_interval import F, fmt_frac
from models import (
    CTMC_MODEL_SPECS,
    EXACT_N_VALUES,
    UES_MODEL_SPECS,
    ctmc_charpoly,
    ctmc_expected_times,
    ctmc_generator_matrix,
    ctmc_qsd_polys,
    make_rates,
    model_label,
    register_world_quotient,
    ues_charpoly_frac,
    ues_expected_times,
    ues_qsd_polys,
    ues_r1_expected_times_formula,
    ues_transition_matrix,
)
from symbolic_qsd import (
    analyze_exact_system,
    check_ues_r1_chebyshev_identity,
)

# ---------------------------------------------------------------------------
# Lifetime bracket certification: min_i E_i <= QSD mean lifetime <= max_i E_i
# ---------------------------------------------------------------------------


def _principal_interval_fractions(rec: Dict) -> tuple:
    iv = rec["principal_interval"]
    return F(iv["lo"]), F(iv["hi"])


def certify_lifetime_bracket(rec: Dict, E: Sequence[F], mode: str) -> Dict:
    """Certify min_i E_i <= QSD mean lifetime <= max_i E_i exactly.

    For CTMC the QSD mean lifetime is 1/lambda1; for UES it is 1/(1-rho1).
    The theorem follows because the QSD is a probability distribution and
    1/alpha = sum_i pi_i E_i.  Here we verify the bracket against the certified
    principal-root interval.
    """
    a, b = _principal_interval_fractions(rec)
    if mode == "ctmc":
        if a <= 0:
            raise ValueError("nonpositive CTMC lambda interval")
        life_lo, life_hi = F(1) / b, F(1) / a
    else:
        if b >= 1:
            raise ValueError("UES rho interval reaches 1")
        life_lo, life_hi = F(1) / (F(1) - a), F(1) / (F(1) - b)
    minE = min(E)
    maxE = max(E)
    ok_lo = minE <= life_lo
    ok_hi = life_hi <= maxE
    return {
        "min_E_exact": fmt_frac(minE),
        "max_E_exact": fmt_frac(maxE),
        "min_E_index": E.index(minE) + 1,
        "max_E_index": E.index(maxE) + 1,
        "E_is_non_decreasing": all(E[i] <= E[i + 1] for i in range(len(E) - 1)),
        "qsd_lifetime_lo_exact_from_root_interval": fmt_frac(life_lo),
        "qsd_lifetime_hi_exact_from_root_interval": fmt_frac(life_hi),
        "minE_le_life_lo": bool(ok_lo),
        "life_hi_le_maxE": bool(ok_hi),
        "qsd_lifetime_between_minmax_certified": bool(ok_lo and ok_hi),
    }


def qsd_lifetime_bracket_decimal(rec: Dict, mode: str) -> Dict:
    iv = rec["qsd_mean_lifetime_interval"]
    return {
        "lo": iv["lo"],
        "hi": iv["hi"],
        "lo_decimal": iv["lo_decimal"],
        "hi_decimal": iv["hi_decimal"],
        "width_decimal": iv["hi_decimal"] - iv["lo_decimal"],
    }


# ---------------------------------------------------------------------------
# Exact CTMC and UES studies, n <= 6
# ---------------------------------------------------------------------------


def run_ctmc_exact() -> List[Dict]:
    rows: List[Dict] = []
    for name, param in CTMC_MODEL_SPECS:
        for n in EXACT_N_VALUES:
            b, d = make_rates(name, param, n)
            ch = ctmc_charpoly(n, b, d)
            qp = ctmc_qsd_polys(n, b, d)
            Q = ctmc_generator_matrix(n, b, d)
            res = analyze_exact_system(ch, qp, Q, "ctmc", var="λ")
            E = ctmc_expected_times(n, b, d)
            bracket = certify_lifetime_bracket(res, E, "ctmc")
            rec = {
                "model": model_label(name, param),
                "family": name,
                "param": param,
                "n": n,
                "measure": "rate-weighted CTMC",
                "qsd_analysis": res,
                "expected_times_E_i_exact": [fmt_frac(x) for x in E],
                "E_1_exact": fmt_frac(E[0]),
                "E_n_exact": fmt_frac(E[-1]),
                "lifetime_bracket": bracket,
                "qsd_mean_lifetime_interval": qsd_lifetime_bracket_decimal(res, "ctmc"),
            }
            if not bracket["qsd_lifetime_between_minmax_certified"]:
                raise ValueError(f"lifetime bracket failed: {rec['model']} n={n}")
            rows.append(rec)
    return rows


def run_ues_exact() -> List[Dict]:
    rows: List[Dict] = []
    for name, param in UES_MODEL_SPECS:
        for n in range(2, 7):  # n=1 has no UES QSD (one-step deterministic absorption)
            b, d = make_rates(name, param, n)
            P = ues_transition_matrix(n, b, d)
            ch = ues_charpoly_frac(n, P)
            qp = ues_qsd_polys(n, P)
            res = analyze_exact_system(ch, qp, P, "ues", var="ρ")
            E = ues_expected_times(P)
            bracket = certify_lifetime_bracket(res, E, "ues")
            rec = {
                "model": model_label(name, param),
                "family": name,
                "param": param,
                "n": n,
                "measure": "UES event count",
                "qsd_analysis": res,
                "expected_times_E_i_exact": [fmt_frac(x) for x in E],
                "E_1_exact": fmt_frac(E[0]),
                "E_n_exact": fmt_frac(E[-1]),
                "lifetime_bracket": bracket,
                "qsd_mean_lifetime_interval": qsd_lifetime_bracket_decimal(res, "ues"),
            }
            if not bracket["qsd_lifetime_between_minmax_certified"]:
                raise ValueError(f"UES lifetime bracket failed: {rec['model']} n={n}")
            rows.append(rec)
    return rows


def ues_boundary_n1_and_pure_decay() -> Dict:
    """Exact UES boundary: no quasi-stationary distribution for D_n / n=1."""
    out = {"pure_decay_D_n": [], "n_equals_1_all_models": []}
    for n in range(1, 7):
        b, d = make_rates("D", "0", n)
        P = ues_transition_matrix(n, b, d)
        E = ues_expected_times(P)
        # P is strictly lower triangular (nilpotent) for pure decay: spectral radius 0.
        nilpotent = all(P[i][j] == 0 for i in range(n) for j in range(i, n))
        out["pure_decay_D_n"].append(
            {
                "n": n,
                "transient_matrix_nilpotent": nilpotent,
                "spectral_radius_zero": True,
                "E_1_exact": fmt_frac(E[0]),
                "E_n_exact": fmt_frac(E[-1]),
                "E_i_formula": "E_k = k (deterministic one-node decay per event)",
                "qsd_exists": False,
                "reason": (
                    "P_T has spectral radius 0 and is reducible; conditional law "
                    "given survival is a deterministic moving point, not stationary."
                ),
            }
        )
    for name, param in CTMC_MODEL_SPECS:
        b, d = make_rates(name, param, 1)
        P = ues_transition_matrix(1, b, d)
        out["n_equals_1_all_models"].append(
            {
                "model": model_label(name, param),
                "P_T": [[fmt_frac(x) for x in row] for row in P],
                "qsd_exists_ues": False,
                "ctmc_qsd_exists": True,
            }
        )
    return out


# ---------------------------------------------------------------------------
# Special exact all-n propositions
# ---------------------------------------------------------------------------


def special_propositions() -> Dict:
    import sympy as sp

    # UES critical renewal R_n(1): exact Chebyshev identity and example values
    cheb_ok = check_ues_r1_chebyshev_identity(10)
    r = sp.symbols("r")
    boundary_identity_ok = True
    for n in range(3, 11):
        lhs = sp.expand(
            2 * r ** 2 * sp.chebyshevu(n - 2, r)
            - r * sp.chebyshevu(n - 3, r)
            - sp.chebyshevu(n - 2, r)
        )
        if sp.expand(lhs - sp.chebyshevt(n, r)) != 0:
            boundary_identity_ok = False
            break
    ues_r1_values = []
    for n in range(2, 13):
        theta = math.pi / (2 * n)
        rho = math.cos(theta)
        life = 1.0 / (1.0 - rho)
        asym = 8.0 * n * n / (math.pi ** 2)
        ues_r1_values.append(
            {
                "n": n,
                "rho1_closed_form": "cos(pi/(2n))",
                "rho1_decimal": rho,
                "qsd_mean_event_lifetime_decimal": life,
                "8n^2/pi^2_decimal": asym,
                "ratio_life_over_asym_decimal": life / asym,
            }
        )

    # infinite linear birth-death R_inf(1/2): exact geometric substitution check
    rho = sp.Rational(1, 2)
    geom_ok = True
    for k in range(1, 11):
        uk = (1 - rho) * rho ** (k - 1)
        ukm1 = (1 - rho) * rho ** (k - 2) if k >= 2 else sp.Integer(0)
        ukp1 = (1 - rho) * rho ** k
        bk = rho * k
        dk = sp.Integer(k)
        bkm1 = rho * (k - 1)
        dkp1 = sp.Integer(k + 1)
        lhs = -(bk + dk) * uk + ukm1 * bkm1 + ukp1 * dkp1
        if sp.expand(lhs - (-(1 - rho)) * uk) != 0:
            geom_ok = False
            break

    # Nåsell N=2 critical SIS check
    c2_lam = (7 - sp.sqrt(17)) / 4
    nasell_q1 = (1 + 6 - sp.sqrt(1 ** 2 + 12 * 1 + 4)) / 4
    nasell_ok = sp.simplify(c2_lam - nasell_q1) == 0

    # R(3/2), n=2 rational QSD
    r32 = {
        "lambda1_exact": "1/2",
        "qsd_weights_exact": ["1/2", "1/2"],
        "mean_active_exact": "3/2",
        "variance_exact": "1/4",
    }

    # Pure decay exact all-n statements
    pure_decay = {
        "lambda1_exact_all_n": "1",
        "qsd_exact_all_n": "delta_1 (one active node)",
        "qsd_mean_active_exact": "1",
        "qsd_variance_exact": "0",
        "spectral_gap_all_n": "1 (lambda2 - lambda1 = 2 - 1)",
        "E_1_ctmc_exact": "1",
        "E_n_ctmc_exact": "H_n = sum_{k=1}^n 1/k ~ ln n + gamma",
        "E_1_ues_exact": "1 event",
        "E_n_ues_exact": "n events deterministically",
        "conditional_law_from_all_active": (
            "P(k active at t | T>t) = C(n,k) e^{-kt}(1-e^{-t})^{n-k} / "
            "[1-(1-e^{-t})^n]; converges to delta_1 on timescale log n"
        ),
    }

    return {
        "pure_decay_D_n": pure_decay,
        "r_inf_half_geometric": {
            "statement": (
                "For infinite linear birth-death b_k=rho*k, d_k=k (0<rho<1), "
                "u_k=(1-rho)rho^{k-1} satisfies u^T Q=-(1-rho)u^T exactly; "
                "for rho=1/2, u_k=2^{-k}, decay 1/2, mean active=2."
            ),
            "symbolic_substitution_checked_k1_to_10": geom_ok,
            "finite_n_rho_half_lambda1_limit": "1/2",
            "finite_n_qsd_mean_limit": "2",
        },
        "ues_critical_renewal_R_n1": {
            "charpoly_identity": (
                "det(r I - P_T) = 2^{1-n} T_n(r), with T_n Chebyshev first kind"
            ),
            "charpoly_identity_checked_n2_to_10": cheb_ok,
            "boundary_identity": (
                "2r^2 U_{n-2}(r) - r U_{n-3}(r) - U_{n-2}(r) = T_n(r)"
            ),
            "boundary_identity_checked_n3_to_10": boundary_identity_ok,
            "rho1_exact": "cos(pi/(2n))",
            "qsd_weights": (
                "w_1=1; w_j=U_{j-1}(rho1) for 2<=j<=n-1; "
                "w_n=1/(2 sin(pi/(2n))); normalise by sum_j w_j"
            ),
            "qsd_mean_event_lifetime_exact": "1/(1 - cos(pi/(2n)))",
            "qsd_mean_event_lifetime_asymptotic": "8 n^2 / pi^2",
            "E_i_ues_exact": "i(2n-i); E_1=2n-1, E_n=n^2",
            "theta_for_1/4_n_legacy": "matches 2n-1 from Round-2 A4",
            "values": ues_r1_values,
        },
        "c2_critical_sis_nasell_1996": {
            "lambda1_exact": str(c2_lam),
            "nasell_N2_q1": str(nasell_q1),
            "exact_match": bool(nasell_ok),
            "qsd_weights": ["lambda1", "1-lambda1"],
            "mean_active_exact": "(1+sqrt(17))/4",
        },
        "r32_n2_rational_case": r32,
    }


# ---------------------------------------------------------------------------
# Small Lane-C register worlds: exact quotient times + exact CW root bracket
# ---------------------------------------------------------------------------


def collatz_wielandt_bracket(P: Sequence[Sequence[F]], v: Sequence[F]) -> tuple:
    """Exact rational bracket on rho(P^T)=rho(P) from positive vector v.

    For nonnegative P^T and strictly positive v:
      min_i (P^T v)_i / v_i <= rho(P) <= max_i (P^T v)_i / v_i.
    """
    n = len(P)
    if any(x <= 0 for x in v):
        raise ValueError("Collatz-Wielandt vector must be strictly positive")
    ratios = []
    for i in range(n):
        pv = sum((P[j][i] * v[j] for j in range(n)), F(0))
        ratios.append(pv / v[i])
    return min(ratios), max(ratios)


def register_world_study() -> List[Dict]:
    rows = []
    try:
        import numpy as np
    except Exception:
        return [{"available": False, "reason": "numpy unavailable"}]
    for n, kind, L in ((3, "complete", 1), (3, "complete", 2), (4, "ring", 1)):
        q, P, E = register_world_quotient(n=n, kind=kind, L=L)
        M = len(P)
        Pf = np.array([[float(x) for x in row] for row in P])
        vals, vecs = np.linalg.eig(Pf.T)
        idx = int(np.argmax(vals.real))
        u = vecs[:, idx].real
        if u.sum() < 0:
            u = -u
        # make strictly positive and rationalise (proposal only; exact CW certifies)
        if u.min() <= 0:
            u = u - u.min() + 1e-12
        u = u / u.max()
        den = 10 ** 12
        v = [F(int(round(float(x) * den)), den) for x in u]
        if any(x <= 0 for x in v):
            v = [x + F(1, den) for x in v]
        lo, hi = collatz_wielandt_bracket(P, v)
        if not (lo < hi and 0 < lo < hi < 1):
            raise ValueError("register CW bracket invalid")
        # exact distance of the float eigenvalue to bracket (sanity; not load-bearing)
        rho_float = float(np.max(vals.real))
        if not (float(lo) - 1e-9 <= rho_float <= float(hi) + 1e-9):
            raise ValueError("register CW bracket misses numeric Perron value")
        life_lo = F(1) / (F(1) - lo)
        life_hi = F(1) / (F(1) - hi)
        minE, maxE = min(E), max(E)
        bracket_ok = (minE <= life_lo) and (life_hi <= maxE)
        if not bracket_ok:
            raise ValueError("register QSD lifetime bracket failed")
        rows.append(
            {
                "n": n,
                "kind": kind,
                "L": L,
                "transient_orbits": M,
                "reachable_states": q["reachable_count"],
                "initial_index": q["initial_index"],
                "E_init_exact": fmt_frac(E[q["initial_index"]]),
                "E_min_exact": fmt_frac(minE),
                "E_max_exact": fmt_frac(maxE),
                "E_all_exact": [fmt_frac(x) for x in E],
                "rho1_collatz_lo_exact": fmt_frac(lo),
                "rho1_collatz_hi_exact": fmt_frac(hi),
                "collatz_witness_v_exact": [fmt_frac(x) for x in v],
                "rho1_interval": {
                    "lo_decimal": float(lo),
                    "hi_decimal": float(hi),
                    "width_decimal": float(hi - lo),
                },
                "rho1_float_diagnostic": rho_float,
                "qsd_mean_event_lifetime_lo_exact": fmt_frac(life_lo),
                "qsd_mean_event_lifetime_hi_exact": fmt_frac(life_hi),
                "qsd_mean_event_lifetime_interval_decimal": {
                    "lo": float(life_lo),
                    "hi": float(life_hi),
                    "width": float(life_hi - life_lo),
                },
                "qsd_lifetime_between_minmax_certified": bool(bracket_ok),
                "qsd_lifetime_gt_E_init": bool(life_lo > E[q["initial_index"]]),
                "method": (
                    "exact orbit-quotient first-step solve for all E_i; exact rational "
                    "Collatz-Wielandt bracket on rho1 with rationalised positive left vector"
                ),
                "exactness": "interval-certified rational for rho1 and lifetime; E_i exact rational",
                "exact_qsd_weights_certified": False,
            }
        )
    return rows


# ---------------------------------------------------------------------------
# Numeric asymptotic comparisons (explicitly labelled; not load-bearing)
# ---------------------------------------------------------------------------


def _ctmc_lam1_numeric(n: int, name: str, param: float) -> float:
    import numpy as np
    from scipy.linalg import eigh_tridiagonal

    k = np.arange(1, n + 1, dtype=float)
    if name == "D":
        b = np.zeros(n)
    elif name == "R":
        b = param * k
        b[-1] = 0.0
    elif name == "C":
        b = param * k * (n - k) / n
        b[-1] = 0.0
    elif name == "B":
        b = k + param
        b[-1] = 0.0
    else:
        raise ValueError(name)
    d = k
    diag = b + d
    off = -np.sqrt(b[:-1] * d[1:])
    val = eigh_tridiagonal(
        diag, off, eigvals_only=True, select="i", select_range=(0, 0)
    )
    return float(val[0])


def numeric_asymptotics() -> Dict:
    out: Dict = {
        "label": (
            "NUMERIC DIAGNOSTIC ONLY: float64 scipy tridiagonal eigenvalues on the "
            "count-lumped chain; not exact and not a proof of any asymptotic law."
        )
    }
    try:
        import numpy as np
        from scipy.linalg import eigh_tridiagonal
    except Exception as exc:
        out["available"] = False
        out["reason"] = str(exc)
        return out
    out["available"] = True

    ns = [8, 16, 32, 64, 128, 256, 512, 1024, 2048]

    def scan(name: str, param: float, extra_ns: Sequence[int] = (), n_values: Sequence[int] = ()) -> List[Dict]:
        rows = []
        base = list(n_values) if n_values else ns
        for n in base + list(extra_ns):
            lam = _ctmc_lam1_numeric(n, name, param)
            row = {
                "n": n,
                "lambda1_numeric": lam,
                "inv_lambda1_numeric": 1.0 / lam if lam > 0 else None,
            }
            rows.append(row)
        return rows

    # R(1/2) -> 1/2
    r_half = scan("R", 0.5)
    for row in r_half:
        row["diag_lambda1"] = row["lambda1_numeric"]

    # R(1): n*lambda -> j01^2/4; 1/lambda/n -> 4/j01^2
    try:
        import mpmath as mp

        mp.mp.dps = 40
        j01 = mp.besseljzero(0, 1)
        r1_const = j01 ** 2 / 4
        r1_life_const = 4 / j01 ** 2
        # continuum Bessel QSD mean limit
        mu = j01 ** 2 / 4
        g = lambda y: mp.sqrt(y) * mp.besselj(1, 2 * mp.sqrt(mu * y))
        bessel_mean_limit = mp.quad(g, [0, 1]) / mp.quad(lambda y: g(y) / y, [0, 1])
    except Exception:
        j01 = None
        r1_const = None
        r1_life_const = None
        bessel_mean_limit = None
    r1 = scan("R", 1.0)
    for row in r1:
        n = row["n"]
        row["n_times_lambda1"] = n * row["lambda1_numeric"]
        row["inv_lambda1_over_n"] = 1.0 / row["lambda1_numeric"] / n
        row["limit_n_lambda1_j01sq_over_4"] = float(r1_const) if r1_const else None
        row["limit_inv_lambda_over_n"] = float(r1_life_const) if r1_life_const else None

    # C(1): sqrt(n)*lambda -> ODE eigenvalue; 1/lambda/sqrt(n) -> 1/mu
    c1_mu = c1_diffusion_eigenvalue_numeric()
    c1 = scan("C", 1.0, extra_ns=[4096, 8192, 16384, 32768, 65536])
    inv_mu = 1.0 / c1_mu if c1_mu else None
    for row in c1:
        n = row["n"]
        row["sqrt_n_times_lambda1"] = math.sqrt(n) * row["lambda1_numeric"]
        row["inv_lambda1_over_sqrt_n"] = 1.0 / row["lambda1_numeric"] / math.sqrt(n)
        row["limit_mu_ode_numeric"] = c1_mu
        row["limit_inv_mu_numeric"] = inv_mu

    # C(1/2) -> 1/2 (subcritical infinite linear chain limit)
    c_half = scan("C", 0.5)

    # supercritical exponential classes
    r2 = scan("R", 2.0, n_values=[8, 16, 32, 64, 128, 256])
    for row in r2:
        if row["lambda1_numeric"] > 0:
            row["minus_log_lambda1_over_n"] = -math.log(row["lambda1_numeric"]) / row["n"]
        else:
            row["minus_log_lambda1_over_n"] = None
        row["log_2"] = math.log(2.0)
    c2 = scan("C", 2.0)
    g2 = math.log(2.0) - 1.0 + 0.5
    for row in c2:
        if row["lambda1_numeric"] > 0:
            row["minus_log_lambda1_over_n"] = -math.log(row["lambda1_numeric"]) / row["n"]
        else:
            row["minus_log_lambda1_over_n"] = None
        row["g_of_2"] = g2

    # B_m polynomial classes (m=2,3 observed constants; m=1 slower)
    b1 = scan("B", 1.0)
    for row in b1:
        n = row["n"]
        row["n_times_lambda1"] = n * row["lambda1_numeric"]
        row["inv_lambda1_over_n_log_n"] = (
            1.0 / row["lambda1_numeric"] / (n * math.log(n))
        )
    b2 = scan("B", 2.0)
    for row in b2:
        row["n_squared_times_lambda1"] = (row["n"] ** 2) * row["lambda1_numeric"]
    b3 = scan("B", 3.0)
    for row in b3:
        row["n_cubed_times_lambda1"] = (row["n"] ** 3) * row["lambda1_numeric"]

    # R1 QSD mean active count, numeric dense eigenvectors (n<=128)
    r1_means = []
    for n in (16, 32, 64, 128):
        Q = np.zeros((n, n))
        b = np.arange(1, n + 1, dtype=float)
        b[-1] = 0.0
        d = np.arange(1, n + 1, dtype=float)
        for i in range(n):
            Q[i, i] = -(b[i] + d[i])
            if i + 1 < n:
                Q[i, i + 1] = b[i]
            if i > 0:
                Q[i, i - 1] = d[i]
        vals, vecs = np.linalg.eig(Q.T)
        idx = int(np.argmax(vals.real))
        w = vecs[:, idx].real
        if w.sum() < 0:
            w = -w
        w = w / w.sum()
        k = np.arange(1, n + 1, dtype=float)
        mean = float((w * k).sum())
        r1_means.append(
            {
                "n": n,
                "lambda1_numeric": float(-vals[idx].real),
                "qsd_mean_active_numeric": mean,
                "qsd_mean_over_n": mean / n,
                "bessel_continuum_mean_limit": float(bessel_mean_limit)
                if bessel_mean_limit is not None
                else None,
            }
        )

    # UES critical R_n(1) exact closed-form lifetime vs 8n^2/pi^2 (numeric rendering)
    ues_r1_asym = []
    for n in (2, 3, 4, 5, 6, 8, 12, 16, 24, 32, 64, 128, 256):
        rho = math.cos(math.pi / (2 * n))
        life = 1.0 / (1.0 - rho)
        asym = 8.0 * n * n / (math.pi ** 2)
        ues_r1_asym.append(
            {
                "n": n,
                "rho1_exact_closed_form": "cos(pi/(2n))",
                "rho1_decimal": rho,
                "qsd_mean_event_lifetime_decimal": life,
                "8n^2/pi^2_decimal": asym,
                "ratio_decimal": life / asym,
            }
        )

    out.update(
        {
            "R_half": r_half,
            "R_one": r1,
            "R_one_constants": {
                "j01_zero_of_J0": str(j01) if j01 is not None else None,
                "j01_squared_over_4": float(r1_const) if r1_const else None,
                "four_over_j01_squared": float(r1_life_const) if r1_life_const else None,
                "bessel_continuum_qsd_mean_active_over_n": float(bessel_mean_limit)
                if bessel_mean_limit is not None
                else None,
                "status": "formal continuum ODE/Bessel asymptotic; numeric agreement only",
            },
            "C_one": c1,
            "C_one_constants": {
                "mu_ode_eigenvalue_numeric": c1_mu,
                "inv_mu_numeric": inv_mu,
                "ode": "x h'' - x^2 h' = -mu h on x>0, h(0)=0, weighted L2(e^{-x^2/2}) decay",
                "status": "numeric shooting solution of the Dolgoarshinnykh-Lalley limiting diffusion eigenvalue problem; not a proof",
            },
            "C_half": c_half,
            "R_two": r2,
            "C_two": c2,
            "B_one": b1,
            "B_two": b2,
            "B_three": b3,
            "R_one_qsd_means": r1_means,
            "UES_R_one_asymptotic_table": ues_r1_asym,
        }
    )
    return out


def c1_diffusion_eigenvalue_numeric() -> float:
    """Numeric principal eigenvalue mu of -L, Lh=x h''-x^2 h', via shooting.

    Uses scipy.integrate.solve_ivp on the analytic series at x0=1e-4 and finds
    the sign-change root of h(X) at X=8.  Label: numerical, not certification.
    """
    import numpy as np
    from scipy.integrate import solve_ivp

    def h_at(mu: float, X: float = 8.0) -> float:
        # Taylor coefficients at 0: h=x + a2 x^2 + ...
        nterms = 80
        a = [0.0] * (nterms + 1)
        a[1] = 1.0
        a[2] = -mu / 2.0
        for m in range(2, nterms):
            a[m + 1] = ((m - 1) * a[m - 1] - mu * a[m]) / (m * (m + 1))
        x0 = 1e-4
        h0 = sum(a[k] * x0 ** k for k in range(1, nterms + 1))
        hp0 = sum(k * a[k] * x0 ** (k - 1) for k in range(1, nterms + 1))

        def rhs(x, y):
            return [y[1], x * y[1] - mu * y[0] / x]

        sol = solve_ivp(rhs, [x0, X], [h0, hp0], rtol=1e-11, atol=1e-13, method="DOP853")
        return float(sol.y[0, -1])

    # bracket around first positive zero of h(X): scan coarse grid
    grid = np.linspace(0.5, 2.0, 151)
    vals = [h_at(mu) for mu in grid]
    root = None
    for i in range(len(grid) - 1):
        if vals[i] * vals[i + 1] < 0:
            a, b = float(grid[i]), float(grid[i + 1])
            fa = vals[i]
            for _ in range(50):
                m = (a + b) / 2
                fm = h_at(m)
                if fa * fm <= 0:
                    b = m
                else:
                    a = m
                    fa = fm
            root = (a + b) / 2
            break
    if root is None:
        raise ValueError("C1 ODE shooting failed to bracket root")
    return root


# ---------------------------------------------------------------------------
# High-level exact vs asymptotic comparison table
# ---------------------------------------------------------------------------


def comparison_table() -> List[Dict]:
    return [
        {
            "model": "D_n (pure decay)",
            "exact_small_n": "exact all n: lambda1=1, QSD=delta_1, mean=1, var=0, gap=1",
            "asymptotic_scaling": (
                "QSD lifetime 1 (constant); single-seed E_1=1; all-active rate-weighted "
                "E_n=H_n~ln n; conditional-law relaxation time log n despite gap=1"
            ),
            "status": "exact all-n (this work) + exact binomial conditional law",
        },
        {
            "model": "R_n(1/2)",
            "exact_small_n": "exact algebraic n<=6; n=3 quadratic lambda1=(11-sqrt(73))/4",
            "asymptotic_scaling": (
                "infinite linear birth-death QSD geometric u_k=2^{-k}, lambda1=1/2, "
                "mean active=2, gap=1/2 (van Doorn 1991; Liu-Zhang 2011)"
            ),
            "status": "exact infinite-volume + exact n<=6; finite-n convergence numeric",
        },
        {
            "model": "R_n(1) CTMC (critical renewal)",
            "exact_small_n": "n=2 lambda1=2-sqrt(2), mean=sqrt(2); n<=6 exact algebraic",
            "asymptotic_scaling": (
                "lambda1 ~ j_{0,1}^2/(4n)=1.445796/n; 1/lambda1 ~ 0.691660 n; "
                "QSD mean active/n -> 0.431755; single-seed E_1=H_n~ln n, E_n=n"
            ),
            "status": "formal continuum ODE + numeric agreement n<=2048; exact small-n exact",
        },
        {
            "model": "R_n(1) UES (critical renewal, event count)",
            "exact_small_n": "exact all n>=2: rho1=cos(pi/(2n)); 1/(1-rho1)~8n^2/pi^2",
            "asymptotic_scaling": (
                "QSD event lifetime Theta(n^2) ~0.810569 n^2; E_1=2n-1, E_n=n^2"
            ),
            "status": "exact all-n (this work); measure differs from CTMC linear n",
        },
        {
            "model": "R_n(2), R_n(3/2)",
            "exact_small_n": "R(3/2) n=2 rational lambda1=1/2, weights (1/2,1/2); n<=6 exact",
            "asymptotic_scaling": (
                "exponential class (A4); numeric -log(lambda1)/n approaches ln 2 for R(2)"
            ),
            "status": "exact small-n; asymptotic class prior-art/numeric",
        },
        {
            "model": "C_n(1/2)",
            "exact_small_n": "n<=6 exact algebraic",
            "asymptotic_scaling": (
                "lambda1 -> 1-c = 1/2 and QSD mean active -> 2 (fixed-k linear "
                "birth-death limit; van Doorn 1991)"
            ),
            "status": "exact infinite fixed-k limit + exact n<=6; numeric consistency",
        },
        {
            "model": "C_n(1) (critical SIS conduct)",
            "exact_small_n": (
                "n=2 lambda1=(7-sqrt(17))/4 matching Nasell 1996 N=2; n<=6 exact"
            ),
            "asymptotic_scaling": (
                "lambda1 ~ mu/sqrt(n), mu=1.111278... (ODE eigenvalue); "
                "1/lambda1 ~ 0.899865 sqrt(n); DL 2005 sqrt(N) diffusion scaling"
            ),
            "status": "exact n<=6; diffusion limit literature; mu numeric ODE shooting",
        },
        {
            "model": "C_n(3/2), C_n(2)",
            "exact_small_n": "n<=6 exact algebraic",
            "asymptotic_scaling": (
                "exponential class, -log(lambda1)/n -> g(c)=ln c-1+1/c; "
                "g(2)=0.193147..."
            ),
            "status": "exact small-n; asymptotic class prior-art/A4; prefactor numeric",
        },
        {
            "model": "B_n(m), m=1,2,3",
            "exact_small_n": "n<=6 exact algebraic",
            "asymptotic_scaling": (
                "E_1~n^m/(m m!) exact (A4); numeric QSD n^m lambda1 -> 2 (m=2), "
                "12 (m=3); m=1 slower (1/lambda1 ~ 0.87 n ln n at n=512)"
            ),
            "status": "exact small-n; asymptotic constants numeric/observed, not proved",
        },
        {
            "model": "Lane-C register worlds K3 L1/L2, C4 L1",
            "exact_small_n": (
                "exact all-orbit E_i and exact CW bracket on rho1; QSD lifetime "
                "interval certified; no exact QSD weights"
            ),
            "asymptotic_scaling": "none claimed for register worlds (finite small n only)",
            "status": "exact rational E_i + interval-certified rho1/lifetime; no n>=7 enumeration",
        },
    ]


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> Dict:
    ctmc_rows = run_ctmc_exact()
    ues_rows = run_ues_exact()
    boundary = ues_boundary_n1_and_pure_decay()
    special = special_propositions()
    register = register_world_study()
    asym = numeric_asymptotics()

    results = {
        "meta": {
            "program": "Spontaneous Organization Round 3 Program A7 (QSD exact bounds)",
            "schema": "round3_a7_qsd_exact_bounds_v1",
            "governing_vision": "DIRECTION.md",
            "exact_n_max": 6,
            "no_brute_force_n_ge_7": (
                "Exact symbolic work stops at n=6.  Larger-n values are numeric "
                "tridiagonal eigen-diagnostics (O(n)) and are labelled numeric; no "
                "state-space enumeration is performed."
            ),
            "measures": {
                "ctmc": "rate-weighted duration (independent exponential holding times at declared rates)",
                "ues": "uniform-enabled-event selection count (discrete steps)",
            },
            "exactness": (
                "All characteristic polynomials, minimal polynomials, QSD weight/moment "
                "expressions, expected times E_i and register-world E_i are exact "
                "integers/Fractions/algebraic numbers in Q(lambda). Root intervals are "
                "exact rationals certified by a Fraction Sturm chain; interval "
                "enclosures use exact rational interval arithmetic. Floats appear only "
                "as decimal renderings and in explicitly labelled numeric asymptotic "
                "diagnostics."
            ),
            "no_global_clock": (
                "No primitive global clock is assumed. Rate-weighted duration and event "
                "count are declared process measures."
            ),
        },
        "exact_ctmc_n_le_6": ctmc_rows,
        "exact_ues_n_2_to_6": ues_rows,
        "ues_boundary_no_qsd": boundary,
        "special_exact_propositions": special,
        "register_world_bounds": register,
        "numeric_asymptotic_diagnostics": asym,
        "comparison_table": comparison_table(),
        "summary_counts": {
            "ctmc_exact_instances": len(ctmc_rows),
            "ues_exact_instances": len(ues_rows),
            "ctmc_lifetime_brackets_certified": sum(
                1 for r in ctmc_rows if r["lifetime_bracket"]["qsd_lifetime_between_minmax_certified"]
            ),
            "ues_lifetime_brackets_certified": sum(
                1 for r in ues_rows if r["lifetime_bracket"]["qsd_lifetime_between_minmax_certified"]
            ),
            "register_worlds": len(register),
            "register_brackets_certified": sum(
                1 for r in register if r.get("qsd_lifetime_between_minmax_certified")
            ),
        },
    }
    return results


if __name__ == "__main__":
    data = main()
    out = HERE / "data" / "results.json"
    out.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    print("wrote", out)
    print("summary", data["summary_counts"])
