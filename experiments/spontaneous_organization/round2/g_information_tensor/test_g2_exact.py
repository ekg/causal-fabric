#!/usr/bin/env python3
"""Pytest checks for Round-2 Program G2 exact results."""
from __future__ import annotations

import json
import sys
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from experiments.spontaneous_organization.round2.g_information_tensor import g2_core as c

RESULTS = HERE / "data" / "g2_results.json"


def test_entropy_arithmetic():
    assert c.format_log2(c.entropy_from_counts((2, 2, 2, 2), 8)) == "2*log2(2)"
    assert c.format_log2(c.entropy_from_counts((4, 4), 8)) == "1*log2(2)"
    assert c.format_log2(c.uniform_tc_exact(frozenset([(0, 0), (1, 1)]))) == "1*log2(2)"


def test_bijection_invariance():
    C = frozenset([(0, 0, 0), (0, 0, 1), (1, 1, 2)])
    base = (c.code_distance(C), c.adversarial_tolerance(C), c.survival_probability(C, Fraction(1, 2)),
            c.decodable_profile(C), c.damage_capacity(C, 1), c.damage_capacity(C, 2),
            c.projection_loss_L1(C), c.cut_rank_spectrum(C), c.format_log2(c.uniform_tc_exact(C)))
    for perm in [(0, 1, 2), (1, 0, 2)]:
        for mbin in ([0, 1], [1, 0]):
            for mtern in ([0, 1, 2], [1, 2, 0], [2, 0, 1], [0, 2, 1]):
                F = c.relabel_symbols(c.permute_sites(C, perm), [mbin, mbin, mtern])
                val = (c.code_distance(F), c.adversarial_tolerance(F), c.survival_probability(F, Fraction(1, 2)),
                       c.decodable_profile(F), c.damage_capacity(F, 1), c.damage_capacity(F, 2),
                       c.projection_loss_L1(F), c.cut_rank_spectrum(F), c.format_log2(c.uniform_tc_exact(F)))
                assert val == base


def test_observation_coarsening_monotone():
    dom = ((0, 1, 2), (0, 1), (0, 1))
    for E in c.all_nonempty_relations(dom):
        obs = c.site_obs(3)
        D0 = c.decodable_sets_obs(E, obs)
        t0 = c.tau_obs(E, obs)
        s0 = c.survival_obs(E, obs, Fraction(1, 2))
        for h in [(0, 0, 1), (0, 1, 0), (1, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1)]:
            obs2 = c.coarsen_obs(obs, [list(h), [0, 1], [0, 1]])
            assert c.decodable_sets_obs(E, obs2) <= D0
            assert c.tau_obs(E, obs2) <= t0
            assert c.survival_obs(E, obs2, Fraction(1, 2)) <= s0


def test_quotient_dichotomy_witnesses():
    dom = ((0, 1, 2), (0, 1), (0, 1))
    # survival / tolerance can fall: two states at distance 2 become distance 1
    E = frozenset([(0, 0, 1), (1, 0, 0)])
    F = c.quotient_relation(E, [(0, 0, 1), [0, 1], [0, 1]])
    assert c.code_distance(E) == 2 and c.code_distance(F) == 1
    assert c.survival_probability(E, Fraction(1, 2)) == Fraction(3, 4)
    assert c.survival_probability(F, Fraction(1, 2)) == Fraction(1, 2)
    # survival / tolerance can rise: three states merge to a distance-2 pair
    E2 = frozenset([(0, 0, 0), (0, 0, 1), (1, 0, 0)])
    F2 = c.quotient_relation(E2, [(0, 0, 1), [0, 1], [0, 1]])
    assert len(F2) == 2 and c.survival_probability(F2, Fraction(1, 2)) == Fraction(1, 2) > \
        c.survival_probability(E2, Fraction(1, 2))
    # kappa_k is non-increasing under every quotient
    for E3 in c.all_nonempty_relations(dom):
        k1, k2 = c.damage_capacity(E3, 1), c.damage_capacity(E3, 2)
        for h in [(0, 0, 1), (0, 1, 0), (1, 0, 0), (1, 1, 0), (1, 0, 1), (0, 1, 1)]:
            G = c.quotient_relation(E3, [list(h), [0, 1], [0, 1]])
            assert c.damage_capacity(G, 1) <= k1
            assert c.damage_capacity(G, 2) <= k2
            assert c.projection_loss_L1(G) <= c.projection_loss_L1(E3)


