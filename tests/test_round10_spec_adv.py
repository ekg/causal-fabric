"""Tests for the Round-10 `qca-spec-adv` specification/axiom audit lane."""
from __future__ import annotations

import ast
import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

import pytest

from experiments.round10_spec_adv import core

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "experiments" / "round10_spec_adv"
RESULTS_PATH = BASE / "data" / "results.json"
MANIFEST_PATH = BASE / "manifest.json"
CLAIMS_PATH = BASE / "claims.tsv"

ACCEPTED_STATUSES = {
    "proved",
    "independently reproduced",
    "numerically supported",
    "conjectural",
    "refuted",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture(scope="module")
def results():
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Manifest / claims contract
# ---------------------------------------------------------------------------


def test_manifest_and_claims_contract():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round10-qca-spec-adv"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round10_spec_adv.run_all"
    assert manifest["deterministic"] is True
    assert manifest["results_sha256"] == sha256(RESULTS_PATH)
    for rel, h in manifest["source_sha256"].items():
        assert (ROOT / rel).exists(), rel
        assert sha256(ROOT / rel) == h, rel
    for rel in (
        "experiments/round10_spec_adv/core.py",
        "experiments/round10_spec_adv/run_all.py",
        "experiments/round10_spec_adv/notes.md",
        "experiments/round10_spec_adv/claims.tsv",
        "tests/test_round10_spec_adv.py",
    ):
        assert rel in manifest["source_sha256"]

    lines = CLAIMS_PATH.read_text(encoding="utf-8").splitlines()
    assert lines[0] == core.CLAIMS_HEADER
    rows = [line.split("\t") for line in lines[1:] if line.strip()]
    assert len(rows) == 15
    for row in rows:
        assert len(row) == 9
        assert row[7] == "round10-qca-spec-adv"
        assert row[8] == "10"
        assert row[2] in ACCEPTED_STATUSES
        assert all(cell.strip() for cell in row)
    ids = [r[0] for r in rows]
    assert len(set(ids)) == len(ids)
    assert all(not i.startswith("round10") for i in ids)


def test_audit_imports_no_other_lane_at_module_scope():
    """The audit must not import another lane at module scope (read-only)."""
    tree = ast.parse((BASE / "core.py").read_text(encoding="utf-8"))
    bad = []
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("experiments.round10_"):
            if not node.module.startswith("experiments.round10_spec_adv"):
                bad.append(node.module)
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.startswith("experiments.round10_") and not alias.name.startswith(
                    "experiments.round10_spec_adv"
                ):
                    bad.append(alias.name)
    assert bad == []


def test_results_contain_no_floating_point(results):
    def walk(obj, path="root"):
        if isinstance(obj, float):
            raise AssertionError(f"float at {path}")
        if isinstance(obj, dict):
            for k, v in obj.items():
                walk(v, f"{path}.{k}")
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                walk(v, f"{path}[{i}]")

    walk(results)


# ---------------------------------------------------------------------------
# Exact arithmetic primitives
# ---------------------------------------------------------------------------


def test_exact_series_primitives():
    # cos and sin of the identity series
    one = [F(0)] * 8
    one[1] = F(1)
    cosx = core.ps_cos(one, 8)
    sinx = core.ps_sin(one, 8)
    assert cosx[:8] == [F(1), F(0), F(-1, 2), F(0), F(1, 24), F(0), F(-1, 720), F(0)]
    assert sinx[:8] == [F(0), F(1), F(0), F(-1, 6), F(0), F(1, 120), F(0), F(-1, 5040)]
    # sqrt of a square series
    a = core.ps_mul(cosx, cosx, 8)
    sq = core.ps_sqrt_square(a, 8)
    assert sq[:8] == [F(1), F(0), F(-1, 2), F(0), F(1, 24), F(0), F(-1, 720), F(0)]


def test_exact_gf2_and_gate_primitives():
    # GF(2) rank and Frobenius on a tiny ring
    A = core._circulant(1, 1, 1, 4)  # rule 150 on Z_4: A^2 = I
    assert core.gf2_mat_pow(A, 2) == [[1 if i == j else 0 for j in range(4)] for i in range(4)]
    assert core.gf2_rank([0b101, 0b011, 0b110], 3) == 2
    # observability rank formula spot checks including w = 1
    assert core._observability_rank(0, 1, 0, 1, 0) == 1
    assert core._observability_rank(0, 0, 0, 1, 0) == 1
    assert core._observability_rank(1, 1, 1, 4, 0) == 2
    assert core._observability_rank(0, 0, 1, 8, 1) == 3
    # two-qubit CNOT is unitary in Q(i) and has operator Schmidt rank 2
    assert core.m2_eq(core.m2_mul(core.m2_dag(core.G_CNOT_LSB), core.G_CNOT_LSB), core.m2_identity(4))
    assert core.m2_det(core.G_CNOT_LSB) == core.qi(-1, 0)
    rank, norms = core._op_schmidt_rank(core.G_CNOT_LSB)
    assert rank == 2 and len(set(norms)) == 1


# ---------------------------------------------------------------------------
# Schema compliance audit
# ---------------------------------------------------------------------------


def test_schema_audit_contract(results):
    schema = results["sections"]["schema_compliance"]
    assert schema["checks"] == 220
    assert schema["failures"] == 6
    assert len(schema["lanes"]) == 11
    deviating = {(d["lane"], d["check"]) for d in schema["deviations"]}
    assert deviating == {
        ("round10_sr_discrete_boost", "manifest_lane_field_matches_claims_owner"),
        ("round10_qca_entanglement_geometry", "manifest_lane_field_matches_claims_owner"),
        ("round10_qca_bench", "manifest_lane_field_matches_claims_owner"),
        ("round10_qca_dirac", "source_map_records_init_py"),
        ("round10_sr_continuum_limit", "source_map_records_init_py"),
        ("round10_qca_bench", "source_map_names_a_core_module"),
    }
    # every non-hygiene contract check passes for every lane
    hygiene = {
        "manifest_lane_field_matches_claims_owner",
        "source_map_records_init_py",
        "source_map_names_a_core_module",
    }
    for lane, info in schema["lanes"].items():
        for chk in info["checks"]:
            if chk["name"] not in hygiene:
                assert chk["ok"], (lane, chk["name"], chk["detail"])


# ---------------------------------------------------------------------------
# Convention audit
# ---------------------------------------------------------------------------


def test_convention_witnesses(results):
    conv = results["sections"]["conventions"]
    assert conv["anchor_missing"] == []
    assert conv["witness_count"] == 8
    assert conv["verdict_counts"] == {"consistent": 3, "needs_qualification": 5}
    by_id = {w["id"]: w for w in conv["witnesses"]}

    w1 = by_id["W1_site_and_local_gate_index_convention"]["witness"]
    assert w1["matrices_equal"] is False
    assert w1["msb_equals_swap_conjugate_of_lsb"] is True

    w3 = by_id["W3_null_coordinate_sign_convention"]["witness"]
    assert w3["beta"] == "4/5"
    assert w3["rest_point_image_velocity_sr_discrete_boost"] == "4/5"
    assert w3["rest_point_image_velocity_relativistic_objects"] == "-4/5"
    assert w3["opposite"] is True

    w4 = by_id["W4_boost_parameterisations_reconciled"]["witness"]
    assert w4["all_identities_hold"] is True

    w5 = by_id["W5_arithmetic_field_containment"]["witness"]
    assert w5["sqrt3_in_Q_zeta8"] is False
    assert w5["sqrt3_in_Q_zeta24"] is True
    assert w5["all_ok"] is True
    for key in (
        "zeta24_pow12_is_minus_one",
        "i_equals_zeta24_pow6",
        "zeta8_equals_zeta24_pow3",
        "sqrt2_in_Q_zeta24",
        "sqrt3_in_Q_zeta24",
        "i_equals_zeta8_pow2_in_Q_zeta8",
        "sqrt2_in_Q_zeta8",
    ):
        assert w5["checks"][key] is True, key

    w7 = by_id["W7_mass_gap_parameter_reconciliation"]["witness"]
    assert w7["single_coin_k2_coefficient"] == "3/8"
    assert w7["split_step_x2_coefficient"] == "3/16"
    assert w7["ratio"] == "2"

    w8 = by_id["W8_shift_symbol_conventions"]["witness"]
    assert w8["any_pair_equal"] is False
    assert w8["determinants"]["z_times_I2"] == "-1+0i"

    # undeclared model fields are recorded, not silently dropped
    assert "round10_qca_nosignal.symbol" in conv["undeclared_fields"]
    assert "round10_qca_nosignal.units" in conv["undeclared_fields"]
    assert "round10_qm_stabilizer_clifford.units" in conv["undeclared_fields"]


# ---------------------------------------------------------------------------
# Axiom audit
# ---------------------------------------------------------------------------


def test_axiom_audit(results):
    ax = results["sections"]["axioms"]
    assert ax["overclaim_candidate_count"] == 0
    assert ax["disclaimer_matches_negated"] >= 8
    for lane, info in ax["lanes"].items():
        assert info["assumptions_nonempty"] is True
        assert info["evidence_nonempty"] is True
        assert info["overclaim_candidates"] == []
    assert ax["all_declaration_phrases_found"] is True
    hb = ax["axiom_census_cross_check"]["round10_qm_hilbert_born"]
    assert hb["axiom_count"] == 6 and hb["derived_count"] == 8
    assert hb["all_axioms_marked_assumed"] is True
    assert hb["all_derived_marked_derived"] is True
    assert hb["born_rule_is_assumed_not_derived"] is True
    qm = ax["axiom_census_cross_check"]["round10_qca_model"]
    assert len(qm["axiom_ids"]) == 10
    assert "HQ-ARITH-1" in qm["hypothesis_ids"]
    ids = [f["id"] for f in ax["adjudicated_findings"]]
    assert len(ids) == 4
    s1 = ax["adjudicated_findings"][0]["witness"]
    assert s1["mass_wording_in_claim"] is True
    assert s1["mass_identification_in_assumptions"] is False


# ---------------------------------------------------------------------------
# Independent re-derivations
# ---------------------------------------------------------------------------


def test_dispersion_series_match(results):
    rd = results["sections"]["rederivation"]
    sc = rd["single_coin_dispersion"]
    assert sc["g_all_match"] is True
    assert sc["vg_all_match"] is True
    assert sc["DIA_03_all_match"] is True
    assert sc["DIA_03_extra_terms_through_total_degree_8"] == {}
    band = rd["relativistic_objects_band_bounds"]
    assert band["both_match"] is True

    sp = rd["split_step_family"]
    assert sp["r_all_match"] is True
    assert sp["C04_all_match"] is True
    assert all(sp["c2_c4_c6_identities"].values())
    c05 = sp["C05_remainder_chain"]
    assert c05["F_disk_equals_29569_over_40000"] is True
    assert c05["3_over_4_le_49_over_64"] is True
    assert c05["two_M_G_le_10"] is True
    c06 = sp["C06_constant"]
    assert c06["sum_equals_C6"] is True

    sb = rd["scaling_and_boost"]
    assert sb["q_3over4_energy_eps3"]["match"] is True
    assert sb["q_3over4_velocity_eps2"]["match"] is True
    assert sb["boost_residual_first_nonzero"]["claim_degree4_coeff_3_over_32"] is True
    assert sb["two_boost_composition"]["matches_minus_3283_over_41070"] is True
    assert sb["two_boost_composition"]["matches_minus_23884_over_253265"] is True


def test_boost_and_lattice_obstructions(results):
    bl = results["sections"]["rederivation"]["boost_and_lattice_obstructions"]
    il = bl["integral_lorentz_group"]
    assert il["equals_klein_four_group"] is True
    assert il["all_solutions_preserve_form_on_grid"] is True
    assert il["group_closure_holds"] is True
    dl = bl["diagonal_lattice_obstruction"]
    assert dl["matches_plus_minus_one"] is True
    mod = bl["modular_counts"]
    assert mod["3"]["total"] == 4
    assert mod["5"]["total"] == 8
    assert mod["7"]["matches_prime_formula"] is True
    assert mod["6"]["total"] == 8
    assert len(mod["6"]["extra"]) == 4
    assert bl["sublattice_image"]["all_ok"] is True
    assert bl["galilean_contrast"]["deviation_formula_matches_grid"] is True
    assert bl["galilean_contrast"]["maps_to_future_timelike"] is True


def test_obstruction_rederivations(results):
    ob = results["sections"]["rederivation"]["obstruction_rederivation"]
    c11 = ob["C11_discrete_symmetry"]
    assert c11["only_solution_M_zero"] is True
    assert c11["slope_pi2_squared"]["match"] is True
    c09 = ob["C09_boost_residual"]
    assert c09["x^1_rational_part"]["match"] is True
    assert c09["x^3_rational_part"]["match"] is True
    assert c09["leading_coeff_2mnu_minus_nu2_y0"] is True
    c08 = ob["C08_Delta_series"]
    for key in ("x^1_y0_coeff", "x^3_const", "x^3_y0_coeff", "x^5_const", "x^5_y0_coeff"):
        assert c08[key]["match"] is True, key
    c10 = ob["C10_c4_nonvanishing"]
    assert c10["matches_claim"] is True
    assert c10["c4_const"] == "9/256"
    assert c10["c4_y0_coeff"] == "-43/2048"
    triv = ob["C12_finite_dimensional_triviality"]
    assert triv["trivial_only"] is True
    o1 = ob["O1_net_chirality"]
    assert o1["naive_d1_net_zero"] is True
    assert o1["wilson_single_corner_net_plus_one"] is True


def test_c13_counterexample_and_qualifications(results):
    rd = results["sections"]["rederivation"]
    nd = rd["naive_finite_difference"]
    assert nd["central_difference_kg"]["taylor_matches_claim"] is True
    assert nd["central_difference_kg"]["y_pi_sq_minus_mu_sq"] == "4"
    assert nd["central_difference_kg"]["claim_says_mu_sq"] is False
    assert nd["forward_difference_weyl"]["y_pi_sq_minus_mu_sq"] == "0"
    assert nd["forward_difference_weyl"]["claim_says_mu_sq"] is True
    assert nd["C13_x_pi_counterexample"]["verdict"] == "counterexample_found"

    joint = rd["qca_doubling_D08_joint_expansion"]
    assert joint["exact_terms_total_degree_le_4"]["theta^2 k^2"] == "-1/3"
    assert joint["fixed_theta_coefficient_series"]["theta^4"] == "-1/45"
    assert joint["verdict"] == "needs_qualification"

    uc = rd["doubling_and_gap_closing"]["unit_circle_criterion"]
    assert uc["t_equals_infinity_r_plus"] == "-1"
    assert uc["t_equals_infinity_abs_r_plus_sq_minus_1"] == "0"
    assert uc["verdict"] == "needs_qualification"

    ov = rd["light_cone_and_nosignal"]["overlapping_layer_witness"]
    assert ov["inside_cone"] is False
    assert ov["verdict"] == "needs_qualification"


def test_doubling_and_gap_closing(results):
    dg = results["sections"]["rederivation"]["doubling_and_gap_closing"]
    assert dg["naive_d1_H_squared"]["matches_sum_s_sq_plus_m_sq_times_I"] is True
    assert dg["naive_d2_H_squared"]["matches_sum_s_sq_plus_m_sq_times_I"] is True
    assert dg["naive_d3_weyl_H_squared"]["matches_sum_s_sq_times_I"] is True
    assert dg["naive_d3_dirac_H_squared"]["matches_sum_s_sq_plus_m_sq_times_I"] is True
    assert dg["corner_counts_2_to_the_d"] is True
    assert dg["net_chirality_zero_at_m0"] is True
    assert dg["corner_tables"]["d=3"]["zero_momentum_count"] == 8
    assert dg["wilson_mass_axis_net_zero"] is True
    assert dg["wilson_fixed_m0_single_corner_net_plus_one"] is True
    rows = {r["t"]: r for r in dg["coined_walk_rows"]}
    assert rows["1/2"]["r_plus"] == "3" and rows["1/2"]["r_minus"] == "1/3"
    assert rows["1/2"]["gap_closings_zero"] is True
    assert rows["0"]["r_plus"] == "1"
    assert rows["1"]["gap_closings_zero"] is True  # c = 0: P = 2z has no unit-circle root
    assert dg["t_half_roots_match_claim"] is True
    hw = dg["hadamard_walk"]
    assert hw["det_equals_minus_one"] is True
    assert hw["trace_is_z_minus_zinv_over_sqrt2"] is True
    assert hw["det_U_minus_I_is_zinv_minus_z_over_sqrt2"] is True
    assert hw["v_plus_is_plus1_eigenvector"] is True
    assert hw["v_minus_is_minus1_eigenvector"] is True


def test_gf2_bridge(results):
    g = results["sections"]["rederivation"]["gf2_bridge"]
    assert g["frobenius"]["checks"] == 320
    assert g["frobenius"]["all_match"] is True
    assert g["observability_rank"]["checks"] == 448
    assert g["observability_rank"]["all_match"] is True
    c = g["structural_vs_exact_cone"]
    assert (c["rows"], c["strict"], c["equal"]) == (384, 104, 280)
    assert c["matches_entanglement_geometry_EG_03_counts"] is True
    gt = g["graph_tensors_N3"]
    assert gt["all_three_party_cuts_lambda_2_for_90_102_150_170"] is True
    assert gt["single_site_cut_count_for_90_102_150_170"] == 12
    assert gt["all_cuts_lambda_2_for_90_102_150_170"] is True
    assert gt["flattening_rank_equals_2_to_r_A_all_rules"] is True
    assert gt["r_A_2_r_R_3_for_90_102_170_single_site_cuts"] is True


def test_light_cone_and_nosignal(results):
    lc = results["sections"]["rederivation"]["light_cone_and_nosignal"]
    sc = lc["support_containment"]
    assert sc["checks"] == 432
    assert sc["all_inside_cone"] is True
    assert sc["failure_count"] == 0
    assert lc["tightness_witness"]["tight"] is True
    ns = lc["nosignal_witnesses"]
    assert ns["nonlocal_before"] == "16/25"
    assert ns["nonlocal_after_X3"] == "9/25"
    assert ns["nonlocal_delta"] == "-7/25"
    assert ns["local_before"] == "337/625"
    assert ns["local_after_X3"] == "337/625"
    assert ns["convention_changes_rational"] is True
    assert ns["local_before_under_site0_MSB_convention"] == "16/25"
    assert lc["spacelike_commutator_nonlocal"]["claim_nonzero_commutator"] is True
    assert lc["spacelike_commutator_local"]["claim_zero_commutator"] is True
    assert lc["nonlocal_gate_support_violation"]["violates_r1_cone"] is True


def test_entanglement(results):
    ent = results["sections"]["rederivation"]["entanglement"]
    g = ent["two_qubit_gate_operator_schmidt"]
    assert g["cnot_rank_2"] and g["cz_rank_2"] and g["swap_rank_4"]
    assert g["all_flat"] is True
    assert ent["bell_and_qudit"]["m=4"]["rank"] == 16
    assert ent["bell_and_qudit"]["qudit_chi_3"]["rank"] == 3
    cs = ent["cluster_state_cycle"]
    assert cs["checks"] == 322
    assert cs["all_match_min_interval_2"] is True
    spot = ent["cluster_ring_N6_spot"]
    assert spot["[0]"]["flattening_rank"] == 2
    assert spot["[0, 1]"]["flattening_rank"] == 4
    assert ent["ghz"]["n=3"]["expected_1"] is True


# ---------------------------------------------------------------------------
# Cross-lane reconciliation and verdict ledger
# ---------------------------------------------------------------------------


def test_symbol_spot_certificates(results):
    spc = results["sections"]["rederivation"]["symbol_spot_certificates"]
    assert spc["qca_dirac_DIA_01"]["all_ok"] is True
    assert spc["qca_model_claim_03_eigenvalues"]["all_ok"] is True
    d08 = spc["qca_dirac_DIA_08_weyl_corners"]
    assert d08["pattern_plus_minus_minus_plus"] is True
    assert d08["jacobian_det_one_at_all_corners"] is True
    assert d08["doubling_corner_count"] == 4


def test_cross_lane_reconciliation(results):
    cross = results["sections"]["cross_lane"]
    assert cross["item_count"] == 8
    assert cross["mismatch_count"] == 1
    by_id = {it["id"]: it for it in cross["items"]}
    assert by_id["X8_convention_dependent_rational"]["verdict"] == "needs_qualification"
    assert by_id["X8_convention_dependent_rational"]["recomputed"]["different"] is True
    assert by_id["X3_doubling_counts"]["verdict"] == "consistent_after_convention_mapping"
    assert by_id["X2_dispersion_leading_coefficients"]["recomputed"]["single_coin_g_k2"] == "3/8"
    assert by_id["X2_dispersion_leading_coefficients"]["recomputed"]["split_step_r2"] == "3/16"
    assert by_id["X7_no_signaling_invariants"]["recomputed"]["local_before"] == "337/625"


def test_verdict_ledger_and_totals(results):
    ledger = results["verdict_ledger"]
    assert ledger["entry_count"] == 20
    assert ledger["counterexample_count"] == 1
    assert ledger["verdict_counts"] == {
        "counterexample_found": 1,
        "needs_qualification": 19,
    }
    ids = {e["id"] for e in ledger["entries"]}
    assert "L01_sr_continuum_limit_C13_x_pi_central_difference" in ids
    t = results["totals"]
    assert t["schema_checks"] == 220
    assert t["schema_failures"] == 6
    assert t["axiom_overclaim_candidates"] == 0
    assert t["ledger_counterexamples"] == 1
    assert t["ledger_needs_qualification"] == 19
    for key in (
        "single_coin_all_match",
        "split_step_all_match",
        "scaling_claims_match",
        "obstruction_rederivation_ok",
        "frobenius_all_match",
        "rank_formula_all_match",
        "cone_counts_match",
        "light_cone_all_inside",
        "nosignal_values_match",
        "doubling_identities_all_match",
        "symbol_spot_certificates_ok",
    ):
        assert t[key] is True, key
