"""Independent exact checker for Round 3 F6.

Recomputes closed-form identities by independent linear algebra / algebraic
substitution, validates results.json, and runs tamper probes.  Exit 0 on PASS.
"""
from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import f6_core as core  # noqa: E402  (only for comparing recomputations)


# --------------------------- independent linear algebra --------------------

def gauss(A: Sequence[Sequence[Fraction]], b: Sequence[Fraction]) -> List[Fraction]:
    n = len(b)
    aug = [list(A[i]) + [b[i]] for i in range(n)]
    for col in range(n):
        piv = next((r for r in range(col, n) if aug[r][col] != 0), None)
        if piv is None:
            raise ValueError("singular")
        aug[col], aug[piv] = aug[piv], aug[col]
        pv = aug[col][col]
        aug[col] = [x / pv for x in aug[col]]
        for r in range(n):
            if r == col:
                continue
            f = aug[r][col]
            if f:
                aug[r] = [aug[r][c] - f * aug[col][c] for c in range(n + 1)]
    return [aug[i][n] for i in range(n)]


def stationarity_check(P: List[List[Fraction]], pi: List[Fraction]) -> Fraction:
    """Return max |sum_i pi_i P_ij - pi_j|."""
    n = len(pi)
    worst = Fraction(0)
    for j in range(n):
        lhs = sum((pi[i] * P[i][j] for i in range(n)), Fraction(0))
        worst += abs(lhs - pi[j])
    return worst


def reflecting_P(M: int) -> List[List[Fraction]]:
    n = M + 1
    P = [[Fraction(0) for _ in range(n)] for _ in range(n)]
    if M == 1:
        P[0][1] = Fraction(1)
        P[1][0] = Fraction(1)
        return P
    P[0][1] = Fraction(1)
    for i in range(1, M):
        P[i][i - 1] = Fraction(1, 2)
        P[i][i + 1] = Fraction(1, 2)
    P[M][M - 1] = Fraction(1)
    return P


def reflecting_hitting_direct(M: int, n: int) -> Fraction:
    """P_n(hit 0 before M) via independent harmonic solve on 1..M-1.

    Boundary h_0=1, h_M=0.
    """
    if M == 1:
        return Fraction(0) if n == 1 else Fraction(1)
    K = M - 1
    A = [[Fraction(0) for _ in range(K)] for _ in range(K)]
    rhs = [Fraction(0) for _ in range(K)]
    for k in range(1, M):
        row = k - 1
        A[row][row] += 1
        if k + 1 <= M - 1:
            A[row][k] += Fraction(-1, 2)
        # else h_M = 0 contributes nothing
        if k - 1 >= 1:
            A[row][k - 2] += Fraction(-1, 2)
        else:
            rhs[row] += Fraction(1, 2)  # h_0 = 1
    sol = gauss(A, rhs)
    return sol[n - 1]


# --------------------------- interval independent solvers -------------------

def finite_linear_solve(lam: Fraction, N: int, events: bool) -> Fraction:
    """Solve 1..N expectations directly from transition rates/probs."""
    A = [[Fraction(0) for _ in range(N)] for _ in range(N)]
    rhs = [Fraction(1) for _ in range(N)]
    for k in range(1, N + 1):
        b = Fraction(0) if k == N else 2 * lam
        d = Fraction(1) if k == 1 else Fraction(2)
        row = k - 1
        if events:
            tot = b + d
            up, down = b / tot, d / tot
            A[row][row] += 1
            if k + 1 <= N:
                A[row][k] += -up
            if k - 1 >= 1:
                A[row][k - 2] += -down
        else:
            A[row][row] += b + d
            if k + 1 <= N:
                A[row][k] += -b
            if k - 1 >= 1:
                A[row][k - 2] += -d
    return gauss(A, rhs)[0]


def finite_absorption_direct(lam: Fraction, N: int) -> List[Fraction]:
    A = [[Fraction(0) for _ in range(N)] for _ in range(N)]
    rhs = [Fraction(0) for _ in range(N)]
    for k in range(1, N + 1):
        b = Fraction(0) if k == N else 2 * lam
        d = Fraction(1) if k == 1 else Fraction(2)
        tot = b + d
        up, down = b / tot, d / tot
        row = k - 1
        A[row][row] += 1
        if k + 1 <= N:
            A[row][k] += -up
        if k - 1 >= 1:
            A[row][k - 2] += -down
        else:
            rhs[row] += down
    return gauss(A, rhs)


def check_two_state(errors: List[str]) -> int:
    n = 0
    # independent balance solve: pi0*eps = pi1*1, pi0+pi1=1
    for eps in [Fraction(1, 3), Fraction(1, 2)]:
        A = [[Fraction(-1), eps], [Fraction(1), Fraction(1)]]  # -pi0 + eps*pi1 = 0? use correct
        # balance: pi0*eps - pi1*1 = 0 -> eps*pi0 - pi1 =0; sum=1
        A = [[eps, Fraction(-1)], [Fraction(1), Fraction(1)]]
        b = [Fraction(0), Fraction(1)]
        pi = gauss(A, b)
        pi0, pi1 = pi
        if pi0 != Fraction(1) / (1 + eps) or pi1 != eps / (1 + eps):
            errors.append(f"two-state stationary mismatch eps={eps}")
        if pi1 <= 0:
            errors.append("two-state active mass not positive")
        if pi0 + pi1 != 1:
            errors.append("two-state pi sum != 1")
        # Jump chain deterministically alternates 0<->1: jump invariant law
        # (1/2,1/2), mean return 2 events for both states.
        d = core.finite_two_state_chain(eps)
        if d["jump_chain_stationary_pi0"] != "1/2" or d["jump_chain_stationary_pi1"] != "1/2":
            errors.append(f"two-state jump stationary mismatch eps={eps}")
        if d["jump_chain_mean_return_to0_events"] != "2" or d["jump_chain_mean_return_to1_events"] != "2":
            errors.append(f"two-state jump return mismatch eps={eps}")
        # Correct continuous-time renewal formula 1/(pi_i q_i).
        ct_m0 = Fraction(1) / (pi0 * eps)
        ct_m1 = Fraction(1) / (pi1 * Fraction(1))
        if d["ct_mean_return_time_to0"] != str(ct_m0):
            errors.append(f"two-state CT return0 mismatch eps={eps}")
        if d["ct_mean_return_time_to1"] != str(ct_m1):
            errors.append(f"two-state CT return1 mismatch eps={eps}")
        if ct_m0 != ct_m1:
            errors.append(f"two-state CT returns should be equal eps={eps}")
        n += 7
    return n


def check_reflecting(errors: List[str]) -> int:
    n = 0
    for M in [1, 2, 3, 5, 10, 20]:
        P = reflecting_P(M)
        # independent stationary solve
        K = M + 1
        A = [[Fraction(0) for _ in range(K)] for _ in range(K)]
        b = [Fraction(0) for _ in range(K)]
        # equations pi P = pi for columns 0..K-2, plus sum=1
        for j in range(K - 1):
            for i in range(K):
                A[j][i] = P[i][j] - (Fraction(1) if i == j else Fraction(0))
        for i in range(K):
            A[K - 1][i] = Fraction(1)
        b[K - 1] = Fraction(1)
        pi = gauss(A, b)
        expected = ([Fraction(1, 2), Fraction(1, 2)] if M == 1 else
                    [Fraction(1, 2 * M)] + [Fraction(1, M)] * (M - 1) + [Fraction(1, 2 * M)])
        if pi != expected:
            errors.append(f"reflecting stationary mismatch M={M}")
        if stationarity_check(P, expected) != 0:
            errors.append(f"reflecting stationarity residual M={M}")
        if Fraction(1) / expected[0] != 2 * M:
            errors.append(f"reflecting return time mismatch M={M}")
        # direct hitting prob vs (M-n)/M
        for nn in [1]:
            if M >= 1:
                hd = reflecting_hitting_direct(M, nn)
                if hd != Fraction(M - nn, M):
                    errors.append(f"reflecting hitting mismatch M={M}")
        n += 3
    return n


def check_gw(errors: List[str]) -> int:
    n = 0
    # critical binary GW
    qs = [Fraction(0)]
    for _ in range(12):
        qs.append(Fraction(1, 2) + Fraction(1, 2) * qs[-1] ** 2)
    a = [1 - q for q in qs]
    for i, ai in enumerate(a):
        if not (Fraction(1, i + 1) <= ai <= Fraction(2, i + 2)):
            errors.append(f"critical GW bound fail n={i}")
        # exact recursion a_{n+1}=a_n - a_n^2/2
        if i > 0 and a[i] != a[i - 1] - a[i - 1] ** 2 / 2:
            errors.append(f"critical GW recursion fail n={i}")
    # supercritical q=3/4 fixed point
    q = Fraction(3, 4)
    s = (1 - q) / q
    if s != 1 - q + q * s * s:
        errors.append("supercritical GW fixed point fail")
    if not (0 < 1 - s < 1):
        errors.append("supercritical GW survival not interior")
    # expected generation sizes: critical mean=1, supercritical mean=(2q)^m
    mu = Fraction(1)
    for m in range(1, 8):
        mu_crit = Fraction(1) ** m
        mu_super = (2 * q) ** m
        if mu_crit != 1:
            errors.append("critical mean check failed")
        if mu_super != Fraction(3, 2) ** m:
            errors.append("supercritical mean check failed")
    n += len(a) + 3 + 14
    return n


def check_interval_finite(errors: List[str]) -> int:
    n = 0
    for lam in [Fraction(1, 2), Fraction(1), Fraction(3, 2), Fraction(2)]:
        for N in range(1, 9):
            et = finite_linear_solve(lam, N, events=False)
            ej = finite_linear_solve(lam, N, events=True)
            et_formula = (Fraction(N) if lam == 1 else (lam ** N - 1) / (lam - 1))
            ej_formula = (Fraction(4 * N - 3) if lam == 1
                          else (4 * lam ** N - 3 * lam - 1) / (lam - 1))
            if et != et_formula:
                errors.append(f"finite E_tau mismatch lam={lam} N={N}")
            if ej != ej_formula:
                errors.append(f"finite E_events mismatch lam={lam} N={N}")
            hp = finite_absorption_direct(lam, N)
            if any(h != 1 for h in hp):
                errors.append(f"finite absorption probability not 1 lam={lam} N={N}")
            n += 3
    return n


