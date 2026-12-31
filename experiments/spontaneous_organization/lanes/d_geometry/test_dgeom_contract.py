"""Contract tests for lane D emergent geometry study (fast, results-backed)."""
from __future__ import annotations

import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from dgeom_core import behavioral_influence_edges, declared_bidirectional_edges
from dgeom_worlds import TOPOLOGIES, build_world, canonical_preparation, neighbors_from_edges

with open(os.path.join(HERE, "data", "results.json")) as fh:
    RESULTS = json.load(fh)
with open(os.path.join(HERE, "data", "verification.json")) as fh:
    VERIFICATION = json.load(fh)


def test_schema_and_all_topologies_present():
    assert RESULTS["schema"] == "d_emergent_geometry_results_v1"
    assert RESULTS["status"] == "unblinded_single_worker_provisional"
    assert set(RESULTS["finite_worlds"]) == {
        "path6", "cycle6", "grid2x3", "star6", "complete6", "K3_3",
        "path8", "cycle8", "grid2x4", "star8", "complete8", "cube_Q3", "wagner_M8",
    }
    assert len(RESULTS["structural_n16"]) == 10
    assert len(RESULTS["structural_n64"]) == 9


def test_matched_budget_formation_invariant():
    for topo, block in RESULTS["finite_worlds"].items():
        assert block["formation"]["min_events_at_budget_5"] == 5, topo
        assert block["formation"]["goal_reachable_at_budget_5"] is True, topo
        assert block["preparation"]["all_preparation_schedule_check"]["all_ok"] is True, topo
    assert RESULTS["preregistered_contrast_outcomes"]["C1_formation_matched"]["passed"] is True


def test_prevention_removal_and_damage_invariance():
    for topo, block in RESULTS["finite_worlds"].items():
        assert block["prevented_single_raw"]["all_single_raw_goal_unreachable"] is True, topo
        assert block["prevented_single_raw"]["all_single_raw_no_non_disrupt_enabled"] is True, topo
        assert block["removed"]["post_equals_initial"] is True, topo
        assert block["removed"]["total_min_from_start"] == 7, topo
        assert block["damage_and_boundary"]["single_all_cost_1"] is True, topo
        assert block["damage_and_boundary"]["double_all_recoverable_within_2"] is True, topo
        assert block["damage_and_boundary"]["triple_scaffold_damage"]["goal_reachable"] is False, topo
    assert RESULTS["preregistered_contrast_outcomes"]["C4_damage_invariance"]["passed"] is True


def test_behavioral_influence_equals_declared_n8():
    for topo in ("cube_Q3", "wagner_M8", "star8", "complete8"):
        prep = canonical_preparation(topo)
        w = build_world(topo, prep["initial"])
        E, _ = behavioral_influence_edges(w, verify_all_reads=False)
        assert E == declared_bidirectional_edges(w), topo
        assert all((v, u) in E for u, v in E), topo


def test_q4_torus_isomorphism_explicit_gray_code():
    gray = {0: 0, 1: 1, 2: 3, 3: 2}
    f = {r * 4 + c: (gray[r] << 2) | gray[c] for r in range(4) for c in range(4)}
    _, E_cube = TOPOLOGIES["cube_Q4"]
    _, E_torus = TOPOLOGIES["torus4x4"]
    mapped = {tuple(sorted((f[u], f[v]))) for u, v in E_torus}
    cube_edges = {tuple(sorted(e)) for e in E_cube}
    assert len(set(f.values())) == 16
    assert mapped == cube_edges
    q4 = RESULTS["structural_n16"]["cube_Q4"]
    t4 = RESULTS["structural_n16"]["torus4x4"]
    assert q4["diameter"] == t4["diameter"] == 4
    assert q4["ball_profiles"] == t4["ball_profiles"]


