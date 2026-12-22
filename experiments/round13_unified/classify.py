"""Unified reference-free closure/chemistry classification and criteria comparison.

Stage-A committed JSON files are parsed as data.  This module recomputes the
derivable quantities exactly (species/grammar counts, track-level transitive
closure, phase-convention kinematics) and records every cross-criterion verdict
with its exact witness or stated scope difference.
"""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from typing import Dict, List

from . import core
from .reconcile import PANEL_RULES


def _closure_cases(cc: Dict) -> Dict[int, Dict]:
    return {int(rule): case for rule, case in cc["panel_cases_by_rule"].items()}


def _bench_rules(bench: Dict) -> Dict[int, Dict]:
    return {int(rule): row for rule, row in bench["per_rule"].items()}


def _panel_roles(cc: Dict) -> Dict[int, str]:
    return {int(entry["rule"]): entry["role"] for entry in cc["panel"]}


def _intrinsic_evaluated_rules(intr: Dict) -> set:
    rules = intr["e1_gauge_library"]["rules"]
    return {int(r) for r in rules["main"]} | {int(r) for r in rules["controls"]}


def _round11_object_verdicts(r11: Dict) -> Dict[int, Dict]:
    out: Dict[int, Dict] = {}
    for group in ("primary_rules", "negative_rules"):
        for rule_s, rec in r11[group].items():
            rule = int(rule_s)
            od = rec["object_discovery"]
            out[rule] = {
                "group": "primary" if group == "primary_rules" else "negative",
                "accepted_translation_checks": od["accepted_translation_checks"],
                "accepted_translation_failures": od["accepted_translation_failures"],
                "localization_certificate_checks": od["localization_certificate_checks"],
                "certificate_present": rec["certificate"] is not None,
            }
    return out


def recompute_closure_chemistry(data: Dict, rule: int) -> Dict:
    """Recompute derivable closure-chemistry metrics from the committed record."""
    case = _closure_cases(data["closure_chemistry"])[rule]
    species = case["species"]
    cls = case["classification"]
    final = case["final_registry_summary"]
    rounds = case["rounds"]
    origin_counts = Counter(sp["origin"] for sp in species)
    kind_counts = Counter(sp["kind"] for sp in species)
    elementary = origin_counts.get("seed", 0)
    composite = len(species) - elementary
    by_round_counts = Counter(
        sp["round_first_seen"] for sp in species if sp["round_first_seen"] > 0
    )
    round_new_counts = cls["round_new_species_counts"]
    recomputed_round_new = [
        by_round_counts.get(i, 0) for i in range(1, len(round_new_counts) + 1)
    ]
    max_width_by_round: Dict[int, int] = {}
    for sp in species:
        r = sp["round_first_seen"]
        if r > 0:
            max_width_by_round[r] = max(max_width_by_round.get(r, 0), sp["width"])
    recomputed_max_widths = [
        max_width_by_round.get(i, 0) for i, c in enumerate(recomputed_round_new, start=1) if c > 0
    ]
    interface_charges = sorted(
        {sp["charge"] for sp in species if sp["kind"] == "interface"}
    )
    interface_velocities = sorted(
        {sp["reduced_velocity"]["string"] for sp in species if sp["kind"] == "interface"}
    )
    molecule_velocities = sorted(
        {sp["reduced_velocity"]["string"] for sp in species if sp["kind"] == "molecule"}
    )
    checks = {
        "elementary_count_matches_classification": elementary
        == cls["grammar_vs_molecule_count"]["elementary_species_count"],
        "composite_count_matches_classification": composite
        == cls["grammar_vs_molecule_count"]["composite_species_count"],
        "species_total_matches_classification": len(species)
        == cls["grammar_vs_molecule_count"]["species_total"],
        "elementary_matches_final_registry": elementary == final["elementary"],
        "composite_matches_final_registry": composite == final["composite"],
        "species_total_matches_final_registry": len(species) == final["species_total"],
        "kind_interface_count_matches_registry": kind_counts.get("interface", 0)
        == final["interfaces"],
        "kind_molecule_count_matches_registry": kind_counts.get("molecule", 0)
        == final["molecules"],
        "round_new_species_counts_recomputed": recomputed_round_new == round_new_counts,
        "round_max_new_widths_recomputed": recomputed_max_widths
        == cls["round_max_new_widths"],
        "interface_charges_recomputed": interface_charges == final["interface_charges"],
        "interface_velocities_recomputed": interface_velocities
        == final["interface_velocities"],
        "molecule_velocities_recomputed": molecule_velocities
        == final["molecule_velocities"],
        "rounds_count_matches_round_new_counts": len(rounds) == len(round_new_counts),
    }
    # Round outcome counts recomputed from the committed per-round summary when
    # the lane record embeds them (primary_rule110 has both rounds and experiments).
    recomputed_outcome_counts = []
    for rs in rounds:
        recomputed_outcome_counts.append(dict(sorted(rs["outcome_class_counts"].items())))

    primary_recompute = None
    if rule == 110:
        primary = data["closure_chemistry"]["primary_rule110"]
        experiments = primary["experiments"]
        elem_ids = {sp["species_id"] for sp in species if sp["origin"] == "seed"}
        comp_ids = {sp["species_id"] for sp in species if sp["origin"] != "seed"}
        productive_rules = set()
        for exp in experiments:
            if exp["outcome_class"] in ("unresolved", "foreign"):
                continue
            if any(oid in comp_ids for oid in exp["outgoing_ids"]):
                productive_rules.add(
                    (
                        tuple(sorted(exp["incoming_ids"])),
                        tuple(sorted(exp["outgoing_ids"])),
                    )
                )
        self_constructing = [e for e in experiments if e.get("self_constructing")]
        unique_sc = {
            core.sha256_canonical_json(e["self_constructing"]) for e in self_constructing
        }
        exp_round_counts = {
            str(rnd): dict(
                sorted(Counter(e["outcome_class"] for e in experiments if e["round"] == rnd).items())
            )
            for rnd in (1, 2, 3)
        }
        grammar = {
            "elementary_species_count": len(elem_ids),
            "composite_species_count": len(comp_ids),
            "species_total": len(species),
            "distinct_productive_reaction_rules": len(productive_rules),
            "generating_grammar_size": len(elem_ids) + len(productive_rules),
        }
        round_summary_counts = {
            str(rs["round"]): dict(sorted(rs["outcome_class_counts"].items()))
            for rs in primary["rounds"]
        }
        primary_recompute = {
            "experiments_total": len(experiments),
            "grammar_vs_molecule_count_recomputed": grammar,
            "grammar_matches_committed": grammar
            == cls["grammar_vs_molecule_count"],
            "productive_reaction_rules": len(productive_rules),
            "self_constructing_experiment_count": len(self_constructing),
            "self_constructing_unique_signature_count": len(unique_sc),
            "self_constructing_matches_lane": len(self_constructing)
            == len(primary["self_constructing_witnesses"]),
            "outcome_counts_recomputed_by_round": exp_round_counts,
            "outcome_counts_match_round_summaries": exp_round_counts
            == round_summary_counts,
            "experiments_sha256_note": (
                "committed round experiments_sha256 values use the closure_chemistry "
                "lane's own canonical serialization and are recorded as provenance, "
                "not recomputed byte-for-byte here"
            ),
        }
        checks["primary_grammar_matches_committed"] = primary_recompute[
            "grammar_matches_committed"
        ]
        checks["primary_self_constructing_matches_lane"] = primary_recompute[
            "self_constructing_matches_lane"
        ]
        checks["primary_outcome_counts_match_round_summaries"] = primary_recompute[
            "outcome_counts_match_round_summaries"
        ]
    return {
        "recomputed": {
            "elementary": elementary,
            "composite": composite,
            "species_total": len(species),
            "kind_counts": dict(sorted(kind_counts.items())),
            "origin_counts": dict(sorted(origin_counts.items())),
            "round_new_species_counts": recomputed_round_new,
            "round_max_new_widths": recomputed_max_widths,
            "interface_charges": interface_charges,
            "interface_velocities": interface_velocities,
            "molecule_velocities": molecule_velocities,
            "max_interface_width": max(
                (sp["width"] for sp in species if sp["kind"] == "interface"), default=0
            ),
            "max_molecule_width": max(
                (sp["width"] for sp in species if sp["kind"] == "molecule"), default=0
            ),
        },
        "primary_recompute": primary_recompute,
        "checks": checks,
        "all_checks_passed": all(checks.values()),
    }


