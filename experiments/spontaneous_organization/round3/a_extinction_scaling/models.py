#!/usr/bin/env python3
"""Exact models for Round 3 A6: damage/renewal rates, causal geometry, lifetime scaling.

Governing context: ``DIRECTION.md``; Round-3 orientation
``notes/spontaneous_organization/round3/orientation.md``.

All load-bearing quantities are exact ``Fraction``/integer arithmetic.  Floats
appear only as explicitly labelled decimal renderings or numeric diagnostics.

Declared models
---------------
1. Symmetric monomial renewal/failure count chain ``Mpow(n; alpha, beta, rho, delta)``
   on active count ``k = 1..n`` with absorbing state ``0``:

       b_k = rho * k**alpha     (1 <= k < n),   b_n = 0
       d_k = delta * k**beta    (1 <= k <= n)

   ``alpha, beta`` are non-negative integers in the executable tables; the
   analytic threshold classification in the note covers real alpha, beta >= 0.

2. Critical per-capita renewal plus ``m`` basal repair channels:

       b_k = lam * k + m        (1 <= k < n),   b_n = 0
       d_k = k                  (delta = 1 normalisation)

3. Contact/renewal process on a finite graph ``G=(V,E)`` with damage rate
   ``delta > 0`` per active site and renewal rate ``beta > 0`` per
   active-inactive edge (so an inactive site with ``j`` active neighbours
   activates at rate ``beta*j``).  Empty set is the absorbing extinction class.

   * complete graph ``K_n``: exact count-lumped birth-death chain
     ``b_k = beta*k*(n-k)``, ``d_k = delta*k``.
   * star ``S_N`` with ``N`` leaves: exact lumped chain on hub status
     ``o in {0,1}`` and infected-leaf count ``k in {0..N}``.
   * ring ``C_n``, path ``P_n``, grid ``2x3``: exact orbit-quotient chains under
     declared graph automorphisms; verified against full labelled-state solves.

Two declared process measures
-----------------------------
* ``time``: expected absorption time of the rate-weighted continuous-time chain
  with the declared rates (a declared process measure, not a global clock).
* ``events``: expected number of jumps in the embedded unit-rate uniform
  enabled-event selection (UES) chain (one death event per active site and one
  event per directed active-inactive edge).  For the graph models this is the
  jump chain at unit rates beta = delta = 1; for general rates beta != delta the
  UES event count is not used.

Exact formulas used (see note for derivations and prior-art locators)
---------------------------------------------------------------------
Birth-death expected time from state m for transient states 1..n and b_n=0:

    u_n = 1/d_n,   u_k = 1/d_k + (b_k/d_k) u_{k+1}   (k=n-1,...,1)
    T(m) = sum_{k=1}^m u_k

Equivalently T(1) = sum_{j=1}^n (1/d_j) prod_{i=1}^{j-1} (b_i/d_i)
(Doering-Sargsyan-Sander 2005 Eqs. (12)-(15); Ball-Britton-Neal 2016
Theorem 1 Eq. (2.7)).
"""
from __future__ import annotations

import math
from fractions import Fraction
from typing import Dict, Iterable, List, Sequence, Tuple

import sympy as sp
from sympy import QQ
from sympy.polys.matrices import DomainMatrix

F = Fraction


def as_fraction(x) -> Fraction:
    if isinstance(x, Fraction):
        return x
    if isinstance(x, int):
        return Fraction(x)
    return Fraction(x)


# ---------------------------------------------------------------------------
# Exact linear algebra helpers (sympy QQ DomainMatrix)
# ---------------------------------------------------------------------------

def qq(x: Fraction) -> QQ:
    return QQ(as_fraction(x).numerator, as_fraction(x).denominator)


def solve_qq(rows: List[List[Fraction]], rhs_columns: List[List[Fraction]]) -> List[List[Fraction]]:
    """Solve A x = b for several right-hand-side columns with exact rationals.

    ``rows`` is m x m, each entry in ``rhs_columns`` has length m.  Returns one
    solution list (length m) per RHS column, all exact Fractions.
    """
    m = len(rows)
    if m == 0:
        return [[] for _ in rhs_columns]
    A = DomainMatrix(
        [[qq(rows[i][j]) for j in range(m)] for i in range(m)],
        (m, m),
        QQ,
    )
    b = DomainMatrix(
        [[qq(rhs_columns[c][i]) for c in range(len(rhs_columns))] for i in range(m)],
        (m, len(rhs_columns)),
        QQ,
    )
    sol = A.lu_solve(b)
    out: List[List[Fraction]] = []
    for c in range(len(rhs_columns)):
        col: List[Fraction] = []
        for i in range(m):
            el = sol[i, c].element
            col.append(Fraction(int(el.numerator), int(el.denominator)))
        out.append(col)
    return out


