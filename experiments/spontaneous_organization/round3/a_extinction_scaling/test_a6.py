#!/usr/bin/env python3
"""Contract tests for Round 3 A6 exact models and scaling identities.

Run from this directory:
    PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider test_a6.py
"""
from __future__ import annotations

import math
from fractions import Fraction as F

import pytest
import sympy as sp

import models as M


def test_monomial_exact_formula_and_critical_identities():
    # recurrence/product-sum/closed all agree and exact lambda=1 identities
    for a in (0, 1, 2):
        for b in (0, 1, 2):
            for lam in (F(1, 2), F(1), F(2)):
                for n in (1, 4, 8):
                    e1 = M.monomial_expected(n, a, b, lam, 1)
                    assert e1 == M.monomial_product_sum(n, a, b, lam, 1)
                    assert e1 == M.monomial_e1_closed(n, a, b, lam, 1)
                    assert e1 > 0
    for n in (1, 4, 8, 16):
        assert M.monomial_expected(n, 0, 0, 1, 1) == F(n)
        assert M.monomial_expected(n, 1, 1, 1, 1) == M.harmonic(n)
        assert M.monomial_expected(n, 2, 2, 1, 1) == sum(
            (F(1, j * j) for j in range(1, n + 1)), F(0)
        )


def test_monomial_threshold_class_boundaries():
    # gamma < 0: bounded for all lambda; representative exact monotone bounded values
    v4 = M.monomial_expected(4, 0, 1, 2)
    v8 = M.monomial_expected(8, 0, 1, 2)
    v16 = M.monomial_expected(16, 0, 1, 2)
    assert v4 < v8 < v16 < F(4)
    # gamma > 0: superexponential; (2,1), lam=2 term domination
    assert M.monomial_expected(16, 2, 1, 2) > F(10) ** 9
    # gamma = 0: subcritical bounded, critical classes by alpha, supercritical exponential
    assert M.monomial_expected(16, 1, 1, F(1, 2)) < F(2)
    assert M.monomial_expected(16, 0, 0, 1) == F(16)
    assert M.monomial_expected(16, 1, 1, 1) == M.harmonic(16)
    assert M.monomial_expected(16, 2, 2, 1) < F(2)
    # lambda=2 exponential: doubling n roughly squares growth for constant-rate case
    assert M.monomial_expected(8, 0, 0, 2) == F(2 ** 8 - 1)
    assert M.monomial_expected(16, 0, 0, 2) == F(2 ** 16 - 1)


def test_basal_closed_forms_and_threshold_order():
    for n in (1, 4, 8, 16):
        assert M.basal_expected(n, 1, 1) == F(n)
        assert M.basal_expected(n, 1, 2) == F(n * (n + 3), 4)
        assert M.basal_expected(n, 1, 3) == F(n * (n * n + 6 * n + 11), 18)
        for m in (1, 2, 3):
            assert M.basal_expected(n, 1, m) == M.basal_expected_product(n, 1, m)
    # subcritical bounded, supercritical increasing
    assert M.basal_expected(16, F(1, 2), 3) < F(30)
    assert M.basal_expected(16, 2, 1) > M.basal_expected(8, 2, 1)


def test_complete_graph_matches_sis_product_formula():
    # complete b_k = beta*k*(n-k) corresponds to SIS lambda = beta*n (delta=1)
    for n in (4, 6, 8):
        for lam in (F(1, 2), F(1), F(3, 2), F(2)):
            beta = lam / F(n)
            e1 = M.complete_expected(n, beta, 1, 1)
            ball = F(0)
            prod = F(1)
            for j in range(1, n + 1):
                ball += prod / F(j)
                if j < n:
                    prod *= lam * F(n - j, n)
            assert e1 == ball


