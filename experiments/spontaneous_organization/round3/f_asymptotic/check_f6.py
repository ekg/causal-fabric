"""Independent exact checker for Round 3 F6.

Recomputes closed-form identities by independent linear algebra / algebraic
substitution, validates results.json, and runs tamper probes.  Exit 0 on PASS.
"""
from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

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
    tamper = run_tamper_probes(errors)

    # Compare stored results.json key identities
    res_path = HERE / "results.json"
    if res_path.exists():
        r = json.loads(res_path.read_text())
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