def solve_linear_fraction(A: List[List[Fraction]], b: List[Fraction]) -> List[Fraction]:
    """Independent exact Gauss-Jordan solve (small verification matrices)."""
    m = len(b)
    if m == 0:
        return []
    M = [[as_fraction(A[i][j]) for j in range(m)] + [as_fraction(b[i])] for i in range(m)]
    for col in range(m):
        piv = None
        for r in range(col, m):
            if M[r][col] != 0:
                piv = r
                break
        if piv is None:
            raise ValueError("singular matrix")
        if piv != col:
            M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        M[col] = [v / pv for v in M[col]]
        for r in range(m):
            if r == col:
                continue
            fac = M[r][col]
            if fac != 0:
                M[r] = [M[r][j] - fac * M[col][j] for j in range(m + 1)]
    return [M[i][m] for i in range(m)]


# ---------------------------------------------------------------------------
# Birth-death exact formulas (time and UES event count)
# ---------------------------------------------------------------------------

def bd_expected_time(n: int, b, d, m: int = 1) -> Fraction:
    """Exact rate-weighted expected extinction time from active state m."""
    u = [F(0)] * (n + 1)
    u[n] = F(1) / as_fraction(d(n))
    for k in range(n - 1, 0, -1):
        bk = as_fraction(b(k))
        dk = as_fraction(d(k))
        u[k] = F(1) / dk + (bk / dk) * u[k + 1]
    return sum((u[k] for k in range(1, m + 1)), F(0))


def bd_expected_time_product_sum(n: int, b, d, m: int = 1) -> Fraction:
    """Independent product-sum implementation of the same exact mean.

    u_k = sum_{j=k}^n (1/d_j) prod_{i=k}^{j-1} (b_i/d_i);  T(m) = sum_{k=1}^m u_k.
    In particular T(1) = sum_{j=1}^n (1/d_j) prod_{i=1}^{j-1} (b_i/d_i).
    """
    u = [F(0)] * (n + 1)
    for k in range(1, n + 1):
        total = F(0)
        prod = F(1)
        for j in range(k, n + 1):
            total += F(1) / as_fraction(d(j)) * prod
            if j < n:
                prod *= as_fraction(b(j)) / as_fraction(d(j))
        u[k] = total
    return sum((u[k] for k in range(1, m + 1)), F(0))


def _prod_range(b, d, lo: int, hi: int) -> Fraction:
    prod = F(1)
    for i in range(lo, hi):
        prod *= as_fraction(b(i)) / as_fraction(d(i))
    return prod


def bd_expected_events(n: int, b, d, m: int = 1) -> Fraction:
    """Expected number of UES jumps from state m in the BD embedded chain.

    At state k the total event rate is R_k = b_k + d_k.  Writing e_k for the
    expected jumps to absorption and v_k = e_k - e_{k-1}:

        v_n = 1,   v_k = (R_k + b_k v_{k+1}) / d_k   (k=n-1,...,1)
        e_m = sum_{k=1}^m v_k

    (with v_n = 1 because d_n = R_n when b_n = 0).
    This is the expected event count when the rates are unit channel counts.
    """
    v = [F(0)] * (n + 1)
    v[n] = F(1)
    for k in range(n - 1, 0, -1):
        bk = as_fraction(b(k))
        dk = as_fraction(d(k))
        Rk = bk + dk
        v[k] = (Rk + bk * v[k + 1]) / dk
    return sum((v[k] for k in range(1, m + 1)), F(0))


# ---------------------------------------------------------------------------
# 1. Monomial symmetric renewal/failure chain
# ---------------------------------------------------------------------------

def monomial_rates(k: int, alpha: int, beta: int, rho, delta, n: int):
    b = F(0) if k >= n else as_fraction(rho) * F(k ** alpha)
    d = as_fraction(delta) * F(k ** beta)
    return b, d


def monomial_expected(
    n: int,
    alpha: int,
    beta: int,
    rho,
    delta=1,
    m: int = 1,
) -> Fraction:
    def b(k):
        return F(0) if k >= n else as_fraction(rho) * F(k ** alpha)

    def d(k):
        return as_fraction(delta) * F(k ** beta)

    return bd_expected_time(n, b, d, m)


