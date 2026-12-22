"""Build, validate, and serialize the Round-8 lane X1 global adversarial audit."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from . import (
    claim_ingest,
    matrix,
    target_a_audit,
    target_b_audit,
    target_c_audit,
)

LANE = "round8_global_adv"
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE_FILES = (
    "__init__.py",
    "claim_ingest.py",
    "core.py",
    "target_a_audit.py",
    "target_b_audit.py",
    "target_c_audit.py",
    "matrix.py",
    "run_all.py",
)


def build_results() -> dict[str, Any]:
    target_a = {
        "additive_baseline": target_a_audit.additive_baseline_audit(),
        "dyadic_scope": target_a_audit.dyadic_scope_audit(),
        "support_vs_query": target_a_audit.support_vs_query_audit(),
        "boundary_encoding": target_a_audit.boundary_encoding_audit(),
    }
    target_b = {
        "rule110_basics": target_b_audit.rule110_basics_audit(),
        "periodic_collapse": target_b_audit.periodic_collapse_audit(),
        "boundary_wrap": target_b_audit.boundary_wrap_audit(),
        "hardness_model": target_b_audit.hardness_model_audit(),
        "finite_ring_extrapolation": target_b_audit.finite_ring_extrapolation_audit(),
    }
    target_c = {
        "clock_accounting": target_c_audit.clock_accounting_audit(),
        "feedback_ambiguity": target_c_audit.feedback_ambiguity_audit(),
        "replacement_classes": target_c_audit.replacement_classes_audit(),
        "partial_observation_quotients": target_c_audit.partial_observation_quotients_audit(),
    }
    results: dict[str, Any] = {
        "lane": LANE,
        "round": 8,
        "role": "global adversarial red-team of frontier targets A, B, C",
        "scope": {
            "exact_arithmetic_only": True,
            "targets": {
                "A": "arbitrary-SLP additive/affine prediction definitions, dyadic scope, support-vs-query, boundary/encoding",
                "B": "Rule-110 orbit/conjugacy, periodic collapse, ring wrap, H1/model/uniformity pitfalls, documentation conflicts",
                "C": "clock accounting, feedback well-definedness, partial-observation/DC feedback counterexamples, replacement cost vectors, bounded quotient congruence",
            },
            "claims_arriving_note": "claim snapshot reads experiments/round8_*/claims.tsv and sources/round8_*.tsv in this worktree",
        },
        "target_a": target_a,
        "target_b": target_b,
        "target_c": target_c,
        "claim_snapshot": claim_ingest.self_claims_summary(HERE),
    }
    results["pass_refute_matrix"] = matrix.build_matrix(results)
    return results


def validate(results: dict[str, Any]) -> None:
    assert results["lane"] == LANE and results["round"] == 8
    # ---------------- Track A ----------------
    A = results["target_a"]
    ab = A["additive_baseline"]
    assert ab["linear_rules"] == [0, 60, 90, 102, 150, 170, 204, 240]
    assert len(ab["affine_rules"]) == 16
    assert ab["ring_formula"]["checks"] == 9072
    assert ab["ring_formula"]["mismatches"] == []
    assert ab["wide_support_mismatches"] == []
    assert all(row["equals_T_plus_1"] for row in ab["rule90_blowup"])
    assert [row["support"] for row in ab["rule150_support"][:6]] == [3, 5, 11, 21, 43, 85]
    assert all(not row["equals_2_pow_popcount"] for row in ab["rule150_support"])
    coll = {row["rule"]: row for row in ab["ring_collisions_N8_T8"]}
    for r in (0, 60, 90, 102):
        assert coll[r]["is_zero_map"] and not coll[r]["is_identity_map"]
    for r in (150, 170, 204, 240):
        assert coll[r]["is_identity_map"]
    assert [row["min_nilpotence_exponent"] for row in ab["rule90_nilpotence"]] == [1, 1, 2, 4, 8]
    huge = {(row["rule"], row["T_numeric"]): row for row in ab["huge_binary_time_ring4"]}
    assert huge[(90, str(1 << 20))]["is_zero_map"]
    assert huge[(150, str(1 << 20))]["is_identity_map"]
    assert huge[(90, str((1 << 20) - 1))]["is_zero_map"]
    assert huge[(150, str((1 << 20) - 1))]["is_zero_map"] is False

    dy = A["dyadic_scope"]
    assert dy["smallest_nondyadic"]["nodes"] == 3
    assert dy["smallest_nondyadic"]["scope"]["dyadic"] is False
    assert dy["smallest_nondyadic"]["scope"]["first_unequal_split"] == {
        "node": 2,
        "left_length": 2,
        "right_length": 1,
    }
    assert dy["unbalanced_power_of_two_length"]["length"] == 4
    assert dy["unbalanced_power_of_two_length"]["scope"]["root_length_power_of_two"] is True
    assert dy["unbalanced_power_of_two_length"]["scope"]["dyadic"] is False
    assert all(c["matches"] for c in dy["unbalanced_power_of_two_length"]["prediction_checks"])
    bbs = dy["balanced_builder_scope"]
    assert bbs["dyadic_true_count"] == 276 and bbs["dyadic_false_nonpow2_count"] == 232
    assert dy["free_terminal_off_by_one"]["max_length_condition"] == 256
    assert dy["unused_symbol_audit"]["length"] == 2
    assert dy["unused_symbol_audit"]["tight"] is False
    assert all(row["program_bits_exceeds_g"] for row in dy["program_bits_rows"])
    assert all(row["is_tight_length"] and row["access_visits"] == row["g"] for row in dy["program_bits_rows"])
    assert dy["large_doubling_chain"]["expansion_refused"] is True

    sq = A["support_vs_query"]
    assert sq["periodic_collapse"]["checks"] == 3360
    assert sq["periodic_collapse"]["mismatch_count"] == 0
    qw = sq["periodic_slp_witness"]
    assert qw["g"] == 10 and qw["N"] == 192 and qw["T"] == 63
    assert all(row["matches"] for row in qw["queries"] if "matches" in row)
    assert all(row["all_cells_match_periodic_reduction"] for row in qw["queries"] if "all_cells_match_periodic_reduction" in row)
    cw = sq["constant_row_witness"]
    assert cw["g"] == 7 and cw["N"] == 64 and cw["wide_support_rule90"] == 64
    assert cw["direct_output_all_zero"] and cw["query_zero_across_T"]

    bd = A["boundary_encoding"]
    ob = bd["open_boundary_naive_truncation"]
    assert ob["checks"] == 28560
    # Independently reproduces the Round-7 adversarial open-boundary mismatch count.
    assert ob["full_cap_mismatch_count"] == 4602
    assert ob["first_counterexample"] == {
        "rule": 90,
        "N": 2,
        "T": 2,
        "row": [1, 0],
        "want": [1, 0],
        "got": [0, 0],
    }
    assert bd["boundary_model_difference"]["rule15_open_ne_infinite"] is True
    tb = bd["three_boundary_witness_rule90_N2_T2"]
    assert tb["ring_open_differ"] and not tb["open_infinite_equal"]
    te = bd["binary_time_encoding"]
    assert te["T_binary_bits"] == 21 and te["unary_T_length"] == 1 << 20
    assert te["rule90_zero"] and te["rule150_identity"]
    assert all(row["constant_for_T_ge_1"] for row in bd["rule_as_input_toy"]["constant_rule_rows"])

    # ---------------- Track B ----------------
    B = results["target_b"]
    rb = B["rule110_basics"]
    assert rb["truth_table"] == [0, 1, 1, 1, 0, 1, 1, 0]
    assert rb["degree"] == 3 and rb["affine"] is False
    assert rb["left_permutive"] is False and rb["right_permutive"] is False
    assert rb["orbit_110"] == [110, 124, 137, 193]
    assert rb["orbit_30"] == [30, 86, 135, 149]
    assert rb["orbits_disjoint"] is True
    assert rb["conjugacy"]["checks"] == 960 and rb["conjugacy"]["mismatch_count"] == 0
    assert (rb["ether"]["rule110_preperiod"], rb["ether"]["rule110_period"]) == (0, 7)
    assert (rb["ether"]["rule30_preperiod"], rb["ether"]["rule30_period"]) == (51, 1428)
    assert rb["ether"]["rule110_shift_one_step"] == 4

    pc = B["periodic_collapse"]
    assert pc["periodic_collapse"]["checks"] == 2160
    assert pc["periodic_collapse"]["mismatch_count"] == 0
    assert all(row["within_bound"] for row in pc["rule110_small_period_cycles"])
    assert pc["ether_huge_T"]["matches"] is True
    assert pc["periodic_slp_witness"]["matches"] is True
    assert pc["block_seed_slp_witness"]["matches_expected_expansion"] is True

    bw = B["boundary_wrap"]
    mw = bw["minimal_wrap_counterexample"]
    assert mw["rule"] == 110 and mw["N"] == 1 and mw["T"] == 1
    assert mw["ring"] == [0] and mw["open_fixed_zero"] == [1] and mw["ring_differs"]
    assert bw["window_lemma_no_wrap"]["checks"] == 3104
    assert bw["window_lemma_no_wrap"]["mismatch_count"] == 0
    counts = {(r["N"], r["T"]): r for r in bw["ring_vs_boundary_counts"]}
    assert counts[(1, 1)]["ring_vs_line_differences"] == 1
    assert counts[(3, 2)]["ring_vs_line_differences"] == 6

    hm = B["hardness_model"]
    assert hm["cone_formula"]["checks"] == 56 and hm["cone_formula"]["mismatches"] == []
    assert hm["uniformity_toy"]["one_state_matches_layered"] is False
    assert hm["uniformity_toy"]["two_layer_one_state_min_stationary_states"] == 2
    assert all(row["poly_in_n"] for row in hm["h1_scaling_arithmetic"])
    assert len(hm["documentation_conflicts"]) == 3
    assert all(part["status"] == "unverified_by_X1" for part in hm["h1_parts_status"])
    assert hm["theorem_L_status"].startswith("implication proved")

    fr = B["finite_ring_extrapolation"]
    assert fr["local_cone_T1_constant_rules"] == [0, 255]
    assert fr["local_cone_T2_constant_rules"] == [0, 8, 64, 239, 253, 255]
    assert fr["local_T2_count"] == 6
    rows = {r["N"]: r for r in fr["ring_T2_rows"]}
    assert rows[3]["rules_count"] == 64
    assert rows[4]["extras_over_local_six"] == [90, 128, 165, 254]
    assert rows[5]["extras_over_local_six"] == [128, 254]
    for n in (6, 7, 8):
        assert rows[n]["rules_count"] == 6 and not rows[n]["extras_over_local_six"]
    assert fr["unqualified_six_rule_claim_fails_small_rings"] is True
    assert fr["holds_for_N_ge_6"] is True

    # ---------------- Track C ----------------
    C = results["target_c"]
    ca = C["clock_accounting"]
    assert [p["min_states"] for p in ca["delay_chain_profiles"]] == [1, 1, 3, 3]
    assert [p["min_bits"] for p in ca["delay_chain_profiles"]] == [0, 0, 2, 2]
    assert [p["min_states"] for p in ca["initial_mode_profiles"]] == [1, 3]
    assert [p["min_bits"] for p in ca["initial_mode_profiles"]] == [0, 2]
    assert ca["one_state_replacement"]["valid_T2"] is True
    assert ca["one_state_replacement"]["valid_T3"] is False
    assert ca["bit_ceiling"]["discrepancy_pairs_count"] == 36
    assert ca["bit_ceiling"]["max_overhead"] == 1
    assert ca["bit_ceiling"]["first_discrepancy"] == {
        "q": 3,
        "T": 5,
        "joint_bits": 4,
        "separate_bits": 5,
        "overhead": 1,
    }
    assert [r["T"] for r in ca["clock_source_rows"] if r["bit_discrepancy"]] == [1, 2, 4, 8]
    assert all(r["acyclic_endpoint_quiescent"] for r in ca["clock_source_rows"])
    assert all(
        r["acyclic_trace_language_exact"]
        and r["cyclic_language_up_to_T_exact"]
        and r["holding_language_up_to_T_exact"]
        for r in ca["clock_source_rows"]
    )
    assert all(r["min_product_ge_T"] == r["T"] for r in ca["product_split_rows"])
    assert all(r["min_separate_bits_ge_T"] == r["one_sided_bits"] for r in ca["product_split_rows"])

    fb = C["feedback_ambiguity"]
    assert fb["one_state_boolean_feedback"]["histogram"] == {"0": 2, "1": 12, "2": 2}
    ts = fb["two_state_boolean_feedback"]
    assert ts["machine_count"] == 256 and ts["pair_count"] == 65536
    assert ts["well_defined_all_state_pairs"] == 28672
    assert ts["some_state_pair_zero_solutions"] == 24064
    assert ts["some_state_pair_two_solutions"] == 24064
    assert ts["well_defined_from_initial_reachable"] == 40224
    assert ts["max_output_fixed_points"] == 2
    assert fb["handshake"]["instantaneous_fixed_point_count"] == 2
    assert fb["handshake"]["asynchronous_deadlock"] is True
    assert fb["hidden_output_feedback"]["closed_loop_traces_differ"] is True
    assert fb["hidden_output_feedback"]["closed_loop_visible_traces"] == {
        "M1_z": [1, 1, 1, 1],
        "M2_z": [0, 0, 0, 0],
    }
    assert fb["input_restriction_feedback"]["traces_differ"] is True
    assert fb["free_dc_refinement_feedback"]["open_loop_replacement_compatible"] is True
    assert fb["free_dc_refinement_feedback"]["closed_loop_traces_differ"] is True
    assert fb["free_dc_refinement_feedback"]["closed_loop_observed_traces"]["R"] == [
        "None",
        0,
        0,
        0,
    ]

    rc = C["replacement_classes"]
    s3 = rc["s3"]
    assert s3["compatible_pairs"] == [[0, 0], [0, 1], [0, 2], [1, 1], [2, 2]]
    assert s3["incompatible_pairs"] == [[1, 2]]
    assert s3["min_closed_cover_size"] == 2
    assert s3["min_closed_covers"] == [[[0, 1], [0, 2]]]
    assert s3["min_partition_quotient_size"] == 3
    assert s3["min_full_interface_quotient_size"] == 3
    assert s3["replacement"]["valid"] is True
    assert s3["replacement"]["reachable_states"] == 2 and s3["replacement"]["persistent_bits"] == 1
    assert rc["s3b_feedback"]["cover_closed_on_both_inputs"] is True
    assert rc["s3b_feedback"]["from_initial_state_0"]["differ"] is True
    qw = rc["quiescence_cost_witness"]
    assert qw["partial_quiescent"]["entries"] == 0 and qw["total_silent"]["entries"] == 2
    assert qw["observed_trace_language_equal_at_all_finite_horizons"] is True
    assert len(rc["chain_cost_vectors"]) == 6

    po = C["partial_observation_quotients"]
    assert po["machine_count"] == 260
    summaries = {row["obs_map"]: row for row in po["observation_summaries"]}
    assert summaries["identity"]["equivalence_classes"] == 148
    assert summaries["identity"]["two_state_machines_reducing_to_one_state_behavior"] == 112
    assert summaries["identity"]["context_count"] == 260
    assert summaries["constant0"]["equivalence_classes"] == 1
    assert summaries["constant0"]["two_state_machines_reducing_to_one_state_behavior"] == 256
    assert po["causal_feedback_congruence"]["runs"] == 33782
    assert po["causal_feedback_congruence"]["mismatch_count"] == 0

    # ---------------- Claim snapshot and matrix ----------------
    snap = results["claim_snapshot"]
    assert snap["row_count"] >= 25
    assert snap["path"] == "experiments/round8_global_adv/claims.tsv"
    assert snap["claim_ids"] and len(snap["claim_ids"]) == snap["row_count"]
    assert snap["header"][0] == "id"
    mat = results["pass_refute_matrix"]
    ids = [row["id"] for row in mat]
    assert len(ids) == len(set(ids))
    assert len(mat) >= 25
    for row in mat:
        assert row["verdict"] in matrix.VERDICTS
        for key in ("claim", "strongest_objection", "minimal_witness", "evidence", "ledger_status", "target"):
            assert row[key], f"empty {key} in {row['id']}"
    verdicts = {row["id"]: row["verdict"] for row in mat}
    assert verdicts["X1-A3"] == "refute"
    assert verdicts["X1-A4"] == "refute"
    assert verdicts["X1-A8"] == "unverified"
    assert verdicts["X1-B2"] == "refute"
    assert verdicts["X1-B3"] == "conditional"
    assert verdicts["X1-B8"] == "refute"
    assert verdicts["X1-C3"] == "refute"
    assert verdicts["X1-C4"] == "refute"
    assert verdicts["X1-C5"] == "refute"
    assert verdicts["X1-C7"] == "pass"
    assert verdicts["X1-C9"] == "unverified"
    assert verdicts["X1-X3"] == "refute"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_outputs(results: dict[str, Any]) -> dict[str, Any]:
    results_path = HERE / "results.json"
    results_path.write_text(json.dumps(results, indent=1, sort_keys=True) + "\n")
    manifest = {
        "lane": LANE,
        "round": 8,
        "results_file": "results.json",
        "results_sha256": sha256(results_path),
        "source_sha256": {
            name: sha256(HERE / name) for name in SOURCE_FILES if (HERE / name).exists()
        },
        "claim_snapshot": {
            "path": results["claim_snapshot"]["path"],
            "row_count": results["claim_snapshot"]["row_count"],
            "sha256": results["claim_snapshot"]["sha256"],
        },
        "validation": "passed",
    }
    (HERE / "manifest.json").write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")
    return manifest


def main() -> int:
    results = build_results()
    validate(results)
    manifest = write_outputs(results)
    mat = results["pass_refute_matrix"]
    counts = {v: sum(1 for r in mat if r["verdict"] == v) for v in sorted(matrix.VERDICTS)}
    print(
        "round8_global_adv: validation passed;",
        f"matrix rows={len(mat)} verdicts={counts};",
        f"results_sha256={manifest['results_sha256'][:16]}...",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
