#!/usr/bin/env python3
"""Independent verification of Round 3 A6 exact results.

Run from this directory:
    PYTHONDONTWRITEBYTECODE=1 python3 verify.py

Exactness policy: all load-bearing checks use Fraction/integers.  Full
labelled-state micro solves for n=6 use exact sympy QQ.  No floating point is
used in a pass/fail decision.
"""
from __future__ import annotations

import json
import math
import sys
from fractions import Fraction as F
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import models as M  # noqa: E402

import sympy as sp  # noqa: E402
from sympy import QQ  # noqa: E402
from sympy.polys.matrices import DomainMatrix  # noqa: E402

DATA = HERE / "data" / "results.json"

CHECKS: List[str] = []


def ok(msg: str) -> None:
    CHECKS.append(msg)


def decode(obj: Dict[str, int]) -> F:
    return F(int(obj["numerator"]), int(obj["denominator"]))


def qq(x: F) -> QQ:
    return QQ(x.numerator, x.denominator)


def local_solve(rows: List[List[F]], rhs_cols: List[List[F]]) -> List[List[F]]:
    m = len(rows)
    if m == 0:
        return [[] for _ in rhs_cols]
    A = DomainMatrix([[qq(rows[i][j]) for j in range(m)] for i in range(m)], (m, m), QQ)
    b = DomainMatrix(
        [[qq(rhs_cols[c][i]) for c in range(len(rhs_cols))] for i in range(m)],
        (m, len(rhs_cols)),
        QQ,
    )
    sol = A.lu_solve(b)
    out = []
    for c in range(len(rhs_cols)):
        out.append([F(int(sol[i, c].element.numerator), int(sol[i, c].element.denominator)) for i in range(m)])
    return out


# ---------------------------------------------------------------------------
# Independent local exact solvers (not calling models' solvers)
# ---------------------------------------------------------------------------

def local_bd_time_dense(n: int, b, d, m_state: int = 1) -> F:
    """Dense exact (-Q)t = 1 solve for a birth-death chain."""
    rows = [[F(0) for _ in range(n)] for _ in range(n)]
    rhs = [F(1) for _ in range(n)]
    for k in range(1, n + 1):
        i = k - 1
        bk, dk = F(b(k)), F(d(k))
        rows[i][i] = bk + dk
        if k < n:
            rows[i][i + 1] = -bk
        if k > 1:
            rows[i][i - 1] = -dk
    sol = local_solve(rows, [rhs])[0]
    # sol[i] is expected time from state i+1; sum gives from m_state
    return sum(sol[:m_state], F(0))


def local_bd_time_recurrence(n: int, b, d, m_state: int = 1) -> F:
    u = [F(0)] * (n + 1)
    u[n] = F(1) / F(d(n))
    for k in range(n - 1, 0, -1):
        u[k] = F(1) / F(d(k)) + F(b(k)) / F(d(k)) * u[k + 1]
    return sum(u[1 : m_state + 1], F(0))


def local_monomial_e1(n: int, alpha: int, beta: int, lam: F) -> F:
    total = F(0)
    prod = F(1)
    for j in range(1, n + 1):
        total += prod / F(j ** beta)
        if j < n:
            prod *= lam * F(j ** (alpha - beta)) if alpha >= beta else lam / F(j ** (beta - alpha))
    return total


def local_micro_system(n: int, edges: Sequence[Tuple[int, int]], beta: F, delta: F):
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    states = list(range(1, 1 << n))
    idx = {s: i for i, s in enumerate(states)}
    m = len(states)
    rows = [[F(0)] * m for _ in range(m)]
    totals = [F(0)] * m
    for i, mask in enumerate(states):
        rates: Dict[int, F] = {}
        for v in range(n):
            if (mask >> v) & 1:
                tgt = mask ^ (1 << v)
                rates[tgt] = rates.get(tgt, F(0)) + delta
            else:
                cnt = sum(1 for u in adj[v] if (mask >> u) & 1)
                if cnt:
                    tgt = mask | (1 << v)
                    rates[tgt] = rates.get(tgt, F(0)) + beta * cnt
        R = sum(rates.values(), F(0))
        totals[i] = R
        rows[i][i] = R
        for tgt, val in rates.items():
            if tgt == 0:
                continue
            rows[i][idx[tgt]] -= val
    return states, rows, totals


def local_micro_time_and_events(n: int, edges, beta: F, delta: F):
    states, rows, totals = local_micro_system(n, edges, beta, delta)
    m = len(states)
    sols = local_solve(rows, [[F(1)] * m, totals])
    time = {states[i]: sols[0][i] for i in range(m)}
    ev = {states[i]: sols[1][i] for i in range(m)}
    time[0] = F(0)
    ev[0] = F(0)
    return time, ev


def local_star_solve(N: int, beta: F, delta: F):
    """Local independent dense solve of the star (o,k) equations."""
    states = [(o, k) for o in (0, 1) for k in range(N + 1) if (o, k) != (0, 0)]
    idx = {s: i for i, s in enumerate(states)}
    m = len(states)
    rows = [[F(0)] * m for _ in range(m)]
    totals = [F(0)] * m
    for i, (o, k) in enumerate(states):
        rates: Dict[Tuple[int, int], F] = {}
        if o == 1:
            if k > 0:
                rates[(1, k - 1)] = rates.get((1, k - 1), F(0)) + delta * k
            if k < N:
                rates[(1, k + 1)] = rates.get((1, k + 1), F(0)) + beta * (N - k)
            rates[(0, k)] = rates.get((0, k), F(0)) + delta
        else:
            if k > 0:
                rates[(0, k - 1)] = rates.get((0, k - 1), F(0)) + delta * k
            rates[(1, k)] = rates.get((1, k), F(0)) + beta * k
        R = sum(rates.values(), F(0))
        totals[i] = R
        rows[i][i] = R
        for tgt, val in rates.items():
            if tgt == (0, 0):
                continue
            rows[i][idx[tgt]] -= val
    sols = local_solve(rows, [[F(1)] * m, totals])
    time = {states[i]: sols[0][i] for i in range(m)}
    ev = {states[i]: sols[1][i] for i in range(m)}
    return time, ev


