"""Tests for Round 7 lane 9 independent adversarial audit."""

from __future__ import annotations

import json
from pathlib import Path

from experiments.round7_adversarial import (
    clockfree_audit,
    core,
    hardness_audit,
    nonlinear_audit,
    run_all,
    slp_audit,
)

ROOT = Path(__file__).resolve().parents[1] / "experiments" / "round7_adversarial"


def test_phase_chain_witnesses_and_horizon_loopholes():
    named = clockfree_audit.named_witnesses()
    rfi = named["repeat_first_input"]
    assert rfi["q_t"] == [1, 2, 1]
    assert rfi["layered_bits"] == 1 and rfi["time_invariant_bits"] == 2
    assert rfi["clique_lower_bound"] == 3
    assert rfi["expanded_valid"] and rfi["clocked_region_valid"]
    delay = named["delay_chain_horizons"]
    assert [r["min_states"] for r in delay] == [1, 1, 3, 3]
    assert [r["min_bits"] for r in delay] == [0, 0, 2, 2]
    assert named["one_state_replacement_valid_T2"] is True
    assert named["one_state_replacement_valid_T3"] is False
    im = named["initial_mode_horizons"]
    assert im[0]["clique_lower_bound"] == 1 and im[1]["clique_lower_bound"] == 3
    assert im[0]["one_state_valid"] is True and im[1]["one_state_valid"] is False
    rows = clockfree_audit.phase_resource_table(8)["rows"]
    assert all(row["max_incompatible_clique"] == row["T"] for row in rows)
    assert all(row["min_product_states"] == row["T"] for row in rows)
    assert all(row["layered_bits"] == 0 for row in rows)


def test_clock_source_minimality_convention_split():
    cs = clockfree_audit.clock_source_minimality_audit(8)
    assert cs["first_discrepancy_T"] == 1
    assert cs["discrepancy_T_values"] == [1, 2, 4, 8]
    for row in cs["rows"]:
        assert row["acyclic_language_exact"] and row["acyclic_endpoint_quiescent"]
        assert row["acyclic_T_plus_1_states"] == row["T"] + 1
        assert row["cyclic_T_states"] == row["T"]
        assert row["cyclic_language_up_to_T_exact"]
        assert row["holding_language_up_to_T_exact"]
        assert row["T_plus_1_vs_T_bit_discrepancy"] == (
            core.ceil_log2(row["T"] + 1) != core.ceil_log2(row["T"])
        )


def test_explicit_clock_recovery_ceiling_and_exhaustive_expansions():
    ceiling = clockfree_audit.cycle_ceiling_discrepancy(12, 12)
    assert ceiling["separate_never_below_joint"] is True
    assert ceiling["max_overhead"] == 1
    assert ceiling["first_discrepancy"] == {
        "q": 3,
        "T": 5,
        "joint_bits": 4,
        "separate_bits": 5,
        "overhead": 1,
    }
    rec = clockfree_audit.explicit_clock_recovery_table(6)["rows"]
    assert [r["state_carried_states"] for r in rec] == [1, 2, 3, 4, 5, 6]
    assert all(r["state_carried_valid"] and r["clocked_region_valid"] for r in rec)
    assert all(r["clocked_region_states"] == 1 for r in rec)
    exp = clockfree_audit.expansion_exhaustive_audit()
    assert exp["all_ok"] is True
    assert [a["machines_checked"] for a in exp["audits"]] == [48, 48, 48, 768, 768]


def test_bus_composition_feedback_blocking_quiescence():
    bus = clockfree_audit.bus_composition_audit(max_len=2)
    assert bus["processes"] == 85
    assert bus["checks"] == 3 * 85 * 85
    assert bus["all_ok"] is True and bus["mismatches"] == []
    fb = clockfree_audit.feedback_fixed_point_audit()
    assert fb["solution_count_histogram"] == {0: 2, 1: 12, 2: 2}
    hs = clockfree_audit.handshake_fixed_points_and_async()
    assert hs["synchronous_fixed_point_count"] == 1
    assert hs["asynchronous_enabled_from_silence"] == 0
    assert hs["asynchronous_deadlock"] is True
    bq = clockfree_audit.blocking_quiescence_audit()
    assert bq["finite_meaningful_outputs_identical"] is True
    diffs = [p["word"] for p in bq["probe_words_with_semantics_difference"]]
    assert [1] in diffs and [1, 0, 1] in diffs
    split = bq["quiescence_definition_split"]
    assert split["state_count_both"] == 1
    assert split["partial_no_enabled_events_entries"] == 0
    assert split["total_absorbing_constant_output_entries"] == 2
    assert split["partial_output_trace_T2"] == []
    assert split["total_output_trace_T2"] == [0, 0]