def test_star_lumped_chain_matches_labelled_micro_transitions():
    for N in (2, 3, 4):
        beta, delta = F(3, 2), F(1)
        st = M.StarChain(N)
        n = N + 1
        adj = [[] for _ in range(n)]
        for v in range(1, n):
            adj[0].append(v)
            adj[v].append(0)
        for mask in range(1 << n):
            o = (mask >> 0) & 1
            k = sum((mask >> v) & 1 for v in range(1, n))
            micro = {}
            for v in range(n):
                if (mask >> v) & 1:
                    tgt = mask ^ (1 << v)
                    key = ((tgt >> 0) & 1, sum((tgt >> u) & 1 for u in range(1, n)))
                    micro[key] = micro.get(key, F(0)) + delta
                else:
                    cnt = sum(1 for u in adj[v] if (mask >> u) & 1)
                    if cnt:
                        tgt = mask | (1 << v)
                        key = ((tgt >> 0) & 1, sum((tgt >> u) & 1 for u in range(1, n)))
                        micro[key] = micro.get(key, F(0)) + beta * cnt
            expected = st.rates((o, k), beta, delta) if (o, k) != (0, 0) else {}
            assert {s: v for s, v in micro.items() if v != 0} == expected


def test_graph_orbit_quotient_matches_full_micro_solve_n6():
    cases = [
        ("ring", M.graph_edges_ring(6), M.graph_gens_ring(6)),
        ("path", M.graph_edges_path(6), M.graph_gens_path(6)),
        ("grid", M.graph_edges_grid_2x3(), M.graph_gens_grid_2x3()),
    ]
    for name, edges, gens in cases:
        beta, delta = F(1, 2), F(1)
        ch = M.GraphChain(6, edges, gens)
        assert ch.verify_quotient_invariance(beta, delta)
        q = ch.solve(beta, delta)["time"]
        mic = M.micro_graph_expected(6, edges, beta, delta)["time"]
        for mask in range(1 << 6):
            assert q[ch.oid[mask]] == mic[mask], f"{name} mask {mask}"


def test_matched_budget_identity_and_scale_covariance():
    for gname, edges, n in [
        ("ring", M.graph_edges_ring(6), 6),
        ("path", M.graph_edges_path(6), 6),
        ("star", [(0, v) for v in range(1, 6)], 6),
    ]:
        m_edges = len(edges)
        B = F(2)
        beta = M.matched_beta(B, m_edges, n)
        assert M.matcher_budget(beta, m_edges, n) == B
        deg = [0] * n
        for u, v in edges:
            deg[u] += 1
            deg[v] += 1
        assert sum(beta * d for d in deg) / n == B
    # exact rate-rescaling E(delta,beta) = delta^{-1} E(1,beta/delta)
    ch = M.GraphChain(6, M.graph_edges_ring(6), M.graph_gens_ring(6))
    t1 = ch.uniform_single_seed(ch.solve(F(3, 2), F(2))["time"])
    t2 = ch.uniform_single_seed(ch.solve(F(3, 4), F(1))["time"])
    assert t1 == t2 / F(2)
    assert M.monomial_expected(8, 1, 1, F(3, 2), F(2)) == M.monomial_expected(
        8, 1, 1, F(3, 4), F(1)
    ) / F(2)