def test_conditioning_monotone_erasure_and_capacity_witness():
    dom = ((0, 1), (0, 1), (0, 1))
    for E in c.all_nonempty_relations(dom):
        D0 = c.decodable_sets(E)
        s0 = c.survival_probability(E, Fraction(1, 2))
        t0 = c.adversarial_tolerance(E)
        for i in range(3):
            for v in (0, 1):
                F = c.condition_slice(E, i, v)
                if not F:
                    continue
                assert D0 <= c.decodable_sets(F)
                assert c.survival_probability(F, Fraction(1, 2)) >= s0
                assert c.adversarial_tolerance(F) >= t0
    W = frozenset([(0, 0, 0), (0, 0, 1), (0, 1, 1), (1, 1, 0), (1, 1, 1)])
    S = c.condition_slice(W, 2, 0)
    assert c.damage_capacity(W, 1) == 1 and c.damage_capacity(S, 1) == 2
    assert c.projection_loss_L1(W) == 3 and c.projection_loss_L1(S) == 2
    assert c.survival_probability(W, Fraction(1, 2)) == Fraction(1, 8)
    assert c.survival_probability(S, Fraction(1, 2)) == Fraction(3, 4)


def test_duplication_identity_and_monotonicity():
    ground = list(product((0, 1), repeat=3))
    for mask in range(1, 1 << 8):
        E = frozenset(ground[i] for i in range(8) if (mask >> i) & 1)
        for i in range(3):
            F = c.duplicate_coord(E, i)
            for p in (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)):
                s = c.survival_probability(E, p)
                s_i = sum(p ** (3 - len(S)) * (1 - p) ** len(S)
                          for S in c.decodable_sets(E) if i in S)
                sd = c.survival_probability(F, p)
                assert sd == p * s + s_i
                assert sd >= s
            assert c.damage_capacity(F, 1) >= c.damage_capacity(E, 1)
            assert c.adversarial_tolerance(F) >= c.adversarial_tolerance(E)


def test_marginalization_witnesses_and_kappa():
    R3 = frozenset([(0, 0, 0), (1, 1, 1)])
    R2 = c.marginalize(R3, (0, 1))
    assert c.survival_probability(R3, Fraction(1, 2)) == Fraction(7, 8)
    assert c.survival_probability(R2, Fraction(1, 2)) == Fraction(3, 4)
    E = frozenset([(0, 0, 0), (0, 0, 1), (1, 1, 1)])
    F = c.marginalize(E, (0, 1))
    assert c.code_distance(E) == 1 and c.code_distance(F) == 2


def test_union_intersection_and_kappa_directions():
    rels = [frozenset(g) for r in range(1, 5) for g in combinations(product((0, 1), repeat=2), r)]
    up = down = 0
    for A in rels:
        for B in rels:
            U = c.union_relation(A, B)
            assert c.decodable_sets(U) <= (c.decodable_sets(A) & c.decodable_sets(B))
            assert c.adversarial_tolerance(U) <= min(c.adversarial_tolerance(A), c.adversarial_tolerance(B))
            if c.damage_capacity(U, 1) > c.damage_capacity(A, 1):
                up += 1
            elif c.damage_capacity(U, 1) < c.damage_capacity(A, 1):
                down += 1
    assert up > 0 and down > 0


def test_clustering_lift_rule():
    blocks = [(0, 1), (2,)]
    tables = list(product((0, 1), repeat=4))
    ground = list(product((0, 1), repeat=3))
    for mask in range(1, 1 << 8):
        E = frozenset(ground[i] for i in range(8) if (mask >> i) & 1)
        siteD = c.decodable_sets(E)
        for t in tables:
            f = lambda y, t=t: t[y[0] * 2 + y[1]]
            obs = c.block_summary_obs(3, blocks, [f, lambda y: y[0]])
            for S in c.decodable_sets_obs(E, obs):
                union = frozenset(i for j in S for i in blocks[j])
                assert union in siteD