def monomial_product_sum(
    n: int,
    alpha: int,
    beta: int,
    rho,
    delta=1,
    m: int = 1,
) -> Fraction:
    """Explicit formula E_m = sum_{k=1}^m sum_{j=k}^n j^{-beta}/delta prod ..."""
    lam = as_fraction(rho) / as_fraction(delta)
    total = F(0)
    for k in range(1, m + 1):
        prod = F(1)
        for j in range(k, n + 1):
            total += F(1) / (as_fraction(delta) * F(j ** beta)) * prod
            if j < n:
                prod *= lam * F(j ** (alpha - beta)) if alpha >= beta else lam / F(j ** (beta - alpha))
    return total


def monomial_e1_closed(
    n: int, alpha: int, beta: int, rho, delta=1
) -> Fraction:
    """E_1 = sum_{j=1}^n (1/(delta j^beta)) prod_{i<j}(lambda i^{alpha-beta}).

    This is the exact finite-n formula.  For gamma = alpha - beta = 0 and
    0 < lambda = rho/delta < 1 its n -> infinity limit is
    ``(1/(delta*lambda)) * Li_alpha(lambda)``, not
    ``(1/delta) * Li_alpha(lambda)``; see ``monomial_subcritical_limit``.
    """
    lam = as_fraction(rho) / as_fraction(delta)
    total = F(0)
    prod = F(1)
    for j in range(1, n + 1):
        total += prod / (as_fraction(delta) * F(j ** beta))
        if j < n:
            if alpha >= beta:
                prod *= lam * F(j ** (alpha - beta))
            else:
                prod *= lam / F(j ** (beta - alpha))
    return total


def monomial_subcritical_limit(alpha, rho, delta=1):
    """Symbolic n -> infinity limit for gamma=0 and 0 < lambda < 1.

    With lambda = rho/delta and alpha = beta >= 0, the finite-n mean is

        E_1(n) = (1/delta) * sum_{j=1}^n lambda**(j-1) / j**alpha,

    so for 0 < lambda < 1

        lim_{n->infinity} E_1(n)
            = (1/(delta*lambda)) * Li_alpha(lambda)
            = (1/delta) * sum_{j>=1} lambda**(j-1) / j**alpha.

    The factor 1/lambda is required because
    ``Li_alpha(lambda) = sum_{j>=1} lambda**j / j**alpha``.
    Returns a sympy expression; for alpha = beta = 0 it evaluates to the
    rational ``1/(delta*(1-lambda))`` (2 at delta=1, lambda=1/2).
    """
    lam = as_fraction(rho) / as_fraction(delta)
    if not (F(0) < lam < F(1)):
        raise ValueError("subcritical limit requires 0 < lambda < 1")
    lam_s = sp.Rational(lam.numerator, lam.denominator)
    delta_f = as_fraction(delta)
    delta_s = sp.Rational(delta_f.numerator, delta_f.denominator)
    return sp.polylog(alpha, lam_s) / (delta_s * lam_s)


def monomial_zero_exponent_limit(rho, delta=1) -> Fraction:
    """Exact rational subcritical limit for alpha = beta = 0, 0 < lambda < 1.

    E_1(n) = (1/delta) * sum_{j=1}^n lambda**(j-1) -> 1/(delta*(1-lambda)).
    """
    lam = as_fraction(rho) / as_fraction(delta)
    if not (F(0) < lam < F(1)):
        raise ValueError("subcritical limit requires 0 < lambda < 1")
    return F(1) / (as_fraction(delta) * (F(1) - lam))


def monomial_class(alpha, beta, lam) -> str:
    """Class label for the exact finite-n asymptotic class (real alpha,beta)."""
    gamma = alpha - beta
    if gamma < 0:
        return "bounded_all_lambda"
    if gamma > 0:
        return "superexponential_all_lambda"
    if lam < 1:
        return "bounded_subcritical"
    if lam > 1:
        return "exponential_supercritical"
    if alpha < 1:
        return "polynomial_critical"
    if alpha == 1:
        return "logarithmic_critical"
    return "bounded_critical"


# ---------------------------------------------------------------------------
# 2. Critical renewal plus m basal repair channels
# ---------------------------------------------------------------------------

def basal_rates(k: int, lam, m_basal: int, n: int):
    b = F(0) if k >= n else as_fraction(lam) * F(k) + F(m_basal)
    d = F(k)
    return b, d