def test_slp_encoding_maxima_access_and_encoding_bits():
    enc = slp_audit.slp_encoding_audit(8)
    assert enc["program_bits_not_bounded_by_g"] is True
    assert all(r["tight"] for r in enc["max_length_rows"])
    assert all(r["all_visits_eq_g"] for r in enc["max_length_rows"])
    assert all(r["equals_2_pow_g_cat"] for r in enc["free_terminal_off_by_one"])
    assert enc["unused_rule_audit"]["total_g_bound_not_tight"] is True
    ex = enc["exhaustive_access"]
    assert ex["grammars"] == 440 and ex["checks"] == 1062
    assert ex["mismatches"] == []
    chain = enc["large_doubling_chain"]
    assert chain["length"] == 1 << 19
    assert tuple(chain["first_access"]) == (1, 20)
    assert tuple(chain["last_access"]) == (1, 20)
    assert chain["expansion_refused"] is True
    comp = enc["left_fold_vs_dyadic"]
    assert comp["same_expansion"] is True
    assert comp["left_max_visits"] > comp["dyadic_max_visits"]
    assert comp["dyadic_max_visits"] < comp["dyadic_nodes"]


def test_additive_ring_exhaustive_and_open_boundary_failure():
    r = slp_audit.additive_formula_audit()
    assert r["additive_rules"] == [0, 60, 90, 102, 150, 170, 204, 240]
    assert r["exhaustive"]["checks"] == 53040
    assert r["exhaustive"]["mismatches"] == []
    assert r["wide_structured"]["checks"] == 5720
    assert r["wide_structured"]["mismatches"] == []
    naive = r["open_boundary_naive_truncation"]
    assert naive["mismatch_count"] > 0
    first = naive["first_counterexample"]
    assert (first["rule"], first["N"], first["T"], first["x"]) == (90, 2, 2, 1)
    assert (first["want"], first["got"]) == (1, 0)
    coll = {row["rule"]: row for row in r["ring_collision_at_N8_T8"]}
    for rule in (0, 60, 90, 102):
        assert coll[rule]["coefficient_map"] == []
        assert coll[rule]["is_zero_map"] is True
    for rule in (150, 170, 204, 240):
        assert coll[rule]["coefficient_map"] == [0]
        assert coll[rule]["is_identity_map"] is True
    for row in r["rule90_all_ones_T_support"]:
        assert row["equals_2_pow_L"] and row["equals_T_plus_1"]
    bm = slp_audit.boundary_model_audit()
    assert bm["not_same_boundary"] is True
    assert bm["first_difference"] == {"T": 2, "open_fixed_zero": 1, "infinite_zero_bg": 0}


def test_huge_binary_time_ring_exponentiation_and_degenerate_rings():
    ht = slp_audit.huge_binary_time_audit()
    assert ht["mismatches"] == []
    assert len(ht["rows"]) == 160
    ex90 = [r for r in ht["rows"] if r["rule"] == 90 and r["N"] == 4 and r["T"] == str(1 << 20)]
    assert len(ex90) == 1 and ex90[0]["support"] == 0
    ex150 = [r for r in ht["rows"] if r["rule"] == 150 and r["N"] == 4 and r["T"] == str(1 << 20)]
    assert ex150[0]["coefficients"] == [0]
    # Exhaustive ring verification already includes N=1,2 and T=0 non-dyadic cases.
    assert core.frobenius_offsets(90, 0) == {0: 1}
    assert core.frobenius_offsets(90, 5) == {-5: 1, -3: 1, 3: 1, 5: 1}


def test_frobenius_support_scaling_and_closed_forms():
    f = slp_audit.frobenius_slp_query_audit()
    assert all(r["mismatches"] == 0 for r in f["rows"])
    assert f["rows"][-1]["base_access_queries"] == 32
    assert f["rows"][-1]["positions"]["i0"]["total_visits"] == 352
    assert f["support_scaling"][-1]["L"] == 10
    assert f["support_scaling"][-1]["support"] == 1 << 10
    assert f["support_scaling"][-1]["equals_2_pow_L"] is True
    assert [r["support"] for r in f["sparse_gap_rows"]] == [8, 8, 16]
    assert all(r["described_as_affine_progression"] is False for r in f["sparse_gap_rows"])
    cf = slp_audit.closed_form_and_support_audit()
    assert cf["closed_form"]["mismatches"] == []
    assert cf["closed_form"]["checks"] == 225918
    assert cf["rule128_not_nilpotent"] is True
    assert cf["dense_support_family"]["all_60_90_102_T_plus_1"] is True
    assert cf["dense_support_family"]["all_rule150_match"] is True
    assert cf["dense_support_family"]["rule150_expected_sequence"][-1] == 1365


def test_causal_cone_counts_all_rules_and_formula():
    focus = slp_audit.causal_cone_audit()
    assert focus["all_ok"] is True
    assert len(focus["rows"]) == 56
    all_rules = slp_audit.causal_cone_all_rules_audit()
    assert all_rules["all_ok"] is True
    assert all_rules["mismatches"] == []
    assert all_rules["rows_checked"] == 21504


