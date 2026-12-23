"""Tests for the Round-17 Wave-8 independent audit lane (R17W8AUD-)."""

from __future__ import annotations

import csv
import json
from fractions import Fraction
from pathlib import Path

from experiments.round17_wave8_audit import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round17_wave8_audit"


def _load_results():
    return json.loads((LANE_DIR / "results.json").read_text(encoding="utf-8"))


def _load_manifest():
    return json.loads((LANE_DIR / "manifest.json").read_text(encoding="utf-8"))


def test_target_artifacts_audit():
    r = _load_results()
    t = r["target_artifacts"]
    assert set(t) == {"round17_ftilde_status", "round17_oa_subrank"}
    ft = t["round17_ftilde_status"]
    oa = t["round17_oa_subrank"]
    assert ft["claims_committed"] == 12 and ft["manifest_claim_count"] == 12
    assert ft["check_count_committed"] == 8 and ft["manifest_check_count"] == 8
    assert oa["claims_committed"] == 14 and oa["manifest_claim_count"] == 14
    assert oa["check_count_committed"] == 13 and oa["manifest_check_count"] == 13
    for row in (ft, oa):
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


def test_ftilde_recomputations():
    f = _load_results()["ftilde_recomputation"]
    units = {u["r"]: u for u in f["unit_tensor_checks"]}
    for r in (2, 3, 5):
        assert units[r]["profile"] == [r] * 7
        assert units[r]["all_cuts_flat"]
    assert f["direct_sum_lt2_plus_lt3_equals_lt5"]
    assert f["product_lt2_lt3_profile"] == [6] * 7
    assert f["product_lt2_lt3_flat"]

    S = f["S_1_5"]
    assert S["support_size"] == 4 and S["norm2"] == 10
    assert S["profile"] == [2, 4, 2, 2, 4, 2, 2]
    assert not S["all_cuts_flat"]
    assert S["flat_masks"] == [1, 7, 11, 13]
    assert S["rho_mask3"] == ["2/5", "2/5", "1/10", "1/10"]
    assert S["all_spectra_certified"]
    assert S["two_power_H"] == ["9765625", "64"]
    assert S["two_power_H_identity_5_10_over_64"]
    assert S["H_gt_17_10"] and S["H_lt_9_5"]
    assert S["choi_matrix_rank"] == 2
    assert S["choi_entrywise_square_det"] == -15
    assert S["choi_entrywise_square_rank"] == 2
    assert S["choi_entrywise_power_ranks_1_2_3"] == [2, 2, 2]
    assert S["c1"] == "1/625" and S["c1_lt_1_over_256"]

    Q = f["Q_12_13"]
    assert Q["support_size"] == 6 and Q["norm2"] == 52
    assert Q["amplitudes"] == [1, 3, 4]
    assert Q["profile"] == [2, 4, 4, 2, 4, 2, 2]
    assert not Q["all_cuts_flat"]
    assert Q["rho_mask3"] == ["4/13", "4/13", "4/13", "1/13"]
    assert Q["all_spectra_certified"]
    assert Q["two_power_H_identity_13_13_over_2_24"]
    assert Q["H_gt_9_5_13pow65_gt_2pow237"]
    assert Q["H_lt_19_10_13pow130_lt_2pow487"]
    assert Q["c_Q"] == "64/28561"
    assert Q["c_Q_equals_64_over_13_4"] and Q["c_Q_lt_1_over_256"]
    assert Q["optimizer_product_saturates"]
    assert Q["Delta1_positive_13pow13_lt_2pow50"]
    assert Q["Delta1_lt_1_5_13pow65_gt_2pow237"]

    fil = f["filtered_entropy"]
    assert fil["before"] == [1, 4, 4, 1] and fil["after"] == [1, 8, 8, 4]
    assert fil["filter_invertible"]
    assert fil["two_power_H_after_equals_21_21_over_2_56"]
    assert fil["H_after_gt_H_before"]
    assert fil["H_after_gt_17_10_via_21pow30_gt_2pow131"]
    assert fil["H_after_lt_9_5_via_21pow15_lt_2pow67"]
    assert fil["S4_upper_bound_lt_2_via_cS_lt_1_over_256"]

    ladders = f["deficit_ladders"]
    assert ladders["S_1_5"]["all_positive_lt1"]
    assert ladders["Q_12_13"]["all_positive_lt1"]
    assert ladders["S_1_5"]["rows"][0]["eps_n"] == "256/625"
    assert ladders["Q_12_13"]["rows"][0]["eps_n"] == "16384/28561"
    assert len(ladders["S_1_5"]["rows"]) == 2 and len(ladders["Q_12_13"]["rows"]) == 2

    toy = f["toy_no_go"]
    assert toy["w_s"] == 2 and toy["w_t"] == 1 and toy["w_st"] == 4
    assert toy["w_supermultiplicative_grid_le_3"] and toy["w_le_v_grid"]
    assert toy["w_sum_pow3"] == 45 and toy["w_sum_pow3_gt_27"]
    assert toy["w_sum_pow_n_le_4_pow_n_n_le_8"]
    assert toy["one_generator_w1"] == [2, 8, 16]

    cri = f["criteria"]["additivity_counterexample"]
    assert cri["direct_sum_equals_unit5"]
    assert cri["F_additive_holds"] and not cri["claimed_R_equation_holds"]

    fp = f["declared_flat_pair_independent"]
    assert fp["Delta_4_M_2"]["Delta4_profile"] == [4, 4, 4]
    assert fp["OA_plus_minus"]["OA_plus_profile"] == [4, 16, 16, 4, 16, 4, 4]
    assert fp["T1_m1_T2_m1"]["T1_profile"] == [8, 8, 8, 2, 4, 4, 4]
    assert fp["twisted_pair"]["trivial_profile"] == [4, 4, 16, 4, 16, 4, 4]
    assert Fraction(fp["OA_plus_minus"]["uniform_exponent"]) == Fraction(20, 7)
    assert Fraction(fp["T1_m2_T2_m2"]["uniform_exponent"]) == Fraction(8, 3)
    d4 = f["D4_Q8_restated"]
    assert d4["product"] == 5242880 and d4["product_equals_20_times_2_18"]
    assert d4["uniform_bound_strict"]

    # D1 post-remediation target records now match independent profiles
    rec = {row["name"]: row for row in f["target_flat_pairs_recorded"]}
    assert rec["OA_+/OA_-"]["recorded_rank_profile"] == [4, 16, 16, 4, 16, 4, 4]
    assert rec["OA_+/OA_-"]["recorded_product"] == 2 ** 20
    assert rec["Delta_4/M_2"]["recorded_rank_profile"] == [4, 4, 4]
    assert rec["T1_m1/T2_m1"]["recorded_rank_profile"] == [8, 8, 8, 2, 4, 4, 4]
    assert rec["twisted Z2xZ2"]["recorded_rank_profile"] == [4, 4, 16, 4, 16, 4, 4]