def basal_expected(n: int, lam, m_basal: int, state: int = 1) -> Fraction:
    def b(k):
        return F(0) if k >= n else as_fraction(lam) * F(k) + F(m_basal)

    def d(k):
        return F(k)

    return bd_expected_time(n, b, d, state)


def basal_expected_product(n: int, lam, m_basal: int) -> Fraction:
    lm = as_fraction(lam)
    total = F(0)
    prod = F(1)
    for j in range(1, n + 1):
        total += prod / F(j)
        if j < n:
            prod *= (lm * F(j) + F(m_basal)) / F(j)
    return total


def basal_critical_closed(n: int, m_basal: int) -> Fraction:
    """Closed forms at lam=1 for m=1,2,3 (matches Round-2 A4 B_n(m))."""
    if m_basal == 1:
        return F(n)
    if m_basal == 2:
        return F(n * (n + 3), 4)
    if m_basal == 3:
        return F(n * (n * n + 6 * n + 11), 18)
    raise ValueError("closed forms implemented only for m_basal in {1,2,3}")


# ---------------------------------------------------------------------------
# 3a. Complete-graph contact/renewal exact count chain
# ---------------------------------------------------------------------------

def complete_rates(k: int, n: int, beta, delta):
    b = F(0) if k >= n else as_fraction(beta) * F(k) * F(n - k)
    d = as_fraction(delta) * F(k)
    return b, d


def complete_expected(n: int, beta, delta=1, state: int = 1) -> Fraction:
    def b(k):
        return F(0) if k >= n else as_fraction(beta) * F(k) * F(n - k)

    def d(k):
        return as_fraction(delta) * F(k)

    return bd_expected_time(n, b, d, state)


def complete_expected_events(n: int, state: int = 1) -> Fraction:
    """UES event count at unit rates beta=delta=1."""
    def b(k):
        return F(0) if k >= n else F(k) * F(n - k)

    def d(k):
        return F(k)

    return bd_expected_events(n, b, d, state)


# ---------------------------------------------------------------------------
# 3b. Star graph S_N (N leaves, total N+1 nodes) exact lumped chain
# ---------------------------------------------------------------------------

class StarChain:
    """Exact lumped contact/renewal chain on a star with N leaves.

    State ``(o, k)``: ``o=1`` hub infected / ``0`` healthy; ``k`` infected
    leaves in ``0..N``.  ``(0,0)`` is absorbing.
    """

    def __init__(self, N: int):
        if N < 1:
            raise ValueError("star needs at least one leaf")
        self.N = N
        self.transient: List[Tuple[int, int]] = []
        for o in (0, 1):
            for k in range(0, N + 1):
                if (o, k) != (0, 0):
                    self.transient.append((o, k))
        self.index = {s: i for i, s in enumerate(self.transient)}

    def rates(self, state: Tuple[int, int], beta, delta) -> Dict[Tuple[int, int], Fraction]:
        o, k = state
        N = self.N
        b = as_fraction(beta)
        d = as_fraction(delta)
        r: Dict[Tuple[int, int], Fraction] = {}
        if o == 1:
            if k > 0:
                r[(1, k - 1)] = r.get((1, k - 1), F(0)) + d * F(k)
            if k < N:
                r[(1, k + 1)] = r.get((1, k + 1), F(0)) + b * F(N - k)
            r[(0, k)] = r.get((0, k), F(0)) + d
        else:  # o == 0, k >= 1
            if k > 0:
                r[(0, k - 1)] = r.get((0, k - 1), F(0)) + d * F(k)
            r[(1, k)] = r.get((1, k), F(0)) + b * F(k)
        return {s: v for s, v in r.items() if v != 0}

    def build_system(self, beta, delta):
        m = len(self.transient)
        rows = [[F(0) for _ in range(m)] for _ in range(m)]
        totals = [F(0) for _ in range(m)]
        for idx, s in enumerate(self.transient):
            rr = self.rates(s, beta, delta)
            R = sum(rr.values(), F(0))
            totals[idx] = R
            rows[idx][idx] = R
            for t, val in rr.items():
                if t == (0, 0):
                    continue
                j = self.index[t]
                rows[idx][j] -= val
        return rows, totals

    def solve(self, beta, delta=1, want_events: bool = False):
        rows, totals = self.build_system(beta, delta)
        m = len(self.transient)
        rhs = [[F(1) for _ in range(m)]]
        if want_events:
            rhs.append(totals)
        sols = solve_qq(rows, rhs)
        E_time = {self.transient[i]: sols[0][i] for i in range(m)}
        E_time[(0, 0)] = F(0)
        out = {"time": E_time}
        if want_events:
            out["events"] = {self.transient[i]: sols[1][i] for i in range(m)}
            out["events"][(0, 0)] = F(0)
        return out

    def uniform_single_seed(self, table: Dict[Tuple[int, int], Fraction]) -> Fraction:
        N = self.N
        # one hub seed (1,0), N leaf seeds (0,1), uniform over N+1 nodes
        return (table[(1, 0)] + F(N) * table[(0, 1)]) / F(N + 1)

    def all_infected(self, table) -> Fraction:
        return table[(1, self.N)]


