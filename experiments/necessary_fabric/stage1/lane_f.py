"""Lane F: adversarial/foundational attacks and preserved disagreements.

The purpose is not to accumulate checks but to attack the Stage-1 formulations:
single-scalar success measures, static/noisy countercontrols, policy dependence of
Lane B, hidden realization differences in Lane B, and low-diameter/geometry
conflation.  Refuted or scope-limited claims remain in the record.
"""
from __future__ import annotations
from fractions import Fraction
from typing import Any, Dict, List

from core import apply_action, realization_cost, run_actions, interface_bisimulation
import lane_b


def build_lane(lane_a_out: Dict[str, Any], lane_b_out: Dict[str, Any], lane_c_out: Dict[str, Any], lane_d_out: Dict[str, Any]) -> Dict[str, Any]:
    attacks: List[Dict[str, Any]] = []
    summary_a = lane_a_out["summary"]
    # 1. Static/noisy scalar trap.
    attacks.append({
        "id": "F1_static_noise_not_generativity",
        "target": "Any single scalar activity/state-count/persistence measure is sufficient for generative organization",
        "evidence": {
            "static": summary_a["static"],
            "noisy_non_generative": summary_a["noisy_non_generative"],
            "reproductive_repair": summary_a["reproductive_repair"],
        },
        "verdict": "refuted",
        "lesson": (
            "Static and noisy controls can both be closed/recoverable or have multiple reachable states while "
            "failing expanded-role generativity; the reproductive control is the only generative profile."
        ),
    })
    # 2. Low diameter vs geometry/generative organization.
    ring = lane_d_out["geometric_ring"]
    star = lane_d_out["low_diameter_star"]
    attacks.append({
        "id": "F2_low_diameter_is_not_geometry_or_generativity",
        "target": "Low operational diameter identifies geometric organization or sustained generativity",
        "evidence": {
            "ring_diameter": ring["base_metrics"]["diameter"],
            "star_diameter": star["base_metrics"]["diameter"],
            "star_hub_source_base": star["hub_source_base"],
            "complete_family": lane_c_out["world_families"]["complete_8"],
            "star_persistent_source_response": star["leaf1_source_sum_delta"],
            "ring_persistent_source_response": ring["source_sum_delta"],
        },
        "verdict": "refuted_as_identification; finite boundary finding",
        "lesson": (
            "Star/complete fabrics saturate source distances (diameter <= 2) and hide the ring's large persistent-"
            "structure response; fast global communication is not spatial dimension or generativity."
        ),
    })
    # 3. Lane B scope: collapse can be repaired if hidden original class label is available.
    col = lane_b.collapse_boundary_world()
    s0, s1 = (0, 0), (1, 0)
    damaged_s0 = apply_action(col, s0, "erase0")
    damaged_s1 = apply_action(col, s1, "erase0")
    labeled_repair = {
        "s0": {"damaged": list(damaged_s0), "label": 0, "repair_word": [], "restored": list(run_actions(col, damaged_s0, ()) or ())},
        "s1": {"damaged": list(damaged_s1), "label": 1, "repair_word": ["set0"], "restored": list(run_actions(col, damaged_s1, ("set0",)) or ())},
    }
    attacks.append({
        "id": "F3_lane_B_policy_scope_attack",
        "target": "Universal retention-injectivity necessity without a common observer-accessible repair policy",
        "evidence": {
            "collapsed_damaged_equal": damaged_s0 == damaged_s1,
            "labeled_repair": labeled_repair,
            "common_open_loop_repair_word_exists": lane_b_out["boundary_counterexample"]["universal_repair_word_up_to_length_3"] is not None,
        },
        "verdict": "scope boundary established",
        "lesson": (
            "Lane B's theorem is conditional on a single common repair protocol/accessible distinction. With a "
            "hidden original-class label channel, the same collapsed state can be repaired differently; without "
            "that channel, no common open-loop word restores both behaviorally distinct states."
        ),
    })
    # 4. Behavioral equivalence does not identify causal realization distance.
    attacks.append({
        "id": "F4_observable_behavior_does_not_identify_distance",
        "target": "Operational causal realization distance is identifiable from behavior under every observer interface",
        "evidence": lane_b_out["observer_equivalence_pair"],
        "verdict": "refuted for the declared hidden-relay interface",
        "lesson": (
            "Direct and relay realizations give identical traces for every word under read sites {0,2} but pulse "
            "costs 1 vs 2 local events; reading hidden site h or counting realization cost distinguishes them."
        ),
    })
    # 5. Training-on-resemblance / feature-selection bias.
    lab = lane_c_out["lab_evaluator"]
    attacks.append({
        "id": "F5_resemblance_and_label_leakage_attack",
        "target": "Choosing worlds by resemblance to a preferred geometric picture or leaking query labels",
        "evidence": {
            "lab_accuracy": lab["accuracy"],
            "lab_query_count": lab["query_count"],
            "lab_confident_wrong": lab["confident_wrong"],
            "observer_reads_only_public": lane_c_out["role_separation"]["observer_reads_only_public"],
            "commitment_before_reveal": lane_c_out["role_separation"]["commitment_written_before_evaluator_reveal"],
            "training_vs_query_families": "query includes larger grid/ring/path and star/complete plus controls",
        },
        "verdict": "mitigated by disjoint roles and held-out sizes; no selection-for-universe claim",
        "lesson": (
            "The blind lab classifies operational fabrics from public distance/role features rather than selecting "
            "for a universe-like ontology; the negative controls and low-diameter class remain in the candidate space."
        ),
    })
    # 6. Representation/geometry layer disagreement.
    attacks.append({
        "id": "F6_external_internal_geometry_disagreement",
        "target": "There is one observer-independent supplied geometry for a causal world",
        "evidence": {
            "restricted_external_observer_equivalent": lane_d_out["geometry_response_finding"]["restricted_external_observer_bisimulation_equivalent"],
            "full_interface_observer_equivalent": lane_d_out["geometry_response_finding"]["full_interface_observer_bisimulation_equivalent"],
            "full_interface_witness_word": lane_d_out["geometry_response_finding"]["full_interface_observer_witness_word"],
            "external_model_0_4": lane_d_out["geometry_response_finding"]["external_fixed_0_4"],
            "internal_0_4": lane_d_out["geometry_response_finding"]["internal_shortcut_0_4"],
            "ring_flag0": lane_d_out["layer_distinction"]["same_supplied_graph_two_internal_values"]["ring_flag0"],
            "ring_flag1": lane_d_out["layer_distinction"]["same_supplied_graph_two_internal_values"]["ring_flag1"],
        },
        "verdict": "refuted as a single-layer identification; preserved disagreement",
        "lesson": (
            "A fixed supplied-topology geometry model (0->4 distance 4) and internal organization-relative geometry "
            "(0->4 distance 1 after persistent shortcut) disagree; a full-interface signal observer is not blind "
            "and separates baseline/shortcut with witness ['short_forward'] (relation size 4), while a restricted "
            "interface excluding short_forward is bisimilar (relation size 24). Geometry claims must state which "
            "layer, model and observer interface they quantify over."
        ),
    })
    return {
        "lane": "F_adversarial_foundational_synthesis",
        "attacks": attacks,
        "preserved_disagreements": [
            "Lane B necessity is conditional on common accessible repair policy; hidden-label or adaptive interventions evade it.",
            "Lane D external fixed geometry and internal organization-relative geometry disagree on distance after persistent structure change.",
            "Lane C low-diameter and geometric classes are distinct; classifier accuracy is finite-lab evidence, not an ontology theorem.",
        ],
        "refuted_or_scoped_claims": [
            "single-scalar persistence/activity metric suffices for generativity",
            "low diameter identifies geometric structure or generativity",
            "all causal distances are identifiable from a fixed observer interface",
            "a common repair theorem holds without an accessible/common policy condition",
        ],
        "anti_resemblance_note": (
            "No world was selected for resemblance to our universe; geometric grids/rings and non-geometric "
            "low-diameter star/complete fabrics are both retained as explicit controls."
        ),
    }