def local_star_micro_rates_match(N: int, beta: F, delta: F) -> bool:
    """Check all labelled micro transitions of the star aggregate exactly to (o,k)."""
    n = N + 1
    edges = [(0, v) for v in range(1, n)]
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    star = M.StarChain(N)
    for mask in range(1 << n):
        o = (mask >> 0) & 1
        k = sum((mask >> v) & 1 for v in range(1, n))
        micro: Dict[Tuple[int, int], F] = {}
        for v in range(n):
            if (mask >> v) & 1:
                tgt_mask = mask ^ (1 << v)
                o2 = (tgt_mask >> 0) & 1
                k2 = sum((tgt_mask >> u) & 1 for u in range(1, n))
                micro[(o2, k2)] = micro.get((o2, k2), F(0)) + delta
            else:
                cnt = sum(1 for u in adj[v] if (mask >> u) & 1)
                if cnt:
                    tgt_mask = mask | (1 << v)
                    o2 = (tgt_mask >> 0) & 1
                    k2 = sum((tgt_mask >> u) & 1 for u in range(1, n))
                    micro[(o2, k2)] = micro.get((o2, k2), F(0)) + beta * cnt
        expected = star.rates((o, k), beta, delta) if (o, k) != (0, 0) else {}
        micro_nonzero = {s: v for s, v in micro.items() if v != 0}
        if micro_nonzero != expected:
            return False
    return True


def local_star_hit_probability_dense(N: int, K: int, beta: F, delta: F) -> F:
    """Independent dense first-step solve for P(reach K before hub recovery)."""
    lam = F(beta) / F(delta)
    rows = [[F(0)] * K for _ in range(K)]
    rhs = [F(0)] * K
    for k in range(K):
        if k == 0:
            rows[0][0] = lam * F(N) + 1
            if K == 1:
                rhs[0] = lam * F(N)
            else:
                rows[0][1] = -lam * F(N)
        else:
            rows[k][k] = lam * F(N - k) + F(k) + 1
            rows[k][k - 1] = -F(k)
            if k < K - 1:
                rows[k][k + 1] = -lam * F(N - k)
            else:
                rhs[k] = lam * F(N - k)
    return local_solve(rows, [rhs])[0][0]


def local_suppressed_death_product(N: int, K: int, beta: F, delta: F) -> F:
    """Independent product for the leaf-death-suppressed pure-birth chain."""
    prod = F(1)
    for k in range(K):
        b = F(beta) * F(N - k)
        prod *= b / (b + F(delta))
    return prod


def local_binomial_tail(N: int, K: int, p: F) -> F:
    """Independent exact P(Bin(N,p) >= K) by direct binomial sum."""
    return sum(
        F(math.comb(N, k)) * p**k * (F(1) - p) ** (N - k)
        for k in range(K, N + 1)
    )


def local_star_first_event_extinction(N: int, beta: F, delta: F):
    """First-event absorption probabilities from the star transition rates."""
    # From (1,0): hub recovery rate delta to (0,0); leaf-infection rate beta*N.
    hub_total = delta + beta * F(N)
    hub_ext = delta / hub_total
    # From (0,1): leaf recovery rate delta to (0,0); hub-infection rate beta*1.
    leaf_total = delta + beta
    leaf_ext = delta / leaf_total
    return hub_ext, leaf_ext


def make_edges(name: str, n: int):
    if name == "ring":
        return M.graph_edges_ring(n)
    if name == "path":
        return M.graph_edges_path(n)
    if name == "grid2x3":
        return M.graph_edges_grid_2x3()
    if name == "complete":
        return [(i, j) for i in range(n) for j in range(i + 1, n)]
    if name == "star":
        # hub 0, leaves 1..n-1
        return [(0, v) for v in range(1, n)]
    raise ValueError(name)


def local_degrees(n: int, edges) -> List[int]:
    deg = [0] * n
    for u, v in edges:
        deg[u] += 1
        deg[v] += 1
    return deg


def local_diameter(n: int, edges) -> int:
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
        assert all(d >= 0 for d in dist)
        diam = max(diam, max(dist))
    return diam


# ---------------------------------------------------------------------------
# Checks against stored results
# ---------------------------------------------------------------------------