def star_hit_probability(N: int, K: int, beta, delta) -> Fraction:
    """Exact probability from hub seed (1,0) of reaching K leaves before hub recovery.

    Star ``S_N`` with ``N`` leaves.  While the hub is active the leaf count is a
    birth-death chain with birth rate ``beta*(N-k)``, leaf-death rate
    ``delta*k``, and hub-recovery (failure) rate ``delta``.  Let
    ``q_k = P(reach K active leaves before first hub recovery | hub active, k
    leaves)``.  First-step equations, with ``lambda = beta/delta``, are

        (lambda*N + 1) q_0 = lambda*N q_1,
        (lambda*(N-k) + k + 1) q_k
            = lambda*(N-k) q_{k+1} + k q_{k-1}   (1 <= k < K),
        q_K = 1.

    Writing ``a_k = q_k / q_0`` gives ``a_0 = 1``,
    ``a_1 = (lambda*N+1)/(lambda*N)`` and the same tridiagonal recurrence for
    ``a_k``; therefore ``q_0 = 1 / a_K``, computed exactly below.  The
    probability depends on ``beta, delta`` only through ``lambda = beta/delta``.
    """
    N = int(N)
    K = int(K)
    if N < 1:
        raise ValueError("star needs at least one leaf")
    if not (1 <= K <= N):
        raise ValueError("K must satisfy 1 <= K <= N")
    lam = as_fraction(beta) / as_fraction(delta)
    if lam <= 0:
        raise ValueError("rates must be positive")
    a_prev = F(1)
    a_cur = (lam * F(N) + 1) / (lam * F(N))
    if K == 1:
        return F(1) / a_cur
    for k in range(1, K):
        a_next = (
            (lam * F(N - k) + F(k) + 1) * a_cur - F(k) * a_prev
        ) / (lam * F(N - k))
        a_prev, a_cur = a_cur, a_next
    return F(1) / a_cur


def star_suppressed_death_product(N: int, K: int, beta, delta) -> Fraction:
    """Pure-birth hitting probability obtained by suppressing leaf deaths.

    In the modified chain with leaf deaths removed, the only events while the
    hub is active are birth at rate ``beta*(N-k)`` and hub recovery at rate
    ``delta``.  Starting from (1,0), the exact probability of reaching ``K``
    leaves before hub recovery is

        U_N(K) = prod_{k=0}^{K-1} beta*(N-k) / (beta*(N-k) + delta)
               = prod_{k=0}^{K-1} lambda*(N-k) / (lambda*(N-k) + 1).

    Suppressing leaf deaths removes downward moves and therefore only makes
    reaching ``K`` easier, so by monotone coupling of the active leaf sets
    ``star_hit_probability(N,K,beta,delta) <= U_N(K)``.  This is an exact
    **upper** bound, not a lower bound (equality at K=1; it is strictly larger
    in the K>=2 computed examples).
    """
    N = int(N)
    K = int(K)
    if N < 1:
        raise ValueError("star needs at least one leaf")
    if not (1 <= K <= N):
        raise ValueError("K must satisfy 1 <= K <= N")
    lam = as_fraction(beta) / as_fraction(delta)
    if lam <= 0:
        raise ValueError("rates must be positive")
    prod = F(1)
    for k in range(K):
        val = lam * F(N - k)
        prod *= val / (val + 1)
    return prod


