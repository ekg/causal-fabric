"""Tests for round10_sr_adv: fresh adversarial replication of SR/continuum/Dirac."""
from __future__ import annotations

import ast
import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round10_sr_adv import audit, boosts, core, doubling, lightcone, splitstep, walk1d
from experiments.round10_sr_adv.exact import pi_interval

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round10_sr_adv"
F = Fraction
TARGET_LANES = [
    "round10_sr_discrete_boost",
    "round10_sr_continuum_limit",
    "round10_qca_dirac",
    "round10_qca_doubling",
    "round10_qca_nosignal",
    "round10_relativistic_objects",
]


def test_no_target_lane_imports():
    banned = {f"experiments.{lane}" for lane in TARGET_LANES}
    for path in LANE.glob("*.py"):
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not any(alias.name == b or alias.name.startswith(b + ".") for b in banned), (path, alias.name)
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                assert not any(mod == b or mod.startswith(b + ".") for b in banned), (path, mod)


def test_lightcone_nosignal_and_superluminal_witness():
    g = lightcone.check_gates_unitary()
    assert g["failures"] == []
    assert g["checks"] == 10
    sup = lightcone.lightcone_support_scan()
    assert sup["failures"] == []
    assert sup["checks"] > 100
    assert sup["tightness_witnesses"]
    order = lightcone.causal_order_scan()
    assert order["failures"] == []
    assert [r["transitive_composable_pairs"] for r in order["rows"]] == [500, 728, 290, 392, 282]
    comm = lightcone.spacelike_commutator_scan()
    assert comm["failures"] == []
    assert comm["timelike_commutator_nonzero"]
    ns = lightcone.no_signaling_scan()
    assert ns["failures"] == []
    assert all(ns["cptp"].values())
    supd = lightcone.superluminal_and_dynamical()
    assert supd["failures"] == []
    nc = supd["nonlocal_cnot"]
    assert nc["probability_without_X3"] == "16/25"
    assert nc["probability_with_X3"] == "9/25"
    assert nc["probability_delta"] == "-7/25"
    assert nc["violates_light_cone"] is True
    lc = supd["local_circuit"]
    assert lc["local_signals"] is False
    assert lc["probability_without_X3"] == "9/25"
    assert lc["probability_with_X3_site3"] == "9/25"
    assert lc["timelike_changes"] is True