def check_meta_and_monomial(D) -> None:
    rows = D["monomial"]["rows"]
    assert len(rows) == 3 * 3 * 3 * 3
    for r in rows:
        n = r["n"]
        a, b = r["alpha"], r["beta"]
        lam = F(r["lambda"])
        val = decode(r["E1_exact"])
        ref = local_monomial_e1(n, a, b, lam)  # class identity from independent formula
        assert val == ref, f"monomial formula mismatch a={a} b={b} lam={lam} n={n}"
        assert r["formula_identities_agree"] is True
        # dense birth-death solve for n=4 and n=8
        if n in (4, 8):
            def bb(k, n=n, a=a, b=b, lam=lam):
                return F(0) if k >= n else lam * F(k ** a)

            def dd(k, b=b):
                return F(k ** b)

            dense = local_bd_time_dense(n, bb, dd, 1)
            assert dense == val, f"monomial dense mismatch n={n} a={a} b={b} lam={lam}"
    ok("monomial: all stored E1 exact values match an independent product formula; n=4,8 also match dense exact birth-death solves")

    # critical identities
    for row in D["monomial"]["critical_identities"]:
        n = row["n"]
        h = sum((F(1, k) for k in range(1, n + 1)), F(0))
        assert decode(row["alpha=beta=1_E1_exact"]) == h
        assert decode(row["alpha=beta=0_E1_exact"]) == F(n)
        assert decode(row["alpha=beta=2_E1_exact"]) == local_monomial_e1(n, 2, 2, F(1))
    ok("monomial: lambda=1 critical identities E1(n;0,0)=n, E1(n;1,1)=H_n, E1(n;2,2)=sum 1/j^2 verified n=4,8,16")

    # exact boundedness / domination inequalities for representative exponents
    def get_val(a, b, lam, n):
        for r in rows:
            if r["alpha"] == a and r["beta"] == b and F(r["lambda"]) == lam and r["n"] == n:
                return decode(r["E1_exact"])
        raise KeyError

    # gamma<0: (0,1), lambda=2: E1 < (e^2 - 1)/2 < 4 (exact rational bound 4)
    v4, v8, v16 = (get_val(0, 1, F(2), n) for n in (4, 8, 16))
    assert v4 < v8 < v16 < F(4)
    # (0,2), lambda=2: E1 < e^2 < 8
    v16b = get_val(0, 2, F(2), 16)
    assert get_val(0, 2, F(2), 8) < v16b < F(8)
    # (1,2), lambda=2: E1 < e^2 < 8
    v16c = get_val(1, 2, F(2), 16)
    assert get_val(1, 2, F(2), 8) < v16c < F(8)
    ok("monomial gamma<0 exact inequalities: (0,1) lam=2 E1(4)<E1(8)<E1(16)<4; (0,2),(1,2) lam=2 E1(8)<E1(16)<8 (bounded class)")

    # gamma>0 last-term growth: (2,1), lam=2, ratio t_{j+1}/t_j = lam*j^2/(j+1) >= 2 for j>=2
    # build the exact terms t_j (t_1=1/d_1=1) and check term domination
    lam = F(2)
    t = F(1)  # t_1 = 1/d_1 = 1
    ts = [None, t]
    for j in range(1, 16):
        ratio = lam * F(j * j, j + 1)  # gamma=1, beta=1
        t = t * ratio
        ts.append(t)
    # exact term formula t_j = lam^{j-1} (j-1)! / j for (alpha,beta)=(2,1)
    for j in range(1, 17):
        tf = F(1)
        for i in range(1, j):
            tf *= lam * i
        tf = tf / j
        assert tf == ts[j], f"term mismatch j={j}"
    assert all(ts[j + 1] > ts[j] for j in range(2, 16))
    e16 = get_val(2, 1, F(2), 16)
    assert ts[16] <= e16 <= 3 * ts[16]
    ok("monomial gamma>0: for (2,1),lam=2 term ratios lam*j^2/(j+1)>1, t_j increasing j>=2, t_16 <= E1(16) <= 3*t_16 exactly")

    # gamma=0 critical lambda=1: (0,0)->n; (1,1)->H_n; (2,2)->partial zeta bounded by 2
    assert get_val(0, 0, F(1), 16) == F(16)
    assert get_val(1, 1, F(1), 16) == sum((F(1, k) for k in range(1, 17)), F(0))
    e22_16 = get_val(2, 2, F(1), 16)
    assert e22_16 < F(2)
    assert get_val(2, 2, F(1), 8) < e22_16
    ok("monomial gamma=0 critical lambda=1: alpha=0 linear 16; alpha=1 H_16; alpha=2 sum 1/j^2 <2 bounded")

    # basal checks
    for row in D["basal"]["rows"]:
        n, mb, lam = row["n"], row["m_basal"], F(row["lambda"])
        val = decode(row["E1_exact"])
        # independent product form
        total = F(0)
        prod = F(1)
        for j in range(1, n + 1):
            total += prod / j
            if j < n:
                prod *= (lam * j + mb) / j
        assert val == total
        if lam == 1:
            closed_map = {
                1: F(n),
                2: F(n * (n + 3), 4),
                3: F(n * (n * n + 6 * n + 11), 18),
            }
            assert val == closed_map[mb] == decode(row["critical_closed_form_exact"])
        if lam == F(1, 2):
            # exact boundedness certificate for m<=3: term ratio
            # t_{j+1}/t_j = (lam*j + m)/(j+1) <= 3/4 for j>=10 (lam=1/2,m<=3),
            # so E1(infinity) <= sum_{j=1}^9 t_j + 4*t_10 exactly.
            terms = []
            prod = F(1)
            for j in range(1, 11):
                terms.append(prod / j)
                if j < 10:
                    prod *= (lam * j + mb) / j
            bound = sum(terms[:9], F(0)) + 4 * terms[9]
            assert val <= bound, f"basal bounded certificate failed m={mb} val={val} bound={bound}"
            # ratio certificate check for j=10..50
            for j in range(10, 51):
                assert (lam * j + mb) / (j + 1) <= F(3, 4)
        if lam == 2:
            assert val > F(1)
            if n == 16:
                # increasing vs n=8
                pass
    # supercritical growth increasing in n;
    for mb in (1, 2, 3):
        v8 = None
        v16 = None
        for row in D["basal"]["rows"]:
            if F(row["lambda"]) == 2 and row["m_basal"] == mb and row["n"] == 8:
                v8 = decode(row["E1_exact"])
            if F(row["lambda"]) == 2 and row["m_basal"] == mb and row["n"] == 16:
                v16 = decode(row["E1_exact"])
        assert v8 is not None and v16 is not None and v16 > v8
    ok("basal: stored values match independent product form; lambda=1 closed forms verified; lam=1/2 bounded with explicit geometric tail certificate; lam=2 increasing")


