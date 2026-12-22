"""Deterministic driver for Round-15 lane ``regulatory-mechanisms`` (B1).

Usage from the repository root::

    python3 -m experiments.round15_regulatory_mechanisms.run_all

Writes ``data/results.json`` and ``manifest.json`` inside this lane directory.
Prior committed lane results are parsed as read-only data with SHA-256
provenance; no sibling-lane code is imported.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, List

from . import core
from . import experiments as ex

LANE = "round15_regulatory_mechanisms"
OWNER = "round15-regulatory-mechanisms"
ROUND = 15
COMMAND = "python3 -m experiments.round15_regulatory_mechanisms.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round15_regulatory_mechanisms.py"

BASE = Path(__file__).resolve().parent
REPO = BASE.parent.parent

PRIOR_FILES = [
    "experiments/round15_rule54_thermostat/data/results.json",
    "experiments/round15_competitive_thermostat/data/results.json",
    "experiments/round15_panel_homeostasis/data/results.json",
    "experiments/round15_homeo_formalism/data/results.json",
    "experiments/round15_minimal_conditions/data/results.json",
    "experiments/round15_bench/data/results.json",
    "experiments/round14_competitive_hunt/data/results.json",
]

OWNED_FILES = [
    "experiments/round15_regulatory_mechanisms/__init__.py",
    "experiments/round15_regulatory_mechanisms/core.py",
    "experiments/round15_regulatory_mechanisms/experiments.py",
    "experiments/round15_regulatory_mechanisms/run_all.py",
    "experiments/round15_regulatory_mechanisms/notes.md",
    "experiments/round15_regulatory_mechanisms/claims.tsv",
    "tests/test_round15_regulatory_mechanisms.py",
]


def _sha256_file(path: Path):
    data = path.read_bytes()
    return hashlib.sha256(data).hexdigest(), len(data)


def prior_provenance() -> Dict[str, object]:
    files = []
    for rel in PRIOR_FILES:
        sha, size = _sha256_file(REPO / rel)
        files.append({"path": rel, "sha256": sha, "bytes": size})
    r54 = json.loads(
        (REPO / "experiments/round15_rule54_thermostat/data/results.json").read_text()
    )
    comp = json.loads(
        (REPO / "experiments/round15_competitive_thermostat/data/results.json").read_text()
    )
    panel = json.loads(
        (REPO / "experiments/round15_panel_homeostasis/data/results.json").read_text()
    )
    homeo = json.loads(
        (REPO / "experiments/round15_homeo_formalism/data/results.json").read_text()
    )
    minimal = json.loads(
        (REPO / "experiments/round15_minimal_conditions/data/results.json").read_text()
    )
    bench = json.loads(
        (REPO / "experiments/round15_bench/data/results.json").read_text()
    )
    extracted = {
        "rule54_thermostat": {
            "A4_witness": r54["baseline_reproduction"]["A4_witness"],
            "catalog_records": r54["baseline_reproduction"]["catalog_records"],
            "component_deletion_totals": r54["autonomous_restoration"][
                "component_deletion_totals"
            ],
            "component_deletion_table_orders_5_7": [
                row
                for row in r54["autonomous_restoration"]["component_deletion_table"]
                if row["order"] in (5, 6, 7)
            ],
            "component_deletion_witnesses_head": r54["autonomous_restoration"][
                "component_deletion_witnesses"
            ][:4],
        },
        "competitive_thermostat": {
            "construct_rule_table": comp["construct"]["primitive_checks"]["rule_table"],
            "construct_property1_head": comp["construct"][
                "property_1_state_conditioned_uptake"
            ]["state_action_table"][:2],
            "construct_property4_hashes": {
                "alternating": comp["construct"]["property_4_fluctuation_persistence"][
                    "alternating_supply_schedule"
                ]["trajectory_sha256"],
                "combined": comp["construct"]["property_4_fluctuation_persistence"][
                    "combined_supply_and_damage_schedule"
                ]["trajectory_sha256"],
                "periodic_repair": comp["construct"]["property_4_fluctuation_persistence"][
                    "periodic_damage_repair"
                ]["trajectory_sha256"],
            },
            "construct_ablation_passed": {
                row["variant"]: row["passed"]
                for row in comp["construct"]["minimality_diagnostics"]["ablations"]
            },
            "rule54_unconditioned_uptake_totals": comp["rule54"][
                "unconditioned_uptake_phase_scan"
            ]["totals"],
        },
        "panel_homeostasis": {
            "rule232_uniform_witness_background_0": panel["rule232_uniform_witness"][
                "0"
            ]["criteria"],
            "rule232_uniform_witness_background_1": panel["rule232_uniform_witness"][
                "1"
            ]["criteria"],
        },
        "homeo_formalism": {
            "summary": homeo["summary"],
        },
        "minimal_conditions": {
            "summary": minimal["summary"],
        },
        "bench": {
            "component_repair_phase_totals": bench["r54_family"]["component_repair"][
                "phase_totals"
            ],
            "component_repair_total_safe_trials": bench["r54_family"]["component_repair"][
                "total_safe_trials"
            ],
            "component_repair_total_success": bench["r54_family"]["component_repair"][
                "total_success"
            ],
            "ca_scripted_alias_script_flips_per_step": bench["r54_family"][
                "ca_scripted_alias"
            ]["script_flips_per_step"],
            "ca_scripted_alias_rows_sha256": core.rows_sha256(
                [
                    core.word_to_int(row)
                    for row in bench["r54_family"]["ca_scripted_alias"]["rows"]
                ],
                bench["r54_family"]["ca_scripted_alias"]["ring_n"],
            ),
            "overgrowth_resistant": bench["r54_family"]["overgrowth"][
                "overgrowth_resistant"
            ],
        },
    }
    return {"files": files, "extracted_read_only": extracted}


def _add(checks: List[Dict[str, object]], name: str, ok: bool, detail: str = "") -> None:
    checks.append({"name": name, "passed": bool(ok), "detail": detail})


def reproduction_checks(
    prior: Dict[str, object],
    catalog: Dict[str, object],
    rule54_mech: Dict[str, object],
    construct_mech: Dict[str, object],
    panel_mech: Dict[str, object],
    aliases: Dict[str, object],
) -> Dict[str, object]:
    checks: List[Dict[str, object]] = []
    ext = prior["extracted_read_only"]

    # --- Rule-54 catalog / A4 witness ---
    records = {r["order"]: r for r in catalog["records"]}
    a4 = records[4]
    prior_a4 = ext["rule54_thermostat"]["A4_witness"]
    a4_ok = (
        a4["cycle_rows_sha256"] == prior_a4["cycle_rows_sha256"]
        and a4["cycle_key_sha256"] == prior_a4["cycle_key_sha256"]
        and a4["component_counts"] == prior_a4["component_counts"]
        and a4["defect_counts"] == prior_a4["defect_counts"]
    )
    _add(
        checks,
        "prior_A4_catalog_witness",
        a4_ok,
        "rows=%s key=%s"
        % (a4["cycle_rows_sha256"][:12], a4["cycle_key_sha256"][:12]),
    )

    prior_cat = {r["order"]: r for r in ext["rule54_thermostat"]["catalog_records"]}
    keys_ok = 0
    even_rows_ok = 0
    count_ok = 0
    mismatches = []
    for order in range(2, 13):
        mine = records[order]
        theirs = prior_cat[order]
        if mine["cycle_key_sha256"] == theirs["cycle_key_sha256"]:
            keys_ok += 1
        else:
            mismatches.append(["key", order])
        if order % 2 == 0 and mine["cycle_rows_sha256"] == theirs["cycle_rows_sha256"]:
            even_rows_ok += 1
        if mine["component_counts"] == theirs["component_counts"] and sorted(
            mine["defect_counts"]
        ) == sorted(theirs["defect_counts"]):
            count_ok += 1
        else:
            mismatches.append(["counts", order])
    _add(
        checks,
        "prior_catalog_keys_and_counts",
        keys_ok == 11 and even_rows_ok == 6 and count_ok == 11,
        "keys %d/11, even rows %d/6, counts %d/11" % (keys_ok, even_rows_ok, count_ok),
    )

    # --- A5 interior restoration witness ---
    repair_rows = rule54_mech["control_table"]["component_deletion_autonomous"]["rows"]
    a5_witness = next(
        (
            r
            for r in repair_rows
            if r["order"] == 5 and r["phase"] == 0 and r["component_index"] == 2
        ),
        None,
    )
    prior_w = ext["rule54_thermostat"]["component_deletion_witnesses_head"][0]
    _add(
        checks,
        "prior_A5_interior_restoration_witness",
        a5_witness is not None
        and a5_witness["damaged_row_sha256"] == prior_w["damaged_row_sha256"]
        and a5_witness["hit_steps"] == prior_w["hit_steps"]
        and a5_witness["framed_aligned"] is True,
        "row=%s hit=%s" % (prior_w["damaged_row_sha256"][:12], a5_witness["hit_steps"]),
    )

    # --- component deletion orders 5..7 counts ---
    prior_counts = {
        (row["order"], row["phase"]): row["framed_aligned_restored_count"]
        for row in ext["rule54_thermostat"]["component_deletion_table_orders_5_7"]
    }
    mine_counts: Dict[tuple, int] = {}
    for row in repair_rows:
        if row["order"] in (5, 6, 7) and row["autonomously_restored"]:
            mine_counts[(row["order"], row["phase"])] = (
                mine_counts.get((row["order"], row["phase"]), 0) + 1
            )
    compare_ok = all(
        mine_counts.get(k, 0) == v for k, v in prior_counts.items()
    ) and sum(mine_counts.values()) == 18
    _add(
        checks,
        "prior_component_deletion_orders_5_7",
        compare_ok,
        "18 restored across orders 5..7 match per-phase counts",
    )

    # --- A4 component + safe resource repair per-phase totals ---
    prior_phase = ext["bench"]["component_repair_phase_totals"]
    mine_phase = rule54_mech["control_table"]["a4_component_resource_repair"]["per_phase"]
    phase_ok = all(
        mine_phase[k]["trials"] == prior_phase[k]["n_safe_trials"]
        and mine_phase[k]["framed_restored"] == prior_phase[k]["success_to_target"]
        for k in ("0", "1", "2", "3")
    )
    _add(
        checks,
        "prior_A4_repair_phase_totals",
        phase_ok
        and rule54_mech["control_table"]["a4_component_resource_repair"]["total_trials"]
        == ext["bench"]["component_repair_total_safe_trials"]
        and rule54_mech["control_table"]["a4_component_resource_repair"][
            "total_framed_restored"
        ]
        == ext["bench"]["component_repair_total_success"],
        "352/466; phases 0/2 118/118, phases 1/3 58/115",
    )

    # --- Rule-54 safe uptake qualitative match with competitive totals ---
    prior_uptake = ext["competitive_thermostat"]["rule54_unconditioned_uptake_totals"]
    safe = rule54_mech["control_table"]["safe_uptake"]
    _add(
        checks,
        "prior_rule54_unconditional_uptake",
        prior_uptake["refusal_same_order"] == 0
        and safe["same_order_refusal"] == 0
        and safe["grew_to_next_order"] == safe["trials"],
        "prior 1122/1122 refusal 0; ours %d/%d refusal 0"
        % (safe["grew_to_next_order"], safe["trials"]),
    )

    # --- Construct local rule table + trajectories + ablations ---
    prior_rule = ext["competitive_thermostat"]["construct_rule_table"]
    mine_rule = construct_mech["control_table"]["local"]["raw_local_table"]
    _add(
        checks,
        "prior_construct_rule_table",
        mine_rule["rule_table_sha256"] == prior_rule["rule_table_sha256"]
        and mine_rule["output_counts"] == prior_rule["output_counts"],
        mine_rule["rule_table_sha256"],
    )
    sched = construct_mech["schedules"]
    prior_hashes = ext["competitive_thermostat"]["construct_property4_hashes"]
    hashes_ok = (
        sched["alternating_supply_T200"]["trajectory_sha256"]
        == prior_hashes["alternating"]
        and sched["combined_supply_damage_T240"]["trajectory_sha256"]
        == prior_hashes["combined"]
        and sched["periodic_damage_repair"]["trajectory_sha256"]
        == prior_hashes["periodic_repair"]
    )
    _add(
        checks,
        "prior_construct_schedule_trajectory_hashes",
        hashes_ok,
        "alternating/combined/periodic hashes match committed values",
    )
    # key state-action witness hashes
    prior_head = ext["competitive_thermostat"]["construct_property1_head"]
    intact_prior = next(
        r
        for r in prior_head
        if r["internal_state"] == "intact_setpoint"
        and r["external_action"] == "inject_P_at_fixed_site"
    )
    intact_mine = next(
        r
        for r in construct_mech["control_table"]["state_action_table"]
        if r["internal_state"] == "intact_setpoint"
        and r["external_action"] == "inject_P_at_fixed_site"
    )
    _add(
        checks,
        "prior_construct_witness_trajectory_hash",
        intact_mine["trajectory_sha256"] == intact_prior["trajectory_sha256"]
        and intact_mine["outcome"] == intact_prior["outcome"],
        intact_mine["trajectory_sha256"][:16],
    )
    prior_abl = ext["competitive_thermostat"]["construct_ablation_passed"]
    mine_abl = {r["variant"]: r["passed"] for r in construct_mech["ablations"]}
    _add(
        checks,
        "prior_construct_ablation_passed",
        prior_abl == mine_abl,
        str(mine_abl),
    )

    # --- Panel rule 232 criteria match ---
    prior_crit0 = ext["panel_homeostasis"]["rule232_uniform_witness_background_0"]
    panel232 = panel_mech["rule232"]
    blocks0 = {
        r["initial_block_length"]: r["final_block_length"]
        for r in panel232["blocks_background_0"]
    }
    heal0 = panel232["single_cell_healing_background_0"]
    _add(
        checks,
        "prior_panel_rule232_criteria",
        prior_crit0["autonomous_restoration"] is True
        and prior_crit0["overgrowth_resistance"] is False
        and prior_crit0["state_conditioned_uptake"] is False
        and blocks0[1] == 0
        and all(blocks0[L] == L for L in (2, 3, 4, 8))
        and not heal0["failures"],
        "single-cell repair 16/16; blocks >=2 fixed; excess not resisted",
    )

    # --- Bench scripted alias prefix match ---
    prior_flips = ext["bench"]["ca_scripted_alias_script_flips_per_step"]
    mine_events = aliases["rule54"]["a4_cycle_rule0_replay_alias"]["writes_by_step_sample"]
    mine_flips = [e["cell_writes"] for e in mine_events]
    _add(
        checks,
        "prior_bench_scripted_alias_flips_prefix",
        mine_flips == prior_flips[: len(mine_flips)]
        and aliases["rule54"]["a4_cycle_rule0_replay_alias"][
            "replayed_rows_identical"
        ],
        "prefix %s matches prior %s" % (mine_flips, prior_flips[: len(mine_flips)]),
    )

    # --- Minimal conditions cross-reference ---
    min_sum = ext["minimal_conditions"]["summary"]
    _add(
        checks,
        "prior_minimal_conditions_reference",
        min_sum["thermostat_min_actions"] == 2
        and min_sum["thermostat_min_sensor_values"] == 2
        and min_sum["thermostat_min_memory_states"] == 1,
        "A4 reference: min actions 2, min sensor values 2, min memory 1",
    )

    return {"checks": checks}


def compute() -> Dict[str, object]:
    prior = prior_provenance()
    catalog = core.build_catalog()
    rule54_local = ex.rule54_local_derivation(catalog)
    rule54_mech = ex.rule54_mechanism(catalog)
    construct_mech = ex.construct_mechanism()
    panel_mech = ex.panel_mechanism()
    ci = ex.causal_intervention_certificates(catalog, rule54_mech, construct_mech)
    aliases = ex.external_controller_aliases(catalog, construct_mech)
    prediction = ex.event_driven_prediction(catalog, construct_mech)
    costs = ex.cost_coordinates(
        rule54_mech, construct_mech, panel_mech, prediction, aliases
    )
    ledger = ex.classification_ledger(
        rule54_mech, construct_mech, panel_mech, aliases
    )
    obstr = ex.obstructions(rule54_mech, construct_mech, panel_mech)
    repro = reproduction_checks(
        prior, catalog, rule54_mech, construct_mech, panel_mech, aliases
    )

    # Assemble the check ledger
    all_checks: List[Dict[str, object]] = []
    all_checks.extend(rule54_local["checks"])
    all_checks.extend(rule54_mech["checks"])
    all_checks.extend(construct_mech["checks"])
    all_checks.extend(panel_mech["checks"])
    all_checks.extend(ci["checks"])
    all_checks.extend(prediction["checks"])
    all_checks.extend(repro["checks"])

    # Explicit alias identity checks
    r54_alias = aliases["rule54"]
    _add(
        all_checks,
        "alias_r54_a4_replay_identical",
        r54_alias["a4_cycle_rule0_replay_alias"]["replayed_rows_identical"]
        and r54_alias["a4_cycle_rule0_replay_alias"]["external_cell_writes"] > 0,
        "%d external cell writes"
        % r54_alias["a4_cycle_rule0_replay_alias"]["external_cell_writes"],
    )
    _add(
        all_checks,
        "alias_r54_repair_replay_identical",
        r54_alias["a5_interior_repair_identity_replay_alias"][
            "replayed_rows_identical"
        ]
        and r54_alias["a5_interior_repair_identity_replay_alias"][
            "external_cell_writes"
        ]
        > 0,
        "%d external cell writes"
        % r54_alias["a5_interior_repair_identity_replay_alias"][
            "external_cell_writes"
        ],
    )
    _add(
        all_checks,
        "alias_r54_final_class_separation",
        r54_alias["external_direct_component_write_A5"]["final_class_alias"]
        and not r54_alias["external_direct_component_write_A5"][
            "trajectory_identical"
        ],
        "same final class, different intermediate trajectory",
    )
    con_alias = aliases["construct"]["clocked_replay_aliases"]
    witness_alias_ok = all(
        con_alias[name]["replayed_rows_identical"]
        and con_alias[name]["external_cell_writes"] == 1
        for name in (
            "intact_P_refusal",
            "boundary_P_repair",
            "interior_hole_fill",
            "overgrown_shedding",
            "isolated_fragment_death",
        )
    )
    _add(
        all_checks,
        "alias_construct_witnesses_one_write",
        witness_alias_ok,
        "5/5 witness trajectories identical with 1 clocked external cell write",
    )
    _add(
        all_checks,
        "alias_construct_alternating_replay_identical",
        con_alias["alternating_schedule_T200"]["replayed_rows_identical"]
        and con_alias["alternating_schedule_T200"]["external_cell_writes"] > 0,
        "%d events, %d cell writes"
        % (
            con_alias["alternating_schedule_T200"]["external_write_events"],
            con_alias["alternating_schedule_T200"]["external_cell_writes"],
        ),
    )

    failed = [c for c in all_checks if not c["passed"]]

    # Bounded counts summary
    safe = rule54_mech["control_table"]["safe_uptake"]
    all_anchor = rule54_mech["control_table"]["all_anchor_uptake"]
    repair = rule54_mech["control_table"]["component_deletion_autonomous"]
    a4_rep = rule54_mech["control_table"]["a4_component_resource_repair"]
    alt = construct_mech["schedules"]["alternating_supply_T200"]
    comb = construct_mech["schedules"]["combined_supply_damage_T240"]
    pred_alt = prediction["construct_alternating_event_prediction"]
    bounded_counts = {
        "rule54": {
            "ring_n": core.PRIMARY_N,
            "catalog_orders": len(catalog["records"]),
            "safe_uptake_trials": safe["trials"],
            "safe_uptake_grew": safe["grew_to_next_order"],
            "all_anchor_trials": all_anchor["trials"],
            "phase_dependent_anchors_A4": all_anchor["phase_dependent_anchor_count"],
            "component_deletion_trials": repair["deletions"],
            "component_deletion_autonomous_restored": repair["autonomously_restored"],
            "a4_component_resource_repair_trials": a4_rep["total_trials"],
            "a4_component_resource_repair_success": a4_rep["total_framed_restored"],
            "growth_chain_rounds": len(rule54_mech["control_table"]["growth_chain"]["rounds"]),
            "resource_motion_local_checks": rule54_local["resource_defect_motion"]["checks"],
            "closed_form_resource_prediction_checks": prediction[
                "rule54_resource_closed_form"
            ]["checks"],
        },
        "construct": {
            "rule_table_entries": construct_mech["control_table"]["local"][
                "raw_local_table"
            ]["neighborhood_entries"],
            "reduced_categories": construct_mech["control_table"]["local"][
                "reduced_category_table"
            ]["category_alphabet_size"],
            "state_action_entries": len(
                construct_mech["control_table"]["state_action_table"]
            ),
            "ablation_variants": len(construct_mech["ablations"]),
            "witness_event_predictions": len(
                prediction["construct_witness_event_prediction"]
            ),
            "ballistic_prediction_checks": prediction[
                "construct_ballistic_closed_form"
            ]["checks"],
            "alternating_T200_injections": alt["injections"],
            "combined_T240_events": comb["events"],
            "periodic_repair_rounds": construct_mech["schedules"][
                "periodic_damage_repair"
            ]["rounds"],
            "event_prediction_T_direct": pred_alt["T_direct"],
            "event_prediction_T_long": pred_alt["T_long"],
            "event_prediction_long_sparse_windows": pred_alt["event_sparse_long"][
                "sparse_window_evaluations"
            ],
            "event_prediction_long_direct_cells": pred_alt["event_sparse_long"][
                "direct_cell_evaluations"
            ],
        },
        "panel": {
            "rule232_block_lengths": len(
                core.CAPS["panel"]["rule232_block_lengths"]
            ),
            "rule232_healing_checks": panel_mech["rule232"][
                "single_cell_healing_background_0"
            ]["checks"]
            + panel_mech["rule232"]["single_cell_healing_background_1"]["checks"],
            "rule184_conservation_checks": panel_mech["rule184"][
                "ring_popcount_conservation"
            ]["checks"],
            "rigid_ring_checks": sum(
                v["stepper_exhaustive"]["checks"]
                for v in panel_mech["rigid_rules"].values()
            ),
        },
        "checks": len(all_checks),
        "failed_checks": len(failed),
    }

    results = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "evidence_type": (
            "exact integer/Boolean/finite-set arithmetic and SHA-256 over "
            "deterministic ASCII; no floating point, no RNG, no sibling-lane imports"
        ),
        "conventions": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "ring": "cell i is bit i, cell 0 leftmost; neighbours i-1, i+1 mod N",
            "rule54_background": "B0=1000 -> B1=1101 -> B2=0010 -> B3=0111 (p=4, L=4, not pure-shift; s=null)",
            "defect": "D_t = X_t XOR B_t; components are maximal cyclic contiguous defect runs",
            "resource_species": "M velocity -1, P velocity +1; anchor m in Z_{N/4}; safe margin 8",
            "construct": "declared non-ECA 4-state {.,S,M,P} radius-3 construct; trivial p=1 background; set-point = one S-run of length 3 and zero resources",
            "gauge": "Translation and temporal origin/cycle phase are declared gauges; reflection is not quotiented for Rule-54 M/P",
            "exactness": "exact Boolean/integer/finite-set arithmetic and SHA-256 over deterministic ASCII; bounded scans never prove asymptotic claims",
            "regulation_separation": "internal do() vs external resource injection vs readout/window change vs background/phase change vs external forcing/actuator, kept distinct",
        },
        "caps": core.CAPS,
        "cost_encoding": core.COST_ENCODING,
        "prior_provenance": prior,
        "local_rule_derivations": {"rule54": rule54_local},
        "witness_mechanisms": {
            "r54_An_general_cycle_family": rule54_mech,
            "construct4_r3_thermostat": construct_mech,
            "panel_witnesses": panel_mech,
        },
        "causal_intervention_certificates": ci,
        "external_controller_aliases": aliases,
        "event_driven_prediction": prediction,
        "cost_coordinates": costs,
        "classification_ledger": ledger,
        "obstructions": obstr,
        "reproduction_comparisons": repro["checks"],
        "bounded_counts": bounded_counts,
        "checks": all_checks,
        "checks_summary": {
            "total": len(all_checks),
            "failed": len(failed),
            "failures": [c for c in failed],
        },
        "limitations": [
            "All statements are finite, bounded certificates under the declared caps; bounded scans never prove unbounded/asymptotic claims.",
            "The Rule-54 A_n family is partial: unconditional safe uptake, interior-only phase-dependent autonomous repair, and no overgrowth resistance (no set-point).",
            "The full endogenous thermostat witness is a declared non-ECA 4-state radius-3 construct, not an Elementary Cellular Automaton and not Rule 54.",
            "The construct's set-point length 3, radius 3 and transition clauses are declared design choices; radius-2 sensors cannot distinguish intact from boundary-damaged length-2 blocks in this family.",
            "Rule 232 (partial repair) and Rules 184/170/204 (conservation/rigidity obstructions) are panel witnesses only; their evaluations are bounded to declared rings and uniforms backgrounds.",
            "External resource supply/damage schedules are environment interventions; endogenous claims concern the internal response only.",
            "Readout/target class, window, background/phase and cost encodings are declared representation choices; explicit gauge witnesses show readout sensitivity.",
            "No biological-agency, actual-life, physical-thermostat/hardware, physical-constant, completed-theory or absolute first-thermostat claim is made.",
        ],
        "next_step": (
            "Stage-B lanes can reuse the extracted control tables, intervention certificates "
            "and event-driven predictors for sustained-homeostasis long-horizon certificates; "
            "open question: whether an ECA (not a declared multi-state construct) can realize "
            "the refusal/repair local-window separation with a bounded radius."
        ),
    }
    return results


def write_manifest(results_path: Path, results_bytes: bytes) -> None:
    source_sha256 = {}
    missing = []
    for rel in OWNED_FILES:
        p = REPO / rel
        if not p.exists():
            missing.append(rel)
            continue
        source_sha256[rel] = _sha256_file(p)[0]
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "results_file": "data/results.json",
        "results_sha256": hashlib.sha256(results_bytes).hexdigest(),
        "results_bytes": len(results_bytes),
        "parameters": {
            "caps": core.CAPS,
            "cost_encoding": core.COST_ENCODING,
            "prior_provenance_files": PRIOR_FILES,
        },
        "source_sha256": source_sha256,
        "missing_source_files": missing,
    }
    (BASE / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=1) + "\n"
    )


def main() -> None:
    data1 = compute()
    data2 = compute()
    canon1 = core.canonical_json(data1)
    canon2 = core.canonical_json(data2)
    payload_hash = core.sha256_ascii(canon1)
    data1["determinism"] = {
        "rerun_equal": canon1 == canon2,
        "payload_sha256_excluding_determinism": payload_hash,
    }
    results_bytes = (
        json.dumps(data1, sort_keys=True, indent=1, ensure_ascii=True) + "\n"
    ).encode("ascii")
    results_path = BASE / "data" / "results.json"
    results_path.write_bytes(results_bytes)
    write_manifest(results_path, results_bytes)
    print(
        "lane=%s results_bytes=%d results_sha256=%s checks=%d failed=%d rerun_equal=%s"
        % (
            LANE,
            len(results_bytes),
            hashlib.sha256(results_bytes).hexdigest(),
            data1["checks_summary"]["total"],
            data1["checks_summary"]["failed"],
            data1["determinism"]["rerun_equal"],
        )
    )


if __name__ == "__main__":
    main()
