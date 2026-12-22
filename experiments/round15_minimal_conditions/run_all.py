"""Deterministic driver for Round-15 lane A4 (``minimal_conditions``).

Run from the repository root::

    python3 -m experiments.round15_minimal_conditions.run_all

Writes ``experiments/round15_minimal_conditions/data/results.json`` and
``experiments/round15_minimal_conditions/manifest.json``.  All arithmetic is
exact Boolean/integer/finite-set arithmetic plus SHA-256 over deterministic
ASCII JSON.  No RNG, wall clock, floating point or sibling-lane imports.

The driver evaluates:
- the exhaustive requisite-variety/sensor-partition table scan
  (``|D| <= 4``, ``|U| <= 3``; 5050 tables);
- the exhaustive 2-state plant scan (256 plants, sensors constant/identity,
  controllers up to 2 memory states);
- the curated minimal thermostat model and its ablations;
- the memory-necessity, exogenous-separation, persistence-only and
  plant-level requisite-variety witnesses;
- the conservation, monotonicity, universal-ejection, transitive-reset and
  actuator-authority obstructions, including a Rule-184 ring-N=12
  particle-number conservation instance;
- Round-14 Rule-54 baseline results parsed as read-only data with SHA-256
  provenance.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any, Dict, List

from . import core, models, scans

LANE = "round15_minimal_conditions"
OWNER = "round15-minimal-conditions"
ROUND = 15
COMMAND = "python3 -m experiments.round15_minimal_conditions.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round15_minimal_conditions.py"

LANE_DIR = Path(__file__).resolve().parent
REPO_ROOT = LANE_DIR.parents[1]
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"

OWNED_SOURCE_FILES = [
    "experiments/round15_minimal_conditions/__init__.py",
    "experiments/round15_minimal_conditions/core.py",
    "experiments/round15_minimal_conditions/models.py",
    "experiments/round15_minimal_conditions/scans.py",
    "experiments/round15_minimal_conditions/run_all.py",
    "experiments/round15_minimal_conditions/notes.md",
    "experiments/round15_minimal_conditions/claims.tsv",
    "tests/test_round15_minimal_conditions.py",
]

PROVENANCE_PATHS = [
    "experiments/round14_competitive_hunt/data/results.json",
    "experiments/round14_cybernetic/data/results.json",
    "report_round14.md",
]

CAPS: Dict[str, Any] = {
    "requisite_variety_scan": {
        "max_disturbances": scans.MAX_DISTURBANCES,
        "max_actions": scans.MAX_ACTIONS,
        "policy_scan_cap": 100000,
    },
    "plant_scan_2state": {
        "plant_states": 2,
        "disturbances": 2,
        "actions": 2,
        "tables": 256,
        "sensor_partitions": ["constant", "identity"],
        "controller_memory_cap": 2,
        "recovery_steps": 2,
    },
    "minimal_thermostat": {
        "states": 3,
        "disturbances": 2,
        "actions": 2,
        "invariance_horizon": 3,
        "restore_words_horizon": 3,
        "damage_t_pre_horizon": 2,
        "damage_post_horizon": 2,
        "partitions_scanned": 5,
        "memoryless_policy_cap": 8,
    },
    "memory_necessity": {
        "states": 3,
        "disturbances": 1,
        "actions": 2,
        "declared_sensor_values": 2,
        "memory2_controller_space": 256,
        "constant_sensor_controller_cap": 3,
        "damage_t_pre_horizon": 2,
        "damage_post_horizon": 3,
    },
    "exogenous_separation": {
        "states": 3,
        "disturbances": 1,
        "actions": 2,
        "constant_sensor_controller_cap": 3,
        "open_loop_sequence_horizon": 4,
        "open_loop_sequences": 16,
    },
    "obstructions": {
        "conservation_states": 4,
        "monotonicity_states": 4,
        "universal_ejection_states": 3,
        "transitive_reset_states": 3,
        "rule184_ring_n": 12,
        "rule184_ring_states": 4096,
    },
}


def _rel(path: Path) -> str:
    return str(path.relative_to(REPO_ROOT)).replace(os.sep, "/")


def load_provenance() -> Dict[str, Any]:
    entries = []
    loaded: Dict[str, Any] = {}
    for rel in PROVENANCE_PATHS:
        path = REPO_ROOT / rel
        if not path.exists():
            entries.append({"path": rel, "exists": False, "bytes": None, "sha256": None})
            continue
        data = path.read_bytes()
        entries.append(
            {
                "path": rel,
                "exists": True,
                "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
            }
        )
        if rel.endswith(".json"):
            loaded[rel] = json.loads(data.decode("utf-8"))
        else:
            loaded[rel] = data.decode("utf-8")
    return {"entries": entries, "loaded": loaded}


def _derive_rule54_provenance(
    loaded: Dict[str, Any], check_items: List[Dict[str, Any]]
) -> Dict[str, Any]:
    rel = "experiments/round14_competitive_hunt/data/results.json"
    data = loaded.get(rel)
    if not isinstance(data, dict):
        return {"available": False, "source": rel}
    background = data.get("background", {})
    catalog = data.get("organization_catalog", {})
    orders = catalog.get("orders", [])
    witness = data.get("organization_witness_A4", {})
    growth = data.get("resource_uptake_growth", {})
    damage_tables = data.get("component_damage_tables", {})
    phase0 = damage_tables.get("phase0_by_order", [])
    sustained = data.get("sustained_protocols", {})
    negative = data.get("negative_controls", {})

    # Extract exact resource-growth rows of interest.
    growth_rows = {}
    for row in growth.get("rows", []):
        order = row.get("order")
        nxt = row.get("next_order")
        species = row.get("species", {})
        growth_rows[f"A{order}->A{nxt}"] = {
            "M_success": species.get("M", {}).get("success_to_next_order"),
            "M_total": species.get("M", {}).get("n_safe_anchors"),
            "P_success": species.get("P", {}).get("success_to_next_order"),
            "P_total": species.get("P", {}).get("n_safe_anchors"),
        }
    # A4 phase-0 component-damage rows and total repair successes.
    a4_damage_rows = [r for r in phase0 if r.get("order") == 4]
    a4_damage_summary = []
    a4_repair_success = 0
    a4_repair_total = 0
    for row in a4_damage_rows:
        res = row.get("resources", {})
        entry = {
            "component_index": row.get("component_index"),
            "alone_outcome": row.get("alone_outcome"),
            "M": {
                "success_to_target": res.get("M", {}).get("success_to_target"),
                "n_safe_anchors": res.get("M", {}).get("n_safe_anchors"),
            },
            "P": {
                "success_to_target": res.get("P", {}).get("success_to_target"),
                "n_safe_anchors": res.get("P", {}).get("n_safe_anchors"),
            },
        }
        a4_repair_success += int(entry["M"]["success_to_target"] or 0)
        a4_repair_total += int(entry["M"]["n_safe_anchors"] or 0)
        a4_repair_success += int(entry["P"]["success_to_target"] or 0)
        a4_repair_total += int(entry["P"]["n_safe_anchors"] or 0)
        a4_damage_summary.append(entry)

    growth_totals = growth.get("totals", {})
    result = {
        "available": True,
        "source": rel,
        "background": {
            "words": background.get("background_words"),
            "spatial_period_p": background.get("spatial_period_p"),
            "temporal_period_L": background.get("temporal_period_L"),
            "pure_shift_s": background.get("pure_shift_s"),
            "pure_shift_applicable": background.get("pure_shift_applicable"),
            "F_of_1000": background.get("F_of_1000"),
        },
        "catalog": {
            "named_class_count": catalog.get("named_class_count"),
            "expected_named_class_count": catalog.get("expected_named_class_count"),
            "orders_present": sorted(o.get("order") for o in orders),
            "periods": {f"A{o.get('order')}": o.get("period") for o in orders},
            "component_counts": {
                f"A{o.get('order')}": o.get("component_counts") for o in orders
            },
        },
        "A4_witness": {
            "period": witness.get("period"),
            "component_counts": witness.get("component_counts"),
            "defect_counts": witness.get("defect_counts"),
            "cycle_rows_sha256": witness.get("cycle_rows_sha256"),
            "cycle_key_sha256": witness.get("cycle_key_sha256"),
            "persistence_checks": witness.get("persistence", {}).get("checks"),
            "persistence_failures": witness.get("persistence", {}).get("failures"),
        },
        "resource_growth": {
            "rows_of_interest": {
                key: growth_rows[key]
                for key in ("A2->A3", "A3->A4", "A4->A5")
                if key in growth_rows
            },
            "totals": {
                "checks": growth_totals.get("checks"),
                "success": growth_totals.get("success"),
                "failures": growth_totals.get("failures"),
            },
        },
        "A4_component_damage_phase0": {
            "rows": a4_damage_summary,
            "all_alone_outcomes_A3": all(
                r["alone_outcome"] == "A3" for r in a4_damage_rows
            ),
            "repair_success_to_target_total": a4_repair_success,
            "repair_trials_total": a4_repair_total,
            "M_success_total": sum(
                int(r["M"]["success_to_target"] or 0) for r in a4_damage_summary
            ),
            "P_success_total": sum(
                int(r["P"]["success_to_target"] or 0) for r in a4_damage_summary
            ),
        },
        "sustained_protocols": {
            "all_M": {
                "ok": sustained.get("all_M", {}).get("ok"),
                "rounds_completed": sustained.get("all_M", {}).get("rounds_completed"),
                "rounds_requested": sustained.get("all_M", {}).get("rounds_requested"),
                "resource_uptake_events": sustained.get("all_M", {}).get(
                    "resource_uptake_events"
                ),
            },
            "alternating_MP": {
                "ok": sustained.get("alternating_MP", {}).get("ok"),
                "rounds_completed": sustained.get("alternating_MP", {}).get(
                    "rounds_completed"
                ),
                "rounds_requested": sustained.get("alternating_MP", {}).get(
                    "rounds_requested"
                ),
                "resource_uptake_events": sustained.get("alternating_MP", {}).get(
                    "resource_uptake_events"
                ),
            },
        },
        "negative_control_rule184": negative.get("rule184_particle_number_conservation"),
        "toy_model_mapping": {
            "L_damaged": "A3 (damage removes one component from A4 at phase 0)",
            "T_target": "A4 (period 4, 4 defect components)",
            "H_overgrown": "A5 (one safe resource added to A4: A4->A5 growth)",
            "restoration": "A3 + safe resource -> A4 (118/118 phase-0 safe trials)",
            "overgrowth_without_refusal": (
                "A4 + safe resource -> A5 (29/29 trials in A4->A5 row): the "
                "Round-14 baseline lacks a refusal clause; the toy thermostat "
                "adds internal-state-conditioned refusal at T"
            ),
        },
    }
    checks = {
        "background_p4_L4_not_pure_shift": (
            result["background"]["spatial_period_p"] == 4
            and result["background"]["temporal_period_L"] == 4
            and result["background"]["pure_shift_applicable"] is False
            and result["background"]["pure_shift_s"] is None
        ),
        "catalog_14_named_classes": (
            result["catalog"]["named_class_count"] == 14
            and result["catalog"]["expected_named_class_count"] == 14
        ),
        "resource_growth_255_of_255": (
            result["resource_growth"]["totals"]["checks"] == 255
            and result["resource_growth"]["totals"]["success"] == 255
            and result["resource_growth"]["totals"]["failures"] == []
        ),
        "A4_damage_all_components_A3": result["A4_component_damage_phase0"][
            "all_alone_outcomes_A3"
        ],
        "A4_repair_118_of_118": (
            result["A4_component_damage_phase0"]["repair_success_to_target_total"]
            == 118
            and result["A4_component_damage_phase0"]["repair_trials_total"] == 118
        ),
        "A4_to_A5_growth_29_of_29": (
            result["resource_growth"]["rows_of_interest"]["A4->A5"]["M_success"]
            == 14
            and result["resource_growth"]["rows_of_interest"]["A4->A5"]["M_total"]
            == 14
            and result["resource_growth"]["rows_of_interest"]["A4->A5"]["P_success"]
            == 15
            and result["resource_growth"]["rows_of_interest"]["A4->A5"]["P_total"]
            == 15
        ),
        "sustained_all_M_ok": result["sustained_protocols"]["all_M"]["ok"] is True,
        "sustained_alternating_MP_ok": result["sustained_protocols"][
            "alternating_MP"
        ]["ok"]
        is True,
    }
    for name, passed in checks.items():
        check_items.append(
            {
                "name": f"rule54_provenance:{name}",
                "passed": bool(passed),
            }
        )
    result["checks"] = checks
    return result


def build_definitions() -> Dict[str, Any]:
    return {
        "plant": {
            "tuple": "(X, D, U, delta, A, kappa, d0, d_x, d_supply)",
            "X": "finite nonempty internal structural states",
            "D": "finite nonempty disturbance/environment alphabet",
            "U": "finite nonempty actuator/resource-uptake alphabet",
            "delta": "exact deterministic transition X x D x U -> X",
            "A": "nonempty target/set-point class subset of X",
            "kappa": "declared one-step external damage intervention X -> X (do(), not a control channel)",
        },
        "controller": {
            "tuple": "(C, c0, mu, lambda)",
            "sensor": "canonical partition sigma of X (internal readout; sensor-label permutations are gauge)",
            "mu": "memory update C x Y -> C (depends only on controller memory and internal readout)",
            "lambda": "output policy C x Y -> U (depends only on controller memory and internal readout)",
            "endogenous": (
                "closed loop step ((x,c), d) -> (delta(x,d,lambda(c,sigma(x))), "
                "mu(c,sigma(x))); no access to d, step index, external clock, "
                "external schedule or external damage notification"
            ),
            "exogenous": (
                "action depends on external clock/time, direct disturbance readout "
                "or external damage-event notification; not a function of the "
                "internal readout and controller memory alone"
            ),
        },
        "specification_predicates": {
            "INV_NOM": "target invariance under nominal disturbance words (bounded horizon)",
            "INV_ALL": "target invariance under all disturbance words (bounded horizon, inductive for memoryless closure)",
            "INV_EXCESS": "overgrowth resistance: target invariance under excess-resource disturbance words",
            "RESTORE_WORDS": "damage restoration: from damage(A), all bounded post words ending in target and absorbing after first hit",
            "DAMAGE_AT_TIMES": "no-damage prefix stays target for all bounded prefix words; damage at any declared step then bounded post words restore and stay target",
            "DISTURBANCE_RECOVERY": "after any bounded disturbance word, nominal steps enter target within recovery window and stay",
            "ENDOGENOUS_HOMEOSTATIC": "ends_INV_ALL and INV_EXCESS and RESTORE_WORDS and DAMAGE_AT_TIMES for a declared endogenous controller",
        },
        "requisite_variety_table": {
            "T": "Boolean disturbance-response table T(d,u) in {accept, reject}",
            "U_adm(d)": "{u in U : T(d,u) = accept}",
            "tau": "minimum hitting-set size over nonempty U_adm(d); None if some U_adm(d) empty",
            "exact_sensor_condition": "sensor partition of D is admissible iff every cell B has intersection_{d in B} U_adm(d) nonempty",
            "minimal_regulator_states": "tau (canonical quotient partition of D; finite good-regulator analog)",
        },
    }


def _build_theorems(sections: Dict[str, Any], provenance: Dict[str, Any]) -> List[Dict[str, Any]]:
    rv = sections["requisite_variety_scan"]
    pscan = sections["plant_scan_2state"]
    t3 = sections["minimal_thermostat"]
    mem = sections["memory_necessity"]
    exo = sections["exogenous_separation"]
    persist = sections["persistence_only_separation"]
    rvp = sections["rv_plant_witness"]
    obs = sections["obstructions"]
    return [
        {
            "id": "T1",
            "name": "finite_endogenous_regulator_model",
            "statement": (
                "Endogenous homeostatic regulation is evaluated in a finite plant "
                "(X,D,U,delta,A,kappa) coupled to a finite Mealy controller "
                "(C,c0,mu,lambda) through an internal sensor partition sigma; the "
                "closed loop accesses only (c,sigma(x)), never d, time, schedule "
                "or external damage notification."
            ),
            "status": "proved",
            "hypotheses": ["finite deterministic alphabets", "declared sensor partition", "declared target class and caps"],
            "evidence": "definitions in results.json; curated model suite and tests",
        },
        {
            "id": "T2",
            "name": "requisite_variety_hitting_set",
            "statement": (
                "Let U_adm(d)={u:T(d,u) in A} and tau the minimum hitting-set size "
                "of the nonempty family {U_adm(d)}. A full-sensing regulator exists "
                "iff every U_adm(d) is nonempty and tau<=|U|; every valid policy "
                "uses at least tau distinct actions, and tau distinct actions "
                "suffice."
            ),
            "status": "proved",
            "hypotheses": ["Boolean disturbance-response table", "full disturbance sensing for the policy bound"],
            "finite_scope": rv["caps"],
            "exact_counts": {
                "tables": rv["totals"]["tables"],
                "with_regulator": rv["totals"]["tables_with_regulator"],
                "empty_admissible": rv["totals"]["tables_with_empty_admissible_set"],
                "min_used_actions_equals_tau": rv["totals"]["tables_min_used_actions_equals_tau"],
                "valid_policies_scanned": rv["totals"]["valid_policies_scanned_total"],
                "tau_histogram": rv["tau_histogram"],
            },
            "evidence": "results.json requisite_variety_scan; tests",
        },
        {
            "id": "T3",
            "name": "ashby_disjoint_action_corollary",
            "statement": (
                "Tau=|D| iff the nonempty admissible action sets are pairwise "
                "disjoint; under that disjointness hypothesis any regulator needs "
                "at least |D| distinct actions (finite Ashby |U|>=|D| necessity), "
                "and |U|>=|D| together with nonempty admissible sets is sufficient."
            ),
            "status": "proved",
            "hypotheses": ["nonempty pairwise-disjoint U_adm(d) for the lower bound"],
            "finite_scope": rv["caps"],
            "exact_counts": {
                "tables_tau_eq_d_iff_pairwise_disjoint": rv["totals"][
                    "tables_tau_eq_d_iff_pairwise_disjoint"
                ],
                "tables_with_regulator": rv["totals"]["tables_with_regulator"],
            },
            "evidence": "results.json requisite_variety_scan; tests",
        },
        {
            "id": "T4",
            "name": "sensor_partition_admissibility_and_helly_failure",
            "statement": (
                "A sensor partition of D factors a valid policy iff every cell has "
                "nonempty joint admissible-action intersection. Pairwise "
                "compatibility is necessary but not sufficient: finite Helly "
                "counterexamples exist."
            ),
            "status": "proved",
            "hypotheses": ["policy depends on D through the declared sensor partition"],
            "finite_scope": rv["caps"],
            "exact_counts": {
                "min_sensor_cells_equals_tau": rv["totals"][
                    "tables_min_sensor_cells_equals_tau"
                ],
                "helly_tables": rv["totals"][
                    "tables_pairwise_compatible_but_joint_empty"
                ],
                "helly_witnesses": rv["helly_witnesses"],
            },
            "evidence": "results.json requisite_variety_scan.helly_witnesses",
        },
        {
            "id": "T5",
            "name": "finite_conant_ashby_good_regulator_analog",
            "statement": (
                "Any finite regulator achieving the target for all disturbances "
                "induces on D an admissible partition (every internal-state cell "
                "lies in some admissible action preimage), so its internal state "
                "space has at least tau elements; the canonical tau-cell quotient "
                "achieves tau. A minimal good regulator is a minimal sufficient "
                "model of the disturbance-response classes."
            ),
            "status": "proved",
            "hypotheses": ["target acceptance depends only on (d,u)", "controller internal state is a function of d-history"],
            "finite_scope": rv["caps"],
            "exact_counts": {
                "tables_min_sensor_cells_equals_tau": rv["totals"][
                    "tables_min_sensor_cells_equals_tau"
                ],
                "tables_with_regulator": rv["totals"]["tables_with_regulator"],
            },
            "evidence": "results.json requisite_variety_scan; tests",
        },
        {
            "id": "T6",
            "name": "actuator_authority_obstruction",
            "statement": (
                "If some disturbance has U_adm(d)=empty (no admissible action), no "
                "regulator of any sensor or memory size exists; equivalently, "
                "if damage(kappa(x)) has no path to A in the controlled "
                "transition graph, restoration is impossible for any controller."
            ),
            "status": "proved",
            "hypotheses": ["exact finite plant transition table", "declared admissible set"],
            "exact_counts": {
                "empty_admissible_tables_in_scan": rv["totals"][
                    "tables_with_empty_admissible_set"
                ],
                "actuator_model_obstruction_holds": obs["actuator_authority"][
                    "obstruction_holds"
                ],
                "actuator_model_policies_scanned": obs["actuator_authority"][
                    "all_memoryless_policies_restore"
                ]["policies_scanned"],
                "actuator_model_valid_policies": obs["actuator_authority"][
                    "all_memoryless_policies_restore"
                ]["valid_policies_total"],
            },
            "evidence": "results.json obstructions.actuator_authority; requisite_variety_scan",
        },
        {
            "id": "T7",
            "name": "minimal_thermostat_conditions",
            "statement": (
                "On the declared 3-state plant (L damaged, T target, H overgrown) "
                "with disturbances {d0,dR} and actions {refuse,uptake}, endogenous "
                "homeostatic regulation (invariance under all disturbance words, "
                "overgrowth resistance, restoration under resource-supplied words, "
                "and arbitrary-time damage restoration) is achieved by a "
                "memoryless controller with exactly 2 sensor values and 2 action "
                "modes; fewer sensor values, fewer action modes, or action-"
                "independent dynamics fail."
            ),
            "status": "proved",
            "hypotheses": ["declared 3-state toy plant", "bounded horizons in caps", "memoryless controller class"],
            "finite_scope": CAPS["minimal_thermostat"],
            "exact_counts": {
                "classes_enumerated": t3["memoryless_scan"]["partitions_scanned"],
                "memoryless_policies_scanned": t3["memoryless_scan"][
                    "policies_scanned"
                ],
                "valid_memoryless_policies": t3["memoryless_scan"][
                    "valid_policies_total"
                ],
                "min_sensor_values": t3["minimal_parameters"]["min_sensor_values"],
                "min_actions_used": t3["minimal_parameters"]["min_actions_used"],
                "min_memory_states": t3["minimal_parameters"][
                    "min_controller_memory_states"
                ],
                "compat_min_sensor_cells": t3["required_action_compatibility"][
                    "min_sensor_cells_for_compatibility"
                ],
                "valid_witness_spec_checks": {
                    k: {
                        "checks": v["checks"] if isinstance(v, dict) else None,
                        "violations": v["violations"] if isinstance(v, dict) else None,
                    }
                    for k, v in t3["canonical_witness"]["spec_record"].items()
                    if isinstance(v, dict)
                },
            },
            "evidence": "results.json minimal_thermostat; tests",
        },
        {
            "id": "T8",
            "name": "feedback_loop_necessity_and_open_loop_separation",
            "statement": (
                "If the required action differs between target and an "
                "off-target state that a coarse/constant sensor merges, no "
                "open-loop (state-independent, clocked) action sequence and no "
                "constant-sensor Mealy controller of any size can satisfy both "
                "no-damage invariance and damage restoration; an exogenous "
                "damage-notification policy succeeds with zero sensor variety, "
                "and a 2-cell internal sensor refinement makes the controller "
                "endogenous."
            ),
            "status": "proved",
            "hypotheses": ["declared 3-state plant", "external notification allowed only for exogenous class", "bounded horizons and |C|<=3 exhaustive cap"],
            "finite_scope": CAPS["exogenous_separation"],
            "exact_counts": {
                "constant_sensor_controllers_scanned": exo[
                    "endogenous_constant_sensor_exhaustive"
                ],
                "open_loop_sequences_scanned": exo["open_loop_clocked_sequences"][
                    "sequences_scanned"
                ],
                "open_loop_valid": exo["open_loop_clocked_sequences"]["valid"],
                "exogenous_notification_valid": exo[
                    "exogenous_notification_policy"
                ]["valid"],
                "min_endogenous_sensor_cells": exo["sensor_refinement"][
                    "min_sensor_cells_memoryless"
                ],
            },
            "evidence": "results.json exogenous_separation; tests",
        },
        {
            "id": "T9",
            "name": "memory_necessity_and_sensor_partition_tradeoff",
            "statement": (
                "With the declared coarse sensor partition ((target, "
                "hidden_damaged), (manifest_damage)), no memoryless controller "
                "works but a 2-state Mealy controller does (exact minimality "
                "relative to the sensor); a constant sensor fails for every "
                "memory size up to exhaustive cap 3; sensor cardinality alone is "
                "not the invariant: the action-compatibility of the partition is."
            ),
            "status": "proved",
            "hypotheses": ["declared 3-state plant and coarse sensor partition", "bounded damage-time horizon", "|C|<=2 exhaustive for declared partition; constant-sensor cap 3"],
            "finite_scope": CAPS["memory_necessity"],
            "exact_counts": {
                "declared_memoryless_policies": mem[
                    "declared_partition_memoryless"
                ]["n_policies"],
                "declared_memoryless_valid": mem["declared_partition_memoryless"][
                    "n_valid"
                ],
                "declared_memory2_controllers_scanned": mem[
                    "declared_partition_memory2"
                ]["controllers_scanned"],
                "declared_memory2_valid": mem["declared_partition_memory2"][
                    "n_valid"
                ],
                "constant_sensor_exhaustive": mem[
                    "constant_sensor_exhaustive_up_to_3"
                ],
                "min_memory_states_declared_partition": mem["minimality"][
                    "declared_partition_min_memory_states"
                ],
                "memoryless_working_partitions": mem["minimality"][
                    "memoryless_working_partitions"
                ],
            },
            "evidence": "results.json memory_necessity; tests",
        },
        {
            "id": "T10",
            "name": "plant_level_requisite_variety_boundary",
            "statement": (
                "In the 3-state plant where disturbance d1 forces state 1 "
                "(requiring action a1) and d2 forces state 2 (requiring a2), the "
                "required action sets at states 1 and 2 are disjoint (tau=2); "
                "recovery requires at least 2 actions and a sensor partition "
                "that does not merge states 1 and 2 (2 sensor cells), and "
                "memoryless control suffices."
            ),
            "status": "proved",
            "hypotheses": ["declared plant transition table", "bounded disturbance-recovery horizon and recovery window"],
            "finite_scope": {
                "states": 3,
                "disturbances": 3,
                "actions": 2,
                "partitions_scanned": 5,
                "recovery_horizon": 2,
            },
            "exact_counts": {
                "tau": rvp["requisite_variety"]["tau_hitting_number"],
                "memoryless_policies_scanned": rvp["memoryless_all_partitions_scan"][
                    "policies_scanned"
                ],
                "valid_memoryless_policies": rvp["memoryless_all_partitions_scan"][
                    "valid_policies_total"
                ],
                "min_sensor_cells": rvp["minimality"]["min_sensor_cells"],
                "single_action_valid": [
                    r["valid_policies_total"]
                    for r in rvp["single_action_restrictions"]
                ],
            },
            "evidence": "results.json rv_plant_witness; tests",
        },
        {
            "id": "T11",
            "name": "persistence_only_separation",
            "statement": (
                "Nominal target invariance does not imply overgrowth resistance "
                "or damage restoration: the 2-state single-action persistence "
                "plant is nominally invariant (3/3 bounded checks) but fails "
                "excess-resource invariance (3/3 violations), damage restoration "
                "(7/7 violations) and has an empty nominal admissible action set "
                "from the damaged state."
            ),
            "status": "proved",
            "hypotheses": ["declared 2-state plant", "declared nominal/excess disturbances and bounded words"],
            "exact_counts": {
                "nominal_invariance_checks": persist["nominal_invariance"][
                    "checks"
                ],
                "nominal_violations": persist["nominal_invariance"]["violations"],
                "excess_checks": persist["excess_invariance"]["checks"],
                "excess_violations": persist["excess_invariance"]["violations"],
                "restore_checks": persist["restore_from_damage"]["checks"],
                "restore_violations": persist["restore_from_damage"]["violations"],
            },
            "evidence": "results.json persistence_only_separation; tests",
        },
        {
            "id": "T12",
            "name": "conservation_obstruction",
            "statement": (
                "If Q(delta(x,d,u))=Q(x) for every plant transition and Q(kappa(A)) "
                "is disjoint from Q(A), then no controller of any sensor or memory "
                "class restores A. Rule 184 conserves particle number on all 4096 "
                "ring-N=12 states; a single-cell flip changes popcount, so no "
                "Rule-184 evolution alone returns to the original popcount class."
            ),
            "status": "proved",
            "hypotheses": ["exact conserved integer quantity Q", "damage image Q disjoint from target Q", "Rule-184 instance on declared N=12 cap"],
            "exact_counts": {
                "abstract_conservation_checks": obs["conservation"][
                    "conservation"
                ]["checks"],
                "abstract_conservation_violations": obs["conservation"][
                    "conservation"
                ]["violations"],
                "abstract_reachable_from_damage": obs["conservation"][
                    "controlled_reachable_from_damage_image"
                ],
                "abstract_memoryless_valid": obs["conservation"][
                    "all_memoryless_policies_restore"
                ]["valid_policies_total"],
                "rule184_conservation_checks": obs["rule184_conservation"][
                    "conservation_checks"
                ],
                "rule184_conservation_violations": obs["rule184_conservation"][
                    "conservation_violations"
                ],
                "rule184_damage_trials": obs["rule184_conservation"][
                    "damage_trials_count"
                ],
                "rule184_damage_popcount_changes": obs["rule184_conservation"][
                    "damage_trials_popcount_change"
                ],
            },
            "evidence": "results.json obstructions.conservation and obstructions.rule184_conservation; tests",
        },
        {
            "id": "T13",
            "name": "monotonicity_obstruction",
            "statement": (
                "If a quantity Q is nondecreasing under excess disturbance d_x "
                "for every action and strictly increases below cap regardless of "
                "action, then target invariance under repeated d_x is impossible "
                "for every controller, regardless of sensor or memory."
            ),
            "status": "proved",
            "hypotheses": ["monotone/forced-growth Q under declared excess disturbance", "declared finite plant"],
            "exact_counts": {
                "monotone_checks": obs["monotonicity"][
                    "monotone_nondecreasing_under_excess"
                ]["checks"],
                "monotone_violations": obs["monotonicity"][
                    "monotone_nondecreasing_under_excess"
                ]["violations"],
                "forced_growth_checks": obs["monotonicity"]["forced_growth_below_cap"][
                    "checks"
                ],
                "forced_growth_violations": obs["monotonicity"][
                    "forced_growth_below_cap"
                ]["violations"],
                "memoryless_policies_scanned": obs["monotonicity"][
                    "target_invariance_under_excess_all_memoryless"
                ]["policies_scanned"],
                "memoryless_valid": obs["monotonicity"][
                    "target_invariance_under_excess_all_memoryless"
                ]["valid_policies_total"],
            },
            "evidence": "results.json obstructions.monotonicity; tests",
        },
        {
            "id": "T14",
            "name": "universal_ejection_no_invariant_accepting_set",
            "statement": (
                "If there exists x in A such that for every action u some "
                "disturbance d has delta(x,d,u) not in A, then no controller of "
                "any memory or sensor class keeps A invariant under arbitrary "
                "disturbances. Transitive action-immune disturbances (resets) are "
                "a stronger obstruction."
            ),
            "status": "proved",
            "hypotheses": ["declared plant transition table", "arbitrary disturbance choices allowed"],
            "exact_counts": {
                "universal_ejection_action_checks": obs["universal_ejection"][
                    "universal_ejection_witness"
                ]["action_checks"],
                "universal_ejection_memoryless_valid": obs["universal_ejection"][
                    "all_memoryless_policies_invariant"
                ]["valid_policies_total"],
                "transitive_reset_checks": obs["transitive_reset"][
                    "reset_map_verification"
                ]["checks"],
                "transitive_reset_violations": obs["transitive_reset"][
                    "reset_map_verification"
                ]["violations"],
                "transitive_reset_memoryless_valid": obs["transitive_reset"][
                    "all_memoryless_policies_invariant"
                ]["valid_policies_total"],
            },
            "evidence": "results.json obstructions.universal_ejection and obstructions.transitive_reset",
        },
        {
            "id": "T15",
            "name": "controlled_reachability_return_criterion",
            "statement": (
                "For fixed controller, damage restoration is reachability of "
                "target in the closed-loop graph; universally, if no path from "
                "kappa(A) to A exists even with arbitrary action choice at every "
                "step, then no controller of any sensor or memory class restores "
                "A."
            ),
            "status": "proved",
            "hypotheses": ["exact finite transition table", "controlled graph allows arbitrary action at each step (necessary-condition relaxation)"],
            "exact_counts": {
                "actuator_model_reachable": obs["actuator_authority"][
                    "controlled_reachable_from_damage_image"
                ],
                "conservation_model_reachable": obs["conservation"][
                    "controlled_reachable_from_damage_image"
                ],
            },
            "evidence": "results.json obstructions; tests",
        },
        {
            "id": "T16",
            "name": "minimal_structural_requirements_for_first_thermostat",
            "statement": (
                "Within the declared finite regulator model class, a microscopic "
                "endogenous thermostat requires: (i) a nonempty target/set-point "
                "class A subset X; (ii) a sensor partition that separates classes "
                "with disjoint admissible action sets (or controller memory to "
                "store the distinction), with at least 2 sensor/action-compatible "
                "classes in the minimal 3-state model; (iii) at least 2 actuator/"
                "uptake modes with authority on both target (refusal) and off-"
                "target (repair/uptake); (iv) a closed sensor->policy->actuator-"
                ">plant feedback loop (constant-action or action-independent "
                "dynamics fail); (v) controlled reachability from damaged states "
                "to A with declared resource supply; (vi) invariance of A under "
                "excess resources under the policy; (vii) no conserved or "
                "monotone obstruction. Memoryless control suffices in the minimal "
                "3-state model; memory >= 1 bit is necessary only when a declared "
                "coarse sensor merges action-incompatible states."
            ),
            "status": "proved",
            "hypotheses": ["bounded finite 3-state witness and scan caps", "deterministic Mealy controller class", "no biological-agency/absolute-life/physical-thermostat claim"],
            "exact_counts": {
                "thermostat_min_sensor": t3["minimal_parameters"]["min_sensor_values"],
                "thermostat_min_actions": t3["minimal_parameters"]["min_actions_used"],
                "thermostat_min_memory": t3["minimal_parameters"][
                    "min_controller_memory_states"
                ],
                "memory_model_min_memory_declared_sensor": mem["minimality"][
                    "declared_partition_min_memory_states"
                ],
                "plant_scan_2state_tables": pscan["counters"]["tables"],
                "plant_scan_sensor_needed_tables": pscan["counters"][
                    "sensor_needed_const_fails_identity_works"
                ],
                "plant_scan_memory_advantage_tables": pscan["counters"][
                    "memory_needed_identity_sensor"
                ],
            },
            "evidence": "results.json minimal_thermostat, memory_necessity, plant_scan_2state; notes.md",
        },
        {
            "id": "T17",
            "name": "rule54_round14_provenance_connection",
            "statement": (
                "Committed Round-14 Rule-54 general-cycle results (parsed as "
                "read-only data with SHA-256) supply the toy-model semantics: A4 "
                "damage at phase 0 gives A3 and safe M/P restores A4 in 118/118 "
                "trials; safe M/P added to A4 gives A5 in 29/29 trials (growth "
                "without refusal). The toy thermostat adds internal-state-"
                "conditioned refusal at target; this is not a claim that Rule 54 "
                "itself implements a thermostat."
            ),
            "status": "proved",
            "hypotheses": ["committed Round-14 lane output used as data; hashes recorded; no re-run of Round-14 CA here"],
            "exact_counts": provenance.get("checks", {}),
            "evidence": "results.json rule54_provenance; prior_provenance SHA-256 list",
        },
        {
            "id": "T18",
            "name": "bounded_finite_scope_and_limitations",
            "statement": (
                "All claims are exact finite certificates under declared caps "
                "and model classes (Boolean tables |D|<=4,|U|<=3; 2-state plants "
                "256 tables; explicit 3-state witnesses; Rule-184 ring N=12). "
                "Bounded scans do not establish asymptotic/unbounded claims, and "
                "all negative/obstruction results are preserved."
            ),
            "status": "proved",
            "hypotheses": ["declared caps; no extrapolation"],
            "evidence": "results.json caps; tests",
        },
    ]


def build_results() -> Dict[str, Any]:
    check_items: List[Dict[str, Any]] = []

    def add_check(name: str, passed: bool, detail: Any = None) -> None:
        item: Dict[str, Any] = {"name": name, "passed": bool(passed)}
        if detail is not None:
            item["detail"] = detail
        check_items.append(item)

    provenance = load_provenance()
    rv_scan = scans.requisite_variety_table_scan()
    pscan = models.plant_scan_2state()
    t3 = models.evaluate_minimal_thermostat()
    mem = models.evaluate_memory_necessity()
    exo = models.evaluate_exogenous_separation()
    persist = models.evaluate_persistence_only()
    rvp = models.evaluate_rv_plant()
    cons = models.evaluate_conservation_obstruction()
    mono = models.evaluate_monotonicity_obstruction()
    ej = models.evaluate_universal_ejection()
    reset = models.evaluate_transitive_reset()
    act = models.evaluate_actuator_authority()
    rule184 = core.rule184_conservation_certificate(n=12, background_word="01")

    rule54 = _derive_rule54_provenance(provenance["loaded"], check_items)

    # ----- Core checks from the exhaustive scans -----
    add_check("requisite_variety_scan_all_checks", rv_scan["all_checks_passed"])
    add_check(
        "requisite_variety_scan_5050_tables",
        rv_scan["totals"]["tables"] == 5050,
        rv_scan["totals"]["tables"],
    )
    add_check(
        "requisite_variety_scan_no_capped_policy_scan",
        rv_scan["totals"]["tables_policy_scan_capped"] == 0,
    )
    add_check(
        "requisite_variety_scan_helly_counterexamples_present",
        rv_scan["totals"]["tables_pairwise_compatible_but_joint_empty"] > 0,
        rv_scan["totals"]["tables_pairwise_compatible_but_joint_empty"],
    )
    add_check(
        "plant_scan_2state_256_tables",
        pscan["counters"]["tables"] == 256,
        pscan["counters"],
    )
    add_check(
        "plant_scan_2state_sensor_needed_positive",
        pscan["counters"]["sensor_needed_const_fails_identity_works"] > 0,
        pscan["counters"]["sensor_needed_const_fails_identity_works"],
    )
    add_check(
        "plant_scan_2state_memory_advantage_zero_negative_result",
        pscan["counters"]["memory_needed_identity_sensor"] == 0,
    )

    # ----- Minimal thermostat checks -----
    add_check(
        "thermostat_endogenous_regulated",
        t3["classification"] == "endogenous_regulated",
        t3["classification"],
    )
    add_check(
        "thermostat_minimal_sensor_2",
        t3["minimal_parameters"]["min_sensor_values"] == 2,
        t3["minimal_parameters"]["min_sensor_values"],
    )
    add_check(
        "thermostat_min_actions_2",
        t3["minimal_parameters"]["min_actions_used"] == 2,
        t3["minimal_parameters"]["min_actions_used"],
    )
    add_check(
        "thermostat_memoryless_sufficient",
        t3["minimal_parameters"]["memoryless_sufficient"] is True,
    )
    add_check(
        "thermostat_required_action_compat_min_cells_matches_scan",
        t3["required_action_compatibility"]["min_sensor_cells_for_compatibility"]
        == t3["minimal_parameters"]["min_sensor_values"] == 2,
    )
    add_check(
        "thermostat_single_action_ablations_fail",
        all(
            r["valid_policies_total"] == 0 for r in t3["ablations"]["single_action"]
        ),
    )
    add_check(
        "thermostat_action_independent_ablation_fails",
        t3["ablations"]["action_independent_delta"]["valid_policies_total"] == 0,
    )
    add_check(
        "thermostat_no_refusal_baseline_fails",
        t3["ablations"]["no_refusal_baseline"]["valid_policies_total"] == 0,
    )
    witness_spec = t3["canonical_witness"]["spec_record"]
    add_check(
        "thermostat_canonical_witness_all_specs_hold",
        all(
            v["holds"] for v in witness_spec.values() if isinstance(v, dict)
        ),
        {
            k: [v.get("checks"), v.get("violations")]
            for k, v in witness_spec.items()
            if isinstance(v, dict)
        },
    )

    # ----- Memory necessity -----
    add_check(
        "memory_declared_partition_memoryless_fails",
        mem["declared_partition_memoryless"]["n_valid"] == 0,
    )
    add_check(
        "memory_declared_partition_memory2_succeeds",
        mem["declared_partition_memory2"]["n_valid"] > 0,
    )
    add_check(
        "memory_min_states_2",
        mem["minimality"]["declared_partition_min_memory_states"] == 2,
    )
    add_check(
        "memory_constant_sensor_fails_up_to_3",
        all(
            rec["valid"] == 0
            for rec in mem["constant_sensor_exhaustive_up_to_3"].values()
        ),
    )

    # ----- Exogenous separation -----
    add_check(
        "exogenous_constant_sensor_endogenous_fails",
        all(
            rec["valid"] == 0
            for rec in exo["endogenous_constant_sensor_exhaustive"].values()
        ),
    )
    add_check(
        "exogenous_open_loop_clocked_fails",
        exo["open_loop_clocked_sequences"]["valid"] == 0,
        exo["open_loop_clocked_sequences"],
    )
    add_check(
        "exogenous_notification_policy_succeeds",
        exo["exogenous_notification_policy"]["valid"] is True,
    )
    add_check(
        "exogenous_endogenous_sensor_refinement_2_cells",
        exo["sensor_refinement"]["min_sensor_cells_memoryless"] == 2,
    )

    # ----- Persistence-only -----
    add_check(
        "persistence_nominal_invariant_holds",
        persist["nominal_invariance"]["holds"] is True,
    )
    add_check(
        "persistence_excess_resistance_fails",
        persist["excess_invariance"]["holds"] is False,
    )
    add_check(
        "persistence_damage_restoration_fails",
        persist["restore_from_damage"]["holds"] is False,
    )

    # ----- RV plant -----
    add_check(
        "rv_plant_tau_2_disjoint",
        rvp["requisite_variety"]["tau_hitting_number"] == 2
        and rvp["requisite_variety"]["disjoint_required_actions_at_states_1_2"]
        is True,
    )
    add_check(
        "rv_plant_min_sensor_2_actions_2_memoryless",
        rvp["minimality"]["min_sensor_cells"] == 2
        and rvp["minimality"]["min_actions_used"] == 2
        and rvp["minimality"]["memoryless_sufficient"] is True,
    )
    add_check(
        "rv_plant_single_action_restrictions_fail",
        all(r["valid_policies_total"] == 0 for r in rvp["single_action_restrictions"]),
    )

    # ----- Obstructions -----
    add_check("conservation_abstract_holds", cons["obstruction_holds"] is True)
    add_check(
        "conservation_abstract_conserved_no_violations",
        cons["conservation"]["conserved"] is True
        and cons["conservation"]["violations"] == 0,
    )
    add_check(
        "conservation_abstract_no_memoryless_restore",
        cons["all_memoryless_policies_restore"]["valid_policies_total"] == 0,
    )
    add_check(
        "rule184_conservation_4096_checks_zero_violations",
        rule184["conservation_checks"] == 4096
        and rule184["conservation_violations"] == 0,
    )
    add_check(
        "rule184_single_flips_change_popcount",
        rule184["damage_trials_count"] == 12
        and rule184["damage_trials_popcount_change"] == 12,
    )
    add_check("monotonicity_holds", mono["obstruction_holds"] is True)
    add_check(
        "monotonicity_no_memoryless_invariance",
        mono["target_invariance_under_excess_all_memoryless"][
            "valid_policies_total"
        ]
        == 0,
    )
    add_check(
        "universal_ejection_holds",
        ej["obstruction_holds"] is True
        and ej["universal_ejection_witness"]["witness_exists"] is True,
    )
    add_check(
        "universal_ejection_no_memoryless_invariant",
        ej["all_memoryless_policies_invariant"]["valid_policies_total"] == 0,
    )
    add_check(
        "transitive_reset_holds",
        reset["obstruction_holds"] is True
        and reset["reset_map_verification"]["violations"] == 0,
    )
    add_check(
        "actuator_authority_holds",
        act["obstruction_holds"] is True
        and act["target_reachable_from_damage_image"] is False,
    )

    # ----- Provenance availability -----
    add_check(
        "provenance_files_all_present",
        all(e["exists"] for e in provenance["entries"]),
        provenance["entries"],
    )
    add_check(
        "rule54_provenance_available",
        rule54.get("available") is True,
        rule54.get("source"),
    )

    sections: Dict[str, Any] = {
        "requisite_variety_scan": rv_scan,
        "plant_scan_2state": pscan,
        "minimal_thermostat": t3,
        "memory_necessity": mem,
        "exogenous_separation": exo,
        "persistence_only_separation": persist,
        "rv_plant_witness": rvp,
        "obstructions": {
            "conservation": cons,
            "monotonicity": mono,
            "universal_ejection": ej,
            "transitive_reset": reset,
            "actuator_authority": act,
            "rule184_conservation": rule184,
        },
    }

    classification_ledger = [
        {
            "model_id": "minimal_thermostat",
            "classification": t3["classification"],
            "nominal_invariant": t3["canonical_witness"]["spec_record"][
                "invariance_nominal"
            ]["holds"],
            "fluctuation_invariant": t3["canonical_witness"]["spec_record"][
                "invariance_all_D"
            ]["holds"],
            "overgrowth_resistant": t3["canonical_witness"]["spec_record"][
                "invariance_excess"
            ]["holds"],
            "damage_restorable": t3["canonical_witness"]["spec_record"][
                "restore_from_damage"
            ]["holds"],
            "endogenous": True,
            "min_params": t3["minimal_parameters"],
        },
        {
            "model_id": "minimal_thermostat_no_refusal",
            "classification": "overgrowth_uncontrolled",
            "overgrowth_resistant": False,
            "valid_memoryless_policies": t3["ablations"]["no_refusal_baseline"][
                "valid_policies_total"
            ],
        },
        {
            "model_id": "memory_necessity",
            "classification": mem["classification"],
            "declared_sensor": mem["declared_sensor_partition"],
            "memoryless_valid": mem["declared_partition_memoryless"]["n_valid"],
            "memory2_valid": mem["declared_partition_memory2"]["n_valid"],
            "min_memory_states": mem["minimality"][
                "declared_partition_min_memory_states"
            ],
        },
        {
            "model_id": "exogenous_separation",
            "classification": exo["classification"],
            "external_notification_valid": exo["exogenous_notification_policy"][
                "valid"
            ],
            "constant_sensor_endogenous_valid": {
                k: v["valid"]
                for k, v in exo["endogenous_constant_sensor_exhaustive"].items()
            },
            "two_cell_sensor_endogenous_valid_partitions": exo["sensor_refinement"][
                "two_cell_valid_partitions"
            ],
        },
        {
            "model_id": "persistence_only",
            "classification": "persistence_only",
            "nominal_invariant": persist["nominal_invariance"]["holds"],
            "excess_resistant": persist["excess_invariance"]["holds"],
            "damage_restorable": persist["restore_from_damage"]["holds"],
            "endogenous_homeostatic": persist["classification"][
                "endogenous_homeostatic"
            ],
        },
        {
            "model_id": "rv_plant_witness",
            "classification": rvp["classification"],
            "tau": rvp["requisite_variety"]["tau_hitting_number"],
            "min_sensor_cells": rvp["minimality"]["min_sensor_cells"],
            "min_actions": rvp["minimality"]["min_actions_used"],
            "memoryless_sufficient": rvp["minimality"]["memoryless_sufficient"],
        },
        {
            "model_id": "conservation_obstruction",
            "classification": cons["classification"],
            "obstruction_holds": cons["obstruction_holds"],
        },
        {
            "model_id": "monotonicity_obstruction",
            "classification": mono["classification"],
            "obstruction_holds": mono["obstruction_holds"],
        },
        {
            "model_id": "universal_ejection",
            "classification": ej["classification"],
            "obstruction_holds": ej["obstruction_holds"],
        },
        {
            "model_id": "transitive_reset",
            "classification": reset["classification"],
            "obstruction_holds": reset["obstruction_holds"],
        },
        {
            "model_id": "actuator_authority_failure",
            "classification": act["classification"],
            "obstruction_holds": act["obstruction_holds"],
        },
    ]

    # check items for classification completeness
    add_check(
        "classification_ledger_covers_all_models",
        len(classification_ledger) == 11,
        len(classification_ledger),
    )

    theorems = _build_theorems(sections, rule54)

    failed = [item for item in check_items if not item["passed"]]
    results: Dict[str, Any] = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "command": COMMAND,
        "evidence_type": (
            "exact Boolean/integer/finite-set arithmetic, finite-state "
            "enumeration and SHA-256 over deterministic ASCII JSON; no "
            "floating point, no randomness, no wall clock"
        ),
        "conventions": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "ring": "cell i is bit i, cell 0 leftmost, neighbours (i-1),(i+1) mod N",
            "background": "pure-shift word w of period p with F_R(w)=shift_s(w); shift_s(w)[i]=w[(i-s) mod p]; L=p/gcd(p,s); report raw and signed s",
            "controller_loop": "closed loop step ((x,c),d) -> (delta(x,d,lambda(c,sigma(x))), mu(c,sigma(x))); endogenous controller has no external clock/schedule/readout",
            "sensor_gauge": "sensor-label permutations are gauge; partitions are canonicalised; reflection not used",
            "damage": "declared one-step external perturbation kappa (do() intervention), distinct from disturbance channels",
            "rule54_background_from_round14": "general temporal 4-cycle B0=1000->B1=1101->B2=0010->B3=0111, spatial p=4, temporal L=4, pure-shift s=null (used as prior data only)",
        },
        "caps": CAPS,
        "definitions": build_definitions(),
        "prior_provenance": provenance["entries"],
        "rule54_provenance": rule54,
        **sections,
        "classification_ledger": classification_ledger,
        "theorems": theorems,
        "checks": {
            "total": len(check_items),
            "failed": len(failed),
            "items": check_items,
        },
        "summary": {
            "requisite_variety_tables_scanned": rv_scan["totals"]["tables"],
            "requisite_variety_regulator_tables": rv_scan["totals"][
                "tables_with_regulator"
            ],
            "requisite_variety_helly_tables": rv_scan["totals"][
                "tables_pairwise_compatible_but_joint_empty"
            ],
            "plant_scan_tables": pscan["counters"]["tables"],
            "plant_scan_sensor_needed": pscan["counters"][
                "sensor_needed_const_fails_identity_works"
            ],
            "plant_scan_memory_advantage": pscan["counters"][
                "memory_needed_identity_sensor"
            ],
            "thermostat_min_sensor_values": t3["minimal_parameters"][
                "min_sensor_values"
            ],
            "thermostat_min_actions": t3["minimal_parameters"]["min_actions_used"],
            "thermostat_min_memory_states": t3["minimal_parameters"][
                "min_controller_memory_states"
            ],
            "thermostat_valid_memoryless_policies": t3["memoryless_scan"][
                "valid_policies_total"
            ],
            "memory_necessity_min_memory_states": mem["minimality"][
                "declared_partition_min_memory_states"
            ],
            "memory_necessity_memory2_valid": mem["declared_partition_memory2"][
                "n_valid"
            ],
            "exogenous_open_loop_valid": exo["open_loop_clocked_sequences"]["valid"],
            "rule184_conservation_checks": rule184["conservation_checks"],
            "rule184_conservation_violations": rule184["conservation_violations"],
            "checks_total": len(check_items),
            "checks_failed": len(failed),
            "theorem_count": len(theorems),
        },
        "bounded_scope": (
            "All statements are exact finite certificates under the declared "
            "caps and declared model classes.  Bounded scans never prove "
            "asymptotic/unbounded claims.  No biological-agency, actual-life, "
            "physical-thermostat, physical-constant, completed-theory-of-"
            "regulation or absolute first-thermostat claim is made."
        ),
    }
    return results


def _sha256_file_text(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_outputs(results: Dict[str, Any]) -> Dict[str, Any]:
    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(results, indent=1, sort_keys=True) + "\n"
    RESULTS_PATH.write_text(text, encoding="utf-8")
    results_bytes = RESULTS_PATH.stat().st_size
    results_sha = _sha256_file_text(RESULTS_PATH)

    source_sha256: Dict[str, Any] = {}
    missing: List[str] = []
    for rel in OWNED_SOURCE_FILES:
        path = REPO_ROOT / rel
        if not path.exists():
            missing.append(rel)
            source_sha256[rel] = None
        else:
            source_sha256[rel] = _sha256_file_text(path)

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
        "claim_count": sum(
            1
            for line in (LANE_DIR / "claims.tsv").read_text(encoding="utf-8").strip().split("\n")[1:]
            if line.strip()
        )
        if (LANE_DIR / "claims.tsv").exists()
        else 0,
    }
    MANIFEST_PATH.write_text(
        json.dumps(manifest, indent=1, sort_keys=True) + "\n", encoding="utf-8"
    )
    return manifest


def main() -> None:
    results = build_results()
    write_outputs(results)
    print("lane:", LANE)
    print("checks:", results["checks"]["total"], "failed:", results["checks"]["failed"])
    print("theorems:", len(results["theorems"]))
    print("summary:", json.dumps(results["summary"], sort_keys=True))


if __name__ == "__main__":
    main()