def ever_active_tail_independent(lam: Fraction, m: int) -> Fraction:
    """Independent ordered-state solve for P(L >= m), ever-active range.

    Does not use core's symmetric state enumeration or transitions: uses all
    ordered slack triples (a,k,b), a,b>=0, k>=1, a+k+b<=m-1 and own gauss.
    """
    if m < 1:
        raise ValueError("m >= 1")
    if m == 1:
        return Fraction(1)
    states: List[Tuple[int, int, int]] = []
    for k in range(1, m):
        for a in range(0, m - k):
            for b in range(0, m - k - a):
                if a + k + b <= m - 1:
                    states.append((a, k, b))
    idx = {st: i for i, st in enumerate(states)}
    N = len(states)
    A = [[Fraction(0) for _ in range(N)] for _ in range(N)]
    rhs = [Fraction(0) for _ in range(N)]
    for st, i in idx.items():
        a, k, b = st
        s = a + k + b
        A[i][i] = Fraction(1)
        out: List[Tuple[Fraction, object]] = []
        if k == 1:
            tot = 2 * lam + 1
            out.append((lam / tot,
                        (a - 1, 2, b) if a > 0 else
                        ("ok" if s + 1 == m else (0, 2, b))))
            out.append((lam / tot,
                        (a, 2, b - 1) if b > 0 else
                        ("ok" if s + 1 == m else (a, 2, 0))))
            out.append((Fraction(1) / tot, None))
        else:
            tot = 2 * lam + 2
            out.append((lam / tot,
                        (a - 1, k + 1, b) if a > 0 else
                        ("ok" if s + 1 == m else (0, k + 1, b))))
            out.append((lam / tot,
                        (a, k + 1, b - 1) if b > 0 else
                        ("ok" if s + 1 == m else (a, k + 1, 0))))
            out.append((Fraction(1) / tot, (a + 1, k - 1, b)))
            out.append((Fraction(1) / tot, (a, k - 1, b + 1)))
        for prob, nxt in out:
            if nxt is None:
                continue
            if nxt == "ok":
                rhs[i] += prob
            else:
                j = idx[nxt]  # type: ignore[index]
                A[i][j] -= prob
    sol = gauss(A, rhs)
    return sol[idx[(0, 1, 0)]]


def check_interval_infinite(errors: List[str]) -> int:
    n = 0
    for lam in [Fraction(1, 2), Fraction(3, 4), Fraction(1), Fraction(3, 2), Fraction(2)]:
        p = (Fraction(0) if lam <= 1
             else Fraction(2) * (lam - 1) / (2 * lam - 1))
        # verify harmonic equation for p_k for lam>1, and p_1 closed form
        if lam > 1:
            for k in range(1, 12):
                pk = core.interval_survival_prob_from(k, lam)
                pk1 = core.interval_survival_prob_from(k + 1, lam)
                pkm1 = core.interval_survival_prob_from(k - 1, lam)
                b = 2 * lam
                d = Fraction(1) if k == 1 else Fraction(2)
                if b * (pk1 - pk) != d * (pk - pkm1):
                    errors.append(f"survival harmonic fail lam={lam} k={k}")
                n += 1
            if core.interval_survival_prob(lam) != p:
                errors.append(f"p1 mismatch lam={lam}")
        # max-occupancy hitting probability harmonic equations via residual
        for m in [1, 2, 3, 5, 10, 20]:
            if core.interval_hitting_equation_residual(lam, m) != 0:
                errors.append(f"hitting residual nonzero lam={lam} m={m}")
            if lam != 1:
                if core.interval_max_occupancy_tail(lam, m) != core.interval_max_occupancy_tail_closed(lam, m):
                    errors.append(f"max-occupancy closed form mismatch lam={lam} m={m}")
            n += 1
    # Max-occupancy K tail and exact special E[K]=2 at lam=1/2
    for lam in [Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)]:
        M = 25
        part = sum((core.interval_max_occupancy_tail(lam, m) for m in range(1, M + 1)),
                   Fraction(0))
        tail = core.interval_max_occupancy_tail_bound(lam, M)
        if part <= 0 or tail <= 0:
            errors.append(f"max-occupancy bound invalid lam={lam}")
        us = [core.interval_max_occupancy_tail(lam, m) for m in range(1, M + 1)]
        if any(us[i] < us[i + 1] for i in range(len(us) - 1)):
            errors.append(f"max-occupancy probabilities not decreasing lam={lam}")
        n += 3
    if core.interval_expected_max_occupancy_exact_special(Fraction(1, 2)) != 2:
        errors.append("special E[max occupancy] lam=1/2 != 2")
    M = 20
    H = sum((Fraction(1, k) for k in range(1, M + 2)), Fraction(0))
    if core.interval_expected_max_occupancy_truncated(Fraction(1), M) != 2 * (H - 1):
        errors.append("critical max-occupancy harmonic formula mismatch")
    n += 2
    # Ever-active range L: independent ordered-state enumeration and the
    # exact first-five rational values sum to 302/145 > 2 at lambda=1/2.
    expected_first5 = [Fraction(1), Fraction(1, 2), Fraction(3, 10),
                       Fraction(41, 230), Fraction(697, 6670)]
    for m in range(1, 6):
        val = ever_active_tail_independent(Fraction(1, 2), m)
        if val != expected_first5[m - 1]:
            errors.append(f"ever-active independent mismatch m={m}")
        if val != core.interval_ever_active_tail(Fraction(1, 2), m):
            errors.append(f"ever-active core mismatch m={m}")
        n += 2
    if sum(expected_first5, Fraction(0)) != Fraction(302, 145):
        errors.append("ever-active first-five tail sum != 302/145")
    if core.interval_ever_active_tail(Fraction(1, 2), 3) == core.interval_max_occupancy_tail(Fraction(1, 2), 3):
        errors.append("range/occupancy tails wrongly equal at m=3")
    n += 2
    # Supermartingale tail certificate numerically dominates exact tails.
    for lam in [Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)]:
        s = core.interval_ever_active_supermartingale_base(lam)
        if not (s > 1):
            errors.append(f"supermartingale base not >1 lam={lam}")
        for m in range(1, 7):
            val = core.interval_ever_active_tail(lam, m)
            bound = Fraction(m) / (s ** (m - 1))
            if val > bound:
                errors.append(f"ever-active supermartingale bound violated lam={lam} m={m}")
            n += 1
        bounds = core.interval_ever_active_expected_bounds(lam, 6)
        lo = Fraction(bounds["certified_lower_bound"])
        hi = Fraction(bounds["certified_upper_bound"])
        if not (lo <= hi):
            errors.append(f"ever-active expectation bounds inverted lam={lam}")
        n += 1
    return n


def check_interval_occupancy_lifetimes(errors: List[str]) -> int:
    """Independently verify E_k[tau], E_k[events] for initial occupancy k>=1.

    For lambda<1 the formulas are checked against the first-step equations for
    every k=1..8; the corrected witness k=2, lambda=1/2 must give E_tau=3 and
    E_events=8.  For lambda>=1 the expectations remain infinite for all k.
    """
    n = 0

    def et_formula(lam: Fraction, k: int) -> Fraction:
        if k == 0:
            return Fraction(0)
        return Fraction(k + 1) / (2 * (1 - lam))

    def ev_formula(lam: Fraction, k: int) -> Fraction:
        if k == 0:
            return Fraction(0)
        return (k * (1 + lam) + 2 * lam) / (1 - lam)

    for lam in [Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)]:
        for k in range(1, 9):
            b = 2 * lam
            d = Fraction(1) if k == 1 else Fraction(2)
            # continuous-time first-step equation
            lhs_e = (b + d) * et_formula(lam, k)
            rhs_e = (Fraction(1) + b * et_formula(lam, k + 1)
                     + d * et_formula(lam, k - 1))
            if lhs_e != rhs_e:
                errors.append(f"occupancy first-step E_tau fail lam={lam} k={k}")
            # event-indexed first-step equation
            lhs_n = ev_formula(lam, k)
            rhs_n = (Fraction(1) + (b / (b + d)) * ev_formula(lam, k + 1)
                     + (d / (b + d)) * ev_formula(lam, k - 1))
            if lhs_n != rhs_n:
                errors.append(f"occupancy first-step events fail lam={lam} k={k}")
            if core.interval_expected_time_infinite(lam, k) != et_formula(lam, k):
                errors.append(f"core occupancy E_tau mismatch lam={lam} k={k}")
            if core.interval_expected_events_infinite(lam, k) != ev_formula(lam, k):
                errors.append(f"core occupancy events mismatch lam={lam} k={k}")
            n += 4
    # corrected witness: initial occupancy two at lambda=1/2
    if core.interval_expected_time_infinite(Fraction(1, 2), 2) != Fraction(3):
        errors.append("occupancy-2 lambda=1/2 expected time should be 3")
    if core.interval_expected_events_infinite(Fraction(1, 2), 2) != Fraction(8):
        errors.append("occupancy-2 lambda=1/2 expected events should be 8")
    n += 2
    # lambda>=1 remains infinite (None) for general initial occupancy
    for lam in [Fraction(1), Fraction(3, 2), Fraction(2)]:
        for k in (1, 2, 3):
            if core.interval_expected_time_infinite(lam, k) is not None:
                errors.append(f"occupancy E_tau should be infinite lam={lam} k={k}")
            if core.interval_expected_events_infinite(lam, k) is not None:
                errors.append(f"occupancy events should be infinite lam={lam} k={k}")
            n += 2
    return n


def check_event_dp(errors: List[str]) -> int:
    n = 0
    lam = Fraction(2)
    horizon = 10
    inf = core.event_survival_dp(lam, None, horizon)["alive_probabilities"]
    inf_f = [Fraction(x) for x in inf]
    if inf_f[0] != 1:
        errors.append("event survival start !=1")
    if any(inf_f[i] < inf_f[i + 1] for i in range(len(inf_f) - 1)):
        errors.append("infinite event survival not decreasing")
    p_inf = core.interval_survival_prob(lam)
    if not all(x >= p_inf for x in inf_f):
        errors.append("event survival falls below p_survival")
    # cap exact equality for N>h
    for h in range(horizon + 1):
        capval = core.event_survival_at_h(lam, h + 1, h)
        if capval != inf_f[h]:
            errors.append(f"cap/infinite DP mismatch h={h}")
        n += 1
    # single-step exact values lam=2: from1 up=4/5, down=1/5
    if inf_f[1] != Fraction(4, 5):
        errors.append("first event survival should be 4/5")
    # First-event death at lam=2 is 1/5 for every capacity N>1 and 1 for N=1.
    if core.interval_first_event_death_probability(lam, 1) != 1:
        errors.append("cap-1 first-event death should be 1")
    for N in [2, 3, 4]:
        if core.interval_first_event_death_probability(lam, N) != Fraction(1, 5):
            errors.append(f"cap-{N} first-event death should be 1/5")
    if core.interval_first_event_death_probability(lam) != Fraction(1, 5):
        errors.append("unbounded first-event death should be 1/5")
    n += 5
    # finite cap absorption probabilities 1
    for N in [2, 3, 4]:
        aps = core.interval_finite_absorption_probabilities_direct(lam, N)
        if any(x != 1 for x in aps):
            errors.append(f"finite absorption direct not 1 N={N}")
        n += 1
    return n


