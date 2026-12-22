"""Tests for round10_sr_discrete_boost: exact null-coordinate boosts and obstructions."""
from __future__ import annotations

import csv
import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round10_sr_discrete_boost import core

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round10_sr_discrete_boost"
F = Fraction


def test_conventions_and_cone_equivalence():
    assert core.CONVENTIONS["null_coordinates"].startswith("u = c*t + x")
    res = core.cone_equivalence_scan()
    assert res["cone_equivalence_checks"] == 338
    assert res["future_cone_checks"] == 182
    assert res["past_cone_checks"] == 182
    assert res["failures"] == []
    # direct exact values
    assert core.null_from_tx(F(1), F(2), F(1)) == (F(3), F(-1))
    assert core.tx_from_null(F(3), F(-1), F(1)) == (F(1), F(2))
    assert core.minkowski_form(F(3), F(-1)) == F(-3)
    assert core.minkowski_form_tx(F(1), F(2), F(1)) == F(-3)
    assert core.cone_class(F(1), F(1)) == "future_timelike"
    assert core.cone_class(F(-1), F(-1)) == "past_timelike"
    assert core.cone_class(F(1), F(0)) == "future_lightlike"
    assert core.cone_class(F(0), F(-1)) == "past_lightlike"
    assert core.cone_class(F(1), F(-1)) == "spacelike"
    assert core.cone_class(F(0), F(0)) == "origin"
    rt = core.tx_null_roundtrip_scan()
    assert rt["roundtrip_checks"] == 338
    assert rt["form_checks"] == 338
    assert rt["failures"] == []


def test_rational_boost_group_law_and_invariants():
    res = core.rational_boost_scan()
    assert res["law_matrix_checks"] == 64
    assert res["law_point_checks"] == 3136
    assert res["identity_checks"] == 16
    assert res["inverse_checks"] == 16
    assert res["form_invariance_checks"] == 392
    assert res["cone_preservation_checks"] == 392
    assert res["sign_preservation_checks"] == 392
    assert res["failures"] == []
    # direct exact assertions
    assert core.boost_null(F(3), F(2), F(2, 3)) == (F(2), F(3))
    assert core.boost_null(F(1), F(1), F(2, 3)) == (F(2, 3), F(3, 2))
    assert core.compose_boost_lambda(F(2, 3), F(3, 2)) == F(1)
    assert core.boost_matrix_null(F(2, 3)) == ((F(2, 3), F(0)), (F(0), F(3, 2)))
    # boost_tx: lambda=2, c=1 has gamma=5/4, gamma*beta=3/4, beta=3/5
    assert core.beta_from_lambda(F(2)) == F(3, 5)
    assert core.boost_tx(F(1), F(0), F(2), F(1)) == (F(5, 4), F(3, 4))
    tx = core.boost_tx_form_scan()
    assert tx["tx_checks"] == 2704
    assert tx["form_checks"] == 2704
    assert tx["null_consistency_checks"] == 2704
    assert tx["failures"] == []


def test_beta_lambda_and_cayley_parameterization():
    assert core.lambda_from_beta(F(3, 5)) == F(2)
    assert core.lambda_from_beta(F(4, 5)) == F(3)
    assert core.lambda_from_beta(F(1, 2)) is None  # 3 is not a rational square
    assert core.beta_from_lambda(F(2)) == F(3, 5)
    assert core.cayley_s_from_lambda(F(2)) == F(1, 3)
    assert core.lambda_from_cayley_s(F(1, 3)) == F(2)
    assert core.frame_velocity_from_lambda(F(2), F(1)) == F(-3, 5)
    assert core.lambda_from_frame_velocity(F(-3, 5), F(1)) == F(2)
    cay = core.cayley_scan()
    assert cay["checks"] == 81
    assert cay["failures"] == []
    row = next(r for r in cay["rows"] if r["s"] == "0")
    assert row == {"s": "0", "lambda": "1", "beta": "0", "gamma": "1", "gamma_beta": "0"}


def test_rapidity_bracket_and_error_bounds():
    lo, hi = core.exp_bracket(F(1), 6)
    assert lo == F(1957, 720)
    assert hi == F(31967, 11760)
    assert hi - lo == F(1, 4410)
    assert lo < F(27181, 10000) < hi
    assert core.exp_bracket(F(0), 3) == (F(1), F(1))
    lo_neg, hi_neg = core.exp_bracket(F(-1), 8)
    assert F(0) < lo_neg < hi_neg
    pos_lo, pos_hi = core.exp_bracket(F(1), 8)
    assert lo_neg == F(1) / pos_hi
    assert hi_neg == F(1) / pos_lo
    info = core.rational_lambda_from_rapidity(F(1), 6, "midpoint")
    assert info["lambda"] == "95897/35280"
    assert info["relative_width"] == "8/95893"
    assert info["rapidity_error_bound"] == "8/95893"
    rap = core.rapidity_scan()
    assert rap["checks"] == 16
    assert rap["failures"] == []
    try:
        core.exp_remainder_bound(F(5), 1)
        raise AssertionError("expected ValueError for eta >= n+2")
    except ValueError:
        pass


