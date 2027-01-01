"""Round 3 F6 core: infinite/growing persistence, finite recurrence, repair.

All exact quantities are ``fractions.Fraction``.  No external numerical
libraries are required.  The primitive temporal object is an event-indexed
Markov chain: no global clock is assumed.  When continuous-time quantities are
reported, they are the expectations of the event-driven holding-time measure
``S_n = sum_{j<n} E_j`` with ``E_j ~ Exp(q(X_j))`` conditional on the jump
chain; event-index quantities are primary.

Models implemented
------------------
1. ``FiniteTwoState``: finite irreducible 0 <-> 1 chain (0 = empty/no
   organization, 1 = active organization).  It is positive recurrent with
   positive stationary active mass, yet the first hitting time of ``0`` is
   finite almost surely.  This separates finite recurrence/positive recurrence
   from survival.
2. ``reflecting_cap_stationary`` / ``reflecting_cap_return_time``: finite
   reflected symmetric nearest-neighbour walk on {0,...,M}.  Every cap-M chain
   is positive recurrent with an explicit stationary law and mean return
   ``2M`` to 0; as M -> infinity the limit is null recurrent.  Recurrence does
   not imply positive recurrence.
3. ``binary_gw_extinction_probability`` / ``binary_gw_iterates``: binary
   Galton-Watson offspring law {0,2}.  At criticality q=1/2 extinction is
   almost sure yet expected extinction time is infinite; above criticality
   survival probability is strictly between 0 and 1.
4. ``interval_colony``: the declared repair-closed interval colony with active
   links between adjacent active sites.  A boundary active site recruits an
   adjacent inactive site at rate lambda; a boundary active site is damaged at
   rate 1; an interior active site (two active neighbours) is repair-closed
   (subject to immediate neighbouring repair, net rate 0).  Starting from one
   active site the active set is an interval of length k and the length is an
   exact birth-death chain with rates

       b_k = 2*lambda   for k >= 1,      d_1 = 1,  d_k = 2 for k >= 2.

   Finite capacity N suppresses recruitment at k=N (b_N = 0).  The model has a
   genuine self-generated neighbourhood: the range R(w) = union of ever-active
   sites is an interval; |R| = L is classified exactly below.

No physical, metric, dimension, geometric or quantum-gravity claim is made:
the integer index line is an explicitly declared specialization used to get
exact birth-death arithmetic.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

INF = "infinity"


# ---------------------------------------------------------------------------
# Exact linear algebra (small dense systems over Q)
# ---------------------------------------------------------------------------

def solve_linear_fraction(A: Sequence[Sequence[Fraction]],
                          b: Sequence[Fraction]) -> List[Fraction]:
    """Solve A x = b over Q by exact Gaussian elimination.

    A must be square with a unique solution.  Raises ValueError otherwise.
    """
    n = len(b)
    if n == 0:
        return []
    if any(len(row) != n for row in A):
        raise ValueError("A must be square")
    aug = [list(A[i]) + [b[i]] for i in range(n)]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if aug[r][col] != 0:
                piv = r
                break
        if piv is None:
            raise ValueError("singular system")
        if piv != col:
            aug[col], aug[piv] = aug[piv], aug[col]
        pv = aug[col][col]
        aug[col] = [v / pv for v in aug[col]]
        for r in range(n):
            if r == col:
                continue
            fac = aug[r][col]
            if fac != 0:
                aug[r] = [aug[r][c] - fac * aug[col][c] for c in range(n + 1)]
    return [aug[i][n] for i in range(n)]


# ---------------------------------------------------------------------------
# 1. Finite recurrence / positive recurrence versus survival
# ---------------------------------------------------------------------------

def finite_two_state_chain(eps: Fraction) -> Dict[str, object]:
    """0 <-> 1 chain with q(0,1)=eps, q(1,0)=1.

    State 0 is the empty state; state 1 is active organisation.  The chain is
    finite irreducible, hence positive recurrent.  The first hitting time of 0
    from 1 has mean 1 and is finite almost surely.
    """
    eps = Fraction(eps)
    if eps <= 0:
        raise ValueError("eps must be positive")
    pi0 = Fraction(1) / (1 + eps)
    pi1 = eps / (1 + eps)
    # Mean return times m_i = 1/pi_i (Norris Thm 1.7.7).
    m0 = 1 / pi0
    m1 = 1 / pi1
    # From state 1 the total exit rate is 1 (only jump to 0), so mean hit 0 = 1.
    mean_hit0_from1 = Fraction(1)
    return {
        "eps": str(eps),
        "stationary_pi0": str(pi0),
        "stationary_pi1": str(pi1),
        "mean_return_to0": str(m0),
        "mean_return_to1": str(m1),
        "mean_first_hit0_from1": str(mean_hit0_from1),
        "p_hit0_from1": "1",
        "p_survive_forever_from1": "0",
        "recurrent": True,
        "positive_recurrent": True,
        "finite_recurrence": True,
        "stationary_active_mass_positive": pi1 > 0,
        "note": ("finite irreducible positive recurrent; extinct a.s. because 0 "
                 "is hit and organization is intermittent"),
    }


def reflecting_cap_stationary(M: int) -> List[Fraction]:
    """Exact stationary law of reflected SSRW on {0,...,M} (event chain).

    Jumps: 0->1 with prob 1; M->M-1 with prob 1; 1<=i<=M-1 up/down prob 1/2.
    Solution: pi_0=pi_M=1/(2M), pi_i=1/M for 1<=i<=M-1 (M>=1).
    """
    if M < 1:
        raise ValueError("M must be >= 1")
    if M == 1:
        return [Fraction(1, 2), Fraction(1, 2)]
    pis = [Fraction(1, 2 * M)] + [Fraction(1, M) for _ in range(M - 1)] + [Fraction(1, 2 * M)]
    return pis


def reflecting_cap_return_time(M: int) -> Fraction:
    """Mean return time to 0 for the reflected cap-M chain: 1/pi_0 = 2M."""
    return Fraction(2 * M)


def reflecting_hitting_prob_0(n: int, M: int) -> Fraction:
    """P_n(hit 0 before M) for reflected SSRW on {0,...,M}: (M-n)/M."""
    if not (0 <= n <= M):
        raise ValueError("0 <= n <= M")
    return Fraction(M - n, M)


def reflecting_return_prob_tail(lam: Fraction, k: int) -> Fraction:
    """Survival-type exact quantity for the *absorbing* SSRW sanity check.

    For simple symmetric walk on {0,...,k} with 0 absorbing, reflection at k,
    P_1(hit 0) = 1; expected hitting time is finite for every finite k and
    grows without bound.  This routine returns E_1[T_0] exactly and is used as
    a finite-cap truncation witness for the critical interval colony, not as
    the reflected null-recurrent chain itself.
    """
    lam = Fraction(lam)
    # Rates b=2*lam, d=2 (k>=2), d_1=1, cap k: b_k=0.
    return interval_expected_time_finite(lam, k)


def biased_walk_absorption_prob(p: Fraction) -> Fraction:
    """P_1(hit 0) for nearest-neighbour walk on N with absorbing 0.

    From n>=1: n->n+1 with prob p, n->n-1 with prob q=1-p.
    p<=q: absorption probability 1.  p>q: (q/p).
    """
    p = Fraction(p)
    if not (0 <= p <= 1):
        raise ValueError("p in [0,1]")
    q = 1 - p
    if p <= q:
        return Fraction(1)
    return q / p


def biased_walk_survival_prob(p: Fraction) -> Fraction:
    return 1 - biased_walk_absorption_prob(p)


def biased_walk_expected_hit_time(p: Fraction) -> Optional[Fraction]:
    """E_1[T_0]; None means +infinity.

    p<q: 1/(q-p).  p>=q: infinity (p=q hit a.s. but infinite mean; p>q has
    positive survival probability).
    """
    p = Fraction(p)
    q = 1 - p
    if p >= q:
        return None
    return Fraction(1) / (q - p)


# ---------------------------------------------------------------------------
# 2. Galton-Watson exact iterates
# ---------------------------------------------------------------------------

def binary_gw_iterates(q: Fraction, n: int) -> List[Fraction]:
    """Extinction-by-generation probabilities q_0..q_n for {0,2} offspring.

    Offspring law: P(0)=1-q, P(2)=q.  q_0 = 0 (start one individual),
    q_{m+1} = 1 - q + q q_m^2.
    """
    q = Fraction(q)
    if not (0 <= q <= 1):
        raise ValueError("q must be in [0,1]")
    out = [Fraction(0)]
    for _ in range(n):
        prev = out[-1]
        out.append(1 - q + q * prev * prev)
    return out


def binary_gw_extinction_probability(q: Fraction) -> Fraction:
    """Smallest fixed point of phi(s)=1-q+q s^2.

    q<=1/2: 1.  q>1/2: (1-q)/q.
    """
    q = Fraction(q)
    if q <= Fraction(1, 2):
        return Fraction(1)
    return (1 - q) / q


def critical_binary_gw_data(n_max: int) -> Dict[str, object]:
    qs = binary_gw_iterates(Fraction(1, 2), n_max)
    a = [1 - x for x in qs]  # a_n = P(extinct strictly after generation n) = P(Z_n>0)
    bounds_ok = True
    for n, an in enumerate(a):
        lower = Fraction(1, n + 1)
        upper = Fraction(2, n + 2)
        if not (lower <= an <= upper):
            bounds_ok = False
    partial = []
    run = Fraction(0)
    for an in a:
        run += an
        partial.append(run)
    return {
        "q": "1/2",
        "n_max": n_max,
        "q_n": [str(x) for x in qs],
        "a_n_equal_P_tau_gt_n": [str(x) for x in a],
        "bounds_1_over_n1_le_a_n_le_2_over_n2": bounds_ok,
        "partial_expected_time_sums": [str(x) for x in partial],
        "expected_extinction_time_infinite": True,
        "p_extinction": "1",
        "p_survival": "0",
    }


def supercritical_binary_gw_data(q: Fraction, n_max: int) -> Dict[str, object]:
    q = Fraction(q)
    s = binary_gw_extinction_probability(q)
    qs = binary_gw_iterates(q, n_max)
    a = [1 - x for x in qs]
    return {
        "q": str(q),
        "offspring": {"0": str(1 - q), "2": str(q)},
        "mean_offspring": str(2 * q),
        "extinction_probability": str(s),
        "survival_probability": str(1 - s),
        "q_n": [str(x) for x in qs],
        "a_n_equal_P_tau_gt_n": [str(x) for x in a],
        "limit_checked": str(a[-1]),
        "p_survival_strictly_between_0_and_1": (0 < (1 - s) < 1),
        "expected_extinction_time": INF,
    }


# ---------------------------------------------------------------------------
# 3. Interval colony with active links and repair-closed interior
# ---------------------------------------------------------------------------

def interval_rates(lam: Fraction, k: int, cap: Optional[int] = None) -> Tuple[Fraction, Fraction]:
    """Birth/death rates of the interval length chain.

    k >= 1.  b_k = 2*lam except b_N = 0 at finite cap N.
    d_1 = 1; d_k = 2 for k >= 2.
    """
    lam = Fraction(lam)
    if k < 1:
        raise ValueError("k >= 1")
    b = 2 * lam
    if cap is not None:
        if k > cap:
            raise ValueError("k > cap")
        if k == cap:
            b = Fraction(0)
    d = Fraction(1) if k == 1 else Fraction(2)
    return b, d


def interval_rho(i: int, lam: Fraction) -> Fraction:
    """Birth-death scale product rho_i = prod_{j=1}^i d_j/b_j for i >= 0.

    rho_0 = 1; rho_1 = 1/(2*lam); rho_i = rho_1 * lam^{-(i-1)}.
    """
    lam = Fraction(lam)
    if i < 0:
        raise ValueError("i >= 0")
    if i == 0:
        return Fraction(1)
    return (Fraction(1) / (2 * lam)) * ((Fraction(1) / lam) ** (i - 1))


def interval_scale_sum(lam: Fraction, m: int) -> Fraction:
    """sum_{i=1}^{m-1} rho_i (empty for m<=1)."""
    if m <= 1:
        return Fraction(0)
    return sum((interval_rho(i, lam) for i in range(1, m)), Fraction(0))


def interval_survival_prob_from(k: int, lam: Fraction) -> Fraction:
    """P_k(tau = infinity) from k active sites (infinite line).

    For lam <= 1 this is 0.  For lam > 1:
        S = sum_{i>=1} rho_i = 1/(2*(lam-1))
        p_k = (sum_{i=0}^{k-1} rho_i) / (1 + S)
    """
    lam = Fraction(lam)
    k = int(k)
    if k < 0:
        raise ValueError("k >= 0")
    if k == 0:
        return Fraction(0)
    if lam <= 1:
        return Fraction(0)
    S = Fraction(1) / (2 * (lam - 1))
    numerator = Fraction(1) + sum((interval_rho(i, lam) for i in range(1, k)), Fraction(0))
    return numerator / (1 + S)


def interval_survival_prob(lam: Fraction) -> Fraction:
    """P_1(tau = infinity) = 2(lam-1)/(2 lam-1) for lam>1, else 0."""
    return interval_survival_prob_from(1, lam)


def interval_extinction_prob(lam: Fraction) -> Fraction:
    return 1 - interval_survival_prob(lam)


def interval_expected_time_infinite(lam: Fraction, k: int = 1) -> Optional[Fraction]:
    """E_k[tau] on the infinite line; None means +infinity.

    For lam < 1 and k=1: E_1[tau] = 1/(1-lam).  For lam >= 1: infinity
    (critical and supercritical both have infinite expected extinction time;
    supercritical because P(tau=infinity)>0).
    """
    lam = Fraction(lam)
    if lam >= 1:
        return None
    if k != 1:
        return None  # only the k=1 closed form is used in this study
    return Fraction(1) / (1 - lam)


def interval_expected_time_finite(lam: Fraction, N: int) -> Fraction:
    """Exact E_1[tau] for finite capacity N >= 1.

    E_1^N = (lam^N - 1)/(lam - 1) for lam != 1, and N for lam = 1.
    """
    lam = Fraction(lam)
    N = int(N)
    if N < 1:
        raise ValueError("N >= 1")
    if lam == 1:
        return Fraction(N)
    return (lam ** N - 1) / (lam - 1)


def interval_expected_events_infinite(lam: Fraction, k: int = 1) -> Optional[Fraction]:
    """E_k[number of events before absorption] on the infinite line.

    For lam < 1 and k=1: (1+3 lam)/(1-lam); otherwise None (+infinity).
    """
    lam = Fraction(lam)
    if lam >= 1:
        return None
    if k != 1:
        return None
    return (1 + 3 * lam) / (1 - lam)


def interval_expected_events_finite(lam: Fraction, N: int) -> Fraction:
    """Exact E_1[number of events before absorption] with capacity N.

    For N >= 1: (4 lam^N - 3 lam - 1)/(lam - 1) for lam != 1, and 4N - 3 for
    lam = 1.  Both formulas give 1 at N = 1.
    """
    lam = Fraction(lam)
    N = int(N)
    if N < 1:
        raise ValueError("N >= 1")
    if lam == 1:
        return Fraction(4 * N - 3)
    return (4 * lam ** N - 3 * lam - 1) / (lam - 1)


def interval_hitting_prob(lam: Fraction, m: int) -> Fraction:
    """P_1(hit interval length m before extinction 0), m >= 1.

    u_m = 1 / (1 + sum_{i=1}^{m-1} rho_i).  m=1 is 1.
    Closed form: 2(1-lam)/(1-2lam+lam^{1-m}) for lam !=?  The product form is
    used directly so it also handles lam = 1.
    """
    lam = Fraction(lam)
    m = int(m)
    if m < 1:
        raise ValueError("m >= 1")
    return Fraction(1) / (1 + interval_scale_sum(lam, m))


def interval_expected_range_truncated(lam: Fraction, M: int) -> Fraction:
    """sum_{m=1}^M P(L >= m) = sum_{m=1}^M P_1(hit m before 0)."""
    lam = Fraction(lam)
    M = int(M)
    if M < 1:
        raise ValueError("M >= 1")
    return sum((interval_hitting_prob(lam, m) for m in range(1, M + 1)), Fraction(0))


def interval_range_tail_bound(lam: Fraction, M: int) -> Fraction:
    """Certified geometric tail bound for E[L] truncation at M (lam < 1).

    For lam < 1, u_m = 2(1-lam) lam^{m-1} / (1 + (1-2lam) lam^{m-1}).
    D_m := 1+(1-2lam) lam^{m-1} is >= min(1, 2(1-lam)) (positive).
    Hence u_{m} <= max(1,2(1-lam)) * lam^{m-1} and the tail after M is
    <= max(1,2(1-lam)) * lam^M / (1-lam).  Bound returned exactly.
    """
    lam = Fraction(lam)
    M = int(M)
    if not (0 <= lam < 1):
        raise ValueError("tail bound only for 0 <= lam < 1")
    factor = max(Fraction(1), 2 * (1 - lam))
    return factor * (lam ** M) / (1 - lam)


def interval_hitting_prob_closed(lam: Fraction, m: int) -> Fraction:
    """Alternative closed form for P_1(hit m before 0), m>=1, lam != 1.

    u_m = 2(1-lam)/(1-2lam+lam^{1-m}); derived from the scale sum.
    At lam=1 use 2/(m+1).
    """
    lam = Fraction(lam)
    m = int(m)
    if m < 1:
        raise ValueError("m >= 1")
    if lam == 1:
        return Fraction(2, m + 1)
    return 2 * (1 - lam) / (1 - 2 * lam + lam ** (1 - m))


def interval_expected_range_exact_special(lam: Fraction) -> Optional[Fraction]:
    """Closed-form E[L] for the special case lam=1/2 (equals 2)."""
    lam = Fraction(lam)
    if lam == Fraction(1, 2):
        return Fraction(2)
    return None


# ---------------------------------------------------------------------------
# Event-index jump chain and finite-capacity DP
# ---------------------------------------------------------------------------

def interval_jump_probs(lam: Fraction, k: int, cap: Optional[int] = None) -> Tuple[Fraction, Fraction]:
    """Probability of up/down jump from k in the embedded jump chain.

    k >= 1.  At a finite cap N, k=N has up probability 0.
    """
    b, d = interval_rates(lam, k, cap)
    tot = b + d
    return b / tot, d / tot


def event_survival_dp(lam: Fraction, cap: Optional[int], horizon: int) -> Dict[str, object]:
    """Exact survival probabilities after h=0..horizon events.

    Starting from k=1.  cap=None is the infinite interval chain (state space
    truncated implicitly to 1+horizon, since at most one site is added per
    event).  Returns P(T>h) where T is the event index of first hit of 0.
    """
    lam = Fraction(lam)
    horizon = int(horizon)
    if horizon < 0:
        raise ValueError("horizon >= 0")
    dist: Dict[int, Fraction] = {1: Fraction(1)}
    alive = [Fraction(1)]
    for _ in range(horizon):
        nxt: Dict[int, Fraction] = {}
        for k, prob in dist.items():
            if prob == 0 or k <= 0:
                continue
            up, down = interval_jump_probs(lam, k, cap)
            nxt[k - 1] = nxt.get(k - 1, Fraction(0)) + prob * down
            if up > 0:
                nxt[k + 1] = nxt.get(k + 1, Fraction(0)) + prob * up
        dist = nxt
        alive.append(sum((p for k, p in dist.items() if k > 0), Fraction(0)))
    return {
        "lam": str(lam),
        "cap": cap,
        "horizon": horizon,
        "alive_probabilities": [str(x) for x in alive],
    }


def event_survival_at_h(lam: Fraction, cap: Optional[int], h: int) -> Fraction:
    return Fraction(event_survival_dp(lam, cap, h)["alive_probabilities"][h])


# ---------------------------------------------------------------------------
# Direct exact linear solves for independent verification
# ---------------------------------------------------------------------------

def interval_finite_expected_time_direct(lam: Fraction, N: int) -> Fraction:
    """Solve the finite birth-death linear system by Gaussian elimination."""
    lam = Fraction(lam)
    # E_0 = 0; unknowns E_1..E_N.
    A = [[Fraction(0) for _ in range(N)] for _ in range(N)]
    rhs = [Fraction(1) for _ in range(N)]
    for k in range(1, N + 1):
        b, d = interval_rates(lam, k, cap=N)
        row = k - 1
        A[row][row] += b + d
        if k + 1 <= N:
            A[row][k] += -b          # column index for E_{k+1}
        # E_{k-1} term; E_0=0 contributes nothing to A
        if k - 1 >= 1:
            A[row][k - 2] += -d
    sol = solve_linear_fraction(A, rhs)
    return sol[0]


def interval_finite_expected_events_direct(lam: Fraction, N: int) -> Fraction:
    """Solve the embedded jump-chain linear system by Gaussian elimination."""
    lam = Fraction(lam)
    A = [[Fraction(0) for _ in range(N)] for _ in range(N)]
    rhs = [Fraction(1) for _ in range(N)]
    for k in range(1, N + 1):
        up, down = interval_jump_probs(lam, k, cap=N)
        row = k - 1
        A[row][row] += 1
        if k + 1 <= N:
            A[row][k] += -up
        if k - 1 >= 1:
            A[row][k - 2] += -down
    sol = solve_linear_fraction(A, rhs)
    return sol[0]


def interval_finite_absorption_probabilities_direct(lam: Fraction, N: int) -> List[Fraction]:
    """Solve h_k = P_k(hit 0) exactly for finite capacity N (h_0=1)."""
    lam = Fraction(lam)
    A = [[Fraction(0) for _ in range(N)] for _ in range(N)]
    rhs = [Fraction(0) for _ in range(N)]
    for k in range(1, N + 1):
        up, down = interval_jump_probs(lam, k, cap=N)
        row = k - 1
        A[row][row] += 1
        if k + 1 <= N:
            A[row][k] += -up
        if k - 1 >= 1:
            A[row][k - 2] += -down
        else:
            rhs[row] += down  # h_0 = 1
    return solve_linear_fraction(A, rhs)



def interval_hitting_equation_residual(lam: Fraction, m: int) -> Fraction:
    """Check harmonic equation residual for u_k=P_k(hit m before 0).

    u_0=0,u_m=1; for 1<=k<=m-1: b_k(u_{k+1}-u_k)=d_k(u_k-u_{k-1}).
    Returns max absolute residual (computed as sum of abs values).
    """
    lam = Fraction(lam)
    if m < 2:
        return Fraction(0)
    # Compute u_k from scale function: u_k=(sum_{i=0}^{k-1} rho_i)/(sum_{i=0}^{m-1} rho_i)
    numer = [Fraction(0) for _ in range(m + 1)]
    acc = Fraction(0)
    for k in range(1, m + 1):
        acc += interval_rho(k - 1, lam)  # rho_0 + ... + rho_{k-1}
        numer[k] = acc
    total = numer[m]
    u = [Fraction(0)] + [numer[k] / total for k in range(1, m + 1)]
    residual = Fraction(0)
    for k in range(1, m):
        b, d = interval_rates(lam, k)
        lhs = b * (u[k + 1] - u[k])
        rhs = d * (u[k] - u[k - 1])
        residual += abs(lhs - rhs)
    return residual


def interval_survival_harmonic_residual(lam: Fraction, K: int) -> Fraction:
    """Check harmonic equation for p_k=P_k(survive forever), lam>1.

    p_0=0, p_k -> 1; for 1<=k<=K: b_k(p_{k+1}-p_k)=d_k(p_k-p_{k-1}).
    """
    lam = Fraction(lam)
    if lam <= 1:
        p = [Fraction(0)] * (K + 2)

        residual = Fraction(0)
        for k in range(1, K + 1):
            b, d = interval_rates(lam, k)
            residual += abs(b * (p[k + 1] - p[k]) - d * (p[k] - p[k - 1]))
        return residual
    p = [interval_survival_prob_from(k, lam) for k in range(K + 2)]
    residual = Fraction(0)
    for k in range(1, K + 1):
        b, d = interval_rates(lam, k)
        residual += abs(b * (p[k + 1] - p[k]) - d * (p[k] - p[k - 1]))
    return residual


# ---------------------------------------------------------------------------
# Elementary full-occupancy death-only witness (finite-window exact)
# ---------------------------------------------------------------------------

def death_only_window_probability(window_size: int, t: Fraction) -> Fraction:
    """For death-only full occupancy on Z, P(all sites in window dead by time t).

    Each site has an independent rate-1 death clock.  At time t=ln 2 this is
    exactly 2^{-window_size}.  This routine accepts only t=ln 2 (represented
    symbolically as ``t_is_log2`` flag by caller) and returns 2^{-w}.
    """
    if window_size < 1:
        raise ValueError("window_size >= 1")
    if t != "log2":
        raise ValueError("exact rational available only at t=log2")
    return Fraction(1, 2 ** window_size)