def test_boosts_exact_scans_and_new_checkerboard_obstruction():
    cone = boosts.cone_equivalence_scan()
    assert cone["cone_equivalence_checks"] == 338
    assert cone["future_cone_checks"] == 182
    assert cone["past_cone_checks"] == 182
    assert cone["failures"] == []
    rt = boosts.tx_null_roundtrip_scan()
    assert rt["roundtrip_checks"] == 338 and rt["form_checks"] == 338 and rt["failures"] == []
    rb = boosts.rational_boost_scan()
    assert rb["law_matrix_checks"] == 64
    assert rb["law_point_checks"] == 3136
    assert rb["identity_checks"] == 16 and rb["inverse_checks"] == 16
    assert rb["form_invariance_checks"] == 392
    assert rb["cone_preservation_checks"] == 392 and rb["sign_preservation_checks"] == 392
    assert rb["failures"] == []
    tx = boosts.boost_tx_form_scan()
    assert tx["tx_checks"] == 2704 and tx["form_checks"] == 2704 and tx["null_consistency_checks"] == 2704
    assert tx["failures"] == []
    cay = boosts.cayley_scan()
    assert cay["checks"] == 81 and cay["failures"] == []
    row = next(r for r in cay["rows"] if r["s"] == "-4/5")
    assert row == {"s": "-4/5", "lambda": "1/9", "beta": "-40/41", "gamma": "41/9", "gamma_beta": "-40/9"}
    rap = boosts.rapidity_scan()
    r1 = next(r for r in rap["examples"] if r["eta"] == "1")
    assert r1["interval_lo"] == "1957/720" and r1["interval_hi"] == "31967/11760"
    assert r1["width"] == "1/4410" and r1["lambda"] == "95897/35280"
    diag = boosts.diagonal_lattice_obstruction_scan()
    assert diag["coprime_pairs_checked"] == 46
    assert diag["integral_boost_parameters"] == ["-1/1", "1/1"]
    assert diag["failures"] == []
    integ = boosts.integral_lorentz_scan()
    assert integ["tuples_checked"] == 625
    assert integ["matches_exact"] and integ["group_closure_checks"] == 16 and len(integ["found"]) == 4
    checker = boosts.checkerboard_lattice_scan()
    assert checker["coprime_pairs_checked"] == 46
    assert checker["preserving_parameters"] == ["-1", "1"]
    assert checker["failures"] == []
    gal = boosts.galilean_contrast_scan()
    assert gal["tx_checks"] == 147 and gal["null_checks"] == 147 and gal["deviation_checks"] == 147
    ws = {(w["u_in"], w["v_in"]): w for w in gal["witnesses"]}
    assert ws[("1", "0")]["uv_out"] == "3/16" and ws[("1", "0")]["class_out"] == "future_timelike"
    assert ws[("0", "1")]["uv_out"] == "-5/16" and ws[("0", "1")]["class_out"] == "spacelike"
    va = boosts.velocity_addition_checks()
    vrow = next(r for r in va["rows"] if r["beta1"] == "3/5" and r["beta2"] == "3/5")
    assert vrow["beta_lorentz"] == "15/17" and vrow["beta_galilean"] == "6/5"
    assert vrow["galilean_exceeds_one"] is True
    lgs = boosts.lorentz_galilean_series()
    assert lgs["delta_x_t_coefficients"]["s^2"] == "-1/2*V^3"
    assert lgs["delta_x_t_coefficients"]["s^4"] == "-3/8*V^5"
    assert lgs["delta_t_t_coefficients"]["s^2"] == "1/2*V^2"
    assert lgs["gamma_series"]["s^6"] == "5/16*V^6"
    alt = boosts.alternative_conventions_checks()
    assert alt["failures"] == []


def test_splitstep_symbol_series_remainders_and_proof_audit():
    sym = splitstep.split_step_symbol()
    assert sym["all_ok"]
    assert sym["trace"] == {(1,): F(9, 25), (0,): F(-32, 25), (-1,): F(9, 25)}
    fx = splitstep.fixed_mu_series(12)
    assert fx["residual_ok"]
    assert fx["delta_coefficients"]["2"] == "3/16"
    assert fx["delta_coefficients"]["4"] == "-43/4096"
    assert fx["delta_coefficients"]["6"] == "8221/7864320"
    assert fx["y_sq_coefficients"][0]["rational_part"] == "0"
    assert fx["y_sq_coefficients"][0]["y0_coefficient"] == "3/8"
    assert fx["y_sq_coefficients"][1]["rational_part"] == "9/256"
    assert fx["y_sq_coefficients"][1]["y0_coefficient"] == "-43/2048"
    biv = splitstep.bivariate_series(8)
    assert biv["pure_x_part_is_x_squared"] is True
    assert len(biv["terms"]) == 11
    ana = splitstep.analytic_remainder_constants()
    assert ana["failures"] == []
    assert ana["F_disk_upper"] == "29569/40000"
    assert ana["M_G"] == "11449/2500"
    assert ana["Cauchy_C4_C6"] == "11449/1250"
    assert ana["sharper_Cauchy_constant"] == "11449/1875"
    grid = splitstep.grid_remainder_checks()
    assert grid["checks"] == 28 and grid["failures"] == []
    assert all(r["D2_bound_ok"] and r["D4_bound_ok"] for r in grid["rows"])
    cb = splitstep.scaling_bound_certificates()
    assert cb["all_ok"]
    assert cb["C_polynomial_independent"] == "10338817/1769472"
    assert cb["C6_independent"] == "760662533/8847360"
    assert cb["C6_independent_le_target"]
    sg = splitstep.scaling_grid_checks()
    assert sg["checks"] == 75 and sg["failures"] == []
    poin = splitstep.poincare_residuals()
    lead = poin["boost_invariance_residual"]["leading_x_coefficient"]
    assert lead["rational_part"] == "24/25" and lead["y0_coefficient"] == "-9/25"
    assert poin["slope_squared_at_x_pi_over_2"] == "9/41"
    aud = splitstep.linear_symmetry_proof_audit()
    assert aud["target_addition_step_correct"] is False
    assert aud["ratios_disjoint"] is True
    assert aud["conclusion_no_continuous_linear_symmetry"] is True
    massless = splitstep.massless_case_check()
    assert massless["symbol_is_diagonal"] is True
    cross = splitstep.cross_lane_isospectral_checks()
    assert cross["isospectral_square"]["trace_equal"] and cross["isospectral_square"]["det_equal"]
    assert cross["complex_coin_equals_real_rotation_by_V"] is True
    alt = splitstep.alternative_conventions()
    assert alt["failures"] == []


