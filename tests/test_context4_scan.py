"""Tests for lane-4 h>=2 response-matched scan and bounded non-frame search."""

from __future__ import annotations

import json
from pathlib import Path

from experiments.contextual_ca import core as ca_core
from experiments.contextual_tensor import ca_blocks as cb
from experiments.context4_scan import exact as ex
from experiments.context4_scan import h2_scan
from experiments.context4_scan import rect_search

ROOT = Path(__file__).resolve().parents[1]
RESULTS_PATH = ROOT / "experiments" / "context4_scan" / "data" / "results.json"


def load_results():
    return json.loads(RESULTS_PATH.read_text())


def test_exact_spectra_round3_regression():
    s90 = ex.open_seven_spectra(90, 2, 1)
    s150 = ex.open_seven_spectra(150, 2, 1)
    assert ex.open_spectrum_digest(90, 2, 1) == ex.open_spectrum_digest(150, 2, 1)
    ranks = {name: s90[name]["rank"] for name in cb.FOUR_PARTY_CUTS}
    assert ranks == {
        "left_wall": 4,
        "right_wall": 4,
        "bottom": 4,
        "top": 4,
        "left_wall+right_wall": 16,
        "left_wall+bottom": 8,
        "left_wall+top": 8,
    }
    assert s90["bottom"]["charpoly"] == [1, -16, 96, -256, 256]
    assert all(s90[n]["rank"] == s150[n]["rank"] for n in s90)
    ring102 = ex.ring_spacetime_spectra(102, 3, 1)
    ring170 = ex.ring_spacetime_spectra(170, 3, 1)
    for spec in ring102.values():
        assert spec["rank"] == 4
        assert spec["charpoly"] == [1, -8, 24, -32, 16]
    assert ex.ring_spacetime_digest(102, 3, 1) == ex.ring_spacetime_digest(170, 3, 1)


def test_lane2_h2_reproduction_exact():
    res = load_results()
    rep = res["lane2_h2_reproduction"]
    assert rep["checked_entries"] == 3328
    assert rep["mismatches"] == 0
    # Direct spot checks against the stored lane-2 h=2 artifacts.
    open_json = json.loads(
        (ROOT / "experiments/contextual_ca/data/all256_w2h2_ring_scan.json").read_text()
    )
    e = open_json["sections"]["alphabets_default_trace_final"]["alpha_0"]["90"]
    c = h2_scan.open_cost(90, 2, 2, (0,), verify=True)
    assert (c["pb"], c["mcc"], c["cc"], c["method"], c["opt"]) == (
        e["pb"], e["mcc"], e["cc"], e["method"], e["opt"]
    )
    ring_json = json.loads(
        (ROOT / "experiments/contextual_ca/data/all256_closed_ring.json").read_text()
    )
    e2 = ring_json["sections"]["N3_h2"]["final_full"]["150"]
    c2 = h2_scan.closed_ring_cost(150, 3, 2, "none", "full", verify=True)
    assert (c2["pb"], c2["mcc"], c2["cc"]) == (e2["pb"], e2["mcc"], e2["cc"])


def test_goal_a_h2_response_matching_summary():
    res = load_results()
    h2 = res["goal_a_h2"]
    assert h2["coverage"]["open_cut_collision_groups"]["n_collision_groups"] == 105
    assert h2["coverage"]["open_cut_collision_groups"]["n_collision_pairs"] == 220
    assert h2["coverage"]["ring_cut_collision_groups"]["n_collision_groups"] == 25
    assert h2["coverage"]["ring_cut_collision_groups"]["n_collision_pairs"] == 2204
    s = h2["summary"]
    assert s["open_response_histogram_equal_cost_mismatch_classes"] == 0
    assert s["ring_response_histogram_equal_cost_mismatch_classes"] == 0
    assert s["open_predicted_class_count_mismatches"] == 0
    assert s["ring_predicted_class_count_mismatches"] == 0
    assert s["open_pairs_with_any_cost_diff"] > 0
    assert s["ring_pairs_with_any_cost_diff"] > 0
    assert s["open_pairs_cost_diff_with_equal_response_histogram"] == 0
    assert s["ring_pairs_cost_diff_with_equal_response_histogram"] == 0
    # Full response matching is strictly stronger than matching support size.
    assert h2["open_collision_scan"]["pair_stats"][
        "cost_diff_with_equal_response_support_size"
    ] > 0


def test_goal_a_h2_direct_response_and_prediction():
    # Direct response/cost check: response histogram determines total-context
    # class counts exactly on a representative h=2 context.
    ctx = {"kind": "open", "name": "obs[zero:parity_trace+final]"}
    actual = h2_scan.open_cost(90, 2, 2, (0,), "parity", "full", verify=True)
    resp = h2_scan.open_response_descriptor(90, 2, 2, (0,), "parity", "full")
    pred = h2_scan.predict_open_class_counts_from_responses(
        resp["response_functions"], (0,), 2
    )
    assert pred == actual["cc"]
    assert resp["support_size"] == actual["cc"][0]
    # A collision pair at (2,2) with differing costs has differing responses.
    r1 = h2_scan.open_response_descriptor(1, 2, 2, (0,), "left", "full")
    r2 = h2_scan.open_response_descriptor(127, 2, 2, (0,), "left", "full")
    assert r1["histogram_key"] != r2["histogram_key"]
    c1 = h2_scan.open_cost(1, 2, 2, (0,), "left", "full")
    c2 = h2_scan.open_cost(127, 2, 2, (0,), "left", "full")
    assert c1["cc"] != c2["cc"]


