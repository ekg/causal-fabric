"""Round-14 lane B1 run_all: deterministic exact perturbation-repair-recruitment.

``python3 -m experiments.round14_perturbation.run_all`` writes
``data/results.json`` and ``manifest.json`` and prints a concise summary.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from . import constructs, core, experiments

LANE = "round14_perturbation"
OWNER = "round14-perturbation"
ROUND = 14
LANE_DIR = Path(__file__).resolve().parent
ROOT = LANE_DIR.parents[1]
DATA_REL = "data/results.json"

SOURCE_FILES: List[str] = [
    "experiments/round14_perturbation/__init__.py",
    "experiments/round14_perturbation/core.py",
    "experiments/round14_perturbation/constructs.py",
    "experiments/round14_perturbation/experiments.py",
    "experiments/round14_perturbation/run_all.py",
    "experiments/round14_perturbation/notes.md",
    "experiments/round14_perturbation/claims.tsv",
    "tests/test_round14_perturbation.py",
]

PRIOR_FILES: Dict[str, str] = {
    "round13_cybernetics": "experiments/round13_cybernetics/data/results.json",
    "round14_org_formalism": "experiments/round14_org_formalism/data/results.json",
    "round14_org_discovery": "experiments/round14_org_discovery/data/results.json",
    "round14_panel_org": "experiments/round14_panel_org/data/results.json",
    "round14_bench": "experiments/round14_bench/data/results.json",
    "round14_competitive_org": "experiments/round14_competitive_org/data/results.json",
}


def load_prior() -> Dict[str, Dict[str, object]]:
    out: Dict[str, Dict[str, object]] = {}
    for key, rel in PRIOR_FILES.items():
        path = ROOT / rel
        raw = path.read_bytes()
        out[key] = {
            "path": rel,
            "bytes": len(raw),
            "sha256": core.sha256_bytes(raw),
            "data": json.loads(raw.decode("utf-8")),
        }
    return out


# ---------------------------------------------------------------------------
# Helpers for counts
# ---------------------------------------------------------------------------


def _outcome_entries(obj) -> int:
    total = 0
    if isinstance(obj, dict):
        for key in ("details", "operations"):
            val = obj.get(key)
            if (
                isinstance(val, list)
                and val
                and isinstance(val[0], dict)
                and "outcome" in val[0]
            ):
                total += len(val)
        for key, val in obj.items():
            if key in ("details", "operations"):
                continue
            total += _outcome_entries(val)
    elif isinstance(obj, list):
        for val in obj:
            total += _outcome_entries(val)
    return total


def _check(
    checks: Dict[str, List[Dict[str, object]]],
    section: str,
    name: str,
    passed: bool,
    detail: str,
) -> None:
    checks.setdefault(section, []).append(
        {"name": name, "passed": bool(passed), "detail": detail}
    )


# ---------------------------------------------------------------------------
# Comparisons to committed prior artifacts (parsed as data only)
# ---------------------------------------------------------------------------


def _glider_restored_cells(section: Dict[str, object]) -> List[int]:
    return sorted(
        int(d["flip_cell"]) for d in section["details"] if d["restored"]
    )


def build_comparisons(
    prior: Dict[str, Dict[str, object]],
    baseline: Dict[str, object],
    perturbation: Dict[str, object],
    recruitment: Dict[str, object],
    panel_controls: Dict[str, object],
) -> Dict[str, object]:
    r13 = prior["round13_cybernetics"]["data"]
    bench = prior["round14_bench"]["data"]
    form = prior["round14_org_formalism"]["data"]
    disc = prior["round14_org_discovery"]["data"]
    panel = prior["round14_panel_org"]["data"]
    a5 = prior["round14_competitive_org"]["data"]

    # --- Round 13 cybernetics ---
    r13_modes = r13["level3_cybernetics"]["persistent_modes"]
    round13 = {
        "committed_glider_outcome_counts": r13_modes["rule110_glider"][
            "perturbation_scan"
        ]["outcome_counts"],
        "committed_car_outcome_counts": r13_modes["rule184_car"][
            "perturbation_scan"
        ]["outcome_counts"],
        "committed_negative_controls": r13["negative_controls"][
            "single_bit_perturbations_restore_modes"
        ],
        "glider_exact_match": baseline["rule110_glider_line"][
            "round13_comparison"
        ]["exact_match"],
        "glider_per_cell_matches": baseline["rule110_glider_line"][
            "round13_comparison"
        ]["per_cell_exact_matches"],
        "car_exact_match": baseline["rule184_car_line"]["round13_comparison"][
            "exact_match"
        ],
        "car_per_cell_matches": baseline["rule184_car_line"][
            "round13_comparison"
        ]["per_cell_exact_matches"],
        "our_glider_round13_style_counts": baseline["rule110_glider_line"][
            "round13_style_outcome_counts"
        ],
        "our_car_round13_style_counts": baseline["rule184_car_line"][
            "round13_style_outcome_counts"
        ],
        "committed_interface_pair_ring_row_sha256_t0": r13_modes[
            "separating_composite_stage_a"
        ]["ring_row_sha256_t0"],
        "interface_pair_initial_row_sha256_match": r13_modes[
            "separating_composite_stage_a"
        ]["ring_row_sha256_t0"]
        == perturbation["r110_interface_pair_ring"]["reference"][
            "initial_word_sha256"
        ],
    }

    # --- A4 bench ---
    bench_counts = bench["counts"]
    bench_sel = {
        "proxy_perturbation_outcomes_total": bench_counts[
            "proxy_perturbation_outcomes_total"
        ],
        "proxy_region_damage_outcomes_total": bench_counts[
            "proxy_region_damage_outcomes_total"
        ],
        "proxy_neighbor_repair_outcomes_total": bench_counts[
            "proxy_neighbor_repair_outcomes_total"
        ],
        "proxy_recruitment_outcomes_total": bench_counts[
            "proxy_recruitment_outcomes_total"
        ],
        "proxy_species_tested_total": bench_counts["proxy_species_tested_total"],
        "proxy_maintenance_checks_total": bench_counts[
            "proxy_maintenance_checks_total"
        ],
    }
    round14_bench = {
        "committed_counts": bench_sel,
        "named_construct_glider_match": baseline["rule110_glider_line"][
            "bench_comparison"
        ]["exact_match"],
        "named_construct_car_match": baseline["rule184_car_line"][
            "bench_comparison"
        ]["exact_match"],
        "committed_interface_pair_diff_counts": bench["constructs"][
            "rule110_shifted_ether_pair"
        ]["diff_counts_at_sample_times"],
        "interface_pair_diff_counts_t0_t84_match": bench["constructs"][
            "rule110_shifted_ether_pair"
        ]["diff_counts_at_sample_times"][:2]
        == perturbation["r110_interface_pair_ring"]["reference"][
            "diff_counts_at_sample_times"
        ][:2],
        "note": "A4 proxy numbers are over a different declared species/cell/"
        "horizon panel (24-step proxies on discovered molecules); B1 numbers "
        "are over the explicitly declared glider/car/interface constructs. "
        "Only the named concrete constructs are directly compared cell-by-cell.",
    }

    # --- A1 org formalism ---
    car_pred = form["dynamical_cases"]["rule184_car"]["predicate_evaluation"][
        "derived"
    ]["component_truths"]
    ones_cases = form["organization_cases"]["ones_all_ones"]["cases"]
    ones_baseline = ones_cases["ones_baseline_single"]["predicate_evaluation"][
        "predicate_vector"
    ]
    ones_recover = ones_cases["ones_recover_no_repair"]["predicate_evaluation"][
        "predicate_vector"
    ]
    ones_repair = ones_cases["ones_repair_no_recover"]["predicate_evaluation"][
        "predicate_vector"
    ]
    r232 = perturbation["r232_all_ones_ring"]
    r54_single = perturbation["r54_interface_org_ring"]["single_cell"]
    car_ring_single = perturbation["r184_car_ring"]["single_cell"]
    round14_org_formalism = {
        "extracted": {
            "rule184_car_predicates": car_pred,
            "ones_baseline_vector": ones_baseline,
            "ones_recover_no_repair_vector": ones_recover,
            "ones_repair_no_recover_vector": ones_repair,
            "notable_results": form["summary"]["notable_results"],
        },
        "consistency": {
            "car_persist_without_perturbation_recovery": (
                car_pred["PERSIST"] is True
                and car_pred["PERTURB_RECOVER"] is False
                and car_pred["REPAIR"] is False
                and car_ring_single["restored_count"] == 0
            ),
            "rule232_single_hole_repair_positive": (
                ones_baseline["MAINTAIN"] is True
                and r232["single_holes"]["restored_count"]
                == len(r232["single_holes"]["details"])
            ),
            "rule232_block_holes_no_repair": (
                ones_recover["PERTURB_RECOVER"] is True
                and ones_recover["REPAIR"] is False
                and r232["adjacent_pair_holes"]["restored_count"] == 0
                and r232["block_holes"]["restored_count"] == 0
            ),
            "rule232_single_vs_block_separation": (
                ones_repair["REPAIR"] is True
                and ones_repair["PERTURB_RECOVER"] is False
                and r232["single_holes"]["restored_count"] > 0
                and r232["adjacent_pair_holes"]["restored_count"] == 0
            ),
        },
        "note": "B1 Rule-232 witness is the same declared homogeneous ring-16 "
        "family as A1; B1 adds single-hole/pair-hole/block outcome tables across "
        "all 16 cells and 12 block placements.",
    }

    # --- A2 org discovery ---
    round14_org_discovery = {
        "extracted": disc["summary"],
        "comparison": {
            "b1_does_not_change_stage_a_closure_classes": True,
            "rule110_stage_a_class": disc["summary"]["rule110_primary_class"],
            "b1_rule110_finding": "the declared localized glider seed is "
            "persistent without perturbation and has a nonempty single-cell "
            "restoration basin in the ether and near-glider cells within the "
            "declared window/horizon, while no full algebraic organization "
            "realization was claimed by B1",
            "rule54_stage_a_class": disc["summary"]["rule54_control_class"],
            "b1_rule54_finding": "the declared ring-320 5-interface "
            "organization is exactly recurrent (period 250, shift 238) and "
            "recruits an exogenous charge-4 droplet into 7- then 9-interface "
            "cycles; this is an explicit construct witness, not a Stage-A "
            "closure reclassification",
            "rule184_stage_a_class": disc["summary"]["rule184_control_class"],
            "b1_rule184_finding": "the single-car mode is not restored under "
            "single-cell/region/component damage, obstructed exactly by ring "
            "particle-number conservation",
        },
    }

    # --- A3 panel org ---
    a3_by_rule = {int(r["rule"]): r for r in panel["panel_results"]}
    a3_summary = {}
    for rule in (110, 54, 184, 170, 204, 0, 255):
        row = a3_by_rule[rule]
        m = row["maintenance"]
        a3_summary[str(rule)] = {
            "category": row["classification"]["category"],
            "criteria": m["candidate_criteria"],
            "perturbation_recovery": [
                m["perturbation_recovery"]["recovered"],
                m["perturbation_recovery"]["trials"],
            ],
            "deletion_repair": [
                m["deletion_repair"]["recovered"],
                m["deletion_repair"]["trials"],
            ],
            "resource_recruitment": m["resource_recruitment"].get(
                "recruited", m["resource_recruitment"].get("trials")
            ),
        }
    round14_panel_org = {
        "extracted": {
            "category_counts": panel["counts"]["category_counts"],
            "organizationally_self_maintaining_candidate_rules": panel["counts"][
                "organizationally_self_maintaining_candidate_rules"
            ],
            "categories_by_rule": {
                str(r["rule"]): r["classification"]["category"]
                for r in panel["panel_results"]
            },
            "maintenance": a3_summary,
        },
        "comparison": {
            "panel_candidate_count_still_zero": panel["counts"][
                "organizationally_self_maintaining_candidate_rules"
            ]
            == [],
            "rule184_consistent_no_restoration": (
                a3_by_rule[184]["maintenance"]["perturbation_recovery"][
                    "recovered"
                ]
                == 0
                and car_ring_single["restored_count"] == 0
            ),
            "rule54_different_declared_constructs": {
                "a3_primary_species_perturbation_recovery": [
                    a3_by_rule[54]["maintenance"]["perturbation_recovery"][
                        "recovered"
                    ],
                    a3_by_rule[54]["maintenance"]["perturbation_recovery"][
                        "trials"
                    ],
                ],
                "b1_organization_ring_single_cell_restored": [
                    r54_single["restored_count"],
                    len(r54_single["details"]),
                ],
                "note": "A3 used bounded 20-step single-species probes on one "
                "primary species; B1 uses the full 320-cell ring-320 "
                "5-interface organization with 1000-step exact cycle-target "
                "classification; counts are not expected to coincide.",
            },
            "no_panel_reclassification_claim": True,
        },
    }

    # --- A5 competitive-org overlap (independent same-construct witness) ---
    a5_org = a5["rule54_organization"]
    a5_single = a5["summary"]["single_cell_perturbation"]
    a5_region = a5["summary"]["region_perturbation"]
    a5_rec = a5["recruitment"]
    a5_rec_summary = a5["summary"]["recruitment"]
    r54 = perturbation["r54_interface_org_ring"]
    our_single_restored = _glider_restored_cells(r54["single_cell"])
    our_single_exact = sum(
        1
        for d in r54["single_cell"]["details"]
        if d["outcome"] == "restored_exact"
    )
    our_single_class = sum(
        1
        for d in r54["single_cell"]["details"]
        if d["outcome"] == "restored_class"
    )
    starts = constructs.CAPS["rule54_region_starts"]
    lengths = constructs.CAPS["rule54_region_lengths"]
    matched_region = [
        d
        for d in r54["region_scan"]["details"]
        if d.get("kind") == "flip_region"
        and int(d.get("start")) in starts
        and int(d.get("length")) in lengths
    ]
    our_region_dynamic = sum(1 for d in matched_region if d["restored"])
    our_region_initial = sum(
        1 for d in matched_region if d["initial_class_member"]
    )
    our_region_exact = sum(
        1 for d in matched_region if d["outcome"] == "restored_exact"
    )
    a5_pl = a5_rec["position_length_scan_q4"]
    a5_pl_map = {
        (int(e["position"]), int(e["length"])): e["seed_row_sha256"]
        for e in a5_pl
    }
    pl_cases = recruitment["r54_interface_org_ring"]["position_length_scan"]
    pl_seed_matches = sum(
        1
        for c in pl_cases
        if c["seed_row_sha256"] == a5_pl_map[(c["position"], c["length"])]
    )
    a5_iter = a5_rec["iterated_recruitment"]
    a5_iter_map = {int(e["insert_position"]): e["seed_row_sha256"] for e in a5_iter}
    our_iter = recruitment["r54_interface_org_ring"]["iterated_recruitment"]
    iter_seed_matches = sum(
        1
        for c in our_iter
        if c["seed_row_sha256"] == a5_iter_map[c["position"]]
    )
    our_q4_cycle = next(
        c for c in recruitment["r54_interface_org_ring"]["charge_scan"] if c["charge"] == 4
    )
    round14_competitive_org = {
        "extracted": {
            "initial_row_sha256": a5_org["initial_row_sha256"],
            "recurrence_period": a5_org["recurrence"]["period"],
            "recurrence_shift": a5_org["recurrence"]["shift"],
            "x250_row_sha256": a5_org["x250_row_sha256"],
            "single_cell_summary": a5_single,
            "region_perturbation_summary": a5_region,
            "recruitment_summary": a5_rec_summary,
            "organization_witness": a5["summary"]["organization_witness"],
        },
        "comparison": {
            "initial_row_sha256_match": a5_org["initial_row_sha256"]
            == r54["reference"]["initial_word_sha256"],
            "x250_row_sha256_match": a5_org["x250_row_sha256"]
            == r54["reference"]["x250_row_sha256"],
            "recurrence_period_shift_match": [
                a5_org["recurrence"]["period"],
                a5_org["recurrence"]["shift"],
            ]
            == [
                r54["reference"]["recurrence"]["period"],
                r54["reference"]["recurrence"]["shift"],
            ],
            "single_cell_restored_cells_match": a5_single["restored_cells"]
            == our_single_restored,
            "single_cell_exact_gauge_counts": {
                "a5_exact": a5_single["exact_dynamic_restored"],
                "a5_gauge": a5_single["gauge_dynamic_restored"],
                "b1_exact": our_single_exact,
                "b1_gauge": our_single_class,
                "match": (
                    a5_single["exact_dynamic_restored"] == our_single_exact
                    and a5_single["gauge_dynamic_restored"] == our_single_class
                ),
            },
            "region_matched_cases": len(matched_region),
            "region_counts": {
                "a5_scanned": a5_region["scanned"],
                "a5_dynamic_restored": a5_region["dynamic_restored"],
                "a5_exact_dynamic_restored": a5_region["exact_dynamic_restored"],
                "a5_initial_gauge": a5_region["initial_gauge"],
                "b1_dynamic_restored": our_region_dynamic,
                "b1_exact_dynamic_restored": our_region_exact,
                "b1_initial_gauge": our_region_initial,
                "match": (
                    a5_region["dynamic_restored"] == our_region_dynamic
                    and a5_region["exact_dynamic_restored"] == our_region_exact
                    and a5_region["initial_gauge"] == our_region_initial
                ),
            },
            "recruitment_q4_cycle_period_shift_match": [
                our_q4_cycle["cycle"].get("period"),
                our_q4_cycle["cycle"].get("canonical_shift"),
            ]
            == [
                a5_rec["q4_recruited_organization"]["cycle"]["period"],
                a5_rec["q4_recruited_organization"]["cycle"]["shift"],
            ],
            "recruitment_iterated_periods_match": sorted(
                int(c["cycle"].get("period")) for c in our_iter
            )
            == sorted(
                int(c["cycle"].get("period")) for c in a5_iter
            ),
            "recruitment_iterated_shifts_match": sorted(
                int(c["cycle"].get("canonical_shift")) for c in our_iter
            )
            == sorted(
                int(c["cycle"].get("shift")) for c in a5_iter
            ),
            "position_length_seed_hash_matches": pl_seed_matches,
            "position_length_seed_hash_total": len(pl_cases),
            "iterated_seed_hash_matches": iter_seed_matches,
            "iterated_seed_hash_total": len(our_iter),
            "interface_counts_match": [
                5,
                int(our_q4_cycle["cycle_inventory"]["max_interface_count"]),
                max(
                    int(c["cycle_inventory"]["max_interface_count"])
                    for c in our_iter
                ),
            ]
            == a5_rec_summary["iterated_interface_counts"],
        },
    }

    return {
        "round13_cybernetics": round13,
        "round14_bench": round14_bench,
        "round14_org_formalism": round14_org_formalism,
        "round14_org_discovery": round14_org_discovery,
        "round14_panel_org": round14_panel_org,
        "round14_competitive_org": round14_competitive_org,
    }


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------


def build_checks(
    baseline: Dict[str, object],
    perturbation: Dict[str, object],
    damage: Dict[str, object],
    recruitment: Dict[str, object],
    panel_controls: Dict[str, object],
    control_lemmas: Dict[str, object],
    comparisons: Dict[str, object],
    prior: Dict[str, Dict[str, object]],
) -> Dict[str, object]:
    checks: Dict[str, List[Dict[str, object]]] = {}

    # Baseline reproduction
    gl_base = baseline["rule110_glider_line"]
    car_base = baseline["rule184_car_line"]
    _check(
        checks,
        "baseline_reproduction",
        "glider_round13_counts_7_spreading_1_annihilate_0_identical",
        gl_base["round13_style_outcome_counts"]
        == {"annihilates": 1, "spreading": 7}
        and gl_base["restored_count"] == 0
        and gl_base["identical_count"] == 0,
        str(gl_base["round13_style_outcome_counts"]),
    )
    _check(
        checks,
        "baseline_reproduction",
        "glider_round13_per_cell_exact_match",
        gl_base["round13_comparison"]["exact_match"] is True,
        f"{gl_base['round13_comparison']['per_cell_exact_matches']}/8",
    )
    _check(
        checks,
        "baseline_reproduction",
        "glider_bench_per_cell_exact_match",
        gl_base["bench_comparison"]["exact_match"] is True,
        f"{gl_base['bench_comparison']['per_cell_exact_matches']}/8",
    )
    _check(
        checks,
        "baseline_reproduction",
        "glider_closed_form_verified",
        gl_base["closed_form_check"]["verified"] is True
        and gl_base["closed_form_check"]["mismatches"] == 0,
        str(gl_base["closed_form_check"]),
    )
    _check(
        checks,
        "baseline_reproduction",
        "car_round13_counts_6_bounded_1_annihilate_0_restored",
        car_base["round13_style_outcome_counts"]
        == {"annihilates": 1, "bounded_other": 6}
        and car_base["restored_count"] == 0,
        str(car_base["round13_style_outcome_counts"]),
    )
    _check(
        checks,
        "baseline_reproduction",
        "car_round13_and_bench_per_cell_exact",
        car_base["round13_comparison"]["exact_match"] is True
        and car_base["bench_comparison"]["exact_match"] is True,
        "7/7 both",
    )
    _check(
        checks,
        "baseline_reproduction",
        "car_closed_form_verified",
        car_base["closed_form_check"]["verified"] is True
        and car_base["closed_form_check"]["mismatches"] == 0,
        str(car_base["closed_form_check"]),
    )

    # Constructs / reference certificates
    gl = perturbation["r110_glider_line"]
    gr = perturbation["r110_glider_ring"]
    org = perturbation["r54_interface_org_ring"]
    wall = perturbation["r184_alternating_wall_ring"]
    _check(
        checks,
        "constructs_reference",
        "glider_line_extended_restored_cells_143_166_168",
        sorted(
            int(d["flip_cell"])
            for d in gl["extended_single_cell"]["details"]
            if d["restored"]
        )
        == [143, 166, 168],
        "cells [143, 166, 168]",
    )
    _check(
        checks,
        "constructs_reference",
        "glider_line_full_scan_counts",
        gl["full_window_single_cell"]["outcome_counts"]
        == {
            "annihilated_to_background": 5,
            "restored_exact": 204,
            "spreading": 391,
        },
        str(gl["full_window_single_cell"]["outcome_counts"]),
    )
    _check(
        checks,
        "constructs_reference",
        "glider_line_interior_causal_cone_clean",
        gl["full_window_single_cell"]["interior_causal_cone"][
            "outcome_counts"
        ]
        == {
            "annihilated_to_background": 5,
            "restored_exact": 160,
            "spreading": 315,
        }
        and gl["full_window_single_cell"]["interior_causal_cone"][
            "restored_count"
        ]
        == 160,
        "480-cell cone [60,539]: 160 restored, 315 spreading, 5 annihilated",
    )
    _check(
        checks,
        "constructs_reference",
        "glider_ring_canonical_cycle_3_shift_2",
        gr["canonical_cycle"]
        == {"period": 3, "shift": 2, "transient": 0},
        str(gr["canonical_cycle"]),
    )
    _check(
        checks,
        "constructs_reference",
        "glider_ring_exact_cycle_903",
        gr["exact_cycle"]["kind"] == "cycle"
        and gr["exact_cycle"]["period"] == 903,
        str(gr["exact_cycle"]),
    )
    _check(
        checks,
        "constructs_reference",
        "glider_ring_full_scan_counts",
        gr["full_ring_single_cell"]["outcome_counts"]
        == {"cap_no_cycle": 314, "decayed_to_background": 8, "restored_exact": 280},
        str(gr["full_ring_single_cell"]["outcome_counts"]),
    )
    ip = perturbation["r110_interface_pair_ring"]
    _check(
        checks,
        "constructs_reference",
        "interface_pair_initial_sha_and_diff_counts",
        ip["reference"]["initial_row_matches_committed_ring1120"] is True
        and ip["reference"]["diff_counts_at_sample_times"][:2] == [11, 67]
        and ip["reference"]["diff_counts_at_sample_times"][2] == 91,
        str(ip["reference"]["diff_counts_at_sample_times"]),
    )
    _check(
        checks,
        "constructs_reference",
        "interface_pair_perturbation_outcome_table",
        ip["single_cell"]["outcome_counts"]
        == {
            "cap_no_cycle": 3,
            "initial_class_member": 4,
            "restored_class": 5,
            "restored_exact": 1,
        }
        and ip["component_ops"]["outcome_counts"]
        == {"cap_no_cycle": 1, "initial_class_member": 4, "restored_class": 1}
        and ip["timed"]["outcome_counts"]
        == {"cap_no_cycle": 3, "initial_class_member": 1, "restored_exact": 1},
        f"single={ip['single_cell']['outcome_counts']}, "
        f"component={ip['component_ops']['outcome_counts']}, "
        f"timed={ip['timed']['outcome_counts']}",
    )
    _check(
        checks,
        "constructs_reference",
        "rule54_initial_and_x250_hashes_match_committed",
        org["reference"]["matches_committed_initial_sha256"] is True
        and org["reference"]["matches_committed_x250_sha256"] is True,
        org["reference"]["initial_word_sha256"][:16],
    )
    _check(
        checks,
        "constructs_reference",
        "rule54_recurrence_and_target_set",
        org["reference"]["recurrence"]["failures"] == 0
        and org["reference"]["target_rows_count"] == 80000,
        f"period={org['reference']['recurrence']['period']} "
        f"shift={org['reference']['recurrence']['shift']}",
    )
    _check(
        checks,
        "constructs_reference",
        "rule54_base_cycle_inventory_matches_window10_witness",
        org["base_cycle_inventory"]["count_distribution"]
        == {"3": 48, "4": 16, "5": 186}
        and org["base_cycle_inventory"]["free_time_multisets"]
        == ["[('Q1', 4), ('Q4', 1)]"]
        and org["base_cycle_inventory"]["interaction_episode_count"] == 4,
        str(org["base_cycle_inventory"]["count_distribution"]),
    )
    _check(
        checks,
        "constructs_reference",
        "alternating_wall_reference_cycle_35_2",
        wall["reference_cycle"]
        == {"kind": "cycle", "transient": 35, "period": 2},
        str(wall["reference_cycle"]),
    )

    # Perturbation
    _check(
        checks,
        "perturbation",
        "glider_line_multi_bit_and_region_counts",
        gl["multi_bit_pairs"]["size"] == 66
        and gl["multi_bit_pairs"]["restored_count"] == 0
        and gl["multi_bit_triples"]["size"] == 20
        and gl["multi_bit_triples"]["restored_count"] == 1
        and gl["region_scan"]["size"] == 36,
        f"pairs={gl['multi_bit_pairs']['outcome_counts']}, "
        f"triples={gl['multi_bit_triples']['outcome_counts']}",
    )
    _check(
        checks,
        "perturbation",
        "glider_line_timed_no_comoving_restoration",
        gl["timed_comoving"]["restored_count"] == 0
        and gl["timed_fixed_cell"]["restored_count"] == 1,
        f"comoving={gl['timed_comoving']['outcome_counts']}, "
        f"fixed={gl['timed_fixed_cell']['outcome_counts']}",
    )
    _check(
        checks,
        "perturbation",
        "car_line_extended_no_restoration",
        perturbation["r184_car_line"]["extended_single_cell"][
            "restored_count"
        ]
        == 0,
        str(perturbation["r184_car_line"]["extended_single_cell"]["outcome_counts"]),
    )
    _check(
        checks,
        "perturbation",
        "car_ring_full_scan_no_restoration",
        perturbation["r184_car_ring"]["single_cell"]["restored_count"] == 0
        and perturbation["r184_car_ring"]["single_cell"]["outcome_counts"][
            "decayed_to_background"
        ]
        == 1
        and perturbation["r184_car_ring"]["single_cell"]["outcome_counts"][
            "other_cycle"
        ]
        == 1,
        str(perturbation["r184_car_ring"]["single_cell"]["outcome_counts"]),
    )
    _check(
        checks,
        "perturbation",
        "alternating_wall_all_perturbations_enter_other_cycle",
        wall["single_cell"]["outcome_counts"] == {"other_cycle": 80}
        and wall["timed"]["outcome_counts"] == {"other_cycle": 14},
        f"single={wall['single_cell']['outcome_counts']}, "
        f"timed={wall['timed']['outcome_counts']}",
    )
    _check(
        checks,
        "perturbation",
        "rule54_single_cell_restored_cells_39_41_43",
        sorted(
            int(d["flip_cell"])
            for d in org["single_cell"]["details"]
            if d["restored"]
        )
        == [39, 41, 43]
        and org["single_cell"]["restored_count"] == 3,
        "exact 2 + gauge 1 out of 320",
    )
    _check(
        checks,
        "perturbation",
        "rule54_region_scan_counts",
        org["region_scan"]["size"] == 44
        and org["region_scan"]["restored_count"] == 2
        and org["region_scan"]["initial_class_member_count"] == 1,
        str(org["region_scan"]["outcome_counts"]),
    )
    _check(
        checks,
        "perturbation",
        "rule54_timed_restoration",
        org["timed"]["restored_count"] == 1
        and org["timed"]["outcome_counts"].get("other_cycle", 0) == 1,
        str(org["timed"]["outcome_counts"]),
    )
    r232 = perturbation["r232_all_ones_ring"]
    _check(
        checks,
        "perturbation",
        "rule232_repair_positive_single_holes_only",
        r232["single_holes"]["restored_count"] == 16
        and r232["adjacent_pair_holes"]["restored_count"] == 0
        and r232["nonadjacent_two_holes"]["restored_count"] == 3
        and r232["block_holes"]["restored_count"] == 0,
        f"single=16/16, pair=0/16, nonadj=3/3, blocks=0/12",
    )

    # Damage repair
    _check(
        checks,
        "damage_repair",
        "all_damage_sections_present",
        set(damage.keys())
        == {
            "r110_glider_line",
            "r110_glider_ring",
            "r110_interface_pair_ring",
            "r184_car_line",
            "r184_car_ring",
            "r184_alternating_wall_ring",
            "r54_interface_org_ring",
            "r232_all_ones_ring",
        },
        "8 constructs",
    )
    car_ring_ops = damage["r184_car_ring"]["component_and_damage_ops"]
    delete_car = next(
        op
        for op in car_ring_ops["operations"]
        if op.get("label") == "delete_car_cell20"
    )
    _check(
        checks,
        "damage_repair",
        "car_ring_component_deletion_obstructed",
        delete_car["outcome"] == "decayed_to_background"
        and delete_car["restored"] is False,
        "delete car cell 20 -> 0 particles, never returns to class",
    )
    org_ops = damage["r54_interface_org_ring"]["component_and_damage_ops"]
    erase_all = next(
        op
        for op in org_ops["operations"]
        if op.get("label") == "erase_all_walls_to_background"
    )
    _check(
        checks,
        "damage_repair",
        "rule54_erase_all_walls_not_repaired",
        erase_all["outcome"] == "decayed_to_background"
        and erase_all["restored"] is False,
        "pure background initial state -> no component regeneration",
    )
    r232_damage = damage["r232_all_ones_ring"]["component_and_damage_ops"]
    _check(
        checks,
        "damage_repair",
        "rule232_damage_repaired_single_not_pair",
        r232_damage["repaired_count"] == 16,
        f"repaired={r232_damage['repaired_count']}/{r232_damage['total_ops']} "
        "(16 single holes only)",
    )

    # Recruitment
    r54_rec = recruitment["r54_interface_org_ring"]
    _check(
        checks,
        "recruitment",
        "rule54_only_charge4_recruited",
        r54_rec["recruited_charges"] == [4]
        and r54_rec["charge_scan_recruited_count"] == 1,
        f"charge_scan recruited={r54_rec['recruited_charges']}",
    )
    q4 = next(c for c in r54_rec["charge_scan"] if c["charge"] == 4)
    _check(
        checks,
        "recruitment",
        "rule54_q4_cycle_252_shift240_7_interfaces",
        q4["cycle"]["period"] == 252
        and q4["cycle"]["canonical_shift"] == 240
        and q4["cycle_inventory"]["max_interface_count"] == 7
        and q4["cycle_inventory"]["max_count_multisets"]
        == ["[('Q1', 4), ('Q4', 3)]"],
        "period=252, shift=240, Q1=4,Q4=3",
    )
    non_q4 = [c for c in r54_rec["charge_scan"] if c["charge"] != 4]
    _check(
        checks,
        "recruitment",
        "rule54_non_q4_charges_cap_no_cycle",
        all(c["cycle"]["kind"] == "cap_no_cycle" for c in non_q4)
        and len(non_q4) == 6,
        "q in {1,2,3,5,6,7} all cap_no_cycle at horizon 1500",
    )
    it = r54_rec["iterated_recruitment"]
    _check(
        checks,
        "recruitment",
        "rule54_iterated_two_q4_cycles_254_shift242_9_interfaces",
        all(c["recruited"] for c in it)
        and all(c["cycle"]["period"] == 254 for c in it)
        and all(c["cycle"]["canonical_shift"] == 242 for c in it)
        and all(c["cycle_inventory"]["max_interface_count"] == 9 for c in it),
        "positions [100,20]: period 254, shift 242, Q1=4,Q4=5",
    )
    pl = r54_rec["position_length_scan"]
    _check(
        checks,
        "recruitment",
        "rule54_position_length_cycles_vs_recruited",
        sum(1 for c in pl if c["cycle"]["kind"] == "cycle") == 6
        and r54_rec["position_length_recruited_count"] == 3
        and all(
            c["cycle"]["kind"] == "cap_no_cycle"
            for c in pl
            if c["length"] == 4
        ),
        "6/9 cycles (all len 8/12), 3/9 strict recruited (len 8); "
        "len 12 flagged detector aliasing (max count 8 vs expected 7)",
    )
    ro = r54_rec["resource_only_negative_control"]
    _check(
        checks,
        "recruitment",
        "rule54_resource_without_organization_not_recruited",
        ro["recruited"] is False
        and ro["cycle"]["period"] == 2
        and ro["initial_interface_inventory"]["charge_multiset"] == {"Q4": 2},
        "pure background + q=4 droplet: 2 Q4 walls, period 2",
    )
    car_rec = recruitment["r184_car_ring_and_line"]
    _check(
        checks,
        "recruitment",
        "car_ring_tokens_never_recruited_popcount_obstruction",
        car_rec["ring_recruited_count"] == 0
        and car_rec["ring_target_class_restored_count"] == 0
        and all(
            c["popcount_unique_over_horizon"] == [c["initial_popcount"]]
            for c in car_rec["ring_token_cases"]
        ),
        "7 token cases: popcount constant 1+k, 0 target hits",
    )
    _check(
        checks,
        "recruitment",
        "car_line_boundary_tokens_not_recruited",
        car_rec["line_boundary_recruited_count"] == 0
        and all(c["window_boundary_touched"] for c in car_rec["line_boundary_cases"])
        and all(c["target_class_restored"] for c in car_rec["line_boundary_cases"]),
        "tokens at cells 158/159 exit open boundary; class returns but no net uptake",
    )
    gl_rec = recruitment["r110_glider_line"]
    _check(
        checks,
        "recruitment",
        "glider_one_interior_uptake_token_and_boundary_excluded",
        gl_rec["recruited_count"] == 1
        and any(
            c["pos"] == 140 and c["recruited_uptake_with_maintenance"]
            for c in gl_rec["cases"]
        )
        and sum(
            1
            for c in gl_rec["cases"]
            if c.get("window_boundary_touched")
            and c["recruited_uptake_with_maintenance"]
        )
        == 0,
        "pos 140 restored exact at t=13 without boundary touch; pos 0/599 excluded",
    )
    ip_rec = recruitment["r110_interface_pair_ring"]
    _check(
        checks,
        "recruitment",
        "interface_pair_token_uptake_with_maintenance",
        ip_rec["case_count"] == 3
        and ip_rec["recruited_count"] == 2
        and any(
            c["cell"] == 560
            and c["recruited_uptake_with_maintenance"]
            and c["first_exact_return_time"] == 13
            for c in ip_rec["cases"]
        )
        and any(
            c["cell"] == 900
            and c["recruited_uptake_with_maintenance"]
            and c["first_exact_return_time"] == 83
            for c in ip_rec["cases"]
        ),
        "cells 560 and 900 restore exact at t=13/83; cut cell 281 is "
        "initial_class_member and not counted",
    )
    vac = recruitment["rule0_rule255_vacuity"]
    _check(
        checks,
        "recruitment",
        "rule0_rule255_vacuous_absorption_no_recruitment",
        all(c["absorbed_to_uniform_in_one_step"] for c in vac["injection_cases"])
        and vac["recruited_count"] == 0,
        "2 rules, absorbed in 1 step",
    )
    r90 = recruitment["rule90_resource_only"]
    _check(
        checks,
        "recruitment",
        "rule90_spreading_resource_only_negative_control",
        r90["spans_equal_2t_plus_1_until_ring_wrap"] is True
        and r90["recruited"] is False,
        f"spans={r90['spans'][:5]}...",
    )

    # Panel controls
    expected_panel = {
        "0": {"absorbed_to_background": 4},
        "255": {"absorbed_to_background": 4},
        "170": {"bounded_persistent_defect": 4},
        "204": {"bounded_persistent_defect": 4},
        "30": {"spreading_defect": 4},
        "45": {"spreading_defect": 4},
        "22": {"spreading_defect": 4},
        "90": {"spreading_defect": 4},
        "60": {"spreading_defect": 4},
        "102": {"spreading_defect": 4},
    }
    for rule, want in expected_panel.items():
        _check(
            checks,
            "panel_controls",
            f"panel_control_rule_{rule}_{list(want.keys())[0]}",
            panel_controls[rule]["outcome_counts"] == want,
            str(panel_controls[rule]["outcome_counts"]),
        )
    _check(
        checks,
        "panel_controls",
        "panel_control_all_backgrounds_pure_shift",
        all(
            panel_controls[r]["background"]["pure_shift"] is True
            for r in panel_controls
        ),
        "10 control backgrounds certified",
    )

    # Control lemmas
    for item in control_lemmas["checks"]:
        _check(
            checks,
            "control_lemmas",
            item["name"],
            item["passed"],
            item["detail"],
        )

    # Prior-data provenance and consistency
    for key, rel in PRIOR_FILES.items():
        info = prior[key]
        _check(
            checks,
            "prior_data",
            f"provenance_{key}_hash_recorded",
            isinstance(info["sha256"], str) and len(info["sha256"]) == 64,
            f"{rel} bytes={info['bytes']} sha256={info['sha256'][:16]}",
        )
    _check(
        checks,
        "prior_data",
        "round13_exact_reproduction",
        comparisons["round13_cybernetics"]["glider_exact_match"] is True
        and comparisons["round13_cybernetics"]["car_exact_match"] is True,
        "8/8 glider, 7/7 car per-cell matches",
    )
    _check(
        checks,
        "prior_data",
        "bench_named_constructs_exact_match",
        comparisons["round14_bench"]["named_construct_glider_match"] is True
        and comparisons["round14_bench"]["named_construct_car_match"] is True
        and comparisons["round14_bench"][
            "interface_pair_diff_counts_t0_t84_match"
        ]
        is True
        and comparisons["round13_cybernetics"][
            "interface_pair_initial_row_sha256_match"
        ]
        is True,
        "glider 8/8, car 7/7, interface pair t0/t84 diff [11,67] and sha match",
    )
    _check(
        checks,
        "prior_data",
        "formalism_consistency_all_true",
        all(
            comparisons["round14_org_formalism"]["consistency"].values()
        ),
        str(comparisons["round14_org_formalism"]["consistency"]),
    )
    _check(
        checks,
        "prior_data",
        "panel_org_candidate_count_still_zero",
        comparisons["round14_panel_org"]["comparison"][
            "panel_candidate_count_still_zero"
        ]
        is True,
        "Stage-A panel candidate rules []",
    )
    a5 = comparisons["round14_competitive_org"]["comparison"]
    _check(
        checks,
        "prior_data",
        "competitive_org_independent_overlap_matches",
        a5["initial_row_sha256_match"]
        and a5["x250_row_sha256_match"]
        and a5["recurrence_period_shift_match"]
        and a5["single_cell_restored_cells_match"]
        and a5["single_cell_exact_gauge_counts"]["match"]
        and a5["region_counts"]["match"]
        and a5["recruitment_q4_cycle_period_shift_match"]
        and a5["recruitment_iterated_periods_match"]
        and a5["recruitment_iterated_shifts_match"]
        and a5["interface_counts_match"]
        and a5["position_length_seed_hash_matches"] == 9
        and a5["iterated_seed_hash_matches"] == 2,
        "initial/x250 hashes, recurrence, single-cell [39,41,43], region 2/1/1, "
        "recruitment periods [250,252,254], seed hashes 11/11",
    )

    section_summary = {}
    total = 0
    failures = 0
    for section, items in checks.items():
        ok = sum(1 for item in items if item["passed"])
        section_summary[section] = {
            "checks": len(items),
            "failures": len(items) - ok,
        }
        total += len(items)
        failures += len(items) - ok
    return {
        "sections": checks,
        "checks_summary": section_summary,
        "checks_total": total,
        "checks_failures": failures,
        "all_passed": failures == 0,
    }


# ---------------------------------------------------------------------------
# Collect results document
# ---------------------------------------------------------------------------


CONVENTIONS: Dict[str, object] = {
    "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
    "ring": "cell i is bit i, cell 0 leftmost; neighbours (i-1,i+1 mod N)",
    "line": "cells 0..N-1 with declared pure-shift background padding at the "
    "outside neighbours each time step (exact infinite-background padding); "
    "perturbations may touch the declared window boundary and this is flagged",
    "shift": "shift_s(w)[i] = w[(i - s) mod N] (pattern moves right for s > 0)",
    "background": "primitive word w minimal spatial period p with "
    "F_R(w)=shift_s(w); temporal period L=p/gcd(p,s); "
    "B_t[i]=w[(i - s*t - phi) mod p]; raw s and signed representative recorded",
    "defect": "D_t = X_t XOR B_t relative to declared background phase",
    "interface_detector": "declared sharp-window detector: cut c is a "
    "candidate interface iff the cyclic left window [c-window,c) matches a "
    "unique phase phi_L and the cyclic right window [c,c+window) matches a "
    "unique phase phi_R != phi_L; consecutive candidates with gap <= window and "
    "the same phase pair collapse; window declared (10 for Rule-54)",
    "target_classes": "declared per construct: mode-shape up to p-multiple "
    "translation (glider line), single-defect count 1 (car), rotation orbit of "
    "the exact canonical cycle (glider ring period-3 phases; Rule-54 250-cycle "
    "rows), all-ones (Rule-232), alternating contiguous interval (Rule-184 "
    "wall), popcount 1 (car ring), two-domain cyclic arc with declared phase "
    "delta 8 including its cut-slack window (Rule-110 interface pair)",
    "restoration": "restored_exact iff perturbed row equals the unperturbed "
    "reference row at the same time t > t_start; restored_class iff it enters "
    "the declared target class at t > t_start without being an initial "
    "class member; identical_no_effect and initial_class_member are recorded "
    "separately and never counted as repair",
    "recruitment": "two declared operational predicates: (i) uptake with "
    "maintenance: an injected exogenous token causes a trajectory to return to "
    "the original target class strictly after injection without touching the "
    "declared open window boundary; (ii) growth recruitment: injection of a "
    "phase droplet produces an exact canonical cycle whose maximum detected "
    "interface inventory equals the constructed wall count, is unique, "
    "contains the injected charge and preserves the original {Q1,Q4} "
    "vocabulary with more components than the baseline (5 -> 7 -> 9)",
    "equivalence": "spatial translation is a gauge for ring targets; temporal "
    "cycle phase is a gauge for cycle targets; reflection is not used",
    "arithmetic": "exact integer/Boolean/finite-state enumeration and SHA-256 "
    "over deterministic ASCII; no floating point, no RNG, no wall clock",
}


def build_counts(
    baseline: Dict[str, object],
    perturbation: Dict[str, object],
    damage: Dict[str, object],
    recruitment: Dict[str, object],
    panel_controls: Dict[str, object],
    control_lemmas: Dict[str, object],
    checks: Dict[str, object],
) -> Dict[str, object]:
    baseline_tests = len(baseline["rule110_glider_line"]["details"]) + len(
        baseline["rule184_car_line"]["details"]
    )
    perturbation_tests = _outcome_entries(perturbation)
    damage_ops = sum(
        int(damage[name]["component_and_damage_ops"]["total_ops"])
        for name in damage
    )
    r54_rec = recruitment["r54_interface_org_ring"]
    car_rec = recruitment["r184_car_ring_and_line"]
    recruitment_cases = (
        len(r54_rec["charge_scan"])
        + len(r54_rec["position_length_scan"])
        + len(r54_rec["iterated_recruitment"])
        + 1  # resource-only control
        + len(car_rec["ring_token_cases"])
        + len(car_rec["line_boundary_cases"])
        + recruitment["r110_glider_line"]["case_count"]
        + recruitment["r110_interface_pair_ring"]["case_count"]
        + len(recruitment["rule0_rule255_vacuity"]["injection_cases"])
        + 1  # rule-90 spreading control
    )
    panel_probes = sum(
        len(panel_controls[r]["probes"]) for r in panel_controls
    )
    return {
        "constructs_total": 8,
        "panel_rules_total": len(core.PANEL),
        "panel_control_rules_total": len(core.CONTROL_RULES),
        "baseline_reproduction_tests": baseline_tests,
        "perturbation_tests_total": perturbation_tests,
        "damage_repair_ops_total": damage_ops,
        "recruitment_cases_total": recruitment_cases,
        "panel_control_probes_total": panel_probes,
        "control_lemmas_checks_total": int(control_lemmas["checks_total"]),
        "checks_total": int(checks["checks_total"]),
        "checks_failures": int(checks["checks_failures"]),
        "rule110_glider_line_single_cell_full": perturbation[
            "r110_glider_line"
        ]["full_window_single_cell"]["outcome_counts"],
        "rule110_glider_line_interior_cone_restored": perturbation[
            "r110_glider_line"
        ]["full_window_single_cell"]["interior_causal_cone"]["restored_count"],
        "rule110_glider_ring_single_cell_full": perturbation[
            "r110_glider_ring"
        ]["full_ring_single_cell"]["outcome_counts"],
        "rule184_car_ring_single_cell_full": perturbation["r184_car_ring"][
            "single_cell"
        ]["outcome_counts"],
        "rule54_org_single_cell": perturbation["r54_interface_org_ring"][
            "single_cell"
        ]["outcome_counts"],
        "rule54_org_region": perturbation["r54_interface_org_ring"][
            "region_scan"
        ]["outcome_counts"],
        "rule54_org_timed": perturbation["r54_interface_org_ring"]["timed"][
            "outcome_counts"
        ],
        "rule54_recruitment_recruited_charges": r54_rec["recruited_charges"],
        "rule54_recruitment_position_length_cycles": sum(
            1
            for c in r54_rec["position_length_scan"]
            if c["cycle"]["kind"] == "cycle"
        ),
        "rule54_recruitment_position_length_recruited": r54_rec[
            "position_length_recruited_count"
        ],
        "rule110_interface_pair_single_cell": perturbation[
            "r110_interface_pair_ring"
        ]["single_cell"]["outcome_counts"],
        "rule110_interface_pair_recruited_tokens": recruitment[
            "r110_interface_pair_ring"
        ]["recruited_count"],
        "rule232_single_holes_restored": perturbation["r232_all_ones_ring"][
            "single_holes"
        ]["restored_count"],
        "rule232_pair_holes_restored": perturbation["r232_all_ones_ring"][
            "adjacent_pair_holes"
        ]["restored_count"],
    }


SUMMARY: Dict[str, object] = {
    "headline": {
        "rule110_glider_line_baseline": "7 spreading, 1 annihilation, 0 identical "
        "(exact per-cell Round-13/A4 reproduction)",
        "rule110_glider_line_extension": "full declared 600-cell window single-bit "
        "scan at horizon 60: 204 restored_exact, 391 spreading, 5 annihilated; "
        "197 restored trajectories never touch a declared window boundary and are "
        "unflagged (genuine restoration on the background-padded open window), "
        "7 touch cell 0 or 599 and are flagged boundary absorption; within the "
        "conservative 480-cell interior causal cone [60,539]: 160 restored_exact, "
        "315 spreading, 5 annihilated",
        "rule110_glider_ring_extension": "ring 602 full 602-cell single-bit scan "
        "horizon 120: 280 restored_exact, 314 cap_no_cycle, 8 decayed_to_background; "
        "exact cycle period 903 = 3*301, canonical period 3 with shift 2",
        "rule110_interface_pair_ring": "ring-1120 two-domain separating pair: "
        "initial row SHA-256 matches committed 08ac3fb9...; diff counts at "
        "t=0,84,120 are 11,67,91 (t=0,84 match committed bench 11,67); 13 "
        "declared single-cell flips give 6 strict restorations, 4 initial class "
        "members, 3 cap; 6 component/region ops give 1 restored class, 4 "
        "initial class, 1 cap; 5 timed flips give 1 restored exact, 1 initial "
        "class, 3 cap; 3 token injections give 2 uptake-with-maintenance "
        "(cells 560 at t=13 and 900 at t=83) with no component growth",
        "rule184_car": "line/ring baseline has 0 single-particle restorations; "
        "ring full 160-cell scan restores 0; component deletion and region damage "
        "obstructed exactly by ring particle-number conservation",
        "rule184_alternating_wall": "reference piecewise wall pair decays to the "
        "pure alternating 2-cycle after transient 35; all 80 single-cell and 14 "
        "timed perturbations enter other cycles, 0 restore target class",
        "rule54_interface_org": "ring-320 5-wall organization exact recurrence "
        "period 250, shift 238 (751 recurrence checks, 0 failures); full 320-cell "
        "single-bit scan horizon 1000 restores 3 cells [39,41,43] (2 exact, 1 gauge); "
        "44 region/wall operations restore 2 strict + 1 initial class; 16 timed "
        "flips restore 1; 13 component/damage ops restore 0",
        "rule54_recruitment": "only exogenous charge q=4 is recruited: 5->7 walls "
        "(cycle period 252, shift 240, Q1=4,Q4=3) and iterated 7->9 walls "
        "(period 254, shift 242, Q1=4,Q4=5); isolated q=4 droplet without "
        "organization stays a 2-wall period-2 resource cycle (not recruited)",
        "rule232_repair_positive_control": "all 16 single-cell holes repair in "
        "1 step; adjacent pair holes (16 starts), nonadjacent two holes (3/3) and "
        "blocks (12) show only single holes repair; this homogeneous ring-16 "
        "control is explicitly off-panel",
        "panel_controls": "Rules 0/255 absorb every probe to the uniform background "
        "in 1 step; Rules 170/204 keep bounded persistent defects; Rules "
        "30/45/22/90/60/102 spread on the declared backgrounds",
    },
    "evidence_labels": {
        "proved": [
            "exact finite counts and hashes inside declared caps (all tables)",
            "Rule-0/255 one-step absorption for all rings widths 1..6 (252 checks)",
            "ring identities for Rules 170/204/90 and bit-count conservation for "
            "Rule 184 on all rings widths 1..8 (2040 checks)",
            "Rule-54 initial/x250 hashes and 751 exact recurrence checks",
            "Rule-232 single-hole repair and pair/block stability on ring 16",
        ],
        "independently_reproduced": [
            "Round-13 Rule-110 glider and Rule-184 car 8/7-cell perturbation scans",
            "A4 named glider/car closed-form and perturbation counts",
            "A5 Rule-54 organization hashes, recurrence, restoration cells, region "
            "counts, recruitment periods and all 11 seed hashes",
        ],
        "refuted": [
            "persistent localized ECA modes are not autonomously restored under "
            "single-cell perturbations (that universal reading is refuted in both "
            "directions: glider support-window 0/8 restored but ether/near-glider "
            "cells restore; car 0/160 restored)",
            "a single-cell flip cannot be absorbed by the Rule-110 ether "
            "(refuted by 204/600 exact restorations)",
            "Rule-184 single-car mode can absorb an exogenous token into the "
            "single-particle class (refuted by exact particle-number conservation "
            "on the ring; boundary tokens exit the open window without uptake)",
        ],
        "conjectural_or_open": [
            "whether any declared ECA panel rule contains a localized composite "
            "organizationally self-maintaining (perturbation-restoring plus "
            "resource-recruiting) object under larger caps or other backgrounds is "
            "left open; no bounded scan proves absence",
        ],
    },
    "bounded_scope": "All statements are finite-cap, exact-Boolean/integer "
    "results for the declared rules, backgrounds, construct windows/rings, "
    "perturbation families, horizons and target classes; no asymptotic, "
    "unbounded, biological-agency or actual-life claim is made.",
}


LIMITATIONS: List[str] = [
    "All scans are exact for the declared rules, backgrounds, initial rows, "
    "perturbation families and finite horizons; no non-existence or asymptotic "
    "claim follows from a bounded scan.",
    "The Rule-110 line is an open window 0..599 with declared infinite-background "
    "padding; perturbations whose defect support reaches cell 0 or 599 are "
    "flagged as window-boundary-touched and their returns are boundary "
    "absorption, not interior repair. The interior causal cone [60,539] cannot "
    "reach the declared boundary within the 60-step horizon.",
    "Restoration outcomes are relative to the declared target class and declared "
    "gauges (spatial translation; cycle phase). Gauge-equivalent initial members "
    "and no-effect operations are recorded separately and excluded from repair.",
    "The Rule-54 interface inventory uses a declared 10-cell window detector; "
    "narrower domains created by length-12 phase-droplet injections make the "
    "detector see an extra cluster (max 8 vs constructed 7 walls), so those "
    "cycles are reported as cycle-found but not strict-recruited (observer "
    "aliasing obstruction recorded explicitly).",
    "Rule-54 q=4 recruitment is exogenous growth into larger persistent "
    "organizations (5->7->9 interfaces); it is not self-reproduction and does "
    "not show that the original 5-wall organization creates the resource itself.",
    "The Rule-232 all-ones repair-positive control is a homogeneous extended "
    "baseline explicitly outside the 13-rule panel; it is not a localized-complexity "
    "or biological-maintenance witness.",
    "Control-rule backgrounds for Rules 30, 45 and 22 use a declared census "
    "selection policy over pure-shift words p<=8; affine Rules 0, 60, 90, 102, "
    "170, 204 use declared uniform vacuum words. Different background choices "
    "change the control probe outcome counts.",
    "The Rule-110 two-domain pair target class is the exact cyclic-arc "
    "predicate with declared phase delta 8; the cut-slack window makes some "
    "single-cell/component operations initial_class_member or restored_class "
    "gauge restorations.  Token uptake cases return the trajectory to the "
    "two-domain class because the ether absorbs an isolated single-cell "
    "perturbation, not because the pair grows or incorporates the token.",
    "No biological-agency, actual-life, physical-constant, completed-theory or "
    "quantum/SR/physics claim is made; 'organization', 'repair', 'recruitment' "
    "and 'maintenance' are operational terms under the declared finite "
    "definitions and caps.",
]


def collect() -> Dict[str, object]:
    prior = load_prior()
    specs = constructs.build_constructs()
    baseline = experiments.reproduce_round13_baselines(
        specs,
        prior["round13_cybernetics"]["data"],
        prior["round14_bench"]["data"],
    )
    perturbation = experiments.run_perturbation_section(specs, baseline)
    damage = experiments.run_damage_section(specs, perturbation)
    recruitment = experiments.run_recruitment_section(specs)
    panel_controls = experiments.run_panel_controls()
    control_lemmas = experiments.run_control_lemmas(specs)
    comparisons = build_comparisons(
        prior, baseline, perturbation, recruitment, panel_controls
    )
    checks = build_checks(
        baseline,
        perturbation,
        damage,
        recruitment,
        panel_controls,
        control_lemmas,
        comparisons,
        prior,
    )
    counts = build_counts(
        baseline,
        perturbation,
        damage,
        recruitment,
        panel_controls,
        control_lemmas,
        checks,
    )
    provenance = {
        key: {
            "path": info["path"],
            "bytes": info["bytes"],
            "sha256": info["sha256"],
        }
        for key, info in prior.items()
    }
    construct_certificates = {
        name: {
            "name": spec["name"],
            "role": spec["role"],
            "rule": spec["rule"],
            "geometry": spec["geometry"],
            "background": spec["background"],
            "phi": spec["phi"],
            "t0": spec["t0"],
            "n": spec["n"],
            "defects": spec["defects"],
            "walls": spec["walls"],
            "initial_word_sha256": spec["initial_word_sha256"],
            "reference_horizon": spec["reference_horizon"],
            "mode_width_cap": spec["mode_width_cap"],
            "target": spec["target"],
            **(
                {
                    "recurrence": spec["recurrence"],
                    "x250_row_sha256": spec["x250_row_sha256"],
                    "anchor_phase": spec.get("anchor_phase"),
                    "interface_window": spec.get("interface_window"),
                    "wall_charges": spec.get("wall_charges"),
                }
                if name == "r54_interface_org_ring"
                else {}
            ),
            **(
                {"canonical_cycle": spec["canonical_cycle"]}
                if name == "r110_glider_ring"
                else {}
            ),
            **(
                {"reference_cycle": spec["reference_cycle"]}
                if name == "r184_alternating_wall_ring"
                else {}
            ),
        }
        for name, spec in specs.items()
    }
    results_doc = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "evidence_type": "exact Boolean/integer/finite-state enumeration and "
        "SHA-256 over deterministic ASCII; bounded finite caps only; no "
        "floating point, no RNG, no asymptotic inference",
        "conventions": CONVENTIONS,
        "caps": constructs.CAPS,
        "panel": list(core.PANEL),
        "constructs": construct_certificates,
        "input_provenance": provenance,
        "baseline_reproduction": baseline,
        "perturbation": perturbation,
        "damage_repair": damage,
        "recruitment": recruitment,
        "panel_controls": panel_controls,
        "control_lemmas": control_lemmas,
        "prior_comparisons": comparisons,
        "negative_controls_summary": {
            "rule0_rule255_exhaustive_absorption": any(
                c["name"] == "rule0_rule255_exhaustive_one_step_absorption"
                and c["passed"]
                for c in control_lemmas["checks"]
            ),
            "empty_perturbation_not_counted": any(
                c["name"] == "empty_perturbation_not_counted" and c["passed"]
                for c in control_lemmas["checks"]
            ),
            "unperturbed_reference_in_target_class": any(
                c["name"] == "unperturbed_reference_in_target_class"
                and c["passed"]
                for c in control_lemmas["checks"]
            ),
            "resource_without_organization": recruitment[
                "r54_interface_org_ring"
            ]["resource_only_negative_control"]["recruited"]
            is False,
            "organization_without_resources": recruitment[
                "r54_interface_org_ring"
            ]["base_organization"]["cycle"]["kind"]
            == "cycle",
            "rule0_rule255_vacuous_recruitment": recruitment[
                "rule0_rule255_vacuity"
            ]["recruited_count"]
            == 0,
            "rule90_spreading_resource_only": recruitment[
                "rule90_resource_only"
            ]["recruited"]
            is False,
            "rule30_spreading_control": any(
                c["name"] == "rule30_spans_2t_plus_1" and c["passed"]
                for c in control_lemmas["checks"]
            ),
            "rule232_damage_repair_negative_and_positive": {
                "single_holes_repaired": perturbation["r232_all_ones_ring"][
                    "single_holes"
                ]["restored_count"],
                "pair_holes_repaired": perturbation["r232_all_ones_ring"][
                    "adjacent_pair_holes"
                ]["restored_count"],
            },
        },
        "summary": SUMMARY,
        "counts": counts,
        "checks_summary": checks["checks_summary"],
        "checks": {
            "sections": checks["sections"],
            "checks_total": checks["checks_total"],
            "checks_failures": checks["checks_failures"],
            "all_passed": checks["all_passed"],
        },
        "limitations": LIMITATIONS,
    }
    return results_doc


def _write_outputs(results_doc: Dict[str, object]) -> Dict[str, object]:
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results_path = data_dir / "results.json"
    text = json.dumps(results_doc, sort_keys=True, indent=2, ensure_ascii=True) + "\n"
    results_path.write_text(text, encoding="utf-8")
    results_bytes = results_path.read_bytes()
    source_sha: Dict[str, str] = {}
    missing: List[str] = []
    for rel in SOURCE_FILES:
        path = ROOT / rel
        if path.exists():
            source_sha[rel] = core.sha256_file(path)
        else:
            missing.append(rel)
    manifest = {
        "command": "python3 -m experiments.round14_perturbation.run_all",
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "test_command": "python3 -m pytest -q tests/test_round14_perturbation.py",
        "results_file": DATA_REL,
        "results_sha256": core.sha256_bytes(results_bytes),
        "results_bytes": len(results_bytes),
        "source_sha256": source_sha,
        "missing_source_files": missing,
        "parameters": constructs.CAPS,
        "counts": results_doc["counts"],
        "checks_summary": results_doc["checks_summary"],
        "input_provenance": results_doc["input_provenance"],
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2, ensure_ascii=True) + "\n",
        encoding="utf-8",
    )
    return manifest


def main() -> None:
    results_doc = collect()
    manifest = _write_outputs(results_doc)
    counts = results_doc["counts"]
    print(
        f"{LANE}: constructs={counts['constructs_total']} "
        f"perturbation_tests={counts['perturbation_tests_total']} "
        f"damage_ops={counts['damage_repair_ops_total']} "
        f"recruitment_cases={counts['recruitment_cases_total']} "
        f"panel_probes={counts['panel_control_probes_total']} "
        f"checks={counts['checks_total']} failures={counts['checks_failures']} "
        f"results_sha256={manifest['results_sha256'][:16]} "
        f"missing_sources={len(manifest['missing_source_files'])}"
    )


if __name__ == "__main__":
    main()