def check_subcritical_limit(D) -> None:
    sec = D.get("subcritical_limit_checks")
    assert sec is not None, "missing subcritical_limit_checks section"
    rows = sec["rows"]
    assert len(rows) == 3 * 5
    by_alpha: Dict[int, List[Tuple[int, F]]] = {}
    for r in rows:
        a, b = r["alpha"], r["beta"]
        assert a == b and r["gamma"] == 0
        assert F(r["lambda"]) == F(1, 2) and F(r["delta"]) == 1
        n = r["n"]
        val = decode(r["E1_exact"])
        # independent exact finite sum for gamma=0: (1/delta) sum lam^(j-1)/j^a
        ref = F(0)
        prod = F(1)
        for j in range(1, n + 1):
            ref += prod / F(j ** a)
            if j < n:
                prod *= F(1, 2)
        assert val == ref, f"finite subcritical value mismatch a={a} n={n}"
        assert val == local_monomial_e1(n, a, a, F(1, 2))
        by_alpha.setdefault(a, []).append((n, val))

    # Corrected alpha=beta=0 limit is 2, not 1: E1(n) = 2*(1-2^{-n}).
    for n, val in by_alpha[0]:
        assert val == F(2) - F(1, 2 ** (n - 1))
        assert val < F(2)
    assert by_alpha[0][-1][0] == 64 and by_alpha[0][-1][1] > F(1999, 1000)
    for r in rows:
        if r["alpha"] == 0:
            assert decode(r["limit_exact"]) == F(2)

    # Exact rational bounds at n=64 separate the corrected limits
    # (2*log 2 ~= 1.386294; pi^2/6-(log 2)^2 ~= 1.164481) from the naive
    # missing-factor values (log 2 ~= 0.693147; Li_2(1/2) ~= 0.582241).
    v1 = dict(by_alpha[1])[64]
    v2 = dict(by_alpha[2])[64]
    assert F(138, 100) < v1 < F(139, 100)
    assert F(116, 100) < v2 < F(117, 100)

    # Symbolic verification of the load-bearing 1/lambda factor.
    lam_s = sp.Rational(1, 2)
    delta_s = sp.Integer(1)
    expected = {
        0: sp.Integer(2),
        1: 2 * sp.log(2),
        2: sp.pi ** 2 / 6 - sp.log(2) ** 2,
    }
    for a, exp in expected.items():
        corrected = sp.polylog(a, lam_s) / (delta_s * lam_s)
        naive = sp.polylog(a, lam_s) / delta_s
        assert sp.simplify(sp.expand_func(corrected) - exp) == 0
        assert sp.simplify(sp.expand_func(naive) - exp) != 0
    ok("gamma=0 subcritical limit: corrected factor 1/(delta*lambda) verified symbolically and exactly (alpha=beta=0: E1(n)=2(1-2^{-n})->2, not 1; alpha=1,2 limits 2*log2 and pi^2/6-(log2)^2)")


def check_initial_law_boundary(D) -> None:
    sec = D.get("initial_law_boundary")
    assert sec is not None, "missing initial_law_boundary section"
    rows = sec["rows"]
    assert [r["n"] for r in rows] == [8, 16, 32, 64]
    prev_ratio = None
    for r in rows:
        n = r["n"]
        assert r["geometry"] == "complete" and F(r["matched_B"]) == 1
        beta = decode(r["beta_exact"])
        assert beta == F(1, n - 1)
        assert F(r["lambda_B_exact"]) == F(n, n - 1)

        def bb(k, n=n, beta=beta):
            return F(0) if k >= n else beta * k * (n - k)

        def dd(k):
            return F(k)

        e1 = local_bd_time_recurrence(n, bb, dd, 1)
        eall = local_bd_time_recurrence(n, bb, dd, n)
        assert e1 == decode(r["E_single_seed_exact"])
        assert eall == decode(r["E_all_infected_exact"])
        assert eall > e1
        ratio = eall / e1
        if prev_ratio is not None:
            assert ratio > prev_ratio
        prev_ratio = ratio
    ok("critical-threshold initial-law boundary: complete-graph B=1 exact values reproduced for n=8,16,32,64; full-occupancy/single-seed ratio strictly increases (4.92/2.04 -> 15.24/2.88), so critical scaling is initial-law dependent")


