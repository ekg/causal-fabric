#!/usr/bin/env python3
"""Certified quasi-stationary eigenstructure for symmetric register worlds.

For one world this module produces, with exact ``Fraction`` certificates:

* ``rho_lo``, ``rho_hi``: rigorous enclosure of the Perron root ``rho`` of the
  transient active-class quotient matrix ``Q_A`` (Collatz-Wielandt);
* the parity/period structure: for ``L <= 2`` the exact identity
  ``D Q_A D = -Q_A`` implies eigenvalues come in ``+-`` pairs, ``-rho`` is an
  eigenvalue, and the two parity-restricted quasi-stationary limits
  ``nu_E``, ``nu_O`` are certified separately; the quasi-stationary
  distribution is the mixture ``d = m_O nu_O + m_E nu_E`` with exact class
  masses ``m_O = rho/(rho + s_O)``, ``m_E = s_O/(rho + s_O)``,
  ``s_O = nu_O^T Q 1``;
* certified ``L1`` error bounds ``eta_p`` (resp. ``eta``) for rational
  approximations of ``nu_p`` (resp. ``d``) via the Hilbert-metric contraction
  bound; and per-component bounds ``eps_i`` for ``d_i``;
* certified spectral-gap ratio ``gamma < 1``: every eigenvalue ``lambda`` of
  ``Q_A`` other than ``rho`` (and ``-rho`` in the bipartite case) satisfies
  ``|lambda| <= gamma * rho`` (Hopf/Birkhoff inequality applied to an exact
  positive power of ``Q_A`` or of a parity block).

All bounds are exact rationals; no floating point appears in any certificate.
"""
from __future__ import annotations

from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Tuple

import a3_symbolic as S
import a3_world as W
from a3_exact import exact_matrix_power_ratio

Sparse = List[Dict[int, Fraction]]


# ---------------------------------------------------------------------------
# Support-only power search
# ---------------------------------------------------------------------------


def support_positive_power(rows: Sparse, n: int, max_k: int = 60) -> Optional[int]:
    """Smallest k in 1..max_k such that every entry of the *support* of A^k is 1."""
    import numpy as np

    A = np.zeros((n, n), dtype=np.int64)
    for i, row in enumerate(rows):
        for j in row:
            A[i, j] = 1
    cur = A.copy()
    k = 0
    while k < max_k:
        k += 1
        if (cur > 0).all():
            return k
        cur = ((cur @ A) > 0).astype(np.int64)
    return None


# ---------------------------------------------------------------------------
# Certified block analysis
# ---------------------------------------------------------------------------


def rational_sqrt_bounds(fr: Fraction, digits: int = 50) -> Tuple[Fraction, Fraction]:
    """Exact rational bounds lo <= sqrt(fr) <= hi with width <= 2*10**-digits."""
    import math

    assert fr >= 0
    scale = 10**digits
    # sqrt(num/den) = sqrt(num*den)/den ; approximate sqrt(num*den*scale^2)
    num = fr.numerator * fr.denominator * scale * scale
    s = math.isqrt(num)
    den = fr.denominator * scale
    lo = Fraction(s, den)
    hi = Fraction(s + 1, den)
    assert lo * lo <= fr <= hi * hi
    return lo, hi


def _integral_vector(x: Sequence[Fraction]) -> Tuple[List[int], int]:
    import math

    D = 1
    for v in x:
        D = (D * v.denominator) // math.gcd(D, v.denominator)
    return [int(v * D) for v in x], D