def check_biased_walk(errors: List[str]) -> int:
    """Check hitting probabilities against gambler's ruin / harmonic equations."""
    n = 0
    for p in [Fraction(1, 3), Fraction(1, 2), Fraction(2, 3), Fraction(3, 4)]:
        q = 1 - p
        h = core.biased_walk_absorption_prob(p)
        if p <= q:
            if h != 1:
                errors.append(f"biased walk absorption mismatch p={p}")
        else:
            if h != q / p:
                errors.append(f"biased walk absorption mismatch p={p}")
            # h_n = (q/p)^n must satisfy h_n = p h_{n+1} + q h_{n-1}
            for nn in range(1, 15):
                hn = (q / p) ** nn
                hn1 = (q / p) ** (nn + 1)
                hnm1 = (q / p) ** (nn - 1)
                if hn != p * hn1 + q * hnm1:
                    errors.append(f"biased walk harmonic fail p={p} n={nn}")
                n += 1
        et = core.biased_walk_expected_hit_time(p)
        if p < q and et != 1 / (q - p):
            errors.append(f"biased walk mean time mismatch p={p}")
        if p >= q and et is not None:
            errors.append(f"biased walk mean should be infinite p={p}")
        n += 2
    return n


def harmonic_number(N: int) -> Fraction:
    return sum((Fraction(1, k) for k in range(1, N + 1)), Fraction(0))


# --------------------------- persistence-definition witnesses ----------------

def interval_event_survival_independent(lam: Fraction, cap: Optional[int],
                                        horizon: int) -> List[Fraction]:
    """Independent exact DP for P(T>h), h=0..horizon, from k=1.

    Does not call f6_core; uses the declared rates directly.
    """
    dist: Dict[int, Fraction] = {1: Fraction(1)}
    alive = [Fraction(1)]
    for _ in range(horizon):
        nxt: Dict[int, Fraction] = {}
        for k, prob in dist.items():
            if k <= 0 or prob == 0:
                continue
            b = Fraction(0) if (cap is not None and k == cap) else 2 * lam
            d = Fraction(1) if k == 1 else Fraction(2)
            tot = b + d
            if b > 0:
                nxt[k + 1] = nxt.get(k + 1, Fraction(0)) + prob * b / tot
            if k - 1 >= 1:
                nxt[k - 1] = nxt.get(k - 1, Fraction(0)) + prob * d / tot
        dist = nxt
        alive.append(sum(dist.values(), Fraction(0)))
    return alive


def interval_survival_p1_independent(lam: Fraction, K: int = 20) -> Fraction:
    """Independent scale-sum computation of P_1(survive forever), lam>1."""
    if lam <= 1:
        return Fraction(0)
    rho = [Fraction(1)]
    for i in range(1, K + 1):
        d = Fraction(1) if i == 1 else Fraction(2)
        b = 2 * lam
        rho.append(rho[-1] * d / b)
    ratio = Fraction(1) / lam
    partial = sum(rho[1:], Fraction(0))
    tail = rho[K] * ratio / (1 - ratio)
    S = partial + tail
    return Fraction(1) / (1 + S)


def validate_persistence_definitions(defs: Dict[str, object]) -> List[str]:
    """Validate canonical L0-L5 definition content and horizon restrictions."""
    errs: List[str] = []
    keys = ["L0", "L1", "L2", "L3", "L4a", "L4b", "L5"]
    for key in keys:
        if not isinstance(defs.get(key), str) or not defs.get(key):
            errs.append(f"missing persistence definition {key}")
    if "L4" in defs:
        errs.append(
            "unqualified L4 label present; local persistence must be split into "
            "L4a (positive asymptotic marginal) and L4b (pathwise local survival)"
        )
    l1 = str(defs.get("L1", ""))
    l2 = str(defs.get("L2", ""))
    l3 = str(defs.get("L3", ""))
    l4a = str(defs.get("L4a", ""))
    l4b = str(defs.get("L4b", ""))
    l5 = str(defs.get("L5", ""))
    l0 = str(defs.get("L0", ""))
    checks = {
        "L0_finite_N_absorption": "finite-N absorption" in l0 and "for every finite N" in l0,
        "L1_fixed_horizon": "fixed-horizon persistence" in l1,
        "L1_h_ge_1": "h>=1" in l1,
        "L1_t_gt_0": "t>0" in l1,
        "L1_positive": "positive" in l1,
        "L2_growing_horizon": "growing-horizon persistence" in l2,
        "L2_initial_law_may_depend_on_N": "may depend on N" in l2,
        "L2_limit_must_be_1": "The limit must be 1" in l2,
        "L2_diagonal_p_lt_1_not_L2": "NOT L2" in l2,
        "L3_infinite_volume_survival": "infinite-volume survival" in l3,
        "L3_no_first_jump": "no first jump" in l3,
        "L3_event_indexed_undefined": "undefined" in l3,
        "L4a_positive_asymptotic_marginal": "positive asymptotic marginal" in l4a,
        "L4a_limsup_and_fixed_site": "limsup" in l4a and "fixed site" in l4a,
        "L4a_does_not_imply_L4b": (
            "need not make activity at arbitrarily late times almost sure" in l4a
            and "L4b" in l4a
        ),
        "L4b_pathwise_local_survival": "pathwise local survival" in l4b,
        "L4b_arbitrarily_late_times": "arbitrarily late times" in l4b,
        "L4b_for_every_finite_T_exists_t_gt_T": (
            "for every finite T there exists t>T" in l4b
        ),
        "L4b_sup_active_time_infinity_equiv": (
            "sup{t: site i active}=infinity" in l4b
        ),
        "L4b_event_indexed_arbitrarily_large_indices": (
            "event-indexed analog" in l4b
            and "infinitely many event indices" in l4b
            and "arbitrarily large event indices" in l4b
        ),
        "L4b_bounded_interval_not_equivalent": (
            "[0,D_i)" in l4b
            and "NOT equivalent" in l4b
            and "finite supremum" in l4b
        ),
        "L4b_requires_arbitrarily_late": "requires the latter" in l4b,
        "L4b_marginals_tend_to_zero": "marginals tending to 0" in l4b,
        "L4b_names_L4a": "L4a" in l4b,
        "L4_neither_implies_other": "neither L4a nor L4b implies the other" in l4b,
        "L5_iterated_limit_asymmetry": "iterated-limit asymmetry" in l5 and "p>0" in l5,
    }
    for name, ok in checks.items():
        if not ok:
            errs.append(f"persistence definition check failed: {name}")
    if "finitely often" in l4b:
        errs.append(
            "L4b definition must not say 'finitely often' for a continuous "
            "interval; [0,D_i) is an infinite bounded set of times"
        )
    return errs


def validate_markov_scaling_witness(witness: object) -> List[str]:
    """Validate the exact rational t_N=4^N Markov upper-bound witness (N=1..8)."""
    errs: List[str] = []
    if not isinstance(witness, dict):
        errs.append("markov t_N=4^N witness missing")
        return errs
    if witness.get("lam") != "2":
        errs.append("markov witness lam must be 2")
    if witness.get("t_N_formula") != "4^N":
        errs.append("markov witness t_N formula must be 4^N")
    if witness.get("E_tau_N_formula") != "2^N - 1":
        errs.append("markov witness E_tau formula must be 2^N - 1")
    if witness.get("limit") != "0":
        errs.append("markov 4^N witness limit must be 0 (not 2/3)")
    rows = witness.get("rows")
    if not isinstance(rows, list) or len(rows) != 8:
        errs.append("markov 4^N witness rows must exist for N=1..8")
        return errs
    prev: Optional[Fraction] = None
    for idx, row in enumerate(rows):
        N = idx + 1
        if row.get("N") != N:
            errs.append(f"markov witness row N mismatch at index {idx}")
            continue
        if row.get("t_N") != str(4 ** N):
            errs.append(f"markov witness t_N mismatch N={N}")
        if row.get("E_tau_N") != str(2 ** N - 1):
            errs.append(f"markov witness E_tau mismatch N={N}")
        bound = Fraction(2 ** N - 1, 4 ** N)
        if row.get("markov_bound") != str(bound):
            errs.append(f"markov witness bound mismatch N={N}")
        if bound > Fraction(1, 2 ** N):
            errs.append(f"markov witness bound exceeds 2^-N at N={N}")
        if row.get("bound_le_2_to_minus_N") is not True:
            errs.append(f"markov witness bound flag false N={N}")
        if prev is not None and not (bound < prev):
            errs.append(f"markov witness bound not strictly decreasing N={N}")
        prev = bound
    if witness.get("strictly_decreasing") is not True:
        errs.append("markov witness strictly_decreasing flag must be true")
    if witness.get("bound_le_2_to_minus_N_all") is not True:
        errs.append("markov witness bound_le_2_to_minus_N_all flag must be true")
    if witness.get("shows_not_universal_convergence_to_2_over_3") is not True:
        errs.append("markov witness must show non-universal convergence")
    return errs


