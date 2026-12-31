#!/usr/bin/env python3
"""Tests for Lane G information/tensor study."""
from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path

from . import g_core as g
from . import verifier as v
from .run_all import exhaustive_checks, round32_round34_audit, static_trivialization

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "data" / "results.json"
SVG = HERE / "visualizations" / "lane_g_map.svg"


def test_l_shape_catalog():
    E, d = g.l_shape_relation()
    assert len(E) == 3
    assert g.projection_loss(E, d, 1) == 1
    assert g.box_cover_number(E, d) == 2
    assert g.decomposable_depth(E, d) == 2


def test_diagonal_and_parity_formulas():
    for m in range(1, 7):
        E, d = g.diagonal_relation(m)
        assert g.projection_loss(E, d, 1) == m * m - m
        assert g.box_cover_number(E, d) == m
    for k in range(2, 6):
        E, d = g.parity_even_relation(k)
        prof = g.loss_profile(E, d)
        assert all(prof[r] == 2 ** (k - 1) for r in range(1, k))
        assert prof[k] == 0
        assert g.box_cover_number(E, d) == 2 ** (k - 1)
        assert Fraction(len(g.box_closure(E, d)), len(E)) == 2


def test_exhaustive_monotonicity_and_r_ge_2_counterexamples():
    ex = exhaustive_checks()
    t = ex["ternary_binary"]
    assert t["relation_count"] == 256
    assert t["quotient_monotonicity_violations"] == 0  # binary small-domain only
    assert t["marginalization_monotonicity_violations"] == 0
    assert t["conditioning_monotonicity_violations"] == 0
    assert t["permutation_flip_invariance_violations"] == 0
    assert t["duplication"]["decreases"] == 0
    assert t["duplication"]["strict_increases"] > 0
    t32 = ex["three_by_two"]
    assert t32["relation_count"] == 4096
    assert t32["quotient_3_to_2_L1_violations"] == 0
    assert t32["quotient_3_to_2_L2_violations"] == 240
    assert t32["conditioning_L2_violations"] == 0
    c = ex["r_ge_2_counterexamples"]
    assert c["quotient_L2_increase"]["profile_before"][2] == 0
    assert c["quotient_L2_increase"]["profile_after"][2] == 1
    assert c["marginalization_L2_increase"]["profile_before"][2] == 0
    assert c["marginalization_L2_increase"]["profile_after"][2] == 1


def test_residual_union_non_monotone():
    d = ((0, 1), (0, 1))
    A = frozenset({(0, 0)})
    B = frozenset({(1, 1)})
    assert g.projection_loss(g.union_relation(A, B), d, 1) == 2  # 0+0 -> 2
    C = frozenset({(0, 0), (0, 1), (1, 0)})  # L-shape loss 1
    D = frozenset({(1, 1)})
    assert g.projection_loss(g.union_relation(C, D), d, 1) == 0  # 1+0 -> 0


def test_loss_profile_does_not_determine_boolean_rank():
    d = ((0, 1), (0, 1), (0, 1))
    E2 = frozenset({(0, 0, 0), (0, 0, 1), (0, 1, 1), (1, 0, 0)})
    E3 = frozenset({(0, 0, 0), (0, 0, 1), (0, 1, 0), (1, 0, 0)})
    for E in (E2, E3):
        prof = g.loss_profile(E, d)
        assert (prof[1], prof[2], g.decomposable_depth(E, d)) == (4, 0, 2)
    assert g.box_cover_number(E2, d) == 2
    assert g.box_cover_number(E3, d) == 3


def test_static_premium_trivialization():
    st = static_trivialization()
    assert len(st["rows"]) == 12
    assert all(r["static_correlation_premium"] == 0 for r in st["rows"])
    assert st["rows"][6]["min_total_states"] == 6  # R=7 -> 2x4 or 3x3


def test_round32_round34_audit():
    a = round32_round34_audit()
    assert a["fiber_audit"]["total_L1"] == 1
    assert a["static_snapshot"]["observable_class_count"] == 5
    assert a["static_snapshot"]["ssr_witness_error_count"] == 0
    assert a["static_snapshot"]["layer_totals"] == {
        "static_snapshot_SSR": 5,
        "operational_unrestricted": 6,
        "operational_lossless": 9,
        "operational_replicated": 14,
    }
    bg = a["budget_region_geometry"]
    assert bg["budget_row_count"] == 91
    assert bg["lossless_pareto_minima"] == [[3, 6], [6, 3]]
    assert bg["premium_peak_states"] == 3 and bg["premium_total_states"] == 3
    assert bg["lossless_set_convex_midpoint_9_2_9_2_excluded"] is True


def test_support_family_not_matroid():
    a = round32_round34_audit()
    m = a["support_matroid_check"]
    assert m["exchange_violations_count"] > 0
    assert m["maximal_face_sizes_uniform"] is False


def test_product_support_correlated_weights():
    p = g.product_support_correlated_weights()
    assert p["support_is_full_box"] is True
    assert p["is_product"] is False


def test_results_and_verifier():
    r = json.loads(RESULTS.read_text())
    cert = json.loads(v.ROUND34_CERT.read_text())
    assert v.validate(r, cert) == []
    for name, fn in v.tamper_mutations(r):
        import copy
        x = copy.deepcopy(r)
        fn(x)
        assert v.validate(x, cert), f"tamper {name} not caught"


def test_svg_accessible():
    text = SVG.read_text()
    assert "<title" in text and "<desc" in text
    assert 'role="img"' in text
    assert "Round-32" in text


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
    print("all lane G tests passed")
