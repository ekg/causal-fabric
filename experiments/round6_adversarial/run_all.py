"""Run the Round-6 lane-10 adversarial audit and write results.json."""

from __future__ import annotations

import dataclasses
import json
import sys
import time
from fractions import Fraction
from pathlib import Path
from typing import Any

from . import (
    approx_cascade_audit,
    causal_generator_audit,
    feedback_partial_audit,
    library_audit,
    linear_grammar_audit,
    partition_audit,
    predictor_audit,
    query_bounds_audit,
    time_invariant_audit,
)

ROOT = Path(__file__).resolve().parent


def jsonable(x: Any) -> Any:
    if isinstance(x, Fraction):
        return f"{x.numerator}/{x.denominator}" if x.denominator != 1 else str(x.numerator)
    if dataclasses.is_dataclass(x) and not isinstance(x, type):
        return str(x)
    if isinstance(x, dict):
        return {str(k): jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [jsonable(v) for v in x]
    if isinstance(x, (set, frozenset)):
        return sorted((jsonable(v) for v in x), key=repr)
    if isinstance(x, (int, float, str, bool)) or x is None:
        return x
    return str(x)


def build_results() -> dict[str, Any]:
    t0 = time.time()
    results: dict[str, Any] = {
        "lane": "round6_adversarial",
        "generated_unix": int(time.time()),
        "time_invariant_vs_layered": {
            "exhaustive_depth2": time_invariant_audit.exhaustive_depth2_audit(),
            "phase_chain": time_invariant_audit.phase_chain_audit(3),
            "obdd_streaming_relation": time_invariant_audit.obdd_streaming_relation_audit(),
            "minimal_t2_trees": time_invariant_audit.t2_separation_table(),
        },
        "feedback_partial_chain": feedback_partial_audit.feedback_partial_audit(),
        "predictors": predictor_audit.predictor_audit(),
        "port_partitions": partition_audit.partition_audit(),
        "linear_grammar": linear_grammar_audit.linear_grammar_audit(),
        "query_bounds": query_bounds_audit.query_bounds_audit(),
        "library_hardness": library_audit.library_audit(),
        "approx_cascade": approx_cascade_audit.approx_cascade_audit(),
        "causal_generator": causal_generator_audit.causal_generator_audit(),
    }
    results["runtime_seconds"] = round(time.time() - t0, 3)
    return results


def validate(results: dict[str, Any]) -> None:
    # Target 1
    ti = results["time_invariant_vs_layered"]
    ex = ti["exhaustive_depth2"]
    assert ex["trees"] == 64
    assert sum(ex["combos"].values()) == 64
    assert ex["inequalities_maxq_le_ti_le_sumq"] is True
    assert ex["brute_machine_mismatches"] == []
    assert ex["depth1_gap"] == 0
    assert ex["combos"].get("layered_1_ti_2", 0) == 12
    assert ex["combos"].get("layered_2_ti_3", 0) == 24
    pc = ti["phase_chain"]
    assert all(r["candidate_valid"] and r["no_smaller_machine_checked"] for r in pc["rows"])
    assert pc["T6_formula_check"]["candidate_valid"] is True
    ob = ti["obdd_streaming_relation"]
    assert ob["obdd_total_nodes_not_equal_ti"] is True
    assert ob["obdd_width_not_equal_ti"] is True

    # Target 2
    fb = results["feedback_partial_chain"]
    h2 = fb["partial_observation"]["two_state_hidden_output"]
    assert h2["replacement_1state_check"]["ok"] is True
    assert h2["min_closed_cover"]["states"] == 1
    assert h2["full_interface_quotient_states"] == 2
    s3 = fb["partial_observation"]["three_state_nonpartition"]
    assert s3["replacement_2state_check"]["ok"] is True
    assert s3["min_closed_cover"]["states"] == 2
    assert s3["min_partition_congruence"]["states"] == 3
    assert s3["strict_cover_beats_partition"] is True
    fbf = fb["feedback_full_observation"]
    assert fbf["one_state_replacement"]["validity"]["ok"] is True
    assert fbf["per_time_alphabet_full_cartesian"] is True
    assert fbf["realized_language_non_cartesian"] is True
    assert fbf["unrestricted_full_interface_quotient_states"] == 2
    assert fbf["cartesian_per_time_bound_1state_valid_T2"] == []
    assert fbf["cartesian_per_time_bound_1state_valid_T1"]
    assert fbf["trace_restricted_language_1state_valid"] is True
    hs = fb["feedback_partial_hidden_steering"]
    assert hs["candidate_counts"]["k0=1,k1=1"]["prescribed_valid"] == 4
    assert hs["candidate_counts"]["k0=1,k1=1"]["coupled_valid"] == 0
    assert sum(
        v["coupled_valid"] for k, v in hs["candidate_counts"].items() if k != "k0=1,k1=1"
    ) > 0
    assert hs["prescribed_persistent_bits"] == 0
    assert hs["coupled_persistent_bits"] == 1

    # Target 3
    pr = results["predictors"]
    assert pr["delay_and_syntax"]["delay_family_no_go"]["witness"]["D_bits"] > 0
    assert pr["delay_and_syntax"]["delay_family_no_go"]["witness"]["Z_bits"] == 0
    strong = pr["delay_and_syntax"]["stronger_same_state_behavior_pair"]
    assert strong["C_arb_differs"] is True
    assert strong["D7_reachable_classes"] == 7
    assert strong["T7_reachable_classes"] == 6
    assert strong["all_seven_states_same_depth5_tree"] is True
    assert strong["same_state_count"] is True
    assert strong["same_reachable_count"] is True
    assert pr["finite_prefix_stabilization"]["violations"] == 0
    lin = pr["linear"]
    assert lin["formula_mismatches"] == 0
    assert lin["exhaustive_n2_systems_checked"] == 3072
    assert lin["strict_ordinary_observability_examples"] > 0
    assert any(r["strict"] for r in lin["rule170_ring3_rows"])

    # Target 4
    pa = results["port_partitions"]
    t3 = pa["three_qubit_exhaustive"]
    assert t3["same_complete_cut_profile"] is True
    assert t3["different_cp_rank"] is True
    assert t3["ghz3"]["cp_rank"] == 2 and t3["w3"]["cp_rank"] == 3
    assert t3["rank_distribution"]["1"] == 27
    g4 = pa["ghz4_w4"]
    assert g4["same_labeled_cut_vector"] is True
    assert g4["ghz4"]["cp_rank"] == 2 and g4["w4"]["cp_rank"] == 4
    bg = pa["bell_graph_k4"]
    assert bg["all_rank_equals_2_to_cut_edges"] is True
    r90 = pa["rule90_102"]["rows"]
    assert r90[0]["matrix_identity_F90_eq_Q_F102_P"] is True
    assert r90[0]["support_map_verified_all_words"] is True
    assert r90[1]["non_dihedral_input_permutation"] is True
    assert r90[1]["dihedral_output_frames"] == []
    assert r90[1]["support_map_verified_all_words"] is True
    assert r90[2]["support_map_verified_all_words"] is True

    # Target 5
    lg = results["linear_grammar"]
    assert lg["frobenius_equality"]["mismatch_count"] == 0
    assert lg["frobenius_equality"]["rules_count"] == 8
    rows = lg["accounting"]["accounting_rows"]
    assert any(r["unrolled_over_factor"] is not None and r["unrolled_over_factor"] > 1 for r in rows)
    qrows = lg["accounting"]["rule90_query_rows"]
    assert any(r["max_row_weight"] == 0 for r in qrows)
    assert any(0 < r["max_row_weight"] < r["w"] for r in qrows)

    # Target 6
    qb = results["query_bounds"]
    assert len(qb["linear_preprocessing_tradeoffs"]) >= 4
    assert all(t["num_subspaces"] > 0 for t in qb["linear_preprocessing_tradeoffs"])
    assert qb["slp_naive_vs_balanced"]["exceeds_expanded_length"] is True
    for tr in qb["linear_preprocessing_tradeoffs"]:
        # Best worst reads cannot increase with storage dimension.
        vals = [r["worst_query_reads"] for r in tr["best_by_dimension"]]
        assert all(vals[i] >= vals[i + 1] for i in range(len(vals) - 1))

    # Target 7
    lib = results["library_hardness"]
    assert lib["thresholds"]["mismatches"] == 0
    assert lib["knapsack"]["crosscheck_matches"] is True
    assert lib["knapsack"]["minimal_greedy_failure"]["ratios_distinct"] is True
    assert lib["set_cover"]["greedy_suboptimal"] is True
    assert lib["weighted_cache"]["uniform_size_mismatches"] == 0
    assert lib["weighted_cache"]["variable_size_belady_counterexample"] is not None
    assert lib["partial_library"]["partial_strictly_best"] is True

    # Target 8
    ap = results["approx_cascade"]
    not_rows = {r["T"]: r for r in ap["not_identity"]["rows"]}
    assert not_rows[2]["joint_trace_tv"] == "1"
    assert all(float(r["final_marginal_tv"]) == 0 for r in not_rows.values())
    mod_rows = {r["T"]: r for r in ap["mod_m_increment"]["rows"]}
    assert mod_rows[4]["worst_trace_hamming"] == 4
    assert mod_rows[4]["expected_hamming"] == "4"
    latch_rows = {r["T"]: r for r in ap["feedback_latch"]["rows"]}
    assert latch_rows[4]["trace_hamming"] == 3
    assert ap["ordering_reversal"]["NOT_approx"]["TV"] == "0"
    assert ap["ordering_reversal"]["zero_const_approx"]["TV"] == "1/2"

    # Target 9
    cg = results["causal_generator"]
    rh = cg["reset_hmm_2_to_3"]
    assert rh["word_law_mismatches"] == 0
    assert rh["C_mu_strictly_less_than_hidden_entropy_exact_rational"] is True
    fam = cg["unbounded_finite_family"]["rows"]
    assert [r["M"] for r in fam] == [3, 4, 5, 6]
    assert all(r["recurrent_causal_states"] == r["M"] for r in fam)
    assert all(r["min_generator_states"] == 2 for r in fam)
    assert all(r["word_law_mismatches"] == 0 for r in fam)
    assert all(r["all_pi_positive"] for r in fam)
    inf = cg["infinite_causal_2state"]
    assert inf["all_posteriors_distinct_across_m"] is True


def main(argv: list[str] | None = None) -> int:
    results = build_results()
    validate(results)
    out = ROOT / "results.json"
    out.write_text(json.dumps(jsonable(results), indent=1, sort_keys=True) + "\n")
    print(f"wrote {out} in {results['runtime_seconds']} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