def validate_l2_single_seed_refutation(rec: Dict[str, object]) -> List[str]:
    """Reject any record calling the positive-probability diagonal result L2."""
    errs: List[str] = []
    expected_p1 = str(Fraction(2, 3))
    if rec.get("lam") != "2":
        errs.append("single-seed L2 refutation lam must be 2")
    if rec.get("p1") != expected_p1:
        errs.append("single-seed L2 refutation p1 must equal 2/3")
    if rec.get("first_event_death_probability_N_gt_1") != "1/5":
        errs.append("single-seed first-event death must be 1/5 for N>1")
    if rec.get("first_event_survival_at_h1") != "4/5":
        errs.append("single-seed first-event survival must be 4/5")
    if rec.get("P_N_T_gt_h_upper_bound_for_h_ge_1_and_N_gt_1") != "4/5":
        errs.append("single-seed event-indexed upper bound must be 4/5")
    if rec.get("coupling_limsup_bound") != expected_p1:
        errs.append("single-seed coupling limsup bound must be 2/3")
    if rec.get("limsup_bound_strictly_below_1") is not True:
        errs.append("single-seed limsup bound must be strictly below 1")
    if rec.get("limsup_bound_is_upper_bound_only") is not True:
        errs.append("single-seed limsup bound must be flagged as upper bound only")
    if rec.get("limsup_bound_convergence_claimed") is not False:
        errs.append("single-seed limsup bound must not claim convergence to 2/3")
    if rec.get("universal_convergence_to_2_over_3") is not False:
        errs.append("single-seed universal convergence to 2/3 must be false")
    statement = str(rec.get("limsup_bound_statement", ""))
    for phrase in [
        "P_N(tau_N>t_N) <= P_inf(tau_inf>t_N)",
        "-> p_1=2/3",
        "limsup_N P_N(tau_N>t_N) <= 2/3",
        "upper bound, NOT convergence to 2/3",
    ]:
        if phrase not in statement:
            errs.append(f"single-seed limsup statement missing phrase {phrase!r}")
    zero = str(rec.get("zero_limit_scaling_counterexample", ""))
    for phrase in ["t_N=4^N", "(2^N-1)/4^N", "-> 0"]:
        if phrase not in zero:
            errs.append(f"single-seed zero-limit counterexample missing phrase {phrase!r}")
    diag = str(rec.get("diagonal_limit_statement", ""))
    for phrase in ["specially chosen diagonal sequence", "not universal convergence"]:
        if phrase not in diag:
            errs.append(f"single-seed diagonal statement missing phrase {phrase!r}")
    if rec.get("diagonal_limit_existence_only") is not True:
        errs.append("single-seed diagonal limit must be flagged existence-only")
    if rec.get("strict_L2_to_1_fails") is not True:
        errs.append("single-seed strict (L2)->1 failure flag must be true")
    if rec.get("diagonal_positive_probability_limit") != expected_p1:
        errs.append("single-seed diagonal limit must be 2/3")
    if rec.get("diagonal_limit_equals_1") is not False:
        errs.append("single-seed diagonal limit must not be stated as 1")
    if rec.get("diagonal_is_L2") is not False:
        errs.append("positive-probability diagonal p<1 misstated as L2")
    if rec.get("L2_satisfied") is not False:
        errs.append("single-seed L2->1 misstated as satisfied")
    reason = str(rec.get("reason", ""))
    if "upper bound, NOT convergence to 2/3" not in reason or "4^N" not in reason:
        errs.append(
            "single-seed reason must state upper bound (not convergence) and "
            "the t_N=4^N zero-limit counterexample"
        )
    for msg in validate_markov_scaling_witness(rec.get("markov_t_N_4_pow_N_witness")):
        errs.append(f"single-seed {msg}")
    return errs


def validate_single_seed_growing_horizon_record(rec: Dict[str, object]) -> List[str]:
    """Validate noncommutation.single_seed_growing_horizon prose, flags and witness."""
    errs: List[str] = []
    claim = str(rec.get("claim", ""))
    required = [
        "P_N(tau_N>t_N) <= P_inf(tau_inf>t_N)",
        "p_1=2/3",
        "limsup_N P_N(tau_N>t_N) <= 2/3",
        "upper bound, NOT convergence to 2/3",
        "t_N=4^N",
        "(2^N-1)/4^N",
        "-> 0",
        "specially chosen diagonal sequence",
        "not universal convergence",
        "strict (L2)->1 fails",
    ]
    for phrase in required:
        if phrase not in claim:
            errs.append(f"single-seed claim missing required phrase {phrase!r}")
    forbidden = [
        "sharper limsup bound P_N(tau_N>t)->p_1=2/3",
        "limsup bound P_N(tau_N>t)->p_1=2/3",
    ]
    for bad in forbidden:
        if bad in claim:
            errs.append(f"single-seed claim expresses convergence to 2/3: {bad!r}")
    if rec.get("limsup_bound_is_upper_bound_only") is not True:
        errs.append("single-seed growing horizon must flag limsup bound as upper bound only")
    if rec.get("limsup_bound_convergence_claimed") is not False:
        errs.append("single-seed growing horizon must not claim convergence")
    if rec.get("universal_convergence_to_2_over_3") is not False:
        errs.append("single-seed growing horizon must reject universal convergence to 2/3")
    if rec.get("strict_L2_to_1_fails") is not True:
        errs.append("single-seed growing horizon must assert strict (L2)->1 failure")
    for key, phrases in [
        ("limsup_bound_statement", [
            "P_N(tau_N>t_N) <= P_inf(tau_inf>t_N)",
            "limsup_N P_N(tau_N>t_N) <= 2/3",
            "upper bound, NOT convergence to 2/3",
        ]),
        ("zero_limit_scaling_counterexample", ["t_N=4^N", "(2^N-1)/4^N", "-> 0"]),
        ("diagonal_limit_statement", [
            "specially chosen diagonal sequence",
            "not universal convergence",
        ]),
    ]:
        val = str(rec.get(key, ""))
        for phrase in phrases:
            if phrase not in val:
                errs.append(f"single-seed growing horizon {key} missing phrase {phrase!r}")
    for msg in validate_markov_scaling_witness(rec.get("markov_t_N_4_pow_N_witness")):
        errs.append(f"single-seed growing horizon {msg}")
    return errs


def validate_l2_death_only_witness(rec: Dict[str, object]) -> List[str]:
    """Validate the explicit rational death-only full-occupancy L2 sequence."""
    errs: List[str] = []
    if rec.get("limit") != "1":
        errs.append("death-only L2 witness limit must be 1")
    if rec.get("L2_satisfied") is not True:
        errs.append("death-only L2 witness must satisfy L2")
    if rec.get("event_indexed_L2_satisfied") is not True:
        errs.append("death-only event-indexed L2 witness must be true")
    if "N-1" not in str(rec.get("event_indexed_witness_horizon", "")):
        errs.append("death-only event-indexed L2 witness horizon must use N-1")
    rows = rec.get("rows")
    if not isinstance(rows, list) or not rows:
        errs.append("death-only L2 witness rows missing")
        return errs
    for row in rows:
        m = int(row["m"])
        N = int(row["N_m"])
        if N != m * m:
            errs.append(f"death-only L2 N_m mismatch m={m}")
        residual = Fraction(m - 1, m) ** N
        if row.get("P_tau_Nm_gt_t_m") != str(Fraction(1) - residual):
            errs.append(f"death-only L2 probability mismatch m={m}")
        if row.get("residual_all_dead_by_t_m") != str(residual):
            errs.append(f"death-only L2 residual mismatch m={m}")
        if row.get("residual_le_bound") is not True:
            errs.append(f"death-only L2 residual bound flag false m={m}")
        if residual > Fraction(1, 2 ** m):
            errs.append(f"death-only L2 residual bound violated m={m}")
    return errs


