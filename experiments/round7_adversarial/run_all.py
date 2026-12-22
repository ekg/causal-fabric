"""Build and validate the Round-7 lane-9 adversarial audit certificates."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from . import clockfree_audit, hardness_audit, nonlinear_audit, slp_audit

LANE = "round7_adversarial"
HERE = Path(__file__).resolve().parent
SOURCE_FILES = (
    "__init__.py",
    "core.py",
    "clockfree_audit.py",
    "slp_audit.py",
    "nonlinear_audit.py",
    "hardness_audit.py",
    "external_audit.py",
    "run_all.py",
)


def build_results() -> dict[str, Any]:
    clockfree_named = clockfree_audit.named_witnesses()
    phase_resource = clockfree_audit.phase_resource_table(12)
    ceiling = clockfree_audit.cycle_ceiling_discrepancy(12, 12)
    recovery = clockfree_audit.explicit_clock_recovery_table(12)
    expansion = clockfree_audit.expansion_exhaustive_audit()
    feedback = clockfree_audit.feedback_fixed_point_audit()
    handshake = clockfree_audit.handshake_fixed_points_and_async()
    blocking = clockfree_audit.blocking_quiescence_audit()
    clock_sources = clockfree_audit.clock_source_minimality_audit(8)
    bus_composition = clockfree_audit.bus_composition_audit()

    slp_encoding = slp_audit.slp_encoding_audit(8)
    additive = slp_audit.additive_formula_audit()
    huge_time = slp_audit.huge_binary_time_audit()
    frobenius_slp = slp_audit.frobenius_slp_query_audit()
    cone = slp_audit.causal_cone_audit()
    cone_all_rules = slp_audit.causal_cone_all_rules_audit()
    closed_forms = slp_audit.closed_form_and_support_audit()
    boundary_model = slp_audit.boundary_model_audit()

    nonlinear_perm = nonlinear_audit.permutivity_table()
    additive_rings = nonlinear_audit.additive_ring_audit()
    ring_dynamics = nonlinear_audit.ring_dynamics_audit()
    parity = nonlinear_audit.parity_conservation_audit()
    symmetries = nonlinear_audit.symmetry_transforms()
    key_rules = nonlinear_audit.key_rule_screen()

    # Full 256-rule histogram only (the detailed row lists are summarized).
    degree_hist: dict[str, int] = {}
    essential_hist: dict[str, int] = {}
    for r in range(256):
        d = str(nonlinear_audit.algebraic_degree(r))
        degree_hist[d] = degree_hist.get(d, 0) + 1
        key = str(tuple(int(x) for x in nonlinear_audit.essential_variables(r)))
        essential_hist[key] = essential_hist.get(key, 0) + 1

    hardness = hardness_audit.all_hardness_audits()

    results: dict[str, Any] = {
        "lane": LANE,
        "round": 7,
        "scope": {
            "clockfree": "definitions, explicit-clock recovery, blocking/quiescence, initial-state/horizon loopholes",
            "slp": "encoding bounds, exact random access, additive Frobenius/ring/open-boundary, non-dyadic T, binary T",
            "nonlinear_hardness": "256-rule structural screen, ring permutation/nilpotence, symmetry classes, reduction/encoding pitfalls",
            "exact_arithmetic_only": True,
        },
        "clockfree": {
            "named_witnesses": clockfree_named,
            "phase_resource": phase_resource,
            "cycle_ceiling_discrepancy": ceiling,
            "explicit_clock_recovery": recovery,
            "expansion_exhaustive": expansion,
            "boolean_feedback": feedback,
            "handshake_fixed_points_async": handshake,
            "blocking_quiescence": blocking,
            "clock_source_minimality": clock_sources,
            "bus_composition": bus_composition,
        },
        "slp": {
            "encoding": slp_encoding,
            "additive_formula": additive,
            "huge_binary_time": huge_time,
            "frobenius_slp_queries": frobenius_slp,
            "causal_cone": cone,
            "causal_cone_all_rules": cone_all_rules,
            "closed_form_and_support": closed_forms,
            "boundary_model": boundary_model,
        },
        "nonlinear": {
            "degree_histogram": degree_hist,
            "essential_variable_histogram": essential_hist,
            "affine_rules": nonlinear_audit.affine_rules(),
            "linear_rules": nonlinear_audit.additive_rules(),
            "permutivity": nonlinear_perm,
            "additive_rings": additive_rings,
            "ring_dynamics": {
                "counts": ring_dynamics["counts"],
                "nilpotent_rules_by_width": ring_dynamics["nilpotent_rules_by_width"],
                "rule90_nilpotent_widths": ring_dynamics["rule90_nilpotent_widths"],
                "rule150_nilpotent_widths": ring_dynamics["rule150_nilpotent_widths"],
            },
            "parity_conservation": parity,
            "symmetry_classes": symmetries,
            "key_rules": key_rules,
            "monotone_rules": [r for r in range(256) if nonlinear_audit.is_monotone_rule(r)],
            "unate_count": sum(1 for r in range(256) if nonlinear_audit.is_unate_rule(r)),
            "self_dual_rules": [r for r in range(256) if nonlinear_audit.is_self_dual_rule(r)],
            "zero_preserving_count": sum(1 for r in range(256) if nonlinear_audit.rule_bit(r, 0, 0, 0) == 0),
            "one_preserving_count": sum(1 for r in range(256) if nonlinear_audit.rule_bit(r, 1, 1, 1) == 1),
            "decision_tree_depth_histogram": {
                str(d): sum(1 for r in range(256) if nonlinear_audit.decision_tree_depth(r) == d) for d in (0, 1, 2, 3)
            },
            "depth2_all3_essential": [
                r for r in range(256) if nonlinear_audit.decision_tree_depth(r) == 2 and all(nonlinear_audit.essential_variables(r))
            ],
            "spatial_constancy": nonlinear_audit.spatial_constancy_audit(),
        },
        "hardness": hardness,
    }
    return results


def validate(results: dict[str, Any]) -> None:
    cf = results["clockfree"]
    named = cf["named_witnesses"]
    rfi = named["repeat_first_input"]
    assert rfi["q_t"] == [1, 2, 1]
    assert rfi["layered_bits"] == 1 and rfi["clique_lower_bound"] == 3
    assert rfi["expanded_valid"] and rfi["clocked_region_valid"]
    assert rfi["time_invariant_bits"] == 2
    delay = named["delay_chain_horizons"]
    assert [r["horizon"] for r in delay] == [1, 2, 3, 4]
    assert [r["min_states"] for r in delay] == [1, 1, 3, 3]
    assert [r["min_bits"] for r in delay] == [0, 0, 2, 2]
    assert named["one_state_replacement_valid_T2"] is True
    assert named["one_state_replacement_valid_T3"] is False
    im = named["initial_mode_horizons"]
    assert im[0]["clique_lower_bound"] == 1 and im[1]["clique_lower_bound"] == 3
    assert im[0]["min_bits"] == 0 and im[1]["min_bits"] == 2
    assert im[0]["one_state_valid"] is True and im[1]["one_state_valid"] is False

    pr = cf["phase_resource"]["rows"]
    assert len(pr) == 12
    for row in pr:
        T = row["T"]
        assert row["layered_bits"] == 0
        assert row["max_incompatible_clique"] == T
        assert row["time_invariant_states"] == T
        assert row["time_invariant_bits"] == (0 if T == 1 else (T - 1).bit_length())
        assert row["min_product_states"] == T
        assert row["split_meets_ceil_log_T"] is True

    ceil = cf["cycle_ceiling_discrepancy"]
    assert ceil["separate_never_below_joint"] is True
    assert ceil["max_overhead"] == 1
    assert ceil["first_discrepancy"] == {
        "q": 3,
        "T": 5,
        "joint_bits": 4,
        "separate_bits": 5,
        "overhead": 1,
    }

    rec = cf["explicit_clock_recovery"]["rows"]
    assert len(rec) == 12
    for row in rec:
        T = row["T"]
        assert row["free_clock_bits"] == 0
        assert row["state_carried_states"] == T
        assert row["state_carried_bits"] == (0 if T == 1 else (T - 1).bit_length())
        assert row["state_carried_valid"] and row["clocked_region_valid"]
        assert row["clocked_region_states"] == 1
        assert row["clock_generator_states"] == T
        assert row["clock_generator_bits"] == (0 if T == 1 else (T - 1).bit_length())
        assert row["clocked_region_table_entries"] == T

    exp = cf["expansion_exhaustive"]
    assert exp["all_ok"] is True
    assert [a["machines_checked"] for a in exp["audits"]] == [48, 48, 48, 768, 768]
    assert all(a["state_carried_invalid"] == 0 for a in exp["audits"])
    assert all(a["explicit_clock_invalid"] == 0 for a in exp["audits"])

    assert cf["boolean_feedback"]["solution_count_histogram"] == {0: 2, 1: 12, 2: 2}
    hs = cf["handshake_fixed_points_async"]
    assert hs["synchronous_fixed_point_count"] == 1
    assert hs["asynchronous_enabled_from_silence"] == 0
    assert hs["asynchronous_deadlock"] is True
    bq = cf["blocking_quiescence"]
    assert bq["finite_meaningful_outputs_identical"] is True
    diff_words = [p["word"] for p in bq["probe_words_with_semantics_difference"]]
    assert [1] in diff_words and [1, 0, 1] in diff_words
    split = bq["quiescence_definition_split"]
    assert split["state_count_both"] == 1
    assert split["partial_no_enabled_events_entries"] == 0
    assert split["total_absorbing_constant_output_entries"] == 2
    assert split["partial_output_trace_T2"] == []
    assert split["total_output_trace_T2"] == [0, 0]
    cs = cf["clock_source_minimality"]
    assert cs["first_discrepancy_T"] == 1
    assert cs["discrepancy_T_values"] == [1, 2, 4, 8]
    for row in cs["rows"]:
        assert row["acyclic_language_exact"] and row["acyclic_endpoint_quiescent"]
        assert row["cyclic_language_up_to_T_exact"]
        assert row["holding_language_up_to_T_exact"]
    bc = cf["bus_composition"]
    assert bc["processes"] == 85 and bc["checks"] == 21675
    assert bc["all_ok"] is True and bc["mismatches"] == []

    sl = results["slp"]
    enc = sl["encoding"]
    assert enc["program_bits_not_bounded_by_g"] is True
    assert enc["exhaustive_access"]["grammars"] == 440
    assert enc["exhaustive_access"]["checks"] == 1062
    assert enc["exhaustive_access"]["mismatches"] == []
    assert enc["large_doubling_chain"]["length"] == 1 << 19
    assert tuple(enc["large_doubling_chain"]["first_access"]) == (1, 20)
    assert tuple(enc["large_doubling_chain"]["last_access"]) == (1, 20)
    assert enc["large_doubling_chain"]["expansion_refused"] is True
    assert enc["left_fold_vs_dyadic"]["same_expansion"] is True
    assert enc["left_fold_vs_dyadic"]["visits_below_node_count"] is True
    assert enc["unused_rule_audit"]["total_g_bound_not_tight"] is True

    add = sl["additive_formula"]
    assert add["additive_rules"] == [0, 60, 90, 102, 150, 170, 204, 240]
    assert add["exhaustive"]["checks"] == 53040
    assert add["exhaustive"]["mismatches"] == []
    assert add["wide_structured"]["checks"] == 5720
    assert add["wide_structured"]["mismatches"] == []
    open_naive = add["open_boundary_naive_truncation"]
    assert open_naive["mismatch_count"] > 0
    first_open = open_naive["first_counterexample"]
    assert first_open["rule"] == 90 and first_open["N"] == 2 and first_open["T"] == 2
    assert first_open["x"] == 1 and first_open["want"] == 1 and first_open["got"] == 0
    collision = {r["rule"]: r for r in add["ring_collision_at_N8_T8"]}
    assert collision[90]["coefficient_map"] == [] and collision[90]["is_zero_map"]
    assert collision[60]["coefficient_map"] == [] and collision[60]["is_zero_map"]
    assert collision[102]["coefficient_map"] == [] and collision[102]["is_zero_map"]
    assert collision[150]["coefficient_map"] == [0] and collision[150]["is_identity_map"]
    for r in (170, 204, 240):
        assert collision[r]["coefficient_map"] == [0] and collision[r]["is_identity_map"]
    support_rows = add["rule90_all_ones_T_support"]
    assert len(support_rows) == 12
    for row in support_rows:
        assert row["equals_2_pow_L"] and row["equals_T_plus_1"]

    ht = sl["huge_binary_time"]
    assert ht["mismatches"] == []
    assert len(ht["rows"]) == 160
    # Rule 90 on width 4 at T=2^20 is the zero map.
    ex = [r for r in ht["rows"] if r["rule"] == 90 and r["N"] == 4 and r["T"] == str(1 << 20)]
    assert len(ex) == 1 and ex[0]["support"] == 0
    ex150 = [r for r in ht["rows"] if r["rule"] == 150 and r["N"] == 4 and r["T"] == str(1 << 20)]
    assert ex150[0]["coefficients"] == [0]

    fslp = sl["frobenius_slp_queries"]
    assert all(r["mismatches"] == 0 for r in fslp["rows"])
    assert fslp["rows"][-1]["base_access_queries"] == 32
    assert fslp["rows"][-1]["positions"]["i0"]["total_visits"] == 352
    assert all(r["equals_2_pow_L"] for r in fslp["support_scaling"])
    assert fslp["support_scaling"][-1]["support"] == 1024
    gaps = fslp["sparse_gap_rows"]
    assert [r["support"] for r in gaps] == [8, 8, 16]
    assert all(r["described_as_affine_progression"] is False for r in gaps)
    assert sl["causal_cone"]["all_ok"] is True
    assert len(sl["causal_cone"]["rows"]) == 56
    assert sl["causal_cone_all_rules"]["all_ok"] is True
    assert sl["causal_cone_all_rules"]["rows_checked"] == 21504
    cfs = sl["closed_form_and_support"]
    assert cfs["closed_form"]["mismatches"] == []
    assert cfs["closed_form"]["checks"] == 225918
    assert cfs["rule128_not_nilpotent"] is True
    assert cfs["dense_support_family"]["all_60_90_102_T_plus_1"] is True
    assert cfs["dense_support_family"]["all_rule150_match"] is True
    bm = sl["boundary_model"]
    assert bm["not_same_boundary"] is True
    assert bm["first_difference"] == {"T": 2, "open_fixed_zero": 1, "infinite_zero_bg": 0}

    nl = results["nonlinear"]
    assert nl["degree_histogram"] == {"0": 2, "1": 14, "2": 112, "3": 128}
    assert nl["affine_rules"] == [0, 15, 51, 60, 85, 90, 102, 105, 150, 153, 165, 170, 195, 204, 240, 255]
    assert nl["linear_rules"] == [0, 60, 90, 102, 150, 170, 204, 240]
    pm = nl["permutivity"]
    assert pm["counts_by_width"] == {"3": 36, "4": 8, "5": 16, "6": 6, "7": 16, "8": 8}
    assert pm["bijective_all_widths"] == [15, 51, 85, 170, 204, 240]
    assert pm["lp_rp_cp_counts"] == [16, 16, 16]
    assert pm["both_left_right"] == [90, 105, 150, 165]
    assert pm["union_count"] == 38
    assert pm["nontrivial_all_widths_bijective"] == []
    assert pm["rule30_bijective_widths"] == []
    ar = nl["additive_rings"]
    assert ar["criterion_mismatches"] == []
    r90 = {r["N"]: r["min_nilpotence_exponent"] for r in ar["rule90_power_of_two_widths"]}
    assert r90 == {1: 1, 2: 1, 4: 2, 8: 4, 16: 8}
    assert ar["rule150_nilpotent_pairs"] == []
    rd = nl["ring_dynamics"]
    assert rd["counts"] == {"5": 8, "6": 3}
    assert rd["nilpotent_rules_by_width"]["5"] == [0, 8, 22, 32, 54, 64, 110, 124]
    assert rd["nilpotent_rules_by_width"]["6"] == [0, 8, 64]
    assert rd["rule90_nilpotent_widths"] == []
    assert rd["rule150_nilpotent_widths"] == []
    assert nl["parity_conservation"]["conserving_rules"] == [132, 150, 170, 184, 204, 222, 226, 240]
    sym = nl["symmetry_classes"]
    assert sym["standard_88_classes"] is True
    assert sym["summary"]["M,G"]["orbit_count"] == 88
    assert sym["summary"]["M,G"]["size_histogram"] == {1: 8, 2: 36, 4: 44}
    assert sym["rule30_orbit_MG"] == [30, 86, 135, 149]
    assert sym["rule110_orbit_MG"] == [110, 124, 137, 193]
    kr = {r["rule"]: r for r in nl["key_rules"]["rules"]}
    assert kr[30]["degree"] == 2 and kr[30]["left_permutive"] is True
    assert kr[110]["degree"] == 3 and not kr[110]["left_permutive"]
    assert kr[128]["truth"] == [0, 0, 0, 0, 0, 0, 0, 1]
    assert len(nl["monotone_rules"]) == 20
    assert nl["unate_count"] == 104
    assert len(nl["self_dual_rules"]) == 16
    assert nl["zero_preserving_count"] == 128
    assert nl["one_preserving_count"] == 128
    assert nl["decision_tree_depth_histogram"] == {"0": 2, "1": 6, "2": 54, "3": 194}
    assert len(nl["depth2_all3_essential"]) == 24
    sc = nl["spatial_constancy"]
    assert sc["exactly_six_local_by_T2"] is True
    assert sc["local_constant_maps_by_T"]["2"]["all"] == [0, 8, 64, 239, 253, 255]
    assert sc["small_ring_counterexamples"]["N4_extra"] == [90, 128, 165, 254]
    assert sc["small_ring_counterexamples"]["N5_extra"] == [128, 254]
    assert sc["small_ring_counterexamples"]["N6_extra"] == []

    hd = results["hardness"]
    toy = hd["rule_as_answer_toy"]
    assert toy["rule_table_bits"] == 8
    assert toy["constant_rule_rows"][0]["always_zero_for_T_ge_1"] is True
    assert toy["constant_rule_rows"][1]["always_one_for_T_ge_1"] is True
    assert toy["T0_input_independent_of_rule"] is True
    assert hd["time_encoding"]["example"]["binary_bits"] == 21
    assert hd["time_encoding"]["example"]["ring_frobenius_coeffs_rule90"] == []
    assert hd["uniformity_toy"]["single_constant_machine_matches_both"] is False
    assert hd["predictive_rule_boundary"]["rules_30_110"][0]["degree"] == 2
    assert hd["predictive_rule_boundary"]["rules_30_110"][1]["degree"] == 3


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_outputs(results: dict[str, Any]) -> dict[str, Any]:
    results_path = HERE / "results.json"
    results_path.write_text(json.dumps(results, indent=1, sort_keys=True) + "\n")
    manifest = {
        "lane": LANE,
        "round": 7,
        "results_file": "results.json",
        "results_sha256": sha256(results_path),
        "source_sha256": {
            name: sha256(HERE / name) for name in SOURCE_FILES if (HERE / name).exists()
        },
        "external_spot_checks_sha256": (
            sha256(HERE / "external_spot_checks.json")
            if (HERE / "external_spot_checks.json").exists()
            else None
        ),
        "validation": "passed",
    }
    (HERE / "manifest.json").write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")
    return manifest


def main() -> int:
    results = build_results()
    validate(results)
    manifest = write_outputs(results)
    print(
        "round7_adversarial: validation passed;",
        f"manifest results_sha256={manifest['results_sha256'][:16]}...",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