def test_walk1d_series_ring_mpo_and_dirac3d():
    sym = walk1d.single_coin_symbol_checks()
    assert sym["all_ok"]
    assert sym["U_at_k0_trace"] == "GQ(6/5,0)"
    assert sym["U_at_kpi_trace"] == "GQ(-6/5,0)"
    disp = walk1d.single_coin_dispersion_series(12)
    assert disp["residual_ok"]
    assert [str(x) for x in disp["g"].c[:5]] == ["0", "0", "3/8", "0", "-43/512"]
    vg = walk1d.single_coin_group_velocity_series(12)
    assert vg["residual_ok"]
    assert [str(x) for x in vg["v"].c[:4]] == ["0", "3/4", "0", "-43/128"]
    poly, res = walk1d.omega_sq_series_yz(8)
    assert res is True
    assert poly.coeff_of((1, 1)) == F(-1, 3)
    assert poly.coeff_of((2, 2)) == F(4, 945)
    sr = walk1d.scaling_series(F(3, 4), 12)
    assert sr["dispersion_residual_ok"] and sr["velocity_even_only"]
    assert sr["energy_series"][3] == "-3/40"
    assert sr["velocity_series"][2] == "-41/250"
    # independently corrected top-degree velocity coefficient (target value is refuted)
    assert sr["velocity_series"][12] == "716116142128133/23950080000000000000"
    two = walk1d.two_boost_composition()
    assert two["all_ok"]
    assert two["error_coeff_q12_minus_relativistic_add"] == "-23884/253265"
    heff = walk1d.heff_series_tau_mp(12)
    assert heff["no_tau3_terms"] is True
    assert len(heff["terms_tau_le_4"]) == 9
    assert heff["tau5_y_m3p3"]["coeff"] == "-2/45"
    ring8 = walk1d.ring_walk_1d(8, 4)
    assert ring8["unitary"] and ring8["symbol_quadratic_relation"]
    assert ring8["unitarity_checks"] == 136 and ring8["fourier_checks"] == 1024
    assert ring8["fourier_failures"] == []
    ring16 = walk1d.ring_walk_1d(16, 4)
    assert ring16["unitary"] and ring16["symbol_quadratic_relation"]
    assert ring16["unitarity_checks"] == 528 and ring16["fourier_checks"] == 4096
    assert ring16["fourier_failures"] == []
    weyl = walk1d.weyl_2d_checks()
    assert weyl["laurent_unitary"] and weyl["laurent_det_one"]
    assert weyl["n_gapless"] == 4
    corners = {(tuple(g["m"]), g["U_equals_+I"], g["U_equals_-I"]) for g in weyl["gapless_momenta"]}
    assert corners == {((0, 0), True, False), ((0, 2), False, True), ((2, 0), False, True), ((2, 2), True, False)}
    ranks = walk1d.mpo_ranks()
    assert ranks["N=4"]["cut_ranks"] == [2, 2]
    assert ranks["N=8"]["cut_ranks"] == [2, 3, 2]
    d3 = walk1d.dirac_3d_checks()
    assert d3["failures"] == [] and d3["coin_dimension"] == 4
    d3l = walk1d.dirac_3d_laurent_check()
    assert d3l["laurent_unitary"] is True
    spin = walk1d.parity_mass_spinor_checks()
    assert spin["failures"] == [] and spin["trace_at_k0"] == "6/5"


