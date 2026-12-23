"""Tests for Round-17 Wave-4 lane `spectral_exotic`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round17_spectral_exotic import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round17_spectral_exotic"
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
    assert RESULTS["lane"] == "round17_spectral_exotic"
    assert RESULTS["owner"] == "round17-spectral-exotic"
    assert RESULTS["round"] == 17
    assert RESULTS["prefix"] == "R17SPEC3-"
    assert RESULTS["command"] == "python3 -m experiments.round17_spectral_exotic.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round17_spectral_exotic.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round17_spectral_exotic.py"
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"] == 12
    assert MANIFEST["claim_count"] == 12
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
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
        assert r[7] == "round17-spectral-exotic"
        assert r[8] == "17"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    for rel in ["experiments/round17_spectral_exotic/core.py",
                "experiments/round17_spectral_exotic/sections.py",
                "experiments/round17_spectral_exotic/run_all.py"]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
    for rel in ["experiments/round17_spectral_exotic/core.py",
                "experiments/round17_spectral_exotic/sections.py"]:
        text = (ROOT / rel).read_text()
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
        "tensor_catalog",
        "gauge_points",
        "rank_only_classification",
        "operation_candidates",
        "algebra_functionals",
        "finite_value_witnesses",
        "pair_evaluations",
        "d4_q8_lu",
        "subsemiring_and_collapse",
        "no_go_closure",
        "open_ledger",
    ]
    for c in RESULTS["checks"]:
        assert c["ok"] is True, c["name"]


def test_catalog_profiles_and_pairs():
    cat = RESULTS["definitions"]["tensor_catalog"]
    assert cat["ok"] is True
    assert len(cat["pairs"]) == 6
    by_pair = {p["pair"]: p for p in cat["pairs"]}
    for name, p in by_pair.items():
        assert p["ok"] is True, name
        assert p["profile_equal"] is True, name
        assert p["balanced_A"] is True and p["balanced_B"] is True, name
    assert by_pair["D4_vs_Q8"]["all_flat_A"] is False
    assert by_pair["T1_m1_vs_T2_m1"]["ranks_A"] == [8, 8, 8, 2, 4, 4, 4]
    assert by_pair["T1_m2_vs_T2_m2"]["ranks_A"] == [16, 16, 16, 4, 8, 8, 8, 2, 8, 8, 8, 2, 4, 4, 4]
    assert by_pair["Twisted_Z2xZ2_pair"]["ranks_A"] == [4, 4, 16, 4, 16, 4, 4]
    assert by_pair["OA_plus_vs_OA_minus"]["ranks_A"] == [4, 16, 16, 4, 16, 4, 4]
    assert by_pair["Delta_4_vs_M_2"]["ranks_A"] == [4, 4, 4]
    assert cat["tensors"]["D4"]["support_size"] == 512
    assert cat["tensors"]["Delta_4"]["norm_sq"] == 4
    assert cat["tensors"]["M_2"]["norm_sq"] == 8
    assert cat["strassen7_certificate"]["ok"] is True


def test_gauge_points_axioms():
    g = RESULTS["definitions"]["gauge_points"]
    assert g["ok"] is True
    assert g["k3"]["normalization_checks"] == 9
    assert g["k3"]["normalization_ok"] is True
    assert g["k3"]["multiplicativity_checks"] == 300
    assert g["k3"]["multiplicativity_ok"] is True
    assert g["k3"]["additivity_checks"] == 300
    assert g["k3"]["additivity_ok"] is True
    assert g["k3"]["restriction_checks"] == 378
    assert g["k3"]["monotonicity_ok"] is True
    assert g["k4"]["ok"] is True
    assert "flattening rank" in g["identification"]


def test_rank_only_classification():
    r = RESULTS["definitions"]["rank_only_classification"]
    assert r["ok"] is True
    k3 = r["k3"]
    assert k3["profile_set_is_three_permutations_of_122"] is True
    assert k3["constraint_matrix_rank"] == 3
    assert k3["full_rank"] is True
    assert k3["all_certificates_ok"] is True
    consts = [c["constraint_E_before_c3_substitution"] for c in k3["certificates"]]
    monomial_keys = [next(iter(d)) for d in consts]
    assert set(monomial_keys) == {"0*1*1", "1*0*1", "1*1*0"}
    coeffs = sorted(next(iter(d.values())) for d in consts)
    assert coeffs == ["-1", "-1", "-1"]
    k4 = r["k4"]
    assert k4["tensor_count"] == 14
    assert k4["distinct_profile_count"] == 14
    assert k4["constraint_matrix_rank"] == 21
    assert k4["max_possible_rank"] == 21
    assert k4["full_rank"] is True


def test_operation_candidates():
    o = RESULTS["definitions"]["operation_candidates"]
    assert o["ok"] is True
    geo = o["geometric_mean_of_rank_points"]
    assert geo["profile_Tx"] == [1, 2, 2]
    assert geo["profile_direct_sum"] == [3, 4, 4]
    assert geo["phi_cubed_direct_sum"] == 48
    assert geo["bound_159_over_100_cubed_gt_4"] is True
    assert geo["strict_superadditivity_holds"] is True
    assert geo["axioms"]["additivity"] is False
    mx = o["pointwise_max"]
    assert mx["multiplicativity_fails"] is True and mx["additivity_fails"] is True
    mn = o["pointwise_min"]
    assert mn["multiplicativity_fails"] is True
    sp = o["sum_product_convex"]
    assert sp["convex_Tx"] == "3/2"
    assert sp["convex_product"] == "2"
    assert sp["convex_product_of_values"] == "9/4"
    assert sp["convex_multiplicativity_fails"] is True
    assert sp["sum_multiplicativity_fails"] is True
    assert sp["product_additivity_fails"] is True
    assert o["inverse_rank_point"]["monotonicity_fails"] is True
    assert o["shift_and_power"]["ok"] is True


def test_algebra_functionals():
    a = RESULTS["definitions"]["algebra_functionals"]
    assert a["ok"] is True
    t = a["t_blocks"]
    assert t["values"]["M_2"] == 1
    assert t["monotonicity_counterexample"]["restriction_verified"] is True
    assert t["monotonicity_counterexample"]["t_S"] == 2
    assert t["fails_monotonicity"] is True
    assert all(c["tensor_identity_verified"] for c in t["multiplicativity_checks"])
    asb = a["alder_strassen_bound"]
    assert asb["values"]["M_2"] == 7
    assert asb["values"]["M_4"] == 31
    assert asb["multiplicativity_counterexample"]["multiplicativity_fails"] is True
    assert asb["multiplicativity_counterexample"]["AS_M2_times_AS_M2"] == 49
    s = a["sum_of_block_degrees"]
    assert s["explicit_violating_restriction_found"] is False
    assert "Q~(M_2)=4" in s["obstruction_to_monotonicity"]


def test_finite_value_witnesses_and_alp():
    f = RESULTS["definitions"]["finite_value_witnesses"]
    assert f["ok"] is True
    assert f["unit_U2_to_4"]["spectral_value_interval"] == "[2,2]"
    w = f["W_tensor"]
    assert w["support_is_antichain"] is True
    assert w["profile_ranks"] == [2, 2, 2]
    assert w["uniform_quantum_value_cubed"] == "27/4"
    assert w["degeneration_certificate"]["coefficient_eps_1_equals_W"] is True
    assert w["border_rank_le_2"] is True
    assert w["asymptotic_rank"] == 2
    assert w["spectral_value_interval"] == "[3*2^{-2/3}, 2]"
    assert w["rational_point_19_over_10_in_interval"]["strictly_inside"] is True
    m2 = f["M_2_interval"]
    assert m2["all_cuts_flat"] is True
    assert m2["spectral_value_interval"] == "[4, 2^omega]"
    assert m2["exotic_value_exists_iff"] == "omega > 2"
    alp = f["ALP_Tpq"]
    assert alp["external_dependency"] is True
    sw = alp["smaller_witness"]
    assert sw["p"] == 36 and sw["q"] == 25
    assert sw["min_p_q"] == 25 and sw["two_times_sqrt_sum"] == 22
    assert sw["condition_min_gt_two_sqrt_sum"] is True
    assert sw["balanced"] is False
    assert sw["rho_23_over_50_interval_check"]["6^{23/25}_in_(519/100,520/100)"] is True
    assert sw["rho_23_over_50_interval_check"]["5^{27/25}_in_(568/100,569/100)"] is True
    assert sw["rho_23_over_50_interval_check"]["2_times_sum_lt_22"] is True
    assert sw["strict_gap_certified"] is True
    assert sw["cut_profile"][0]["rank"] == 63
    assert [c["rank"] for c in sw["cut_profile"]] == [63, 122, 52, 63, 74, 63, 63]
    assert [c["mask"] for c in sw["cut_profile"] if c["flat"]] == [3]
    assert sw["no_matched_B_separation"]
    assert alp["prior_adv2_witness"]["sqrt_p"] == 729


def test_pair_evaluations():
    p = RESULTS["definitions"]["pair_evaluations"]
    assert p["ok"] is True
    rows = {r["pair"]: r for r in p["pairs"]}
    assert set(rows) == {"Delta_4_vs_M_2", "OA_plus_vs_OA_minus", "D4_vs_Q8",
                         "T1_m1_vs_T2_m1", "T1_m2_vs_T2_m2", "Twisted_Z2xZ2_pair"}
    for name, r in rows.items():
        assert r["ok"] is True, name
        assert r["profile_equal"] is True and r["balanced_A"] is True and r["balanced_B"] is True
        assert r["gauge_points_equal"] is True
    assert rows["Delta_4_vs_M_2"]["qg4_flat_evaluation"]["uniform_all_spectral_exponent"] == "2"
    assert rows["OA_plus_vs_OA_minus"]["qg4_flat_evaluation"]["uniform_is_laminar_spectral"] is False
    assert rows["OA_plus_vs_OA_minus"]["qg4_flat_evaluation"]["uniform_all_lower_quantum_exponent"] == "20/7"
    assert rows["OA_plus_vs_OA_minus"]["qg4_flat_evaluation"]["crossing_pair_uniform_lower_quantum_exponent"] == "4"
    assert rows["T1_m1_vs_T2_m1"]["qg4_flat_evaluation"]["uniform_all_lower_quantum_exponent"] == "16/7"
    assert rows["T1_m2_vs_T2_m2"]["qg4_flat_evaluation"]["uniform_all_lower_quantum_exponent"] == "8/3"
    tw = rows["Twisted_Z2xZ2_pair"]["qg4_flat_evaluation"]
    assert tw["uniform_ranks"] == [4, 4, 16, 4, 16, 4, 4]
    assert tw["uniform_all_lower_quantum_exponent"] == "18/7"
    assert tw["singleton_uniform_spectral_exponent"] == "2"
    assert rows["Twisted_Z2xZ2_pair"]["interval_and_rank_notes"]["R_tilde"].startswith("16")


def test_d4_q8_lu():
    d = RESULTS["definitions"]["d4_q8_lu"]
    assert d["ok"] is True
    assert d["profiles_equal"] is True
    assert d["D4_ranks"] == [8, 8, 20, 8, 8, 8, 8]
    assert d["U_D4_unitary"] is True and d["U_Q8_unitary"] is True
    assert d["U_unitary"] is True
    assert d["U_maps_T_D4_to_T_Q8_on_all_entries"] is True
    assert d["entry_count"] == 512


def test_subsemiring_collapse_and_no_go():
    s = RESULTS["definitions"]["subsemiring_and_collapse"]
    assert s["ok"] is True
    assert s["cut_rank_multiplicative"]["ok"] is True
    assert s["tensor_power_collapse"]["ok"] is True
    assert s["tensor_power_collapse"]["D4_Q8_m1_certificate"]["local_unitary_equivalence_verified"] is True
    assert s["real_vs_complex"]["new_values_from_real_points"] == 0
    assert s["interval_value_family"]["ok"] is True
    assert s["subsemiring_criterion"]["ok"] is True
    ng = RESULTS["definitions"]["no_go_closure"]
    assert ng["ok"] is True
    assert ng["all_pairs_profile_equal"] is True
    assert ng["all_pairs_balanced"] is True
    assert ng["no_unconditional_separation"] is True
    assert len(ng["declared_pairs"]) == 6
    text = json.dumps(ng)
    assert "omega > 2" in text
    assert "R~(U_3) > 3" in text
    ledger = RESULTS["definitions"]["open_ledger"]
    assert ledger["ok"] is True
    assert any("omega > 2" in x for x in ledger["open_problems"])
    assert any("source geometric price" in x for x in ledger["open_problems"])


def test_sources_search_recorded_and_notes_scope():
    src = RESULTS["definitions"]["sources_and_status"]
    assert src["web_search_startup"]["response_id"] == "my0c8kx3qi6x3p"
    keys = {s["key"] for s in src["sources"]}
    assert {"CVZ23", "BCFLN26", "ALP26", "VZ26", "SDW26", "AL26",
            "STR88", "WZ26"}.issubset(keys)
    text = json.dumps(src)
    assert "https://arxiv.org/abs/1709.07851" in text
    assert "https://arxiv.org/abs/2611.34664" in text
    assert "https://arxiv.org/abs/2604.18283" in text
    assert "https://arxiv.org/abs/2604.01386" in text
    assert "https://arxiv.org/abs/2601.21553" in text
    assert "https://arxiv.org/abs/2605.21738" in text
    assert "Theorem 3.30" in text
    assert "Corollary 3.31" in text
    assert "Theorem 3.22" in text
    assert ("Theorem I.1" in text) or ("Theorem 1.1" in text)
    notes = (LANE / "notes.md").read_text()
    assert "my0c8kx3qi6x3p" in notes
    assert "Theorem 1" in notes and "Theorem 10" in notes
    assert "rank-only" in notes
    assert "omega>2" in notes or "omega > 2" in notes
    assert "open" in notes.lower()
    assert "Houlberg" in notes
    assert "No unconditional universal spectral point" in notes


def test_core_direct_recomputations():
    # gauge point direct: cut rank is multiplicative/additive on a small pair
    Tx = {(0, 0, 0): 1, (0, 1, 1): 1}
    U2, dU2 = core.unit_tensor(2, 3)
    TP, dTP = core.tensor_product(Tx, (2, 2, 2), U2, dU2)
    for mask in core.canonical_masks(3):
        assert core.cut_rank(TP, dTP, mask) == core.cut_rank(Tx, (2, 2, 2), mask) * core.cut_rank(U2, dU2, mask)
    DS, dDS = core.direct_sum(Tx, (2, 2, 2), U2, dU2)
    for mask in core.canonical_masks(3):
        assert core.cut_rank(DS, dDS, mask) == core.cut_rank(Tx, (2, 2, 2), mask) + core.cut_rank(U2, dU2, mask)
    # exact restriction <2>_3 <= M_2
    M2, dM2 = core.matrix_mult_tensor(2, 2, 2)
    pi = [[1, 0, 0, 0], [0, 0, 0, 1]]
    S, dS = core.apply_maps(M2, dM2, [pi, pi, pi])
    assert S == U2 and dS == (2, 2, 2)
    # D4/Q8 exact unitary direct
    mulD, invD, _ = core.group_d4()
    mulQ, invQ, _ = core.group_q8()
    TD = core.group_tensor_qsi(mulD, invD)
    TQ = core.group_tensor_qsi(mulQ, invQ)
    UD = core.fourier_unitary_d4()
    UQ = core.fourier_unitary_q8()
    U = core.qsi_matmul(core.qsi_dag(UQ), UD)
    assert core.qsi_is_unitary(U)
    assert core.qsi_apply_legs(TD, [U, U, U, U]) == TQ
    # W degeneration direct
    cert = sections._w_degeneration_certificate()
    assert cert["ok"] is True
    # ALP big-int bounds direct
    b1_lo = (519 ** 25) < (6 ** 23) * (100 ** 25)
    b1_hi = (6 ** 23) * (100 ** 25) < (520 ** 25)
    b2_lo = (568 ** 25) < (5 ** 27) * (100 ** 25)
    b2_hi = (5 ** 27) * (100 ** 25) < (569 ** 25)
    assert b1_lo and b1_hi and b2_lo and b2_hi
    assert Fraction(1089, 100) < 11
