"""Round 3 F6 core: infinite/growing persistence, finite recurrence, repair.

All exact quantities are ``fractions.Fraction``.  No external numerical
libraries are required.  The primitive temporal object is an event-indexed
Markov chain: no global clock is assumed.  Event-indexing requires a finite
total exit rate ``0 < q(x) = sum_y q(x,y) < infinity`` at every occupied state
so that the embedded jump chain has a next jump.  When continuous-time
quantities are reported for such a finite-rate world, they are the expectations
of the event-driven holding-time measure ``S_n = sum_{j<n} E_j`` with
``E_j ~ Exp(q(X_j))`` conditional on the jump chain; event-index quantities are
primary.  Infinite-total-exit-rate systems -- in particular the death-only
full-occupancy witness on Z, where countably many rate-1 death clocks give
``q(x) = infinity`` -- have no embedded jump chain and no first event:
event-indexed ``T`` and event-indexed survival are undefined for them, and only
their continuous-time process/survival and separate finite-capacity statements
are recorded.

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

   Finite capacity N suppresses recruitment at k=N (b_N = 0).  Two distinct
   spatial quantities are kept separate:

   * K = maximum simultaneous occupancy = maximum interval length reached.
     P(K >= m) = P_1(hit m before 0) = u_m is the birth-death hitting
     probability.
   * L = |R(w)| = size of the ever-active recruited range, R(w) = union_n of
     active sites at event n.  The interval can shift, so L >= K can be
     strict (e.g. {0}->{0,1}->{1}->{1,2} has K=2, L=3).  P(L >= m) is computed
     exactly by a finite absorbing Markov chain on the slack state
     (a,k,b), where s=a+k+b is the current historical range length.

No physical, metric, dimension, geometric or quantum-gravity claim is made:
the integer index line is an explicitly declared specialization used to get
exact birth-death arithmetic.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

INF = "infinity"

# Canonical persistence-in-limit definitions (L0-L5).  The F6 note section 1,
# results.json and check_f6.py all use these same quantifier orders and horizon
# restrictions.
PERSISTENCE_DEFINITIONS = {
    "L0": (
        "finite-N absorption: for every finite N, P(T_N < infinity)=1 "
        "(event-indexed; equivalently P(tau_N < infinity)=1 when the declared "
        "continuous-time process exists)"
    ),
    "L1": (
        "fixed-horizon persistence (nontrivial horizons only): event-indexed: "
        "for every integer h>=1, lim_N P(T_N>h) exists and is positive (strong "
        "form =1); continuous-time: for every real t>0, lim_N P(tau_N>t) exists "
        "and is positive (strong form =1); h=0 and t=0 are excluded as vacuous"
    ),
    "L2": (
        "growing-horizon persistence (metastability): the initial law of the "
        "N-indexed family may depend on N; event-indexed form: there exist "
        "integer h_N->infinity with P(T_N>h_N)->1; continuous-time form: there "
        "exist real t_N->infinity with P(tau_N>t_N)->1. The limit must be 1. A "
        "positive-probability diagonal growing-horizon limit P(...)->p with "
        "0<p<1 (or limsup<=p<1) is NOT L2."
    ),
    "L3": (
        "infinite-volume survival: for a limit with a well-defined event-indexed "
        "jump chain (finite total exit rate at every occupied state), "
        "P(T_inf=infinity)>0 (weak) or =1 (almost sure); for an "
        "infinite-total-exit-rate limit with no first jump (death-only full "
        "occupancy on Z), only continuous-time P(tau_inf=infinity)>0 (or =1) is "
        "defined, and event-indexed T_inf and P(T_inf>h) are undefined."
    ),
    "L4a": (
        "positive asymptotic marginal (nontrivial upper invariant law): for a "
        "fixed site i, limsup_{t->infinity} P_inf(i is active at t)>0 "
        "(event-indexed analog limsup_{n->infinity} P_inf(i active at n)>0 "
        "when an event index exists), and/or existence of a nontrivial upper "
        "invariant law with positive site marginals; failure is "
        "lim_{t->infinity} P_inf(i is active at t)=0 for every fixed site i even "
        "when L3 holds globally. L4a and pathwise local survival (L4b) are "
        "inequivalent: a positive limiting marginal p<1 need not make activity "
        "at arbitrarily late times almost sure."
    ),
    "L4b": (
        "pathwise local survival (arbitrarily late activity): for a fixed site "
        "i, P_inf(for every finite T there exists t>T with site i active)=1 "
        "(equivalently sup{t: site i active}=infinity a.s.); event-indexed "
        "analog: for every finite n there exists m>n with site i active at "
        "event m almost surely (equivalently, for an infinite chain, site i "
        "is active at infinitely many event indices a.s., i.e. at arbitrarily "
        "large event indices). Strong form: this holds for every site of a "
        "declared accessible set. In continuous time a bounded interval such "
        "as [0,D_i) is an infinite (indeed uncountable) set of times with "
        "finite supremum, so 'active at infinitely many times' is NOT "
        "equivalent to 'active at arbitrarily late times'; L4b requires the "
        "latter. L4b and positive asymptotic marginal (L4a) are inequivalent: "
        "activity at arbitrarily late times almost surely can coexist with "
        "marginals tending to 0 under sparse random activity, so neither L4a "
        "nor L4b implies the other in general."
    ),
    "L5": (
        "iterated-limit asymmetry: lim_{t->infinity} lim_{N->infinity} "
        "P(tau_N>t)=p>0 while lim_{N->infinity} lim_{t->infinity} "
        "P(tau_N>t)=0 (continuous-time), and/or event-indexed "
        "lim_{h->infinity} lim_{N->infinity} P(T_N>h)=p>0 while "
        "lim_{N->infinity} lim_{h->infinity} P(T_N>h)=0."
    ),
}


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
    # Continuous-time stationary law of the rate chain q(0,1)=eps, q(1,0)=1.
    ct_pi0 = Fraction(1) / (1 + eps)
    ct_pi1 = eps / (1 + eps)
    # Embedded jump chain: 0->1 and 1->0 deterministically, so its invariant
    # law is (1/2,1/2) and every return takes exactly 2 events, independent
    # of eps.  Do NOT apply 1/ct_pi_i to the event-indexed chain.
    jump_pi0 = Fraction(1, 2)
    jump_pi1 = Fraction(1, 2)
    jump_m0 = 1 / jump_pi0
    jump_m1 = 1 / jump_pi1
    # Holding-time measure: mean continuous return time to i is
    # 1/(ct_pi_i * exit_rate_i), not 1/ct_pi_i (exit rates q0=eps, q1=1).
    q0 = eps
    q1 = Fraction(1)
    ct_m0 = 1 / (ct_pi0 * q0)
    ct_m1 = 1 / (ct_pi1 * q1)
    # From state 1 the only exit is to 0: one jump event; holding time is
    # Exp(q1=1) with mean 1 under the declared holding-time measure.
    mean_hit0_from1_events = Fraction(1)
    mean_hit0_from1_time = Fraction(1) / q1
    return {
        "eps": str(eps),
        "ct_stationary_pi0": str(ct_pi0),
        "ct_stationary_pi1": str(ct_pi1),
        "stationary_pi0": str(ct_pi0),
        "stationary_pi1": str(ct_pi1),
        "jump_chain_stationary_pi0": str(jump_pi0),
        "jump_chain_stationary_pi1": str(jump_pi1),
        "jump_chain_mean_return_to0_events": str(jump_m0),
        "jump_chain_mean_return_to1_events": str(jump_m1),
        "ct_exit_rate_state0": str(q0),
        "ct_exit_rate_state1": str(q1),
        "ct_mean_return_time_to0": str(ct_m0),
        "ct_mean_return_time_to1": str(ct_m1),
        "mean_first_hit0_from1": str(mean_hit0_from1_events),
        "mean_first_hit0_from1_events": str(mean_hit0_from1_events),
        "mean_first_hit0_from1_time": str(mean_hit0_from1_time),
        "p_hit0_from1": "1",
        "p_survive_forever_from1": "0",
        "recurrent": True,
        "positive_recurrent": True,
        "finite_recurrence": True,
        "stationary_active_mass_positive": ct_pi1 > 0,
        "note": ("finite irreducible positive recurrent; extinct a.s. because 0 "
                 "is hit and organization is intermittent; jump returns are 2 "
                 "events, continuous-time returns are (1+eps)/eps for both states"),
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
    """E_k[tau] on the infinite line from initial occupancy k>=1; None = +infinity.

    For lam < 1 and any k >= 1:
        E_k[tau] = (k+1) / (2*(1-lam)).
    At k=1 this is 1/(1-lam); e.g. lam=1/2, k=2 gives 3.  For lam >= 1:
    infinity for every k>=1 (critical: a.s. extinction with infinite mean;
    supercritical: positive survival probability).
    """
    lam = Fraction(lam)
    k = int(k)
    if k < 1:
        raise ValueError("k >= 1")
    if lam >= 1:
        return None
    return Fraction(k + 1) / (2 * (1 - lam))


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
    """E_k[number of events before absorption] on the infinite line, k>=1.

    For lam < 1 and any k >= 1:
        E_k[events] = (k*(1+lam) + 2*lam) / (1-lam).
    At k=1 this is (1+3*lam)/(1-lam); e.g. lam=1/2, k=2 gives 8.  For
    lam >= 1 this is infinity for every k>=1.
    """
    lam = Fraction(lam)
    k = int(k)
    if k < 1:
        raise ValueError("k >= 1")
    if lam >= 1:
        return None
    return (k * (1 + lam) + 2 * lam) / (1 - lam)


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


def interval_expected_births_infinite(lam: Fraction) -> Fraction:
    """Exact E_1[number of recruitment/birth events before absorption], lam<1.

    Along every absorbed path of the length chain the number of events is
    T = 2*B + 1 (each birth increases k by 1, each death decreases k by 1,
    start 1 and end 0).  Hence E[B] = (E[T] - 1)/2 = 2*lam/(1-lam).
    """
    lam = Fraction(lam)
    if not (0 <= lam < 1):
        raise ValueError("finite expected births only for 0 <= lam < 1")
    return 2 * lam / (1 - lam)


def interval_first_event_death_probability(lam: Fraction,
                                           cap: Optional[int] = None) -> Fraction:
    """Probability that the first event from k=1 is boundary damage.

    For cap is None or cap >= 2 this is 1/(2*lam+1).  For cap == 1 birth is
    suppressed, so the first event is necessarily death (probability 1).
    """
    b, d = interval_rates(lam, 1, cap)
    return d / (b + d)


# ---------------------------------------------------------------------------
# Maximum simultaneous occupancy K = max_n k_n (NOT the ever-active range)
# ---------------------------------------------------------------------------

def interval_max_occupancy_tail(lam: Fraction, m: int) -> Fraction:
    """P_1(K >= m) = P_1(hit interval length m before extinction 0), m >= 1.

    This is the maximum simultaneous occupancy / maximum interval length
    tail, u_m = 1 / (1 + sum_{i=1}^{m-1} rho_i).  It is NOT P(L >= m) for
    the ever-active recruited range L: an interval can shift and recruit new
    sites while never exceeding m active sites.
    """
    lam = Fraction(lam)
    m = int(m)
    if m < 1:
        raise ValueError("m >= 1")
    return Fraction(1) / (1 + interval_scale_sum(lam, m))


def interval_expected_max_occupancy_truncated(lam: Fraction, M: int) -> Fraction:
    """sum_{m=1}^M P(K >= m), truncated tail sum for E[K]."""
    lam = Fraction(lam)
    M = int(M)
    if M < 1:
        raise ValueError("M >= 1")
    return sum((interval_max_occupancy_tail(lam, m) for m in range(1, M + 1)),
               Fraction(0))


def interval_max_occupancy_tail_bound(lam: Fraction, M: int) -> Fraction:
    """Certified geometric tail bound for E[K] truncation at M (lam < 1).

    For lam < 1, u_m = 2(1-lam) lam^{m-1} / (1 + (1-2lam) lam^{m-1}).
    D_m := 1+(1-2lam) lam^{m-1} is >= min(1, 2(1-lam)) (positive).
    Hence u_m <= max(1,2(1-lam)) * lam^{m-1} and the tail after M is
    <= max(1,2(1-lam)) * lam^M / (1-lam).
    """
    lam = Fraction(lam)
    M = int(M)
    if not (0 <= lam < 1):
        raise ValueError("tail bound only for 0 <= lam < 1")
    factor = max(Fraction(1), 2 * (1 - lam))
    return factor * (lam ** M) / (1 - lam)


def interval_max_occupancy_tail_closed(lam: Fraction, m: int) -> Fraction:
    """Alternative closed form for P_1(K >= m), m>=1, lam != 1.

    u_m = 2(1-lam)/(1-2lam+lam^{1-m}); at lam=1 use 2/(m+1).
    """
    lam = Fraction(lam)
    m = int(m)
    if m < 1:
        raise ValueError("m >= 1")
    if lam == 1:
        return Fraction(2, m + 1)
    return 2 * (1 - lam) / (1 - 2 * lam + lam ** (1 - m))


def interval_expected_max_occupancy_exact_special(lam: Fraction) -> Optional[Fraction]:
    """Exact E[K] for the special case lam=1/2 (equals 2; not E[L])."""
    lam = Fraction(lam)
    if lam == Fraction(1, 2):
        return Fraction(2)
    return None


# ---------------------------------------------------------------------------
# Ever-active recruited range L = |union_n active sites at event n|
# ---------------------------------------------------------------------------

def _canonical_slack_state(a: int, k: int, b: int) -> Tuple[int, int, int]:
    """Reflection-symmetric representative (a,k,b) with a <= b."""
    return (a, k, b) if a <= b else (b, k, a)


def interval_ever_active_states(m: int) -> List[Tuple[int, int, int]]:
    """Canonical slack states with historical range s=a+k+b <= m-1.

    Before L reaches m, the process lives on the finite set of canonical
    triples (a,k,b), a<=b, k>=1, a+k+b<=m-1.  Here a is the number of
    inactive sites inside the historical range to the left of the current
    active interval [l,r], b the number to the right, and k=r-l+1; thus
    a+k+b = (max ever r) - (min ever l) + 1 is the current historical range.
    """
    if m < 1:
        raise ValueError("m >= 1")
    reps = set()
    for k in range(1, m):
        rem = m - 1 - k
        for a in range(rem + 1):
            for b in range(rem + 1 - a):
                reps.add(_canonical_slack_state(a, k, b))
    return sorted(reps)


def _ever_active_transitions(state: Tuple[int, int, int], lam: Fraction,
                             m: int) -> Dict[object, Fraction]:
    """Aggregated embedded-chain transitions for one canonical slack state.

    Returns a dict keyed by canonical next state, the string 'success' when
    historical range reaches m, and omitted when absorption occurs.  Rates
    are exactly those of the declared colony; probabilities are exact.
    """
    a, k, b = state
    s = a + k + b
    agg: Dict[object, Fraction] = {}

    def add(prob: Fraction, nxt: object) -> None:
        if nxt is None:
            return
        if nxt == "success":
            key: object = "success"
        else:
            key = _canonical_slack_state(*nxt)  # type: ignore[arg-type]
        agg[key] = agg.get(key, Fraction(0)) + prob

    if k == 1:
        tot = 2 * lam + 1
        # birth left
        if a > 0:
            nxt_l: object = (a - 1, 2, b)
        else:
            nxt_l = "success" if s + 1 == m else (0, 2, b)
        add(lam / tot, nxt_l)
        # birth right
        if b > 0:
            nxt_r: object = (a, 2, b - 1)
        else:
            nxt_r = "success" if s + 1 == m else (a, 2, 0)
        add(lam / tot, nxt_r)
        # boundary damage kills the single site
        add(Fraction(1) / tot, None)
    else:
        tot = 2 * lam + 2
        if a > 0:
            nxt_l = (a - 1, k + 1, b)
        else:
            nxt_l = "success" if s + 1 == m else (0, k + 1, b)
        add(lam / tot, nxt_l)
        if b > 0:
            nxt_r = (a, k + 1, b - 1)
        else:
            nxt_r = "success" if s + 1 == m else (a, k + 1, 0)
        add(lam / tot, nxt_r)
        add(Fraction(1) / tot, (a + 1, k - 1, b))
        add(Fraction(1) / tot, (a, k - 1, b + 1))
    return agg


def interval_ever_active_tail(lam: Fraction, m: int) -> Fraction:
    """Exact P_1(L >= m) for the ever-active recruited range L.

    Finite absorbing-chain linear solve on canonical slack states
    (a,k,b), a<=b, a+k+b<=m-1; target historical range m; absorption when
    k=1 is damaged.  Exact Fraction arithmetic, stdlib only.
    """
    lam = Fraction(lam)
    m = int(m)
    if lam <= 0:
        raise ValueError("lam > 0")
    if m < 1:
        raise ValueError("m >= 1")
    if m == 1:
        return Fraction(1)
    states = interval_ever_active_states(m)
    idx = {st: i for i, st in enumerate(states)}
    n = len(states)
    A = [[Fraction(0) for _ in range(n)] for _ in range(n)]
    rhs = [Fraction(0) for _ in range(n)]
    for st, i in idx.items():
        A[i][i] = Fraction(1)
        for nxt, prob in _ever_active_transitions(st, lam, m).items():
            if nxt == "success":
                rhs[i] += prob
            else:
                A[i][idx[nxt]] -= prob
    sol = solve_linear_fraction(A, rhs)
    return sol[idx[(0, 1, 0)]]


def interval_ever_active_tails(lam: Fraction, M: int) -> List[Fraction]:
    """Exact list [P(L>=1), ..., P(L>=M)] by enumeration."""
    lam = Fraction(lam)
    M = int(M)
    if M < 1:
        raise ValueError("M >= 1")
    return [interval_ever_active_tail(lam, m) for m in range(1, M + 1)]


def interval_ever_active_supermartingale_base(lam: Fraction) -> Fraction:
    """Maximal rational s>1 making the killed s^{A+B} process a supermartingale.

    For coordinates A=-l, B=r, A+B=k-1.  The conditions are s<=1/lam
    (from k>=2) and s<=1+1/(2*lam) (from k=1 killed), so take the minimum.
    Valid for 0<lam<1; at lam=1/2 this equals 2.
    """
    lam = Fraction(lam)
    if not (0 < lam < 1):
        raise ValueError("supermartingale bound requires 0 < lam < 1")
    return min(Fraction(1) / lam, Fraction(1) + Fraction(1) / (2 * lam))


def interval_ever_active_tail_sum_bound(lam: Fraction, M: int) -> Fraction:
    """Certified upper bound on sum_{m>M} P(L >= m) for 0<lam<1.

    Theorem: with s = min(1/lam, 1+1/(2*lam)), the killed supermartingales
    s^{A+B}, s^A, s^B imply P(L>=m) <= m * s^{-(m-1)} for every m>=1.
    Hence the tail after M is at most
        sum_{m=M+1}^inf m r^{m-1} = r^M ((M+1)-M r)/(1-r)^2,  r=1/s.
    Exact Fraction, certified for the declared jump chain.
    """
    lam = Fraction(lam)
    M = int(M)
    if M < 1:
        raise ValueError("M >= 1")
    s = interval_ever_active_supermartingale_base(lam)
    r = Fraction(1) / s
    return (r ** M) * (Fraction(M + 1) - M * r) / ((1 - r) ** 2)


def interval_ever_active_expected_bounds(lam: Fraction, M: int,
                                         tails: Optional[Sequence[Fraction]] = None
                                         ) -> Dict[str, object]:
    """Exact lower bound and certified upper bound for E[L], 0<lam<1.

    Lower bound is sum_{m=1}^M P(L>=m) from exact enumeration; upper bound
    is min(lower + supermartingale tail bound,
              1 + E[births] = 1 + 2 lam/(1-lam)) since L <= 1 + #births.
    """
    lam = Fraction(lam)
    M = int(M)
    if not (0 < lam < 1):
        raise ValueError("finite mean ever-active range bounds require 0 < lam < 1")
    if tails is None:
        tails = interval_ever_active_tails(lam, M)
    if len(tails) != M:
        raise ValueError("tails length must equal M")
    partial = sum(tails, Fraction(0))
    tail_bound = interval_ever_active_tail_sum_bound(lam, M)
    supermartingale_upper = partial + tail_bound
    birth_upper = Fraction(1) + interval_expected_births_infinite(lam)
    upper = min(supermartingale_upper, birth_upper)
    return {
        "M": M,
        "partial_sum_lower_bound": str(partial),
        "supermartingale_tail_bound": str(tail_bound),
        "supermartingale_upper_bound": str(supermartingale_upper),
        "birth_domination_upper_bound": str(birth_upper),
        "certified_upper_bound": str(upper),
        "certified_lower_bound": str(partial),
        "supermartingale_base": str(interval_ever_active_supermartingale_base(lam)),
    }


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
    """Continuous-time finite-window identity for death-only full occupancy.

    Each site of Z has an independent rate-1 death clock; at continuous time
    t=ln 2 the probability that every site in a fixed finite window of size w
    is inactive is exactly 2^{-w}.  This is a continuous-time statement: the
    infinite full-occupancy system has total initial exit rate ``infinity``
    and no embedded jump chain/no first event, so this is NOT an event-indexed
    survival probability.  Finite-capacity N-site statements are recorded
    separately by ``death_only_finite_capacity_status``.
    """
    if window_size < 1:
        raise ValueError("window_size >= 1")
    if t != "log2":
        raise ValueError("exact rational available only at t=log2")
    return Fraction(1, 2 ** window_size)


def death_only_full_occupancy_status() -> Dict[str, object]:
    """Structural status of the infinite death-only full-occupancy witness.

    Every site of Z is active at time 0, each site has an independent rate-1
    death clock, and there is no repair.  The total exit rate from full
    occupancy is ``sum_{i in Z} 1 = infinity``; therefore ``p(x,y)=q(x,y)/q(x)``
    is undefined, there is no first jump event (``inf_i D_i = 0`` a.s. with no
    minimum attained), and event-indexed ``T``/``FT_ev`` are undefined.  Only
    the directly defined continuous-time process (independent clocks) and its
    continuous-time survival are recorded.
    """
    return {
        "model": (
            "sites Z all active at time 0; independent rate-1 death clocks; "
            "no repair"
        ),
        "site_count": "countably_infinite",
        "site_death_rate": "1",
        "total_initial_exit_rate": INF,
        "event_indexed_jump_chain_defined": False,
        "event_indexed_extinction_time_T": "undefined",
        "event_indexed_FT_ev": "undefined",
        "reason": (
            "q(x)=sum_{i in Z} 1 = infinity; p(x,y)=q(x,y)/q(x) undefined; "
            "no first event; no embedded jump chain"
        ),
        "continuous_time_only": True,
        "tau_infinity_a_s": True,
        "each_fixed_site_eventually_inactive_a_s": True,
    }


def death_only_finite_capacity_status(N: int, t: object = "log2") -> Dict[str, object]:
    """Finite-capacity N-site all-active death-only family, recorded separately.

    Total exit rate from full occupancy is ``N < infinity``, so the embedded
    jump chain exists: exactly one site dies per event and the event-indexed
    extinction time is ``T_N = N`` deterministically.  In continuous time
    ``tau_N = max_{1<=i<=N} D_i`` with iid ``D_i ~ Exp(1)``; at t=ln 2 it has
    ``P(tau_N > log2) = 1 - 2^{-N}`` and ``E[tau_N] = H_N``.  These finite-N
    statements do not define an event-indexed infinite-system limit (the
    countably infinite system has no jump chain).
    """
    N = int(N)
    if N < 1:
        raise ValueError("N >= 1")
    if t != "log2":
        raise ValueError("exact rational available only at t=log2")
    harmonic = sum((Fraction(1, k) for k in range(1, N + 1)), Fraction(0))
    return {
        "N": N,
        "total_initial_exit_rate": str(N),
        "event_indexed_jump_chain_defined": True,
        "event_indexed_extinction_time_T": str(N),
        "P_T_gt_h_lt_N": "1",
        "P_T_gt_N": "0",
        "t_is_log2": True,
        "P_tau_gt_log2": str(Fraction(1) - Fraction(1, 2 ** N)),
        "P_tau_le_log2": str(Fraction(1, 2 ** N)),
        "E_tau_harmonic": str(harmonic),
        "tau_finite_a_s": True,
    }


# ---------------------------------------------------------------------------
# Persistence-in-limit definition witnesses (L0-L5)
# ---------------------------------------------------------------------------

def death_only_full_capacity_log_horizon_probability(N: int, m: int) -> Fraction:
    """Exact continuous-time P(tau_N > log m) for the N-site death-only family.

    All N sites are active at time 0 with independent rate-1 death clocks.
    For any real t>0, P(tau_N>t)=1-(1-e^{-t})^N.  At the rational log-time
    t=log m the factor e^{-t}=1/m is rational, so the probability is the exact
    rational 1-(1-1/m)^N.  N>=1, m>=1.
    """
    N = int(N)
    m = int(m)
    if N < 1 or m < 1:
        raise ValueError("N >= 1 and m >= 1")
    return Fraction(1) - Fraction(m - 1, m) ** N


def death_only_site_active_probability_at_log(m: int) -> Fraction:
    """Exact continuous-time P(a fixed site is active at t=log m)=e^{-t}=1/m."""
    m = int(m)
    if m < 1:
        raise ValueError("m >= 1")
    return Fraction(1, m)


def death_only_site_local_persistence_status() -> Dict[str, object]:
    """Status of the two local-persistence notions for a fixed site.

    Continuous-time only (the infinite death-only full-occupancy system has
    q(x)=infinity and no event index).  For each fixed site i, D_i ~ Exp(1)
    is finite a.s. and the site never reactivates: its active-time set is
    exactly [0, D_i).  Therefore:

    * (L4a) positive asymptotic marginal fails: P(i active at t)=e^{-t}->0,
      so limsup_{t->infinity} P(i active at t)=0 (at t=log2 it is 1/2).
    * (L4b) pathwise local survival (arbitrarily late activity) fails: the
      active-time set is the bounded interval [0, D_i), which contains
      infinitely many (indeed uncountably many) times with probability 1,
      but its supremum is D_i < infinity a.s.; hence the site is NOT active
      at arbitrarily late times: P(i active at arbitrarily late times)=0,
      not 1.  In continuous time 'active at infinitely many times' is NOT
      equivalent to 'active at arbitrarily late times': an infinite bounded
      interval has infinitely many times but a finite supremum.

    Both notions fail simultaneously here, while L3 holds globally.  The
    two notions are inequivalent in general and neither implies the other.
    """
    return {
        "model": "death-only full occupancy on Z, each fixed site",
        "event_indexed_analog_defined": False,
        "site_death_time": "D_i ~ Exp(1), finite a.s.",
        "reactivates": False,
        "active_time_set": "[0, D_i) with D_i < infinity a.s.",
        "P_site_active_at_t": "e^{-t}",
        "P_site_active_at_log2": str(death_only_site_active_probability_at_log(2)),
        "P_site_active_at_log_m_by_m": {
            str(m): str(death_only_site_active_probability_at_log(m))
            for m in range(2, 9)
        },
        "limsup_t_to_inf_P_active_marginal": "0",
        "limit_t_to_inf_P_active_marginal": "0",
        "L4a_positive_asymptotic_marginal_holds": False,
        "L4a_satisfied": False,
        "contains_infinitely_many_times": True,
        "P_active_at_infinitely_many_times": "1",
        "P_active_at_infinitely_many_times_eq_1": True,
        "sup_active_time_finite_a_s": True,
        "P_active_at_arbitrarily_late_times": "0",
        "P_active_at_arbitrarily_late_times_eq_1": False,
        "L4b_pathwise_local_survival_holds": False,
        "L4b_satisfied": False,
        "both_L4a_and_L4b_fail": True,
    }


def persistence_local_definition_witnesses() -> Dict[str, Dict[str, object]]:
    """Executable L4a and L4b witness records for the death-only fixed site.

    The two local-persistence notions are stated separately and neither is
    used unqualified.  In this witness both fail: the marginal e^{-t}->0 so
    L4a (positive asymptotic marginal) fails, and each fixed site is active
    exactly on the bounded interval [0,D_i) with D_i<infinity a.s. and never
    reactivates; that interval contains infinitely many (indeed uncountably
    many) times with probability 1, but its supremum is finite, so the site
    is not active at arbitrarily late times: P(active at arbitrarily late
    times)=0 and L4b (pathwise local survival) fails.
    """
    site = death_only_site_local_persistence_status()
    l4a_record = {
        "model": (
            "death-only full occupancy on Z, each fixed site "
            "(continuous time only; no event index)"
        ),
        "P_site_active_at_t": site["P_site_active_at_t"],
        "P_site_active_at_log2": site["P_site_active_at_log2"],
        "P_site_active_at_log_m_by_m": site["P_site_active_at_log_m_by_m"],
        "limsup_t_to_inf_P_active_marginal": site["limsup_t_to_inf_P_active_marginal"],
        "limit_t_to_inf_P_active_marginal": site["limit_t_to_inf_P_active_marginal"],
        "positive_asymptotic_marginal_holds": False,
        "L4a_satisfied": False,
        "note": (
            "positive asymptotic marginal (L4a) fails: each fixed site has "
            "P(active at t)=e^{-t}->0 (exact value 1/2 at t=log2 and 1/m at "
            "t=log m), so limsup_t P(active at t)=0 even though L3 holds "
            "globally; a finite-time positive marginal such as 1/2 at t=log2 "
            "is not an asymptotic positive marginal"
        ),
    }
    l4a = {
        "definition": PERSISTENCE_DEFINITIONS["L4a"],
        "death_only_fixed_site": l4a_record,
        "inequivalence_note": (
            "L4a (positive asymptotic marginal / nontrivial upper invariant "
            "law) and L4b (pathwise local survival = arbitrarily late "
            "activity) are inequivalent in general; a positive limiting "
            "marginal p<1 need not make activity at arbitrarily late times "
            "almost sure. No unqualified 'local persistence' label is used."
        ),
    }
    l4b_record = {
        "model": (
            "death-only full occupancy on Z, each fixed site "
            "(continuous time only; no event index)"
        ),
        "site_death_time_D_i": site["site_death_time"],
        "reactivates": site["reactivates"],
        "active_time_set": site["active_time_set"],
        "contains_infinitely_many_times": site["contains_infinitely_many_times"],
        "P_active_at_infinitely_many_times": site["P_active_at_infinitely_many_times"],
        "P_active_at_infinitely_many_times_eq_1": site["P_active_at_infinitely_many_times_eq_1"],
        "sup_active_time_finite_a_s": site["sup_active_time_finite_a_s"],
        "P_active_at_arbitrarily_late_times": site["P_active_at_arbitrarily_late_times"],
        "P_active_at_arbitrarily_late_times_eq_1": site["P_active_at_arbitrarily_late_times_eq_1"],
        "pathwise_local_survival_holds": site["L4b_pathwise_local_survival_holds"],
        "L4b_satisfied": site["L4b_satisfied"],
        "note": (
            "pathwise local survival (L4b) fails: each fixed site is active "
            "exactly on the bounded interval [0,D_i) with D_i<infinity a.s., "
            "which contains infinitely many (indeed uncountably many) times "
            "with probability 1 but has finite supremum D_i; hence the site "
            "is not active at arbitrarily late times: P(active at arbitrarily "
            "late times)=0, not 1. 'Infinitely many times' on a bounded "
            "continuous-time interval is NOT equivalent to 'arbitrarily late "
            "times'. This holds simultaneously with the marginal e^{-t}->0; "
            "both L4a and L4b fail in this witness"
        ),
    }
    l4b = {
        "definition": PERSISTENCE_DEFINITIONS["L4b"],
        "death_only_fixed_site": l4b_record,
        "inequivalence_note": (
            "neither L4a nor L4b implies the other in general (activity at "
            "arbitrarily late times almost surely can have marginals tending "
            "to 0 under sparse random activity); in this witness both fail. "
            "No unqualified 'local persistence' label is used."
        ),
    }
    return {"L4a": l4a, "L4b": l4b}


def l2_death_only_full_occupancy_witness(m_values: Sequence[int]) -> Dict[str, object]:
    """Explicit rational (L2) realizing sequence for the death-only family.

    Sequence N_m=m^2, t_m=log m (m>=2): the independent rate-1 death clocks
    give P(tau_{N_m}>t_m)=1-(1-1/m)^{m^2}.  The residual (1-1/m)^{m^2} is at
    most 2^{-m} by an elementary Bernoulli bound, so the probability tends to
    1.  The initial law is N-dependent full occupancy.  For each finite m the
    finite-rate embedded jump chain has event-indexed extinction time
    T_{N_m}=N_m deterministically; the countably infinite limit has no jump
    chain (q(x)=infinity, no first jump).
    """
    rows: List[Dict[str, object]] = []
    all_bound = True
    probs: List[Fraction] = []
    for m in m_values:
        m = int(m)
        if m < 2:
            raise ValueError("m >= 2 for the nontrivial L2 witness")
        N = m * m
        residual = Fraction(m - 1, m) ** N
        prob = Fraction(1) - residual
        bound = Fraction(1, 2 ** m)
        holds = residual <= bound
        all_bound = all_bound and holds
        probs.append(prob)
        rows.append({
            "m": m,
            "N_m": N,
            "t_m": f"log {m}",
            "P_tau_Nm_gt_t_m": str(prob),
            "residual_all_dead_by_t_m": str(residual),
            "rigorous_residual_bound_2_to_minus_m": str(bound),
            "residual_le_bound": holds,
        })
    increasing = all(probs[i] < probs[i + 1] for i in range(len(probs) - 1))
    return {
        "definition": PERSISTENCE_DEFINITIONS["L2"],
        "sequence": "N_m=m^2, t_m=log m",
        "initial_law": (
            "N-dependent full occupancy: all N sites active at time 0, "
            "independent rate-1 death clocks, no repair"
        ),
        "m_values": [int(m) for m in m_values],
        "rows": rows,
        "all_residual_le_2_to_minus_m": all_bound,
        "probabilities_strictly_increasing": increasing,
        "limit": "1",
        "L2_satisfied": all_bound and increasing,
        "event_indexed_finite_T_N": (
            "T_N=N=m^2 deterministically for each finite m "
            "(finite-rate embedded jump chain)"
        ),
        "event_indexed_L2_satisfied": True,
        "event_indexed_witness_horizon": (
            "h_N=N-1 (h_N->infinity and P(T_N>h_N)=1 for all N>=2)"
        ),
        "event_indexed_infinite_limit": (
            "undefined: q(x)=infinity and no first jump"
        ),
        "bound_proof": (
            "For m>=2, Bernoulli gives (1+1/(m-1))^{m-1} >= 2, so "
            "((m-1)/m)^{m-1} <= 1/2 and (1-1/m)^m <= 1/2.  Raising to the m-th "
            "power gives (1-1/m)^{m^2} <= 2^{-m} -> 0, hence "
            "P(tau_{N_m}>log m)=1-(1-1/m)^{m^2} -> 1."
        ),
    }


def single_seed_markov_scaling_witness(
    lam: Fraction = Fraction(2),
    N_values: Sequence[int] = (1, 2, 3, 4, 5, 6, 7, 8),
) -> Dict[str, object]:
    """Exact Markov-inequality witness for the growing horizon t_N=4^N at lam=2.

    The finite-capacity lifetime formula gives E_1^N[tau]=(lam^N-1)/(lam-1);
    at lam=2 this is 2^N-1.  Taking t_N=4^N, Markov's inequality gives
    P_N(tau_N>4^N) <= (2^N-1)/4^N -> 0 (and the bound is <= 2^{-N}).
    Hence P_N(tau_N>t_N) does NOT converge to p_1=2/3 for every sequence
    t_N->infinity: the limsup bound 2/3 is an upper bound only, and the
    scaling can force the limit to 0.
    """
    lam = Fraction(lam)
    if lam != 2:
        raise ValueError("the exact t_N=4^N witness is stated for lam=2")
    rows: List[Dict[str, object]] = []
    bounds: List[Fraction] = []
    for N in N_values:
        N = int(N)
        if N < 1:
            raise ValueError("N >= 1")
        E_tau = interval_expected_time_finite(lam, N)
        t_N = 4 ** N
        bound = E_tau / t_N
        bounds.append(bound)
        rows.append({
            "N": N,
            "t_N": str(t_N),
            "E_tau_N": str(E_tau),
            "markov_bound": str(bound),
            "bound_le_2_to_minus_N": bound <= Fraction(1, 2 ** N),
        })
    decreasing = all(bounds[i + 1] < bounds[i] for i in range(len(bounds) - 1))
    return {
        "lam": "2",
        "t_N_formula": "4^N",
        "E_tau_N_formula": "2^N - 1",
        "markov_inequality": (
            "P_N(tau_N>4^N) <= E_1^N[tau_N]/4^N = (2^N-1)/4^N"
        ),
        "rows": rows,
        "strictly_decreasing": decreasing,
        "last_N": int(N_values[-1]) if N_values else None,
        "last_markov_bound": str(bounds[-1]) if bounds else None,
        "limit": "0",
        "bound_le_2_to_minus_N_all": all(
            row["bound_le_2_to_minus_N"] for row in rows
        ),
        "shows_not_universal_convergence_to_2_over_3": (
            decreasing and bool(bounds) and bounds[-1] <= Fraction(1, 2 ** len(bounds))
        ),
    }


SINGLE_SEED_GROWING_HORIZON_CLAIM = (
    "From the single seed k=1, (L2) in either form "
    "(P(T_N>h_N)->1 or P(tau_N>t_N)->1) is FALSE and strict (L2)->1 fails: "
    "first-event death has probability 1/5 at lambda=2, giving "
    "P_N(T>h)<=4/5 for all h>=1.  For any sequence t_N->infinity, "
    "P_N(tau_N>t_N) <= P_inf(tau_inf>t_N) -> p_1=2/3, so "
    "limsup_N P_N(tau_N>t_N) <= 2/3 (upper bound, NOT convergence to 2/3).  "
    "Depending on scaling the limit can tend to 0: t_N=4^N gives by Markov "
    "P_N(tau_N>4^N) <= (2^N-1)/4^N -> 0.  The positive-probability diagonal "
    "limit 2/3 is an existence statement for a specially chosen diagonal "
    "sequence (T_j large then N_j large), not universal convergence.  "
    "Positive persistence is still exact: fixed-horizon limits equal "
    "P_inf(tau>t)>0 for t>0, and the infinite-line survival probability is "
    "P_inf(tau=inf)=2/3.  The diagonal result has limit p_1<1 and is NOT "
    "(L2); the model does NOT realize (L2)->1 from a single seed."
)


def single_seed_growing_horizon_correction() -> Dict[str, object]:
    """Structured corrected single-seed growing-horizon record (blocker 1)."""
    return {
        "claim": SINGLE_SEED_GROWING_HORIZON_CLAIM,
        "limsup_bound_statement": (
            "for any sequence t_N->infinity, P_N(tau_N>t_N) <= "
            "P_inf(tau_inf>t_N) -> p_1=2/3, so limsup_N P_N(tau_N>t_N) <= "
            "2/3 (upper bound, NOT convergence to 2/3)"
        ),
        "limsup_bound_is_upper_bound_only": True,
        "limsup_bound_convergence_claimed": False,
        "universal_convergence_to_2_over_3": False,
        "zero_limit_scaling_counterexample": (
            "t_N=4^N gives by Markov P_N(tau_N>4^N) <= (2^N-1)/4^N -> 0"
        ),
        "diagonal_limit_existence_only": True,
        "diagonal_limit_statement": (
            "the positive-probability diagonal limit 2/3 is an existence "
            "statement for a specially chosen diagonal sequence (T_j large "
            "then N_j large), not universal convergence"
        ),
        "strict_L2_to_1_fails": True,
        "markov_t_N_4_pow_N_witness": single_seed_markov_scaling_witness(),
    }


def l2_single_seed_interval_refutation() -> Dict[str, object]:
    """Exact refutation of (L2) for the single-seed interval colony at lam=2.

    First-event boundary damage has probability 1/5 for every cap N>1 (and 1
    for N=1), so event-indexed P_N(T_N>h)<=4/5 for all h>=1.  Coupling the
    cap-N process to the infinite line gives, for any sequence
    t_N->infinity, P_N(tau_N>t_N) <= P_inf(tau_inf>t_N) -> p_1=2/3, hence
    limsup_N P_N(tau_N>t_N) <= p_1=2/3<1.  This is an upper bound only, NOT
    convergence to 2/3: t_N=4^N gives by Markov
    P_N(tau_N>4^N) <= (2^N-1)/4^N -> 0.  The positive-probability diagonal
    limit p_1 is an existence statement for a specially chosen diagonal
    sequence (T_j large then N_j large), not universal convergence, and is
    NOT (L2).
    """
    lam = Fraction(2)
    p1 = interval_survival_prob(lam)
    first_death = interval_first_event_death_probability(lam)
    first_survival = Fraction(1) - first_death
    by_cap = {
        str(N): str(interval_first_event_death_probability(lam, N))
        for N in (1, 2, 3, 4)
    }
    corr = single_seed_growing_horizon_correction()
    return {
        "definition": PERSISTENCE_DEFINITIONS["L2"],
        "lam": str(lam),
        "p1": str(p1),
        "first_event_death_probability_by_capacity": by_cap,
        "first_event_death_probability_N_gt_1": str(first_death),
        "first_event_survival_at_h1": str(first_survival),
        "P_N_T_gt_h_upper_bound_for_h_ge_1_and_N_gt_1": str(first_survival),
        "event_indexed_bound_reason": (
            "survival past h>=1 requires the first event to be a birth; "
            "P(first event birth)=4/5 for N>1 and N=1 has T_1=1 so P=0"
        ),
        "continuous_time_upper_bound": (
            "P_N(tau_N>t) <= 4/5 + (1/5)e^{-5t} for every t>=0 "
            "(total exit rate from k=1 is 5)"
        ),
        "coupling_limsup_bound": str(p1),
        "limsup_bound_is_upper_bound_only": corr["limsup_bound_is_upper_bound_only"],
        "limsup_bound_convergence_claimed": corr["limsup_bound_convergence_claimed"],
        "universal_convergence_to_2_over_3": corr["universal_convergence_to_2_over_3"],
        "limsup_bound_statement": corr["limsup_bound_statement"],
        "zero_limit_scaling_counterexample": corr["zero_limit_scaling_counterexample"],
        "diagonal_limit_existence_only": corr["diagonal_limit_existence_only"],
        "diagonal_limit_statement": corr["diagonal_limit_statement"],
        "strict_L2_to_1_fails": corr["strict_L2_to_1_fails"],
        "markov_t_N_4_pow_N_witness": corr["markov_t_N_4_pow_N_witness"],
        "limsup_bound_strictly_below_1": p1 < 1,
        "diagonal_positive_probability_limit": str(p1),
        "diagonal_limit_equals_1": p1 == 1,
        "diagonal_is_L2": p1 == 1,
        "L2_satisfied": False,
        "reason": (
            "L2 requires P(...)->1.  At lambda=2 first-event death is 1/5 for "
            "every N>1, giving P_N(T_N>h)<=4/5 for every h>=1.  For any "
            "sequence t_N->infinity, coupling gives "
            "P_N(tau_N>t_N)<=P_inf(tau_inf>t_N)->p_1=2/3, so "
            "limsup_N P_N(tau_N>t_N)<=2/3 (upper bound, NOT convergence to "
            "2/3); t_N=4^N gives the zero-limit counterexample "
            "P_N(tau_N>4^N)<=(2^N-1)/4^N->0.  The positive-probability "
            "diagonal limit p_1=2/3 is an existence statement for a "
            "specially chosen diagonal sequence, not universal convergence, "
            "and is NOT (L2)."
        ),
    }
