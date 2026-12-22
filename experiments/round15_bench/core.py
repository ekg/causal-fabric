"""Orchestration for the Round-15 A5 bench lane (``round15_bench``)."""

from __future__ import annotations

from typing import Dict, List

from . import eca, fsm, model, panel, r54_family

LANE = "round15_bench"
OWNER = "round15-bench"

CONVENTIONS: Dict[str, str] = {
    "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
    "bit_order": "cell i is bit i, cell 0 leftmost; ring neighbours (i-1,i+1 mod N)",
    "pure_shift_background": "minimal period p word w with F_R(w)=shift_s(w); temporal period L=p/gcd(p,s); phase row w[(i - s*t - phi) mod p]; raw s and signed representative reported separately",
    "r54_general_background": "declared general temporal-cycle background B_0=1000, B_1=1101, B_2=0010, B_3=0111 (p=4, L=4); F(1000)=1101 is not a rotation of 1000 so s=null; B_{t mod 4}[i mod 4]",
    "defect_readout": "D_t = X_t XOR B_t; components are maximal cyclic contiguous defect runs; translation and temporal-origin gauge; reflection not quotiented",
    "target_class": "declared set of rows/configurations; on the Rule-54 family it is the exact translation/temporal-origin cycle class of A_4 (canonical rotation key)",
    "internal_state": "declared readout of the current configuration; on Rule-54 it is (cycle phase, damaged component index); on the FSM it is integer level m",
    "endogenous_vs_exogenous": "endogenous means the response/uptake action is computed by internal-state-conditioned rule dynamics with no external step-by-step actuator override; a declared environment/resource schedule is reported separately and charged to environment/interface bits",
    "classification": "classification is a declared boolean combination of exact coordinate flags (precedence in model.classify_coordinates), not a scalar score and not a biological-agency claim",
    "exactness": "exact integer/Boolean/finite-set enumeration and SHA-256 over deterministic ASCII; no floating point",
    "labels": "proved / independently reproduced / numerically supported / conjectural / refuted; bounded finite certificates only, no asymptotic or universality claim",
}

CAPS: Dict[str, object] = {
    "panel_rules": list(eca.PANEL_RULES),
    "control_rules": list(eca.CONTROL_RULES),
    "panel_background_pmax": {"110": 14, "default": 8},
    "panel_background_policy": "max p, then max temporal period L, then lexicographically smallest word",
    "panel_ring_rule": "N = p * max(1, 48 // p)",
    "panel_trajectory_horizon": panel.HORIZON,
    "panel_cycle_cap": panel.CYCLE_CAP,
    "panel_max_component_cap": panel.MAX_COMPONENT_CAP,
    "r54_primary_ring_n": r54_family.PRIMARY_N,
    "r54_catalog_order_max": r54_family.NMAX,
    "r54_cycle_cap": r54_family.CYCLE_CAP,
    "r54_safe_anchor_margin": r54_family.SAFE_MARGIN,
    "r54_excess_resource_k_max": r54_family.EXCESS_K_MAX,
    "r54_protocol_rounds": r54_family.PROTOCOL_ROUNDS,
    "r54_protocol_horizon": r54_family.PROTOCOL_HORIZON,
    "r54_ring_sizes": list(r54_family.RING_SIZES),
    "r54_cycle_cap_sweep": [3, 4, 8, 6000],
    "r54_safe_margin_sweep": [0, 2, 4, 8, 12, 16, 20],
    "fsm_states": list(fsm.M_STATES),
    "fsm_disturbance_values": list(fsm.D_VALUES),
    "fsm_resource_values": list(fsm.R_VALUES),
    "fsm_horizon": 8,
}

COST_VECTOR_SCHEMA = list(model.COST_VECTOR_KEYS)


def _finalize_record_bytes(record: Dict[str, object]) -> None:
    if "cost_vector" not in record:
        return
    cost = record["cost_vector"]
    if not isinstance(cost, dict):
        return
    for _ in range(6):
        size = model.canonical_record_bytes(record)
        if cost.get("record_json_bytes") == size:
            break
        cost["record_json_bytes"] = size