def test_oa_recomputations():
    o = _load_results()["oa_recomputation"]
    prof = o["profiles"]
    assert prof["OA_plus"]["profile"] == [4, 16, 16, 4, 16, 4, 4]
    assert prof["OA_minus"]["profile"] == [4, 16, 16, 4, 16, 4, 4]
    assert prof["T_trivial"]["profile"] == [4, 4, 16, 4, 16, 4, 4]
    assert prof["T_pauli"]["profile"] == [4, 4, 16, 4, 16, 4, 4]
    for name in ("OA_plus", "OA_minus", "T_trivial", "T_pauli"):
        assert prof[name]["support"] == 16
        assert prof[name]["all_cuts_flat"]
        assert prof[name]["flat_masks"] == [1, 3, 5, 7, 9, 11, 13]
        assert prof[name]["balanced"]["balanced_scalar_singleton_grams"]
        assert prof[name]["balanced"]["norm_sq"] == "16"
        assert prof[name]["balanced"]["gram_scalars"] == ["4", "4", "4", "4"]

    assert o["tensor_squares"] == {
        "OA_plus": 256, "OA_minus": 256, "T_trivial": 256, "T_pauli": 256,
    }
    assert o["identities"]["g1_square_equals_t_trivial"]
    assert o["identities"]["t_trivial_square_equals_t_g2"]
    ce = o["cluster_equivalence"]
    assert ce["H2_squared_is_2I"]
    assert ce["H_tensor2_path4_equals_4_TG1"]
    assert ce["TG1_profile"] == [2, 2, 4, 2, 4, 2, 2]

    boxes = o["box_certificates"]
    assert boxes["OA_plus_single"]["r"] == 3 and boxes["OA_plus_single"]["certified"]
    assert boxes["OA_minus_single"]["r"] == 3 and boxes["OA_minus_single"]["certified"]
    assert boxes["T_trivial_single"]["r"] == 2 and boxes["T_trivial_single"]["certified"]
    assert boxes["T_pauli_single"]["r"] == 2 and boxes["T_pauli_single"]["certified"]
    assert boxes["T_trivial_square"]["r"] == 6 and boxes["T_trivial_square"]["certified"]
    assert boxes["T_pauli_square"]["r"] == 6 and boxes["T_pauli_square"]["certified"]
    assert boxes["T_pauli_square"]["coefficients"] == [-1, 1]
    assert boxes["OA_plus_square"]["r"] == 9 and boxes["OA_plus_square"]["certified"]
    assert boxes["OA_minus_square"]["r"] == 9 and boxes["OA_minus_square"]["certified"]

    nr4 = o["no_r4_single_OA"]
    assert nr4["OA_plus_mask3_rank"] == 16 and nr4["unit4_mask3_rank"] == 4
    assert nr4["profiles_differ"]
    assert nr4["bracket_144_25_lt_6"] and nr4["bracket_6_lt_25_4"]
    assert nr4["sqrt6_gt_sqrt5"]

    ss = o["small_box_searches"]
    assert ss["twisted_N2_r2"]["solutions"] == 0
    assert ss["twisted_N4_r2"]["solutions"] == 8 and ss["twisted_N4_r3"]["solutions"] == 0
    assert ss["twisted_N8_r2"]["solutions"] == 48 and ss["twisted_N8_r3"]["solutions"] == 0
    assert all(v["exhaustive"] for v in ss.values())
    assert o["small_search_maxima_by_m"] == {"m1": 1, "m2": 2, "m3": 2}
    s16 = o["session_N16_box_searches"]
    assert s16["twisted_N16_r6"] == {"solutions": 10752, "nodes": 247537, "exhaustive": True}
    assert s16["twisted_N16_r7"] == {"solutions": 0, "nodes": 247537, "exhaustive": True}
    assert s16["oa_N16_r9"] == {"solutions": 3072, "nodes": 106695, "exhaustive": True}
    assert s16["oa_N16_r10"] == {"solutions": 0, "nodes": 819722, "exhaustive": True}

    fo = o["fourier"]
    assert fo["H4_squared_is_4I"]
    tr = fo["transforms"]
    assert tr["OA_plus"]["support"] == 16 and tr["OA_plus"]["equals_16_permuted"]
    assert tr["OA_minus"]["support"] == 256
    assert tr["OA_minus"]["coefficient_counts"] == {"-2": 240, "14": 16}
    assert tr["T_trivial"]["support"] == 16 and tr["T_trivial"]["equals_16_permuted"]
    assert tr["T_pauli"]["support"] == 64
    assert tr["T_pauli"]["coefficient_counts"] == {"-8": 16, "8": 48}

    hg = o["hypergraph_profile_classification"]
    assert hg["num_profiles"] == 46
    assert not hg["OA_plus_profile_present"]
    assert not hg["twisted_profile_present"]
    assert hg["C4_profile"] == [4, 4, 16, 4, 4, 4, 4]
    assert hg["C4_profile_multiplicity"] == 1

    pv = o["party_variable_ranks"]
    assert pv["oa_n1"]["pair_stacked_ranks"] == {
        "AB": 4, "AC": 4, "AD": 4, "BC": 4, "BD": 4, "CD": 4,
    }
    assert pv["oa_n2"]["pair_stacked_ranks"] == {
        "AB": 8, "AC": 8, "AD": 8, "BC": 8, "BD": 8, "CD": 8,
    }
    assert pv["twisted_n1"]["pair_stacked_ranks"]["CD"] == 2
    assert pv["twisted_n2"]["pair_stacked_ranks"]["CD"] == 4
    assert pv["twisted_n2"]["only_CD_dependent"]
    assert o["dual_weight_distributions"]["oa"]["weight2_vectors"] == 0
    assert o["dual_weight_distributions"]["twisted"]["weight2_vectors"] == 2
    assert o["weight3_relation_witness"]["holds"]

    tt = o["tightness_standard_basis"]
    for name in ("OA_plus", "OA_minus"):
        assert tt[name]["rank"] == 13 and tt[name]["dim"] == 3
        assert tt[name]["party_projection_constant_on_solution_space"] == [True] * 4
    for name in ("T_trivial", "T_pauli"):
        assert tt[name]["rank"] == 10 and tt[name]["dim"] == 6
        assert tt[name]["party_projection_constant_on_solution_space"] == [
            True, True, False, False,
        ]

    gf = o["graph_family"]
    for m in (1, 2, 3):
        row = gf["m%d" % m]
        assert row["T1_equals_graph_tensor_Gm"]
        assert row["T2_profile_equals_T1_profile"]
        assert row["maxcut"] == m + 2 and row["mincut"] == 1
    assert gf["m1"]["exact_profile"] == [8, 8, 8, 2, 4, 4, 4]
    assert gf["m1"]["profile_equals_formula"]


