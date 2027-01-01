#!/usr/bin/env python3
"""Pytest checks for Round-2 Program G1 exact results."""
from __future__ import annotations

import json
import sys
from itertools import combinations, product
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from experiments.spontaneous_organization.round2.g_information_tensor import g1_core as c
from experiments.spontaneous_organization.round2.g_information_tensor import g1_run_all as run

RESULTS = HERE / "data" / "g1_results.json"


def test_parity_family_capacity_and_tc():
    for n in range(2, 8):
        E = c.parity_code(n)
        doms = ((0, 1),) * n
        assert len(E) == 2 ** (n - 1)
        assert c.capacity(E, 1) == 2 ** (n - 1)
        assert c.capacity(E, 2) == 1
        assert c.projection_loss_L1(E, doms) == 2 ** (n - 1)
        assert c.min_distance(E) == 2
        tc = c.uniform_tc(E, doms)
        # even parity is coordinate-balanced, so exact TC = log2(box/size) = 1 bit
        assert tc == {2: __import__("fractions").Fraction(1)}
        assert c.all_bipartition_ranks(E, n)[1] == 2


def test_lshape_and_connected_high_rank():
    E = frozenset({(0, 0), (0, 1), (1, 0)})
    doms = ((0, 1), (0, 1))
    assert c.capacity(E, 1) == 1
    assert c.projection_loss_L1(E, doms) == 1
    assert c.flattening_rank(E, [0], 2) == 2
    tc_expr = c.uniform_tc(E, doms)
    assert tc_expr == {3: __import__("fractions").Fraction(1), 2: __import__("fractions").Fraction(-4, 3)}
    C33 = frozenset({(0, 0), (0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1)})
    assert c.capacity(C33, 1) == 1
    assert c.flattening_rank(C33, [0], 2) == 3


def test_full_box_capacity_one_and_box_separation_lemma():
    E = frozenset(product((0, 1), repeat=3))
    assert c.capacity(E, 1) == 1
    assert c.capacity(E, 2) == 1
    boxes = c.all_boxes_in_domain(((0, 1),) * 3)
    assert len(boxes) == 27
    for A, B in combinations(boxes, 2):
        for k in (1, 2):
            assert c.separated_fibers(A, B, k) == c.boxes_separated(A, B, k)


def test_min_L1_census_values():
    assert run._binary_min_L1_by_capacity(2) == {1: 0, 2: 2}
    assert run._binary_min_L1_by_capacity(3) == {1: 0, 2: 2, 3: 5, 4: 4}
    assert run._binary_min_L1_by_capacity(4) == {
        1: 0, 2: 2, 3: 5, 4: 4, 5: 7, 6: 10, 7: 9, 8: 8
    }


def test_representation_operations():
    # quotient 3->2 non-increasing; conditioning can increase; duplication increases;
    # union non-monotone.
    E = frozenset({(0, 0), (1, 1)})
    E2 = c.quotient_relation(E, [(0, 0, 1), (0, 1)])
    assert c.capacity(E2, 1) <= c.capacity(E, 1)
    path = frozenset({(0, 0, 0), (0, 0, 1), (0, 1, 1), (1, 1, 1), (1, 1, 0)})
    sl = c.restrict_coordinate(path, 2, 0)
    assert c.capacity(path, 1) == 1
    assert c.capacity(sl, 1) == 2
    assert run.l1(path, ((0, 1),) * 3) == 3
    assert run.l1(sl, ((0, 1),) * 3) == 2
    Ed = c.duplicate_coord(frozenset({(0, 0), (1, 0)}), 0)
    assert c.capacity(frozenset({(0, 0), (1, 0)}), 1) == 1
    assert c.capacity(Ed, 1) == 2
    assert c.capacity(frozenset({(0, 0), (1, 1)}), 1) == 2
    assert c.capacity(frozenset({(0, 1), (1, 0), (0, 0)}), 1) == 1