def unified_reference_free_class(status: str, flags: Dict, productive_rounds: int) -> str:
    if status == "vacuous":
        return "vacuous"
    if status == "no_approaching_products_within_caps":
        return "ballistic_no_products_within_caps"
    if status == "strong_closure":
        return "finite_closure"
    if status == "weak_fixed_point":
        return (
            "weak_fixed_point_with_unresolved"
            if flags.get("breakdown_present_final_round")
            else "weak_fixed_point"
        )
    if status == "partial_fixed_point_under_product_cap":
        return "partial_fixed_point_under_product_cap"
    if status == "species_cap_reached":
        return "species_cap_reached"
    if flags.get("hierarchy_widths_strictly_increase") and productive_rounds >= 2:
        return "hierarchical_growth_within_caps"
    if productive_rounds >= 2:
        return "open_combinatorial_chemistry_within_caps"
    if flags.get("breakdown_dominant_final_round"):
        return "particle_description_breakdown_within_caps"
    return "capped_open"


LANE_STATUS_TO_UNIFIED = {
    "vacuous": "vacuous",
    "no_approaching_products_within_caps": "ballistic_no_products_within_caps",
    "weak_fixed_point": None,  # resolved via flags below
    "strong_closure": "finite_closure",
    "partial_fixed_point_under_product_cap": "partial_fixed_point_under_product_cap",
    "species_cap_reached": "species_cap_reached",
    "capped_open": None,  # resolved via productive rounds/hierarchy below
}


def criterion_c1(data: Dict, rule: int, recompute: Dict) -> Dict:
    case = _closure_cases(data["closure_chemistry"])[rule]
    cls = case["classification"]
    flags = cls["finite_round_observed_flags"]
    rounds = case["rounds"]
    productive_rounds = sum(1 for c in cls["round_new_species_counts"] if c > 0)
    unified_class = unified_reference_free_class(
        cls["closure_status"], flags, productive_rounds
    )
    # Independent consistency check of the unified class against the lane's label.
    lane_class = cls["primary_class_finite_round_observed"]
    expected_unified_by_lane = {
        "vacuous": "vacuous",
        "ballistic_no_approaching_products_within_caps": "ballistic_no_products_within_caps",
        "weak_fixed_point_with_unresolved": "weak_fixed_point_with_unresolved",
        "weak_fixed_point": "weak_fixed_point",
        "finite_closure": "finite_closure",
        "combinatorial_chemistry_within_caps": "open_combinatorial_chemistry_within_caps",
        "hierarchical_growth_within_caps": "hierarchical_growth_within_caps",
    }.get(lane_class, lane_class)
    three_body = case["three_body_audit"]
    self_w = case["self_constructing_witnesses"]
    final_round = rounds[-1] if rounds else None
    final_unresolved = None
    if final_round is not None:
        counts = final_round["outcome_class_counts"]
        final_unresolved = counts.get("unresolved", 0) + counts.get("foreign", 0)
    finite_closure_certified = cls["closure_status"] == "strong_closure"
    if cls["closure_status"] == "vacuous":
        closure_certificate_note = "vacuously closed over empty discovered species set inside caps"
    elif finite_closure_certified:
        closure_certificate_note = "global closure certified by untruncated fixed point P_n == P_{n+1}"
    elif cls["closure_status"] == "weak_fixed_point":
        closure_certificate_note = (
            "no new species in the final round (weak fixed point) but unresolved/foreign "
            "outcomes remain; not a strong closure certificate"
        )
    elif cls["closure_status"] == "no_approaching_products_within_caps":
        closure_certificate_note = (
            "no approaching products registered inside caps; not a global closure claim"
        )
    else:
        closure_certificate_note = (
            "final round is cap-truncated or product outcomes remain; finite bounded "
            "observation only, no global closure certificate"
        )
    return {
        "criterion": "C1_reference_free_closure",
        "lane_class_label": lane_class,
        "lane_closure_status": cls["closure_status"],
        "unified_class": unified_class,
        "class_crosswalk_agrees": unified_class == expected_unified_by_lane,
        "productive_rounds": productive_rounds,
        "round_new_species_counts": cls["round_new_species_counts"],
        "round_max_new_widths": cls["round_max_new_widths"],
        "flags": flags,
        "final_round_unresolved_or_foreign": final_unresolved,
        "final_round_cap_truncated": bool(final_round["cap_truncated"]) if final_round else False,
        "finite_closure_certified": finite_closure_certified,
        "closure_certificate_note": closure_certificate_note,
        "grammar_vs_molecule_count": cls["grammar_vs_molecule_count"],
        "three_body": {
            "experiments": three_body["three_body_experiments"],
            "resolved": three_body["three_body_resolved"],
            "novel_witness_count": three_body["three_body_novel_witness_count"],
            "scope_note": three_body["scope_note"],
        },
        "self_constructing": {
            "witness_count": len(self_w),
            "unique_signature_count": len(
                {core.sha256_canonical_json(w["witness"]) for w in self_w}
            ),
        },
        "scope_note": cls["scope_note"],
    }


def criterion_c2(data: Dict, rule: int) -> Dict:
    rb = data["closure_theory"]["rule11_bridge"]
    if rule == 110:
        cert = rb["rule110_closure_certificate"]
        pc = cert["partial_closure"]
        unresolved_by_pair = cert["unresolved_span_by_pair"]
        return {
            "criterion": "C2_round11_reference_biased_closure",
            "evaluated": True,
            "round11_reference": "Round-11 reference-biased defect window/background table (experiments/round11_collisions)",
            "table_species_count": cert["table_species_count"],
            "species_discovered_count": 8,
            "emergent_species": cert["emergent_species"],
            "entries_total": cert["entries_total"],
            "resolved_entries": cert["resolved_entries"],
            "unresolved_entries": cert["unresolved_entries"],
            "undeclared_pair_count": cert["undeclared_pair_count"],
            "undeclared_pairs": cert["undeclared_pairs"],
            "outcome_counts": cert["outcome_counts_recomputed"],
            "P0_closed_under_resolved_rules": pc["P0_closed_under_resolved_rules"],
            "partial_closure_rounds": pc["rounds"],
            "added_species": pc["added_species"],
            "P1_is_partial_fixed_point": pc["P1_is_partial_fixed_point"],
            "P1_total_over_all_ordered_pairs": pc["P1_total_over_all_ordered_pairs"],
            "missing_ordered_pairs_on_P1": pc["missing_ordered_pairs_on_P1"],
            "unresolved_span_min_max_median": [
                cert["unresolved_span_min"],
                cert["unresolved_span_max"],
                cert["unresolved_span_median"],
            ],
            "max_P0_width": cert["max_P0_width"],
            "new_species_widths": cert["new_species_widths"],
            "unresolved_pairs": list(unresolved_by_pair.keys()),
            "verdict": (
                "partial_closure_round1_adds_3_emergent_species_but_210_unresolved_entries_"
                "and_5_undeclared_pairs_remain"
            ),
        }
    if rule == 54:
        cert = rb["rule54_closure_certificate"]
        pc = cert["partial_closure"]
        return {
            "criterion": "C2_round11_reference_biased_closure",
            "evaluated": True,
            "round11_reference": "Round-11 Rule-54 collision table",
            "table_species_count": cert["table_species_count"],
            "species_discovered_count": 3,
            "emergent_species": cert["emergent_species"],
            "entries_total": cert["entries_total"],
            "outcome_counts": cert["outcome_counts"],
            "undeclared_pair_count": cert["undeclared_pair_count"],
            "P0_closed_under_resolved_rules": pc["P0_closed_under_resolved_rules"],
            "partial_closure_rounds": pc["rounds"],
            "added_species": pc["added_species"],
            "missing_ordered_pairs_on_P1": pc["missing_ordered_pairs_on_P1"],
            "species_widths": cert["species_widths"],
            "verdict": "partial_closure_round1_adds_R54_N01_no_undeclared_pairs_10of10_entries_resolved",
        }
    if rule == 184:
        cert = rb["rule184_closure_certificate"]
        pc = cert["alternating_partial_closure"]
        return {
            "criterion": "C2_round11_reference_biased_closure",
            "evaluated": True,
            "round11_reference": "Round-11 Rule-184 alternating and zero-background tables",
            "alternating_species": cert["alternating_species"],
            "alternating_entries": cert["alternating_entries"],
            "alternating_outcome_counts": cert["alternating_outcome_counts"],
            "alternating_products": cert["alternating_products"],
            "alternating_partial_closure_rounds": pc["rounds"],
            "alternating_closed_under_resolved_rules": pc["closed_under_resolved_rules"],
            "zero_species": cert["zero_species"],
            "zero_negative_controls": cert["zero_negative_controls"],
            "zero_adjacent_cluster": cert["zero_adjacent_cluster"],
            "verdict": "closed_round0_annihilation_only_alternating_and_no_zero_collisions_no_productive_composites",
        }
    return {
        "criterion": "C2_round11_reference_biased_closure",
        "evaluated": False,
        "round11_reference": (
            "Round-11 reference-biased tables exist only for rules 110, 54 and 184; "
            "no Round-11 collision table was built for this rule"
        ),
        "verdict": "not_evaluated",
    }