def test_verdict_ledger_and_registers():
    r = _load_results()
    ledger = r["verdict_ledger"]
    assert len(ledger) == 26
    assert len({row["target_id"] for row in ledger}) == 26
    assert sum(1 for row in ledger if row["lane"] == "round17_ftilde_status") == 12
    assert sum(1 for row in ledger if row["lane"] == "round17_oa_subrank") == 14
    assert r["verdict_counts"] == {
        "partially_refuted": 1,
        "replicated": 18,
        "replicated_with_qualification": 7,
    }
    found = {row["target_id"]: row["verdict"] for row in ledger}
    assert found["R17FSTAT-10"] == "partially_refuted"
    for tid in ("R17FSTAT-03", "R17FSTAT-05", "R17FSTAT-08", "R17FSTAT-11",
                "R17OASUB-08", "R17OASUB-11", "R17OASUB-12"):
        assert found[tid] == "replicated_with_qualification"
    assert len(r["discrepancy_register"]) == 7
    assert [d["id"] for d in r["discrepancy_register"]] == [
        "D1", "D2", "D3", "D4", "D5", "D6", "D7",
    ]
    assert len(r["qualification_register"]) == 12
    assert len(r["open_risk_register"]) == 8
    assert all(q["item"] for q in r["qualification_register"])
    assert all(x["risk"] for x in r["open_risk_register"])


def test_own_claims_schema():
    rows = list(csv.DictReader((LANE_DIR / "claims.tsv").open(encoding="utf-8"),
                               delimiter="\t"))
    assert len(rows) == 12
    assert [row["id"] for row in rows] == ["R17W8AUD-%02d" % i for i in range(1, 13)]
    assert all(row["status"] in ("proved", "independently reproduced", "refuted",
                                 "conjectural", "open") for row in rows)
    assert all(row["owner"] == "round17-wave8-audit" and row["round"] == "17"
               for row in rows)
    m = _load_manifest()
    assert m["claim_count"] == 12 and m["check_count"] == 12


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
    fresh = run_all.build_results()
    loaded = dict(r)
    loaded.pop("determinism_self_check", None)
    assert run_all.canonical_json(fresh) == run_all.canonical_json(loaded)
