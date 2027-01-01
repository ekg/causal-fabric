from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import g3_core as g


R4 = g.repetition_code(4)
P4 = g.even_parity_code(4)
C1 = frozenset({(0, 0, 0, 0), (0, 0, 0, 1), (0, 1, 1, 0)})
C2 = frozenset({(0, 0, 0, 0), (0, 0, 1, 1), (0, 1, 0, 1)})


def test_identical_tensor_geometry_different_persistence_r4_p4():
    assert g.all_cut_ranks(R4, 4) == g.all_cut_ranks(P4, 4)
    assert set(g.all_cut_ranks(R4, 4).values()) == {2}
    assert g.mps_bond_profile(R4, 4) == g.mps_bond_profile(P4, 4) == (2, 2, 2)
    assert g.code_distance(R4) == 4 and g.code_distance(P4) == 2
    assert g.survival_probability(R4, 4, Fraction(1, 2)) == Fraction(15, 16)
    assert g.survival_probability(P4, 4, Fraction(1, 2)) == Fraction(5, 16)
    assert g.expected_rounds_to_extinction(R4, 4, Fraction(1, 2)) == 16
    assert g.expected_rounds_to_extinction(P4, 4, Fraction(1, 2)) == Fraction(16, 11)


def test_same_size_l1_tc_ranks_different_persistence_c1_c2():
    assert len(C1) == len(C2) == 3
    assert g.all_cut_ranks(C1, 4) == g.all_cut_ranks(C2, 4)
    assert g.mps_bond_profile(C1, 4) == g.mps_bond_profile(C2, 4)
    assert g.uniform_tc_exact(C1, 4) == g.uniform_tc_exact(C2, 4)
    assert g.projection_loss(C1, 4) == g.projection_loss(C2, 4) == 5
    assert g.code_distance(C1) == 1 and g.code_distance(C2) == 2
    assert g.decodable_size_profile(C1, 4) == [1, 3, 2, 0, 0]
    assert g.decodable_size_profile(C2, 4) == [1, 4, 3, 0, 0]
    assert g.survival_probability(C1, 4, Fraction(1, 2)) == Fraction(3, 8)
    assert g.survival_probability(C2, 4, Fraction(1, 2)) == Fraction(1, 2)


def test_exact_mps_tensor_network_reconstruction():
    for C in (R4, P4, C1, C2):
        cores, bonds = g.tensor_to_mps(C, 4)
        contracted = g.contract_mps(cores)
        assert bonds == list(g.mps_bond_profile(C, 4))
        assert all((contracted[t] == 1) == (t in C) for t in contracted)
        assert len(contracted) == 16


def test_repair_event_complexity_and_dependency_formula():
    for n in (3, 4):
        for i in range(n):
            assert g.minimal_repair_events_bfs(g.repetition_code(n), n, i) == 1
            assert g.minimal_repair_events_bfs(g.even_parity_code(n), n, i) == max(1, n - 2)


def test_box_vs_erasure_persistence_and_diagonal_premium():
    # Every nondegenerate box on n>=2 binary digits is the full cube (d=1).
    for n in (2, 3, 4):
        full = frozenset(__import__("itertools").product((0, 1), repeat=n))
        assert g.projection_loss(full, n) == 0
        assert g.code_distance(full) == 1
        assert g.adversarial_erasure_tolerance(full, n) == 0
    for m in range(2, 7):
        D = g.diagonal_matching(m)
        assert g.code_distance(D) == 2
        assert g.projection_loss(D, 2) == m * m - m
        assert g.uniform_tc_exact(D, 2) == g._log2_int(m)
        assert g.flatten_rank(D, 2, (0,)) == m
        assert g.boolean_rank(D, 2) == m


def test_singleton_bound_small_table():
    # n=4 exact maximum code sizes by adversarial erasure tolerance.
    from itertools import product

    n = 4
    tups = list(product((0, 1), repeat=n))
    N = len(tups)
    max_size = {}
    for mask in range(1, 1 << N):
        C = frozenset(tups[i] for i in range(N) if (mask >> i) & 1)
        t = g.adversarial_erasure_tolerance(C, n)
        max_size[t] = max(max_size.get(t, 0), len(C))
    assert max_size[0] == 16
    assert max_size[1] == 8
    assert max_size[2] == 2
    assert max_size[3] == 2
    assert max_size[4] == 1
    for t, m in max_size.items():
        assert m <= 2 ** (n - t)
