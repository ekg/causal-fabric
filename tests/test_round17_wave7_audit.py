"""Tests for the Round-17 Wave-7 independent audit lane (R17W7AUD-)."""

from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path

from experiments.round17_wave7_audit import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round17_wave7_audit"


def _load_results():
    return json.loads((LANE_DIR / "results.json").read_text(encoding="utf-8"))


def _load_manifest():
    return json.loads((LANE_DIR / "manifest.json").read_text(encoding="utf-8"))


def test_target_artifacts_audit():
    r = _load_results()
    t = r["target_artifacts"]
    assert set(t) == {"round17_ftilde_axioms", "round17_k4_subrank"}
    ft, k4 = t["round17_ftilde_axioms"], t["round17_k4_subrank"]
    assert ft["claims_committed"] == 12 and ft["manifest_claim_count"] == 12
    assert ft["check_count_committed"] == 9 and ft["manifest_check_count"] == 9
    assert k4["claims_committed"] == 18 and k4["manifest_claim_count"] == 18
    assert k4["check_count_committed"] == 33 and k4["manifest_check_count"] == 33
    for row in (ft, k4):
        assert row["claims_schema_9_columns_ok"]
        assert row["counts_match_tasking"]
        assert row["checks_all_ok"]
        assert row["results_sha256_match"]
        assert row["source_hashes_match"]
        assert row["static_ok"]
        assert row["results_json_clean"]
        assert row["results_json_float_paths"] == []
        assert row["results_json_complex_paths"] == []
        assert row["results_json_fraction_text_paths"] == []
        assert all(s["ok"] for s in row["static_scans"])


def test_k4_recomputations():
    k = _load_results()["k4_recomputation"]
    assert k["k4_support"] == 16
    assert k["k4_profile"] == [4, 4, 16, 4, 4, 4, 4]
    assert k["k4_flat_masks"] == [1, 3, 5, 7, 9, 11, 13]
    assert k["k4_balanced_flat"]
    assert k["k4_tight_map_check"]["certified"]
    cvz = k["cvz_t2_c4_true_vertices"]
    assert cvz["support"] == 16
    assert cvz["profile"] == [4, 4, 16, 4, 4, 4, 4]
    assert cvz["local_bit_swap_party0_equals_k4"]
    assert not cvz["exact_array_equal_k4"]
    assert k["k4_power2_support"] == 256
    assert k["k4_power2_profile_equals_label_map"]
    assert k["label_map_bijective"]
    assert {"N": 2, "ranks": [4, 4, 16, 4, 4, 4, 4]} in k["k_general_rank_table"]
    assert {"N": 4, "ranks": [16, 16, 256, 16, 16, 16, 16]} in k["k_general_rank_table"]
    assert k["stabilizer_lie_dims"] == {
        "K_4": 15, "T_trivial": 9, "T_pauli": 9,
        "OA_plus": 3, "OA_minus": 3,
    }
    for name in ("K_4", "T_trivial", "T_pauli", "OA_plus", "OA_minus"):
        assert k["balanced_table"][name]["balanced_flat_certified"]
        assert k["balanced_table"][name]["singleton_ranks"] == [4, 4, 4, 4]
    assert k["tightness"]["K_4"]["solution_dim"] == 7
    assert k["tightness"]["T_trivial"]["party_projection_constant"] == [True, True, False, False]
    assert k["tightness"]["T_pauli"]["party_projection_constant"] == [True, True, False, False]
    assert k["tightness"]["OA_plus"]["party_projection_constant"] == [True, True, True, True]
    assert k["tightness"]["OA_minus"]["party_projection_constant"] == [True, True, True, True]
    assert k["fourier_tightness"]["T_trivial_Fourier"]["support_size"] == 16
    assert k["fourier_tightness"]["T_pauli_Fourier"]["support_size"] == 64
    for name in ("K_4", "T_trivial", "T_pauli", "OA_plus", "OA_minus"):
        assert k["boxes"][name]["certified"]
    assert k["boxes"]["K4_power2_tensor_square"]["certified"]
    assert k["boxes"]["K4_power2_matrix_unit"]["certified"]
    assert k["boxes"]["T_trivial_power2"]["certified"]
    assert k["boxes"]["T_pauli_power2"]["certified"]
    assert k["boxes"]["K4_power2_tensor_square"]["subsets"] == [
        [0, 1, 3, 12, 15], [0, 3, 6, 12, 15],
        [0, 3, 12, 13, 15], [0, 3, 10, 12, 15],
    ]
    for row in k["k_general_boxes"]:
        assert row["diag"]["certified"]
        if row["N"] >= 4:
            assert row["cycle"]["certified"]
            assert row["disjoint_cycle"]["certified"]
    assert k["slice_delta_checks"]["k4_box"]["delta_certified"]
    assert k["slice_delta_checks"]["k_general4_cycle"]["delta_certified"]
    assert k["slice_delta_checks"]["k_general5_cycle"]["delta_certified"]
    assert k["slice_delta_checks"]["k_general5_cycle"]["checked_tuples"] == 1296
    for g in ("D4", "Q8"):
        w = k["wedderburn"][g]
        assert w["group_axioms"]["ok"] and w["phi_rank"] == 8
        b = w["block_report"]
        assert b["char_block_is_512_unit4"]
        assert b["matrix_block_is_64_K4"]
        assert b["mixed_nonzero"] == 0
        assert b["six_certified"]
        assert b["six_coefficients"] == ["512", "512", "512", "512", "64", "64"]
        assert w["profile"] == [8, 8, 20, 8, 8, 8, 8]
        assert w["support"] == 512
        assert w["balanced_flat"]
        assert not w["flat_mask5"]
    assert k["q_k4_upper_bound_3_profile_argument"]
    assert k["product_pairing_proof_gap"]["basis_vector_nd_not_implied"]
    assert all(row["rho_bound_lt_2"] for row in k["power_bound_proof_arithmetic"])