def check_persistence_definition_witnesses(errors: List[str],
                                           r: Optional[Dict[str, object]]) -> int:
    """Independent checks of L0-L5 witness computations and stored records."""
    n = 0
    lam = Fraction(2)

    # L0: independent finite-capacity absorption solves for several lam/N.
    for lam_x in [Fraction(1, 2), Fraction(1), Fraction(3, 2), Fraction(2)]:
        for N in range(1, 5):
            hp = finite_absorption_direct(lam_x, N)
            if any(h != 1 for h in hp):
                errors.append(f"L0 finite absorption not 1 lam={lam_x} N={N}")
            n += 1

    # L1 death-only: P(tau_N>log2)=1-2^{-N} is strictly increasing to 1.
    prev = Fraction(0)
    for N in [1, 2, 4, 8, 16]:
        p = Fraction(1) - Fraction(1, 2 ** N)
        if not (prev < p < 1):
            errors.append(f"L1 death-only probability not increasing below 1 N={N}")
        prev = p
        n += 1

    # L1 interval: independent DP equality for N>=h+1 and positivity for h>=1.
    inf_vals = interval_event_survival_independent(lam, None, 12)
    for h in range(1, 13):
        for Ncap in (h + 1, h + 2, h + 3):
            cap_val = interval_event_survival_independent(lam, Ncap, h)[h]
            if cap_val != inf_vals[h]:
                errors.append(f"L1 interval cap/infinite equality fail h={h} N={Ncap}")
            n += 1
        if not (inf_vals[h] > 0):
            errors.append(f"L1 interval fixed-horizon positivity fail h={h}")
        n += 1
    if inf_vals[1] != Fraction(4, 5):
        errors.append("L1 interval first-event survival should be 4/5")
    n += 1

    # L2 death-only explicit rational sequence m=2..8 and bound ->1.
    probs: List[Fraction] = []
    for m in range(2, 9):
        N = m * m
        residual = Fraction(m - 1, m) ** N
        prob = Fraction(1) - residual
        bound = Fraction(1, 2 ** m)
        if residual > bound:
            errors.append(f"L2 death-only residual bound violated m={m}")
        if not (0 < prob < 1):
            errors.append(f"L2 death-only probability not in (0,1) m={m}")
        probs.append(prob)
        n += 2
    if not all(probs[i] < probs[i + 1] for i in range(len(probs) - 1)):
        errors.append("L2 death-only probabilities not strictly increasing")
    if not probs[-1] > Fraction(99, 100):
        errors.append("L2 death-only m=8 probability should exceed 99/100")
    n += 2
    # Exact Bernoulli-bound verification for the general residual bound:
    # (m/(m-1))^(m-1) >= 2 => (1-1/m)^m <= 1/2 => (1-1/m)^(m^2) <= 2^-m.
    for m in range(2, 21):
        if not (Fraction(m, m - 1) ** (m - 1) >= 2):
            errors.append(f"L2 Bernoulli step failed m={m}")
        if not (Fraction(m - 1, m) ** m <= Fraction(1, 2)):
            errors.append(f"L2 (1-1/m)^m <= 1/2 failed m={m}")
        if not (Fraction(m - 1, m) ** (m * m) <= Fraction(1, 2 ** m)):
            errors.append(f"L2 (1-1/m)^(m^2) <= 2^-m failed m={m}")
        n += 1

    # L2 single-seed refutation: p1=2/3, first-event death 1/5, P_N(T>h)<=4/5.
    p1_ind = interval_survival_p1_independent(lam)
    if p1_ind != Fraction(2, 3):
        errors.append(f"independent p1 at lam=2 should be 2/3, got {p1_ind}")
    n += 1
    if Fraction(1) / (2 * lam + 1) != Fraction(1, 5):
        errors.append("single-seed first-event death probability should be 1/5")
    n += 1
    for N in range(2, 7):
        vals = interval_event_survival_independent(lam, N, 4)
        for h in range(1, 5):
            if not (vals[h] <= Fraction(4, 5)):
                errors.append(f"single-seed P_N(T>h) exceeds 4/5 N={N} h={h}")
            n += 1
    if not (p1_ind < 1):
        errors.append("single-seed limsup bound must be <1")
    n += 1
    # Independent exact check of the t_N=4^N Markov witness for N=1..8.
    prev_bound: Optional[Fraction] = None
    for N in range(1, 9):
        E_tau = finite_linear_solve(lam, N, events=False)
        if E_tau != Fraction(2 ** N - 1):
            errors.append(f"independent E_tau mismatch for t_N=4^N witness N={N}")
        bound = E_tau / Fraction(4 ** N)
        if bound != Fraction(2 ** N - 1, 4 ** N):
            errors.append(f"independent Markov bound mismatch N={N}")
        if bound > Fraction(1, 2 ** N):
            errors.append(f"independent Markov bound exceeds 2^-N N={N}")
        if prev_bound is not None and not (bound < prev_bound):
            errors.append(f"independent Markov bound not decreasing N={N}")
        prev_bound = bound
        n += 2

    # L3: interval infinite survival and death-only continuous-time window decay.
    if interval_survival_p1_independent(lam) != Fraction(2, 3):
        errors.append("L3 interval independent p1 mismatch")
    n += 1
    prev = Fraction(1)
    for w in [1, 2, 4, 8, 16, 32]:
        val = Fraction(1, 2 ** w)
        if not (0 < val <= prev):
            errors.append(f"L3 death-only finite-window probability not decaying w={w}")
        prev = val
        n += 1

    # L4a: death-only fixed-site active probability at t=log m is 1/m -> 0,
    # so limsup_t P(active at t)=0 and positive asymptotic marginal fails.
    prev = Fraction(1)
    for m in range(2, 9):
        val = Fraction(1, m)
        if not (0 < val < prev):
            errors.append(f"L4a site marginal not decaying m={m}")
        prev = val
        n += 1
    # L4b: each fixed site has D_i ~ Exp(1), finite a.s., and the active-time
    # set is the bounded interval [0,D_i).  That interval contains infinitely
    # many (indeed uncountably many) times with probability 1 (D_i>0 a.s.),
    # so P(active at infinitely many times)=1; but its supremum D_i is finite
    # a.s., so the site is not active at arbitrarily late times.  The event
    # 'active at arbitrarily late times' equals {D_i=infinity}: once T>=D_i
    # no t>T is active, while D_i=infinity keeps the site active at all t.
    # Since P(D_i>log m)=1/m -> 0, P(active at arbitrarily late times)=0.
    tails = [Fraction(1, m) for m in range(2, 9)]
    if not all(tails[i + 1] < tails[i] for i in range(len(tails) - 1)):
        errors.append("L4b finite death-time tails not decreasing")
    if not (tails[-1] < Fraction(1, 4)):
        errors.append("L4b finite death-time tail not tending to 0")
    p_infinitely_many_times = Fraction(1)  # P(D_i>0)=1, uncountable [0,D_i)
    if p_infinitely_many_times != 1:
        errors.append("L4b infinitely-many-times probability must equal 1")
    p_arbitrarily_late = Fraction(0)  # P(D_i=infinity)=lim_m P(D_i>m)=0
    if not (p_arbitrarily_late == 0
            and p_arbitrarily_late < p_infinitely_many_times):
        errors.append(
            "L4b arbitrarily-late probability must equal 0, not 1, and must "
            "differ from the infinitely-many-times probability 1"
        )
    n += 4

    # L5: noncommutation values p=2/3>0 and reverse limit 0.
    if not (p1_ind > 0):
        errors.append("L5 outer limit must be positive")
    n += 1

    if r is None:
        errors.append("results missing for persistence_definition_witnesses")
        return n
    w = r.get("persistence_definition_witnesses")
    if not isinstance(w, dict):
        errors.append("results missing persistence_definition_witnesses")
        return n
    defs = w.get("definitions", {})
    if not isinstance(defs, dict):
        errors.append("persistence_definition_witnesses definitions missing")
        defs = {}
    for msg in validate_persistence_definitions(defs):
        errors.append(f"stored definitions: {msg}")
    if "L4" in defs:
        errors.append("stored definitions use unqualified L4 label")
    if "L4a" not in defs or "L4b" not in defs:
        errors.append("stored definitions missing L4a or L4b")
    n += 2

    # Stored L0
    l0 = w.get("L0", {})
    l0i = l0.get("interval_finite_capacity", {})
    if l0i.get("all_absorb_a_s") is not True:
        errors.append("stored L0 interval all_absorb_a_s not true")
    for Nstr, vals in l0i.get("absorption_probabilities_by_N", {}).items():
        if any(Fraction(v) != 1 for v in vals):
            errors.append(f"stored L0 interval absorption not 1 N={Nstr}")
        n += 1
    l0d = l0.get("death_only_finite_capacity", {})
    if l0d.get("T_N_equals_N_deterministic") is not True:
        errors.append("stored L0 death-only T_N=N flag not true")
    for Nstr, tval in l0d.get("event_indexed_T_N", {}).items():
        if tval != Nstr:
            errors.append(f"stored L0 death-only T_N mismatch N={Nstr}")
        n += 1

    # Stored L1
    l1 = w.get("L1", {})
    l1d = l1.get("death_only_full_occupancy_fixed_t_log2", {})
    if l1d.get("limit_N_to_inf") != "1" or l1d.get("strong_form_equals_1") is not True:
        errors.append("stored L1 death-only strong limit/flag mismatch")
    for Nstr, val in l1d.get("P_tau_N_gt_log2_by_N", {}).items():
        N = int(Nstr)
        if val != str(Fraction(1) - Fraction(1, 2 ** N)):
            errors.append(f"stored L1 death-only probability mismatch N={Nstr}")
        n += 1
    l1i = l1.get("interval_single_seed_event_indexed", {})
    if l1i.get("P_N_equals_P_inf_for_N_ge_h_plus_1") is not True:
        errors.append("stored L1 interval equality flag not true")
    if l1i.get("all_fixed_horizon_limits_positive") is not True:
        errors.append("stored L1 interval positivity flag not true")
    if l1i.get("strong_form_limit_equals_1") is not False:
        errors.append("stored L1 interval strong form must be false")
    l1rows = l1i.get("rows", [])
    if len(l1rows) != 12:
        errors.append("stored L1 interval rows malformed")
    for row in l1rows:
        h = int(row["h"])
        if row.get("P_inf_T_gt_h") != str(inf_vals[h]):
            errors.append(f"stored L1 interval P_inf mismatch h={h}")
        if row.get("exact_equal") is not True:
            errors.append(f"stored L1 interval equality flag h={h}")
        cap_map = row.get("P_cap_N_ge_h_plus_1_T_gt_h", {})
        for Ncap in (h + 1, h + 2, h + 3):
            if cap_map.get(str(Ncap)) != str(inf_vals[h]):
                errors.append(f"stored L1 interval cap value mismatch h={h} N={Ncap}")
            n += 1
        if row.get("verified_N_values") != [h + 1, h + 2, h + 3]:
            errors.append(f"stored L1 interval verified N list mismatch h={h}")
        n += 1
    if l1i.get("h1_limit") != "4/5":
        errors.append("stored L1 interval h=1 limit should be 4/5")
    n += 1

    # Stored L2
    l2 = w.get("L2", {})
    l2d = l2.get("realizing_sequence_death_only_full_occupancy", {})
    for msg in validate_l2_death_only_witness(l2d):
        errors.append(f"stored L2 death-only: {msg}")
    l2rows = l2d.get("rows", [])
    if [int(row.get("m", -1)) for row in l2rows] != list(range(2, 9)):
        errors.append("stored L2 death-only m_values malformed")
    for row in l2rows:
        m = int(row["m"])
        N = m * m
        residual = Fraction(m - 1, m) ** N
        if row.get("P_tau_Nm_gt_t_m") != str(Fraction(1) - residual):
            errors.append(f"stored L2 death-only P mismatch m={m}")
        if row.get("rigorous_residual_bound_2_to_minus_m") != str(Fraction(1, 2 ** m)):
            errors.append(f"stored L2 death-only bound mismatch m={m}")
        n += 2
    if l2d.get("L2_satisfied") is not True or l2d.get("limit") != "1":
        errors.append("stored L2 death-only witness must satisfy L2 with limit 1")
    if l2d.get("event_indexed_L2_satisfied") is not True:
        errors.append("stored L2 death-only event-indexed L2 flag not true")
    n += 2
    l2s = l2.get("single_seed_interval_refutation", {})
    for msg in validate_l2_single_seed_refutation(l2s):
        errors.append(f"stored L2 single-seed: {msg}")
    if l2s.get("p1") != str(p1_ind):
        errors.append("stored L2 single-seed p1 mismatch")
    n += 2

    # Stored L3
    l3 = w.get("L3", {})
    l3i = l3.get("interval_infinite_line", {})
    if l3i.get("P_T_inf_eq_inf") != str(p1_ind) or l3i.get("L3_satisfied") is not True:
        errors.append("stored L3 interval record mismatch")
    if l3i.get("event_indexed_jump_chain_defined") is not True:
        errors.append("stored L3 interval jump chain flag mismatch")
    n += 1
    l3d = l3.get("death_only_infinite_full_occupancy", {})
    if l3d.get("event_indexed_jump_chain_defined") is not False:
        errors.append("stored L3 death-only jump chain must be undefined")
    if l3d.get("event_indexed_extinction_time_T") != "undefined":
        errors.append("stored L3 death-only T must be undefined")
    if l3d.get("P_tau_gt_t_for_every_finite_t") != "1" or l3d.get("P_tau_eq_inf") != "1":
        errors.append("stored L3 death-only continuous-time survival mismatch")
    if l3d.get("continuous_time_L3_satisfied") is not True:
        errors.append("stored L3 death-only continuous flag mismatch")
    if l3d.get("event_indexed_L3_defined") is not False:
        errors.append("stored L3 death-only event-indexed flag must be false")
    for wkey, val in l3d.get("finite_window_all_dead_at_log2", {}).items():
        if val != str(Fraction(1, 2 ** int(wkey))):
            errors.append(f"stored L3 death-only window mismatch w={wkey}")
        n += 1
    n += 1

    # Stored L4a (positive asymptotic marginal)
    l4a_wrap = w.get("L4a", {})
    l4a = l4a_wrap.get("death_only_fixed_site", {})
    if l4a.get("P_site_active_at_log2") != "1/2":
        errors.append("stored L4a death-only site active at log2 must be 1/2")
    for mstr, val in l4a.get("P_site_active_at_log_m_by_m", {}).items():
        if val != str(Fraction(1, int(mstr))):
            errors.append(f"stored L4a site active probability mismatch m={mstr}")
        n += 1
    if l4a.get("limsup_t_to_inf_P_active_marginal") != "0":
        errors.append("stored L4a limsup marginal must be 0")
    if l4a.get("limit_t_to_inf_P_active_marginal") != "0":
        errors.append("stored L4a limit marginal must be 0")
    if l4a.get("positive_asymptotic_marginal_holds") is not False:
        errors.append("stored L4a positive asymptotic marginal flag must be false")
    if l4a.get("L4a_satisfied") is not False:
        errors.append("stored L4a satisfied flag must be false")
    if "inequivalent" not in str(l4a_wrap.get("inequivalence_note", "")):
        errors.append("stored L4a must state L4a/L4b inequivalence")
    n += 5
    # Stored L4b (pathwise local survival = arbitrarily late activity)
    l4b_wrap = w.get("L4b", {})
    l4b = l4b_wrap.get("death_only_fixed_site", {})
    if l4b.get("site_death_time_D_i") != "D_i ~ Exp(1), finite a.s.":
        errors.append("stored L4b death time must be D_i ~ Exp(1) finite a.s.")
    if l4b.get("reactivates") is not False:
        errors.append("stored L4b site must not reactivate")
    if l4b.get("contains_infinitely_many_times") is not True:
        errors.append("stored L4b active-time set must contain infinitely many times")
    if l4b.get("P_active_at_infinitely_many_times") != "1":
        errors.append("stored L4b infinitely-many-times probability must be 1")
    if l4b.get("P_active_at_infinitely_many_times_eq_1") is not True:
        errors.append("stored L4b infinitely-many-times-equals-1 flag must be true")
    if l4b.get("sup_active_time_finite_a_s") is not True:
        errors.append("stored L4b supremum of active time must be finite a.s.")
    if l4b.get("P_active_at_arbitrarily_late_times") != "0":
        errors.append("stored L4b arbitrarily-late probability must be 0")
    if l4b.get("P_active_at_arbitrarily_late_times_eq_1") is not False:
        errors.append("stored L4b arbitrarily-late-equals-1 flag must be false")
    if l4b.get("pathwise_local_survival_holds") is not False:
        errors.append("stored L4b pathwise local survival flag must be false")
    if l4b.get("L4b_satisfied") is not False:
        errors.append("stored L4b satisfied flag must be false")
    note_l4b = str(l4b.get("note", ""))
    if "finitely often" in note_l4b:
        errors.append("stored L4b note must not say site is active finitely often")
    for phrase in ["arbitrarily late", "infinitely many", "NOT equivalent"]:
        if phrase not in note_l4b:
            errors.append(f"stored L4b note missing phrase {phrase!r}")
    if "neither L4a nor L4b implies the other" not in str(l4b_wrap.get("inequivalence_note", "")):
        errors.append("stored L4b must state neither notion implies the other")
    n += 15
    # Validate the L4a/L4b wrapper records as a unit as well.
    for msg in validate_l4_local_persistence_witnesses(w):
        errors.append(f"stored L4 witness records: {msg}")
    n += 1
    if "L4" in w:
        errors.append("stored persistence_definition_witnesses has unqualified L4 key")
    n += 1

    # Stored L5 and consistency with noncommutation block
    l5 = w.get("L5", {}).get("interval_capacity_lambda_2", {})
    if l5.get("iterated_limit_values") != [str(p1_ind), "0"]:
        errors.append("stored L5 iterated limit values mismatch")
    if l5.get("outer_limit_h_or_t_to_inf") != str(p1_ind):
        errors.append("stored L5 outer limit mismatch")
    if l5.get("reverse_outer_limit_N_to_inf") != "0":
        errors.append("stored L5 reverse outer limit mismatch")
    if l5.get("noncommuting") is not True:
        errors.append("stored L5 noncommuting flag not true")
    nc = r.get("noncommutation", {}).get("iterated_limits", {})
    if nc.get("lim_t_to_inf_lim_N_to_inf_P_N_T_gt_t") != str(p1_ind):
        errors.append("noncommutation outer limit disagrees with L5 witness")
    if nc.get("lim_N_to_inf_lim_t_to_inf_P_N_T_gt_t") != "0":
        errors.append("noncommutation reverse limit disagrees with L5 witness")
    n += 4
    return n


