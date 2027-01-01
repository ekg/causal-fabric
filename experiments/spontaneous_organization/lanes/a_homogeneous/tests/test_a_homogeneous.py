"""Tests for the Lane A homogeneous-universe prototype (exact finite semantics)."""

from __future__ import annotations

import itertools
import json
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import experiments as ex
import homogeneous_universe as hu
import prototype_search as ps

Q = (0, 1)


def test_g36_family_counts_and_equivariance():
    rules = hu.structural_rules()
    assert len(rules) == 36
    det = [name for name, K in rules if hu.is_deterministic(K)]
    assert len(det) == 16
    for name, K in rules:
        hu.validate_kernel(Q, K)
        assert len(K) == 4
        # swap equivariance explicit
        for a in Q:
            for b in Q:
                for (c, d), p in K[(a, b)].items():
                    assert K[(b, a)][(d, c)] == p


def test_state_symmetry_and_law_groups():
    split = hu.split_kernel()
    flip = hu.flipboth_kernel()
    assert len(hu.state_relabel_symmetries(Q, split)) == 2
    assert len(hu.state_relabel_symmetries(Q, flip)) == 2
    assert hu.law_group_size(5, "cycle", Q, split) == 20
    assert hu.law_group_size(5, "complete", Q, split) == 240
    # deterministic copy rule breaks state-swap symmetry
    copy1 = hu.structural_kernel("S", "S", "copy1")
    assert len(hu.state_relabel_symmetries(Q, copy1)) == 1
    # ternary cyclic dominance has C3, not S3
    Kcyc = hu.cyclic_dominance_kernel()
    assert len(hu.state_relabel_symmetries((0, 1, 2), Kcyc)) == 3


def test_exact_equivariance_and_distribution_symmetry():
    split = hu.split_kernel()
    for kind in ("cycle", "complete"):
        eq = ex.exact_equivariance_check(4, kind, split)
        assert eq["violations"] == 0
        E = hu.make_edges(4, kind)
        states = hu.all_states(4, Q)
        mu_iid = {x: Fraction(1, 16) for x in states}
        mu_mix = {x: Fraction(0) for x in states}
        mu_mix[(0,) * 4] = Fraction(1, 2)
        mu_mix[(1,) * 4] = Fraction(1, 2)
        inv_iid = ex.exact_distribution_invariance(4, kind, split, mu_iid, 5)
        inv_mix = ex.exact_distribution_invariance(4, kind, split, mu_mix, 5)
        assert all(v == "0" for v in inv_iid["violations_by_t"])
        assert all(v == "0" for v in inv_mix["violations_by_t"])
        mu_pure = {x: Fraction(0) for x in states}
        mu_pure[(0,) * 4] = Fraction(1)
        inv_site = ex.exact_distribution_invariance(
            4, kind, split, mu_pure, 4, restrict_tau_identity=True
        )
        inv_full = ex.exact_distribution_invariance(
            4, kind, split, mu_pure, 4, restrict_tau_identity=False
        )
        assert all(v == "0" for v in inv_site["violations_by_t"])
        assert inv_full["violations_by_t"][0] != "0"


def test_split_rule_ring_exact_characterization():
    K = hu.split_kernel()
    # even rings: two alternating absorbing states, 1/2 each
    for n in (4, 6, 8):
        E = hu.make_edges(n, "cycle")
        P, states = hu.build_transition_matrix(n, E, Q, K)
        rc = hu.recurrent_classes(P)
        assert len(rc) == 2
        assert all(len(C) == 1 and hu.is_frozen_on_class(P, C) for C in rc)
        for C in rc:
            x = states[C[0]]
            assert hu.equal_edge_count(x, E) == 0
            assert abs(hu.spatial_order(x, E) - (n - 2) / (2 * (n - 1))) < 1e-12
        s0 = states.index((0,) * n)
        probs = hu.absorption_probabilities(P, s0, rc)
        assert np.allclose(probs, [0.5, 0.5])
        # equal-edge count e is non-increasing on every positive transition
        G = hu.positive_transition_graph(P)
        for i, x in enumerate(states):
            ex_ = hu.equal_edge_count(x, E)
            for j in G.successors(i):
                assert hu.equal_edge_count(states[j], E) <= ex_
    # odd rings: unique recurrent class of 2n one-defect states, uniform
    for n in (5, 7):
        E = hu.make_edges(n, "cycle")
        P, states = hu.build_transition_matrix(n, E, Q, K)
        rc = hu.recurrent_classes(P)
        assert len(rc) == 1
        C = rc[0]
        assert len(C) == 2 * n
        assert all(hu.equal_edge_count(states[i], E) == 1 for i in C)
        pi = hu.class_stationary(P, C)
        assert np.allclose(pi, np.ones(2 * n) / (2 * n))
        s0 = states.index((0,) * n)
        probs = hu.absorption_probabilities(P, s0, rc)
        assert np.allclose(probs, [1.0])
        expected_so = (n - 3) / (2 * n)
        assert abs(hu.spatial_order(states[C[0]], E) - expected_so) < 1e-12
        # orbit of every recurrent state is all 2n states
        assert {hu.orbit_size(states[i], "cycle", n, Q, K) for i in C} == {2 * n}


