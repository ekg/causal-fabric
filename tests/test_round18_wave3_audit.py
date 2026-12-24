"""Tests for the Round-18 Wave-3 independent adversarial audit lane."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round18_wave3_audit import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_wave3_audit"
RESULTS = json.loads((LANE / "data" / "results.json").read_text())
MANIFEST = json.loads((LANE / "manifest.json").read_text())

TARGET_LANES = [
    "round18_operator_matroids",
    "round18_coherent_trivial_n2",
    "round18_moment_spectral",
    "round18_heterodox3",
    "round18_geometry_monotones",
    "round18_coherent_algebra",
    "round18_q2_audit",
]


def _has_float(obj) -> bool:
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round18_wave3_audit"
    assert RESULTS["owner"] == "round18-wave3-audit"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18W3AUD-"
    assert RESULTS["command"] == "python3 -m experiments.round18_wave3_audit.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round18_wave3_audit.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert "tests/test_round18_wave3_audit.py" in MANIFEST["source_sha256"]
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round18_wave3_audit.py"
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"] == 17
    assert MANIFEST["claim_count"] == 17
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 17
    seen = set()
    for i, r in enumerate(rows[1:], 1):
        assert len(r) == 9, r[0]
        assert r[0] == "R18W3AUD-%02d" % i
        assert r[0] not in seen
        seen.add(r[0])
        assert r[7] == "round18-wave3-audit"
        assert r[8] == "18"
        assert r[2] in {"proved", "independently reproduced", "qualified",
                        "conjectural", "refuted", "open"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_banned_tokens():
    assert not _has_float(RESULTS)
    banned = ["num" + "py", "sci" + "py", "import " + "random",
              "import " + "time", "date" + "time", "math." + "log",
              "math." + "sqrt", "fl" + "oat("]
    for rel in ["experiments/round18_wave3_audit/core.py",
                "experiments/round18_wave3_audit/sections.py",
                "experiments/round18_wave3_audit/run_all.py"]:
        text = (ROOT / rel).read_text()
        for tok in banned:
            assert tok not in text, (rel, tok)
    for rel in ["experiments/round18_wave3_audit/core.py",
                "experiments/round18_wave3_audit/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "from " + "experiments" not in text
        assert "import " + "experiments" not in text
        assert "import " + "round18_" not in text
    assert "Fraction(" not in json.dumps(RESULTS)


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 17
    assert all(x["ok"] for x in checks), [x["name"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True
    assert RESULTS["summary"]["checks_failed"] == 0
    assert RESULTS["summary"]["checks_passed"] == 17


def test_static_target_hashes_and_manifest_integrity():
    hashes = RESULTS["audit_reports"]["audited_target_integrity"]["audited_target_sha256"]
    assert len(hashes) == len(TARGET_LANES) * 5
    for lane in TARGET_LANES:
        for rel in ["claims.tsv", "notes.md", "data/results.json", "core.py",
                    "manifest.json"]:
            key = "experiments/%s/%s" % (lane, rel)
            p = ROOT / key
            assert p.exists(), key
            assert hashes[key] == hashlib.sha256(p.read_bytes()).hexdigest(), key
    checks = RESULTS["audit_reports"]["audited_target_integrity"][
        "manifest_results_hash_checks"]
    assert all(v["results_sha256_matches"] for v in checks.values())


def test_operator_matroids_recomputations():
    rep = RESULTS["audit_reports"]
    ax = rep["operator_invariant_axioms"]
    assert ax["maxrank_W_row"] == 1 and ax["maxrank_W_col"] == 1
    assert ax["maxrank_W_product"] == 2
    assert ax["product_element_rank"] == 2
    assert ax["product_2x2_block_det"] == "-2"
    assert ax["product_full_4x4_det"] == "0"
    assert ax["minrank_Td"] == 1 and ax["minrank_Tx"] == 2
    assert ax["additivity_direct_sum_maxrank"] == 2
    mp = rep["operator_matched_pair_and_catalogue"]
    assert mp["all_cuts_flat"] and all(mp["reduced_charpoly_equal_by_mask"].values())
    assert not all(mp["gram_matrices_equal_by_mask"].values())
    assert mp["T_sk_maxrank"] == 2 and mp["S_prime_maxrank"] == 3
    assert mp["ncrank_T_sk"] == 3 and mp["ncrank_S_prime"] == 3
    assert mp["skew_d2_blowup_rank"] == 6
    assert mp["non_oa_rows_match_target"] is True
    assert len(mp["oa_rows_discrepancy"]) == 2
    for m in mp["oa_rows_discrepancy"]:
        assert m["independent"] == {"dim_W": 16, "maxrank": 4, "ncrank": 4}
        assert m["target"]["dim_W"] == 4
    ng = rep["operator_no_gos"]
    assert ng["gf3_rank_distributions"]["W_sk"] == {"0": 1, "2": 26}
    assert ng["gf3_rank_distributions"]["W_Ssk_basis"] == {"0": 1, "1": 8}
    assert ng["sheaf_kernel_incidence"]["values"]["Tx"]["intersection_dim"] == 2
    assert ng["sheaf_kernel_incidence"]["values"]["Td"]["intersection_dim"] == 0
    assert ng["trace_orthogonal_duality"]["W_T_perp_maxrank"] == 1
    assert ng["trace_orthogonal_duality"]["W_S_perp_maxrank"] == 2


def test_coherent_square_recomputations():
    rep = RESULTS["audit_reports"]
    bx = rep["coherent_boxes_structure"]
    for k in ("trivial_n1", "pauli_n1", "trivial_n2", "pauli_n2"):
        assert bx["boxes"][k]["contraction_is_unit_tensor"] is True
        assert bx["boxes"][k]["distinct_projections_per_leg"] is True
    assert bx["boxes"]["trivial_n2"]["inside_term_count"] == 6
    assert bx["boxes"]["pauli_n2"]["inside_term_count"] == 6
    assert all(bx["contraction_identity_ok"].values())
    assert bx["pauli_algebra"]["n1_trace_gram"] == [
        [2, 0, 0, 0], [0, 2, 0, 0], [0, 0, 2, 0], [0, 0, 0, -2]]
    assert bx["pauli_algebra"]["n1_normal_form_holds"] is True
    assert bx["pauli_algebra"]["n2_rank_spectrum_under_Z_tensor_I4"] == [0, 4, 8, 12, 16]
    bt = rep["coherent_bounds_and_tables"]
    assert bt["targets_n1_to_n8"] == [4, 13, 46, 163, 582, 2076, 7415, 26483]
    assert bt["character_ansatz_table"]["16"]["max_r_bound"] == 8
    assert bt["preimage_rank_table"]["15"] == 0
    assert bt["preimage_rank_table"]["13"] == 1
    assert bt["n2_pauli_kzm_upper"] == 12
    assert bt["n2_pauli_coherent_algebra_upper"] == 9
    assert bt["n2_target13_pauli_obstructed"] is True
    assert bt["n2_target13_trivial_open"] is True


def test_moment_spectral_recomputations():
    rep = RESULTS["audit_reports"]
    mg = rep["moment_gauge_and_collapse"]
    assert mg["D2_profile"][0]["normalized_spectrum"] == ["2/3", "1/3"]
    assert mg["D2_filter_notation_check"]["notation_is_inconsistent"] is True
    assert mg["profile_noninjectivity"]["bells_ranks"] == [2, 1, 4, 2, 4, 2, 2]
    assert mg["profile_noninjectivity"]["ghz4_ranks"] == [2, 2, 2, 2, 2, 2, 2]
    assert mg["restriction_witness"]["S_state_ranks"] == [1, 2, 2]
    assert mg["n2_completeness"]["flat_point_spectrum"] == ["1/2", "1/2", "0"]
    ms = rep["moment_strictness_and_conditional"]
    assert ms["D2_CVZ_uniform_bits"] == "1"
    assert ms["W3_CVZ_uniform_bits"] == "-2/3 + log2(3)"
    assert ms["region_strictness"]["grid_size"] == 49
    assert ms["region_strictness"]["P1_P2_separated"] is True
    assert ms["region_strictness"]["P2_P3_separated"] is True
    assert ms["p4_certificate"]["normalization_ok"] is True
    assert ms["p4_certificate"]["party_diagonals"]["0"] == ["1/2", "1/2", "0", "0"]
    mc = rep["moment_cocycles_pt_y3u3"]
    assert mc["cocycle_family"]["cocycle_count"] == 16
    assert mc["cocycle_family"]["gauge_orbit_sizes"] == [8, 8]
    assert mc["cocycle_family"]["centre_dim_counts"] == {"1": 8, "4": 8}
    assert mc["gl_equivalences"]["Fourier_maps_A_trivial_to_16_Delta4"] is True
    assert mc["gl_equivalences"]["Wedderburn_maps_A_pauli_to_4_M2"] is True
    assert mc["partial_transpose_ranks"]["T_trivial"] == 4
    assert mc["partial_transpose_ranks"]["T_pauli"] == 16
    assert mc["partial_transpose_ranks"]["T_trivial_filtered_party2_diag_1_2_1_1"] == 16
    assert mc["Y3_U3"]["rank_Y3"] == 3 and mc["Y3_U3"]["rank_U3_lower_bound"] == 4


def test_heterodox3_recomputations():
    rep = RESULTS["audit_reports"]
    gf = rep["heterodox_gf4_oa_correction"]
    assert gf["bug_1_times_1"] == 3 and gf["bug_2_times_2"] == 2
    assert gf["bug_mul_i_2_equals_i_all"] is True
    assert gf["bug_field_axioms"]["is_field"] is False
    assert gf["correct_field_axioms"]["is_field"] is True
    assert gf["bug_OA_plus_equals_T_trivial"] is True
    assert gf["true_profiles"]["OA_plus_i_plus_omega_j"] == [4, 16, 16, 4, 16, 4, 4]
    assert gf["true_profiles"]["OA_minus_omega_i_plus_j"] == [4, 16, 16, 4, 16, 4, 4]
    assert gf["true_pt_ranks"] == {"OA_plus": 16, "OA_minus": 16}
    assert gf["true_slice_algebra"]["OA_plus"]["dim_A"] == 16
    assert gf["true_slice_algebra"]["OA_minus"]["generation_degree"] == 1
    assert gf["geometry_post_audit_corrected_matches"] is True
    assert all(gf["geometry_stale_text_markers"].values())
    assert gf["operator_matroids_has_buggy_gf4_formula"] is True
    q2 = rep["heterodox_q2_quadratic_routes"]
    assert q2["pauli_n1_box_terms"] == [[0, 0, 0, 0], [1, 2, 3, 3]]
    assert q2["m2_unit2_box_inside_terms"] == [[[0, 0, 0], "1"], [[1, 3, 2], "1"]]
    assert q2["M2_slice_block_identity_all_81"] is True
    assert q2["M2_rank_formula_all_81"] is True
    assert all(m["valid"] for m in q2["matching_witnesses"])
    assert q2["q_values_M2_M3_M4"] == {"M_2": 2, "M_3": 6, "M_4": 9}
    assert q2["pauli_target_obstructions"]["6"]["margin"] == 3
    assert q2["theorem1_forward_lemma_counterexample_ok"] is True
    ca = rep["heterodox_ca_layout"]
    assert len(ca["checked_n"]) == 38
    assert ca["inverse_row_failures"] == [] and ca["layout_row_failures"] == []
    assert ca["n5_conjugacy"]["decimate_P5_by_2_equals_Q5"] is True
    assert ca["n5_conjugacy"]["layout_min_radii"] == [1, 1]
    assert ca["n11_ordering_flip"] == {"decimated_rho_P": 4, "decimated_rho_Q": 3,
                                      "Q_below_P": True}
    assert ca["two_power_shared_gaps"] == [1, 0, 1, 0]
    assert ca["two_power_separate_gaps"] == [1, 4, 9, 20]


def test_verdict_ledgers_and_reconciliation():
    rep = RESULTS["audit_reports"]
    hv = rep["heterodox_verdict_ledger_audit"]
    assert hv["entry_count"] == 33 and hv["ids_V01_to_V33"] is True
    assert hv["computed_counts"] == hv["recorded_counts"]
    assert hv["refuted_target_claims"] == ["R18GEOM-02", "R18GEOM-03", "R18GEOM-10"]
    ledger = RESULTS["verdict_ledger"]
    counts = RESULTS["verdict_counts"]
    assert len(ledger) == 65 == sum(counts.values())
    assert counts == {"confirmed": 34, "qualified": 22, "refuted": 5, "open": 4}
    assert all(e["verdict"] in {"confirmed", "qualified", "refuted", "open"}
               for e in ledger)
    assert len(RESULTS["discrepancy_register"]) == 9
    assert len(RESULTS["residual_risks"]) >= 5
    assert len(RESULTS["open_ledger"]) >= 5
    cr = rep["cross_lane_reconciliation"]
    assert cr["geometry_monotones_corrected"] is True
    assert cr["geometry_isospectral_group"] == ["T_alt", "T_pauli", "T_trivial"]
    assert cr["bound_supersession"]["coherent_algebra_pauli_n2_upper"] == 9
    assert cr["bound_supersession"]["coherent_algebra_trivial_n2_upper"] == 15
    assert cr["q2_audit_route_count"] >= 3


def test_core_direct_recomputations():
    # independent spot checks that do not rely on stored results
    assert core.gf4_correct(2, 2) == 3 and core.gf4_correct(1, 1) == 1
    assert core.gf4_buggy(1, 1) == 3 and core.gf4_buggy(2, 2) == 2
    assert core.gf2_cyclic_inv(core.p150_mask(5), 5) == 13
    assert core.gf2_cyclic_mul(core.p150_mask(7), core.gf2_cyclic_inv(core.p150_mask(7), 7), 7) == 1
    dims, T, slices = core.tensor_skew_space()
    assert core.rank(slices[0], 3) == 2
    Msk = core.zeros(3, 3)
    for A in slices:
        for i in range(3):
            for j in range(3):
                Msk[i][j] += A[i][j]
    assert core.rank(Msk, 3) == 2
    assert core.profile_ranks(core.tensor_T_trivial(), (4, 4, 4, 4), [1, 3, 5, 7, 9, 11, 13]) == [4, 4, 16, 4, 16, 4, 4]