def analyse_block(
    rows: Sparse,
    n: int,
    periodic: bool,
    mp_prec: int = 150,
    round_digits: int = 65,
    positive_power_max: int = 80,
    max_iter: int = 6000,
) -> Dict[str, object]:
    """Certify one irreducible block (either the whole ``Q_A`` or a parity block).

    For ``periodic=True`` the block is ``Q_A^2`` restricted to one parity class
    (primitive, Perron root ``rho^2``); otherwise the block is ``Q_A`` itself
    (aperiodic, Perron root ``rho``).
    """
    x_mp = S.mp_perron_vector(
        rows, n, prec=mp_prec, periodic=False, max_iter=max_iter, tol_digits=mp_prec - 50
    )
    x = S.rationalise_vector(x_mp, round_digits, prec=mp_prec + 20)
    assert all(v > 0 for v in x)
    assert sum(x) == 1
    m, M = S.cw_bounds(x, rows)
    k = support_positive_power(rows, n, positive_power_max)
    if k is None:
        raise RuntimeError("block did not become strictly positive within box")
    pow_info = exact_matrix_power_ratio(rows, n, k)
    if not pow_info["positive"]:
        raise AssertionError("support search said positive but exact power is not")
    R = pow_info["R"]
    assert R is not None
    tau = (R - 1) / (R + 1)
    # Hilbert CW bound with the exact positive power A^k
    mk, Mk = S.cw_bounds_from_int_power(
        x, pow_info["integer_matrix"], int(pow_info["denominator_power"])
    )
    E = (Mk / mk - 1) / (1 - tau)
    eta = 2 * E if E <= 1 else None
    if eta is None:
        raise AssertionError("Hilbert bound constant E > 1; increase precision")
    return {
        "n": n,
        "x": x,
        "theta_lo": m,          # Collatz-Wielandt on the block matrix itself
        "theta_hi": M,
        "positive_power": k,
        "n_primes": pow_info["n_primes"],
        "tau": tau,
        "hilbert_theta_lo": mk,
        "hilbert_theta_hi": Mk,
        "E": E,
        "eta": eta,
    }


