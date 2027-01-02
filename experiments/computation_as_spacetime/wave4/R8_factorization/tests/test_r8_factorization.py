"""Tests for Wave-4 R8 factorization invariants experiment."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

import experiment  # noqa: E402

RESULTS = json.loads((HERE / "results.json").read_text())


def test_results_schema_and_factorization_theorem_A():
    assert RESULTS["schema"] == experiment.SCHEMA
    rows = RESULTS["factorization_invariants"]["rows"]
    assert len(rows) == 25
    for row in rows:
        n, A = row["n"], row["arity_bound_A"]
        assert row["ord_min"] == (n + A - 1) // A
        assert row["beta_min"] == 2 ** ((n + A - 1) // A - 1)
        assert row["matches_theorem_A"]
        assert row["all_box_checks_ok"]
        if A == n:
            assert row["ord_min"] == 1 and row["beta_min"] == 1


def test_single_corner_interface_dependence():
    c = RESULTS["factorization_invariants"]["single_corner_E5"]
    assert c["A1_two_component"]["join_loss"] == 1
    assert c["A1_two_component"]["ord"] == 2
    assert c["A2_one_block"]["join_loss"] == 0
    assert c["A2_one_block"]["ord"] == 1


def test_support_intersection_identity_exhaustive_small():
    ex = RESULTS["join_loss_support_intersections"]["exhaustive_small_2x2"]
    assert ex["realizations_checked"] == 350
    assert ex["all_ok"]
    assert ex["identity_holds_count"] == ex["realizations_checked"]
    assert ex["lossless_iff_L1_L2_count"] == ex["realizations_checked"]


def test_round32_certificate_reproduced():
    c = RESULTS["join_loss_support_intersections"]["round32_certificate"]
    assert c["available"] and c["matches_certificate"]
    a = c["analysis"]
    assert a["total_join_loss_from_boxes"] == 1
    assert a["support_overlap_formula"] == 1
    assert a["identity_holds"]
    assert not a["L1_intersections_le_1"]


def test_conflict_order_separates_from_prime_multiplicity():
    cc = RESULTS["conflict_order_prime_multiplicity"]
    assert cc["parity_E3"]["conflict_order_rho"] == 3
    assert cc["corner_E5"]["conflict_order_rho"] == 2
    assert cc["corner_x_free_bit"]["conflict_order_rho"] == 2
    assert cc["corner_E5"]["all_prime_multiplicity_1"]
    assert cc["parity_E3"]["all_prime_multiplicity_1"]
    assert cc["disjunctive_cause_control"]["p2_equals_2"]


def test_cohomology_invisible_to_join_defect():
    coh = RESULTS["cohomology_vs_join_defect"]
    assert coh["separation_holds"]
    assert coh["component_cover_two"]["cech_H1"] == 0
    assert coh["component_cover_three"]["cech_H1"] == 0
    assert coh["join_loss_examples"]["corner_E5_k2"]["join_loss"] == 1
    assert coh["join_loss_examples"]["parity_E3_k3"]["join_loss"] == 4
    assert coh["parity_triangle_context_cover"]["H1_dim_gf2"] == 1
    assert coh["join_tree_context_cover"]["H1_dim_gf2"] == 0


def test_lossless_premium_family_and_small_search():
    prem = RESULTS["lossless_premium"]
    fam = prem["complete_availability_family"]
    rows = fam["rows"]
    assert fam["unbounded_analytic"]
    assert [r["premium_formula"] for r in rows] == [0, 2, 3, 4, 10, 12, 14, 16]
    assert [r["m"] for r in rows] == list(range(1, 9))
    for r in rows:
        p = 1
        while p * p < r["m"]:
            p += 1
        assert r["lossless_min_peak_formula"] == r["m"] * p
        assert r["premium_formula"] == r["m"] * (p - 1)
        assert r["grid_construction_ok"] and r["charted_analysis_ok"]
        if r["m"] <= 3:
            assert r["exhaustive_matches"]
    assert rows[-1]["premium_formula"] == 16
    q3 = prem["exhaustive_small_specs_Q3"]
    assert q3["specs_checked"] == 3136
    assert q3["positive_premium_specs"] == 1258
    assert q3["max_premium"] == 2


def test_independent_checker_passes():
    proc = subprocess.run(
        [sys.executable, str(HERE / "independent_check.py")],
        capture_output=True, text=True, check=False,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    out = json.loads(proc.stdout)
    assert out["ok"] and out["checks"] >= 250 and out["failures"] == []