def test_goal_a_h3_targeted_summary():
    res = load_results()
    h3 = res["goal_a_targeted_h3"]
    assert h3["coverage"]["open_rules_count"] == 26
    assert h3["coverage"]["open_cut_collision_groups"]["n_collision_pairs"] == 20
    assert h3["coverage"]["ring_cut_collision_groups"]["n_collision_pairs"] == 2620
    s = h3["summary"]
    assert s["open_response_histogram_equal_cost_mismatch_classes"] == 0
    assert s["ring_response_histogram_equal_cost_mismatch_classes"] == 0
    assert s["open_predicted_class_count_mismatches"] == 0
    assert s["ring_predicted_class_count_mismatches"] == 0
    assert s["open_pairs_cost_diff_with_equal_response_histogram"] == 0
    assert s["ring_pairs_cost_diff_with_equal_response_histogram"] == 0
    # Direct h=3 spot check of closed-ring parity classes.
    c = h2_scan.closed_ring_cost(90, 3, 3, "parity", "parity", verify=True)
    assert c["pb"] == 1


def test_goal_b_collision_stats_and_coverage_limited_negative():
    res = load_results()
    b22 = res["goal_b_2x2"]
    b13 = res["goal_b_1x3"]
    assert b22["collision_group_stats"]["n_distinct_spectra"] == 105
    assert b22["collision_group_stats"]["n_collision_pairs"] == 220
    assert b22["pair_stats"]["pairs_exact_spectrum_collision"] == 220
    assert b22["pair_stats"]["pairs_closure_behavior_diff"] == 220
    assert b22["pair_stats"]["pairs_same_conv_composite_diff_not_simple_orbit"] == 12
    assert b13["collision_group_stats"]["n_distinct_spectra"] == 26
    assert b13["collision_group_stats"]["n_collision_pairs"] == 1964
    assert b13["pair_stats"]["pairs_exact_spectrum_collision"] == 1964
    assert b13["pair_stats"]["pairs_closure_behavior_diff"] == 1964
    assert b13["pair_stats"]["pairs_same_conv_composite_diff_not_simple_orbit"] == 363
    # No certified non-frame witness and no unresolved certified candidate.
    assert b22["certified_witness_candidates"] == []
    assert b13["certified_witness_candidates"] == []
    assert b22["unresolved_candidates"] == []
    assert b13["unresolved_candidates"] == []
    # Port battery separated every audited non-frame survivor.
    assert b22["port_audit"] and all(
        not p["port_rank_vectors_equal"] for p in b22["port_audit"]
    )
    assert b13["port_audit"] and all(
        not p["port_rank_vectors_equal"] for p in b13["port_audit"]
    )
    # Exact pair-spectra certificate.
    cert = res["goal_b_pair_spectra_certificates"]
    assert cert["2x2:90/150"]["spectra_equal"] is True
    assert cert["1x3:5/6"]["spectra_equal"] is True
    assert cert["1x3:90/150"]["spectra_equal"] is True


def test_party_basis_permutation_witness_and_negative_search():
    res = load_results()
    # (1,3) pair 5/6 has an explicit verified party-local basis permutation.
    e56 = ex.party_basis_equiv_bounded(5, 6, 1, 3)
    assert e56["equivalent"] is True
    assert e56["reason"] == "explicit_party_local_basis_permutation"
    perms = e56["witness"]["full_perms"]
    sa = cb.party_basis_support(5, 1, 3)
    sb = cb.party_basis_support(6, 1, 3)
    img = {
        (
            perms["0"][t[0]],
            perms["1"][t[1]],
            perms["2"][t[2]],
            perms["3"][t[3]],
        )
        for t in sa
    }
    assert img == set(sb)
    # A bounded exhausted negative: (2,2) pair 73/133 has no party-local basis
    # permutation (small search tree, not a cap hit).
    e73 = ex.party_basis_equiv_bounded(73, 133, 2, 2, node_limit=10000, time_limit=1.0)
    assert e73["equivalent"] is False
    assert e73["reason"] == "exhausted_no_party_local_basis_permutation"
    # And the bounded port-cut battery separates 90/150 at (2,2).
    p90 = ex.port_cut_ranks(90, 2, 2, max_min_side_ports=3)
    p150 = ex.port_cut_ranks(150, 2, 2, max_min_side_ports=3)
    assert p90["covered_bipartitions"] == 298
    assert p90["total_bipartitions_up_to_complement"] == 2047
    assert p90["ranks"] != p150["ranks"]


def test_results_source_hashes_present_and_current():
    res = load_results()
    hashes = res["source_sha256"]
    for rel in [
        "experiments/context4_scan/exact.py",
        "experiments/context4_scan/h2_scan.py",
        "experiments/context4_scan/rect_search.py",
        "experiments/context4_scan/run_checks.py",
    ]:
        assert rel in hashes
        assert hashes[rel] == ex.sha256_file(ROOT / rel)
    assert res["goal_b_2x2"]["coverage"]["three_tangle"].startswith("not_applicable")