def test_complete_graph_has_no_spatial_structure():
    K = hu.split_kernel()
    for n in (4, 5):
        E = hu.make_edges(n, "complete")
        for x in hu.all_states(n, Q):
            assert abs(hu.spatial_order(x, E)) < 1e-12
        P, states = hu.build_transition_matrix(n, E, Q, K)
        rc = hu.recurrent_classes(P)
        # active recurrent coexistence, but spatial_order is identically zero
        assert len(rc) == 1 and not hu.is_frozen_on_class(P, rc[0])
        m = hu.recurrent_class_means(P, states, rc[0], Q, E)
        assert abs(m["mean_spatial_order"]) < 1e-12
        assert m["mean_composition_entropy"] > 0.5


def test_measures_relabeling_invariance_no_target_roles():
    n = 4
    E = hu.make_edges(n, "cycle")
    E_complete = hu.make_edges(n, "complete")
    states = hu.all_states(n, Q)
    # For the ring, spatial_order is invariant under the declared D_n symmetry
    # (not arbitrary non-automorphism permutations, which change E itself).
    d4 = [
        tuple((r + i) % n for i in range(n)) for r in range(n)
    ] + [tuple((r - i) % n for i in range(n)) for r in range(n)]
    for sigma in d4:
        for tau in [(0, 1), (1, 0)]:
            for x in states:
                y = hu.apply_action(x, sigma, tau)
                assert abs(
                    hu.composition_entropy(x, Q) - hu.composition_entropy(y, Q)
                ) < 1e-12
                assert abs(hu.spatial_order(x, E) - hu.spatial_order(y, E)) < 1e-12
                assert hu.equal_edge_count(x, E) == hu.equal_edge_count(y, E)
    # On the complete graph all 24 site permutations are law symmetries.
    for sigma in itertools.permutations(range(n)):
        for tau in [(0, 1), (1, 0)]:
            for x in states:
                y = hu.apply_action(x, sigma, tau)
                assert abs(
                    hu.spatial_order(x, E_complete)
                    - hu.spatial_order(y, E_complete)
                ) < 1e-12
    # history partition measures invariant under relabeling
    seq = [(0, 0, 0, 1), (0, 0, 1, 1), (0, 1, 1, 1), (1, 1, 1, 1)]
    seq2 = [(0, 0, 0, 0), (1, 0, 0, 0), (1, 1, 0, 0), (1, 1, 1, 0)]
    assert abs(
        hu.behavioral_partition_entropy(seq)
        - hu.behavioral_partition_entropy(seq2)
    ) < 1e-12
    assert abs(
        hu.behavioral_partition_stability(seq, seq2)
        - hu.behavioral_partition_stability(seq2, seq)
    ) < 1e-12


def test_controls_and_asymmetry_sources():
    # identity is static everywhere
    E = hu.make_edges(4, "cycle")
    Piet, states = hu.build_transition_matrix(4, E, Q, hu.identity_kernel(Q))
    assert np.allclose(Piet, np.eye(len(states)))
    # pure reset noise: uniform stationary, zero mean spatial order
    Pres, states = hu.build_transition_matrix(4, E, Q, hu.random_reset_kernel(Q))
    rc = hu.recurrent_classes(Pres)
    assert len(rc) == 1
    pi = hu.class_stationary(Pres, rc[0])
    assert np.allclose(pi, np.ones(len(states)) / len(states))
    assert abs(np.mean([hu.spatial_order(x, E) for x in states])) < 1e-12
    # voter: all-0 static, recurrent consensus
    Pv, statesv = hu.build_transition_matrix(4, E, Q, hu.voter_kernel())
    s0 = statesv.index((0, 0, 0, 0))
    assert abs(Pv[s0, s0] - 1.0) < 1e-12
    rcv = hu.recurrent_classes(Pv)
    assert all(len(C) == 1 and hu.state_diversity(statesv[C[0]], Q) == 1 for C in rcv)
    # deterministic flipboth from all-0 does not reach alternating order
    Pf, statesf = hu.build_transition_matrix(4, E, Q, hu.flipboth_kernel())
    rcf = hu.recurrent_classes(Pf)
    s0f = statesf.index((0, 0, 0, 0))
    probsf = hu.absorption_probabilities(Pf, s0f, rcf)
    reachable_states_f = [
        statesf[C[0]] for p, C in zip(probsf, rcf) if p > 1e-12
    ]
    assert len(reachable_states_f) == 1
    assert hu.equal_edge_count(reachable_states_f[0], E) != 0
    # seeded initial asymmetry biases phases; uniform random seed restores 1/2
    K = hu.split_kernel()
    P, states = hu.build_transition_matrix(4, E, Q, K)
    rc = hu.recurrent_classes(P)
    seed = states.index((1, 0, 0, 0))
    ps_seed = hu.absorption_probabilities(P, seed, rc)
    assert not np.allclose(ps_seed, [0.5, 0.5])
    seed_states = [
        states.index(tuple(1 if j == i else 0 for j in range(4))) for i in range(4)
    ]
    avg = np.mean(
        [hu.absorption_probabilities(P, s, rc) for s in seed_states], axis=0
    )
    assert np.allclose(avg, [0.5, 0.5])
    # site-indexed non-homogeneous bias breaks the 1/2 phase symmetry
    Pb, statesb = ex.site_biased_transition_matrix(4, "cycle", Fraction(9, 10))
    rcb = hu.recurrent_classes(Pb)
    s0b = statesb.index((0, 0, 0, 0))
    psb = hu.absorption_probabilities(Pb, s0b, rcb)
    assert not np.allclose(sorted(psb), [0.5, 0.5])


