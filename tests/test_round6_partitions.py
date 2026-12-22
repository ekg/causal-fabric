"""Deterministic tests for Round 6 lane 4 (general-k port partitions)."""

from __future__ import annotations

import json
import math
from pathlib import Path

from experiments.round6_partitions import exhaustive, tensors, theory

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "experiments" / "round6_partitions" / "data" / "results.json"
R5B_RESULTS = ROOT / "experiments" / "r5b_partition" / "data" / "results.json"


def test_combinatorial_bounds_and_cp_formulas_match_bruteforce():
    check = theory.combinatorial_lemma_checks(max_n=9)
    assert check["all_ok"] is True
    assert check["max_mismatches"] == 0
    assert check["sum_mismatches"] == 0
    # Closed-form values used by the theorem.
    assert theory.simple_cut_minimax_exponent(4, 3) == 2
    assert theory.simple_cut_minimax_exponent(3, 3) == 1
    assert theory.simple_cut_minimax_exponent(9, 3) == 2
    assert theory.simple_cut_minimax_exponent(10, 4) == 3
    assert theory.simple_cut_minimax_exponent(12, 5) == 3
    assert theory.simple_sum_bound_exponent(5, 2) == 2
    assert theory.simple_sum_bound_exponent(5, 3) == 4
    assert theory.simple_sum_bound_exponent(3, 3) == 3
    assert theory.cp_universal_upper(2) == 2
    assert theory.cp_universal_upper(3) == 8
    assert theory.cp_universal_upper(4) == 32
    assert theory.cp_generic_lower(4, 3) == 4
    assert theory.cp_generic_lower(6, 3) == 4
    assert theory.cp_generic_lower(12, 4) == 8


def test_graph_partition_formulas_star_complete_path():
    panel = theory.graph_formula_panel(max_n=7)
    assert panel["all_ok"] is True
    assert panel["checks"] == 63
    assert panel["mismatches"] == []
    # Spot values from the general formulas.
    assert theory.star_graph_optimum(5, 3) == 2
    assert theory.complete_graph_optimum(4, 3) == 4
    assert theory.complete_graph_optimum(6, 4) == 8
    assert theory.complete_graph_optimum(9, 3) == 14
    assert theory.path_graph_optimum(5, 3) == 2
    assert theory.path_graph_optimum(5, 2) == 1
    # Product of four EPR pairs: group each edge with a party -> cut 0.
    matching = [(0, 1), (2, 3), (4, 5), (6, 7)]
    exact, _ = theory.exhaustive_graph_optimum(8, matching, 4)
    assert exact == 0


def test_bell_product_graph_tensor_exact_rational_cut_rank_formula():
    cert = tensors.graph_tensor_rational_cut_certificates()
    assert cert["all_ok"] is True
    star = cert["cases"]["star_K14"]
    k4 = cert["cases"]["complete_K4"]
    assert star["support_entries"] == 16
    assert k4["support_entries"] == 64
    assert star["all_ok"] is True and k4["all_ok"] is True
    # Star K1,4: cut of center singleton has size 4 -> rank 16.
    assert star["checks"]["1"]["cut_size"] == 4
    assert star["checks"]["1"]["exact_rank_q"] == 16
    # K4: each 2+2 cut has 4 crossing edges -> rank 16.
    assert k4["checks"]["3"]["cut_size"] == 4
    assert k4["checks"]["3"]["exact_rank_q"] == 16


def test_explicit_rational_tensor_mask5804_attains_uniform_bound():
    cert = tensors.mask5804_rational_certificate()
    assert cert["full_cut_maximal_for_4qubits"] is True
    assert cert["cut_ranks_by_popcount"] == {"1": [2], "2": [4], "3": [2]}
    assert cert["min_max_cut_rank_by_k"] == {"2": 2, "3": 4, "4": 2}
    # m(4,2)=1, m(4,3)=2, m(4,4)=1 -> ranks 2,4,2 and bits 1,2,1.
    for k in ("2", "3", "4"):
        m = theory.simple_cut_minimax_exponent(4, int(k))
        assert cert["min_max_cut_rank_by_k"][k] == 2 ** m
        assert cert["log2_min_max_cut_rank_display"][k] == float(m)
    # Any 3-block partition has a pair block with cut rank 4 -> CP rank >= 4.
    assert cert["cp_lower_bound_k3"] == 4


def test_exhaustive_n3_gf2_partition_costs():
    out = exhaustive.exhaustive_n3_gf2_partition_costs()
    assert out["num_tensors"] == 256
    assert out["cut_min_distributions"] == {
        "2": {0: 1, 1: 81, 2: 174},
        "3": {0: 1, 1: 27, 2: 228},
    }
    assert out["cp_min_distributions"] == {
        "2": {0: 1, 1: 81, 2: 174},
        "3": {0: 1, 1: 27, 2: 162, 3: 66},
    }
    assert out["max_cut_min"] == {"2": 2, "3": 2}
    assert out["max_cp_min"] == {"2": 2, "3": 3}
    assert out["same_complete_cut_function_ghz3_w3"] is True
    ghz = out["named"]["ghz3"]
    w = out["named"]["w3"]
    assert ghz["complete_cut_function_all_two"] is True
    assert w["complete_cut_function_all_two"] is True
    assert ghz["cp_min"] == {"2": 2, "3": 2}
    assert w["cp_min"] == {"2": 2, "3": 3}