def _stepper_primitive_checks() -> Dict[str, object]:
    checks = 0
    failures: List[object] = []
    for rule in eca.ALL_RULES:
        for n in (1, 4, 5):
            step = eca.make_stepper(rule, n)
            for x in range(1 << n):
                row = [(x >> i) & 1 for i in range(n)]
                expected = eca.tuple_ring_step(row, rule)
                exp_int = sum(b << i for i, b in enumerate(expected))
                checks += 1
                if step(x) != exp_int:
                    failures.append([rule, n, x])
    return {"checks": checks, "failures": failures}


def _feedback_polarity_check() -> Dict[str, object]:
    # error m-1 in {-1,0,+1}; required net sign is -sign(error)
    required = {"0": "+1", "1": "0", "2": "-1"}
    actual = {}
    for m in fsm.M_STATES:
        net = fsm.homeostat_step(m, 0, 1) - m
        actual[str(m)] = "+1" if net > 0 else ("-1" if net < 0 else "0")
    mismatches = [m for m in required if required[m] != actual[m]]
    return {
        "required_net_response": required,
        "actual_net_response": actual,
        "checks": len(required),
        "failures": mismatches,
        "polarity_ok": len(mismatches) == 0,
    }


def collect() -> Dict[str, object]:
    r54 = r54_family.collect()
    fsm_res = fsm.collect()
    panel_res = panel.collect()
    stepper = _stepper_primitive_checks()
    polarity = _feedback_polarity_check()

    # Finalize per-record JSON byte sizes.
    for rec in fsm_res["constructs"].values():
        if isinstance(rec, dict):
            _finalize_record_bytes(rec)
    for rec in panel_res["pipeline"]["per_rule"].values():
        _finalize_record_bytes(rec)
    r54_cost = r54["cost_vectors"]
    r54_cost["r54_A4_repair"]["record_json_bytes"] = model.canonical_record_bytes(
        r54["component_repair"]
    )
    r54_cost["r54_growth_chain"]["record_json_bytes"] = model.canonical_record_bytes(
        r54["growth_chain"]
    )
    r54_cost["r54_excess_resources"]["record_json_bytes"] = model.canonical_record_bytes(
        r54["overgrowth"]
    )
    r54_cost["r54_single_cell_map"]["record_json_bytes"] = (
        model.canonical_record_bytes(r54["single_cell_map"])
    )
    r54_cost["r54_fluctuation_protocols"]["record_json_bytes"] = (
        model.canonical_record_bytes(r54["fluctuations"])
    )
    r54_cost["r54_ring_sizes"]["record_json_bytes"] = model.canonical_record_bytes(
        r54["ring_sizes"]
    )
    # Make the scripted-alias classifications exact consequences of the same
    # coordinate flags used for the Rule-54 repair construct.
    repair_coords = r54["coordinates"]
    repair_class = model.classify_coordinates(repair_coords)
    scripted_coords = dict(repair_coords)
    scripted_coords.update(
        {
            "rule_consistent": False,
            "external_script_override": True,
            "internal_state_conditioned_uptake": False,
            "minimal_condition_satisfied": False,
        }
    )
    r54["ca_scripted_alias"]["endogenous_classification"] = repair_class
    r54["ca_scripted_alias"]["exogenous_scripted_classification"] = (
        model.classify_coordinates(scripted_coords)
    )
    r54["ca_scripted_alias"]["classification_differs"] = (
        repair_class != model.classify_coordinates(scripted_coords)
    )
    r54["classification"] = repair_class

    # Held-out checks across alternate rings, primitives, and provenance replays.
    ring_checks = 0
    ring_failures: List[object] = []
    for row in r54["ring_sizes"]["ring_rows"]:
        if not row.get("built"):
            continue
        n = row["ring_n"]
        ring_checks += 3
        if row["period"] != 4:
            ring_failures.append([n, "period", row["period"]])
        if row["component_counts"] != [4, 4, 4, 4]:
            ring_failures.append([n, "component_counts", row["component_counts"]])
        if row["defect_counts"] != [4, 5, 4, 5]:
            ring_failures.append([n, "defect_counts", row["defect_counts"]])
        for species, rep in row["phase0_repair"].items():
            ring_checks += 1
            if n >= 24:
                if not rep["all_safe_succeed"]:
                    ring_failures.append([n, species, rep])
            else:
                if rep["n_safe_anchors"] != 0 or rep["success_to_target"] != 0:
                    ring_failures.append([n, species, rep])
    # panel alternate-width replays for localized rules (N and 2*N where valid)
    panel_heldout_checks = 0
    panel_heldout_failures: List[object] = []
    for rkey, rec in panel_res["pipeline"]["per_rule"].items():
        if rec["kind"] not in ("localized_cycle", "vacuous_collapse"):
            continue
        sel = rec["background"]
        n = rec["ring_n"]
        alt_n = n * 2
        base = panel._run_generic_trajectory(int(rkey), sel, alt_n)
        panel_heldout_checks += 1
        # Only check structural invariant: same kind family and vacuous stays vacuous
        if rec["kind"] == "vacuous_collapse" and base["kind"] != "vacuous_collapse":
            panel_heldout_failures.append([rkey, alt_n, base["kind"]])
        if rec["kind"] == "localized_cycle" and base["cycle"].get("cycle_found"):
            panel_heldout_checks += 1
            if base["cycle"]["period"] <= 0:
                panel_heldout_failures.append([rkey, alt_n, "period"])

    heldout_checks = {
        "eca_primitive_bitwise_vs_tuple": stepper,
        "r54_background_verification": {
            "checks": r54["background"]["checks"],
            "failures": r54["background"]["failures"],
        },
        "r54_ring_replays": {
            "checks": ring_checks,
            "failures": ring_failures,
        },
        "panel_alternate_width_replays": {
            "checks": panel_heldout_checks,
            "failures": panel_heldout_failures,
        },
        "fsm_transition_table": fsm_res["checks"]["fsm_transition_table"],
        "fsm_two_step_exhaustive": fsm_res["checks"]["fsm_heldout_two_step"],
        "panel_conservation": {
            "checks": panel_res["conservation_obstruction"]["checks"],
            "failures": panel_res["conservation_obstruction"]["failures"],
        },
    }

    minimal_conditions = {
        "r54_readout_sufficiency": r54["component_repair"]["conditioning"][
            "readout_sufficiency"
        ],
        "r54_conditioning_summary": {
            "repairable_state_count": r54["component_repair"]["conditioning"][
                "repairable_state_count"
            ],
            "non_repairable_state_count": r54["component_repair"]["conditioning"][
                "non_repairable_state_count"
            ],
            "outcome_depends_on_internal_state": r54["component_repair"][
                "conditioning"
            ]["outcome_depends_on_internal_state"],
        },
        "fsm_requisite_variety_positive": fsm_res["constructs"][
            "fsm_homeostat"
        ]["minimal_conditions"],
        "fsm_requisite_variety_negative": fsm_res["constructs"][
            "fsm_insufficient_variety"
        ]["variety"],
        "fsm_feedback_polarity": polarity,
        "rule184_conservation_obstruction": panel_res["conservation_obstruction"],
    }

    aliasing = {
        "ca_scripted_trajectory_alias": r54["ca_scripted_alias"],
        "fsm_scripted_trajectory_alias": fsm_res["constructs"]["fsm_scripted_alias"],
        "r54_background_readout_flip": r54["background_readout_flip"],
        "r54_defect_count_readout_aliasing": r54["component_repair"]["conditioning"][
            "readout_sufficiency"
        ],
        "r54_single_cell_map_alias": {
            "reference_phase": r54["single_cell_map"]["reference_phase"],
            "outcome_counts": r54["single_cell_map"]["outcome_counts"],
            "target_class_cell_count": r54["single_cell_map"][
                "target_class_cell_count"
            ],
            "target_cells_in_defect_components": r54["single_cell_map"][
                "target_cells_in_defect_components"
            ],
            "target_cells_in_background_count": len(
                r54["single_cell_map"]["target_cells_in_background"]
            ),
            "alias": r54["single_cell_map"][
                "cycle_class_readout_aliases_background_flips"
            ],
        },
        "phase_gauge_repair_alias": {
            "phase_totals": r54["component_repair"]["phase_totals"],
            "note": "phases 0 and 2 are gauge-equivalent A_4 configurations differing by temporal origin; phase 0 has 118/118 safe repairs while phases 1/3 have components with 0 successful safe resources",
        },
        "panel_vacuous_background_alias": {
            str(rule): {
                "kind": panel_res["pipeline"]["per_rule"][str(rule)]["kind"],
                "classification": panel_res["pipeline"]["per_rule"][str(rule)][
                    "classification"
                ],
                "localized": panel_res["pipeline"]["per_rule"][str(rule)][
                    "localized"
                ],
            }
            for rule in (0, 255, 8)
        },
    }

    checks_summary = {
        "eca_primitive_bitwise_vs_tuple": {
            "checks": stepper["checks"],
            "failures": len(stepper["failures"]),
        },
        "r54_background_verification": {
            "checks": r54["background"]["checks"],
            "failures": len(r54["background"]["failures"]),
        },
        "r54_external_provenance": {
            "checks": r54["provenance"]["comparison_count"],
            "failures": r54["provenance"]["failure_count"],
        },
        "panel_external_provenance": {
            "checks": panel_res["background_selection"]["external_comparison"][
                "comparison_count"
            ],
            "failures": panel_res["background_selection"]["external_comparison"][
                "failure_count"
            ],
        },
        "r54_ring_replays": {
            "checks": ring_checks,
            "failures": len(ring_failures),
        },
        "panel_alternate_width_replays": {
            "checks": panel_heldout_checks,
            "failures": len(panel_heldout_failures),
        },
        "fsm_transition_table": {
            "checks": fsm_res["checks"]["fsm_transition_table"]["checks"],
            "failures": fsm_res["checks"]["fsm_transition_table"]["failures"],
        },
        "fsm_two_step_exhaustive": {
            "checks": fsm_res["checks"]["fsm_heldout_two_step"]["checks"],
            "failures": fsm_res["checks"]["fsm_heldout_two_step"]["failures"],
        },
        "panel_conservation": {
            "checks": panel_res["conservation_obstruction"]["checks"],
            "failures": len(panel_res["conservation_obstruction"]["failures"]),
        },
        "feedback_polarity": {
            "checks": polarity["checks"],
            "failures": len(polarity["failures"]),
        },
    }

    cost_vectors: Dict[str, object] = {}
    cost_vectors.update(r54["cost_vectors"])
    for name, rec in fsm_res["constructs"].items():
        if isinstance(rec, dict) and "cost_vector" in rec:
            cost_vectors[name] = rec["cost_vector"]
    for rkey, rec in panel_res["pipeline"]["per_rule"].items():
        cost_vectors["panel_rule_" + rkey] = rec["cost_vector"]

    counts = {
        "panel_rules_total": len(eca.ALL_RULES),
        "panel_rule_kinds": {
            rkey: rec["kind"]
            for rkey, rec in sorted(
                panel_res["pipeline"]["per_rule"].items(), key=lambda kv: int(kv[0])
            )
        },
        "r54_catalog_named_classes": r54["catalog_summary"]["named_class_count"],
        "r54_growth_checks": r54["growth_chain"]["total_checks"],
        "r54_growth_success": r54["growth_chain"]["total_success"],
        "r54_repair_safe_trials": r54["component_repair"]["total_safe_trials"],
        "r54_repair_success": r54["component_repair"]["total_success"],
        "r54_single_cell_target_cells": r54["single_cell_map"][
            "target_class_cell_count"
        ],
        "r54_overgrowth_experiments": r54["overgrowth"]["total_experiments"],
        "r54_overgrowth_resistant": r54["overgrowth"]["overgrowth_resistant"],
        "r54_fluctuation_rounds_experiments": r54["fluctuations"][
            "total_rounds_experiments"
        ],
        "r54_ring_rows_built": sum(
            1 for r in r54["ring_sizes"]["ring_rows"] if r.get("built")
        ),
        "fsm_constructs": len(fsm_res["constructs"]),
        "aliasing_witnesses": 6,
        "heldout_checks_total": sum(v["checks"] for v in heldout_checks.values()),
        "heldout_failures_total": sum(
            len(v["failures"]) if isinstance(v["failures"], list) else v["failures"]
            for v in heldout_checks.values()
        ),
        "checks_total": sum(v["checks"] for v in checks_summary.values()),
        "checks_failures_total": sum(v["failures"] for v in checks_summary.values()),
    }

    constructs_declared = [
        {
            "id": "r54_general_cycle_A2..A12_M_P_BG",
            "kind": "ECA_Rule54_general_temporal_cycle_family",
            "description": "A_2..A_12 localized period-4 oscillators plus M/P/BG on ring N=80 with declared safe-anchor resource protocol and component damage",
        },
        {
            "id": "r54_A4_repair",
            "kind": "ECA_Rule54_component_damage_and_resource_repair",
            "description": "A_4 all-phase component deletion plus one safe M/P resource; exact conditioning/readout and repair table",
        },
        {
            "id": "r54_A4_excess_resources",
            "kind": "ECA_Rule54_overgrowth_benchmark",
            "description": "A_4/A_2 intact plus k=1..4 same-species or alternating mixed safe resources",
        },
        {
            "id": "r54_A4_fluctuation_protocols",
            "kind": "ECA_Rule54_repeated_disturbance_schedules",
            "description": "4-round declared damage+resource schedules (M, P, alternating, none, short horizon, no phase wait)",
        },
        {
            "id": "fsm_homeostat_and_controls",
            "kind": "finite_state_machine_benchmark_controls_non_CA",
            "description": "positive finite homeostat, insufficient-variety negative, overgrowth accumulator negative, scripted trajectory alias",
        },
        {
            "id": "panel_1012_rules",
            "kind": "ECA_panel_generic_pipeline",
            "description": "required panel [110,54,184,30,45,22,90,0,255] plus controls [8,170,204] with selected pure-shift background and generic localized/collapse/spreading pipeline",
        },
    ]

    return {
        "lane": LANE,
        "owner": OWNER,
        "round": 15,
        "command": "python3 -m experiments.round15_bench.run_all",
        "evidence_type": "exact integer/Boolean/finite-set enumeration and SHA-256 over deterministic ASCII; no floating point",
        "conventions": CONVENTIONS,
        "caps": CAPS,
        "cost_vector_schema": COST_VECTOR_SCHEMA,
        "constructs_declared": constructs_declared,
        "cost_vectors": cost_vectors,
        "r54_family": r54,
        "panel_results": panel_res,
        "fsm_constructs": fsm_res["constructs"],
        "minimal_conditions": minimal_conditions,
        "aliasing_and_failures": aliasing,
        "cap_sensitivity": {
            "r54_ring_sizes": r54["ring_sizes"]["ring_rows"],
            "r54_cycle_cap_sweep": r54["ring_sizes"]["cycle_cap_sweep"],
            "r54_safe_margin_sweep": r54["ring_sizes"]["safe_margin_sweep"],
            "r54_horizon_flip": {
                "short_horizon": r54["fluctuations"]["protocols"][
                    "all_M_short_horizon_8"
                ],
                "full_horizon": r54["fluctuations"]["protocols"]["all_M"],
            },
            "r54_resource_supply_flip": {
                "damaged_no_resource": r54["overgrowth"]["rows"][
                    next(
                        i
                        for i, r in enumerate(r54["overgrowth"]["rows"])
                        if r["construct"] == "A4_damaged_comp0_M" and r["k"] == 0
                    )
                ],
                "damaged_one_resource": r54["overgrowth"]["rows"][
                    next(
                        i
                        for i, r in enumerate(r54["overgrowth"]["rows"])
                        if r["construct"] == "A4_damaged_comp0_M" and r["k"] == 1
                    )
                ],
            },
            "r54_background_flip": r54["background_readout_flip"],
            "panel_background_flip": panel_res["cap_sensitivity"],
        },
        "heldout_checks": heldout_checks,
        "checks_summary": checks_summary,
        "counts": counts,
    }