def star_first_event_extinction(N: int, beta, delta) -> Dict[str, Fraction]:
    """Exact first-event extinction probabilities from a hub seed vs a leaf seed.

    On ``S_N`` with ``N`` leaves, rates ``beta`` per active-inactive edge and
    ``delta`` per active site, ``lambda = beta/delta``.  From the hub seed
    ``(1,0)`` the first event is hub recovery (to the absorbing ``(0,0)``) with
    probability ``delta/(delta + beta*N) = 1/(1 + lambda*N)``.  From a leaf
    seed ``(0,1)`` the first event is leaf recovery (to ``(0,0)``) with
    probability ``delta/(delta + beta) = 1/(1 + lambda)``.  At unit rates
    ``beta=delta=1`` these are ``1/(N+1)`` and ``1/2``, respectively.
    """
    N = int(N)
    if N < 1:
        raise ValueError("star needs at least one leaf")
    b = as_fraction(beta)
    d = as_fraction(delta)
    if b <= 0 or d <= 0:
        raise ValueError("rates must be positive")
    lam = b / d
    return {
        "hub_seed": F(1) / (F(1) + lam * F(N)),
        "leaf_seed": F(1) / (F(1) + lam),
    }


def star_conditional_leaf_infection_probability(beta, delta, t):
    """Leaf infection probability at time ``t`` given the hub survives [0,t].

    Conditional on the hub remaining active throughout ``[0,t]``, each leaf is
    an independent two-state chain with 0->1 rate ``beta`` and 1->0 rate
    ``delta``.  Starting from all healthy,

        p_t = beta/(beta+delta) * (1 - exp(-(beta+delta)*t)).

    Returns a sympy expression; for rational rates and a symbolic ``t`` this
    can be simplified exactly (e.g. ``beta=delta=1``, ``t=log(3)`` gives
    ``4/9``).
    """
    b = as_fraction(beta)
    d = as_fraction(delta)
    if b <= 0 or d <= 0:
        raise ValueError("rates must be positive")
    b_s = sp.Rational(b.numerator, b.denominator)
    d_s = sp.Rational(d.numerator, d.denominator)
    return b_s / (b_s + d_s) * (1 - sp.exp(-(b_s + d_s) * t))


def binomial_tail_probability(N: int, K: int, p) -> Fraction:
    """Exact ``P(Bin(N, p) >= K)`` for rational ``p``."""
    N = int(N)
    K = int(K)
    p = as_fraction(p)
    if N < 0:
        raise ValueError("N must be nonnegative")
    if not (F(0) <= p <= F(1)):
        raise ValueError("p must lie in [0,1]")
    if K <= 0:
        return F(1)
    if K > N:
        return F(0)
    return sum(
        F(math.comb(N, k)) * p**k * (F(1) - p) ** (N - k)
        for k in range(K, N + 1)
    )


# ---------------------------------------------------------------------------
# 3c. Generic graph orbit-quotient chain (ring, path, grid, small micro checks)
# ---------------------------------------------------------------------------

def graph_edges_path(n: int) -> List[Tuple[int, int]]:
    return [(i, i + 1) for i in range(n - 1)]


def graph_edges_ring(n: int) -> List[Tuple[int, int]]:
    return [(i, (i + 1) % n) for i in range(n)]


def graph_edges_grid_2x3() -> List[Tuple[int, int]]:
    # nodes index r*3+c, r in {0,1}, c in {0,1,2}
    edges = []
    for r in range(2):
        for c in range(2):
            edges.append((r * 3 + c, r * 3 + c + 1))
    for c in range(3):
        edges.append((c, 3 + c))
    return edges


def graph_gens_path(n: int) -> List[Tuple[int, ...]]:
    return [tuple(n - 1 - i for i in range(n))]


def graph_gens_ring(n: int) -> List[Tuple[int, ...]]:
    rot = tuple((i + 1) % n for i in range(n))
    refl = tuple((n - 1 - i) % n for i in range(n))
    return [rot, refl]


def graph_gens_grid_2x3() -> List[Tuple[int, ...]]:
    swap_rows = tuple((1 - r) * 3 + c for r in range(2) for c in range(3))
    rev_cols = tuple(r * 3 + (2 - c) for r in range(2) for c in range(3))
    return [swap_rows, rev_cols]


def graph_degrees(n: int, edges: Sequence[Tuple[int, int]]) -> List[int]:
    deg = [0] * n
    for u, v in edges:
        deg[u] += 1
        deg[v] += 1
    return deg


def graph_avg_degree(n: int, edges: Sequence[Tuple[int, int]]) -> Fraction:
    """Average degree 2|E|/n of an undirected graph."""
    return F(2 * len(edges), n)


def graph_degree_distribution(n: int, edges: Sequence[Tuple[int, int]]) -> Dict[int, int]:
    dist: Dict[int, int] = {}
    for d in graph_degrees(n, edges):
        dist[d] = dist.get(d, 0) + 1
    return dist