def check_star_bridge(D) -> None:
    sec = D.get("star_single_seed_bridge")
    assert sec is not None, "missing star_single_seed_bridge section"
    rows = sec["rows"]
    assert len(rows) == 5
    for r in rows:
        N = r["N_leaves"]
        K = r["K"]
        lam = F(r["lambda"])
        p_stored = decode(r["P_exact"])
        u_stored = decode(r["suppressed_death_product_exact"])
        p_local = local_star_hit_probability_dense(N, K, lam, F(1))
        u_local = local_suppressed_death_product(N, K, lam, F(1))
        assert p_stored == p_local, f"star hit probability mismatch N={N} K={K} lam={lam}"
        assert u_stored == u_local
        assert F(0) < p_stored <= F(1)
        assert p_stored <= u_stored
        assert r["P_le_suppressed"] is True
        assert r["P_lt_suppressed"] == (p_stored < u_stored)
        if K >= 2:
            assert p_stored < u_stored

    # K=1 boundary: no leaf death is possible before the first leaf, so the
    # suppressed-death chain agrees exactly with the true chain.
    p_k1 = local_star_hit_probability_dense(8, 1, F(3, 2), F(1))
    u_k1 = local_suppressed_death_product(8, 1, F(3, 2), F(1))
    assert p_k1 == u_k1 == F(3, 2) * 8 / (F(3, 2) * 8 + 1)

    ex = sec.get("exact_N32_lambda1_K16_example")
    assert ex is not None
    assert ex["N_leaves"] == 32 and ex["K"] == 16 and F(ex["lambda"]) == 1
    p32 = decode(ex["P_exact"])
    u32 = decode(ex["suppressed_death_product_exact"])
    assert p32 == F(9502720, 27544209)
    assert p32 == local_star_hit_probability_dense(32, 16, F(1), F(1))
    assert u32 == F(17, 33)
    assert p32 < u32
    assert ex["P_le_suppressed"] is True and ex["P_lt_suppressed"] is True

    # Exact rational certificate that P < e^{-1}: P < 25/68 < e^{-1}.
    # The upper bound e < 68/25 follows from the finite Taylor sum plus a
    # geometric bound on the tail from n=9 onward.
    taylor = sum((F(1, math.factorial(n)) for n in range(9)), F(0))
    tail = F(1, math.factorial(9)) * F(10, 9)
    assert taylor + tail < F(68, 25)
    assert p32 < F(25, 68)
    assert ex["P_lt_25_over_68"] is True and ex["P_lt_e_inv"] is True
    ok(
        "star single-seed bridge: exact hit probabilities match independent dense first-step solves; "
        "suppressed-leaf-death product verified as an upper bound (not lower); "
        "N=32, lambda=1, K=16 exact P=9502720/27544209 < 17/33 and < 25/68 < e^{-1} "
        "(exact Taylor certificate e<68/25)"
    )


def check_star_initial_law_boundary(D) -> None:
    sec = D.get("star_initial_law_boundary")
    assert sec is not None, "missing star_initial_law_boundary section"
    fe = sec["first_event_extinction"]
    rows = fe["rows"]
    assert [r["N_leaves"] for r in rows] == [8, 16, 32, 64]
    for r in rows:
        N = r["N_leaves"]
        hub, leaf = local_star_first_event_extinction(N, F(1), F(1))
        assert decode(r["hub_seed_first_event_extinction_exact"]) == hub == F(1, N + 1)
        assert decode(r["leaf_seed_first_event_extinction_exact"]) == leaf == F(1, 2)
        assert r["n_vertices"] == N + 1 and F(r["lambda"]) == 1
    # General lambda formula check (independent rate ratio) at two nontrivial rates.
    for N, lam in ((8, F(2)), (8, F(1, 2))):
        hub, leaf = local_star_first_event_extinction(N, lam, F(1))
        assert hub == F(1) / (F(1) + lam * F(N))
        assert leaf == F(1) / (F(1) + lam)

    cond = sec["conditional_leaf_formation"]
    p_t = F(cond["p_t_exact"])
    assert p_t == F(4, 9)
    p_check = sp.simplify(sp.Rational(1, 2) * (1 - sp.exp(-2 * sp.log(3))))
    assert p_check == sp.Rational(4, 9)
    assert decode(cond["hub_interval_survival_probability_exact"]) == F(1, 3)
    crows = cond["rows"]
    assert [r["N_leaves"] for r in crows] == [8, 16, 32, 64]
    prev = F(0)
    for r in crows:
        N = r["N_leaves"]
        K = r["K"]
        assert K == N // 4
        tail = local_binomial_tail(N, K, p_t)
        assert decode(r["P_Bin_ge_K_exact"]) == tail
        assert tail > prev
        prev = tail
    assert prev > F(999, 1000)
    ok(
        "star initial-law boundary: hub-seed first-event extinction exactly 1/(N+1) at unit rates "
        "(vs leaf seed 1/2, independent of N; 1/(1+lambda*N) vs 1/(1+lambda) generally); "
        "conditional leaf count Bin(N,4/9) at beta=delta=1, t=log(3) recomputed exactly for "
        "N=8,16,32,64 with K=floor(N/4), tails strictly increasing and > 999/1000 at N=64"
    )