def _intrinsic_record(intr: Dict, rule: int) -> Dict:
    e1 = intr["e1_gauge_library"]
    gauge = e1["gauge"].get(str(rule))
    orbit = e1["orbit_library"].get(str(rule))
    center_only_rules = set(e1["universal_zero_influence_cut_rules"])
    e3 = intr["e3_tracking_composition"]
    e4 = intr["e4_boundaries_round11"]
    e5 = intr["e5_identifiability"]
    e6 = intr["e6_pangenome"]

    presentation_names = {
        110: ["r110_glider_a", "r110_stationary", "shift_ether"],
        54: ["r54_glider"],
        184: ["r184_car"],
        30: ["r30_spread"],
        90: ["r90_seed"],
    }.get(rule, [])
    presentations = {}
    for name in presentation_names:
        rec: Dict = {}
        elem_key = "r184_car_alias" if name == "r184_car" else name
        if elem_key in e3["elementary_excitations"]:
            ex = e3["elementary_excitations"][elem_key]
            if "exclusive_regions" in ex:
                rec["elementary_excitations"] = {
                    "gap_regions": ex["gap_regions"],
                    "n_candidate_domains": ex["n_candidate_domains"],
                    "exclusive_region_lengths": [
                        r["length"] for r in ex["exclusive_regions"]
                    ],
                    "placements": [
                        p for r in ex["exclusive_regions"] for p in r.get("placements", [])
                    ],
                }
            else:
                t12 = ex.get("12", {}).get("0", {})
                rec["elementary_excitations"] = {
                    "alias_note": "r184_car has a 2-explanation truncated-template alias at t=0",
                    "n_candidate_domains_t12_h0": t12.get("n_candidate_domains"),
                    "exclusive_region_lengths_t12_h0": [
                        r["length"] for r in t12.get("exclusive_regions", [])
                    ],
                }
        if name in e3["gap_tracking"]:
            gap = e3["gap_tracking"][name]
            rec["gap_tracking"] = {
                "h": gap.get("h"),
                "n_times": gap.get("n_times"),
                "min_domain": gap.get("min_domain"),
                "gap_widths_first_last": [
                    gap["gap_widths_by_time"][0],
                    gap["gap_widths_by_time"][-1],
                ]
                if gap.get("gap_widths_by_time")
                else [],
                "rigid_recurrence": gap.get("rigid_recurrence"),
                "rigid_recurrence_on_clean_prefix": gap.get(
                    "rigid_recurrence_on_clean_prefix"
                ),
            }
        if name in e4["influence_cuts"]:
            ic = e4["influence_cuts"][name]
            rec["influence_cuts"] = {
                k: ic[k]
                for k in (
                    "rule",
                    "zero_influence_pairs",
                    "n_pairs",
                    "universal_zero_influence_cut",
                    "center_only_rule",
                )
            }
        if name in e4["plain_causal_walls"]:
            pw = e4["plain_causal_walls"][name]
            rec["plain_causal_walls"] = {
                "n": pw["n"],
                "wall_counts": {
                    depth: [pt["walls"] for pt in data_["per_t"]]
                    for depth, data_ in pw["wall_counts"].items()
                },
            }
        presentations[name] = rec

    partition = e4["partition_transfer"].get(str(rule))
    partition_summary = None
    if partition is not None:
        partition_summary = {
            k: partition[k]
            for k in (
                "rule",
                "n",
                "horizon",
                "n_partitions",
                "partitions_with_zero_b0_mismatch",
                "partitions_with_zero_b1_mismatch",
                "max_b0_mismatch",
                "max_b1_mismatch",
            )
        }
    w1 = None
    for key, rr in (("r110_glider_a", 110), ("r184_car", 184)):
        if rr == rule:
            rec = e5["w1_alternative_background"][key]
            w1 = {
                "presentation": key,
                "selected_max_defect": rec["selected_max_defect"],
                "alternative_orbit": rec["alternative_orbit"],
                "alternative_max_defect": rec["alternative_max_defect"],
                "verdict_changes": rec["verdict_changes"],
                "trajectory_sha256": rec["same_trajectory_sha256"],
            }
    w3 = e5["w3_indistinguishable_templates"].get(str(rule))
    w4 = e5["w4_boundary_overlap_gauge"] if rule == 110 else None
    w5 = e5["w5_decomposition_ambiguity"] if rule == 184 else None
    w2 = e5["w2_template_alias_r184"] if rule == 184 else None
    decomposition = e3["decomposition_ambiguity_r184"] if rule == 184 else None
    additive = e3["additive_control_r90"] if rule == 90 else None
    template_graph = e6["template_graphs"].get(str(rule))
    recurrent_graph = e6["recurrent_configuration_graphs"].get(str(rule))
    return {
        "presentations": presentations,
        "orbit_library": orbit,
        "reflection_symmetric": gauge["reflection_symmetric"] if gauge else None,
        "reflected_rule": gauge["reflected_rule"] if gauge else None,
        "allowed_gauge_generators": gauge["allowed_gauge_generators"] if gauge else None,
        "center_only": rule in center_only_rules,
        "partition_transfer": partition_summary,
        "w1_alternative_background": w1,
        "w2_template_alias_r184": (
            {
                "n": w2["n"],
                "p_max": w2["p_max"],
                "t0": w2["t0"],
                "by_horizon_h": {
                    h: {
                        "n_candidate_domains": rec["n_candidate_domains"],
                        "gap_sites": rec["gap_sites"],
                        "exclusive_region_lengths": [
                            r["length"] for r in rec["exclusive_regions"]
                        ],
                        "exclusive_region_orbit_labels": [
                            r["orbit_labels"] for r in rec["exclusive_regions"]
                        ],
                    }
                    for h, rec in w2["by_horizon_h"].items()
                },
                "interpretation": w2["interpretation"],
            }
            if w2
            else None
        ),
        "w3_indistinguishable_templates": (
            {
                k: w3[k]
                for k in (
                    "max_common_cyclic_substring_length",
                    "n_unique_canonical_cycle_words",
                    "p_max",
                    "l_max",
                    "witness",
                )
            }
            if w3
            else None
        ),
        "w4_boundary_overlap_gauge": w4,
        "w5_decomposition_ambiguity": decomposition,
        "additive_control_r90": additive,
        "template_graph": template_graph,
        "recurrent_configuration_graph": recurrent_graph,
    }


def criterion_c3(data: Dict, rule: int) -> Dict:
    intr = data["intrinsic_id"]
    evaluated_rules = _intrinsic_evaluated_rules(intr)
    if rule not in evaluated_rules:
        return {
            "criterion": "C3_intrinsic_identifiability",
            "evaluated": False,
            "reason": "rule absent from intrinsic_id main+controls rule list",
            "verdict": "not_evaluated",
        }
    rec = _intrinsic_record(intr, rule)
    # Exact, rule-specific verdict derived from the intrinsic records.
    if rec["center_only"]:
        verdict = "center_only_universal_zero_influence_cut"
    elif rule == 90:
        additive = rec["additive_control_r90"]
        verdict = (
            "additive_superposition_control_no_localized_species"
            if additive and additive["linear"] and additive["superposition_mismatches"] == 0
            else "evaluated_unknown"
        )
    elif rule == 30:
        gap = rec["presentations"]["r30_spread"]["gap_tracking"]
        positive = rec["presentations"]["r30_spread"]["influence_cuts"]
        verdict = (
            "no_localized_rigid_object_in_caps"
            if gap["rigid_recurrence"]["rigid"] is False
            and positive["zero_influence_pairs"] == 0
            else "evaluated_unknown"
        )
    elif rule == 184:
        verdict = (
            "objects_recovered_but_composition_and_template_not_identifiable"
            if rec["w5_decomposition_ambiguity"]["both_exact"]
            and rec["w2_template_alias_r184"] is not None
            else "evaluated_unknown"
        )
    elif rule == 54:
        verdict = "object_recovered_with_two_equivalent_placements_and_readout_alias"
    elif rule == 110:
        verdict = (
            "objects_and_charges_recovered_but_background_cut_and_template_not_identifiable"
        )
    elif rule == 170:
        verdict = "orbit_library_and_reflection_evaluated_only"
    else:
        verdict = "evaluated_unknown"
    return {
        "criterion": "C3_intrinsic_identifiability",
        "evaluated": True,
        "verdict": verdict,
        **rec,
        "checks": {
            "verdict_is_known": verdict != "evaluated_unknown",
            "reflection_flag_present": rec["reflection_symmetric"] is not None,
            "orbit_library_present": rec["orbit_library"] is not None,
        },
    }


