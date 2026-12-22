"""Tests for Round-4 lane-8 adversarial replication certificates."""

from __future__ import annotations

import json
from pathlib import Path

from experiments.context4_adversarial import (
    ca_rectangle_audit,
    collapse_audit,
    composition_audit,
    core,
    h2_response_audit,
    partial_audit,
    tensor_audit,
)
from experiments.context4_adversarial.run_all import validate


RESULTS = Path(__file__).resolve().parents[1] / "experiments" / "context4_adversarial" / "results.json"


def test_collapse_scan_and_explicit_failure_boundaries():
    scan = collapse_audit.exhaustive_small_scan()
    assert scan["collapse_violation_count"] == 0
    assert scan["stationary_feasible_table_set_mismatch_count"] == 0
    assert scan["quotient_full_output_cost_violation_count"] > 0
    assert scan["profile_equality_cost_checks"] > 500

    parity = collapse_audit.parity2_parity4_fixture()
    assert all(parity["E_response_equal"].values())
    assert parity["ordinary_full_output_min_states"] == [2, 4]
    assert parity["full_output_quotient_bits"] == [1, 2]

    dist = collapse_audit.not_a_vs_parity_accumulate_distribution()
    assert all(v["equal"] for v in dist["distributions"].values())
    assert dist["pointwise_profile_equal"] is False
    assert [c["states"] for c in dist["stationary_min_cost"]] == [1, 2]

    hidden = collapse_audit.hidden_initial_multi_init_fixture()
    assert hidden["q0_only_response_equal"] is True
    assert hidden["full_Q0_response_equal"] is False
    assert hidden["full_Q0_one_state_search"]["const"]["one_state_valid_count_full_Q0"] == 1
    assert hidden["full_Q0_one_state_search"]["switch"]["one_state_valid_count_full_Q0"] == 0

    changed = collapse_audit.changed_initial_set_fixture()
    assert changed["fixed_initial_response_equal"] is True
    assert changed["fixed_initial_costs"][0]["bits"] == 0
    assert changed["all_initial_costs"][1]["bits"] == 1

    fh = collapse_audit.finite_horizon_vs_stationary_fixture()
    assert fh["horizons"]["T2"]["profiles_equal"] is True
    assert fh["stationary_delay2"] == {"states": 3, "bits": 2}
    assert fh["T3_profiles_equal"] is False


def test_lane2_s3_witness_and_small_exhaustive_counts():
    s3 = partial_audit.s3_audit()
    assert s3["min_closed_cover"]["min_states"] == 2
    assert s3["min_partition_quotient"]["min_states"] == 3
    assert s3["replacement_valid"] is True
    assert s3["bruteforce_one_state"] is False
    assert s3["bruteforce_min_k2"] is True
    assert s3["compatibility"]["1-2"] is False
    assert s3["compatibility"]["0-1"] is True and s3["compatibility"]["0-2"] is True

    ex = partial_audit.exhaustive_n3_one_input_audit()
    assert ex["n3_total_transition_specs"] == 729
    assert ex["n3_strict_gap_specs"] == 6
    assert ex["n3_all_isomorphic_to_S3"] is True
    assert ex["n2_strict_gaps"] == 0


def test_rule56_prescribed_bubble_is_killed_by_coupled_feedback():
    r = partial_audit.rule56_prescribed_bubble_audit()
    assert r["prescribed"]["cover_opt"]["persistent_bits"] == 1
    assert r["prescribed"]["partition_opt"]["persistent_bits"] == 2
    assert r["coupled_valid_replacements_max_class_le_2"] == 0
    assert r["any_coupled_valid"] is None