def check_geometry_tables(D) -> None:
    g = D["geometry"]
    rows = g["matched_budget_rows"]
    # basic invariants
    assert all(r["matched_B_check_ok"] for r in rows)
    assert all(decode(r["E_uniform_single_seed_exact"]) > 0 for r in rows)
    assert all(
        decode(r["E_all_infected_exact"]) >= decode(r["E_uniform_single_seed_exact"])
        for r in rows
    )
    ok("geometry: all matched_B identity flags exact; all expected times positive; E_all >= E_uniform for every stored row")

    # matched budget identity recomputed from edges
    for r in rows:
        n = r["n"]
        m_edges = r["m_edges"]
        beta = decode(r["beta_exact"])
        B = F(r["matched_B"])
        assert F(2) * beta * m_edges / n == B
        # average initial activation rate from a uniformly random single seed equals B
        if r["geometry"] in ("ring", "path", "grid2x3", "complete", "star"):
            edges = make_edges(r["geometry"], n)
            deg = [0] * n
            for u, v in edges:
                deg[u] += 1
                deg[v] += 1
            avg_rate = sum(beta * d for d in deg) / n
            assert avg_rate == B
    ok("geometry: for ring/path/grid/complete/star stored beta exactly satisfies 2*beta*m/n = B = uniform-seed average initial activation rate")

    # recompute stored ring/path/grid rows with models GraphChain
    spec = {
        "ring": (M.graph_edges_ring, M.graph_gens_ring),
        "path": (M.graph_edges_path, M.graph_gens_path),
        "grid2x3": (lambda n: M.graph_edges_grid_2x3(), lambda n: M.graph_gens_grid_2x3()),
    }
    chains = {}
    for r in rows:
        gname = r["geometry"]
        n = r["n"]
        if gname not in spec:
            continue
        key = (gname, n)
        if key not in chains:
            ef, gf = spec[gname]
            ch = M.GraphChain(n, ef(n), gf(n))
            chains[key] = ch
        ch = chains[key]
        beta = decode(r["beta_exact"])
        res = ch.solve(beta, 1)
        assert ch.uniform_single_seed(res["time"]) == decode(r["E_uniform_single_seed_exact"])
        assert ch.all_infected(res["time"]) == decode(r["E_all_infected_exact"])
    ok("geometry: all stored ring/path/grid matched-budget exact values recomputed unchanged")

    # quotient invariance for all graph quotient geometries and all stored n
    for (gname, n), ch in chains.items():
        assert ch.verify_quotient_invariance(F(1), F(1)) is True
    ok("geometry: exact orbit-quotient invariance verified on every micro state for all ring/path/grid instances")

    # star lumping against labelled micro states (n=5 leaves=4)
    assert local_star_micro_rates_match(4, F(3, 2), F(1)) is True
    ok("geometry: star (hub, leaf-count) lumping exact against all 32 labelled micro states (N=4 leaves, beta=3/2, delta=1)")

    # recompute complete rows via independent product-sum / dense birth-death
    for r in rows:
        if r["geometry"] != "complete":
            continue
        n = r["n"]
        beta = decode(r["beta_exact"])
        lam_ball = beta * n  # alpha(k)=beta*k*(n-k), d_k=k

        def bb(k, n=n, beta=beta):
            return F(0) if k >= n else beta * k * (n - k)

        def dd(k):
            return F(k)

        e1 = local_bd_time_recurrence(n, bb, dd, 1)
        eall = local_bd_time_recurrence(n, bb, dd, n)
        assert e1 == decode(r["E_uniform_single_seed_exact"])
        assert eall == decode(r["E_all_infected_exact"])
        # cross-check against Ball product formula in SIS convention
        ball = F(0)
        prod = F(1)
        for j in range(1, n + 1):
            total_term = prod / j
            ball += total_term
            if j < n:
                prod *= F(lam_ball * (n - j), n)
        assert ball == e1
    ok("geometry: all stored complete-graph rows match independent birth-death recurrence and Ball-Britton-Neal SIS product formula")

    # recompute star rows with local independent star equations
    star_cache = {}
    for r in rows:
        if r["geometry"] != "star":
            continue
        n = r["n"]
        N = n - 1
        beta = decode(r["beta_exact"])
        key = (N, beta)
        if key not in star_cache:
            star_cache[key] = local_star_solve(N, beta, F(1))
        tm, ev = star_cache[key]
        assert tm[(1, 0)] == decode(r["E_hub_seed_exact"])
        assert tm[(0, 1)] == decode(r["E_leaf_seed_exact"])
        uni = (tm[(1, 0)] + F(N) * tm[(0, 1)]) / F(N + 1)
        assert uni == decode(r["E_uniform_single_seed_exact"])
        assert tm[(1, N)] == decode(r["E_all_infected_exact"])
    ok("geometry: all stored star rows match independent dense solve of the exact (hub, leaf-count) equations")

    # full labelled-state micro solves n=6 for all five geometries at B=2
    n = 6
    for gname in ("ring", "path", "grid2x3", "complete", "star"):
        edges = make_edges(gname, n)
        m_edges = len(edges)
        B = F(2)
        beta = B * n / (2 * m_edges)
        # find stored row
        row = None
        for r in rows:
            if r["geometry"] == gname and r["n"] == n and F(r["matched_B"]) == B:
                row = r
                break
        assert row is not None
        tm, ev = local_micro_time_and_events(n, edges, beta, F(1))
        uni_time = sum(tm[1 << v] for v in range(n)) / n
        all_time = tm[(1 << n) - 1]
        assert uni_time == decode(row["E_uniform_single_seed_exact"])
        assert all_time == decode(row["E_all_infected_exact"])
        # UES at unit rates is a separate solve; check stored n=6 events too
        tm_u, ev_u = local_micro_time_and_events(n, edges, F(1), F(1))
        uni_ev = sum(ev_u[1 << v] for v in range(n)) / n
        all_ev = ev_u[(1 << n) - 1]
        ues_row = None
        for ur in g["ues_unit_rate_rows"]:
            if ur["geometry"] == gname and ur["n"] == n:
                ues_row = ur
                break
        assert ues_row is not None
        assert uni_ev == decode(ues_row["E_uniform_single_seed_events_exact"])
        assert all_ev == decode(ues_row["E_all_infected_events_exact"])
    ok("geometry: full labelled 2^6=64-state exact micro solves match stored n=6 time and UES-event values for ring, path, grid, complete, star")

    # exact scaling identity E(delta,beta) = delta^{-1} E(1, beta/delta)
    for gname, n in (("ring", 6), ("star", 6)):
        if gname == "ring":
            ch = M.GraphChain(n, M.graph_edges_ring(n), M.graph_gens_ring(n))
            t1 = ch.uniform_single_seed(ch.solve(F(3), F(2))["time"])
            t2 = ch.uniform_single_seed(ch.solve(F(3, 2), F(1))["time"])
        else:
            st = M.StarChain(n - 1)
            t1 = st.uniform_single_seed(st.solve(F(3), F(2))["time"])
            t2 = st.uniform_single_seed(st.solve(F(3, 2), F(1))["time"])
        assert t1 == t2 / F(2)
    # monomial scaling
    assert M.monomial_expected(8, 1, 1, F(3), F(2)) == M.monomial_expected(8, 1, 1, F(3, 2), F(1)) / F(2)
    ok("exact rate-rescaling identities: E_{delta,beta} = delta^{-1} E_{1,beta/delta} verified for monomial, ring, star")