def certify_world(
    world: W.World,
    mp_prec: int = 150,
    round_digits: int = 65,
    positive_power_max: int = 80,
    max_iter: int = 6000,
) -> Dict[str, object]:
    """Full certified upper-eigenstructure analysis of one world."""
    q = W.build_quotient(world)
    qA = q.a_orbits
    rowsA = W.rational_block(q, qA, qA)
    T = len(qA)
    parity = [world.rank(q.reps[o]) % 2 for o in qA]
    bipartite = W.bipartite_sign_matrix_checks(q, qA)
    out: Dict[str, object] = {
        "n": world.n,
        "kind": world.kind,
        "L": world.L,
        "orbit_count": len(q.reps),
        "active_orbits": T,
        "doomed_orbits": len(q.d_orbits),
        "reachable_states": q.world_reachable_state_count,
        "bipartite_rank_parity": bipartite,
    }
    if bipartite:
        E_orbits = [qA[k] for k in range(T) if parity[k] == 0]
        O_orbits = [qA[k] for k in range(T) if parity[k] == 1]
        qEO = W.rational_block(q, E_orbits, O_orbits)
        qOE = W.rational_block(q, O_orbits, E_orbits)
        A_E = S.sparse_compose(qEO, qOE)
        A_O = S.sparse_compose(qOE, qEO)
        cert_E = analyse_block(
            A_E, len(E_orbits), periodic=True, mp_prec=mp_prec,
            round_digits=round_digits, positive_power_max=positive_power_max,
            max_iter=max_iter,
        )
        cert_O = analyse_block(
            A_O, len(O_orbits), periodic=True, mp_prec=mp_prec,
            round_digits=round_digits, positive_power_max=positive_power_max,
            max_iter=max_iter,
        )
        # rho^2 enclosure from the two parity blocks
        a2 = max(cert_E["theta_lo"], cert_O["theta_lo"])
        b2 = min(cert_E["theta_hi"], cert_O["theta_hi"])
        assert a2 <= b2, "inconsistent rho^2 enclosures across parity blocks"
        rho_lo, _ = rational_sqrt_bounds(a2, digits=50)
        _, rho_hi = rational_sqrt_bounds(a2 * 0 + b2, digits=50)
        # class masses from s_O = nu_O^T Q_{O->E} 1 (only opposite-parity
        # active-class transitions: (d^T Q)_E = rho d_E^T)
        nu_E = cert_E["x"]
        nu_O = cert_O["x"]
        surv_row = {}
        for k in range(len(O_orbits)):
            surv_row[k] = sum(qOE[k].values(), Fraction(0))
        s_O_hat = sum(nu_O[k] * surv_row[k] for k in range(len(O_orbits)))
        eta_O = cert_O["eta"]
        eta_E = cert_E["eta"]
        s_lo = max(Fraction(0), s_O_hat - eta_O)
        s_hi = min(Fraction(1), s_O_hat + eta_O)
        mO_lo = rho_lo / (rho_lo + s_hi)
        mO_hi = rho_hi / (rho_hi + s_lo) if (rho_hi + s_lo) > 0 else Fraction(1)
        mO_hat = (mO_lo + mO_hi) / 2
        dmO = (mO_hi - mO_lo) / 2
        mE_hat = 1 - mO_hat
        dmE = dmO
        # build d_hat on Q_A order
        d_hat = [None] * T
        eps = [None] * T
        for k, o in enumerate(E_orbits):
            idx = qA.index(o)
            d_hat[idx] = mE_hat * nu_E[k]
            eps[idx] = dmE + mE_hat * eta_E
        for k, o in enumerate(O_orbits):
            idx = qA.index(o)
            d_hat[idx] = mO_hat * nu_O[k]
            eps[idx] = dmO + mO_hat * eta_O
        assert sum(d_hat) == 1
        assert all(v > 0 for v in d_hat)
        # independent Collatz-Wielandt enclosure from the assembled d_hat
        m_full, M_full = S.cw_bounds(d_hat, rowsA)
        # residual of the assembled vector: ||d_hat Q - rho_mid d_hat||_1
        rho_mid = (m_full + M_full) / 2
        y = S.sparse_apply_row(d_hat, rowsA)
        res_l1 = sum(abs(y[i] - rho_mid * d_hat[i]) for i in range(T))
        # spectral gap on Q_A: eigenvalues of Q_A^2 live in the two blocks;
        # for parity block p, (Q_A^2|_p)^{k_p} is positive with contraction tau_p
        gamma = max(
            1 - (1 - cert_E["tau"]) / (2 * cert_E["positive_power"]),
            1 - (1 - cert_O["tau"]) / (2 * cert_O["positive_power"]),
        )
        # rho from Q_A directly (covers the true Perron root)
        rho_lo = max(rho_lo, m_full)
        rho_hi = min(rho_hi, M_full)
        assert rho_lo <= rho_hi
        out.update(
            {
                "periodic": True,
                "E_size": len(E_orbits),
                "O_size": len(O_orbits),
                "parity_block_positive_power": [
                    cert_E["positive_power"], cert_O["positive_power"]
                ],
                "tau_parity_blocks": [cert_E["tau"], cert_O["tau"]],
                "eta_parity_limits": [eta_E, eta_O],
                "gamma": gamma,
                "rho_lo": rho_lo,
                "rho_hi": rho_hi,
                "mO": [mO_lo, mO_hat, mO_hi],
                "s_O_hat": s_O_hat,
                "d_hat": d_hat,
                "eps": eps,
                "max_eps": max(eps),
                "residual_l1": res_l1,
                "nu_E": nu_E,
                "nu_O": nu_O,
                "E_orbits": E_orbits,
                "O_orbits": O_orbits,
            }
        )
    else:
        cert = analyse_block(
            rowsA, T, periodic=False, mp_prec=mp_prec,
            round_digits=round_digits, positive_power_max=positive_power_max,
            max_iter=max_iter,
        )
        x = cert["x"]
        rho_lo = cert["theta_lo"]
        rho_hi = cert["theta_hi"]
        eta = cert["eta"]
        rho_mid = (rho_lo + rho_hi) / 2
        y = S.sparse_apply_row(x, rowsA)
        res_l1 = sum(abs(y[i] - rho_mid * x[i]) for i in range(T))
        out.update(
            {
                "periodic": False,
                "positive_power": cert["positive_power"],
                "tau": cert["tau"],
                "gamma": 1 - (1 - cert["tau"]) / cert["positive_power"],
                "rho_lo": rho_lo,
                "rho_hi": rho_hi,
                "d_hat": x,
                "eps": [eta] * T,
                "max_eps": eta,
                "eta": eta,
                "residual_l1": res_l1,
            }
        )
    out["rho_mid"] = (out["rho_lo"] + out["rho_hi"]) / 2
    return out
