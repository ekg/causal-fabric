"""Tests for Round-17 Wave-5 lane `exotic_regularized`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round17_exotic_regularized import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round17_exotic_regularized"
RESULTS = json.loads((LANE / "data" / "results.json").read_text())
MANIFEST = json.loads((LANE / "manifest.json").read_text())


def _has_float(obj) -> bool:
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round17_exotic_regularized"
    assert RESULTS["owner"] == "round17-exotic-regularized"
    assert RESULTS["round"] == 17
    assert RESULTS["prefix"] == "R17EXOT-"
    assert RESULTS["command"] == "python3 -m experiments.round17_exotic_regularized.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round17_exotic_regularized.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round17_exotic_regularized.py"
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"] == 12
    assert MANIFEST["claim_count"] == 12
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text(encoding="utf-8").splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 12
    seen = set()
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0] == f"{int(r[0]):02d}"
        assert r[7] == "round17-exotic-regularized"
        assert r[8] == "17"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    for rel in ["experiments/round17_exotic_regularized/core.py",
                "experiments/round17_exotic_regularized/sections.py",
                "experiments/round17_exotic_regularized/run_all.py"]:
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert "numpy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
    for rel in ["experiments/round17_exotic_regularized/core.py",
                "experiments/round17_exotic_regularized/sections.py"]:
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert "experiments.round17_" not in text
        assert "from experiments" not in text
    assert "Fraction(" not in json.dumps(RESULTS)


def test_checks_and_summary():
    assert RESULTS["summary"]["check_count"] == 12
    assert RESULTS["summary"]["check_failures"] == 0
    assert RESULTS["summary"]["failed_checks"] == []
    assert RESULTS["summary"]["ok"] is True
    assert len(RESULTS["checks"]) == 12
    names = [c["name"] for c in RESULTS["checks"]]
    assert names == [
        "sources_and_status",
        "tensor_catalogue",
        "flat_evaluation_theorem",
        "regularized_lower_quantum",
        "regularized_upper_and_weight_class",
        "submultiplicative_regularizations",
        "pointwise_combinations",
        "rank_pair_rigidity",
        "support_size_functional",
        "entropy_filtration_candidates",
        "pair_evaluations",
        "sources_status_and_open_ledger",
    ]
    for c in RESULTS["checks"]:
        assert c["ok"] is True, c["name"]


def test_catalogue_profiles_and_identities():
    cat = RESULTS["checks"][1]["data"]
    T = cat["tensors"]
    assert T["tx"]["cut_profile"] == [1, 2, 2]
    assert T["ty"]["cut_profile"] == [2, 2, 1]
    assert T["tz"]["cut_profile"] == [2, 1, 2]
    assert T["tx"]["party_ranks"] == [1, 2, 2]
    assert T["tz"]["party_ranks"] == [2, 2, 1]
    assert T["p322"]["party_ranks"] == [3, 2, 2]
    assert T["p223"]["party_ranks"] == [2, 2, 3]
    assert T["p233flat"]["party_ranks"] == [2, 3, 3]
    assert T["p233flat"]["all_cuts_flat"] is True
    assert T["p332flat"]["party_ranks"] == [3, 3, 2]
    assert T["p332flat"]["all_cuts_flat"] is True
    assert T["W"]["all_cuts_flat"] is False
    assert T["M2"]["cut_profile"] == [4, 4, 4]
    assert T["M2"]["all_cuts_flat"] and T["M2"]["balanced"]
    assert T["D4"]["cut_profile"] == [8, 8, 20, 8, 8, 8, 8]
    assert T["Q8"]["cut_profile"] == [8, 8, 20, 8, 8, 8, 8]
    assert T["D4"]["support_size"] == 512
    assert T["D4"]["balanced"] and T["Q8"]["balanced"]
    assert T["tx_kron_tz"]["party_ranks"] == [2, 4, 2]
    assert T["S15"]["balanced"] and not T["S15"]["all_cuts_flat"]
    ident = cat["identities"]
    assert ident["M2_equals_rectangular_product"] is True
    assert ident["strassen_seven_terms_ok"] is True
    assert ident["strassen_seven_term_count"] == 7
    assert ident["tx_one_slice_ok"] and ident["tz_one_slice_ok"]
    assert ident["tx_kron_tz_two_slices_ok"] is True
    grp = cat["group_tensors"]
    assert grp["D4_table_group"] and grp["Q8_table_group"]
    assert grp["profiles_equal"] and grp["flat_vectors_equal"]
    assert grp["mask5_nonflat_both"] is True
    # committed Wave-4 profiles attach to declared pairs
    cp = cat["committed_pairs"]
    assert cp["Delta_4_vs_M_2"]["ranks"] == [4, 4, 4]
    assert cp["OA_plus_vs_OA_minus"]["ranks"] == [4, 16, 16, 4, 16, 4, 4]
    assert cp["Twisted_Z2xZ2_pair"]["ranks"] == [4, 4, 16, 4, 16, 4, 4]
    assert cp["T1_m2_vs_T2_m2"]["party_ranks"] == [16, 4, 4, 2, 2]
    assert all(v["fast_party_rank_matches_dim"] for v in cp.values())
    assert all(v["all_masks_flat"] for v in cp.values())


def test_flat_evaluation_and_pair_table():
    d = RESULTS["checks"][2]["data"]
    assert d["flat_saturation_ok"] is True
    assert d["uniform_exponent_matches_wave4"] is True
    rows = d["declared_pair_evaluations"]
    assert rows["Delta_4_vs_M_2"]["uniform_log2_exponent"] == "2"
    assert rows["OA_plus_vs_OA_minus"]["uniform_log2_exponent"] == "20/7"
    assert rows["T1_m1_vs_T2_m1"]["uniform_log2_exponent"] == "16/7"
    assert rows["T1_m2_vs_T2_m2"]["uniform_log2_exponent"] == "8/3"
    assert rows["Twisted_Z2xZ2_pair"]["uniform_log2_exponent"] == "18/7"
    assert rows["D4_vs_Q8"]["rank_product"] == 8 ** 6 * 20
    assert rows["D4_vs_Q8"]["profile_equal_within_pair"] is True
    assert rows["D4_vs_Q8"]["all_cuts_flat"] is False
    assert rows["OA_plus_vs_OA_minus"]["min_party_rank_asymptotic_slice_rank_flat"] == 4
    assert rows["T1_m2_vs_T2_m2"]["min_party_rank_asymptotic_slice_rank_flat"] == 2


def test_regularized_lower_certificates():
    d = RESULTS["checks"][3]["data"]
    s15 = d["S15"]
    assert s15["rho_AB_spectrum"] == ["2/5", "2/5", "1/10", "1/10"]
    assert s15["H_AB_exact_bracket_ok"] is True
    assert s15["two_to_H_AB_lt_4_exact"] is True
    assert s15["singleton_spectra_uniform"] is True
    assert s15["rank_factorisation_R_AB_equals_R_A_R_B"] is True
    assert s15["rank_factorisation_R_AB_equals_R_C_R_D"] is True
    assert s15["M_AB_equals_2"] == 4
    assert s15["cut_profile"] == [2, 4, 2, 2, 4, 2, 2]
    amgm = d["weighted_direct_sum_amgm"]
    assert amgm["R_party1_direct_sum"] == 3
    assert amgm["two_to_h_one_third_cubed"] == "27/4"
    assert amgm["two_to_h_plus_two_thirds_cubed"] == "27"
    assert amgm["identity_ok"] is True


def test_regularized_upper_and_weight_class():
    d = RESULTS["checks"][4]["data"]
    w = d["rank_product_weight_not_subadditive"]
    assert w["party_ranks_a1"] == [1, 4, 4]
    assert w["party_ranks_a2"] == [4, 4, 1]
    assert w["party_ranks_a1_direct_sum_a2"] == [5, 8, 5]
    assert w["w_squared"] == {"w(a1)^2": 4, "w(a2)^2": 4, "w(a1+a2)^2": 25}
    assert w["w_theta_a1_plus_a2_gt_sum"] is True
    m = d["M_theta_strictly_below_spectral_point_on_direct_sum"]
    assert m["F_theta_direct_sum"] == 4
    assert m["M_theta_direct_sum"] == 5
    assert m["strict"] is True
    assert "A-decomposable" in d["VZ26_framework"]["theorem_2_4"]


def test_submultiplicative_no_go():
    d = RESULTS["checks"][5]["data"]
    assert d["max_flattening_rank"]["fails_multiplicativity"] is True
    assert d["max_flattening_rank"]["g_S_kron_T"] == 6
    sr = d["slice_rank"]
    assert sr["slice_rank_values"] == {"T_x": 1, "T_z": 1, "T_x_kron_T_z": 2}
    assert sr["T_x_kron_T_z_party_ranks"] == [2, 4, 2]
    assert sr["fails_submultiplicativity"] is True
    asr = d["asymptotic_slice_rank"]
    assert asr["values"] == {"T_x": 1, "T_z": 1, "T_x_kron_T_z": 2}
    assert asr["fails_multiplicativity"] is True
    ar = d["asymptotic_rank_subrank"]
    assert ar["identity_verified"] is True
    assert ar["R_upper_bound_by_strassen_seven_terms"] == 7
    assert ar["R_tilde_M2_lt_8"] is True
    assert ar["Q_tilde_rectangular_factors_equal_one"] is True
    assert ar["fails_multiplicativity"] == {"R~": True, "Q~": True}
    assert d["partition_rank"]["value"] == 2
    assert d["partition_rank"]["two_term_decomposition_verified"] is True


def test_pointwise_and_rigidity():
    d = RESULTS["checks"][6]["data"]
    conv = d["convex_combination"]
    assert conv["values"]["h(T_x)"] == "3/2"
    assert conv["values"]["h(T_x x T_z)"] == "2"
    assert conv["values"]["product_of_values"] == "9/4"
    assert conv["fails_multiplicativity"] and conv["exact_2_lt_9_over_4"]
    geo = d["geometric_combination"]
    assert geo["values"]["phi(T_x + unit2)^2"] == 12
    assert geo["values"]["inequality_36_gt_32"] is True
    assert d["max_min"]["max"]["fails_multiplicativity"] is True
    assert d["max_min"]["min"]["fails_multiplicativity"] is True
    assert d["sum"]["cannot_be_normalised"] is True
    assert d["product"]["fails_additivity"] is True
    assert d["inverse"]["restriction_verified"] is True
    assert d["inverse"]["inverse_monotonicity_fails"] is True
    assert d["rms_candidate"]["fails_multiplicativity"] is True
    assert d["rms_candidate"]["exact_34_gt_25"] is True
    r = RESULTS["checks"][7]["data"]
    assert r["achievable_pairs_R1_R3"]["T_x"] == [1, 2]
    assert r["achievable_pairs_R1_R3"]["T_z"] == [2, 1]
    assert r["det"] == -3
    assert r["cross_difference"] == -1
    certs = r["multiplicativity_defect_certificates"]
    assert certs["0"]["difference"] == "0"
    assert certs["1"]["difference"] == "0"
    assert certs["1/4"]["difference"] == "-3/16"
    assert certs["1/2"]["difference"] == "-1/4"
    assert all(c["match"] for c in certs.values())


def test_support_size_and_filtration():
    d = RESULTS["checks"][8]["data"]
    assert d["normalisation_on_unit2"] is True
    assert d["multiplicativity_sample"] is True
    assert d["additivity_sample"] is True
    assert d["restriction_verified"] is True
    assert d["fails_monotonicity"] is True
    assert d["full_support_product_tensor_support"] == 8
    assert d["unit1_support"] == 1
    e = RESULTS["checks"][9]["data"]
    assert e["min_entropy_candidate"]["fails_multiplicativity"] is True
    assert e["min_entropy_candidate"]["exact_2_gt_1"] is True
    assert e["max_entropy_candidate"]["fails_multiplicativity"] is True
    assert e["geometric_entropy_candidate"]["identity_36_gt_32"] is True
    assert "flat_saturation_lemma" in e


def test_pair_evaluations_and_ledger():
    d = RESULTS["checks"][10]["data"]
    assert len(d["flat_pairs"]) == 5
    assert d["flat_pairs"]["OA_plus_vs_OA_minus"]["all_cuts_flat"] is True
    assert d["flat_pairs"]["Twisted_Z2xZ2_pair"]["asymptotic_slice_rank_flat_min_party_rank"] == 4
    assert d["D4_vs_Q8"]["ranks_equal_for_Q8"] is True
    assert d["D4_vs_Q8"]["mask5_nonflat"] is True
    led = RESULTS["checks"][11]["data"]
    assert any("F~_theta" in item for item in led["open_items"])
    assert any("no genuinely new" in item.lower() or "No genuinely new" in item
               for item in led["honest_negative_findings"])
    src = RESULTS["checks"][0]["data"]
    assert src["startup_web_search"]["response_id"] == "my0dsjm4uwiyp4"
    assert src["followup_web_search"]["response_id"] == "my0dxu67smb8c0"
    keys = [s["key"] for s in src["sources"]]
    assert keys == ["CVZ", "BCFLN", "VZ26", "SDW26", "CHNVZ25", "STR88", "STR69", "CJZ17"]


def test_core_arithmetic_independent():
    # exact rank and flatness checks independent of results.json
    assert core.cut_profile(core.tx()) == [1, 2, 2]
    assert core.all_cuts_flat(core.mm_tensor(2, 2, 2))
    assert not core.all_cuts_flat(core.w_tensor())
    assert core.rank_int([[1, 2], [2, 4]]) == 1
    assert core.rank_int([[1, 2], [3, 4]]) == 2
    # entropy comparison: H(1/3,2/3) < 1 because 2^{H} = 3*2^{-2/3} < 2
    assert core.entropy_lt_rational([Fraction(1, 3), Fraction(2, 3)], Fraction(1))
    assert not core.entropy_lt_rational([Fraction(1, 3), Fraction(2, 3)], Fraction(9, 10))
    # exact 2^{h(1/3)} = (27/4)^{1/3}
    N, D = core.two_to_entropy_power([Fraction(1, 3), Fraction(2, 3)])
    assert N == Fraction(27, 4) and D == 3
    # D4/Q8 profiles recomputed from group tables
    assert core.is_group_table(core.d4_mul) and core.is_group_table(core.q8_mul)
    assert core.cut_profile(core.group_tensor("D4")) == [8, 8, 20, 8, 8, 8, 8]
    assert core.cut_profile(core.group_tensor("Q8")) == [8, 8, 20, 8, 8, 8, 8]
    # Strassen certificate
    assert core.rank_one_sum_check((4, 4, 4), core.strassen_seven_terms())
    # rectangular factorisation of <2,2,2>
    prod = core.kron_pairs(core.kron_pairs(core.mm_tensor(2, 1, 1), core.mm_tensor(1, 2, 1)),
                           core.mm_tensor(1, 1, 2))
    assert core.tensor_eq(prod, core.mm_tensor(2, 2, 2))
    # slice certificates
    txz = core.kron_pairs(core.tx(), core.tz())
    assert core.slice_rank_check_two_slices(txz, core.tx_z_product_two_slices())
    assert core.slice_rank_check_two_slices(core.tx(), [(0, {0: 1}, {(0, 0): 1, (1, 1): 1})])


def test_sections_direct_recompute():
    body = sections.build_all()
    assert body["summary"]["ok"] is True
    assert body["summary"]["check_count"] == 12
    assert body["summary"]["check_failures"] == 0
