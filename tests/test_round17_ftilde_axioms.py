"""Tests for Round-17 Wave-7 lane `ftilde_axioms`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

from experiments.round17_ftilde_axioms import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round17_ftilde_axioms"
RESULTS = json.loads((LANE / "data" / "results.json").read_text())
MANIFEST = json.loads((LANE / "manifest.json").read_text())

CHECK_NAMES = [
    "sources_and_status",
    "axiom_package_reduction",
    "theta_robust_subsemiring",
    "deficit_formalism",
    "toy_no_go",
    "support_functionals_relation",
    "declared_pairs_blindness",
    "determinant_slack",
    "open_ledger",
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
    assert RESULTS["lane"] == "round17_ftilde_axioms"
    assert RESULTS["owner"] == "round17-ftilde-axioms"
    assert RESULTS["round"] == 17
    assert RESULTS["prefix"] == "R17FTILDE-"
    assert RESULTS["command"] == "python3 -m experiments.round17_ftilde_axioms.run_all"
    assert RESULTS["test_command"] == (
        "python3 -m pytest -q tests/test_round17_ftilde_axioms.py")
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"] == 9
    assert MANIFEST["claim_count"] == 12
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True,
                          indent=2) + "\n").encode()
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
        assert r[7] == "round17-ftilde-axioms"
        assert r[8] == "17"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "open", "conjectural",
                        "refuted"}
        assert all(cell.strip() for cell in r)
    assert [r[0] for r in rows[1:]] == [f"{i:02d}" for i in range(1, 13)]


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    for rel in ["experiments/round17_ftilde_axioms/core.py",
                "experiments/round17_ftilde_axioms/sections.py",
                "experiments/round17_ftilde_axioms/run_all.py"]:
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
    for rel in ["experiments/round17_ftilde_axioms/core.py",
                "experiments/round17_ftilde_axioms/sections.py"]:
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert "experiments.round17_" not in text
        assert "from experiments" not in text
    assert "Fraction(" not in json.dumps(RESULTS)


def test_checks_and_summary():
    assert RESULTS["summary"]["check_count"] == 9
    assert RESULTS["summary"]["check_failures"] == 0
    assert RESULTS["summary"]["failed_checks"] == []
    assert RESULTS["summary"]["ok"] is True
    names = [c["name"] for c in RESULTS["checks"]]
    assert names == CHECK_NAMES
    for c in RESULTS["checks"]:
        assert c["ok"] is True, c["name"]


def test_sources_and_status():
    d = RESULTS["checks"][0]["data"]
    assert d["startup_web_search"]["performed_before_any_edit"] is True
    assert d["startup_web_search"]["main_response_id"] == "my0h7lpuwqz06f"
    keys = {s["key"] for s in d["primary_sources"]}
    assert {"CVZ", "BCFLN", "VZ26", "SDW26", "ALP26", "STR88", "STR91"} <= keys
    for s in d["primary_sources"]:
        assert s["url"].startswith("https://")
        assert s["version"]
        assert s["used"]


def test_axiom_package_certificates():
    d = RESULTS["checks"][1]["data"]
    assert d["k3_all_bipartitions_are_singleton"] is True
    assert d["k3_canonical_masks"] == [1, 3, 5]
    assert d["k4_singleton_masks"] == [1, 7, 11, 13]
    assert d["k4_non_singleton_masks"] == [3, 5, 9]
    lam = d["k4_laminar_pair_tests"]
    assert lam["3_5"] is False and lam["3_9"] is False and lam["5_9"] is False
    assert lam["3_1"] is True and lam["3_7"] is True
    assert lam["5_13"] is True and lam["1_7"] is True
    for r in (1, 2, 3):
        row = d["normalisation"][f"r={r}"]
        assert row["all_cuts_flat"] is True
        assert row["M_delta3_equals_r"] is True
        assert row["M_mix_equals_r"] is True
    ph = d["power_homogeneity"]
    assert ph["profile_A"] == [4] * 7 and ph["profile_A_sq"] == [16] * 7
    assert ph["profile_components_multiply"] is True
    assert ph["squared_equals_value_of_square"] is True
    sm = d["supermultiplicativity"]
    assert sm["profile_AtensorB"] == [8] * 7
    assert sm["profile_components_multiply"] is True
    assert sm["M_theta_multiplicative"] is True
    add = d["superadditivity"]
    assert add["profile_direct_sum"] == [5] * 7
    assert add["direct_sum_all_cuts_flat"] is True
    assert add["M_theta_additive"] is True
    nf = d["nonflat_superadditivity_k3"]
    assert nf["profile_direct_sum"] == [5, 5, 8]
    assert nf["M_sum_squared"] == 40
    assert nf["M_sum_above_6"] is True and nf["M_sum_below_7"] is True
    # independent recomputation
    a1, a2 = core.a1_flat(), core.a2_flat()
    assert core.cut_profile(core.direct_sum(a1, a2)) == [5, 5, 8]
    assert core.cut_profile(core.kron_tensor(core.flat_pair_tensor(4, 4),
                                             core.flat_pair_tensor(4, 2))) == [8] * 7


def test_theta_robust_subsemiring_certificates():
    d = RESULTS["checks"][2]["data"]
    assert d["flat_tensors_in_T_theta"]["A_flat"] is True
    assert d["closure_certificates"]["tensor_product_profile_multiplies"] is True
    assert d["closure_certificates"]["direct_sum_profile_adds"] is True
    assert d["closure_certificates"]["AtensorB_all_cuts_flat"] is True
    assert d["closure_certificates"]["AdirectsumB_all_cuts_flat"] is True
    w = d["W4"]
    assert w["profile"] == [2] * 7
    assert w["flat_masks"] == [3, 5, 9]
    assert w["rho_mask1"] == ["3/4", "1/4"]
    assert w["rho_mask3"] == ["1/2", "1/2"]
    assert w["H_mask1_lt_1"] is True and w["H_mask3_equals_1"] is True
    assert w["F_delta3_equals_2"] is True
    S, Q = d["S_1_5"], d["Q_12_13"]
    assert S["profile"] == [2, 4, 2, 2, 4, 2, 2]
    assert S["c_det_bound"] == "1/625"
    assert S["c_below_uniform"] is True and S["not_in_T_delta3"] is True
    assert S["is_choi_tensor"] is True
    assert S["choi_matrix"] == [[1, 2], [2, 1]]
    assert S["rank_entrywise_square_of_choi_matrix"] == 2
    assert S["det_entrywise_square_of_choi_matrix"] == -15
    assert S["choi_obstruction_ranks_n123"] == [2, 4, 8]
    assert S["two_to_entropy_power"] == [9765625, 64, 10]
    assert S["H_bracket_17_10_9_5"] is True
    assert Q["profile"] == [2, 4, 4, 2, 4, 2, 2]
    assert Q["c_det_bound"] == "64/28561"
    assert Q["c_below_uniform"] is True and Q["optimizer_saturates"] is True
    assert Q["two_to_entropy_power"] == [13 ** 13, 2 ** 24, 13]
    assert Q["H_bracket_9_5_19_10"] is True
    # independent recomputation
    St = core.s_p_integer()
    assert core.rho_probs(St, 3) == [F(2, 5), F(2, 5), F(1, 10), F(1, 10)]
    assert core.det_bound_constant(St, 3) == F(1, 625)
    Qt = core.q_int_tensor()
    assert core.det_bound_constant(Qt, 3) == F(64, 13 ** 4)
    M = [[1, 2], [2, 1]]
    assert core.det_int(core.entrywise_square(M)) == -15
    assert core.rank_int(core.entrywise_square(M)) == 2
    assert core.choi_tensor(M) == St
    assert F(4, 13) ** 3 * F(1, 13) == F(64, 13 ** 4)


def test_deficit_formalism():
    d = RESULTS["checks"][3]["data"]
    assert d["Q_12_13"]["Delta_1_positive"] is True
    assert d["Q_12_13"]["Delta_1_lt_one_fifth"] is True
    assert d["S_1_5"]["Delta_1_bracket"] == "0 < Delta_1(S) < 3/10"
    assert 13 ** 13 < 2 ** 50
    assert 13 ** 65 > 2 ** 237
    assert 13 ** 13 == 302875106592253
    assert 2 ** 24 == 16777216
    # exact entropy bracket for S recomputed
    probs = core.rho_probs(core.s_p_integer(), 3)
    assert core.entropy_cmp_rational(probs, F(17, 10)) > 0
    assert core.entropy_cmp_rational(probs, F(9, 5)) < 0
    probsQ = core.rho_probs(core.q_int_tensor(), 3)
    assert core.entropy_cmp_rational(probsQ, F(9, 5)) > 0
    assert core.entropy_cmp_rational(probsQ, F(19, 10)) < 0
    num, den, L = core.two_to_entropy_power(probsQ)
    assert (num, den, L) == (13 ** 13, 2 ** 24, 13)


def test_toy_no_go():
    d = RESULTS["checks"][4]["data"]
    ax = d["axioms_of_the_tensor_case"]
    assert ax["w_normalised_w(1)=1"] is True
    assert ax["w(m)=m_for_integers"] is True
    assert ax["w_supermultiplicative_grid_a_b_le_5"] is True
    assert ax["w_superadditive"] is True
    assert ax["w_le_v_pointwise_grid"] is True
    assert ax["v_multiplicative_grid"] is True
    assert ax["v_normalised"] is True
    mult = d["multiplicativity_failure"]
    assert mult["F_w(s)"] == 2 and mult["F_w(t)"] == 1
    assert mult["F_w(st)"] == 4 and mult["product"] == 2
    assert mult["fails"] is True
    add = d["additivity_failure"]
    assert add["F_w(s)+F_w(t)"] == 3
    assert add["F_w(s+t)_upper_bound"] == 4
    assert add["w_sum_power_le_4_pow_n_checked_up_to_n8"] is True
    assert add["w_sum_power_at_n12"] == 11233873
    assert add["w_sum_12_times_2_pow12_gt_7_pow12"] is True
    assert add["fails"] is True
    one = d["one_generator_toy"]
    assert one["supermultiplicative"] is True
    assert one["multiplicative_and_additive"] is True
    # independent recomputation
    assert core.toy_w(0, 0) == 1
    assert core.toy_w(1, 0) == 2 and core.toy_w(0, 1) == 1
    assert core.toy_w(1, 1) == 4
    assert core.toy_power_of_sum_plus([], 12) == 11233873
    assert 11233873 * 2 ** 12 > 7 ** 12
    assert core.toy_power_of_sum_plus([], 6) <= 4 ** 6
    assert core.toy_one_gen_power(4) == 2 ** 6
    for m in range(1, 6):
        for n in range(1, 6):
            assert core.toy_one_gen_power(m + n) >= (
                core.toy_one_gen_power(m) * core.toy_one_gen_power(n))


def test_support_functionals_relation():
    d = RESULTS["checks"][5]["data"]
    assert "zeta^theta = F^theta" in d["upper_support_functional"]["theorem"]
    assert "Proposition 8.15" in d["ALP_Prop_8_15"]["statement"]
    assert d["edge_mask_data"]["edge_theta_masks"] == [1, 5]
    assert d["edge_mask_data"]["edge_theta_laminar"] is True
    assert d["edge_mask_data"]["M_theta_checks"] is True
    assert len(d["settled_cases_no_new_point"]) >= 5
    assert "No new universal spectral point" in d["verdict"]


def test_declared_pairs_and_cyclotomic():
    d = RESULTS["checks"][6]["data"]
    assert d["n_pairs"] == 6
    pairs = d["pairs"]
    assert pairs["Delta_4_vs_M_2"]["rank_product"] == 64
    assert pairs["OA_plus_vs_OA_minus"]["rank_product"] == 2 ** 20
    assert pairs["T1_m1_vs_T2_m1"]["rank_product"] == 2 ** 16
    assert pairs["T1_m2_vs_T2_m2"]["rank_product"] == 2 ** 40
    assert pairs["Twisted_Z2xZ2_pair"]["rank_product"] == 2 ** 18
    for row in pairs.values():
        assert row["blind_to_F_tilde"] is True
        assert row.get("M_theta_equals_2_pow_exponent") is True or \
            row.get("rank_product_equals_20_times_2_pow18") is True
    assert pairs["D4_vs_Q8"]["rank_product"] == 5242880
    assert pairs["D4_vs_Q8"]["rank_product_equals_20_times_2_pow18"] is True
    assert 5242880 == 20 * 2 ** 18
    uc = d["local_unitary_invariance_certificate"]
    assert uc["H2_unitary_over_Qsqrt2i"] is True
    assert uc["H2_squares_to_identity"] is True
    assert uc["SWAP_unitary_over_Qi"] is True
    for name in ("S_1_5", "Q_12_13", "W_4", "U_2^4"):
        assert uc["cut_gram_similarity_under_H4"][name]["all_hold"] is True
    # independent recomputation of the cyclotomic certificates
    H = core.hadamard2_qsqrt2i()
    assert core.is_unitary_qsqrt2i(H)
    assert core.is_unitary_qi(core.swap2_qi())
    maps = [H, H, H, H]
    for T in (core.s_p_integer(), core.q_int_tensor(), core.w4(),
              core.unit4(2)):
        for m in core.canonical_masks(4):
            assert core.cut_gram_similarity_holds(T, maps, m)


def test_determinant_slack():
    d = RESULTS["checks"][7]["data"]
    assert d["c_1"]["S_1_5"] == "1/625"
    assert d["c_1"]["Q_12_13"] == "64/28561"
    assert d["256_c_1_lt_1"]["S_1_5"] is True
    assert d["256_c_1_lt_1"]["Q_12_13"] is True
    ls, lq = d["ladder_S"], d["ladder_Q"]
    assert len(ls) == 3 and len(lq) == 3
    assert ls[0]["eps_n"] == "256/625"
    assert lq[0]["eps_n"] == "16384/28561"
    for row in ls + lq:
        assert row["eps_n_lt_1"] is True
        assert row["c_n_times_d_pow_d_equals_eps_n"] is True
        assert row["Delta_lower_bound_positive"] is True
    # independent recomputation
    cS = core.det_bound_constant(core.s_p_integer(), 3)
    cQ = core.det_bound_constant(core.q_int_tensor(), 3)
    for c1 in (cS, cQ):
        assert 256 * c1 < 1
        for n in (1, 2):
            eps = core.slack(256 * c1, n)
            assert 0 < eps < 1
            assert core.pinsker_delta_lower(n, eps) > 0
    ln2_partial = sum(F(2, (2 * k + 1) * 3 ** (2 * k + 1))
                      for k in range(4))
    assert ln2_partial > F(2, 3)
    assert d["ln2_bracket"]["partial_sum_k0_to_3"] == str(ln2_partial)
    assert d["ln2_bracket"]["ln2_gt_2_over_3"] is True


def test_open_ledger():
    d = RESULTS["checks"][8]["data"]
    items = d["items"]
    assert len(items) == 11
    assert all(it["status"] == "open" for it in items)
    assert [it["id"] for it in items] == [f"OPEN-{i}" for i in range(1, 12)]
    assert len(d["negative_findings_preserved"]) >= 4