def check_ues_and_measure_distinction(D) -> None:
    g = D["geometry"]
    # For ring6 at B=2 matched beta=1, the rate-weighted time and the UES event count at the same unit rates differ.
    row_time = None
    for r in g["matched_budget_rows"]:
        if r["geometry"] == "ring" and r["n"] == 6 and F(r["matched_B"]) == F(2):
            row_time = r
            break
    assert row_time is not None
    t_uni = decode(row_time["E_uniform_single_seed_exact"])
    row_ev = None
    for r in g["ues_unit_rate_rows"]:
        if r["geometry"] == "ring" and r["n"] == 6:
            row_ev = r
            break
    assert row_ev is not None
    ev_uni = decode(row_ev["E_uniform_single_seed_events_exact"])
    assert t_uni != ev_uni
    ok("declared-measure distinction: ring n=6, unit rates (beta=delta=1) has rate-weighted E_uniform != UES expected event count (exact rationals differ)")

    # complete-graph UES event values are exact integers in n=6,8? check exact values stored
    for r in g["ues_unit_rate_rows"]:
        if r["geometry"] == "complete":
            v = decode(r["E_uniform_single_seed_events_exact"])
            assert v.denominator == 1
    ok("complete-graph UES expected event counts from one seed are exact integers at n=6,8")


def check_numeric_flags(D) -> None:
    nd = D["numeric_diagnostics"]
    assert nd["label"] == "numeric_diagnostic_float_not_exact"
    # Ball/Doering subcritical convergence should be close at n=256: ratio in (0.9,1.1)
    for r in nd["ball_doering_sis_reproduction"]:
        if r["lambda"] == 0.5 and r["n"] == 256:
            assert 0.9 < r["ratio_E1_over_ref"] < 1.1
        if r["lambda"] == 2.0 and r["n"] == 256:
            assert 0.9 < r["ratio_E1_over_ref"] < 1.1
    # star log-rate diagnostic should be positive and finite
    for r in nd["star_log_rate_diagnostic"]:
        assert r["log_E_all_over_N_float"] > 0
        assert r["jo_c_lambda_float"] > 0
        assert abs(r["log_E_all_over_N_float"] - r["jo_c_lambda_float"]) < 0.2
    ok("numeric diagnostics (float, not load-bearing): Ball/Doering subcritical/supercritical ratios near 1 at n=256; star log-rate within 0.2 of Jo c_lambda at n<=16")


def check_degree_budget_accounting(D) -> None:
    sec = D.get("degree_budget_accounting")
    assert sec is not None, "missing degree_budget_accounting section"
    rows = sec["rows"]
    assert len(rows) == 9, "expected 4 geometries at n=6,8 plus grid2x3 at n=6"
    seen = set()
    for r in rows:
        name, n = r["geometry"], r["n"]
        seen.add((name, n))
        edges = make_edges(name, n)
        m_edges = len(edges)
        deg = local_degrees(n, edges)
        assert r["m_edges"] == m_edges
        assert F(r["avg_degree_exact"]) == F(2 * m_edges, n)
        assert r["degree_sequence_sorted"] == sorted(deg)
        dist: Dict[str, int] = {}
        for d in deg:
            dist[str(d)] = dist.get(str(d), 0) + 1
        assert r["degree_distribution"] == dist
        assert r["max_degree"] == max(deg)
        assert r["diameter"] == local_diameter(n, edges)
        assert F(r["matched_B"]) == 1
        beta = decode(r["beta_at_matched_B1_exact"])
        # Independent matched-B=1 per-edge rate: B*n/(2*m) = n/(2m).
        assert beta == F(n, 2 * m_edges)
        assert F(2) * beta * F(m_edges) / F(n) == 1
        avg = F(2 * m_edges, n)
        assert beta * avg == 1
        assert decode(r["beta_times_avg_degree_exact"]) == 1
        assert r["beta_times_avg_degree_equals_B"] is True
        assert decode(r["uniform_seed_initial_rate_exact"]) == 1
        assert decode(r["total_2beta_edges_exact"]) == F(n)
        assert r["total_2beta_edges_equals_nB"] is True
    assert seen == {
        ("ring", 6), ("path", 6), ("star", 6), ("complete", 6), ("grid2x3", 6),
        ("ring", 8), ("path", 8), ("star", 8), ("complete", 8),
    }

    # The corrected n=8 accounting: ring and star do NOT have the same
    # average degree (2 versus 7/4), nor the same per-edge rate.
    rs = sec["ring_vs_star_n8"]
    assert rs["ring_avg_degree_exact"] == "2"
    assert rs["star_avg_degree_exact"] == "7/4"
    assert F(rs["avg_degree_difference_exact"]) == F(1, 4)
    assert rs["same_avg_degree"] is False
    assert rs["ring_m_edges"] == 8 and rs["star_m_edges"] == 7
    assert decode(rs["ring_beta_at_B1_exact"]) == F(1, 2)
    assert decode(rs["star_beta_at_B1_exact"]) == F(4, 7)
    assert decode(rs["beta_ratio_star_over_ring_exact"]) == F(8, 7)
    assert rs["ring_diameter"] == 4 and rs["star_diameter"] == 2
    assert rs["ring_degree_distribution"] == {"2": 8}
    assert rs["star_degree_distribution"] == {"1": 7, "7": 1}
    assert rs["path_avg_degree_equals_star"] is True
    assert rs["path_beta_equals_star_at_matched_B"] is True
    assert rs["path_diameter"] == 7
    assert rs["path_degree_distribution"] == {"1": 2, "2": 6}
    assert rs["path_degree_distribution"] != rs["star_degree_distribution"]

    # Existing orbits_info agrees with the corrected degrees.
    oi = D["geometry"]["orbits_info"]
    assert oi["ring_n8"]["avg_degree_exact"] == "2"
    assert oi["star_n8"]["avg_degree_exact"] == "7/4"
    assert oi["path_n8"]["avg_degree_exact"] == "7/4"
    ok(
        "degree/budget accounting: B=2*beta*m/n=beta*average_degree=uniform-seed initial rate, "
        "not average degree; at n=8 ring avg degree 2 vs star 7/4 (difference 1/4), beta 1/2 vs 4/7 "
        "(ratio 8/7), diameters 4 vs 2; path n=8 shares avg degree 7/4 and beta 4/7 with star but "
        "has degree distribution {1:2,2:6}, diameter 7 vs star {1:7,7:1}, diameter 2"
    )