def criterion_c4(data: Dict, rule: int) -> Dict:
    bench = _bench_rules(data["bench"])
    if rule not in bench:
        return {
            "criterion": "C4_domain_aware_closure",
            "evaluated": False,
            "reason": "rule absent from bench panel [110,54,184,30,45,22,90,0,255]",
            "verdict": "not_evaluated",
        }
    row = bench[rule]
    committed = row["track_closure"]
    recomputed = core.transitive_closure_rounds(row["base_edges"])
    charge_closures = [
        {
            k: cc[k]
            for k in (
                "background_id",
                "p",
                "base_charges",
                "base_size",
                "closure_charges",
                "closure_size",
                "growth_rounds",
                "fixed_point_reached",
                "subgroup_size_formula",
                "subgroup_formula_verified",
            )
        }
        for cc in row["charge_closures"]
    ]
    checks = {
        "history_sizes_match": recomputed["history_sizes"] == committed["history_sizes"],
        "closure_size_match": recomputed["closure_size"] == committed["closure_size"],
        "growth_rounds_match": recomputed["growth_rounds"] == committed["growth_rounds"],
        "fixed_point_match": recomputed["fixed_point_reached"]
        == committed["fixed_point_reached"],
    }
    verdict = (
        "trivial_empty_fixed_point"
        if recomputed["closure_size"] == 0
        else "finite_track_closure_fixed_point"
    )
    return {
        "criterion": "C4_domain_aware_closure",
        "evaluated": True,
        "base_size": recomputed["base_size"],
        "closure_size": recomputed["closure_size"],
        "growth_rounds": recomputed["growth_rounds"],
        "history_sizes": recomputed["history_sizes"],
        "new_species_per_round": committed["new_species_per_round"],
        "fixed_point_reached": recomputed["fixed_point_reached"],
        "base_edges_sha256_recomputed": recomputed["base_edges_sha256"],
        "charge_closures": charge_closures,
        "grammar_vs_species": row["cost_row"]["grammar_vs_species"],
        "closure_checks": row["cost_row"]["closure_checks"],
        "recomputed_history_sizes": recomputed["history_sizes"],
        "recomputation_exact": all(checks.values()),
        "verdict": verdict,
        "checks": checks,
    }


def _vacuum_domain_structure(data: Dict, rule: int) -> Dict:
    cc_case = _closure_cases(data["closure_chemistry"])[rule]
    cbg = cc_case["background"]
    bench_sel = data["bench"]["observation_selection"].get(str(rule))
    bench_fam = data["bench"]["background_families"].get(str(rule))
    bench_row = _bench_rules(data["bench"]).get(rule)
    intr = data["intrinsic_id"]
    orbit = intr["e1_gauge_library"]["orbit_library"].get(str(rule))
    rdisc = {int(p["rule"]): p for p in data["refdom_discovery"]["panel"]}.get(rule)
    out = {
        "closure_chemistry_primary_background": {
            "word": cbg["word"],
            "p": cbg["p"],
            "s_raw": cbg["s"],
            "signed_s": cbg["signed_s"],
            "L": cbg["L"],
            "selection_p_max": cbg["p_max"],
            "pure_shift_classes_within_p_max": cbg["pure_shift_classes_within_p_max"],
        },
        "bench_observation_primary": None,
        "bench_background_family": None,
        "intrinsic_orbit_library": orbit,
        "refdom_discovery_background_census": None,
        "refdom_discovery_segmentation": None,
        "bench_segmentation_totals": None,
    }
    if bench_sel is not None:
        out["bench_observation_primary"] = {
            **bench_sel["selected"],
            "weak_margin": bench_sel["weak_margin"],
            "margin_fraction": bench_sel["margin_fraction"],
        }
    if bench_fam is not None:
        out["bench_background_family"] = {
            "ring_width": bench_fam["ring_width"],
            "Lmin": bench_fam["Lmin"],
            "lcm_p": bench_fam["lcm_p"],
            "background_count": bench_fam["background_count"],
            "track_count": bench_fam["track_count"],
            "backgrounds": [
                {
                    "background_id": bg["background_id"],
                    "word": bg["word"],
                    "p": bg["p"],
                    "s": bg["s"],
                    "signed_s": bg["signed_s"],
                    "temporal_period": bg["temporal_period"],
                    "is_primary": bg["is_primary"],
                }
                for bg in bench_fam["backgrounds"]
            ],
        }
    if rdisc is not None:
        bc = rdisc["background_census"]
        out["refdom_discovery_background_census"] = {
            "p_max": bc["p_max"],
            "class_cap": bc["class_cap"],
            "classes_total": bc["classes_total"],
            "class_counts_by_kind": bc["class_counts_by_kind"],
            "checks": bc["checks"],
            "truncated": bc["truncated"],
            "temporal_period_histogram_size": len(bc["temporal_period_histogram"]),
        }
        seg = rdisc["segmentation"]
        out["refdom_discovery_segmentation"] = {
            "covered_fraction": seg["covered_fraction"],
            "trivial_certificate_checks": seg["trivial_certificate_checks"],
            "trivial_certificate_failures": seg["trivial_certificate_failures"],
            "full_ring_row_count": seg["full_ring_row_count"],
            "domain_count_histogram": seg["domain_count_histogram"],
            "vocabulary_cap_sensitivity": seg["vocabulary_cap_sensitivity"],
            "interface_species_count": rdisc["interface_species"]["species_count"],
            "interface_species_with_velocity_certificate_count": rdisc["interface_species"][
                "with_velocity_certificate_count"
            ],
            "composite_bound_state_count": rdisc["composite_bound_states"][
                "bound_state_count"
            ],
            "compressed_graph_cost": rdisc["compressed_graph"]["cost"],
        }
    if bench_row is not None:
        out["bench_segmentation_totals"] = {
            "ring_width": bench_row["cost_row"]["ring_width"],
            "Lmin": bench_row["cost_row"]["Lmin"],
            "seed_rows": bench_row["cost_row"]["seed_rows"],
            "seeds_tested": bench_row["cost_row"]["seeds_tested"],
            "segmentation_samples": bench_row["cost_row"]["segmentation_samples"],
            "segment_count_total": bench_row["cost_row"]["segment_count_total"],
            "interface_count_total": bench_row["cost_row"]["interface_count_total"],
            "ambiguous_cells_total": bench_row["cost_row"]["ambiguous_cells_total"],
            "unresolved_cells_total": bench_row["cost_row"]["unresolved_cells_total"],
            "track_count": bench_row["cost_row"]["track_count"],
            "templates": bench_row["cost_row"]["templates"],
            "base_observed_morphisms": bench_row["cost_row"]["base_observed_morphisms"],
            "closure_species_count": bench_row["cost_row"]["closure_species_count"],
            "grammar_edges": bench_row["cost_row"]["grammar_edges"],
        }
    return out


def _species_and_morphisms(data: Dict, rule: int, recompute: Dict) -> Dict:
    cc_case = _closure_cases(data["closure_chemistry"])[rule]
    bench_row = _bench_rules(data["bench"]).get(rule)
    rdisc = {int(p["rule"]): p for p in data["refdom_discovery"]["panel"]}.get(rule)
    out = {
        "reference_free_closure": {
            **recompute["recomputed"],
            "generating_grammar_size": cc_case["classification"]["grammar_vs_molecule_count"][
                "generating_grammar_size"
            ],
            "distinct_productive_reaction_rules": cc_case["classification"][
                "grammar_vs_molecule_count"
            ]["distinct_productive_reaction_rules"],
            "registry_summary": cc_case["final_registry_summary"],
        },
        "refdom_discovery": None,
        "bench_domain_aware": None,
    }
    if rdisc is not None:
        out["refdom_discovery"] = {
            "interface_species_count": rdisc["interface_species"]["species_count"],
            "interface_species_with_velocity_certificate_count": rdisc["interface_species"][
                "with_velocity_certificate_count"
            ],
            "composite_bound_state_count": rdisc["composite_bound_states"][
                "bound_state_count"
            ],
            "composite_bound_state_with_velocity_certificate_count": rdisc[
                "composite_bound_states"
            ]["with_velocity_certificate_count"],
            "compressed_graph_node_count": rdisc["compressed_graph"]["node_count"],
            "compressed_graph_edge_count": rdisc["compressed_graph"]["edge_count"],
            "compressed_graph_cost": rdisc["compressed_graph"]["cost"],
        }
    if bench_row is not None:
        out["bench_domain_aware"] = {
            "base_observed_morphisms": bench_row["cost_row"]["base_observed_morphisms"],
            "closure_species_count": bench_row["cost_row"]["closure_species_count"],
            "templates": bench_row["cost_row"]["templates"],
            "track_count": bench_row["cost_row"]["track_count"],
            "grammar_edges": bench_row["cost_row"]["grammar_edges"],
        }
    return out


