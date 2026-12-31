#!/usr/bin/env python3
"""Tests for Lane G information/tensor study."""
from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path

from . import g_core as g
from . import verifier as v
from .run_all import (
    exhaustive_checks,
    round32_round34_audit,
    stage1_schedule_evidence,
    static_trivialization,
    uniform_tc_checks,
)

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
        assert g.uniform_total_correlation_exact(E, d) == g.log2_int_exact(m)
        assert g.log2_support_box_ratio_exact(E, d) == g.log2_int_exact(m)
        assert g.marginals_uniform_on_projections(E, d) is True
    for k in range(2, 6):
        E, d = g.parity_even_relation(k)
        prof = g.loss_profile(E, d)
        assert all(prof[r] == 2 ** (k - 1) for r in range(1, k))
        assert prof[k] == 0
        assert g.box_cover_number(E, d) == 2 ** (k - 1)
        assert g.uniform_total_correlation_exact(E, d) == g.log2_int_exact(2)
        assert g.log2_support_box_ratio_exact(E, d) == g.log2_int_exact(2)
        assert g.marginals_uniform_on_projections(E, d) is True


def test_l_shape_uniform_tc_counterexample():
    E, d = g.l_shape_relation()
    tc = g.uniform_total_correlation_exact(E, d)
    logbox = g.log2_support_box_ratio_exact(E, d)
    kl = g.marginal_uniformity_kl_sum_exact(E, d)
    diff = g.add_log2_exact(tc, logbox, -1)
    assert tc == {3: Fraction(1), 2: Fraction(-4, 3)}  # log2(3) - 4/3
    assert logbox == {2: Fraction(2), 3: Fraction(-1)}  # log2(4/3) = 2 - log2(3)
    assert kl == {2: Fraction(10, 3), 3: Fraction(-2)}
    assert diff == {3: Fraction(2), 2: Fraction(-10, 3)}  # 2log2(3) - 10/3 < 0
    assert 3 ** 6 == 729 < 1024 == 2 ** 10  # certifies diff < 0
    assert g.add_log2_exact(g.add_log2_exact(tc, logbox, -1), kl) == {}
    assert g.marginals_uniform_on_projections(E, d) is False
    rec = g.uniform_tc_record(E, d)
    assert rec["identity_holds"] is True
    assert rec["uniform_TC_equals_log2_box_over_E"] is False
    assert rec["uniform_TC_decimal_12dp"] == "0.251629167388"
    assert rec["log2_box_over_E_decimal_12dp"] == "0.415037499279"
    assert rec["marginal_KL_sum_decimal_12dp"] == "0.163408331891"


def test_uniform_tc_exhaustive_identities():
    ut = uniform_tc_checks()
    for name, row in ut.items():
        assert row["exact_identity_failures"] == 0, name
        assert row["equality_iff_marginals_uniform_failures"] == 0, name
        assert row["tc_zero_iff_box_failures"] == 0, name
        assert row["tc_equals_logbox_count"] == row["marginals_uniform_count"], name
    assert ut["2x2"]["nonempty_relations"] == 15
    assert ut["2x2x2"]["nonempty_relations"] == 255
    assert ut["3x2x2"]["nonempty_relations"] == 4095
    assert ut["2x2"]["tc_zero_count"] == 9
    assert ut["3x2x2"]["marginals_uniform_count"] == 173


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
    assert p["exact_tc_positive"] is True
    assert p["exact_tc_zero"] is False
    assert p["total_correlation_exact"]["log2_prime_coefficients"] == {"2": "13/5", "5": "-1"}
    assert p["total_correlation_decimal_12dp"] == "0.278071905113"


def test_product_support_product_weights():
    p = g.product_support_product_weights()
    assert p["support_is_full_box"] is True
    assert p["is_product"] is True
    assert p["product_mismatches"] == []
    assert p["marginals"] == {"row": ["2/3", "1/3"], "col": ["1/2", "1/2"]}
    assert p["total_correlation_exact"]["log2_prime_coefficients"] == {}
    assert p["total_correlation_exact"]["form"] == "0"
    assert p["exact_tc_zero"] is True
    assert p["exact_tc_positive"] is False
    assert p["total_correlation_decimal_12dp"] == "0.000000000000"
    r = json.loads(RESULTS.read_text())
    assert r["catalog"]["product_support_product_weights"] == p


def test_stage1_schedule_evidence():
    ev = stage1_schedule_evidence()
    c = ev["extracted_counts"]
    assert c["length5_enabled_disruption_free_total"] == 80
    assert c["length5_goal_reaching"] == 10
    assert c["length6_enabled_disruption_free_total"] == 160
    assert c["length6_terminal_without_disruption"] == 160
    assert c["length6_goal_reaching"] == 35
    assert c["length6_goal_failing"] == 125
    assert c["length6_all_scaffold_dead_end_subset"] == 5
    assert ev["cross_section_consistency"] is True
    assert ev["expected_counts_match"] is True
    assert ev["raw_sha256_matches_stage1_results_data_files"] is True
    r = json.loads(RESULTS.read_text())
    assert r["stage1_scheduling_evidence"]["extracted_counts"] == c
    text = r["spontaneous_organization_implications"]["levels_1_2_3_blindness"]
    assert "0/160" not in text
    assert "35/160" in text and "125" in text and "10/80" in text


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
    assert "0.251629" in text and "0.415037" in text
    assert "factorizes" in text
    assert "Full box: TC=0 iff product" in text
    assert "1/3,1/3" in text and "1/6,1/6" in text


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
    print("all lane G tests passed")