def test_low_diameter_not_dimension_and_boundary_reversals():
    s64 = RESULTS["structural_n64"]
    assert s64["star64"]["diameter"] == 2
    assert s64["complete64"]["diameter"] == 1
    assert s64["star64"]["ball_profiles"][-1]["mean"] == 64.0
    assert s64["complete64"]["ball_profiles"][1]["mean"] == 64.0
    assert s64["cube_Q6"]["diameter"] == 6 < s64["torus8x8"]["diameter"] == 8
    assert s64["cube_Q6"]["ball_profiles"][2]["mean"] > s64["torus8x8"]["ball_profiles"][2]["mean"]
    assert s64["binary_tree64"]["edge_connectivity_lambda"] == 1
    assert s64["expander64_3regular"]["edge_connectivity_lambda"] == 3
    # partial reversal: expander16 m8 edge boundary 6 > grid 4 but < torus/Q4 8
    c7 = RESULTS["preregistered_contrast_outcomes"]["C7_ordered_vs_nongeometric_boundaries"]
    assert c7["passed"] is False
    assert c7["failed_subclaims"] == ["expander16_m8_edge_gt_torus"]
    assert c7["values"]["expander16_m8"] == [4, 6]
    assert c7["values"]["grid4x4_m8"] == [4, 4]
    assert c7["values"]["torus4x4_m8"] == [6, 8]


def test_circulant_successor_contrast():
    out = RESULTS["preregistered_contrast_outcomes"]["C8b_degree_diameter_matched_noniso"]
    assert out["passed"] is True
    assert out["values"]["cube_Q4"]["m8"] == [6, 8]
    assert out["values"]["circulant16_1_2"]["m8"] == [4, 6]


def test_relabeling_invariance_all_true():
    rel = RESULTS["relabeling_invariance"]
    assert set(rel) == {"path6", "star6", "grid2x4", "cube_Q3"}
    for topo, block in rel.items():
        assert block["all_invariant"] is True, topo
        assert all(block["checks"].values()), topo


def test_rule_boundaries_and_negative_worlds():
    v = RESULTS["rule_variants"]
    assert v["path6_tau3_intact"]["goal_reachable"] is False
    assert v["path6_tau3_intact"]["max_scaffold"] == 0
    assert v["grid2x3_tau3_three_raw_around_site1"]["goal_reachable"] is True
    assert v["grid2x3_tau3_three_raw_around_site1"]["min_events"] == 5
    assert v["star8_tau3_three_raw_leaves"]["goal_reachable"] is True
    assert v["path6_tau1_single_raw"]["goal_reachable"] is True
    assert v["path6_no_grow"]["goal_reachable"] is False
    assert v["path6_direct_raw_single_raw"]["first_role_min_events"] == 1
    assert v["path6_direct_raw_single_raw"]["goal_reachable"] is False
    assert "single_raw_inert" in RESULTS["negative_worlds"]


def test_verification_passed_all_tamper_probes_caught():
    assert VERIFICATION["passed"] is True
    assert VERIFICATION["failed_checks"] == []
    probes = VERIFICATION["tamper_probes"]["probes"]
    assert len(probes) == 8
    assert all(p["caught"] for p in probes)


def test_finite_goal_state_multiplicity_and_producer_histograms():
    f = RESULTS["finite_worlds"]
    assert f["path6"]["formation"]["goal_states_budget_5"] == 3
    assert f["path8"]["formation"]["goal_states_budget_5"] == 3
    assert f["star8"]["formation"]["goal_states_budget_5"] == 210
    assert f["complete8"]["formation"]["goal_states_budget_5"] == 560
    assert f["complete8"]["formation"]["producer_sum_histogram_over_all_goal_states_5"] == {"14": 560}
    assert f["star8"]["formation"]["producer_sum_histogram_over_all_goal_states_5"] == {"6": 210}
    assert f["path8"]["formation"]["producer_sum_histogram_over_all_goal_states_5"] == {"6": 1, "7": 2}