def check_matched_rate_boundary(D) -> None:
    sec = D.get("matched_rate_boundary")
    assert sec is not None, "missing matched_rate_boundary section"
    rows = sec["rows"]
    assert [r["n"] for r in rows] == [6, 8, 10, 16, 32, 64]
    c = F(3, 2)  # stored placeholder for symbolic lambda_c(Z)
    for r in rows:
        n = r["n"]
        b = F(2) * c
        assert decode(r["b_exact"]) == b
        ring_beta = b / F(2)
        path_beta = b * F(n, 2 * (n - 1))
        assert decode(r["ring_beta_exact"]) == ring_beta == c
        assert decode(r["path_beta_exact"]) == path_beta
        assert path_beta > ring_beta
        assert decode(r["path_minus_ring_beta_exact"]) == c / F(n - 1)
        assert decode(r["path_over_ring_beta_ratio_exact"]) == F(n, n - 1)
        assert r["ring_beta_size_dependent"] is False
        assert r["path_beta_size_dependent"] is True
        assert r["ring_beta_equals_placeholder_c"] is True
        assert r["path_beta_gt_placeholder_c"] is True
        bcrit = decode(r["path_finite_n_critical_budget_exact"])
        assert bcrit == F(2) * c * F(n - 1, n)
        assert bcrit < b
        assert decode(r["b_minus_path_finite_n_critical_budget_exact"]) == F(2) * c / F(n)
        assert r["path_finite_n_critical_budget_lt_b"] is True

    # Algebraic identities hold for arbitrary rational placeholders c, not
    # just the stored c=3/2; none is a claim about the numerical value of
    # lambda_c(Z).
    for c_alt in (F(2), F(5, 3), F(7, 4)):
        for n in (6, 8, 16, 64):
            b = F(2) * c_alt
            # ring matched beta = b*n/(2*n) = c_alt, independent of n
            assert b * F(n, 2 * n) == c_alt
            # path matched beta = b*n/(2*(n-1)) > c_alt, size-dependent
            beta_path = b * F(n, 2 * (n - 1))
            assert beta_path == c_alt * F(n, n - 1) > c_alt
            assert beta_path - c_alt == c_alt / F(n - 1)
            # finite-n critical budget solving beta_path(b)=c_alt
            bcrit = F(2) * c_alt * F(n - 1, n)
            assert bcrit < b
            assert bcrit * F(n, 2 * (n - 1)) == c_alt
            assert b - bcrit == F(2) * c_alt / F(n)

    tr = sec["fixed_rate_critical_transfer"]
    assert "fixed lambda=lambda_c(Z)" in tr["source_statement"]
    assert "full-occupancy" in tr["source_statement"]
    assert "does not transfer directly" in tr["path_at_b_c"]
    assert "tau_n/n^4 -> 0 does not transfer" in tr["path_at_b_c"]
    assert "not separately claimed" in tr["ring_at_b_c"]
    ok(
        "matched rate boundary: ring beta=b/2 is size-independent; path beta_n=b*n/(2(n-1)) "
        "is size-dependent and >b/2, with ratio n/(n-1); at b=b_c=2c (placeholder c) ring beta=c "
        "and path beta=c*n/(n-1)>c, finite-n path critical budget 2c(n-1)/n<b; exact algebra "
        "verified for multiple rational placeholders; fixed-rate critical transfer recorded only "
        "as monotone full-occupancy lower bound tau/n->infinity, with tau/n^4->0 not transferred/claimed "
        "and no finite-box single-seed critical law"
    )


def main() -> None:
    D = json.loads(DATA.read_text(encoding="utf-8"))
    check_meta_and_monomial(D)
    check_subcritical_limit(D)
    check_initial_law_boundary(D)
    check_star_bridge(D)
    check_star_initial_law_boundary(D)
    check_geometry_tables(D)
    check_ues_and_measure_distinction(D)
    check_numeric_flags(D)
    check_degree_budget_accounting(D)
    check_matched_rate_boundary(D)
    print("VERIFY A6 PASS")
    for i, c in enumerate(CHECKS, 1):
        print(f" {i:2d}. {c}")


if __name__ == "__main__":
    main()