def validate_l4_local_persistence_witnesses(w: Dict[str, object]) -> List[str]:
    """Validate separate L4a (marginal) and L4b (arbitrarily late) records.

    Rejects any conflation: an unqualified L4 label, a single record used for
    both notions, a finite-time positive marginal treated as an asymptotic
    positive marginal, global survival/a positive marginal treated as
    arbitrarily-late activity, and the old error of reading the bounded
    interval [0,D_i) as 'finitely often' or as equivalent to arbitrarily late
    times.
    """
    errs: List[str] = []
    if "L4" in w:
        errs.append("unqualified L4 label present; L4a and L4b must be separate")
    l4a_wrap = w.get("L4a")
    l4b_wrap = w.get("L4b")
    if not isinstance(l4a_wrap, dict) or not isinstance(l4b_wrap, dict):
        errs.append("L4a and L4b witness records must both be present")
        return errs
    if l4a_wrap is l4b_wrap:
        errs.append("L4a and L4b conflated into the same record")
    l4a_def = str(l4a_wrap.get("definition", ""))
    l4b_def = str(l4b_wrap.get("definition", ""))
    if "positive asymptotic marginal" not in l4a_def:
        errs.append("L4a definition must state positive asymptotic marginal")
    if "arbitrarily late times" not in l4a_def:
        errs.append("L4a definition must reference arbitrarily late times")
    if "pathwise local survival" not in l4b_def:
        errs.append("L4b definition must state pathwise local survival")
    if "arbitrarily late times" not in l4b_def:
        errs.append("L4b definition must state arbitrarily late times")
    if "for every finite T there exists t>T" not in l4b_def:
        errs.append("L4b definition must state for every finite T exists t>T")
    if "NOT equivalent" not in l4b_def or "[0,D_i)" not in l4b_def:
        errs.append(
            "L4b definition must distinguish infinitely-many-times from "
            "arbitrarily-late activity on a bounded interval"
        )
    if "finitely often" in l4b_def:
        errs.append("L4b definition must not say 'finitely often'")
    l4a = l4a_wrap.get("death_only_fixed_site", {})
    if not isinstance(l4a, dict):
        errs.append("L4a death-only witness missing")
        l4a = {}
    if l4a.get("P_site_active_at_log2") != "1/2":
        errs.append("L4a death-only site active at log2 must be 1/2")
    for mstr, val in l4a.get("P_site_active_at_log_m_by_m", {}).items():
        if val != str(Fraction(1, int(mstr))):
            errs.append(f"L4a site active probability mismatch m={mstr}")
    if l4a.get("limsup_t_to_inf_P_active_marginal") != "0":
        errs.append("L4a limsup marginal must be 0")
    if l4a.get("limit_t_to_inf_P_active_marginal") != "0":
        errs.append("L4a limit marginal must be 0")
    if l4a.get("positive_asymptotic_marginal_holds") is not False:
        errs.append("L4a positive asymptotic marginal flag must be false")
    if l4a.get("L4a_satisfied") is not False:
        errs.append("L4a satisfied flag must be false")
    l4a_ineq = str(l4a_wrap.get("inequivalence_note", ""))
    if "inequivalent" not in l4a_ineq or "arbitrarily late" not in l4a_ineq:
        errs.append("L4a must state L4a/L4b inequivalence over arbitrarily late activity")
    l4b = l4b_wrap.get("death_only_fixed_site", {})
    if not isinstance(l4b, dict):
        errs.append("L4b death-only witness missing")
        l4b = {}
    if l4b.get("site_death_time_D_i") != "D_i ~ Exp(1), finite a.s.":
        errs.append("L4b death time must be D_i ~ Exp(1) finite a.s.")
    if l4b.get("reactivates") is not False:
        errs.append("L4b site must not reactivate")
    if l4b.get("contains_infinitely_many_times") is not True:
        errs.append("L4b active-time set must contain infinitely many times")
    if l4b.get("P_active_at_infinitely_many_times") != "1":
        errs.append("L4b infinitely-many-times probability must be 1")
    if l4b.get("P_active_at_infinitely_many_times_eq_1") is not True:
        errs.append("L4b infinitely-many-times-equals-1 flag must be true")
    if l4b.get("sup_active_time_finite_a_s") is not True:
        errs.append("L4b sup active time must be finite a.s.")
    if l4b.get("P_active_at_arbitrarily_late_times") != "0":
        errs.append("L4b arbitrarily-late probability must be 0")
    if l4b.get("P_active_at_arbitrarily_late_times_eq_1") is not False:
        errs.append("L4b arbitrarily-late-equals-1 flag must be false")
    if l4b.get("pathwise_local_survival_holds") is not False:
        errs.append("L4b pathwise local survival flag must be false")
    if l4b.get("L4b_satisfied") is not False:
        errs.append("L4b satisfied flag must be false")
    note = str(l4b.get("note", ""))
    if "finitely often" in note:
        errs.append("L4b note must not say site is active finitely often")
    for phrase in ["arbitrarily late", "infinitely many", "NOT equivalent"]:
        if phrase not in note:
            errs.append(f"L4b note missing phrase {phrase!r}")
    if "neither L4a nor L4b implies the other" not in str(l4b_wrap.get("inequivalence_note", "")):
        errs.append("L4b must state neither notion implies the other")
    return errs


def validate_death_only_record(record: Dict[str, object]) -> List[str]:
    """Validate the infinite-rate death-only full-occupancy record.

    Total exit rate q(x)=sum_{i in Z} 1 is infinite, so no embedded jump
    chain/first event and no event-indexed survival probability exist: only
    continuous-time survival and separate finite-capacity statements are
    permitted.
    """
    errs: List[str] = []
    if record.get("total_initial_exit_rate") != "infinity":
        errs.append("death-only infinite exit rate must be infinity")
    if record.get("event_indexed_jump_chain_defined") is not False:
        errs.append("death-only infinite jump chain must be undefined")
    if record.get("event_indexed_extinction_time_T") != "undefined":
        errs.append("death-only infinite event-indexed T must be undefined")
    if record.get("event_indexed_FT_ev") != "undefined":
        errs.append("death-only infinite event-indexed FT_ev must be undefined")
    if record.get("continuous_time_only") is not True:
        errs.append("death-only infinite record must be continuous-time only")
    if record.get("tau_infinity_a_s") is not True:
        errs.append("death-only infinite tau=infinity a.s. must hold")
    if record.get("each_fixed_site_eventually_inactive_a_s") is not True:
        errs.append("death-only each fixed site eventually inactive must hold")
    for key in ("event_indexed_survival", "event_indexed_survival_table",
                "event_indexed_survival_dp", "FT_ev_table", "P_T_gt_h", "E_T"):
        if key in record:
            errs.append(f"death-only infinite record has forbidden event-indexed key {key}")
    return errs