def test_rule6_ring_witness_reproduced_and_accounting_refuted():
    r = partial_audit.rule6_ring_audit()
    assert r["quotient"]["class_counts"] == [4, 3, 2]
    assert r["quotient"]["persistent_bits"] == 2
    assert r["lane3_replacement_valid"] is True
    assert r["alternative_replacement_valid"] is True
    assert r["alternative_accounting"]["conservative_compressed_iface"] == 31
    assert r["alternative_accounting"]["conservative_compressed_iface"] < r["alternative_accounting"]["full_state_table_bits"]
    assert r["lane3_accounting"]["conservative_compressed_iface"] == 33
    assert r["min_lifting_constant_iface"]["min_lifting_pairs_noninitial"] == 9
    assert r["exact_min_persistent_bits_lower_bound"] == 1


def test_h2_response_matching_and_weak_signature_mismatches():
    scan = h2_response_audit.open_scan(2)
    levels = scan["signature_levels"]
    assert levels["full_indexed"]["cost_mismatch_groups"] == 0
    assert levels["tree_multiset"]["cost_mismatch_groups"] == 0
    # Weak aggregate histogram inequalities: these are model-mismatch witnesses
    # showing that "distribution" must be defined as initial-state-indexed.
    assert levels["joint_stream_response_hist"]["cost_mismatch_groups"] > 0
    assert levels["flat_response_hist"]["cost_mismatch_groups"] > 0
    example = levels["joint_stream_response_hist"]["examples"][0]
    assert len(example["rules"]) == 2
    assert example["profiles"][0]["persistent_bits"] != example["profiles"][1]["persistent_bits"]

    ring = h2_response_audit.ring_scan(2)
    for level in ("full_indexed", "tree_multiset"):
        assert ring["signature_levels"][level]["cost_mismatch_groups"] == 0

    hor = h2_response_audit.horizon_separation_examples()
    assert hor["h1_equal_h2_cost_diff_examples"]
    assert hor["h2_equal_h3_diff_examples"]
    assert hor["h2_equal_h3_diff_examples"][0]["rules"] == [7, 11]


def test_ca_rectangle_witnesses_kill_lane4_nonframe_candidates():
    # Fresh exact checks for lane4's audited non-frame candidates: every pair
    # admits an explicit party-local basis permutation mapping the supports.
    p22, p13 = ca_rectangle_audit.audited_pair_list()
    for a, b in p22:
        sa = core.party_basis_support(a, 2, 2)
        sb = core.party_basis_support(b, 2, 2)
        perms = core.party_local_basis_perm_witness(sa, sb, [16, 16, 4, 4])
        assert perms is not None, (a, b)
        assert core.apply_party_permutations(sa, perms) == sb
    for a, b in p13:
        sa = core.party_basis_support(a, 1, 3)
        sb = core.party_basis_support(b, 1, 3)
        perms = core.party_local_basis_perm_witness(sa, sb, [64, 64, 2, 2])
        assert perms is not None, (a, b)
        assert core.apply_party_permutations(sa, perms) == sb

    # Lane-4 port-audit sample ranks are real, but frame-dependent: a local
    # basis permutation can change individual-port cut ranks.
    assert core.port_cut_rank_for_side_ports(73, 2, 2, [("L", 1), ("R", 1), ("F", 0)]) == 5
    assert core.port_cut_rank_for_side_ports(133, 2, 2, [("L", 1), ("R", 1), ("F", 0)]) == 6
    assert core.port_cut_rank_for_side_ports(5, 1, 3, [("L", 0), ("R", 0)]) == 2
    assert core.port_cut_rank_for_side_ports(20, 1, 3, [("L", 0), ("R", 0)]) == 3

    # Regression: exact seven-cut spectra for 90/150 at (2,2) match.
    s90 = core.seven_spectra(90, 2, 2)
    s150 = core.seven_spectra(150, 2, 2)
    assert core.spectrum_key(s90) == core.spectrum_key(s150)