def graph_diameter(n: int, edges: Sequence[Tuple[int, int]]) -> int:
    """Unweighted diameter of a connected undirected graph."""
    if n <= 0:
        raise ValueError("graph needs at least one vertex")
    if n == 1:
        return 0
    adj: List[List[int]] = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    diam = 0
    for s in range(n):
        dist = [-1] * n
        dist[s] = 0
        queue = [s]
        for u in queue:
            for w in adj[u]:
                if dist[w] < 0:
                    dist[w] = dist[u] + 1
                    queue.append(w)
        if any(d < 0 for d in dist):
            raise ValueError("graph is disconnected")
        diam = max(diam, max(dist))
    return diam


def orbit_map(n: int, gens: Sequence[Tuple[int, ...]]):
    """Return (oid, repmask, orbit_members) for bitmask states 0..2^n-1."""
    size = 1 << n
    parent = list(range(size))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    def apply(mask, perm):
        out = 0
        for i, p in enumerate(perm):
            if (mask >> p) & 1:
                out |= 1 << i
        return out

    for mask in range(size):
        for perm in gens:
            union(mask, apply(mask, perm))

    groups: Dict[int, List[int]] = {}
    for mask in range(size):
        groups.setdefault(find(mask), []).append(mask)
    oid: Dict[int, int] = {}
    repmask: Dict[int, int] = {}
    members: Dict[int, List[int]] = {}
    for j, (_, ms) in enumerate(sorted(groups.items(), key=lambda kv: min(kv[1]))):
        repmask[j] = min(ms)
        members[j] = sorted(ms)
        for m in ms:
            oid[m] = j
    return oid, repmask, members


class GraphChain:
    """Exact orbit-quotient contact/renewal chain for a small graph."""

    def __init__(self, n: int, edges: Sequence[Tuple[int, int]], gens):
        self.n = n
        self.edges = list(edges)
        self.m_edges = len(self.edges)
        self.gens = list(gens)
        self.adj: List[List[int]] = [[] for _ in range(n)]
        for u, v in self.edges:
            self.adj[u].append(v)
            self.adj[v].append(u)
        self.oid, self.repmask, self.members = orbit_map(n, self.gens)
        self.zero = self.oid[0]
        self.transient = sorted(k for k in self.repmask if k != self.zero)
        self.index = {k: i for i, k in enumerate(self.transient)}

    def _micro_rates(self, mask: int, beta, delta):
        b = as_fraction(beta)
        d = as_fraction(delta)
        rates: Dict[int, Fraction] = {}
        for v in range(self.n):
            if (mask >> v) & 1:
                tgt = mask ^ (1 << v)
                rates[tgt] = rates.get(tgt, F(0)) + d
            else:
                cnt = sum(1 for u in self.adj[v] if (mask >> u) & 1)
                if cnt:
                    tgt = mask | (1 << v)
                    rates[tgt] = rates.get(tgt, F(0)) + b * F(cnt)
        return rates

    def lumped_rates(self, orbit: int, beta, delta) -> Dict[int, Fraction]:
        mask = self.repmask[orbit]
        micro = self._micro_rates(mask, beta, delta)
        out: Dict[int, Fraction] = {}
        for tgt_mask, val in micro.items():
            tgt = self.oid[tgt_mask]
            out[tgt] = out.get(tgt, F(0)) + val
        return out

    def build_system(self, beta, delta):
        m = len(self.transient)
        rows = [[F(0) for _ in range(m)] for _ in range(m)]
        totals = [F(0) for _ in range(m)]
        for orbit in self.transient:
            i = self.index[orbit]
            rr = self.lumped_rates(orbit, beta, delta)
            R = sum(rr.values(), F(0))
            totals[i] = R
            rows[i][i] = R
            for tgt, val in rr.items():
                if tgt == self.zero:
                    continue
                j = self.index[tgt]
                rows[i][j] -= val
        return rows, totals

    def solve(self, beta, delta=1, want_events: bool = False):
        rows, totals = self.build_system(beta, delta)
        m = len(self.transient)
        rhs = [[F(1) for _ in range(m)]]
        if want_events:
            rhs.append(totals)
        sols = solve_qq(rows, rhs)
        E_time = {self.transient[i]: sols[0][i] for i in range(m)}
        E_time[self.zero] = F(0)
        out = {"time": E_time}
        if want_events:
            out["events"] = {self.transient[i]: sols[1][i] for i in range(m)}
            out["events"][self.zero] = F(0)
        return out

    def uniform_single_seed(self, table: Dict[int, Fraction]) -> Fraction:
        total = sum((table[self.oid[1 << v]] for v in range(self.n)), F(0))
        return total / F(self.n)

    def all_infected(self, table: Dict[int, Fraction]) -> Fraction:
        return table[self.oid[(1 << self.n) - 1]]

    def state_table_expectation(self, mask: int, table: Dict[int, Fraction]) -> Fraction:
        return table[self.oid[mask]]

    def verify_quotient_invariance(self, beta, delta) -> bool:
        """Check every micro state in each orbit has the same lumped rates."""
        for orbit, ms in self.members.items():
            if orbit == self.zero:
                continue
            ref = None
            for mask in ms:
                micro = self._micro_rates(mask, beta, delta)
                agg: Dict[int, Fraction] = {}
                for tgt_mask, val in micro.items():
                    tgt = self.oid[tgt_mask]
                    agg[tgt] = agg.get(tgt, F(0)) + val
                if ref is None:
                    ref = agg
                elif agg != ref:
                    return False
        return True