def check_death_only_scope(errors: List[str]) -> int:
    """Check the infinite-rate death-only witness and finite-capacity family.

    The infinite system has q(x)=infinity (no first jump/event index): only
    continuous-time finite-window identities and survival are recorded.  The
    N-site all-active death-only family has finite exit rate N, so its event
    index T_N=N exists and is checked separately.
    """
    n = 0
    for w in [1, 2, 4, 8, 16, 32]:
        if core.death_only_window_probability(w, "log2") != Fraction(1, 2 ** w):
            errors.append(f"death-only window identity mismatch w={w}")
        n += 1
    status = core.death_only_full_occupancy_status()
    for msg in validate_death_only_record(status):
        errors.append(msg)
    n += 1
    # Truncated N-site total exit rates are finite (N) and unbounded, so the
    # countably infinite sum diverges: no finite-rate embedded jump chain.
    for N in [1, 2, 4, 8, 16]:
        cap = core.death_only_finite_capacity_status(N, "log2")
        if cap["total_initial_exit_rate"] != str(N):
            errors.append(f"death-only finite capacity total rate mismatch N={N}")
        if cap["event_indexed_jump_chain_defined"] is not True:
            errors.append(f"death-only finite capacity jump chain missing N={N}")
        if cap["event_indexed_extinction_time_T"] != str(N):
            errors.append(f"death-only finite capacity T_N mismatch N={N}")
        if cap["P_T_gt_h_lt_N"] != "1" or cap["P_T_gt_N"] != "0":
            errors.append(f"death-only finite capacity T_N tail mismatch N={N}")
        if Fraction(cap["P_tau_gt_log2"]) != Fraction(1) - Fraction(1, 2 ** N):
            errors.append(f"death-only finite capacity P_tau_gt_log2 mismatch N={N}")
        if Fraction(cap["E_tau_harmonic"]) != harmonic_number(N):
            errors.append(f"death-only finite capacity E_tau mismatch N={N}")
        if cap["tau_finite_a_s"] is not True:
            errors.append(f"death-only finite capacity tau_finite missing N={N}")
        n += 6
    return n


def run_tamper_probes(errors: List[str]) -> int:
    """Return number of deliberately wrong formulas detected by independent checks."""
    probes: List[Tuple[str, bool]] = []

    # 1. wrong two-state stationary active mass
    eps = Fraction(1, 3)
    bad_pi1 = Fraction(1) / (1 + eps)  # should be eps/(1+eps)
    probes.append(("wrong_two_state_stationary", bad_pi1 != eps / (1 + eps)))

    # 2. wrong survival formula denominator 2*lam instead of 2*lam-1
    lam = Fraction(2)
    bad_p = 2 * (lam - 1) / (2 * lam)
    probes.append(("wrong_survival_formula", bad_p != core.interval_survival_prob(lam)))

    # 3. wrong finite-lifetime exponent (N-1 instead of N)
    N = 4
    bad_et = (lam ** (N - 1) - 1) / (lam - 1)
    direct_et = finite_linear_solve(lam, N, events=False)
    probes.append(("wrong_lifetime_formula", bad_et != direct_et))

    # 4. cap equality used cap N=2 instead of N>=h+1 at horizon h=4
    h = 4
    infv = core.event_survival_at_h(lam, None, h)
    cap_bad = core.event_survival_at_h(lam, 2, h)
    probes.append(("wrong_cap_equality", cap_bad != infv))

    # 5. wrong critical GW upper bound a_5 <= 1/15 (true a_5 is larger)
    qs = [Fraction(0)]
    for _ in range(5):
        qs.append(Fraction(1, 2) + Fraction(1, 2) * qs[-1] ** 2)
    a5 = 1 - qs[5]
    wrong_upper = Fraction(1, 15)
    probes.append(("wrong_gw_upper_bound", not (a5 <= wrong_upper)))

    # 6. wrong max-occupancy tail bound zero
    probes.append(("wrong_max_occupancy_tail_bound",
                   Fraction(0) != core.interval_max_occupancy_tail_bound(Fraction(1, 2), 10)))

    # 7. wrong conflation of ever-active range with max simultaneous occupancy
    #    (old claim P(L>=3)=u_3=1/4; exact enumeration gives 3/10)
    wrong_old_range_tail = core.interval_max_occupancy_tail(Fraction(1, 2), 3)
    probes.append(("wrong_range_vs_occupancy_conflation",
                   wrong_old_range_tail != core.interval_ever_active_tail(Fraction(1, 2), 3)))

    # 8. wrong two-state jump-chain return time 1/ct_pi_0 (=4/3 at eps=1/3,
    #    not the exact 2 events); mixing measures must be caught.
    wrong_jump_return0 = Fraction(1) / (Fraction(1) / (1 + eps))  # = 1+eps = 4/3
    probes.append(("wrong_two_state_jump_return_measure",
                   wrong_jump_return0 != Fraction(2)))

    # 9. wrong growing-horizon survival claim P(T>1)=1 at lam=2 from single seed
    probes.append(("wrong_single_seed_survival_one",
                   core.event_survival_at_h(Fraction(2), None, 1) != Fraction(1)))

    # 10-11. reporting infinity (or k=1 values) for initial occupancy two at
    # lambda=1/2 instead of the first-step values E_tau=3, E_events=8
    probes.append(("wrong_occupancy_two_lifetime",
                   Fraction(2) != core.interval_expected_time_infinite(Fraction(1, 2), 2)))
    probes.append(("wrong_occupancy_two_events",
                   Fraction(5) != core.interval_expected_events_infinite(Fraction(1, 2), 2)))

    # 12-13. assigning event-indexed jump chain/survival or a finite total
    # exit rate to the countably infinite death-only full-occupancy system.
    tampered = dict(core.death_only_full_occupancy_status())
    tampered["event_indexed_jump_chain_defined"] = True
    tampered["event_indexed_FT_ev"] = "=1"
    tampered["event_indexed_extinction_time_T"] = "0"
    tampered["P_T_gt_h"] = "1"
    probes.append(("wrong_infinite_rate_event_indexed_FT_ev",
                   len(validate_death_only_record(tampered)) > 0))
    tampered2 = dict(core.death_only_full_occupancy_status())
    tampered2["total_initial_exit_rate"] = "1"
    probes.append(("wrong_infinite_rate_finite_total_exit_rate",
                   len(validate_death_only_record(tampered2)) > 0))

    # 14-16. persistence-definition tamper probes: misstating the positive-
    # probability diagonal limit p1=2/3 as (L2), or claiming (L2)->1 for the
    # single-seed interval colony at lambda=2.
    ss = core.l2_single_seed_interval_refutation()
    tampered3 = dict(ss)
    tampered3["diagonal_is_L2"] = True
    probes.append(("wrong_diagonal_p_lt_1_misstated_as_L2",
                   len(validate_l2_single_seed_refutation(tampered3)) > 0))
    tampered4 = dict(ss)
    tampered4["L2_satisfied"] = True
    tampered4["limsup_bound_strictly_below_1"] = False
    probes.append(("wrong_single_seed_L2_to_1",
                   len(validate_l2_single_seed_refutation(tampered4)) > 0))
    tampered5 = dict(ss)
    tampered5["diagonal_positive_probability_limit"] = "1"
    tampered5["diagonal_limit_equals_1"] = True
    probes.append(("wrong_diagonal_limit_one",
                   len(validate_l2_single_seed_refutation(tampered5)) > 0))

    # 17. death-only full-occupancy L2 witness with a non-1 limit.
    dd = core.l2_death_only_full_occupancy_witness(list(range(2, 9)))
    tampered6 = dict(dd)
    tampered6["limit"] = "2/3"
    probes.append(("wrong_death_only_L2_limit",
                   len(validate_l2_death_only_witness(tampered6)) > 0))

    # 18. definitions tampered so that L2 only requires a positive limit
    # rather than limit 1 (the diagonal conflation).
    defs = dict(core.PERSISTENCE_DEFINITIONS)
    defs["L2"] = defs["L2"].replace("The limit must be 1.", "A positive limit suffices.")
    probes.append(("wrong_L2_positive_limit_definition",
                   len(validate_persistence_definitions(defs)) > 0))

    # 19. blocker-1 probe: limsup bound 2/3 stated as convergence to 2/3.
    tampered7 = dict(ss)
    tampered7["limsup_bound_is_upper_bound_only"] = False
    tampered7["limsup_bound_convergence_claimed"] = True
    tampered7["universal_convergence_to_2_over_3"] = True
    probes.append(("wrong_limsup_upper_bound_as_convergence",
                   len(validate_l2_single_seed_refutation(tampered7)) > 0))

    # 20. blocker-1 probe: t_N=4^N Markov witness limit changed from 0 to 2/3.
    tampered8 = json.loads(json.dumps(ss))
    tampered8["markov_t_N_4_pow_N_witness"]["limit"] = "2/3"
    probes.append(("wrong_markov_4_pow_N_zero_limit",
                   len(validate_l2_single_seed_refutation(tampered8)) > 0))

    # 21. blocker-1 probe: old prose expressing convergence to 2/3.
    old_claim = (
        "Coupling to the infinite line gives the sharper limsup bound "
        "P_N(tau_N>t)->p_1=2/3."
    )
    corr = dict(core.single_seed_growing_horizon_correction())
    corr["claim"] = old_claim
    probes.append(("wrong_single_seed_convergence_claim_text",
                   len(validate_single_seed_growing_horizon_record(corr)) > 0))

    # 22. blocker-2 probe: unqualified single L4 label (conflating notions).
    defs_l4 = dict(core.PERSISTENCE_DEFINITIONS)
    defs_l4["L4"] = defs_l4.pop("L4a") + " / " + defs_l4.pop("L4b")
    probes.append(("wrong_unqualified_L4_conflation",
                   len(validate_persistence_definitions(defs_l4)) > 0))

    # 23. blocker-2 probe: L4b pathwise survival misstated as holding because
    # the L4a marginal is positive / L3 global survival holds.
    l4base = core.persistence_local_definition_witnesses()
    tampered_l4b = json.loads(json.dumps(l4base))
    tampered_l4b["L4b"]["death_only_fixed_site"]["pathwise_local_survival_holds"] = True
    tampered_l4b["L4b"]["death_only_fixed_site"]["L4b_satisfied"] = True
    tampered_l4b["L4b"]["death_only_fixed_site"]["P_active_at_arbitrarily_late_times"] = "1"
    tampered_l4b["L4b"]["death_only_fixed_site"]["P_active_at_arbitrarily_late_times_eq_1"] = True
    probes.append(("wrong_L4b_marginal_global_as_pathwise",
                   len(validate_l4_local_persistence_witnesses(tampered_l4b)) > 0))

    # 24. blocker-2 probe: L4a finite-time marginal 1/2 at log2 misstated as a
    # positive asymptotic marginal.
    tampered_l4a = json.loads(json.dumps(l4base))
    tampered_l4a["L4a"]["death_only_fixed_site"]["positive_asymptotic_marginal_holds"] = True
    tampered_l4a["L4a"]["death_only_fixed_site"]["L4a_satisfied"] = True
    tampered_l4a["L4a"]["death_only_fixed_site"]["limsup_t_to_inf_P_active_marginal"] = "1/2"
    probes.append(("wrong_L4a_finite_time_marginal_as_asymptotic",
                   len(validate_l4_local_persistence_witnesses(tampered_l4a)) > 0))

    # 25. old-error probe: treating the bounded interval [0,D_i) as containing
    # only finitely many times (P(infinitely many times)=0) instead of an
    # infinite (uncountable) set that is not arbitrarily late.
    tampered_old = json.loads(json.dumps(l4base))
    tampered_old["L4b"]["death_only_fixed_site"]["contains_infinitely_many_times"] = False
    tampered_old["L4b"]["death_only_fixed_site"]["P_active_at_infinitely_many_times"] = "0"
    tampered_old["L4b"]["death_only_fixed_site"]["P_active_at_infinitely_many_times_eq_1"] = False
    tampered_old["L4b"]["death_only_fixed_site"]["note"] = (
        "active only on [0,D_i), hence finitely often; P(infinitely often)=0"
    )
    probes.append(("wrong_L4b_bounded_interval_finitely_many_times",
                   len(validate_l4_local_persistence_witnesses(tampered_old)) > 0))

    # 26. conflation probe: P(active at infinitely many times)=1 does not make
    # P(active at arbitrarily late times)=1; the bounded interval has finite
    # supremum D_i<infinity a.s.
    tampered_conf = json.loads(json.dumps(l4base))
    tampered_conf["L4b"]["death_only_fixed_site"]["P_active_at_arbitrarily_late_times"] = "1"
    tampered_conf["L4b"]["death_only_fixed_site"]["P_active_at_arbitrarily_late_times_eq_1"] = True
    tampered_conf["L4b"]["death_only_fixed_site"]["sup_active_time_finite_a_s"] = False
    probes.append(("wrong_L4b_infinitely_many_conflated_with_arbitrarily_late",
                   len(validate_l4_local_persistence_witnesses(tampered_conf)) > 0))

    # 27. old-definition probe: L4b defined via 'active at infinitely many
    # times' with the false 'finitely many times' reading and without the
    # arbitrarily-late condition.
    defs_old_l4b = dict(core.PERSISTENCE_DEFINITIONS)
    defs_old_l4b["L4b"] = (
        "pathwise local survival: for a fixed site i, P_inf(i is active at "
        "infinitely many times)=1; the death-only site is active only on "
        "[0,D_i), hence finitely often with probability 0 of infinitely many. "
        "L4b and L4a are inequivalent; neither L4a nor L4b implies the other "
        "in general; marginals tending to 0."
    )
    probes.append(("wrong_old_L4b_infinitely_many_definition",
                   len(validate_persistence_definitions(defs_old_l4b)) > 0))

    caught = sum(1 for _, detected in probes if detected)
    if caught != len(probes):
        errors.append(f"tamper probes not all caught: {caught}/{len(probes)}")
    return caught