def test_degree_budget_accounting_ring_vs_star_n8():
    # At matched B, B = 2*beta*|E|/n = beta*average_degree equals the
    # uniform-seed expected initial rate, NOT average degree across graphs.
    n = 8
    ring_edges = M.graph_edges_ring(n)
    path_edges = M.graph_edges_path(n)
    star_edges = [(0, v) for v in range(1, n)]
    complete_edges = [(i, j) for i in range(n) for j in range(i + 1, n)]
    assert M.graph_avg_degree(n, ring_edges) == F(2)
    assert M.graph_avg_degree(n, star_edges) == F(7, 4)
    assert M.graph_avg_degree(n, path_edges) == F(7, 4)
    assert M.graph_avg_degree(n, complete_edges) == F(7)
    assert M.graph_degrees(n, ring_edges) == [2] * 8
    assert M.graph_degree_distribution(n, ring_edges) == {2: 8}
    assert M.graph_degree_distribution(n, star_edges) == {1: 7, 7: 1}
    assert M.graph_degree_distribution(n, path_edges) == {1: 2, 2: 6}
    assert M.graph_diameter(n, ring_edges) == 4
    assert M.graph_diameter(n, star_edges) == 2
    assert M.graph_diameter(n, path_edges) == 7
    assert M.graph_diameter(n, complete_edges) == 1
    # Matched B=1: ring beta=1/2, star/path beta=4/7, ratio 8/7.
    B = F(1)
    beta_ring = M.matched_beta(B, len(ring_edges), n)
    beta_path = M.matched_beta(B, len(path_edges), n)
    beta_star = M.matched_beta(B, len(star_edges), n)
    beta_complete = M.matched_beta(B, len(complete_edges), n)
    assert beta_ring == F(1, 2)
    assert beta_star == F(4, 7) == beta_path
    assert beta_complete == F(1, 7)
    assert beta_star / beta_ring == F(8, 7)
    for edges, beta in [
        (ring_edges, beta_ring),
        (path_edges, beta_path),
        (star_edges, beta_star),
        (complete_edges, beta_complete),
    ]:
        avg = M.graph_avg_degree(n, edges)
        deg = M.graph_degrees(n, edges)
        assert M.matcher_budget(beta, len(edges), n) == B
        assert beta * avg == B
        assert sum(beta * F(d) for d in deg) / n == B
        assert F(2) * beta * len(edges) == n * B
    assert beta_ring * M.graph_avg_degree(n, ring_edges) == 1
    assert beta_star * M.graph_avg_degree(n, star_edges) == 1


def test_matched_rate_path_size_dependence_and_critical_budget():
    # Arbitrary rational c stands in for the symbolic threshold lambda_c(Z);
    # no numerical value of lambda_c(Z) is asserted.
    for c in (F(2), F(5, 3), F(7, 4)):
        for n in (6, 8, 10, 16, 64):
            b = 2 * c
            # ring C_n: |E|=n, beta = b*n/(2n) = b/2 = c, independent of n.
            beta_ring = M.matched_beta(b, n, n)
            assert beta_ring == c
            # path P_n: |E|=n-1, beta_n = b*n/(2(n-1)) > b/2, size-dependent.
            beta_path = M.matched_beta(b, n - 1, n)
            assert beta_path == c * F(n, n - 1)
            assert beta_path > beta_ring
            assert beta_path - beta_ring == c / F(n - 1)
            assert beta_path / beta_ring == F(n, n - 1)
            # Solving beta_path(b)=c gives finite-n critical budget
            # b_c^{path}(n)=2c(n-1)/n < b=2c.
            bcrit = M.path_finite_n_critical_budget(c, n)
            assert bcrit == F(2) * c * F(n - 1, n)
            assert bcrit < b
            assert b - bcrit == F(2) * c / F(n)
            assert M.matched_beta(bcrit, n - 1, n) == c
            # At b=bcrit the ring rate is below c, not critical.
            assert M.matched_beta(bcrit, n, n) == c * F(n - 1, n) < c
    with pytest.raises(ValueError):
        M.path_finite_n_critical_budget(F(1), 1)


def test_declared_measures_time_vs_ues_event_count():
    # unit-rate ring n=6: expected absorption time and expected UES jump count differ
    ch = M.GraphChain(6, M.graph_edges_ring(6), M.graph_gens_ring(6))
    res = ch.solve(1, 1, want_events=True)
    t = ch.uniform_single_seed(res["time"])
    ev = ch.uniform_single_seed(res["events"])
    assert t != ev
    # complete-graph UES expected event counts from one seed are exact integers
    assert M.complete_expected_events(6, 1).denominator == 1
    assert M.complete_expected_events(8, 1).denominator == 1
    # harmonic-number pure-decay boundary identity (zero births)
    assert M.bd_expected_time(8, lambda k: F(0), lambda k: F(k), 8) == M.harmonic(8)