def test_velocity_addition_contrast():
    res = core.velocity_addition_checks()
    assert res["checks"] == 11
    assert res["failures"] == []
    rows = {(r["beta1"], r["beta2"]): r for r in res["rows"]}
    r = rows[("3/5", "3/5")]
    assert r["lambda_total"] == "4"
    assert r["beta_lorentz"] == "15/17"
    assert r["beta_galilean"] == "6/5"
    assert r["galilean_exceeds_one"] is True
    r2 = rows[("3/5", "4/5")]
    assert r2["lambda_total"] == "6"
    assert r2["beta_lorentz"] == "35/37"
    assert r2["beta_galilean"] == "7/5"


def test_lattice_obstruction_and_integral_lorentz_group():
    obs = core.diagonal_lattice_obstruction_scan()
    assert obs["coprime_pairs_checked"] == 46
    assert obs["integral_boost_parameters"] == ["-1/1", "1/1"]
    assert obs["failures"] == []
    lor = core.integral_lorentz_scan()
    assert lor["tuples_checked"] == 625
    assert lor["matches_exact"] is True
    assert lor["group_closure_checks"] == 16
    assert lor["failures"] == []
    exact = core.integral_lorentz_exact_solutions()
    assert len(exact) == 4
    assert ((1, 0), (0, 1)) in exact and ((-1, 0), (0, -1)) in exact
    assert ((0, 1), (1, 0)) in exact and ((0, -1), (-1, 0)) in exact


def test_rational_boost_refines_lattice():
    ex = core.rational_lattice_image_examples()
    assert set(ex.keys()) == {"2/3", "3/2", "2/1", "1/2"}
    r = ex["2/3"]
    assert r["image_lattice"] == "(2/3)Z x (3/2)Z subset (1/6)Z^2"
    assert r["intersection_with_Z2"] == "2Z x 3Z"
    assert r["sum_lattice"] == "(1/3)Z x (1/2)Z"
    assert r["index_intersection_in_Z2"] == 6
    assert r["index_refinement_over_Z2"] == 6
    assert r["basis_images"] == {"e1": ["2/3", "0"], "e2": ["0", "3/2"]}
    assert r["point_checks"] == 177
    assert r["sum_lattice_checks"] == 22
    assert r["failures"] == []
    for key in ("3/2", "2/1", "1/2"):
        assert ex[key]["failures"] == []


def test_modular_boosts_and_orthogonal_counts():
    assert core.mod_boost(1, 1, 2, 5) == (2, 3)
    assert core.mod_boost(2, 3, 2, 5) == (4, 4)
    scan = core.modular_boost_scan()
    assert scan["bijection_checks"] == 34
    assert scan["invariance_checks"] == 2234
    assert scan["group_law_checks"] == 10252
    assert scan["failures"] == []
    orth = core.modular_orthogonal_scan()
    assert orth["tuples_checked"] == 58518
    assert orth["invertible_failures"] == 0
    assert orth["prime_formula_failures"] == 0
    rows = {r["N"]: r for r in orth["rows"]}
    assert rows[5]["form_preserving_matrices"] == 8
    assert rows[7]["form_preserving_matrices"] == 12
    assert rows[6]["form_preserving_matrices"] == 8
    assert rows[6]["extra_beyond_diagonal_and_swap"] == 4
    extra = rows[6]["extra_example"]
    assert extra["matrix"] == [[2, 3], [3, 2]]
    assert extra["det_is_unit"] is True
    assert extra["preserves_uv"] is True
    assert extra["point_checks"] == 36
    # direct re-verification of the Z_6 extra matrix
    for u in range(6):
        for v in range(6):
            assert ((2 * u + 3 * v) * (3 * u + 2 * v)) % 6 == (u * v) % 6


