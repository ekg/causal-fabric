#!/usr/bin/env python3
"""Exact birth-death formulas for symmetric pathway-renewal / decay scalings.

All quantities used as evidence are exact ``Fraction``/integer computations.
No random number generator and no floating-point value is load-bearing; floats
appear only as explicitly labelled decimal renderings and in the separately
labelled numerical QSD eigenvalue diagnostic in ``study.py``.

Model conventions
-----------------
A count-lumped symmetric model on ``K_n`` has absorbing state ``k=0`` and
transient active counts ``k=1..n``.  Death rate is always ``d_k = k``
(each active node decays independently at rate 1).  Birth/renewal rates:

* D_n            : ``b_k = 0`` (uniform active-node decay only)
* R_n(rho)       : ``b_k = rho*k`` for ``k<n``, ``b_n = 0`` (per-capita repair)
* C_n(c)         : ``b_k = c*k*(n-k)/n`` for ``k<n``, ``b_n=0``
                    (complete-graph pathway conduct, per-pair rate c/n;
                    matches the SIS/contact-process convention of Doering et
                    al. and Ball-Britton-Neal)
* B_n(m)         : ``b_k = k+m`` for ``k<n``, ``b_n=0`` (critical per-capita
                    renewal plus m supplied basal repair channels)

For a birth-death chain with top reflecting boundary, the exact mean
rate-weighted extinction time from state m is obtained from
``u_n = 1/d_n`` and ``u_k = 1/d_k + (b_k/d_k) u_{k+1}`` (k=n-1,...,1),
with ``T(m) = sum_{k=1}^m u_k``; ``T(1) = u_1``.  This is the standard
first-step recurrence (equivalent to Doering-Sargsyan-Sander 2005 eqs. 12-15
and Ball-Britton-Neal 2016 Theorem 1 for exponential lifetimes).
"""
from __future__ import annotations

from fractions import Fraction
from math import log
from typing import Callable, Dict, List, Tuple


def F(x) -> Fraction:
    if isinstance(x, Fraction):
        return x
    if isinstance(x, int):
        return Fraction(x)
    return Fraction(x)


def harmonic(n: int) -> Fraction:
    return sum((Fraction(1, k) for k in range(1, n + 1)), Fraction(0))


# harmonic_bounds removed: use harmonic(n) and the analytic bracket
# ln(n+1) < H_n <= 1 + ln(n) checked numerically in verify.py.


def bd_expected_exact(
    n: int,
    b: Callable[[int], Fraction],
    d: Callable[[int], Fraction],
    m: int = 1,
) -> Fraction:
    """Exact mean rate-weighted extinction time from state m in {1,...,n}."""
    u: List[Fraction] = [Fraction(0)] * (n + 1)
    u[n] = Fraction(1, 1) / F(d(n))
    for k in range(n - 1, 0, -1):
        bk = F(b(k))
        dk = F(d(k))
        u[k] = Fraction(1, 1) / dk + (bk / dk) * u[k + 1]
    return sum((u[k] for k in range(1, m + 1)), Fraction(0))


# ---------------------------------------------------------------------------
# Pure decay D_n
# ---------------------------------------------------------------------------

def pure_decay_expected_from_active(k: int) -> Fraction:
    """Independent rate-1 clocks: max of k Exp(1), expectation H_k."""
    return harmonic(k)


def pure_decay_cdf(n: int, t: float) -> float:
    """P(T <= t) for n independent Exp(1) lifetimes (numeric rendering)."""
    import math

    x = -math.expm1(-t)
    return x ** n


def pure_decay_survival_formula(n: int) -> str:
    return f"P(T>t) = 1 - (1 - exp(-t))^{n}; E[T] = H_{n} = {harmonic(n)}"


# ---------------------------------------------------------------------------
# Per-capita pathway renewal R_n(rho)
# ---------------------------------------------------------------------------

def renewal_expected_from_one(rho, n: int) -> Fraction:
    """E_1 = sum_{j=1}^n rho^{j-1}/j exactly."""
    r = F(rho)
    total = Fraction(0)
    power = Fraction(1)
    for j in range(1, n + 1):
        total += power / j
        power *= r
    return total


def renewal_expected_from_all(rho, n: int, m: int = None) -> Fraction:
    """Exact T(m); default m=n (all active). Recurrence u_k=1/k+rho*u_{k+1}."""
    r = F(rho)
    if m is None:
        m = n
    u = [Fraction(0)] * (n + 1)
    u[n] = Fraction(1, n)
    for k in range(n - 1, 0, -1):
        u[k] = Fraction(1, k) + r * u[k + 1]
    return sum((u[k] for k in range(1, m + 1)), Fraction(0))


def renewal_expected_from_one_direct(rho, n: int) -> Fraction:
    """Independent product-sum implementation used for verification."""
    r = F(rho)
    total = Fraction(0)
    for j in range(1, n + 1):
        prod = Fraction(1)
        for i in range(1, j):
            prod *= r
        total += prod / j
    return total