def test_codes_and_unknown_overwrite_capacity():
    H7 = c.hamming_7_4_3_code()
    assert len(H7) == 16
    assert c.min_distance(H7) == 3
    assert c.capacity(H7, 1) == 16
    assert c.capacity(H7, 2) == 16
    assert c.projection_loss_L1(H7, ((0, 1),) * 7) == 112
    assert c.uniform_tc(H7, ((0, 1),) * 7) == {2: __import__("fractions").Fraction(3)}
    for E, size in [(c.repetition_3_code(), 2), (c.code_5_2_3(), 4),
                    (c.shortened_hamming_6_3_3(), 8), (H7, 16)]:
        assert len(E) == size
        assert c.min_distance(E) == 3
        assert c.capacity(E, 2) == size


def test_three_phase_gadget_census_and_frontier():
    assert c.max_separated_clique(c.lshape_candidates(3), 1)[0] == 1
    assert c.max_separated_clique(c.lshape_candidates(4), 1)[0] == 2
    assert c.max_separated_clique(c.box4_candidates(4), 1)[0] == 2
    A = frozenset({(0, 0, 0, 0), (0, 1, 0, 0), (1, 0, 0, 0)})
    B = frozenset({(0, 0, 1, 1), (0, 1, 1, 1), (1, 0, 1, 1)})
    E = A | B
    assert len(E) == 6 and c.capacity(E, 1) == 2
    assert c.projection_loss_L1(E, ((0, 1),) * 4) == 10
    A2 = frozenset((a, b, 0, 0) for a, b in product((0, 1), repeat=2))
    B2 = frozenset((a, b, 1, 1) for a, b in product((0, 1), repeat=2))
    Eb = A2 | B2
    assert len(Eb) == 8 and c.capacity(Eb, 1) == 2
    assert c.projection_loss_L1(Eb, ((0, 1),) * 4) == 8
    for R in range(2, 9):
        n = 3 + __import__("math").ceil(__import__("math").log2(R))
        free = run._gadget_witness(n, R, lossless=False)
        box = run._gadget_witness(n, R, lossless=True)
        assert c.capacity(frozenset().union(*free.values()), 1) == R
        assert c.capacity(frozenset().union(*box.values()), 1) == R
        assert all(c.separated_fibers(free[i], free[j], 1)
                   for i in range(R) for j in range(i + 1, R))
        assert all(c.separated_fibers(box[i], box[j], 1)
                   for i in range(R) for j in range(i + 1, R))


def test_causal_complexity_tables():
    for R in range(1, 17):
        n = 1 if R == 1 else 1 + __import__("math").ceil(__import__("math").log2(R))
        E = frozenset(sorted(c.parity_code(n))[:R]) if n >= 2 else frozenset({(0,)})
        assert c.capacity(E, 1) == R
    assert run._singleton_upper_bound_profile((3, 3, 3)) == 9
    assert run._singleton_upper_bound_profile((2, 2, 2, 2, 2)) == 16
    # ternary mod-3 code attains 9 in sum 9
    E9 = frozenset((a, b, (-a - b) % 3) for a in range(3) for b in range(3))
    assert len(E9) == 9 and c.capacity(E9, 1) == 9


def test_results_file_certificates():
    d = json.loads(RESULTS.read_text())
    assert d["schema"] == "round2_g1_information_lower_bounds_persistence_v1"
    assert d["capacity_loss_census"]["binary_2x2x2x2"]["8"] == 8
    assert d["operation_census"]["quotient_3to2_x_2"]["capacity_increase"] == 0
    assert d["operation_census"]["marginalize_3x2x2"]["capacity_increase"] == 0
    assert d["operation_census"]["conditioning_2x2x2"]["capacity_increase"] > 0
    assert d["operation_census"]["duplication_2x2"]["capacity_decrease"] == 0
    assert d["gadget_premium"]["budget_frontier_n4"]["state_budget_strings_with_gap"] == ["6", "7"]
    assert d["damage_theorem_checks"]["component_damage_injectivity_2x2x2"]["collisions_violating_lemma"] == 0