def test_gamma0_subcritical_limit_factor():
    # alpha=beta=0, delta=1, lambda=1/2: E1(n)=2*(1-2^{-n}) -> 2 (not 1).
    for n in (1, 4, 8, 16, 32, 64):
        e1 = M.monomial_expected(n, 0, 0, F(1, 2), 1)
        assert e1 == F(2) - F(1, 2 ** (n - 1))
        assert e1 < F(2)
    assert M.monomial_zero_exponent_limit(F(1, 2), 1) == F(2)
    assert M.monomial_expected(64, 0, 0, F(1, 2), 1) > F(1999, 1000)
    # Symbolic corrected limits (1/(delta*lambda))*Li_alpha(lambda).
    assert sp.simplify(
        sp.expand_func(M.monomial_subcritical_limit(0, F(1, 2), 1)) - 2
    ) == 0
    assert sp.simplify(
        sp.expand_func(M.monomial_subcritical_limit(1, F(1, 2), 1))
        - 2 * sp.log(2)
    ) == 0
    assert sp.simplify(
        sp.expand_func(M.monomial_subcritical_limit(2, F(1, 2), 1))
        - (sp.pi ** 2 / 6 - sp.log(2) ** 2)
    ) == 0
    # Finite n=64 values are near the corrected limits, far from the naive
    # missing-factor values (log 2 ~ 0.693 and Li_2(1/2) ~ 0.582).
    assert F(138, 100) < M.monomial_expected(64, 1, 1, F(1, 2), 1) < F(139, 100)
    assert F(116, 100) < M.monomial_expected(64, 2, 2, F(1, 2), 1) < F(117, 100)
    with pytest.raises(ValueError):
        M.monomial_subcritical_limit(1, 1)
    with pytest.raises(ValueError):
        M.monomial_zero_exponent_limit(F(1), 1)


def test_critical_initial_law_boundary_complete_graph():
    # Matched critical-threshold budget B=1: beta=1/(n-1), lambda_B=n/(n-1)->1.
    # Exact finite-n values show an increasing full-occupancy/single-seed ratio,
    # illustrating that critical scaling is indexed by the initial law.
    ratios = []
    for n in (8, 16, 32, 64):
        beta = F(1, n - 1)
        e1 = M.complete_expected(n, beta, 1, 1)
        eall = M.complete_expected(n, beta, 1, n)
        assert eall > e1
        ratios.append(eall / e1)
    assert all(b > a for a, b in zip(ratios, ratios[1:]))


def test_discrete_threshold_class_labels():
    assert M.monomial_class(0, 1, F(2)) == "bounded_all_lambda"
    assert M.monomial_class(2, 1, F(1, 100)) == "superexponential_all_lambda"
    assert M.monomial_class(1, 1, F(1, 2)) == "bounded_subcritical"
    assert M.monomial_class(1, 1, F(1)) == "logarithmic_critical"
    assert M.monomial_class(0, 0, F(1)) == "polynomial_critical"
    assert M.monomial_class(2, 2, F(1)) == "bounded_critical"
    assert M.monomial_class(1, 1, F(2)) == "exponential_supercritical"