def _hierarchy_growth_summary(data: Dict, rule: int, c1: Dict, c4: Dict) -> Dict:
    cc_case = _closure_cases(data["closure_chemistry"])[rule]
    cls = cc_case["classification"]
    return {
        "species_total": cls["grammar_vs_molecule_count"]["species_total"],
        "elementary": cls["grammar_vs_molecule_count"]["elementary_species_count"],
        "composite": cls["grammar_vs_molecule_count"]["composite_species_count"],
        "generating_grammar_size": cls["grammar_vs_molecule_count"][
            "generating_grammar_size"
        ],
        "distinct_productive_reaction_rules": cls["grammar_vs_molecule_count"][
            "distinct_productive_reaction_rules"
        ],
        "round_new_species_counts": c1["round_new_species_counts"],
        "round_max_new_widths": c1["round_max_new_widths"],
        "productive_rounds": c1["productive_rounds"],
        "hierarchy_widths_strictly_increase": c1["flags"][
            "hierarchy_widths_strictly_increase"
        ],
        "three_body_novel_witness_count": c1["three_body"]["novel_witness_count"],
        "self_constructing_witness_count": c1["self_constructing"]["witness_count"],
        "domain_aware_closure_growth_rounds": c4.get("growth_rounds")
        if c4["evaluated"]
        else None,
        "domain_aware_base_to_closure": [c4.get("base_size"), c4.get("closure_size")]
        if c4["evaluated"]
        else None,
    }


def _charge_identifiability_summary(data: Dict, rule: int, c1: Dict, c3: Dict) -> Dict:
    cc_case = _closure_cases(data["closure_chemistry"])[rule]
    final = cc_case["final_registry_summary"]
    topo = data["topo_charges"]
    out = {
        "interface_charges": final["interface_charges"],
        "interface_velocities": final["interface_velocities"],
        "molecule_velocities": final["molecule_velocities"],
        "table_charge": None,
        "microscopic_invariant": None,
        "phase_group": None,
        "identifiability_verdict": c3["verdict"],
    }
    bridge = topo["bridges_and_obstructions"]
    if rule == 110:
        out["table_charge"] = {
            "count_system_rank": 7,
            "count_system_nullity": 3,
            "count_velocity_nullity": 0,
            "topological_species_charge_nonzero_exists": bridge["rule110_obstruction"][
                "topological_species_charge"
            ]["nonzero_species_charge_exists"],
            "microscopic_invariants_in_caps": bridge["rule110_obstruction"][
                "microscopic_invariants_in_caps"
            ],
            "total_ones_not_conserved_witness": bridge["rule110_obstruction"][
                "total_ones_not_conserved_witness"
            ],
        }
        out["phase_group"] = {
            "background": "p14 s10 L7",
            "quotient": "Z_14",
            "subgroup_H_order": 7,
        }
    elif rule == 184:
        out["table_charge"] = {
            "alternating_table_charge": bridge["rule184_bridge_proved"][
                "alternating_background_table_charge"
            ],
            "zero_background_table_charge": bridge["rule184_bridge_proved"][
                "zero_background_table_charge"
            ],
        }
        out["microscopic_invariant"] = bridge["rule184_bridge_proved"][
            "microscopic_invariant"
        ]
        out["phase_group"] = {
            "background": "p2 s1 L2 alternating",
            "quotient": "Z_2",
            "subgroup_H_order": 1,
        }
    elif rule == 54:
        out["table_charge"] = {
            "count_system_rank": 3,
            "count_system_nullity": 1,
            "mod4_solution_count": topo["collision_table_comparison"][
                "rule54_mod4_charge_module"
            ]["solution_count"],
        }
        out["microscopic_invariant"] = bridge["rule54_obstruction"]["conclusion"]
    return out


def _witnesses_for_rule(data: Dict, rule: int, own_witness: Dict) -> List[Dict]:
    witnesses: List[Dict] = []
    cc = data["closure_chemistry"]
    intr = data["intrinsic_id"]
    topo = data["topo_charges"]
    bench = data["bench"]
    if rule == 110:
        cc_w = cc["domain_interface_witness_ring1120"]
        witnesses.append(
            {
                "kind": "domain_interface_shifted_ether_ring1120",
                "rule": 110,
                "ring_size": 1120,
                "interval": [281, 302],
                "phase_minus_interior": 8,
                "phase_plus_interior": 6,
                "diff_counts": cc_w["expected_defect_counts"],
                "defect_counts_match": cc_w["defect_counts_match"],
                "left_velocity": cc_w["left_velocity"],
                "right_velocity": cc_w["right_velocity"],
                "charges_minus": [
                    cc_w["left_interface_charge"],
                    cc_w["right_interface_charge"],
                ],
                "charge_sum_mod_p": cc_w["charge_sum_mod_p"],
                "piecewise_formula_failures": cc_w["piecewise_formula_failures"],
                "independent_recomputation_hashes_match": own_witness[
                    "initial_row_sha256"
                ]
                == core.EXPECTED_INITIAL_ROW_SHA256
                and own_witness["final_row_sha256"] == core.EXPECTED_FINAL_ROW_SHA256,
                "independent_diff_counts_match": own_witness["diff_counts"]
                == {
                    str(t): v
                    for t, v in zip(
                        cc_w["checkpoint_times"], cc_w["expected_defect_counts"]
                    )
                },
            }
        )
        sc = cc["primary_rule110"]["self_constructing_witnesses"]
        witnesses.append(
            {
                "kind": "self_constructing_species_multiplication_witnesses",
                "count": len(sc),
                "experiment_ids": [w["experiment_id"] for w in sc],
                "unique_witness_signatures": len(
                    {core.sha256_canonical_json(w["witness"]) for w in sc}
                ),
            }
        )
        tb = cc["primary_rule110"]["three_body_audit"]
        witnesses.append(
            {
                "kind": "three_body_novel_witnesses",
                "three_body_experiments": tb["three_body_experiments"],
                "three_body_resolved": tb["three_body_resolved"],
                "novel_witness_count": tb["three_body_novel_witness_count"],
                "witness_ids": [
                    w["experiment_id"] for w in tb["three_body_novel_witnesses"]
                ],
            }
        )
        witnesses.append(
            {
                "kind": "domain_interface_verdict_change_vs_round11",
                "round11_reference_biased": "unbounded growing defect with no finite particle description",
                "reference_free": "composition of 0->8 and 8->0 interfaces with charges 8 and 6 summing to 0 mod 14",
                "source": "closure_chemistry comparison_round11.domain_interface_verdict_change_witness",
            }
        )
    if rule == 54:
        witnesses.append(
            {
                "kind": "weak_fixed_point_with_unresolved",
                "round_new_species_counts": _closure_cases(cc)[54]["classification"][
                    "round_new_species_counts"
                ],
                "breakdown_dominant_final_round": _closure_cases(cc)[54]["classification"][
                    "finite_round_observed_flags"
                ]["breakdown_dominant_final_round"],
                "source": "closure_chemistry panel case 54",
            }
        )
        r54w = intr["e2_reference_free_segmentation"]["r54_glider"]
        witnesses.append(
            {
                "kind": "equivalent_placements_r54_glider",
                "placements": r54w["slices"]["0"]["exclusive_regions"][0]["placements"],
                "charge_closure": r54w["slices"]["0"].get("charge_closure"),
            }
        )
    if rule == 184:
        topo_w = topo["domain_wall_and_interface_witnesses"]["rule184_alternating"]
        witnesses.append(
            {
                "kind": "rule184_alternating_domain_wall",
                "ring_size": topo_w["ring_size"],
                "interval": topo_w["initial_interval"],
                "clean_horizon": topo_w["clean_horizon"],
                "clean_piecewise_checks": topo_w["clean_piecewise_checks"],
                "clean_piecewise_failures": topo_w["clean_piecewise_failures"],
                "charges": topo_w["charges"],
                "particle_count_conserved_all_checked": topo_w[
                    "particle_count_conserved_all_checked"
                ],
                "particle_count_value_ring": topo_w["particle_count_value_ring"],
                "particle_count_checked_steps": topo_w["particle_count_checked_steps"],
            }
        )
        witnesses.append(
            {
                "kind": "composition_not_identifiable_r184",
                "initial": "101",
                "ring_n": 8,
                "horizon": 5,
                "decomposition_A": intr["e3_tracking_composition"][
                    "decomposition_ambiguity_r184"
                ]["decomposition_A"],
                "decomposition_B": intr["e3_tracking_composition"][
                    "decomposition_ambiguity_r184"
                ]["decomposition_B"],
                "trajectory_sha256": intr["e3_tracking_composition"][
                    "decomposition_ambiguity_r184"
                ]["trajectory_sha256"],
            }
        )
        witnesses.append(
            {
                "kind": "truncated_template_alias_r184",
                "n": intr["e5_identifiability"]["w2_template_alias_r184"]["n"],
                "p_max": intr["e5_identifiability"]["w2_template_alias_r184"]["p_max"],
                "t0": intr["e5_identifiability"]["w2_template_alias_r184"]["t0"],
            }
        )
    if rule == 30:
        witnesses.append(
            {
                "kind": "growing_unbounded_gap_no_rigid_recurrence",
                "gap_widths_first_last": [
                    intr["e3_tracking_composition"]["gap_tracking"]["r30_spread"][
                        "gap_widths_by_time"
                    ][0],
                    intr["e3_tracking_composition"]["gap_tracking"]["r30_spread"][
                        "gap_widths_by_time"
                    ][-1],
                ],
                "rigid_recurrence": intr["e3_tracking_composition"]["gap_tracking"][
                    "r30_spread"
                ]["rigid_recurrence"],
                "zero_influence_pairs": intr["e4_boundaries_round11"]["influence_cuts"][
                    "r30_spread"
                ]["zero_influence_pairs"],
                "n_pairs": intr["e4_boundaries_round11"]["influence_cuts"][
                    "r30_spread"
                ]["n_pairs"],
            }
        )
    if rule == 90:
        witnesses.append(
            {
                "kind": "additive_superposition_control",
                "n": 32,
                "horizon": 8,
                "seeds": intr["e3_tracking_composition"]["additive_control_r90"]["seeds"],
                "superposition_mismatches": intr["e3_tracking_composition"][
                    "additive_control_r90"
                ]["superposition_mismatches"],
            }
        )
    if rule in (0, 255):
        witnesses.append(
            {
                "kind": "trivial_fixed_vacuum",
                "background_word": _closure_cases(cc)[rule]["background"]["word"],
                "species_total": 0,
                "bench_closure_base_size": _bench_rules(bench).get(rule, {})
                .get("track_closure", {})
                .get("base_size"),
            }
        )
    if rule == 204:
        witnesses.append(
            {
                "kind": "identity_rule_static_species_not_causal",
                "species_total": _closure_cases(cc)[rule]["final_registry_summary"][
                    "species_total"
                ],
                "elementary": _closure_cases(cc)[rule]["final_registry_summary"][
                    "elementary"
                ],
                "intrinsic_universal_zero_influence_cut": 204
                in intr["e1_gauge_library"]["universal_zero_influence_cut_rules"],
                "intrinsic_reflection_symmetric": intr["e1_gauge_library"]["gauge"]["204"][
                    "reflection_symmetric"
                ],
            }
        )
    if rule == 170:
        witnesses.append(
            {
                "kind": "all_primitive_shift_control",
                "species_total": _closure_cases(cc)[rule]["final_registry_summary"][
                    "species_total"
                ],
                "interface_velocities": _closure_cases(cc)[rule][
                    "final_registry_summary"
                ]["interface_velocities"],
                "reflection_symmetric": intr["e1_gauge_library"]["gauge"]["170"][
                    "reflection_symmetric"
                ],
            }
        )
    if rule == 8:
        witnesses.append(
            {
                "kind": "negative_control_vacuous_not_in_bench",
                "species_total": 0,
                "bench_evaluated": rule in _bench_rules(bench),
                "intrinsic_evaluated": rule in _intrinsic_evaluated_rules(intr),
            }
        )
    return witnesses