def test_nonlinear_screen_permutivity_degree_and_orbits():
    screen = nonlinear_audit.full_screen()
    assert screen["degree_histogram"] == {"0": 2, "1": 14, "2": 112, "3": 128}
    assert screen["affine_count"] == 16 and screen["linear_count"] == 8
    pm = screen["permutivity"]
    assert pm["counts_by_width"] == {"3": 36, "4": 8, "5": 16, "6": 6, "7": 16, "8": 8}
    assert pm["bijective_all_widths"] == [15, 51, 85, 170, 204, 240]
    assert pm["lp_rp_cp_counts"] == [16, 16, 16]
    assert pm["both_left_right"] == [90, 105, 150, 165]
    assert pm["nontrivial_all_widths_bijective"] == []
    sym = screen["symmetry_classes"]
    assert sym["standard_88_classes"] is True
    assert sym["rule30_orbit_MG"] == [30, 86, 135, 149]
    assert sym["rule110_orbit_MG"] == [110, 124, 137, 193]
    assert sym["summary"]["M,G"] == {"orbit_count": 88, "size_histogram": {1: 8, 2: 36, 4: 44}}
    assert len(screen["monotone_rules"]) == 20
    assert screen["unate_count"] == 104
    assert len(screen["self_dual_rules"]) == 16
    assert screen["decision_tree_depth_histogram"] == {"0": 2, "1": 6, "2": 54, "3": 194}
    assert len(screen["depth2_all3_essential"]) == 24
    sc = screen["spatial_constancy"]
    assert sc["exactly_six_local_by_T2"] is True
    assert sc["small_ring_counterexamples"] == {
        "N4_extra": [90, 128, 165, 254],
        "N5_extra": [128, 254],
        "N6_extra": [],
    }


def test_additive_ring_gcd_nilpotence_and_ring_dynamics():
    ar = nonlinear_audit.additive_ring_audit()
    assert ar["criterion_mismatches"] == []
    r90 = {r["N"]: r["min_nilpotence_exponent"] for r in ar["rule90_power_of_two_widths"]}
    assert r90 == {1: 1, 2: 1, 4: 2, 8: 4, 16: 8}
    assert ar["rule150_nilpotent_pairs"] == []
    dyn = nonlinear_audit.ring_dynamics_audit()
    assert dyn["counts"] == {"5": 8, "6": 3}
    assert dyn["nilpotent_rules_by_width"]["5"] == [0, 8, 22, 32, 54, 64, 110, 124]
    assert dyn["nilpotent_rules_by_width"]["6"] == [0, 8, 64]
    assert dyn["rule90_nilpotent_widths"] == [] and dyn["rule150_nilpotent_widths"] == []
    par = nonlinear_audit.parity_conservation_audit()
    assert par["conserving_rules"] == [132, 150, 170, 184, 204, 222, 226, 240]


def test_hardness_fixed_rule_time_encoding_uniformity_pitfalls():
    h = hardness_audit.all_hardness_audits()
    toy = h["rule_as_answer_toy"]
    assert toy["rule_table_bits"] == 8 and toy["rule_table_values"] == 256
    assert toy["constant_rule_rows"][0]["always_zero_for_T_ge_1"] is True
    assert toy["constant_rule_rows"][1]["always_one_for_T_ge_1"] is True
    assert toy["T0_input_independent_of_rule"] is True
    te = h["time_encoding"]["example"]
    assert te["binary_bits"] == 21 and te["numeric_T"] == 1 << 20
    assert te["ring_frobenius_coeffs_rule90"] == []
    uni = h["uniformity_toy"]
    assert uni["single_constant_machine_matches_both"] is False
    pb = h["predictive_rule_boundary"]["rules_30_110"]
    assert pb[0]["rule"] == 30 and pb[0]["degree"] == 2 and pb[0]["left_permutive"] is True
    assert pb[1]["rule"] == 110 and pb[1]["degree"] == 3 and pb[1]["left_permutive"] is False
    assert h["predictive_rule_boundary"]["parameter_accounting"][0]["bits_if_variable_ECA"] == 8


def test_run_all_builds_and_validates_certificates():
    results = run_all.build_results()
    run_all.validate(results)
    assert results["lane"] == "round7_adversarial"
    assert results["round"] == 7
    manifest = json.loads((ROOT / "manifest.json").read_text())
    assert manifest["lane"] == "round7_adversarial"
    data = json.loads((ROOT / "results.json").read_text())
    assert data["lane"] == "round7_adversarial"
    assert manifest["results_sha256"] != ""
    # Recompute the results hash from the committed manifest check.
    import hashlib

    assert hashlib.sha256((ROOT / "results.json").read_bytes()).hexdigest() == manifest["results_sha256"]


def test_external_spot_checks_schema_and_hashes():
    path = ROOT / "external_spot_checks.json"
    if not path.exists():
        return
    data = json.loads(path.read_text())
    assert data["audit_lane"] == "round7_adversarial"
    assert data["snapshot_note"]
    hashes = data["sibling_snapshot"]
    assert hashes
    assert any(record["files"] for record in hashes.values())
    for lane, record in hashes.items():
        assert "files" in record
        assert all(len(h) == 64 for h in record["files"].values())
    assert data["spot_check_results"]