def test_star_hit_probability_exact_and_suppressed_upper_bound_direction():
    # Exact auditor example: N=32 leaves, lambda=1, K=16.
    p = M.star_hit_probability(32, 16, 1, 1)
    assert p == F(9502720, 27544209)
    u = M.star_suppressed_death_product(32, 16, 1, 1)
    assert u == F(17, 33)
    # Suppressing leaf deaths makes reaching K easier: U is an upper bound,
    # not a lower bound.  Thus the exact value is below e^{-1}.
    assert p < u
    assert p < F(25, 68)
    # Exact rational certificate 25/68 < e^{-1}, from e < 68/25:
    # sum_{n=0}^8 1/n! + (10/9)/9! < 68/25.
    taylor = sum((F(1, math.factorial(n)) for n in range(9)), F(0))
    assert taylor + F(1, math.factorial(9)) * F(10, 9) < F(68, 25)
    # K=1: no leaf death can occur before the first leaf, so equality holds.
    assert M.star_hit_probability(8, 1, F(3, 2), 1) == F(3, 2) * 8 / (F(3, 2) * 8 + 1)
    assert M.star_suppressed_death_product(8, 1, F(3, 2), 1) == M.star_hit_probability(
        8, 1, F(3, 2), 1
    )
    # Probability decreases in K and depends on beta,delta only through lambda.
    for N in (8, 16):
        vals = [M.star_hit_probability(N, K, F(3, 2), 1) for K in range(1, N + 1)]
        assert all(vals[i] > vals[i + 1] for i in range(len(vals) - 1))
    assert M.star_hit_probability(16, 8, F(3), F(2)) == M.star_hit_probability(
        16, 8, F(3, 2), 1
    )
    with pytest.raises(ValueError):
        M.star_hit_probability(4, 0, 1, 1)
    with pytest.raises(ValueError):
        M.star_hit_probability(4, 5, 1, 1)


def test_star_hub_vs_leaf_first_event_and_conditional_leaf_formation():
    # Unit rates: hub seed first-event extinction is 1/(N+1) (vanishes with N),
    # unlike a leaf seed, whose first-event extinction is 1/2 for every N.
    for N in (4, 8, 16, 32, 64):
        probs = M.star_first_event_extinction(N, 1, 1)
        assert probs["hub_seed"] == F(1, N + 1)
        assert probs["leaf_seed"] == F(1, 2)
    # General lambda=beta/delta formulas and consistency with star rate sums.
    for N in (4, 8):
        for lam in (F(1, 2), F(1), F(3, 2), F(2)):
            probs = M.star_first_event_extinction(N, lam, 1)
            assert probs["hub_seed"] == F(1) / (F(1) + lam * N)
            assert probs["leaf_seed"] == F(1) / (F(1) + lam)
            st = M.StarChain(N)
            hub_rates = st.rates((1, 0), lam, 1)
            leaf_rates = st.rates((0, 1), lam, 1)
            assert probs["hub_seed"] == hub_rates[(0, 0)] / sum(
                hub_rates.values(), F(0)
            )
            assert probs["leaf_seed"] == leaf_rates[(0, 0)] / sum(
                leaf_rates.values(), F(0)
            )
    assert all(
        M.star_first_event_extinction(N, 1, 1)["hub_seed"]
        > M.star_first_event_extinction(N + 1, 1, 1)["hub_seed"]
        for N in (8, 16, 32)
    )
    # Given hub survival through [0,t], L_t ~ Bin(N,p_t) with
    # p_t = beta/(beta+delta)*(1-exp(-(beta+delta)t)). At beta=delta=1,
    # t=log(3), p_t=4/9 exactly; K=floor(N/4) is macroscopic and the tail ->1.
    t = sp.log(3)
    p_t = sp.simplify(M.star_conditional_leaf_infection_probability(1, 1, t))
    assert p_t == sp.Rational(4, 9)
    tails = []
    for N in (8, 16, 32, 64):
        K = N // 4
        tail = M.binomial_tail_probability(N, K, F(4, 9))
        direct = sum(
            F(math.comb(N, k)) * F(4, 9) ** k * F(5, 9) ** (N - k)
            for k in range(K, N + 1)
        )
        assert tail == direct
        tails.append(tail)
    assert all(a < b for a, b in zip(tails, tails[1:]))
    assert tails[-1] > F(999, 1000)