def renewal_event_steps_from_one(rho_int: int, n: int) -> int:
    """Exact expected number of uniform-enabled-event jumps from state 1.

    Integer rho>=1 means rho repair event channels per active node, so the
    embedded chain has p_up = rho/(rho+1) at k<n and p_down=1 at k=n.
    """
    if rho_int < 1:
        raise ValueError("event channel count rho_int must be >= 1")
    if rho_int == 1:
        return 2 * n - 1
    return (rho_int + 1) * (rho_int ** (n - 1) - 1) // (rho_int - 1) + rho_int ** (n - 1)


def renewal_event_steps_from_all(rho_int: int, n: int) -> int:
    """Exact expected UES jumps from all-active state n for integer rho>=1."""
    if rho_int < 1:
        raise ValueError("event channel count rho_int must be >= 1")
    # v_k = N_k - N_{k-1}; v_n = 1; v_k = (rho+1) + rho*v_{k+1}
    v = [0] * (n + 1)
    v[n] = 1
    for k in range(n - 1, 0, -1):
        v[k] = (rho_int + 1) + rho_int * v[k + 1]
    return sum(v[1 : n + 1])


# ---------------------------------------------------------------------------
# Complete-graph pathway conduct / contact / SIS family C_n(c)
# ---------------------------------------------------------------------------

def contact_expected_from_one(c, n: int) -> Fraction:
    """Exact E_1 for b_k=c*k*(n-k)/n, d_k=k; recurrence form."""
    cc = F(c)
    u = [Fraction(0)] * (n + 1)
    u[n] = Fraction(1, n)
    for k in range(n - 1, 0, -1):
        ratio = cc * Fraction(n - k, n)
        u[k] = Fraction(1, k) + ratio * u[k + 1]
    return u[1]


def contact_expected_from_one_sum(c, n: int) -> Fraction:
    """Independent product-sum formula for E_1."""
    cc = F(c)
    total = Fraction(0)
    for j in range(1, n + 1):
        prod = Fraction(1)
        for i in range(1, j):
            prod *= cc * Fraction(n - i, n)
        total += prod / j
    return total


def contact_expected_from_state(c, n: int, m: int) -> Fraction:
    cc = F(c)
    u = [Fraction(0)] * (n + 1)
    u[n] = Fraction(1, n)
    for k in range(n - 1, 0, -1):
        u[k] = Fraction(1, k) + cc * Fraction(n - k, n) * u[k + 1]
    return sum((u[k] for k in range(1, m + 1)), Fraction(0))


def contact_supercritical_rate(c: float) -> float:
    """g(c) = log c - 1 + 1/c > 0 for c>1 (Doering et al.; Ball et al.)."""
    if c <= 1:
        raise ValueError("supercritical rate only for c>1")
    return log(c) - 1.0 + 1.0 / c


# ---------------------------------------------------------------------------
# Critical renewal plus m supplied basal repair channels B_n(m)
# ---------------------------------------------------------------------------

def basal_expected_from_one(m: int, n: int) -> Fraction:
    """E_1 = sum_{j=1}^n (1/j) prod_{i=1}^{j-1} (i+m)/i."""
    total = Fraction(0)
    for j in range(1, n + 1):
        prod = Fraction(1)
        for i in range(1, j):
            prod *= Fraction(i + m, i)
        total += prod / j
    return total


def basal_expected_from_one_recurrence(m: int, n: int) -> Fraction:
    """Exact recurrence with b_k=k+m, d_k=k."""
    u = [Fraction(0)] * (n + 1)
    u[n] = Fraction(1, n)
    for k in range(n - 1, 0, -1):
        u[k] = Fraction(1, k) + Fraction(k + m, k) * u[k + 1]
    return u[1]


def basal_closed_form_small(m: int, n: int) -> Fraction:
    """Closed-form sums for m=1,2,3 (Faulhaber sums for term_j=C(j+m-1,m)/j)."""
    if m == 1:
        return Fraction(n)
    if m == 2:
        return Fraction(n * (n + 3), 4)
    if m == 3:
        return Fraction(n * (n * n + 6 * n + 11), 18)
    raise ValueError("closed form implemented only for m=1,2,3")


# ---------------------------------------------------------------------------
# Exact finite-state linear solve helper for independent verification
# ---------------------------------------------------------------------------

def solve_linear_fraction(A: List[List[Fraction]], b: List[Fraction]) -> List[Fraction]:
    """Exact Gauss-Jordan solve (small matrices; verification use)."""
    n = len(b)
    if n == 0:
        return []
    M = [[F(A[i][j]) for j in range(n)] + [F(b[i])] for i in range(n)]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if M[r][col] != 0:
                piv = r
                break
        if piv is None:
            raise ValueError("singular matrix")
        if piv != col:
            M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        M[col] = [v / pv for v in M[col]]
        for r in range(n):
            if r == col:
                continue
            fac = M[r][col]
            if fac != 0:
                M[r] = [M[r][j] - fac * M[col][j] for j in range(n + 1)]
    return [M[i][n] for i in range(n)]
