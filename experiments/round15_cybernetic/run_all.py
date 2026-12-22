"""Deterministic driver for Round-15 lane B3 (``cybernetic-requisite``).

Run from the repository root::

    python3 -m experiments.round15_cybernetic.run_all

Writes ``data/results.json`` and ``manifest.json`` with exact integer /
Boolean / finite-set evidence and SHA-256 over deterministic ASCII JSON.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List

from . import core, criteria, obstructions, panel

LANE = "round15_cybernetic"
OWNER = "round15-cybernetic"
ROUND = 15
LANE_DIR = Path(__file__).resolve().parent
REPO_ROOT = LANE_DIR.parents[1]
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"

COMMAND = "python3 -m experiments.round15_cybernetic.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round15_cybernetic.py"

OWNED_SOURCE_FILES = [
    "experiments/round15_cybernetic/__init__.py",
    "experiments/round15_cybernetic/core.py",
    "experiments/round15_cybernetic/criteria.py",
    "experiments/round15_cybernetic/obstructions.py",
    "experiments/round15_cybernetic/panel.py",
    "experiments/round15_cybernetic/run_all.py",
    "experiments/round15_cybernetic/notes.md",
    "experiments/round15_cybernetic/claims.tsv",
    "tests/test_round15_cybernetic.py",
]

PROVENANCE_FILES = {
    "stage_a_homeo_formalism": "experiments/round15_homeo_formalism/data/results.json",
    "stage_a_minimal_conditions": "experiments/round15_minimal_conditions/data/results.json",
    "stage_a_panel_homeostasis": "experiments/round15_panel_homeostasis/data/results.json",
    "stage_a_bench": "experiments/round15_bench/data/results.json",
    "stage_a_rule54_thermostat": "experiments/round15_rule54_thermostat/data/results.json",
    "stage_a_competitive_thermostat": "experiments/round15_competitive_thermostat/data/results.json",
}

CAPS = {
    "requisite_variety_scan": {
        "max_disturbances": 4,
        "max_actions": 3,
        "policy_scan_cap": 100000,
        "sensor_partition_scan": "all set partitions for |D| <= 4",
    },
    "finite_controller_scans": {
        "thermostat_partitions": "all set partitions of 3 states",
        "constant_sensor_memory_cap": 3,
        "open_loop_horizon": 4,
        "cycle_map_states_max": 3,
    },
    "obstruction_models": {
        "rule184_widths": [1, 2, 3, 4, 5, 6, 7, 8],
        "eca_control_widths": [1, 2, 3, 4, 5, 6],
        "abstract_obstruction_states": 4,
        "z3_two_state_memory": 2,
    },
    "ca_panel": panel.PANEL_CAPS,
    "rule54_general_cycle": panel.R54_CAPS,
}


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_provenance() -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    raw: Dict[str, Dict[str, Any]] = {}
    for key, rel in PROVENANCE_FILES.items():
        path = REPO_ROOT / rel
        data_bytes = path.read_bytes()
        parsed = json.loads(data_bytes.decode("utf-8"))
        raw[key] = parsed
        entry: Dict[str, Any] = {
            "path": rel,
            "bytes": len(data_bytes),
            "sha256": hashlib.sha256(data_bytes).hexdigest(),
            "parsed_as": "read-only data; no sibling-lane code imported",
        }
        if key == "stage_a_homeo_formalism":
            entry["extracted"] = {
                "summary": parsed.get("summary", {}),
                "truth_table_counts": {
                    k: parsed.get("truth_table", {}).get(k)
                    for k in (
                        "admissible_models",
                        "inadmissible_models",
                        "valid_implication_count",
                        "non_implication_count",
                    )
                },
            }
        elif key == "stage_a_minimal_conditions":
            rv = parsed.get("requisite_variety_scan", {})
            entry["extracted"] = {
                "summary": parsed.get("summary", {}),
                "requisite_variety_totals": rv.get("totals", {}),
                "tau_histogram": rv.get("tau_histogram", {}),
            }
        elif key == "stage_a_panel_homeostasis":
            entry["extracted"] = {
                "panel_category_counts": parsed.get("panel_category_counts", {}),
                "panel_rule_count": len(parsed.get("panel_results", [])),
                "checks_summary": parsed.get("checks_summary", {}),
            }
        elif key == "stage_a_bench":
            entry["extracted"] = {
                "counts": parsed.get("counts", {}),
                "checks_summary": parsed.get("checks_summary", {}),
            }
        elif key == "stage_a_rule54_thermostat":
            entry["extracted"] = {
                "baseline_reproduction": {
                    "catalog_orders_reproduced": parsed.get("baseline_reproduction", {}).get(
                        "catalog_orders_reproduced"
                    ),
                    "catalog_orders_expected": parsed.get("baseline_reproduction", {}).get(
                        "catalog_orders_expected"
                    ),
                    "A4_witness": parsed.get("baseline_reproduction", {}).get("A4_witness", {}),
                },
                "background": parsed.get("background", {}),
                "uptake_safe_rows": len(
                    parsed.get("uptake_safe_anchors_by_phase", {}).get("rows", [])
                ),
                "component_deletion_rows": len(
                    parsed.get("autonomous_restoration", {}).get("component_deletion_table", [])
                ),
                "sustained_fluctuations_present": "sustained_fluctuations" in parsed,
            }
        elif key == "stage_a_competitive_thermostat":
            entry["extracted"] = {
                "witness_summary": parsed.get("witness_summary", {}),
                "rule54_keys": sorted(parsed.get("rule54", {}).keys())
                if isinstance(parsed.get("rule54"), dict)
                else [],
                "checks_failed": parsed.get("checks", {}).get("failed"),
            }
        out[key] = entry
    out["_raw"] = raw
    return out


def _theorems(
    criteria_out: Dict[str, Any],
    rv_scan: Dict[str, Any],
    feedback: Dict[str, Any],
    obs_certs: Dict[str, Any],
    exo: Dict[str, Any],
    suf: Dict[str, Any],
    gauges: List[Dict[str, Any]],
    panel_out: Dict[str, Any],
    rule54_out: Dict[str, Any],
    neg_controls: Dict[str, Any],
) -> List[Dict[str, Any]]:
    theorems: List[Dict[str, Any]] = []
    naive_countermodel = {
        "description": "D=4 disturbances, U=2 actions, every admissible set is {0,1}; tau=1 and a constant action 0 regulates while |U|=2<|D|=4",
        "n_d": 4,
        "n_u": 2,
        "admissible_sets": [[0, 1], [0, 1], [0, 1], [0, 1]],
        "tau": core.min_hitting_set_size([0b11, 0b11, 0b11, 0b11]),
        "constant_action_regulates": True,
    }
    theorems.append(
        {
            "id": "T1",
            "name": "finite_cybernetic_model",
            "label": "proved",
            "statement": "Endogenous homeostatic regulation is evaluated as a finite plant (X,D,U,delta,A,kappa) coupled to a finite deterministic Mealy controller (C,c0,mu,lambda) through a readout/sensor partition sigma; the closed loop accesses only (c,sigma(x)), while exogenous control depends on an external clock, schedule, direct disturbance readout or external actuator write.",
            "hypotheses": [
                "H_FINITE",
                "H_ENDO_LOOP",
                "H_DO_SEPARATION",
                "H_BOUNDED",
            ],
            "evidence": {
                "concrete_models": criteria_out["concrete_model_count"],
                "axiom_violations_total": criteria_out["axiom_violations_total"],
                "truth_table_admissible_models": criteria_out["truth_table"]["admissible_models"],
                "truth_table_valid_implications": criteria_out["truth_table"]["valid_implication_count"],
                "truth_table_non_implications": criteria_out["truth_table"]["non_implication_count"],
            },
            "checks": {
                "concrete_axioms_zero_violations": criteria_out["axiom_violations_total"] == 0,
                "headline_invalid_all_covered": criteria_out["headline_ledger"]["all_invalid_covered"],
                "headline_valid_no_concrete_violation": criteria_out["headline_ledger"][
                    "all_valid_no_concrete_violation"
                ],
            },
        }
    )
    t = rv_scan["totals"]
    theorems.append(
        {
            "id": "T2",
            "name": "requisite_variety_cardinality",
            "label": "proved",
            "statement": "For a finite Boolean disturbance-response table with admissible action sets U_adm(d)={u:T(d,u)=accept} and minimum hitting-set size tau, a full-sensing policy exists iff every U_adm(d) is nonempty; every valid policy uses at least tau distinct actions and some uses exactly tau. A regulator with at most q internal contexts exists iff tau <= min(q,|U|); a regulator using at most k actions exists iff tau <= k. Exhaustively confirmed on all Boolean tables with |D|<=4,|U|<=3.",
            "hypotheses": [
                "H_FINITE_TABLE",
                "H_DETERMINISTIC_POLICY",
                "H_FULL_SENSING_FOR_POLICY_BOUND",
                "H_BOUNDED_SCAN",
            ],
            "evidence": {
                "caps": rv_scan["caps"],
                "totals": t,
                "tau_histogram": rv_scan["tau_histogram"],
                "mismatch_count": rv_scan["mismatch_count"],
            },
            "checks": {
                "all_scan_checks_passed": rv_scan["all_checks_passed"],
                "min_actions_equals_tau_all_regulator_tables": t["min_used_actions_equals_tau"] == t["regulator_tables"],
                "min_sensor_cells_equals_tau_all_regulator_tables": t["min_sensor_cells_equals_tau"] == t["regulator_tables"],
                "policy_formula_verified_all_regulator_tables": t["policy_formula_verified"] == t["regulator_tables"],
            },
        }
    )
    theorems.append(
        {
            "id": "T3",
            "name": "ashby_disjointness_and_naive_variety_countermodel",
            "label": "proved",
            "statement": "tau = |D| iff the nonempty admissible sets are pairwise disjoint; in that case |D| distinct actions are necessary. The naive claim '|action modes| >= |disturbance classes| is necessary' is false when admissible sets overlap: the recorded countermodel has |D|=4, |U|=2 and tau=1.",
            "hypotheses": ["H_FINITE_TABLE", "H_NONEMPTY_ADMISSIBLE_SETS", "H_PAIRWISE_DISJOINTNESS_FOR_LOWER_BOUND"],
            "evidence": {
                "tau_eq_d_iff_pairwise_disjoint_count": t["tau_eq_d_iff_pairwise_disjoint"],
                "regulator_tables": t["regulator_tables"],
                "naive_variety_countermodel": naive_countermodel,
            },
            "checks": {
                "disjointness_equivalence_all_tables": t["tau_eq_d_iff_pairwise_disjoint"] == t["regulator_tables"],
                "naive_variety_countermodel_regulates_with_less_action_variety": naive_countermodel["tau"] == 1
                and naive_countermodel["constant_action_regulates"],
            },
        }
    )
    theorems.append(
        {
            "id": "T4",
            "name": "conant_ashby_good_regulator_analog",
            "label": "proved",
            "statement": "A memoryless regulator factoring through a partition of the disturbance space is a good regulator iff every partition cell has nonempty joint intersection of its admissible action sets; the number of valid cell-constant policies equals the product of cell-intersection cardinalities. Every faithful model partition (cells refine response-equivalence classes) is good; many good partitions are action-sufficient coarsenings that are not faithful models.",
            "hypotheses": [
                "H_FINITE_TABLE",
                "H_FACTOR_THROUGH_PARTITION",
                "H_MEMORYLESS_POLICY",
                "H_BOUNDED_SCAN",
            ],
            "evidence": {
                "good_partitions_total": t["good_partitions_total"],
                "faithful_partitions_total": t["faithful_partitions_total"],
                "good_but_not_faithful_partitions": t["good_but_not_faithful_partitions"],
                "faithful_good_violations": rv_scan["faithful_good_violations"],
                "good_not_faithful_witness": rv_scan["good_not_faithful_witness"],
            },
            "checks": {
                "mismatch_count_zero": rv_scan["mismatch_count"] == 0,
                "faithful_implies_good": rv_scan["faithful_good_violations"] == 0,
                "good_but_not_faithful_witness_exists": rv_scan["good_not_faithful_witness"] is not None,
            },
        }
    )
    model_by_id = {m["model_id"]: m for m in criteria_out["concrete_models"]}
    wrong = model_by_id["m_wrong_polarity"]["predicates"]
    exog_model = model_by_id["m_exogenous_scripted"]["predicates"]
    theorems.append(
        {
            "id": "T5",
            "name": "good_regulator_separations",
            "label": "proved",
            "statement": "Good-regulator, trivial-thermostat, endogenous-feedback and set-point-maintenance notions are pairwise non-equivalent. A single constant action admissible for all disturbances is a good regulator with no internal variety (trivial case); an action-sufficient coarsening is good but not a faithful model; an endogenous feedback loop with inverted polarity has FEEDBACK/ENDOGENOUS true but is not a good regulator; an externally scripted action can restore without any internal sensor loop (exogenous good regulator).",
            "hypotheses": ["H_FINITE_TABLE", "H_COUNTERMODEL_SEPARATION"],
            "evidence": {
                "constant_regulator_good_tables": t["constant_regulator_good_tables"],
                "constant_regulator_good_witness": rv_scan["constant_regulator_good_witness"],
                "good_not_faithful_witness": rv_scan["good_not_faithful_witness"],
                "endogenous_feedback_not_good_regulator_witness": {
                    "model_id": "m_wrong_polarity",
                    "FEEDBACK": wrong["FEEDBACK"],
                    "ENDOGENOUS": wrong["ENDOGENOUS"],
                    "RESTORE": wrong["RESTORE"],
                    "OVERGROWTH_RESIST": wrong["OVERGROWTH_RESIST"],
                },
                "exogenous_good_regulator_witness": {
                    "model_id": "m_exogenous_scripted",
                    "FEEDBACK": exog_model["FEEDBACK"],
                    "EXOGENOUS": exog_model["EXOGENOUS"],
                    "RESTORE_autonomous": exog_model["RESTORE"],
                    "external_restores": model_by_id["m_exogenous_scripted"]["specs"][
                        "restore_with_external"
                    ]["holds"],
                },
            },
            "checks": {
                "constant_good_tables_equals_tau1_tables": t["constant_regulator_good_tables"] == rv_scan["tau_histogram"].get("1", 0),
                "constant_good_witness_present": rv_scan["constant_regulator_good_witness"] is not None,
                "endogenous_feedback_without_restoration": wrong["FEEDBACK"] and not wrong["RESTORE"],
                "exogenous_without_feedback": exog_model["EXOGENOUS"] and not exog_model["FEEDBACK"],
            },
        }
    )
    theorems.append(
        {
            "id": "T6",
            "name": "feedback_and_polarity_necessity",
            "label": "proved",
            "statement": "For the declared 3-state thermostat plant, exhaustive sensor-partition/memoryless scans show: 4 valid policies; minimum 2 sensor cells and 2 actions; all valid policies have the required polarity (refuse at target under excess, uptake at below under supply); single-action restrictions, action-independent dynamics and constant-sensor controllers have zero valid policies. Opening the loop destroys restoration and/or overgrowth resistance.",
            "hypotheses": [
                "H_FINITE_PLANT",
                "H_MEMORYLESS_POLICY",
                "H_DECLARED_POLARITY",
                "H_BOUNDED_SPEC",
            ],
            "evidence": {
                "partitions_scanned": feedback["partitions_scanned"],
                "valid_policies_total": feedback["valid_policies_total"],
                "min_sensor_cells_for_valid": feedback["min_sensor_cells_for_valid"],
                "used_action_counts": feedback["used_action_counts"],
                "single_action_ablations": feedback["single_action_ablations"],
                "action_independent_ablation_valid": feedback["action_independent_ablation_valid"],
                "polarity": feedback["polarity"],
                "requisite_characterization": feedback["requisite_characterization"],
                "controlled_reachable_from_damage": feedback[
                    "controlled_reachable_from_damage_under_supply"
                ],
            },
            "checks": dict(feedback["checks"]),
        }
    )
    obs_checks = {
        "rule184_conservation_proved": obs_certs["rule184_conservation"]["proved"],
        "conservation_obstruction_proved": obs_certs["conservation_obstruction"]["proved"],
        "monotonicity_obstruction_proved": obs_certs["monotonicity_obstruction"]["proved"],
        "universal_ejection_proved": obs_certs["universal_ejection"]["proved"],
        "actuator_authority_proved": obs_certs["actuator_authority"]["proved"],
        "eca_controls_all_zero_failures": all(
            v["failures"] == 0 for v in obs_certs["eca_negative_controls"].values()
        ),
    }
    theorems.append(
        {
            "id": "T7",
            "name": "conservation_monotonicity_ejection_actuator_obstructions",
            "label": "proved",
            "statement": "Exact finite obstructions under named hypotheses: (a) a quantity conserved by every allowed transition and separating damage from the target forbids restoration by any controller; (b) a load nondecreasing under excess and strictly increasing below cap regardless of action forbids excess invariance; (c) universal ejection from a target state forbids invariant regulation for every controller class; (d) action-independent dynamics with target outside the controlled reachable set forbid restoration. Rule 184 particle-number conservation is verified exhaustively on ring widths 1..8.",
            "hypotheses": [
                "H_CONSERVED_QUANTITY",
                "H_MONOTONE_LOAD",
                "H_UNIVERSAL_EJECTION",
                "H_ACTION_INDEPENDENT_DELTA",
                "H_FINITE_DETERMINISTIC",
            ],
            "evidence": {
                "rule184": obs_certs["rule184_conservation"],
                "eca_negative_controls": obs_certs["eca_negative_controls"],
                "conservation": obs_certs["conservation_obstruction"],
                "monotonicity": obs_certs["monotonicity_obstruction"],
                "universal_ejection": obs_certs["universal_ejection"],
                "actuator_authority": obs_certs["actuator_authority"],
            },
            "checks": obs_checks,
        }
    )
    theorems.append(
        {
            "id": "T8",
            "name": "exogenous_endogenous_separation",
            "label": "proved",
            "statement": "Externally scripted open-loop control is separated exactly from endogenous closed-loop control. On the declared plant with constant internal readout, no endogenous controller with memory states up to 3 restores the target (2,16,216 controllers scanned; 0 valid), all 16 open-loop action sequences of length 4 fail, a 1-bit external damage notification suffices, and refining the internal sensor to 2 cells makes a memoryless endogenous regulator exist. The same observed trajectory can be generated by an endogenous sensor loop or by an external script, but the script fails on a held-out damage scenario.",
            "hypotheses": [
                "H_ENDO_ACTION_FROM_INTERNAL_ONLY",
                "H_EXO_EXTERNAL_SIGNAL",
                "H_BOUNDED_CONTROLLER_CLASS",
                "H_FINITE_HORIZON",
            ],
            "evidence": {
                "endogenous_constant_sensor_scan": exo["endogenous_constant_sensor_scan"],
                "open_loop_clocked": exo["open_loop_clocked"],
                "external_notification_policy": exo["external_notification_policy"],
                "sensor_refinement": exo["sensor_refinement"],
                "scripted_alias": exo["scripted_alias"],
            },
            "checks": dict(exo["checks"]),
        }
    )
    theorems.append(
        {
            "id": "T9",
            "name": "sufficiency_and_composition",
            "label": "proved",
            "statement": "Direct product of finite validated endogenous regulators composes: the product plant with product sensor partition, product controller and product target class satisfies invariance, restoration, excess resistance and fluctuation persistence exactly. For a finite deterministic map and target set A, every cycle contained in A iff every state eventually enters A and stays; this cycle criterion is verified exhaustively on all maps with |S|<=3 and all nonempty targets, and the repeated-recovery condition is checked on the thermostat operating subset.",
            "hypotheses": [
                "H_PRODUCT_PLANT",
                "H_PRODUCT_CONTROLLER",
                "H_FINITE_DETERMINISTIC",
                "H_REPEATED_RECOVERY_WORD",
            ],
            "evidence": {
                "product": suf["product"],
                "cycle_criterion": suf["cycle_criterion"],
                "thermostat_recovery_subset": suf["thermostat_recovery_subset"],
            },
            "checks": {
                "product_all_hold": suf["product"]["all_hold"],
                "cycle_criterion_proved": suf["cycle_criterion"]["proved"],
                "thermostat_recovery_subset_holds": suf["thermostat_recovery_subset"][
                    "enters_target_and_stays"
                ],
                "all_checks_passed": suf["all_checks_passed"],
            },
        }
    )
    gauge_checks = {
        "witness_count": len(gauges),
        "all_witness_checks_passed": all(
            all(bool(v) for v in w.get("checks", {}).values()) for w in gauges
        ),
        "witness_ids": [w["id"] for w in gauges],
    }
    theorems.append(
        {
            "id": "T10",
            "name": "gauge_representation_flips",
            "label": "proved",
            "statement": "Classification is relative to declared gauge/representation choices. Exact CA witnesses (Rule 170, N=8, pure-shift background 01) show spatial-translation and temporal-origin gauge invariance of the canonical trajectory and target, together with verdict flips under a narrow observation window, a background-phase mismatch and a changed target predicate. FSM witnesses show action/memory relabel invariance and flips under sensor coarsening, target-class change and endogenous/exogenous scripted aliasing.",
            "hypotheses": [
                "H_DECLARED_GAUGE",
                "H_DECLARED_READOUT",
                "H_DECLARED_TARGET",
                "H_BOUNDED_CAPS",
            ],
            "evidence": {"gauges": gauges},
            "checks": gauge_checks,
        }
    )
    zero_homeo_panel = panel_out["category_counts"].get("endogenous_homeostatic_candidate", 0)
    theorems.append(
        {
            "id": "T11",
            "name": "eca_panel_bounded_cybernetic_classification",
            "label": "finite-checked",
            "statement": "On the declared 15-rule ECA panel with Stage-A primary pure-shift backgrounds, exact bounded evaluation yields category counts and zero endogenous homeostatic candidates; all 15 backgrounds match Stage-A exactly. This is a bounded finite-probe classification relative to declared readout rows, fixed cell event anchors and caps, not a universal impossibility theorem.",
            "hypotheses": [
                "H_DECLARED_PANEL",
                "H_DECLARED_BACKGROUNDS",
                "H_DECLARED_PROBES_AND_CAPS",
                "H_BOUNDED_SCAN",
            ],
            "evidence": {
                "category_counts": panel_out["category_counts"],
                "background_exact_match_count": panel_out["background_exact_match_count"],
                "axiom_violations_total": panel_out["axiom_violations_total"],
                "caps": panel_out["caps"],
                "negative_controls": neg_controls,
                "zero_homeostatic_candidates": zero_homeo_panel == 0,
            },
            "checks": {
                "backgrounds_match_stage_a_15_of_15": panel_out["background_exact_match_count"] == 15,
                "axiom_violations_zero": panel_out["axiom_violations_total"] == 0,
                "zero_homeostatic_candidates": zero_homeo_panel == 0,
                "negative_controls_zero_failures": all(
                    v["failures"] == 0 for v in neg_controls.values()
                ),
            },
        }
    )
    theorems.append(
        {
            "id": "T12",
            "name": "rule54_general_cycle_bounded_classification",
            "label": "finite-checked",
            "statement": "The declared Rule-54 general temporal-cycle family on N=80 reproduces the Stage-A A_2..A_12 catalog (11/11 records exact, including A4 rows/key SHA-256), has unconditional safe-resource uptake on the bounded subset, interior-only component restoration (boundary components never restored), overgrowth under excess resources (A4+two safe resources -> A6), and no autonomous fluctuation persistence. Its cybernetic vector is persistence_only with no state-conditioned resource actuator or requisite response variety; external schedules restore it but are exogenous.",
            "hypotheses": [
                "H_DECLARED_RULE54_BACKGROUND",
                "H_DECLARED_RESOURCE_FAMILY",
                "H_DECLARED_CATALOG_CONSTRUCTION",
                "H_BOUNDED_SCAN",
            ],
            "evidence": {
                "background": rule54_out["background"],
                "provenance_matched_orders": rule54_out["provenance_matched_orders"],
                "provenance_compared_orders": rule54_out["provenance_compared_orders"],
                "a4_witness": rule54_out["a4_witness"],
                "uptake": {k: v for k, v in rule54_out["uptake"].items() if k != "rows"},
                "deletion": {k: v for k, v in rule54_out["deletion"].items() if k != "rows"},
                "excess": rule54_out["excess"],
                "base_flags": rule54_out["base_flags"],
                "predicates": rule54_out["predicates"],
                "category": rule54_out["category"],
            },
            "checks": {
                "background_verified_no_failures": rule54_out["background"]["background_failures"] == 0,
                "pure_shift_not_applicable": rule54_out["background"]["pure_shift_applicable"] is False,
                "catalog_reproduced_11_of_11": rule54_out["provenance_matched_orders"]
                == rule54_out["provenance_compared_orders"]
                == 11,
                "a4_matches_stage_a": rule54_out["a4_witness"]["matches_stage_a"],
                "safe_uptake_unconditional_on_subset": rule54_out["uptake"][
                    "unconditional_safe_uptake"
                ],
                "boundary_components_never_restored": rule54_out["deletion"][
                    "boundary_restored"
                ]
                == 0,
                "overgrowth_not_resisted": rule54_out["excess"]["overgrowth_resisted"] is False,
                "category_persistence_only": rule54_out["category"] == "persistence_only",
                "zero_axiom_violations": rule54_out["axiom_violations"] == [],
            },
        }
    )
    return theorems


def _checks(
    criteria_out: Dict[str, Any],
    rv_scan: Dict[str, Any],
    feedback: Dict[str, Any],
    obs_certs: Dict[str, Any],
    exo: Dict[str, Any],
    suf: Dict[str, Any],
    gauges: List[Dict[str, Any]],
    panel_out: Dict[str, Any],
    rule54_out: Dict[str, Any],
    neg_controls: Dict[str, Any],
    provenance: Dict[str, Any],
    theorems: List[Dict[str, Any]],
) -> Dict[str, Any]:
    items: List[Dict[str, Any]] = []

    def add(name: str, passed: bool, detail: Any = "") -> None:
        items.append({"name": name, "passed": bool(passed), "detail": detail})

    # criteria / truth table
    add("criteria.concrete_models_count_positive", criteria_out["concrete_model_count"] >= 8, criteria_out["concrete_model_count"])
    add("criteria.axiom_violations_zero", criteria_out["axiom_violations_total"] == 0, criteria_out["axiom_violations_total"])
    tt = criteria_out["truth_table"]
    add("truth_table.assignments_4096", tt["assignments_total"] == 4096, tt["assignments_total"])
    add("truth_table.admissible_plus_inadmissible", tt["admissible_models"] + tt["inadmissible_models"] == 4096, [tt["admissible_models"], tt["inadmissible_models"]])
    add("truth_table.valid_plus_non_implications_ordered_pairs", tt["valid_implication_count"] + tt["non_implication_count"] == tt["ordered_pairs"], [tt["valid_implication_count"], tt["non_implication_count"]])
    led = criteria_out["headline_ledger"]
    add("headline.all_invalid_covered_by_concrete", led["all_invalid_covered"], [led["invalid_covered_by_concrete"], led["invalid_entries"]])
    add("headline.valid_no_concrete_violation", led["all_valid_no_concrete_violation"], led["valid_entries_with_concrete_violation"])

    # requisite / good regulator scan
    add("rv_scan.all_checks_passed", rv_scan["all_checks_passed"], rv_scan["mismatch_count"])
    add("rv_scan.tables_5050", rv_scan["totals"]["tables"] == 5050, rv_scan["totals"]["tables"])
    add("rv_scan.regulator_tables_2924", rv_scan["totals"]["regulator_tables"] == 2924, rv_scan["totals"]["regulator_tables"])
    add("rv_scan.empty_admissible_2126", rv_scan["totals"]["empty_admissible"] == 2126, rv_scan["totals"]["empty_admissible"])
    add("rv_scan.helly_66", rv_scan["totals"]["pairwise_compatible_but_joint_empty"] == 66, rv_scan["totals"]["pairwise_compatible_but_joint_empty"])
    add("rv_scan.tau_histogram_994_1792_138", rv_scan["tau_histogram"] == {"1": 994, "2": 1792, "3": 138}, rv_scan["tau_histogram"])
    add("rv_scan.constant_good_equals_tau1", rv_scan["totals"]["constant_regulator_good_tables"] == 994, rv_scan["totals"]["constant_regulator_good_tables"])
    add("rv_scan.good_not_faithful_exists", rv_scan["good_not_faithful_witness"] is not None, rv_scan["good_not_faithful_witness"])

    # feedback / polarity
    for k, v in feedback["checks"].items():
        add(f"feedback.{k}", v, "")
    add("feedback.polarity_wrong_zero", feedback["polarity"]["valid_with_wrong_polarity"] == 0, feedback["polarity"])

    # obstructions
    for k, v in obs_certs["rule184_conservation"].items():
        if k in ("proved",):
            add(f"obstruction.rule184.{k}", v, obs_certs["rule184_conservation"]["local_checks"])
    add("obstruction.rule184.local_zero_failures", obs_certs["rule184_conservation"]["local_failures"] == [], obs_certs["rule184_conservation"]["local_checks"])
    add("obstruction.rule184.ring_zero_failures", obs_certs["rule184_conservation"]["ring_failures"] == [], obs_certs["rule184_conservation"]["ring_states_checked"])
    add("obstruction.conservation_proved", obs_certs["conservation_obstruction"]["proved"], obs_certs["conservation_obstruction"]["valid_policies"])
    add("obstruction.monotonicity_proved", obs_certs["monotonicity_obstruction"]["proved"], obs_certs["monotonicity_obstruction"]["valid_policies"])
    add("obstruction.universal_ejection_proved", obs_certs["universal_ejection"]["proved"], obs_certs["universal_ejection"]["memoryless_valid"])
    add("obstruction.actuator_authority_proved", obs_certs["actuator_authority"]["proved"], obs_certs["actuator_authority"]["valid_policies"])
    add("obstruction.eca_controls_zero_failures", all(v["failures"] == 0 for v in obs_certs["eca_negative_controls"].values()), obs_certs["eca_negative_controls"])

    # exogenous separation
    for k, v in exo["checks"].items():
        add(f"exogenous.{k}", v, "")
    add("exogenous.constant_sensor_scan_counts", exo["endogenous_constant_sensor_scan"] == {"1": {"controllers_scanned": 2, "valid": 0}, "2": {"controllers_scanned": 16, "valid": 0}, "3": {"controllers_scanned": 216, "valid": 0}}, exo["endogenous_constant_sensor_scan"])
    add("exogenous.open_loop_16_zero_valid", exo["open_loop_clocked"]["sequences_scanned"] == 16 and exo["open_loop_clocked"]["valid"] == 0, exo["open_loop_clocked"])

    # sufficiency
    add("sufficiency.product_all_hold", suf["product"]["all_hold"], suf["product"]["product_controller_cells"])
    add("sufficiency.cycle_criterion_zero_mismatches", suf["cycle_criterion"]["mismatches"] == 0, suf["cycle_criterion"]["small_map_checks"])
    add("sufficiency.thermostat_recovery_subset", suf["thermostat_recovery_subset"]["enters_target_and_stays"], suf["thermostat_recovery_subset"])

    # gauges
    for w in gauges:
        for k, v in w.get("checks", {}).items():
            add(f"gauge.{w['id']}.{k}", v, "")
    add("gauge.witness_count_5", len(gauges) == 5, len(gauges))

    # panel
    add("panel.background_match_15", panel_out["background_exact_match_count"] == 15, panel_out["background_exact_match_count"])
    add("panel.axiom_violations_zero", panel_out["axiom_violations_total"] == 0, panel_out["axiom_violations_total"])
    add("panel.category_count_sum_15", sum(panel_out["category_counts"].values()) == 15, panel_out["category_counts"])
    add("panel.zero_homeostatic_candidates", panel_out["category_counts"].get("endogenous_homeostatic_candidate", 0) == 0, panel_out["category_counts"])
    for rule, rec in neg_controls.items():
        add(f"panel.negative_control_rule{rule}_zero_failures", rec["failures"] == 0, rec)

    # rule54
    add("rule54.background_zero_failures", rule54_out["background"]["background_failures"] == 0, rule54_out["background"]["background_checks"])
    add("rule54.not_pure_shift", rule54_out["background"]["pure_shift_applicable"] is False, rule54_out["background"]["F_of_1000"])
    add("rule54.catalog_11_of_11", rule54_out["provenance_matched_orders"] == 11 and rule54_out["provenance_compared_orders"] == 11, [rule54_out["provenance_matched_orders"], rule54_out["provenance_compared_orders"]])
    add("rule54.a4_matches_stage_a", rule54_out["a4_witness"]["matches_stage_a"], rule54_out["a4_witness"]["rows_sha256"])
    add("rule54.uptake_all_growth", rule54_out["uptake"]["growth"] == rule54_out["uptake"]["trials"] and rule54_out["uptake"]["trials"] > 0, [rule54_out["uptake"]["growth"], rule54_out["uptake"]["trials"]])
    add("rule54.no_same_order_refusal", rule54_out["uptake"]["same_order_refusals"] == 0, rule54_out["uptake"]["same_order_refusals"])
    add("rule54.boundary_restored_zero", rule54_out["deletion"]["boundary_restored"] == 0, [rule54_out["deletion"]["boundary_restored"], rule54_out["deletion"]["boundary_total"]])
    add("rule54.excess_grows_beyond_target", rule54_out["excess"]["overgrowth_resisted"] is False, rule54_out["excess"]["records"])
    add("rule54.flags_persistence_only", rule54_out["category"] == "persistence_only" and rule54_out["base_flags"]["ACTUATOR"] is False and rule54_out["base_flags"]["REQUISITE"] is False, rule54_out["base_flags"])
    add("rule54.axiom_violations_zero", rule54_out["axiom_violations"] == [], rule54_out["axiom_violations"])

    # provenance
    for key, entry in provenance.items():
        if key == "_raw":
            continue
        add(f"provenance.{key}.sha256_recorded", len(entry["sha256"]) == 64, entry["sha256"])

    # theorem labels
    add("theorems.count_12", len(theorems) == 12, len(theorems))
    add("theorems.all_labeled", all(t["label"] in ("proved", "finite-checked", "conjectural") for t in theorems), [t["label"] for t in theorems])
    add("theorems.all_checks_pass", all(all(bool(v) for v in t["checks"].values() if isinstance(v, bool)) for t in theorems), "")

    failed = [it for it in items if not it["passed"]]
    return {"total": len(items), "failed": len(failed), "failed_names": [it["name"] for it in failed], "items": items}


def build_results() -> Dict[str, Any]:
    provenance = _load_provenance()
    raw_provenance = provenance.pop("_raw")
    criteria_out = criteria.evaluate_all()
    rv_scan = obstructions.requisite_and_good_regulator_scan()
    feedback = obstructions.feedback_and_polarity_scan()
    obs_certs = obstructions.obstruction_certificates()
    exo = obstructions.exogenous_separation_witnesses()
    suf = obstructions.sufficiency_composition()
    gauges = obstructions.gauge_representation_witnesses()
    panel_out = panel.evaluate_panel()
    rule54_out = panel.evaluate_rule54(raw_provenance["stage_a_rule54_thermostat"])
    neg_controls = panel.panel_negative_controls()

    theorems = _theorems(
        criteria_out, rv_scan, feedback, obs_certs, exo, suf, gauges, panel_out, rule54_out, neg_controls
    )
    checks = _checks(
        criteria_out, rv_scan, feedback, obs_certs, exo, suf, gauges, panel_out, rule54_out,
        neg_controls, provenance, theorems,
    )

    definitions = {
        "plant": {
            "schema": "(X, D, U, delta, A, kappa, nominal, excess, supply, load)",
            "X": "finite nonempty internal structural state set",
            "D": "finite nonempty disturbance/environment alphabet",
            "U": "finite nonempty actuator/uptake alphabet",
            "delta": "exact deterministic transition delta(x,d,u)",
            "A": "declared nonempty target/set-point class subset X",
            "kappa": "declared external damage intervention do() map (not a controller channel)",
        },
        "controller": {
            "schema": "deterministic Mealy machine (C,c0,mu,lambda) with sensor partition sigma: X -> Y",
            "closed_loop": "((x,c),d) -> (delta(x,d,lambda(c,sigma(x))), mu(c,sigma(x)))",
            "internal": "non-constant internal readout/state alphabet available (>=2 readout values)",
            "sensor": "readout distinguishes target from at least one non-target operating state",
            "actuator": "non-constant admissible action requirement across declared operating conditions (same event, different internal context)",
            "memory": "declared controller class requires >=2 memory states (memoryless valid count 0 and memory controller valid count >0)",
            "feedback": "INTERNAL and SENSOR and ACTUATOR (closed sensor -> action -> response loop)",
            "endogenous": "FEEDBACK and not EXT_CONTROL_PRESENT; action depends only on internal memory/readout, no clock/schedule/external readout/external notification",
            "exogenous": "EXT_CONTROL_PRESENT and EXT_CONTROL_REQUIRED (external control present and ablation shows it is required)",
        },
        "predicate_formulas": {
            "FEEDBACK": "INTERNAL and SENSOR and ACTUATOR",
            "ENDOGENOUS": "FEEDBACK and not EXT_CONTROL_PRESENT",
            "EXOGENOUS": "EXT_CONTROL_PRESENT and EXT_CONTROL_REQUIRED",
            "PERSIST_ONLY": "PERSIST and not FEEDBACK and not RESTORE and not OVERGROWTH_RESIST and not EXT_CONTROL_PRESENT",
            "MAINTAIN": "PERSIST and SETPOINT and RESTORE and OVERGROWTH_RESIST and FLUCT_PERSIST",
            "HOMEOSTATIC_REGULATION": "MAINTAIN and ENDOGENOUS and REQUISITE",
        },
        "semantic_axioms": [
            "MEMORY -> INTERNAL",
            "SENSOR -> INTERNAL",
            "EXT_CONTROL_REQUIRED -> EXT_CONTROL_PRESENT",
            "PERSIST -> SETPOINT",
            "RESTORE -> SETPOINT",
            "OVERGROWTH_RESIST -> SETPOINT",
            "FLUCT_PERSIST -> SETPOINT",
        ],
        "requisite_variety_table": {
            "admissible_sets": "U_adm(d) = {u : T(d,u) = accept}",
            "tau": "minimum hitting-set size of the nonempty family {U_adm(d)}",
            "full_sensing_policy_bound": "every valid policy uses >= tau distinct actions; some uses exactly tau",
            "context_bound": "exists regulator with q internal contexts iff tau <= min(q, |U|)",
            "good_regulator_partition": "memoryless regulator factors through partition iff every cell has nonempty joint intersection of admissible action sets",
        },
        "do_semantics": {
            "do_internal": "set internal memory/state component",
            "do_structure": "set structural state / ECA cells",
            "do_env": "present declared disturbance/resource environment",
            "do_damage": "apply declared external damage map kappa or cell flip",
            "do_actuator": "external state write outside the microscopic rule (exogenous; counted as external control)",
            "do_readout": "change readout/window/target class only (representation gauge)",
            "do_background": "change declared background/gauge only",
        },
    }

    limitations = [
        "All statements are exact finite certificates under the declared caps; bounded scans never establish asymptotic, unbounded or universal claims.",
        "Truth-table implications are truth-functional over the declared Boolean formulas; operational dependencies beyond the formulas are checked separately on the concrete finite model suite.",
        "Panel and Rule-54 classifications are relative to declared backgrounds, readout rows, fixed event anchors, target classes and caps; changing them can flip verdicts (gauge witnesses recorded).",
        "The Rule-54 A_n baseline is evaluated on the declared safe-anchor resource channel; Stage-A nonlocal two-site conditional tokens are outside this declared channel and are not imported as an endogenous actuator.",
        "ENDOGENOUS is the operational closed-loop predicate FEEDBACK and not EXT_CONTROL_PRESENT; it does not assert maintenance. HOMEOSTATIC_REGULATION additionally requires SETPOINT, PERSIST, RESTORE, OVERGROWTH_RESIST, FLUCT_PERSIST and REQUISITE.",
        "No biological-agency, actual-life, physical-thermostat/hardware, physical-constant, completed-theory-of-regulation or absolute first-thermostat claim is made.",
    ]

    summary = {
        "concrete_model_count": criteria_out["concrete_model_count"],
        "truth_table_admissible_models": criteria_out["truth_table"]["admissible_models"],
        "truth_table_valid_implications": criteria_out["truth_table"]["valid_implication_count"],
        "truth_table_non_implications": criteria_out["truth_table"]["non_implication_count"],
        "headline_entries": criteria_out["headline_ledger"]["entry_count"],
        "headline_invalid_covered": criteria_out["headline_ledger"]["invalid_covered_by_concrete"],
        "requisite_tables": rv_scan["totals"]["tables"],
        "requisite_regulator_tables": rv_scan["totals"]["regulator_tables"],
        "requisite_empty_admissible": rv_scan["totals"]["empty_admissible"],
        "requisite_tau_histogram": rv_scan["tau_histogram"],
        "good_partitions_total": rv_scan["totals"]["good_partitions_total"],
        "good_but_not_faithful_partitions": rv_scan["totals"]["good_but_not_faithful_partitions"],
        "thermostat_valid_policies": feedback["valid_policies_total"],
        "panel_category_counts": panel_out["category_counts"],
        "panel_background_match": panel_out["background_exact_match_count"],
        "rule54_catalog_matched_orders": rule54_out["provenance_matched_orders"],
        "rule54_uptake_trials": rule54_out["uptake"]["trials"],
        "rule54_uptake_growth": rule54_out["uptake"]["growth"],
        "rule54_category": rule54_out["category"],
        "theorem_count": len(theorems),
        "check_total": checks["total"],
        "check_failed": checks["failed"],
    }

    results: Dict[str, Any] = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "evidence_type": "exact Boolean/integer/finite-set arithmetic, finite-state enumeration and SHA-256 over deterministic ASCII JSON; no floating point, no RNG, no wall clock, no sibling-lane imports",
        "conventions": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "ring": "cell i is bit i, cell 0 leftmost; neighbours i-1,i+1 mod N",
            "pure_shift_background": "F_R(w)=shift_s(w), shift_s(w)[i]=w[(i-s) mod p], L=p/gcd(p,s); raw and signed s reported separately",
            "general_temporal_cycle_background": "Rule 54: B_0=1000 -> B_1=1101 -> B_2=0010 -> B_3=0111; p=4, L=4; not pure-shift, raw/signed s=null",
            "defect": "D_t = X_t XOR B_t; components are maximal cyclic contiguous defect runs",
            "gauge": "spatial translation and temporal origin/cycle phase; reflection not quotiented by default",
            "controller_loop": "((x,c),d) -> (delta(x,d,lambda(c,sigma(x))), mu(c,sigma(x)))",
            "exactness": "exact integer/Boolean/finite-set arithmetic; deterministic ASCII SHA-256; explicit finite caps",
        },
        "caps": CAPS,
        "definitions": definitions,
        "prior_provenance": provenance,
        "criteria": criteria_out,
        "requisite_variety_scan": rv_scan,
        "feedback_and_polarity": feedback,
        "obstruction_certificates": obs_certs,
        "exogenous_separation": exo,
        "sufficiency_composition": suf,
        "gauge_witnesses": gauges,
        "panel": panel_out,
        "rule54_general_cycle": rule54_out,
        "panel_negative_controls": neg_controls,
        "theorems": theorems,
        "checks": checks,
        "summary": summary,
        "limitations": limitations,
        "open_questions": [
            {
                "id": "OQ1",
                "label": "conjectural",
                "question": "Whether a localized ECA organization under another declared background/readout/event convention or nonlocal token channel implements a closed endogenous set-point loop with restoration, overgrowth resistance and fluctuation persistence.",
                "bounded_evidence": "Declared panel and Rule-54 safe-channel classifications return zero endogenous homeostatic candidates under the declared caps; this is a bounded negative only.",
            },
            {
                "id": "OQ2",
                "label": "conjectural",
                "question": "Whether the minimal requisite-variety/context cardinality bound tightens when controller memory is restricted to histories of a fixed length and the reactor class is not memoryless.",
                "bounded_evidence": "Exact for memoryless/factored regulators on all tables |D|<=4, |U|<=3; the memory-history sequential case is open outside declared finite witnesses.",
            },
        ],
        "next_step": "Stage-C adversarial lanes can independently re-derive the requisite-variety cardinality bound, good-regulator partition theorem, feedback/obstruction certificates and gauge flips, and audit panel/readout/event-anchor conventions and the bounded Rule-54 negative.",
    }
    return results


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_outputs(results: Dict[str, Any]) -> Dict[str, Any]:
    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(results, indent=1, sort_keys=True) + "\n"
    RESULTS_PATH.write_text(text, encoding="utf-8")
    results_sha = _sha256_path(RESULTS_PATH)
    results_bytes = RESULTS_PATH.stat().st_size
    source_sha256: Dict[str, Any] = {}
    missing: List[str] = []
    for rel in OWNED_SOURCE_FILES:
        path = REPO_ROOT / rel
        if not path.exists():
            missing.append(rel)
            source_sha256[rel] = None
        else:
            source_sha256[rel] = _sha256_path(path)
    claim_count = 0
    claims_path = LANE_DIR / "claims.tsv"
    if claims_path.exists():
        lines = claims_path.read_text(encoding="utf-8").strip().split("\n")
        claim_count = max(0, len(lines) - 1)
    manifest: Dict[str, Any] = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "results_file": "data/results.json",
        "results_sha256": results_sha,
        "results_bytes": results_bytes,
        "source_sha256": source_sha256,
        "missing_source_files": missing,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "parameters": CAPS,
        "evidence_type": results["evidence_type"],
        "theorem_count": len(results["theorems"]),
        "check_count": results["checks"]["total"],
        "check_failures": results["checks"]["failed"],
        "claim_file": "claims.tsv",
        "claim_count": claim_count,
    }
    MANIFEST_PATH.write_text(
        json.dumps(manifest, indent=1, sort_keys=True) + "\n", encoding="utf-8"
    )
    return manifest


def main() -> None:
    results = build_results()
    manifest = write_outputs(results)
    print("lane:", LANE)
    print("checks:", results["checks"]["total"], "failed:", results["checks"]["failed"])
    print("theorems:", len(results["theorems"]))
    print("summary:", json.dumps(results["summary"], sort_keys=True))
    print("results_sha256:", manifest["results_sha256"])


if __name__ == "__main__":
    main()