def test_stored_ca_rectangle_certificate_counts_and_validations():
    data = json.loads(RESULTS.read_text())
    assert data["lane"] == "round4-l8-adversarial"
    ca = data["sections"]["ca_rectangles"]
    assert ca["2x2"]["exact_spectrum_collision_groups"] == 105
    assert ca["2x2"]["exact_spectrum_pairs"] == 220
    assert ca["2x2"]["party_local_perm_audit"]["all_pairs_basis_perm_equiv"] is True
    assert ca["2x2"]["party_local_perm_audit"]["pairs_checked"] == 220
    assert ca["1x3"]["exact_spectrum_collision_groups"] == 26
    assert ca["1x3"]["exact_spectrum_pairs"] == 1964
    assert ca["1x3"]["party_local_perm_audit"]["all_pairs_basis_perm_equiv"] is True
    assert ca["1x3"]["party_local_perm_audit"]["pairs_checked"] == 1964
    for shape in ("2x2", "1x3"):
        assert all(p["basis_perm_equiv"] for p in ca[shape]["audited_pairs"])
        assert all(p["basic_descriptors_equal"] for p in ca[shape]["audited_pairs"])
        assert ca[shape]["port_audit_samples"]


def test_constrained_tensor_audit_and_cheap_attacks():
    r = tensor_audit.run()
    assert r["unrestricted_exhaustive_2x2"]["mismatch_count"] == 0
    assert r["unrestricted_exhaustive_2x2"]["cases"] == 1280
    sc = r["support_scan_2x2"]
    assert sc["cases"] == 20480
    assert sc["strict_gap_cases"] == 72
    assert sc["all_gaps_nullity_zero"] is True
    assert sc["same_target_same_constrained_min"] is True

    diag = r["diagonal_witness"]
    assert diag["gf2_target_rank"] == 1
    assert diag["gf2_lift_rank"] == 1 and diag["gf2_lift_valid"]
    assert diag["gf2_diagonal_min_rank"] == 2
    assert diag["q_diag_rank"] == 2
    assert all(v["gap"] == 0 for v in diag["attacks_collapsing_gap"].values())

    se = r["support_free_entry_3x3"]
    assert se["strict_gap"] and se["constrained_min_rank"] == 2 and se["nullity"] == 1
    assert r["hankel_witness"]["strict_gap"]
    assert r["hankel_witness"]["hankel_min_rank"] == 2

    bell = r["bell_witness"]
    assert bell["local_min_rank"] == 4
    assert bell["product_vector_U_local_min_rank"] == 1
    assert bell["row0_observation_U_Bell_local_min_rank"] == 1

    w = r["w_state_cp_witness"]
    assert w["max_flattening_rank"] == 2
    assert w["cp_rank_gf2"] == 3
    assert w["mps_chain_bond2"]["contraction_matches"] is True
    assert w["attack_port_rebundle_all_parties_unrestricted"] == 2

    orr = r["nonlinear_or"]
    assert orr["linear_obs_min_rank"] == 1
    assert orr["or_full_U_ranks"] == [2, 2, 2, 2, 2, 2]
    assert orr["or_restricted_U_e0_min_rank"] == 1


def test_composition_feedback_audit():
    r = composition_audit.run()
    mw = r["minimal_quotient_witness"]
    assert mw["quotient_cost_region"] == (2, 1)
    assert mw["one_state_valid_coarse"] is True
    assert mw["raw_one_state_valid_count"] == 0
    assert mw["env_behavior_equal_r_r1"] is True
    assert mw["full_interface_behavior_equal_r_r1"] is False
    assert r["one_state_env_scan"] == {"checks": 64, "gap_cases": 0}
    assert r["two_state_env_scan"] == {
        "env_checks": 256,
        "gap_cases": 62,
        "feedback_gap_cases": 50,
        "nonconstant_trace_gap_cases": 18,
    }
    inv = r["full_behavior_quotient_invariance_scan"]
    assert inv["mismatch_count"] == 0
    assert inv["quotient_checks"] > 0


def test_stored_results_validate_with_zero_failures():
    data = json.loads(RESULTS.read_text())
    # validate() accepts tuple/list representations; stored JSON uses lists.
    failures = validate(data)
    assert failures == []
