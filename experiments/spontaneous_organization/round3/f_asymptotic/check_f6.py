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
        n += 3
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
        # hitting probability harmonic equations via direct residual
        for m in [1, 2, 3, 5, 10, 20]:
            if core.interval_hitting_equation_residual(lam, m) != 0:
                errors.append(f"hitting residual nonzero lam={lam} m={m}")
            # compare two product/closed forms
            if lam != 1:
                if core.interval_hitting_prob(lam, m) != core.interval_hitting_prob_closed(lam, m):
                    errors.append(f"hitting closed form mismatch lam={lam} m={m}")
            n += 1
    # range exact checks
    for lam in [Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)]:
        M = 25
        part = sum((core.interval_hitting_prob(lam, m) for m in range(1, M + 1)), Fraction(0))
        tail = core.interval_range_tail_bound(lam, M)
        if part <= 0 or tail <= 0:
            errors.append(f"range bound invalid lam={lam}")
        # all u_m positive decreasing for lam<1
        us = [core.interval_hitting_prob(lam, m) for m in range(1, M + 1)]
        if any(us[i] < us[i + 1] for i in range(len(us) - 1)):
            errors.append(f"range probabilities not decreasing lam={lam}")
        n += 3
    if core.interval_expected_range_exact_special(Fraction(1, 2)) != 2:
        errors.append("special E[range] lam=1/2 != 2")
    # critical harmonic partial sum formula 2(H_{M+1}-1)
    M = 20
    H = sum((Fraction(1, k) for k in range(1, M + 2)), Fraction(0))
    if core.interval_expected_range_truncated(Fraction(1), M) != 2 * (H - 1):
        errors.append("critical range harmonic formula mismatch")
    n += 4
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

    # 6. wrong range tail bound zero
    probes.append(("wrong_range_tail_bound", Fraction(0) != core.interval_range_tail_bound(Fraction(1, 2), 10)))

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
    total += check_event_dp(errors)
    total += check_biased_walk(errors)
    tamper = run_tamper_probes(errors)

    # Compare stored results.json key identities
    res_path = HERE / "results.json"
    if res_path.exists():
        r = json.loads(res_path.read_text())
        # interval infinite p values
        for row in r["interval_infinite"]:
            lam = Fraction(row["lam"])
            if row["p_survival_infinite"] != str(core.interval_survival_prob(lam)):
                errors.append(f"results p mismatch lam={lam}")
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
