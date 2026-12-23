"""Tests for Round-17 Wave-3 lane `spectral_adv2`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round17_spectral_adv2 import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round17_spectral_adv2"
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
    assert RESULTS["lane"] == "round17_spectral_adv2"
    assert RESULTS["owner"] == "round17-spectral-adv2"
    assert RESULTS["round"] == 17
    assert RESULTS["prefix"] == "R17SPEC2-"
    assert RESULTS["command"] == "python3 -m experiments.round17_spectral_adv2.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round17_spectral_adv2.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round17_spectral_adv2.py"
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"] == 12
    assert MANIFEST["claim_count"] == 10
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 10
    seen = set()
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0] in {f"{i:02d}" for i in range(1, 11)}
        assert r[7] == "round17-spectral-adv2"
        assert r[8] == "17"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    for rel in ["experiments/round17_spectral_adv2/core.py",
                "experiments/round17_spectral_adv2/sections.py",
                "experiments/round17_spectral_adv2/run_all.py"]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
    for rel in ["experiments/round17_spectral_adv2/core.py",
                "experiments/round17_spectral_adv2/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "experiments.round17_" not in text
        assert "from experiments" not in text
    # No Fraction leaks into JSON (strings only for rationals)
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
        "maximal_rank_flat",
        "nonlaminar_unit_excess",
        "support_flat_evaluation",
        "grouped_quantum_values",
        "grouping_axioms",
        "d4_q8_unitary",
        "laminar_tlq_extension",
        "higher_mode_alp_witness",
        "named_class_no_go",
        "open_ledger",
    ]
    for c in RESULTS["checks"]:
        assert c["ok"] is True, c["name"]


def test_catalog_profiles_and_pairs():
    cat = RESULTS["definitions"]["tensor_catalog"]
    assert cat["ok"] is True
    assert cat["all_balanced"] is True
    assert len(cat["pairs"]) == 5
    by_pair = {p["pair"]: p for p in cat["pairs"]}
    for name, p in by_pair.items():
        assert p["ok"] is True, name
        assert p["profile_equal"] is True, name
        assert p["charpolys_match"] is True, name
    assert by_pair["D4_vs_Q8"]["A_all_flat"] is False
    assert by_pair["Delta_4_vs_M_2"]["A_all_maximal_rank"] is True
    assert by_pair["OA_plus_vs_OA_minus"]["A_all_maximal_rank"] is True
    assert by_pair["T1_m1_vs_T2_m1"]["A_all_flat"] is True
    assert by_pair["T1_m2_vs_T2_m2"]["A_all_flat"] is True
    tensors = cat["tensors"]
    # canonical-mask rank profiles
    def ranks(name):
        return {u["mask"]: u["rank"] for u in tensors[name]["unordered_bipartitions"]}
    assert ranks("Delta_4") == {1: 4, 3: 4, 5: 4}
    assert ranks("M_2") == {1: 4, 3: 4, 5: 4}
    assert ranks("OA_plus") == {1: 4, 3: 16, 5: 16, 7: 4, 9: 16, 11: 4, 13: 4}
    assert ranks("OA_minus") == ranks("OA_plus")
    assert ranks("T1_m1") == {1: 8, 3: 8, 5: 8, 7: 2, 9: 4, 11: 4, 13: 4}
    assert ranks("T2_m1") == ranks("T1_m1")
    assert ranks("D4")[5] == 20
    assert tensors["D4"]["norm_sq"] == "512"
    assert tensors["D4"]["support_size"] == 512
    assert tensors["Delta_4"]["norm_sq"] == "4"
    assert tensors["M_2"]["norm_sq"] == "8"


def test_maximal_rank_flat_all_theta():
    d = RESULTS["definitions"]["maximal_rank_flat"]
    assert d["ok"] is True
    assert d["uniform_OA_exponent"] == "20/7"
    assert d["Delta_4_M_2_uniform_exponent"] == "2"
    rows = {r["pair"]: r for r in d["rows"]}
    assert set(rows) == {"OA_plus_vs_OA_minus", "Delta_4_vs_M_2"}
    for name, row in rows.items():
        assert row["ok"] is True
        assert row["both_maximal_rank_flat"] is True
        for t in row["theta_rows"]:
            assert t["equal"] is True, (name, t["theta_name"])
            assert t["exponent_A"] == t["exponent_B"]
            assert t["exponent_A"] == t["min_dim_upper_exponent"]
    oa = {t["theta_name"]: t for t in rows["OA_plus_vs_OA_minus"]["theta_rows"]}
    assert oa["uniform7"]["exponent_A"] == "20/7"
    assert oa["uniform_crossing_pairs"]["exponent_A"] == "4"
    assert oa["singleton_uniform"]["exponent_A"] == "2"
    dm = {t["theta_name"]: t for t in rows["Delta_4_vs_M_2"]["theta_rows"]}
    assert dm["uniform"]["exponent_A"] == "2"


def test_nonlaminar_unit_excess_certificate():
    d = RESULTS["definitions"]["nonlaminar_unit_excess"]
    assert d["ok"] is True
    assert d["entropy_211_over_4"] == "3/2"
    assert d["entropy_22_over_4"] == "1"
    assert d["theta"] == ["1/2", "1/2"]
    assert d["lower_exponent_from_witness"] == "5/4"
    assert d["M_theta_rank_sum"] == "1"
    assert d["strict_excess_over_M_theta"] is True
    assert d["normalization_violated"] is True
    assert d["value_lower_bound"] == "2^(5/4)"
    assert d["order_dependence"] is True
    assert d["projectors"]["(2,2)"] == {"idempotent": True, "nnz": 2232, "trace": "40"}
    assert d["projectors"]["(2,1,1)"] == {"idempotent": True, "nnz": 1824, "trace": "45"}
    o1 = d["order_AB_then_BC"]
    assert o1["nonzero"] is True
    assert o1["support_size_T_power"] == 16
    assert o1["support_size_after_BC"] == 36
    assert o1["support_size_after_AB"] == 384
    assert o1["support_size_after_symmetrizer"] == 384
    assert o1["vector_norm_sq"] == "1/4"
    o2 = d["order_BC_then_AB"]
    assert o2["nonzero"] is False
    assert o2["support_size_after_symmetrizer"] == 0
    # exact Fraction comparison
    assert Fraction(5, 4) > Fraction(1)


def test_support_flat_evaluation_and_adapted_bases():
    d = RESULTS["definitions"]["support_flat_evaluation"]
    assert d["ok"] is True
    rows = {r["pair"]: r for r in d["rows"]}
    assert "D4_vs_Q8" not in rows
    assert len(rows) == 4
    for name, row in rows.items():
        assert row["ok"] is True, name
        if row["four_mode_singleton"] is not None:
            fm = row["four_mode_singleton"]
            assert fm["ok"] is True
            assert fm["rank_tuples_equal"] is True
            for cert in [fm["certificate_A"], fm["certificate_B"]]:
                assert cert["ok"] is True
                assert cert["support_sizes_le_ranks"] is True
                assert all(m["P_invertible"] for m in cert["modes"])
                assert all(m["rank_equals_singleton_rank"] for m in cert["modes"])
                assert all(e["upper_le_lower"] for e in cert["exponent_rows"])
        for g in row["grouped_three_mode"]:
            assert g["ok"] is True
            assert g["rank_tuples_equal"] is True
            assert g["flat_A"] is True and g["flat_B"] is True
            for cert in [g["certificate_A"], g["certificate_B"]]:
                assert cert["ok"] is True
                assert cert["support_sizes_le_ranks"] is True
                assert all(m["P_invertible"] for m in cert["modes"])
    oa = {g["grouping"]: g for g in rows["OA_plus_vs_OA_minus"]["grouped_three_mode"]}
    for g in oa.values():
        assert g["ranks_A"] == [16, 4, 4]
    t1 = {g["grouping"]: g for g in rows["T1_m1_vs_T2_m1"]["grouped_three_mode"]}
    assert t1["merge_01"]["ranks_A"] == [8, 4, 2]
    assert t1["merge_03"]["ranks_A"] == [4, 4, 4]
    assert t1["merge_13"]["ranks_A"] == [8, 8, 4]


def test_grouped_quantum_values():
    d = RESULTS["definitions"]["grouped_quantum_values"]
    assert d["ok"] is True
    assert len(d["theta_grid"]) == 9
    rows = {r["pair"]: r for r in d["rows"]}
    assert "D4_vs_Q8" not in rows
    for name, row in rows.items():
        assert row["ok"] is True, name
        for g in row["groupings"]:
            assert g["ok"] is True
            assert g["ranks_A"] == g["ranks_B"]
            assert g["flat_A"] and g["flat_B"]
            for v in g["values"]:
                assert v["equal"] is True
                assert v["exponent_A"] == v["exponent_B"]


def test_grouping_axioms_certificates():
    d = RESULTS["definitions"]["grouping_axioms"]
    assert d["ok"] is True
    assert d["normalization_certificate"]["ok"] is True
    assert d["normalization_certificate"]["L_times_merged_unit_equals_unit_3"] is True
    assert d["normalization_certificate"]["J_times_unit_3_equals_merged_unit"] is True
    assert d["multiplicativity_certificate"]["ok"] is True
    assert d["multiplicativity_certificate"]["merged_product_equals_product_of_merged"] is True
    assert d["direct_sum_certificate"]["ok"] is True
    assert d["direct_sum_certificate"]["R1_times_merged_direct_sum_equals_direct_sum_of_merged"] is True
    assert d["direct_sum_certificate"]["E1_times_direct_sum_of_merged_equals_merged_direct_sum"] is True
    assert d["monotonicity_certificate"]["ok"] is True
    assert d["monotonicity_certificate"]["merged_restriction_equals_restriction_of_merged"] is True
    assert d["normalization_certificate"]["down_map_L"] == [[1, 0, 0, 0], [0, 0, 0, 1]]
    assert d["normalization_certificate"]["up_map_J"] == [[1, 0], [0, 0], [0, 0], [0, 1]]


def test_d4_q8_exact_unitary():
    d = RESULTS["definitions"]["d4_q8_unitary"]
    assert d["ok"] is True
    assert d["profiles_equal_and_flat"] is True
    assert d["U_D4_unitary"] is True
    assert d["U_Q8_unitary"] is True
    assert d["U_equals_UQ_dag_UD_unitary"] is True
    assert d["U_tensor_power_maps_T_D4_to_T_Q8"] is True
    assert d["support_sizes"] == [512, 512, 512]
    assert d["group_axioms"]["D4"]["ok"] is True
    assert d["group_axioms"]["Q8"]["ok"] is True
    by_mask = {x[0]: x for x in d["D4_rank_profile"]}
    assert by_mask[5][1] == 20
    assert by_mask[5][2] is False
    assert by_mask[1][1] == 8 and by_mask[1][2] is True
    assert len(d["U_D4"]) == 8 and len(d["U_D4"][0]) == 8
    assert len(d["U_Q8"]) == 8 and len(d["U_Q8"][0]) == 8


def test_laminar_tlq_extension_family():
    d = RESULTS["definitions"]["laminar_tlq_extension"]
    assert d["ok"] is True
    k4 = d["laminar_combinatorics"]["k=4"]
    assert k4["bipartition_count"] == 7
    assert k4["crossing_pair_count"] == 3
    assert k4["crossing_pairs"] == [[3, 5], [3, 9], [5, 9]]
    assert k4["laminar_subset_count"] == 64
    assert k4["nonlaminar_subset_count"] == 64
    assert k4["subset_total"] == 128
    fam = {r["m"]: r for r in d["family_rows"]}
    assert set(fam) == {1, 2}
    for m, row in fam.items():
        assert row["ok"] is True
        assert row["profile_equal"] is True
        assert row["A_all_flat"] is True and row["B_all_flat"] is True
        assert row["all_balanced_A"] is True and row["all_balanced_B"] is True
        assert row["rank_formula_ok"] is True
    assert fam[1]["dims"] == [8, 4, 4, 2]
    assert fam[2]["dims"] == [16, 4, 4, 2, 2]
    for r in d["laminar_values"]:
        assert r["equal"] is True
    lv = {(r["m"], r["weighting"]): r["exponent_A"] for r in d["laminar_values"]}
    assert lv[(1, "singleton_uniform")] == "2"
    assert lv[(1, "laminar_A_and_AB")] == "3"
    assert lv[(2, "singleton_uniform")] == "2"


def test_higher_mode_alp_witness():
    d = RESULTS["definitions"]["higher_mode_alp_witness"]
    assert d["ok"] is True
    assert d["p"] == 3 ** 12
    assert d["q"] == 2 ** 12
    assert d["sqrt_p"] == 729
    assert d["sqrt_q"] == 64
    assert d["condition_min_p_q_gt_2_sqrt_sum"] == {
        "min_p_q": 4096, "two_times_sqrt_sum": 1586, "holds": True}
    assert d["rho_one_third_certificate"] == {
        "p_pow_one_third": 81, "q_pow_two_thirds": 256, "two_times_sum": 674}
    assert d["rho_one_half_value"] == 1586
    assert d["strict_gap"] is True
    assert 674 < 1586
    assert 4096 > 1586


def test_named_class_qg4_and_open_ledger():
    d = RESULTS["definitions"]["named_class_no_go"]
    assert d["ok"] is True
    assert d["named_subclass"] == "QG4"
    assert "QG4" in d["theorem"]
    pv = {p["pair"]: p for p in d["pair_values"]}
    assert set(pv) == {"Delta_4_vs_M_2", "OA_plus_vs_OA_minus",
                       "D4_vs_Q8", "T1_m1_vs_T2_m1", "T1_m2_vs_T2_m2"}
    for name, p in pv.items():
        assert p["ok"] is True, name
        assert p["rank_profile_equal"] is True
    assert pv["Delta_4_vs_M_2"]["exponent_A"] == "2"
    assert pv["OA_plus_vs_OA_minus"]["exponent_A"] == "20/7"
    assert pv["T1_m1_vs_T2_m1"]["exponent_A"] == "16/7"
    assert pv["T1_m2_vs_T2_m2"]["exponent_A"] == "8/3"
    assert pv["D4_vs_Q8"]["probe_functional"] == "LU_equivalence_all_spectral_points"
    ledger = RESULTS["definitions"]["open_ledger"]
    assert ledger["ok"] is True
    assert ledger["no_unconditional_balanced_separator"] is True
    text = json.dumps(ledger)
    assert "omega > 2" in text
    assert "open" in text.lower()


def test_sources_search_recorded_and_notes_scope():
    src = RESULTS["definitions"]["sources_and_status"]
    assert src["search_verification"]["response_id"] == "my0aep422zz3sa"
    keys = {s["key"] for s in src["sources"]}
    assert {"CVZ23", "VZ26", "BCFLN26", "ALP26", "SDW26", "STR88_WZ"}.issubset(keys)
    text = json.dumps(src)
    assert "https://arxiv.org/abs/1709.07851" in text
    assert "https://arxiv.org/abs/2611.34664" in text
    assert "https://arxiv.org/abs/2604.18283" in text
    assert "https://arxiv.org/abs/2604.01386" in text
    assert "https://arxiv.org/abs/2601.21553" in text
    assert "Claim D.3" in text
    assert "Theorem 3.22" in text
    assert "Theorem I.1" in text
    notes = (LANE / "notes.md").read_text()
    assert "my0aep422zz3sa" in notes
    assert "Theorem 1" in notes and "Theorem 9" in notes
    assert "QG4" in notes
    assert "not a universal spectral point" in notes or "not spectral points" in notes
    assert "5/4" in notes
    assert "674" in notes and "1586" in notes
    assert "omega>2" in notes or "omega > 2" in notes
    assert "open" in notes.lower()
    assert "Houlberg" in notes
    assert "No unconditional universal spectral point" in notes


def test_core_direct_recomputations():
    # theta exponent lookup accepts int and str keys
    prof = sections.catalog_data()[1]["Delta_4"]
    e_int = core.quantum_exponents_for_theta(prof, {1: Fraction(1, 3), 3: Fraction(1, 3), 5: Fraction(1, 3)})
    e_str = core.quantum_exponents_for_theta(prof, {"1": Fraction(1, 3), "3": Fraction(1, 3), "5": Fraction(1, 3)})
    assert e_int == e_str and e_int["exponent"] == "2"
    # grouping merge and unit normalization direct
    blocks = [[0, 1], [2], [3]]
    T0, d0 = core.unit_tensor(2, 4)
    M0, md0 = core.merge_parties(T0, d0, blocks)
    assert md0 == (4, 2, 2)
    L = [[1, 0, 0, 0], [0, 0, 0, 1]]
    J = [[1, 0], [0, 0], [0, 0], [0, 1]]
    I2 = [[1, 0], [0, 1]]
    down, _ = core.apply_maps_sparse(M0, [L, I2, I2])
    up, _ = core.apply_maps_sparse(core.unit_tensor(2, 3)[0], [J, I2, I2])
    assert down == core.unit_tensor(2, 3)[0]
    assert up == M0
    # row adaptation direct and projector diagnostics
    P22 = core.build_projector_cols((2, 2), 4, 4)
    d = core.projector_diagnostics(P22, 4, 4)
    assert d["idempotent"] is True and d["trace"] == "40"
    # D4/Q8 QSI unitary direct
    mulD, invD, _ = core.group_d4()
    mulQ, invQ, _ = core.group_q8()
    TD = core.group_tensor_qsi(mulD, invD)
    TQ = core.group_tensor_qsi(mulQ, invQ)
    UD = core.fourier_unitary_d4()
    UQ = core.fourier_unitary_q8()
    U = core.qsi_matmul(core.qsi_dag(UQ), UD)
    assert core.qsi_is_unitary(U)
    assert core.qsi_apply_tensor(TD, [U, U, U, U]) == TQ
    # support-functional adapted basis on merged T1
    T1, d1 = sections.catalog_data()[0]["T1_m1"]
    M1, md1 = core.merge_parties(T1, d1, blocks)
    p = core.complete_profile(M1, md1, charpoly_max=4)
    ranks = sections.singleton_ranks_of_profile(p, 3)
    cert = core.support_functional_basis_certificate(
        M1, md1, ranks, [(Fraction(1, 3),) * 3])
    assert ranks == [8, 4, 2]
    assert cert["ok"] is True
    assert cert["adapted_support_projection_sizes"] == [8, 4, 2]
    assert cert["final_support_size"] == 8