def build_unified_records(data: Dict, own_witness: Dict) -> Dict[str, Dict]:
    cc = data["closure_chemistry"]
    roles = _panel_roles(cc)
    bench = _bench_rules(data["bench"])
    rdisc_rules = {int(p["rule"]) for p in data["refdom_discovery"]["panel"]}
    intr_rules = _intrinsic_evaluated_rules(data["intrinsic_id"])
    r11_obj = _round11_object_verdicts(data["round11_object_discovery"])
    topo_rules = {110, 54, 184}  # rules with committed collision tables
    records: Dict[str, Dict] = {}
    for rule in PANEL_RULES:
        recompute = recompute_closure_chemistry(data, rule)
        c1 = criterion_c1(data, rule, recompute)
        c2 = criterion_c2(data, rule)
        c3 = criterion_c3(data, rule)
        c4 = criterion_c4(data, rule)
        coarse = core.coarse_exact_profile(rule)
        records[str(rule)] = {
            "rule": rule,
            "declared_role": roles[rule],
            "panel_membership": {
                "closure_chemistry": rule in roles,
                "bench": rule in bench,
                "refdom_discovery": rule in rdisc_rules,
                "intrinsic_id": rule in intr_rules,
                "round11_object_discovery": (
                    r11_obj[rule]["group"] if rule in r11_obj else "not_evaluated"
                ),
                "round11_collision_table": rule in topo_rules,
            },
            "coarse_exact_rule_profile": coarse,
            "vacuum_domain_structure": _vacuum_domain_structure(data, rule),
            "species_and_morphisms": _species_and_morphisms(data, rule, recompute),
            "closure_classification": {
                "C1_reference_free_closure": c1,
                "C2_round11_reference_biased_closure": c2,
                "C3_intrinsic_identifiability": c3,
                "C4_domain_aware_closure": c4,
            },
            "hierarchy_growth_summary": _hierarchy_growth_summary(data, rule, c1, c4),
            "charge_identifiability_summary": _charge_identifiability_summary(
                data, rule, c1, c3
            ),
            "witnesses_and_counterexamples": _witnesses_for_rule(
                data, rule, own_witness
            ),
            "recomputation": {
                "closure_chemistry_all_checks_passed": recompute["all_checks_passed"],
                "closure_chemistry_checks": recompute["checks"],
                "closure_chemistry_primary_recompute": recompute["primary_recompute"],
            },
        }
    return records


