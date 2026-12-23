"""Tests for Round-17 Wave-6 lane `spectral_status`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

from experiments.round17_spectral_status import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round17_spectral_status"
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
    assert RESULTS["lane"] == "round17_spectral_status"
    assert RESULTS["owner"] == "round17-spectral-status"
    assert RESULTS["round"] == 17
    assert RESULTS["prefix"] == "R17STAT-"
    assert RESULTS["command"] == "python3 -m experiments.round17_spectral_status.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round17_spectral_status.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round17_spectral_status.py"
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"] == 10
    assert MANIFEST["claim_count"] == 10
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text(encoding="utf-8").splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 10
    seen = set()
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0] == f"{int(r[0]):02d}"
        assert r[7] == "round17-spectral-status"
        assert r[8] == "17"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "open", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    for rel in ["experiments/round17_spectral_status/core.py",
                "experiments/round17_spectral_status/sections.py",
                "experiments/round17_spectral_status/run_all.py"]:
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
    for rel in ["experiments/round17_spectral_status/core.py",
                "experiments/round17_spectral_status/sections.py"]:
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert "experiments.round17_" not in text
        assert "from experiments" not in text
    assert "Fraction(" not in json.dumps(RESULTS)


def test_checks_and_summary():
    assert RESULTS["summary"]["check_count"] == 10
    assert RESULTS["summary"]["check_failures"] == 0
    assert RESULTS["summary"]["failed_checks"] == []
    assert RESULTS["summary"]["ok"] is True
    assert len(RESULTS["checks"]) == 10
    names = [c["name"] for c in RESULTS["checks"]]
    assert names == [
        "sources_and_status",
        "regularized_lower_axioms",
        "flat_evaluation_and_pairs",
        "choi_flat_obstruction",
        "determinant_bound_certificates",
        "tensor_powers_strict_gap",
        "candidate_no_gos",
        "construction_class_verdicts",
        "exact_field_certificates",
        "open_ledger",
    ]
    for c in RESULTS["checks"]:
        assert c["ok"] is True, c["name"]


def test_sources_and_status():
    d = RESULTS["checks"][0]["data"]
    assert d["startup_web_search"]["performed_before_any_edit"] is True
    assert d["startup_web_search"]["main_response_id"] == "my0fwq29aiydv5"
    keys = {s["key"] for s in d["primary_sources"]}
    assert {"CVZ", "BCFLN", "VZ26", "SDW26", "ALP26", "STR88"} <= keys


def test_catalogue_profiles_and_identities():
    cat = RESULTS["checks"][2]["data"]["catalogue"]
    assert cat["tx"]["ranks"] == [1, 2, 2]
    assert cat["ty"]["ranks"] == [2, 2, 1]
    assert cat["tz"]["ranks"] == [2, 1, 2]
    assert cat["w3"]["ranks"] == [2, 2, 2]
    assert cat["m2"]["ranks"] == [4, 4, 4] and cat["m2"]["all_cuts_flat"]
    assert cat["a1"]["ranks"] == [1, 4, 4] and cat["a1"]["all_cuts_flat"]
    assert cat["a2"]["ranks"] == [4, 1, 4]
    assert cat["a1_plus_a2"]["ranks"] == [5, 5, 8]
    assert cat["profile_322"]["ranks"] == [3, 2, 2]
    assert cat["profile_233_flat"]["ranks"] == [2, 3, 3]
    assert cat["S_1_5"]["ranks"] == [2, 4, 2, 2, 4, 2, 2]
    assert cat["S_1_5"]["balanced"] is True
    assert cat["S_1_5"]["all_cuts_flat"] is False
    assert cat["S_1_5"]["flat"][2] is False       # mask 3 = AB|CD
    assert cat["Q_12_13"]["balanced"] is True
    assert cat["Q_12_13"]["ranks"] == [2, 4, 4, 2, 4, 2, 2]
    assert cat["Q_12_13"]["flat"][2] is False
    assert cat["W_4"]["ranks"] == [2, 2, 2, 2, 2, 2, 2]
    assert cat["W_4"]["balanced"] is False
    assert RESULTS["checks"][2]["data"]["flatness_identity_consistent"] is True


def test_declared_pairs_values():
    pairs = RESULTS["checks"][2]["data"]["committed_pairs"]
    assert pairs["Delta_4_vs_M_2"]["uniform_theta_F_value"] == "2^{2}"
    assert pairs["OA_plus_vs_OA_minus"]["uniform_theta_F_value"] == "2^{20/7}"
    assert pairs["T1_m1_vs_T2_m1"]["uniform_theta_F_value"] == "2^{16/7}"
    assert pairs["T1_m2_vs_T2_m2"]["uniform_theta_F_value"] == "2^{8/3}"
    assert pairs["Twisted_Z2xZ2_pair"]["uniform_theta_F_value"] == "2^{18/7}"
    assert pairs["D4_vs_Q8"]["rank_product"] == 5242880
    cmp_d = RESULTS["checks"][2]["data"]["D4_Q8_uniform_vs_2_18_over_7"]
    assert cmp_d["cmp"] == 1 and cmp_d["rank_product"] == 20 * 2 ** 18


def test_S_and_Q_entropy_brackets_and_values():
    ax = RESULTS["checks"][1]["data"]
    Scert = ax["S_certificate"]
    assert Scert["S_mask3_probs"] == ["2/5", "2/5", "1/10", "1/10"]
    assert Scert["H_S_in_(17/10,9/5)"] is True
    assert Scert["S_nonflat_mask3"] is True
    # independent recomputation
    S = core.s_p_integer()
    probs = core.rho_probs(S, 3)
    assert sorted(probs) == sorted([F(2, 5), F(2, 5), F(1, 10), F(1, 10)])
    assert core.entropy_cmp_rational(probs, F(17, 10)) > 0
    assert core.entropy_cmp_rational(probs, F(9, 5)) < 0
    Qcert = ax["Q_certificate"]
    assert Qcert["Q_mask3_probs"] == ["4/13", "4/13", "4/13", "1/13"]
    assert Qcert["Q_entropy_is_log2_13_minus_24_over_13"] is True
    assert Qcert["F_theta_Q_lt_F_upper"] is True
    assert 13 ** 13 == 302875106592253
    assert 2 ** 50 > 13 ** 13
    Q = core.q_int_tensor()
    probsQ = core.rho_probs(Q, 3)
    num, den, L = core.two_to_entropy_power(probsQ)
    assert (num, den, L) == (13 ** 13, 2 ** 24, 13)
    assert core.entropy_cmp_rational(probsQ, F(9, 5)) > 0
    assert core.entropy_cmp_rational(probsQ, F(19, 10)) < 0


def test_power_homogeneity_and_supermultiplicativity():
    ax = RESULTS["checks"][1]["data"]
    assert ax["power_homogeneity"]["ranks_a1"] == [1, 4, 4]
    assert ax["power_homogeneity"]["ranks_a1_sq"] == [1, 16, 16]
    assert ax["power_homogeneity"]["value_squared_equals_value_of_square"] is True
    sm = ax["supermultiplicativity_certificate"]
    assert sm["ranks_tx_tz"] == [2, 2, 4]
    assert sm["supermultiplicative_equality"] is True
    add = ax["superadditivity_certificate"]
    assert add["ranks_direct_sum"] == [5, 5, 8]
    assert add["Mtheta_sum_squared"] == 40
    assert add["Mtheta_is_strictly_above_superadditivity_bound"] is True
    assert ax["k3_positive_result"]["P_s_equals_P_for_k3"] is True


def test_choi_obstruction_and_dichotomy():
    d = RESULTS["checks"][3]["data"]
    assert d["det_W"] == -15 and d["rank_W"] == 2
    assert d["obstruction_ranks"] == {"n=1": 2, "n=2": 4, "n=3": 8}
    assert d["rank1_case"]["rank_W1"] == 1
    assert d["rank1_case"]["obstruction_ranks"] == {"n=1": 1, "n=2": 1, "n=3": 1}
    assert d["rank1_case"]["T_M1_flat_mask3"] is True
    assert d["nonflat_case"]["T_M_flat_mask3"] is False
    # independent recomputation
    assert core.det_int(core.entrywise_square([[1, 2], [2, 1]])) == -15
    assert core.choi_diagonal_factorisation_rank([[1, 2], [2, 1]], 2) == 4
    assert core.choi_diagonal_factorisation_rank([[1, 1], [1, 1]], 2) == 1
    assert core.all_cuts_flat(core.choi_tensor([[1, 1], [1, 1]])) is True


def test_determinant_bound_certificates():
    d = RESULTS["checks"][4]["data"]
    assert d["rows"]["S_1_5"]["c_det_bound"] == "1/625"
    assert d["rows"]["Q_12_13"]["c_det_bound"] == "64/28561"
    assert d["rows"]["S_1_5"]["c_strictly_below_uniform"] is True
    assert d["rows"]["Q_12_13"]["c_strictly_below_uniform"] is True
    oc = d["Q_optimizer_check"]
    assert oc["spectrum_matches"] is True
    assert oc["constraint_saturates"] is True
    assert oc["c_Q_equals_det_bound"] is True
    assert oc["gamma_in_open_three_quarters_one"] is True
    # independent recomputation
    Q = core.q_int_tensor()
    M = core.flatten(Q, 3)
    detM = core.det_int(M)
    nrm = core.tensor_norm_sq(Q)
    assert detM == 128 and nrm == 52
    c = F(detM * detM, nrm ** 4)
    assert c == F(64, 13 ** 4)
    assert c < F(1, 256)
    S = core.s_p_integer()
    MS = core.flatten(S, 3)
    detS = core.det_int(MS)
    nrmS = core.tensor_norm_sq(S)
    assert detS == 4 and nrmS == 10
    assert F(detS * detS, nrmS ** 4) == F(1, 625)


def test_tensor_power_strict_gap():
    d = RESULTS["checks"][5]["data"]
    for name in ("S_1_5", "Q_12_13"):
        row = d["rows"][name]
        assert row["c_1_lt_1_over_256"] is True
        for v in row["finite_power_checks"].values():
            assert v["c_n_lt_uniform_det"] is True
            assert v["c_n_equals_c1_pow"] is True
    e = d["identity_filter_entropy"]
    assert e["S2_probs_are_pairwise_products"] is True
    assert e["S2_rank"] == 16
    assert e["H_S2_equals_2_H_S_exact"] is True
    # independent recomputation of the n=2 determinant exponent c_1^8
    Q = core.q_int_tensor()
    c1 = F(64, 13 ** 4)
    assert c1 ** 8 < F(1, 4 ** 32)


def test_candidate_no_gos():
    d = RESULTS["checks"][6]["data"]
    assert d["identity_filter_entropy"]["fails_monotonicity_under_restriction"] is True
    assert d["geometric_mean_cut_ranks_additivity"]["fails_additivity"] is True
    assert d["geometric_mean_cut_ranks_additivity"]["phi_sum_squared"] == 40
    assert d["pointwise_min_multiplicativity"]["fails_multiplicativity"] is True
    assert d["pointwise_max_multiplicativity"]["fails_multiplicativity"] is True
    assert d["pointwise_max_multiplicativity"]["max_prod"] == 6
    assert d["convex_combination_spectral_points"]["fails_multiplicativity"] is True
    assert d["convex_combination_spectral_points"]["h_prod_minus_product"] == "-1/4"
    assert d["geometric_combination_spectral_points"]["fails_additivity"] is True
    assert d["geometric_combination_spectral_points"]["g_sum_sq"] == 12
    assert all(v["blind"] for v in d["sandwich_no_go_declared_pairs"].values())


def test_construction_verdicts_and_fields_and_ledger():
    assert RESULTS["checks"][7]["data"]["candidate_classes"][0]["k4_open"] is True
    assert RESULTS["checks"][8]["data"]["H2_unitary_over_Qsqrt2i"] is True
    assert RESULTS["checks"][8]["data"]["U4_normalised_DFT_unitary_over_Qi"] is True
    assert RESULTS["checks"][8]["data"]["SWAP_unitary_over_Qi"] is True
    items = RESULTS["checks"][9]["data"]["items"]
    assert len(items) == 9
    assert all(it["status"] == "open" for it in items)
    ids = [it["id"] for it in items]
    assert ids == [f"OPEN-{i}" for i in range(1, 10)]