def test_exhaustive_n4_gf2_cut_min_and_field_gap():
    out = exhaustive.exhaustive_n4_gf2_partition_costs()
    assert out["num_tensors"] == 1 << 16
    assert out["cut_min_distributions"] == {
        "2": {0: 1, 1: 2601, 2: 62934},
        "3": {0: 1, 1: 405, 2: 15666, 3: 49464},
        "4": {0: 1, 1: 81, 2: 65454},
    }
    assert out["max_cut_min"] == {"2": 2, "3": 3, "4": 2}
    # Universal m(4,3) bound is rank <= 4; no GF(2) 4-qubit tensor has all
    # three 2|2 cuts rank 4, so the exact GF(2) maximum is 3.
    assert out["count_all_three_pair_cuts_rank4_gf2"] == 0
    assert 2 ** theory.simple_cut_minimax_exponent(4, 3) == 4
    # Rational mask 5804 attains the tight value 4 over Q.
    assert tensors.mask5804_rational_certificate()["min_max_cut_rank_by_k"]["3"] == 4


def test_exhaustive_n4_gf2_cp_min_and_joint_separation():
    out = exhaustive.exhaustive_n4_gf2_partition_costs()
    assert out["cp_min_distributions"] == {
        "2": {0: 1, 1: 2601, 2: 62934},
        "3": {0: 1, 1: 405, 2: 13860, 3: 51270},
        "4": {
            0: 1, 1: 81, 2: 2268, 3: 21744,
            4: 37530, 5: 3888, 6: 24,
        },
    }
    assert out["max_cp_min"] == {"2": 2, "3": 3, "4": 6}
    assert out["joint_k3_cutmin_cpmin"] == {
        "0,0": 1,
        "1,1": 405,
        "2,2": 13860,
        "2,3": 1806,
        "3,3": 49464,
    }
    assert out["ghz4_w4_same_complete_cut_function"] is True
    ghz = out["named"]["ghz4"]
    w = out["named"]["w4"]
    assert ghz["cut_min"] == {"2": 2, "3": 2, "4": 2}
    assert w["cut_min"] == {"2": 2, "3": 2, "4": 2}
    assert ghz["cp_min"] == {"2": 2, "3": 2, "4": 2}
    assert w["cp_min"] == {"2": 2, "3": 3, "4": 4}
    assert set(ghz["pair_merged_gf2_ranks"].values()) == {2}
    assert set(w["pair_merged_gf2_ranks"].values()) == {3}
    assert out["named"]["rank6_all_cut_2"]["cp_min"]["4"] == 6


def test_ghz_w_family_cut_profiles_and_w5_exact_rank():
    fam = tensors.ghz_w_cut_family_checks(max_n=5)
    assert fam["all_ok"] is True
    for n in range(2, 6):
        row = fam["by_n"][str(n)]
        assert row["cut_function_equal"] is True
        assert row["all_cut_ranks_equal_two"] is True
        assert set(row["canonical_cut_vector"]) == {2}
        assert row["num_cuts_checked"] == (1 << n) - 2
    w4 = tensors.w4_ghz4_named_certificate()
    assert w4["same_complete_cut_function"] is True
    assert w4["w4"]["R2_min"] == 2
    assert w4["w4"]["R3_min"] == 3
    assert w4["w4"]["R4"] == 4
    assert w4["ghz4"]["R3_min"] == 2
    assert w4["ghz4"]["R4"] == 2
    w5 = tensors.w5_gf2_cp_rank_certificate()
    assert w5["rank_le_4"] is False
    assert w5["exact_cp_rank_gf2"] == 5
    assert w5["num_rank1_terms"] == 3 ** 5


def test_transducer_port_count_consistency_with_r5b():
    # r5b N=9,t=3 cell ports: 9 ports local dim 4 (two qubits per cell), k=3.
    # m(9,3)=2, bound = 2 * log2(4) = 4 bits, matching r5b exact min max s=4.
    assert theory.simple_cut_minimax_exponent(9, 3) == 2
    assert 2 * math.log2(4) == 4.0
    # r5b N=9,t=3 individual qubit ports: n=18, k=3, local dim 2.
    # m(18,3)=2, bound = 2 bits, matching r5b exact min max lambda=2.
    assert theory.simple_cut_minimax_exponent(18, 3) == 2
    assert 2 * math.log2(2) == 2.0
    data = json.loads(R5B_RESULTS.read_text())["results"]
    summary = data["collapse_bounds_summary"]
    assert summary["N9_t3_cell_3block_min_max_s"] == {"90": 4, "102": 4}
    assert summary["N9_t3_unrestricted_qubit_3block_min_max_lambda"] == {
        "90": 2, "102": 2,
    }


def test_results_json_schema_and_consistency():
    payload = json.loads(RESULTS.read_text())
    meta = payload["metadata"]
    data = payload["results"]
    assert meta["schema"] == "round6-partitions-lane4-v1"
    assert meta["generated_by"] == "experiments.round6_partitions.run_checks"
    assert len(meta["code_sha256"]) == 5
    assert data["combinatorial_lemmas"]["all_ok"] is True
    assert data["graph_formula_panel"]["all_ok"] is True
    assert data["rational_certificates"]["mask5804_full_cut_tensor"][
        "full_cut_maximal_for_4qubits"
    ] is True
    assert data["rational_certificates"]["graph_tensor_cut_rank_formula"][
        "all_ok"
    ] is True
    assert data["w5_gf2_cp_rank"]["exact_cp_rank_gf2"] == 5
    assert data["summary"] == {
        "cp_rank_unrestricted_saturates_simple_invariant": False,
        "cut_log_rank_unrestricted_saturates_simple_invariant": True,
        "gf2_n4_k3_exact_max_min_max_cut_rank": 3,
        "prescribed_size_cut_partition_hard_via_bell_graph_tensor": True,
        "q_n4_k3_explicit_min_max_cut_rank": 4,
        "uniform_qubit_k3_tight_bound_for_n_ge_4_bits": 2.0,
    }