def test_ftilde_recomputations():
    f = _load_results()["ftilde_recomputation"]
    S, Q, W = f["S_1_5"], f["Q_12_13"], f["W_4"]
    assert S["profile"] == [2, 4, 2, 2, 4, 2, 2]
    assert S["balanced_flat"]
    assert S["flat_masks"] == [1, 7, 11, 13]
    assert S["rho_mask3"] == ["2/5", "2/5", "1/10", "1/10"]
    assert S["entropy_power"] == [9765625, 64, 10]
    assert S["H_gt_17_10"] and S["H_lt_9_5"]
    assert S["c_det"] == "1/625" and S["c_lt_1_256"]
    assert S["choi_sq_rank"] == 2 and S["choi_sq_det"] == -15
    assert S["choi_power_ranks_1_2_3"] == [2, 4, 8]
    assert Q["profile"] == [2, 4, 4, 2, 4, 2, 2]
    assert Q["balanced_flat"]
    assert Q["rho_mask3"] == ["4/13", "4/13", "4/13", "1/13"]
    assert Q["entropy_power"] == [302875106592253, 16777216, 13]
    assert Q["H_gt_9_5"] and Q["H_lt_19_10"]
    assert Q["c_det"] == "64/28561" and Q["c_lt_1_256"]
    assert Q["optimizer_saturates"]
    assert Q["delta1_positive_13pow13_lt_2pow50"]
    assert Q["delta1_lt_1_5_13pow65_gt_2pow237"]
    assert W["profile"] == [2, 2, 2, 2, 2, 2, 2]
    assert not W["balanced_flat"]
    assert W["flat_masks"] == [3, 5, 9]
    assert W["rho_mask1"] == ["3/4", "1/4"]
    assert W["rho_mask3"] == ["1/2", "1/2"]
    assert W["H_mask1_lt_1"] and W["H_mask3_equals_1"]
    fk = f["flat_and_k3"]
    assert fk["a1_profile"] == [1, 4, 4]
    assert fk["a2_profile"] == [4, 1, 4]
    assert fk["direct_sum_profile"] == [5, 5, 8]
    assert fk["M_a1_equals_2"] and fk["M_a2_equals_4"]
    assert fk["M_direct_sum_gt_6"] and fk["M_direct_sum_lt_7"]
    assert fk["unit_direct_sum_equals_unit5"]
    lam = f["laminar"]
    assert lam["k3_masks"] == [1, 3, 5]
    assert lam["k3_party_masks"] == [1, 5, 3]
    assert lam["k4_singleton_masks"] == [1, 7, 11, 13]
    assert lam["k4_non_singleton_masks"] == [3, 5, 9]
    assert lam["laminar_pair_tests"]["3_5"] is False
    assert lam["laminar_pair_tests"]["3_1"] is True
    assert all(f["comparisons_to_target"].values())
    qs = f["qs_local_unitary"]
    assert qs["H2_unit"] and qs["H2_squares_identity"]
    assert all(v["all_7_masks"] for v in qs["cut_gram_similarity"].values())
    assert qs["true_2x2_SWAP_unit"] and qs["true_4x4_SWAP_unit"]
    toy = f["toy_no_go"]
    assert toy["w_supermultiplicative_grid_le5"] and toy["w_le_v_grid"]
    assert toy["F_w_s"] == 2 and toy["F_w_t"] == 1 and toy["F_w_st"] == 4
    assert toy["multiplicativity_fails"]
    assert toy["w_sum_power_n12"] == 11233873
    assert toy["w_sum12_times_2pow12_gt_7pow12"]
    assert toy["w_sum_power_le_4pow_n_n1_to_8"]
    ds = f["determinant_slack"]
    assert ds["256_cS_lt_1"] and ds["256_cQ_lt_1"]
    assert ds["ln2_partial_gt_2_3"]
    assert len(ds["ladders"]["S_1_5"]) == 3 and len(ds["ladders"]["Q_12_13"]) == 3
    ce = f["additivity_counterexample"]
    assert ce["A_direct_sum_B_equals_unit5"]
    assert ce["F_tilde_additive_holds"]
    assert not ce["claimed_R_equation_holds"]
    assert ce["exact_F_scale_witness"] == (
        "2^{R(A+B)}=5 and 2^{R(A)}+2^{R(B)}=2+3=5; "
        "while R(A+B)=log_2 5 != 1+log_2 3=log_2 6")
    assert f["psi_chain_audit"]["unproved_F_tilde_le_Psi"]
    assert f["psi_chain_audit"]["claimed_iff_not_established"]