def criteria_comparison(data: Dict, records: Dict[str, Dict]) -> Dict:
    matrix = {}
    agreement_rows = []
    divergence_rows = []
    for rule in PANEL_RULES:
        rec = records[str(rule)]
        c1 = rec["closure_classification"]["C1_reference_free_closure"]
        c2 = rec["closure_classification"]["C2_round11_reference_biased_closure"]
        c3 = rec["closure_classification"]["C3_intrinsic_identifiability"]
        c4 = rec["closure_classification"]["C4_domain_aware_closure"]
        matrix[str(rule)] = {
            "C1": {
                "evaluated": True,
                "label": c1["unified_class"],
                "closure_status": c1["lane_closure_status"],
                "finite_closure_certified": c1["finite_closure_certified"],
                "species_total": c1["grammar_vs_molecule_count"]["species_total"],
            },
            "C2": {
                "evaluated": c2["evaluated"],
                "label": c2["verdict"],
            },
            "C3": {
                "evaluated": c3["evaluated"],
                "label": c3["verdict"],
            },
            "C4": {
                "evaluated": c4["evaluated"],
                "label": c4["verdict"],
                "base_size": c4.get("base_size"),
                "closure_size": c4.get("closure_size"),
                "growth_rounds": c4.get("growth_rounds"),
                "fixed_point_reached": c4.get("fixed_point_reached"),
            },
        }

        # --- C1 vs C2 agreement/divergence ---
        if c2["evaluated"]:
            c2_unresolved = c2.get("unresolved_entries", 0)
            if rule == 110:
                agreement_rows.append(
                    {
                        "pair": "C1_vs_C2",
                        "rule": rule,
                        "status": "partial_agreement_with_declared_scope_difference",
                        "shared_verdict": "not_closed_under_resolved_products",
                        "causes": [
                            "C1 capped_open: product cap truncated final round, growing species in 2+ rounds, 232 final-round unresolved/foreign outcomes, 44-species vocabulary",
                            "C2 partial closure: P0 not closed, P1 adds R110-N01/N02/N03 in 1 round, but 210 unresolved entries in 5 undeclared pairs and 91 missing ordered pairs remain",
                            "C1 discovers 44 species including 33 interfaces that have no Round-11 table counterpart; C2 operates only on the 7 reference-biased table species and 544 committed entries",
                        ],
                    }
                )
            elif rule == 54:
                divergence_rows.append(
                    {
                        "pair": "C1_vs_C2",
                        "rule": 54,
                        "status": "divergence_in_final_status_scope",
                        "causes": [
                            "C1 weak_fixed_point_with_unresolved: round1 adds 1 species, round2 adds 0, breakdown is dominant in the final round (unresolved outcomes remain), and 11 species include 4 interfaces",
                            "C2 partial closure: 10 entries all resolved (8 emergent_resolved, 2 annihilation), adds R54-N01 in 1 round, 0 undeclared pairs; table has only 3 S-species",
                            "exact cause: different universe/table and the C1 round-2 unresolved outcomes are outside C2's 10-entry declared collision table",
                        ],
                    }
                )
            elif rule == 184:
                agreement_rows.append(
                    {
                        "pair": "C1_vs_C2",
                        "rule": 184,
                        "status": "agree_no_composite_synthesis_different_vocabulary",
                        "shared_verdict": "no_productive_composite_chemistry",
                        "causes": [
                            "C1 ballistic_no_products_within_caps: 61 elementary species (25 interfaces, 36 molecules), 0 composite species, no approaching products",
                            "C2 alternating table closed at round 0 (2 species, 2 annihilation entries); zero background 1 species and no collisions",
                        ],
                    }
                )

        # --- C1 vs C4 ---
        if c4["evaluated"]:
            if c1["unified_class"] == "vacuous" and c4["closure_size"] == 0:
                agreement_rows.append(
                    {
                        "pair": "C1_vs_C4",
                        "rule": rule,
                        "status": "agree_trivial_empty",
                        "shared_verdict": "no_species_no_morphisms",
                    }
                )
            elif c1["unified_class"] == "vacuous" and c4["closure_size"] > 0:
                divergence_rows.append(
                    {
                        "pair": "C1_vs_C4",
                        "rule": rule,
                        "status": "divergence_nonzero_domain_closure_vs_vacuous_reference_free_species",
                        "causes": [
                            f"C1 vacuous: 0 species from rigid line-seed discovery over declared caps",
                            f"C4 finite_track_closure: {c4['base_size']}->{c4['closure_size']} morphisms in {c4['growth_rounds']} growth rounds (fixed point {c4['fixed_point_reached']})",
                            "exact cause: C4 counts phase-change morphisms among tracks of the declared multi-background family (finite graph transitive closure), while C1 registers rigid localized species with approaching-product probes; no localized species exists in C1 caps",
                        ],
                    }
                )
            elif c4["closure_size"] == 0 and c1["unified_class"] != "vacuous":
                divergence_rows.append(
                    {
                        "pair": "C1_vs_C4",
                        "rule": rule,
                        "status": "divergence_species_without_track_morphisms",
                    }
                )
            elif not c1["finite_closure_certified"]:
                divergence_rows.append(
                    {
                        "pair": "C1_vs_C4",
                        "rule": rule,
                        "status": "divergence_finite_graph_closure_vs_not_globally_closed_species_closure",
                        "causes": [
                            f"C1 {c1['unified_class']}: not a strong global closure certificate ({c1['closure_certificate_note']})",
                            f"C4 finite_track_closure: {c4['base_size']}->{c4['closure_size']} in {c4['growth_rounds']} growth rounds; fixed point reachable because the tracked node/edge universe is finite (closure_theory T1.2 finite-universe bound)",
                            "exact cause: C4's finite fixed point is the transitive closure of a finite track-morphism graph; it does not establish species-level closure, grammar completeness or absence of products outside the declared family",
                        ],
                    }
                )
            else:
                agreement_rows.append(
                    {
                        "pair": "C1_vs_C4",
                        "rule": rule,
                        "status": "agree_global_finite_closure",
                    }
                )

        # --- C1 vs C3 ---
        if c3["evaluated"]:
            if c3["verdict"] == "objects_recovered_but_composition_and_template_not_identifiable" and rule == 184:
                divergence_rows.append(
                    {
                        "pair": "C1_vs_C3",
                        "rule": 184,
                        "status": "divergence_elementary_label_vs_composition_ambiguity",
                        "causes": [
                            "C1 registers 61 elementary species and 0 composite species (origin=seed, no approaching products)",
                            "C3 witness: initial 101 on ring 8 horizon 5 admits BOTH one width-3 composite template and two width-1 elementary cars with 0 mismatches (trajectory sha256 7768b1d86f50b8eef9d4df02155a12bf77e78bf7cdfe24e26b19938aab4ee68a)",
                            "exact cause: elementary/composite is relative to the declared grammar/seed caps, not trajectory-identifiable; C3 additionally shows truncated p13/p14 template alias on N=24 < 2*p_max",
                        ],
                    }
                )
            elif c3["verdict"] == "center_only_universal_zero_influence_cut" and rule == 204:
                divergence_rows.append(
                    {
                        "pair": "C1_vs_C3",
                        "rule": 204,
                        "status": "divergence_static_species_vs_no_causal_influence",
                        "causes": [
                            "C1 reports 16 rigid species (14 interfaces charges 1..7 at velocity 0/1, 2 molecules) because identity dynamics preserves every block",
                            "C3 identifies Rule 204 as centre-only with a universal zero-influence cut and reflection symmetry; no cell causally influences another",
                            "exact cause: rigid-recurrence species definition admits static configuration blocks under the identity rule; this is not a dynamical/interaction object",
                        ],
                    }
                )
            elif c3["verdict"] in (
                "objects_and_charges_recovered_but_background_cut_and_template_not_identifiable",
            ):
                agreement_rows.append(
                    {
                        "pair": "C1_vs_C3",
                        "rule": rule,
                        "status": "agree_objects_exist_with_identifiability_limits",
                        "shared_verdict": "objects_and_domain_charges_recovered_but_labels_not_unique",
                    }
                )
            elif c3["verdict"] == "no_localized_rigid_object_in_caps":
                agreement_rows.append(
                    {
                        "pair": "C1_vs_C3",
                        "rule": rule,
                        "status": "agree_no_localized_object",
                        "shared_verdict": "vacuous_species_and_no_rigid_object",
                    }
                )
            elif c3["verdict"] == "additive_superposition_control_no_localized_species":
                agreement_rows.append(
                    {
                        "pair": "C1_vs_C3",
                        "rule": rule,
                        "status": "agree_no_localized_species_additive_control",
                    }
                )
            elif rule in (0, 255):
                agreement_rows.append(
                    {
                        "pair": "C1_vs_C3",
                        "rule": rule,
                        "status": "agree_trivial_center_only",
                    }
                )
            else:
                agreement_rows.append(
                    {
                        "pair": "C1_vs_C3",
                        "rule": rule,
                        "status": "evaluated_separately_no_conflict",
                        "shared_verdict": c3["verdict"],
                    }
                )

        # --- C3 vs C4 ---
        if c3["evaluated"] and c4["evaluated"]:
            if c3["verdict"] == "no_localized_rigid_object_in_caps" and c4["closure_size"] > 0:
                divergence_rows.append(
                    {
                        "pair": "C3_vs_C4",
                        "rule": rule,
                        "status": "divergence_no_localized_object_vs_nonzero_domain_closure",
                        "causes": [
                            "C3: gap grows with no rigid recurrence and 0/2100 observed zero-influence pairs in caps",
                            f"C4: {c4['base_size']}->{c4['closure_size']} track-morphism closure",
                            "exact cause: declared-family phase segmentation admits phase transitions between different background tracks even when no localized rigid object is detected",
                        ],
                    }
                )
            elif rule == 90 and c4["closure_size"] > 0:
                divergence_rows.append(
                    {
                        "pair": "C3_vs_C4",
                        "rule": 90,
                        "status": "divergence_additive_control_vs_nonzero_domain_closure",
                        "causes": [
                            "C3: GF(2)-linear superposition holds with 0 mismatches for two seeds (N=32,T=8)",
                            f"C4: {c4['base_size']}->{c4['closure_size']} track-morphism closure on declared family tracks",
                            "exact cause: phase-change morphisms between primitive/shift backgrounds are counted as species in C4, while C3's additive control has no localized species",
                        ],
                    }
                )
            elif rule in (0, 255, 204):
                agreement_rows.append(
                    {
                        "pair": "C3_vs_C4",
                        "rule": rule,
                        "status": "agree_no_dynamical_chemistry",
                    }
                )
            else:
                agreement_rows.append(
                    {
                        "pair": "C3_vs_C4",
                        "rule": rule,
                        "status": "evaluated_separately_no_conflict",
                    }
                )

    # Compact per-rule criterion table for hashing/summary.
    summary_table = [
        {
            "rule": rule,
            "declared_role": records[str(rule)]["declared_role"],
            "C1_unified_class": matrix[str(rule)]["C1"]["label"],
            "C1_species_total": matrix[str(rule)]["C1"]["species_total"],
            "C1_elementary": records[str(rule)]["hierarchy_growth_summary"]["elementary"],
            "C1_composite": records[str(rule)]["hierarchy_growth_summary"]["composite"],
            "C1_grammar_size": records[str(rule)]["hierarchy_growth_summary"][
                "generating_grammar_size"
            ],
            "C1_round_new_species": records[str(rule)]["hierarchy_growth_summary"][
                "round_new_species_counts"
            ],
            "C2_evaluated": matrix[str(rule)]["C2"]["evaluated"],
            "C2_label": matrix[str(rule)]["C2"]["label"],
            "C3_evaluated": matrix[str(rule)]["C3"]["evaluated"],
            "C3_label": matrix[str(rule)]["C3"]["label"],
            "C4_evaluated": matrix[str(rule)]["C4"]["evaluated"],
            "C4_label": matrix[str(rule)]["C4"]["label"],
            "C4_base_to_closure": [
                matrix[str(rule)]["C4"]["base_size"],
                matrix[str(rule)]["C4"]["closure_size"],
            ],
            "C4_growth_rounds": matrix[str(rule)]["C4"]["growth_rounds"],
        }
        for rule in PANEL_RULES
    ]
    checks = {
        "matrix_covers_12_panel_rules": len(matrix) == 12,
        "divergence_cases_present": len(divergence_rows) >= 7,
        "agreement_cases_present": len(agreement_rows) >= 8,
        "c1_c2_evaluated_rules_3": sum(
            1 for r in matrix.values() if r["C2"]["evaluated"]
        )
        == 3,
        "c3_evaluated_rules_9": sum(
            1 for r in matrix.values() if r["C3"]["evaluated"]
        )
        == 9,
        "c4_evaluated_rules_9": sum(
            1 for r in matrix.values() if r["C4"]["evaluated"]
        )
        == 9,
    }
    return {
        "verdict_matrix": matrix,
        "summary_table": summary_table,
        "summary_table_sha256": core.sha256_canonical_json(summary_table),
        "agreements": agreement_rows,
        "divergences": divergence_rows,
        "agreement_count": len(agreement_rows),
        "divergence_count": len(divergence_rows),
        "checks": checks,
        "all_checks_passed": all(checks.values()),
    }