def test_galilean_contrast():
    res = core.galilean_contrast_scan()
    assert res["tx_checks"] == 147
    assert res["null_checks"] == 147
    assert res["deviation_checks"] == 147
    assert res["failures"] == []
    # exact witnesses at beta = 1/2
    ug, vg = core.galilean_boost_null(F(1), F(0), F(1, 2))
    assert (ug, vg) == (F(3, 4), F(1, 4))
    assert core.cone_class(ug, vg) == "future_timelike"
    ug2, vg2 = core.galilean_boost_null(F(0), F(1), F(1, 2))
    assert (ug2, vg2) == (F(-1, 4), F(5, 4))
    assert core.cone_class(ug2, vg2) == "spacelike"
    w = res["witnesses"]
    assert [x["cone_changed"] for x in w] == [True, True]
    assert w[0]["class_in"] == "future_lightlike"
    assert w[0]["class_out"] == "future_timelike"
    assert w[1]["class_out"] == "spacelike"
    sw = res["speed_witness"]
    assert sw["galilean_speed"] == "1/2"
    assert sw["lightlike_preserved"] is False
    assert core.galilean_boost_tx(F(2), F(3), F(1, 2)) == (F(2), F(2))
    # t-slices preserved
    for t in (-2, 0, 3):
        assert core.galilean_boost_tx(F(t), F(5), F(3, 2))[0] == F(t)


def test_exact_formal_series_and_galilean_limit():
    series = core.lorentz_galilean_series(order=6)
    assert series["order"] == 6
    assert series["lambda_squared_check"] is True
    assert series["lambda_inverse_check"] is True
    assert series["galilean_limit_verified"] is True
    assert series["lambda_series"]["s^0"] == "1"
    assert series["lambda_series"]["s^1"] == "-1*V"
    assert series["lambda_series"]["s^2"] == "1/2*V^2"
    assert series["gamma_series"]["s^2"] == "1/2*V^2"
    assert series["gamma_series"]["s^4"] == "3/8*V^4"
    assert series["sinh_series"]["s^1"] == "-1*V"
    lead = series["leading_deviations"]
    assert lead["delta_t_s2_t_coeff"] == "1/2*V^2"
    assert lead["delta_t_s2_x_coeff"] == "-1*V"
    assert lead["delta_x_s2_x_coeff"] == "1/2*V^2"
    assert lead["delta_x_s2_t_coeff"] == "-1/2*V^3"
    dt = series["delta_t_over_galilean"]
    assert dt["first_nonzero_t_order"] == 2
    assert dt["first_nonzero_x_order"] == 2
    dx = series["delta_x_over_galilean"]
    assert dx["first_nonzero_t_order"] == 2
    assert dx["first_nonzero_x_order"] == 2


def test_committed_results_manifest_and_claims():
    results_path = LANE / "data/results.json"
    assert results_path.exists()
    res = json.loads(results_path.read_text())
    assert res["lane"] == "round10_sr_discrete_boost"
    assert res["owner"] == "round10-sr-discrete-boost"
    assert res["round"] == 10
    assert res["summary"]["all_checks_exact"] is True
    assert res["summary"]["total_failures"] == 0
    assert res["summary"]["failure_list"] == []
    assert res["cone_equivalence_scan"]["cone_equivalence_checks"] == 338
    assert res["rational_boost_scan"]["law_point_checks"] == 3136
    assert res["integral_lorentz_scan"]["matches_exact"] is True
    assert res["diagonal_lattice_obstruction_scan"]["integral_boost_parameters"] == ["-1/1", "1/1"]
    assert res["modular_boost_scan"]["group_law_checks"] == 10252
    assert res["modular_orthogonal_scan"]["tuples_checked"] == 58518
    assert res["galilean_contrast_scan"]["witnesses"][0]["cone_changed"] is True
    assert res["lorentz_galilean_series"]["galilean_limit_verified"] is True

    manifest = json.loads((LANE / "manifest.json").read_text())
    assert manifest["lane"] == "round10_sr_discrete_boost"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round10_sr_discrete_boost.run_all"
    assert manifest["results_sha256"] == hashlib.sha256(results_path.read_bytes()).hexdigest()
    for rel, want in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert hashlib.sha256(path.read_bytes()).hexdigest() == want, rel
    expected_sources = {
        "experiments/round10_sr_discrete_boost/__init__.py",
        "experiments/round10_sr_discrete_boost/core.py",
        "experiments/round10_sr_discrete_boost/run_all.py",
        "experiments/round10_sr_discrete_boost/notes.md",
        "experiments/round10_sr_discrete_boost/claims.tsv",
        "tests/test_round10_sr_discrete_boost.py",
    }
    assert set(manifest["source_sha256"].keys()) == expected_sources

    with (LANE / "claims.tsv").open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        assert reader.fieldnames == [
            "id", "claim", "status", "evidence", "source",
            "assumptions", "strongest_objection", "owner", "round",
        ]
        rows = list(reader)
    assert len(rows) == 14
    ids = [r["id"] for r in rows]
    assert len(set(ids)) == len(ids)
    assert all(not i.startswith("R10") and "-" not in i for i in ids)
    assert all(r["owner"] == "round10-sr-discrete-boost" for r in rows)
    assert all(r["round"] == "10" for r in rows)
    assert all(r["status"] in {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"} for r in rows)
    assert all(r["claim"].strip() and r["evidence"].strip() for r in rows)