def test_declared_pairs_crosscheck():
    p = _load_results()["declared_pair_crosscheck"]
    assert p["all_profiles_match"]
    rows = p["pairs"]
    assert rows["Delta_4_vs_M_2"]["rank_product"] == 64
    assert rows["OA_plus_vs_OA_minus"]["rank_product"] == 1048576
    assert rows["T1_m1_vs_T2_m1"]["rank_product"] == 65536
    assert rows["T1_m2_vs_T2_m2"]["rank_product"] == 1099511627776
    assert rows["Twisted_Z2xZ2_pair"]["rank_product"] == 262144
    assert rows["D4_vs_Q8"]["rank_product"] == 5242880
    assert rows["D4_vs_Q8"]["rank_product_equals_20_times_2pow18"]
    for k in ("OA_plus_vs_OA_minus", "T1_m1_vs_T2_m1",
              "T1_m2_vs_T2_m2", "Twisted_Z2xZ2_pair"):
        assert rows[k]["rank_product_equals_2pow_sum"]
    ip = p["independent_recomputed_profiles"]
    assert ip["OA_matches_committed"] and ip["Twisted_matches_committed"]
    assert ip["Delta4_M2_match_committed"]
    assert ip["T1_m1_matches"] and ip["T2_m1_matches"]
    assert ip["T1_m2_matches"] and ip["T2_m2_matches"]


def test_verdict_ledger_and_registers():
    r = _load_results()
    ledger = r["verdict_ledger"]
    assert len(ledger) == 30
    assert len({row["target_id"] for row in ledger}) == 30
    assert sum(1 for row in ledger if row["lane"] == "round17_ftilde_axioms") == 12
    assert sum(1 for row in ledger if row["lane"] == "round17_k4_subrank") == 18
    assert r["verdict_counts"] == {
        "not_established": 3, "partially_refuted": 1,
        "replicated": 16, "replicated_with_qualification": 10,
    }
    found = {row["target_id"]: row["verdict"] for row in ledger}
    assert found["R17FTILDE-03"] == "partially_refuted"
    assert found["R17FTILDE-02"] == "not_established"
    assert found["R17FTILDE-06"] == "not_established"
    assert found["R17K4-07"] == "not_established"
    assert len(r["discrepancy_register"]) == 8
    assert [d["id"] for d in r["discrepancy_register"]] == ["D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8"]
    assert len(r["qualification_register"]) == 14
    assert len(r["open_risk_register"]) == 8
    assert all(q["item"] for q in r["qualification_register"])
    assert all(x["risk"] for x in r["open_risk_register"])


def test_own_claims_schema():
    import csv
    rows = list(csv.DictReader((LANE_DIR / "claims.tsv").open(encoding="utf-8"),
                               delimiter="\t"))
    assert len(rows) == 12
    assert [r["id"] for r in rows] == ["R17W7AUD-%02d" % i for i in range(1, 13)]
    assert all(r["status"] in ("proved", "independently reproduced", "refuted",
                               "conjectural", "open") for r in rows)
    assert all(r["owner"] == "round17-wave7-audit" and r["round"] == "17" for r in rows)


def test_no_substitution_manifest_and_determinism():
    r = _load_results()
    m = _load_manifest()
    ns = r["no_substitution_audit"]
    assert ns["all_owned_static_ok"]
    assert ns["no_sibling_imports_in_lane"]
    assert ns["no_floats_or_complex_literals_in_lane"]
    assert ns["no_forbidden_imports_in_lane"]
    assert all(s["ok"] for s in ns["owned_static_scans"])
    assert r["determinism_self_check"]
    assert m["results_sha256"] == run_all.sha256_file(LANE_DIR / "results.json")
    assert m["owned_source_sha256"] == {
        rel: run_all.sha256_file(ROOT / rel)
        for rel in run_all.OWNED_SOURCES if (ROOT / rel).exists()
    }
    # committed results must equal a fresh independent build (minus the write-time flag)
    fresh = run_all.build_results()
    loaded = dict(r)
    loaded.pop("determinism_self_check", None)
    assert run_all.canonical_json(fresh) == run_all.canonical_json(loaded)