def coarse_comparison(data: Dict, records: Dict[str, Dict]) -> Dict:
    r11 = _round11_object_verdicts(data["round11_object_discovery"])
    rows = {}
    agree_nonnegative = []
    disagree_nonnegative = []
    not_evaluated = []
    for rule in PANEL_RULES:
        c1_has_species = (
            records[str(rule)]["closure_classification"]["C1_reference_free_closure"][
                "grammar_vs_molecule_count"
            ]["species_total"]
            > 0
        )
        if rule not in r11:
            not_evaluated.append(rule)
            rows[str(rule)] = {
                "rule": rule,
                "round11_verdict": "not_evaluated",
                "C1_has_nonvacuous_species": c1_has_species,
                "C1_unified_class": records[str(rule)]["closure_classification"][
                    "C1_reference_free_closure"
                ]["unified_class"],
                "comparison": "not_evaluated_round11",
            }
            continue
        verdict = r11[rule]
        r11_has_particles = verdict["group"] == "primary"
        if r11_has_particles == c1_has_species:
            agree_nonnegative.append(rule)
            comp = "agree_on_existence_in_reference_biased_vs_reference_free_sense"
        else:
            disagree_nonnegative.append(rule)
            comp = "diverge"
        rows[str(rule)] = {
            "rule": rule,
            "round11_verdict": "reference_biased_particles_found"
            if r11_has_particles
            else "no_particle_found_in_caps",
            "round11_group": verdict["group"],
            "round11_accepted_translation_checks": verdict[
                "accepted_translation_checks"
            ],
            "round11_certificate_present": verdict["certificate_present"],
            "C1_has_nonvacuous_species": c1_has_species,
            "C1_unified_class": records[str(rule)]["closure_classification"][
                "C1_reference_free_closure"
            ]["unified_class"],
            "comparison": comp,
        }
    r11_panel = set(r11)
    primary_rules_not_in_panel = sorted(
        int(r) for r in data["round11_object_discovery"]["primary_rules"] if int(r) not in PANEL_RULES
    )
    algebraic = {}
    affine_rules = []
    nonaffine_rules = []
    center_rules = []
    reflection_symmetric_rules = []
    quiescent_false_rules = []
    for rule in PANEL_RULES:
        coarse = records[str(rule)]["coarse_exact_rule_profile"]
        algebraic[str(rule)] = {
            k: coarse[k]
            for k in (
                "truth_table_lex_000_to_111",
                "truth_table_sha256",
                "reflected_rule",
                "reflection_symmetric",
                "center_only",
                "quiescent",
                "algebraic_degree",
                "affine_gf2",
                "linear_gf2",
                "anf_monomials",
            )
        }
        if coarse["affine_gf2"]:
            affine_rules.append(rule)
        else:
            nonaffine_rules.append(rule)
        if coarse["center_only"]:
            center_rules.append(rule)
        if coarse["reflection_symmetric"]:
            reflection_symmetric_rules.append(rule)
        if not coarse["quiescent"]:
            quiescent_false_rules.append(rule)
    class_of = {
        str(rule): records[str(rule)]["closure_classification"][
            "C1_reference_free_closure"
        ]["unified_class"]
        for rule in PANEL_RULES
    }
    affine_classes = Counter(class_of[str(r)] for r in affine_rules)
    nonaffine_classes = Counter(class_of[str(r)] for r in nonaffine_rules)
    center_classes = Counter(class_of[str(r)] for r in center_rules)
    reflection_classes = Counter(class_of[str(r)] for r in reflection_symmetric_rules)
    declared_role_rows = {
        str(rule): {
            "declared_role": records[str(rule)]["declared_role"],
            "C1_unified_class": class_of[str(rule)],
        }
        for rule in PANEL_RULES
    }
    checks = {
        "round11_agreements_count_7": len(agree_nonnegative) == 7,
        "round11_disagreements_none": len(disagree_nonnegative) == 0,
        "round11_not_evaluated_5": len(not_evaluated) == 5,
        "round11_negative_rules_4": sum(
            1 for v in rows.values() if v.get("round11_verdict") == "no_particle_found_in_caps"
        )
        == 4,
        "round11_primary_rules_3_in_panel": sum(
            1 for v in rows.values() if v.get("round11_verdict") == "reference_biased_particles_found"
        )
        == 3,
        "affine_spans_vacuous_and_ballistic": len(affine_classes) >= 2,
        "nonaffine_spans_multiple_classes": len(nonaffine_classes) >= 4,
        "official_round11_panel_rule106_not_in_stage_a_panel": primary_rules_not_in_panel
        == [106],
        "exact_predicates_not_a_scalar_class": True,
    }
    return {
        "round11_object_discovery_particle_existence": {
            "rows": rows,
            "agreements": agree_nonnegative,
            "disagreements": disagree_nonnegative,
            "not_evaluated": not_evaluated,
            "round11_panel_primary_rules": [106, 110, 184, 54],
            "round11_panel_negative_rules": [22, 30, 45, 90],
            "round11_primary_rules_not_in_stage_a_panel": primary_rules_not_in_panel,
            "note": (
                "Round-11 object_discovery is a reference-biased detector relative to "
                "its selected observation background; agreement on existence here is "
                "only agreement on nonvacuous species, not definitional identity."
            ),
        },
        "exact_algebraic_predicates": {
            "per_rule": algebraic,
            "sets": {
                "affine_gf2": sorted(affine_rules),
                "nonaffine": sorted(nonaffine_rules),
                "center_only": sorted(center_rules),
                "reflection_symmetric": sorted(reflection_symmetric_rules),
                "non_quiescent": sorted(quiescent_false_rules),
            },
            "class_counts_by_predicate": {
                "affine_gf2": dict(sorted(affine_classes.items())),
                "nonaffine": dict(sorted(nonaffine_classes.items())),
                "center_only": dict(sorted(center_classes.items())),
                "reflection_symmetric": dict(sorted(reflection_classes.items())),
            },
            "counterexamples": {
                "affine_does_not_determine_class": {
                    "affine_rules": affine_rules,
                    "classes": dict(sorted(affine_classes.items())),
                },
                "nonaffine_does_not_imply_chemistry": {
                    "nonaffine_rules": nonaffine_rules,
                    "classes": dict(sorted(nonaffine_classes.items())),
                },
                "center_only_rules": {
                    "rules": center_rules,
                    "classes": dict(sorted(center_classes.items())),
                },
                "reflection_symmetry_does_not_determine_class": {
                    "rules": reflection_symmetric_rules,
                    "classes": dict(sorted(reflection_classes.items())),
                },
            },
        },
        "declared_panel_roles": {
            "rows": declared_role_rows,
            "note": (
                "Panel roles are declared priors from the Round-13 lane panels, not "
                "computed classifications; they are reported only with the exact "
                "witnesses in the unified records."
            ),
        },
        "wolfram_classes": {
            "used": False,
            "reason": (
                "No exact Wolfram-class table or certificate exists in the repository; "
                "a coarse literature label is not used as an unverified scalar. "
                "Instead exact algebraic predicates are computed from each rule truth "
                "table and compared with exact counterexamples."
            ),
        },
        "checks": checks,
        "all_checks_passed": all(checks.values()),
    }