def test_trace_equivalence_disjoint_events_commute():
    E = hu.make_edges(4, "cycle")
    # edge 0=(0,1) and edge 2=(2,3) are disjoint and commute
    cls = hu.trace_equivalence_class([0, 2], E)
    assert len(cls) == 2
    # four events with two disjoint pairs have >1 linearizations in one trace
    word = [0, 2, 1, 3]
    cls2 = hu.trace_equivalence_class(word, E)
    assert 1 < len(cls2) <= 24
    # all linearizations of a trace produce the same final state for a
    # deterministic equivariant rule (flipboth)
    K = hu.flipboth_kernel()
    x0 = (0, 0, 0, 0)
    finals = set()
    for w in cls2:
        x = list(x0)
        for ei in w:
            u, v = E[ei]
            (c, d) = next(iter(K[(x[u], x[v])].keys()))
            x[u], x[v] = c, d
        finals.add(tuple(x))
    assert len(finals) == 1


def test_search_summary_and_scaling_parity():
    # light invariant checks on saved outputs (do not rerun full search)
    summary_path = ROOT / "data" / "search_results.json"
    scaling_path = ROOT / "data" / "scaling_results.json"
    if summary_path.exists():
        s = json.loads(summary_path.read_text())
        assert s["num_rules"] == 36 and s["num_deterministic_rules"] == 16
        assert s["rules_with_state_swap_symmetry"] == [
            "SS-stay",
            "SS-swap",
            "FF-stay",
            "FF-swap",
            "XX-stay",
            "XX-swap",
        ]
    if scaling_path.exists():
        rows = json.loads(scaling_path.read_text())
        xx = [r for r in rows if r["rule"] == "XX-stay" and r["interaction"] == "cycle"]
        for r in xx:
            if r["n"] % 2 == 0:
                assert not r["all_frozen"] is True or r["class_sizes"] == [1, 1]
                assert all(abs(p - 0.5) < 1e-9 for p in [q["probability"] for q in r["absorption_into_reachable"]])
            else:
                assert r["class_sizes"] == [2 * r["n"]]
                assert r["all_frozen"] is False


def test_stationary_distribution_preserves_law_symmetry():
    K = hu.split_kernel()
    for kind in ("cycle", "complete"):
        E = hu.make_edges(4, kind)
        P, states = hu.build_transition_matrix(4, E, Q, K)
        rc = hu.recurrent_classes(P)
        mu = np.zeros(P.shape[0])
        for C in rc:
            pi = hu.class_stationary(P, C)
            for i, idx in enumerate(C):
                mu[idx] += pi[i] / len(rc)
        idx = {x: i for i, x in enumerate(states)}
        for sigma, tau in ex.explicit_law_group(4, kind, Q, K):
            for i, x in enumerate(states):
                y = hu.apply_action(x, sigma, tau)
                assert abs(mu[i] - mu[idx[y]]) < 1e-12


def test_cyclic_dominance_law_asymmetry_boundary():
    E = hu.make_edges(4, "cycle")
    K = hu.cyclic_dominance_kernel()
    P, states = hu.build_transition_matrix(4, E, (0, 1, 2), K)
    rc = hu.recurrent_classes(P)
    assert len(rc) == 3
    assert all(hu.state_diversity(states[C[0]], (0, 1, 2)) == 1 for C in rc)
    # all-0 is static (initial-condition state asymmetry)
    s0 = states.index((0, 0, 0, 0))
    assert abs(P[s0, s0] - 1.0) < 1e-12