def test_entropy_pair_identical_entropies_different_kappa2():
    enc = json.loads(RESULTS.read_text())["entropy_counterexample"]
    Dy = frozenset(tuple(x) for x in enc["dyadic"]["support"])
    Tr = frozenset(tuple(x) for x in enc["triadic"]["support"])
    for C in (Dy, Tr):
        assert len(C) == 8
        assert c.format_log2(c.entropy_from_counts((2,) * 4, 8)) == "2*log2(2)"
        assert c.code_distance(C) == 2
        assert c.survival_probability(C, Fraction(1, 2)) == Fraction(1, 2)
        assert c.damage_capacity(C, 1) == 8
        assert c.projection_loss_L1(C) == 56
    assert c.damage_capacity(Dy, 2) == 1
    assert c.damage_capacity(Tr, 2) == 2
    for S in [(0,), (1,), (2,), (0, 1), (0, 2), (1, 2), (0, 1, 2)]:
        cnt_d = {}
        cnt_t = {}
        for x in Dy:
            key = tuple(x[i] for i in S)
            cnt_d[key] = cnt_d.get(key, 0) + 1
        for x in Tr:
            key = tuple(x[i] for i in S)
            cnt_t[key] = cnt_t.get(key, 0) + 1
        assert sorted(cnt_d.values()) == sorted(cnt_t.values())


def test_matroid_counterexamples():
    W = frozenset([(0, 0, 0, 0), (0, 0, 0, 1), (0, 1, 1, 0), (1, 0, 1, 1)])
    ms = [set(s) for s in c.minimal_difference_supports(W)]
    assert {frozenset(s) for s in ms} == {frozenset({3}), frozenset({0, 2}), frozenset({1, 2})}
    # circuit elimination fails for C1={0,2}, C2={1,2}, e=2
    assert not any(frozenset({0, 1}) >= frozenset(s) for s in ms)
    even3 = frozenset([(0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0)])
    rep3 = frozenset([(0, 0, 0), (1, 1, 1)])
    assert c.code_distance(even3) == 2 and c.code_distance(rep3) == 3
    assert c.survival_probability(even3, Fraction(1, 2)) == Fraction(1, 2)
    assert c.survival_probability(rep3, Fraction(1, 2)) == Fraction(7, 8)
    # same (n,k) linear codes with different distance and survival
    a = frozenset([(0, 0, 0, 0, 0), (0, 1, 1, 1, 1), (1, 0, 0, 1, 1), (1, 1, 1, 0, 0)])
    b = frozenset([(0, 0, 0, 0, 0), (0, 0, 1, 1, 0), (1, 1, 0, 0, 0), (1, 1, 1, 1, 0)])
    assert c.code_distance(a) == 3 and c.code_distance(b) == 2
    assert c.survival_probability(a, Fraction(1, 2)) == Fraction(3, 4)
    assert c.survival_probability(b, Fraction(1, 2)) == Fraction(9, 16)


def test_ghz_w_tensor_counterexample():
    ghz = frozenset([(0, 0, 0), (1, 1, 1)])
    w = frozenset([(1, 0, 0), (0, 1, 0), (0, 0, 1)])
    assert c.cut_rank_spectrum(ghz) == c.cut_rank_spectrum(w) == (2, 2, 2, 2, 2, 2)
    assert c.code_distance(ghz) == 3 and c.code_distance(w) == 2
    assert c.survival_probability(ghz, Fraction(1, 2)) == Fraction(7, 8)
    assert c.survival_probability(w, Fraction(1, 2)) == Fraction(1, 2)
    assert c.damage_capacity(ghz, 2) == 2 and c.damage_capacity(w, 2) == 1


def test_results_json_consistency():
    R = json.loads(RESULTS.read_text())
    s = R["summary"]
    assert s["bijection_obstructions_binary"] == 0
    assert s["bijection_obstructions_ternary"] == 0
    assert s["obs_coarsening_violations"] == {"D_inclusion": 0, "survival": 0, "tau": 0}
    assert s["quotient_kappa_violations"] == 0
    assert s["quotient_L1_violations"] == 0
    assert s["conditioning_violations"] == {"D_inclusion": 0, "survival": 0, "tau": 0}
    assert s["marginalization_violations"] == {"kappa1": 0, "kappa2": 0, "D_lift": 0}
    assert s["duplication_violations"]["identity"] == 0
    assert s["union_violations"] == {"D_subset_intersection": 0, "tau_le_min": 0}
    assert s["clustering_lift_violations"] == 0
    assert s["entropy_pair_kappa2"] == [1, 2]
    assert s["tensor_ghz_w_cut_ranks_identical"] is True
    cen = R["entropy_finite_census"]
    assert cen["3"]["classes_with_differing_diagnostics"] == 0
    assert cen["4"]["classes_with_differing_diagnostics"] == 0
    assert R["matroid"]["binary_matroid_tutte_census"]["classes_with_differing_survival_count"] == 0
    assert R["matroid"]["rank3_7pt_tutte_census"]["classes_with_differing_decodable_profile"] == 0