# ---------------------------------------------------------------------------
# Full labelled-state micro solve (independent verification for small n)
# ---------------------------------------------------------------------------

def micro_graph_expected(n: int, edges: Sequence[Tuple[int, int]], beta, delta=1, want_events=False):
    """Full 2^n labelled-state solve (no symmetry quotient)."""
    adj: List[List[int]] = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    states = list(range(1, 1 << n))  # mask 0 absorbing
    index = {mask: i for i, mask in enumerate(states)}
    m = len(states)
    rows = [[F(0) for _ in range(m)] for _ in range(m)]
    totals = [F(0) for _ in range(m)]
    b = as_fraction(beta)
    d = as_fraction(delta)
    for i, mask in enumerate(states):
        rates: Dict[int, Fraction] = {}
        for v in range(n):
            if (mask >> v) & 1:
                tgt = mask ^ (1 << v)
                rates[tgt] = rates.get(tgt, F(0)) + d
            else:
                cnt = sum(1 for u in adj[v] if (mask >> u) & 1)
                if cnt:
                    tgt = mask | (1 << v)
                    rates[tgt] = rates.get(tgt, F(0)) + b * F(cnt)
        R = sum(rates.values(), F(0))
        totals[i] = R
        rows[i][i] = R
        for tgt, val in rates.items():
            if tgt == 0:
                continue
            j = index[tgt]
            rows[i][j] -= val
    rhs = [[F(1) for _ in range(m)]]
    if want_events:
        rhs.append(totals)
    sols = solve_qq(rows, rhs)
    time = {states[i]: sols[0][i] for i in range(m)}
    time[0] = F(0)
    out = {"time": time}
    if want_events:
        ev = {states[i]: sols[1][i] for i in range(m)}
        ev[0] = F(0)
        out["events"] = ev
    return out


# ---------------------------------------------------------------------------
# Small exact helpers for the note / verification
# ---------------------------------------------------------------------------

def harmonic(n: int) -> Fraction:
    return sum((F(1, k) for k in range(1, n + 1)), F(0))


def matcher_budget(beta, m_edges: int, n: int) -> Fraction:
    """Average per-node potential renewal capacity B = 2*beta*m_edges/n."""
    return F(2) * as_fraction(beta) * F(m_edges) / F(n)


def matched_beta(B, m_edges: int, n: int) -> Fraction:
    """Per-edge rate beta realising matched average capacity B."""
    return as_fraction(B) * F(n) / (F(2) * F(m_edges))


def path_finite_n_critical_budget(lam_c, n: int) -> Fraction:
    """Matched budget b at which a finite path P_n has per-edge rate lam_c.

    On ``P_n`` (``n`` vertices, ``n-1`` edges) the matched-budget rate is
    ``beta_n(b) = b*n/(2*(n-1))``.  Solving ``beta_n(b) = lam_c`` gives
    ``b = 2*lam_c*(n-1)/n``, strictly below the n -> infinity threshold
    ``2*lam_c`` for every finite ``n >= 2``.
    """
    if n < 2:
        raise ValueError("path needs at least two vertices")
    return F(2) * as_fraction(lam_c) * F(n - 1, n)


def fraction_to_json(x: Fraction) -> Dict[str, int]:
    x = as_fraction(x)
    return {"numerator": x.numerator, "denominator": x.denominator}


def fraction_from_json(obj: Dict[str, int]) -> Fraction:
    return Fraction(int(obj["numerator"]), int(obj["denominator"]))