def test_doubling_and_audit():
    dbl = doubling.run_doubling()
    assert dbl["all_ok"] and dbl["failures"] == []
    naive = dbl["naive_zero_modes"]["massless"]
    assert naive["1"]["distinct_momenta"] == 2 and naive["1"]["kernel_dimension_total"] == 4
    assert naive["2"]["distinct_momenta"] == 4 and naive["2"]["kernel_dimension_total"] == 8
    assert naive["3_weyl_2comp"]["distinct_momenta"] == 8 and naive["3_weyl_2comp"]["kernel_dimension_total"] == 16
    assert naive["3_dirac_4comp"]["distinct_momenta"] == 8 and naive["3_dirac_4comp"]["kernel_dimension_total"] == 32
    assert all(v["net_chirality"] == 0 for v in naive.values())
    wilson = dbl["wilson_zero_modes"]["fixed_mass_records"]
    assert wilson["d1_r1_m0"]["net_chirality"] == 1
    assert wilson["d2_r1_m0"]["net_chirality"] == 1
    assert wilson["d3_r1_m0"]["net_chirality"] == 0
    had = dbl["qca_hadamard"]
    assert had["count_ok"] and had["distinct_gap_closing_pairs"] == 4 and had["distinct_momenta"] == 2
    fd = dbl["naive_finite_difference_counterexamples"]
    assert fd["central_difference_kg"]["x4_coefficient"] == "-1/12"
    assert fd["forward_difference_weyl"]["x4_coefficient"] == "-1/3"
    au = audit.run_audit()
    assert au["all_ok"] and au["failures"] == []
    t3 = au["theorem3_constant_audit"]
    assert t3["fails_at_Omega_pi_over_3"] is True
    assert t3["repaired_polynomial_positive"] is True
    assert au["weyl_2d_degree2_continuum"]["exact_degree2_log_matches"] is True
    assert au["theorem3_numeric_support"]["final_bound_violations"] == 0


def test_results_cross_check_claims_and_manifest():
    results_path = LANE / "data" / "results.json"
    manifest_path = LANE / "manifest.json"
    assert results_path.exists(), "run python3 -m experiments.round10_sr_adv.run_all first"
    assert manifest_path.exists()
    results = json.loads(results_path.read_text())
    manifest = json.loads(manifest_path.read_text())
    assert results["lane"] == "round10_sr_adv" and results["owner"] == "round10-sr-adv"
    assert results["totals"]["all_ok"] is True
    assert results["totals"]["failures"] == []
    cc = results["cross_check"]
    assert cc["n_compared"] >= 80
    expected = {
        "sdb_galilean_equals_one_label",
        "scl_linear_symmetry_proof_step",
        "dirac_theorem3_proof_constant",
        "relobj_scaling_velocity_degree12",
    }
    assert set(cc["mismatches"]) == expected
    assert results["target_results_sha256"]
    # manifest integrity against committed files
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == hashlib.sha256(results_path.read_bytes()).hexdigest()
    assert "tests/test_round10_sr_adv.py" in manifest["source_sha256"]
    for rel, digest in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == digest, rel
    # claims.tsv exact 9 columns and owner/round
    lines = (LANE / "claims.tsv").read_text().strip("\n").split("\n")
    header = lines[0].split("\t")
    assert header == ["id", "claim", "status", "evidence", "source", "assumptions", "strongest_objection", "owner", "round"]
    valid = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    for line in lines[1:]:
        parts = line.split("\t")
        assert len(parts) == 9, line[:60]
        assert parts[7] == "round10-sr-adv"
        assert parts[8] == "10"
        assert parts[2] in valid, parts[2]


def test_pi_interval_sanity():
    pi = pi_interval(20)
    assert Fraction(314, 100) < pi.lo < pi.hi < Fraction(315, 100)