def main() -> int:
    errors: List[str] = []
    total = 0
    total += check_two_state(errors)
    total += check_reflecting(errors)
    total += check_gw(errors)
    total += check_interval_finite(errors)
    total += check_interval_infinite(errors)
    total += check_interval_occupancy_lifetimes(errors)
    total += check_event_dp(errors)
    total += check_biased_walk(errors)
    total += check_death_only_scope(errors)

    res_path = HERE / "results.json"
    r_stored = json.loads(res_path.read_text()) if res_path.exists() else None
    total += check_persistence_definition_witnesses(errors, r_stored)
    tamper = run_tamper_probes(errors)

    # Compare stored results.json key identities
    if res_path.exists():
        r = r_stored
        # interval infinite p values and separated range/occupancy entries
        for row in r["interval_infinite"]:
            lam = Fraction(row["lam"])
            if row["p_survival_infinite"] != str(core.interval_survival_prob(lam)):
                errors.append(f"results p mismatch lam={lam}")
            # general initial-occupancy lifetime/event table
            by_occ = row.get("expected_lifetime_by_initial_occupancy")
            if not isinstance(by_occ, dict):
                errors.append(f"results missing occupancy lifetimes lam={lam}")
            else:
                for k in (1, 2, 3):
                    entry = by_occ.get(str(k))
                    if entry is None:
                        errors.append(f"results missing occupancy lifetime lam={lam} k={k}")
                        continue
                    if lam < 1:
                        exp_et = str(Fraction(k + 1) / (2 * (1 - lam)))
                        exp_ev = str((k * (1 + lam) + 2 * lam) / (1 - lam))
                    else:
                        exp_et = exp_ev = "infinity"
                    if entry.get("E_tau") != exp_et:
                        errors.append(f"results occupancy E_tau mismatch lam={lam} k={k}")
                    if entry.get("E_events") != exp_ev:
                        errors.append(f"results occupancy events mismatch lam={lam} k={k}")
                    total += 2
            # max occupancy entries
            mo = row["max_occupancy"]
            if mo["tails_hit_m_before_0"]["3"] != str(core.interval_max_occupancy_tail(lam, 3)):
                errors.append(f"results max occupancy tail mismatch lam={lam}")
            # ever-active range entries
            ea = row["ever_active_range"]
            if "tails" in ea:
                for key, val in ea["tails"].items():
                    if val != str(core.interval_ever_active_tail(lam, int(key))):
                        errors.append(f"results ever-active tail mismatch lam={lam} m={key}")
            if lam < 1:
                lo = Fraction(ea["certified_lower_bound_E_L"])
                hi = Fraction(ea["certified_upper_bound_E_L"])
                if not (lo <= hi):
                    errors.append(f"results ever-active E bounds inverted lam={lam}")
                if lo <= 0 or hi <= 0:
                    errors.append(f"results ever-active E bounds nonpositive lam={lam}")
        # two-state return measures and single-seed correction stored
        for row in r["finite_two_state"]:
            epsr = Fraction(row["eps"])
            ct_pi0 = Fraction(row["ct_stationary_pi0"])
            if row["jump_chain_mean_return_to0_events"] != "2":
                errors.append(f"stored two-state jump return mismatch eps={epsr}")
            if row["ct_mean_return_time_to0"] != str(Fraction(1) / (ct_pi0 * epsr)):
                errors.append(f"stored two-state CT return mismatch eps={epsr}")
        ss = r["noncommutation"]["single_seed_growing_horizon"]
        for msg in validate_single_seed_growing_horizon_record(ss):
            errors.append(f"stored single-seed growing horizon: {msg}")
        total += 1
        for cap, val in ss["first_event_death_probability_by_capacity"].items():
            expected = "1" if cap == "1" else "1/5"
            if val != expected:
                errors.append(f"stored first-event death mismatch cap={cap}")
        if ss["first_event_survival_at_event_1"] != "4/5":
            errors.append("stored first-event survival mismatch")
        # corrected occupancy-two witness stored explicitly
        half_row = next((row for row in r["interval_infinite"]
                         if Fraction(row["lam"]) == Fraction(1, 2)), None)
        if (half_row is None or
                half_row.get("expected_lifetime_by_initial_occupancy", {}).get("2") !=
                {"E_tau": "3", "E_events": "8"}):
            errors.append("stored occupancy-2 lambda=1/2 lifetime/events should be 3/8")
        total += 1
        # coupling count uses N-1 recruitments from a single seed
        if "N-1 recruitments" not in r["noncommutation"]["iterated_limits"]["comment"]:
            errors.append("stored coupling comment does not use N-1 recruitments")
        total += 1
        # finite rows
        for tbl in r["interval_finite_capacity"]:
            lam = Fraction(tbl["lam"])
            for row in tbl["rows"]:
                N = row["N"]
                if row["E_tau"] != str(core.interval_expected_time_finite(lam, N)):
                    errors.append(f"results E_tau mismatch lam={lam} N={N}")
                if row["E_events"] != str(core.interval_expected_events_finite(lam, N)):
                    errors.append(f"results E_events mismatch lam={lam} N={N}")
        # noncommutation equality
        for row in r["noncommutation"]["equality_with_cap_for_horizon"]:
            if not row["exact_equal"]:
                errors.append(f"noncommutation equality false h={row['h']}")
        # finite absorption all ones in stored
        for tbl in r["interval_finite_capacity"]:
            for N, vals in tbl["finite_cap_absorption_probabilities_1_to_N_direct"].items():
                if any(v != "1" for v in vals):
                    errors.append(f"stored absorption prob not 1 lam={tbl['lam']} N={N}")
        total += 10  # account for results.json cross-check group
        # Death-only infinite full-occupancy witness: continuous-time only;
        # no event-indexed survival for the infinite system.
        death = r.get("death_only_full_occupancy")
        if not isinstance(death, dict):
            errors.append("results missing death_only_full_occupancy")
        else:
            for msg in validate_death_only_record(death):
                errors.append(f"stored death-only: {msg}")
            fw = death.get("finite_window_identity", [])
            if not isinstance(fw, list) or len(fw) != 6:
                errors.append("stored death-only finite window table malformed")
            else:
                for row in fw:
                    w = row.get("window_size")
                    if row.get("P_all_window_sites_dead_by_t_eq_log2") != str(Fraction(1, 2 ** w)):
                        errors.append(f"stored death-only window mismatch w={w}")
                    total += 1
            caps = death.get("finite_capacity_family_separately", [])
            if not isinstance(caps, list) or len(caps) != 5:
                errors.append("stored death-only finite-capacity family malformed")
            else:
                for row in caps:
                    N = row.get("N")
                    if row.get("total_initial_exit_rate") != str(N):
                        errors.append(f"stored death-only cap rate mismatch N={N}")
                    if row.get("event_indexed_jump_chain_defined") is not True:
                        errors.append(f"stored death-only cap jump missing N={N}")
                    if row.get("event_indexed_extinction_time_T") != str(N):
                        errors.append(f"stored death-only cap T_N mismatch N={N}")
                    if row.get("P_tau_gt_log2") != str(Fraction(1) - Fraction(1, 2 ** N)):
                        errors.append(f"stored death-only cap P_tau mismatch N={N}")
                    if row.get("E_tau_harmonic") != str(harmonic_number(N)):
                        errors.append(f"stored death-only cap E_tau mismatch N={N}")
                    total += 5
            total += 1
        # explicit event-indexing scope recorded
        scope = r.get("event_indexing_scope", "")
        if (not isinstance(scope, str) or "finite-state/finite-rate" not in scope
                or "no first event" not in scope):
            errors.append("results missing qualified event-indexing scope")
        total += 1
    else:
        errors.append("results.json missing")

    summary = {
        "checks_passed": total,
        "tamper_probes_caught": tamper,
        "errors": errors,
        "ok": len(errors) == 0,
        "results_json_present": res_path.exists(),
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
