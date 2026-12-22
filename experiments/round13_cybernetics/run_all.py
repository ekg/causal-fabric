"""Deterministic driver for Round-13 lane B2 (cybernetics-chemistry).

Writes ``data/results.json`` and ``manifest.json`` in this lane directory.
All arithmetic is exact integer / Boolean / finite-state enumeration plus
SHA-256.  Committed Stage-A JSON files are parsed as data with recorded hashes.

Usage from the repository root::

    python3 -m experiments.round13_cybernetics.run_all
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List

from . import ca, chemistry, cybernetics, stage_a, transducers

LANE = "round13_cybernetics"
OWNER = "round13-cybernetics"
ROUND = 13
COMMAND = "python3 -m experiments.round13_cybernetics.run_all"
LANE_DIR = Path(__file__).resolve().parent
ROOT = LANE_DIR.parents[1]

SOURCE_FILES = [
    "experiments/round13_cybernetics/__init__.py",
    "experiments/round13_cybernetics/ca.py",
    "experiments/round13_cybernetics/transducers.py",
    "experiments/round13_cybernetics/chemistry.py",
    "experiments/round13_cybernetics/cybernetics.py",
    "experiments/round13_cybernetics/stage_a.py",
    "experiments/round13_cybernetics/run_all.py",
    "experiments/round13_cybernetics/notes.md",
    "experiments/round13_cybernetics/claims.tsv",
    "tests/test_round13_cybernetics.py",
]

CAPS: Dict[str, Any] = {
    "rule110_background_word": "00010011011111",
    "rule110_background_s": 10,
    "glider_t0": 0,
    "glider_q": 3,
    "glider_d": 2,
    "glider_defect_support": [152, 154, 155],
    "glider_direct_window": 600,
    "glider_direct_horizon": 90,
    "glider_perturbation_cells": list(range(150, 158)),
    "glider_perturbation_horizon": 60,
    "glider_mode_width_cap": 7,
    "rule184_car_position": 20,
    "rule184_car_q": 1,
    "rule184_car_d": 1,
    "rule184_car_window": 160,
    "rule184_car_horizon": 60,
    "rule184_car_perturbation_cells": list(range(17, 24)),
    "rule184_car_mode_width_cap": 6,
    "rule30_seed_position": 60,
    "rule30_window": 160,
    "rule30_horizon": 30,
    "rule30_rigidity_max_q": 6,
    "rule30_rigidity_max_d": 6,
    "rule184_alternating_ring": 80,
    "rule184_alternating_interval": [30, 40],
    "rule184_alternating_horizon": 45,
    "block_regulation_k_enter": 1,
    "block_policy_cap": 100000,
    "canonical_transducer_horizon_cap": 3,
    "rule90_scan_window_width": 9,
    "rule90_scan_padding": 4,
    "rule90_lucas_horizon": 32,
    "rule90_lucas_window": 90,
    "rule184_conservation_max_n": 8,
    "rule184_open_line_max_n": 6,
    "modular_charge_moduli": [2, 4, 7, 14],
    "mass_multiset_max_size": 4,
    "resource_bfs_depth": 4,
    "self_modification_input_length": 5,
    "closure_demo_max_rounds": 6,
    "finite_closure_exhaustive_n": 2,
    "chain_tightness_n": [4, 8],
    "panel_entries": 12,
}

CONVENTIONS = {
    "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
    "ring": "cell i is bit i; neighbours (i-1) mod N and (i+1) mod N; synchronous radius-one update",
    "line": "cells 0..width-1, declared constant boundary padding, synchronous radius-one update",
    "shift": "shift_s(w)[i] = w[(i-s) mod p] (pattern moves right for s>0)",
    "background": "pure-shift periodic word w of minimal period p with F_R(w)=shift_s(w); temporal period L=p/gcd(p,s); phase formula F_R^t(w)[i]=w[(i-s t) mod p]",
    "arithmetic": "exact integer/Boolean/finite-set/Fraction-free enumeration and SHA-256; no floating point and no random sampling",
    "stage_a_ingest": "committed Stage-A and Round-11 JSON parsed as data only; no cross-lane code imports; SHA-256 and byte sizes recorded",
    "transducer": "finite Mealy machine (Q, input bits u, delta, output lam); output trace on z_1..z_m from q is [lam(q,z_1), lam(delta(q,z_1),z_2), ...]",
    "sensor_channel": "input port p is a sensor iff exists q in S, u,u' differing only at p and finite common continuation w with different output traces; differ_step is the 0-indexed output position of the first difference",
    "actuator_channel": "output port p is state_controlled iff its bit depends on the state; feedthrough iff input-dependent but not state-dependent; constant otherwise",
    "regulation": "deterministic policy pi: observed readout -> actuator input; valid iff accepting mode A is forward invariant and every declared state enters A within k_enter closed-loop steps",
    "self_modification": "a change of the internal program index in a declared finite program-indexed machine with no external program port",
    "self_reproduction": "a declared object X is duplicated if a configuration contains two separated copies of X (CA) or a rule/chain strictly increases the multiplicity of X (reaction model)",
    "label_scope": "every bounded finite scan is reported with its caps and is never an asymptotic claim",
}


def _sha256_file(rel: str) -> str:
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def _self_constructing_witness_charges(primary: Dict, modulus: int = 14) -> Dict[str, object]:
    species = {s["species_id"]: s for s in primary["species"]}
    entries = []
    failures = 0
    checks = 0
    for exp in primary["experiments"]:
        sc = exp.get("self_constructing")
        if not sc:
            continue
        inc_counts = sc["incoming_counts"]
        out_counts = sc["outgoing_counts"]
        inc_sum = sum(species[s]["charge"] * c for s, c in inc_counts.items())
        out_sum = sum(species[s]["charge"] * c for s, c in out_counts.items())
        checks += 1
        ok = (inc_sum - out_sum) % modulus == 0
        if not ok:
            failures += 1
        multiplied = sc["species_ids"]
        entries.append(
            {
                "experiment_id": exp["experiment_id"],
                "incoming_counts": inc_counts,
                "outgoing_counts": out_counts,
                "species_multiplied": multiplied,
                "incoming_charge_sum_mod_p": inc_sum % modulus,
                "outgoing_charge_sum_mod_p": out_sum % modulus,
                "charge_balanced": ok,
                "duplicated_species_charge": [species[s]["charge"] for s in multiplied],
            }
        )
    return {
        "witness_count": len(entries),
        "charge_checks": checks,
        "charge_failures": failures,
        "all_charge_balanced": failures == 0 and checks > 0,
        "witnesses": entries,
    }


def _three_level_programme() -> Dict[str, object]:
    return {
        "level_I_effective_physics": {
            "declared_objects": "vacuum phases/domains, interfaces/domain walls, morphisms A --p--> B",
            "source": "Stage-A reference-free formalism parsed as data (hashes in stage_a_provenance)",
            "operational_certificate": "exact ring/line CA simulation of the declared phase formula and interfaces",
        },
        "level_II_effective_chemistry": {
            "operational_notions": {
                "species": "declared finite vocabulary V with kind/charge/kinematics metadata",
                "composite_formation": "products of resolved reactions; elementary species are origin=seed",
                "reaction_network": "partial relation on input multisets -> output multisets from resolved experiments",
                "generative_grammar_vs_species_count": "grammar size g = |elementary| + |distinct productive rules| reported separately from |V|",
                "stable_aggregate_or_bound_state": "localized defect support with bounded comoving window and exact all-time persistence certificate",
                "catalysis_and_templating": "input species retained in output (catalytic), autocatalytic if multiplicity grows, catalytic synthesis if a new species also appears",
                "self_sustaining_core": "greatest subset S where every species has a resolved producing rule with all reactants in S",
                "template_class_transition": "declared coarse observable analogue: input/output species sharing (kind, charge, q, e) with distinct IDs",
            },
            "witnessed_in": [
                "level2_chemistry.abstract_demos",
                "level2_chemistry.reaction_network_rule110",
                "level2_chemistry.panel_classification",
            ],
            "achieved": "finite reaction network with composites, non-deterministic grammar, catalysis/autocatalysis, a closed 21-species self-sustaining core inside committed caps, and cross-panel classification",
            "not_claimed": "no asymptotic chemistry, no exhaustive species closure, no global fixed point beyond declared caps",
        },
        "level_III_cybernetics": {
            "operational_notions": {
                "sensing": "exact input-port sensor decision with delay in a declared finite transducer",
                "actuation": "exact state-controlled/feedthrough/constant output-port classification",
                "regulation_or_maintenance": "exhaustive deterministic output->input policy search certifying invariance and entry into a declared accepting mode within k_enter steps",
                "persistent_self_maintenance": "all-time induction certificate for a localized defect on a pure-shift background, plus bounded single-bit perturbation scans",
                "self_modification": "internally triggered program-index switch in a finite program-indexed machine with no external program port",
                "self_reproduction": "Rule-90 single-cell duplication construction, Rule-184 particle-number obstruction, modular charge obstruction, mass/multiplicity obstruction",
            },
            "witnessed_in": [
                "level3_cybernetics.canonical_transducer_controls",
                "level3_cybernetics.persistent_modes",
                "level3_cybernetics.rule184_block_cybernetics",
                "level3_cybernetics.self_modification",
                "level3_cybernetics.self_reproduction",
            ],
            "achieved": (
                "exact sensor/actuator/memory channels; exhaustive regulation policy on a declared 2-cell "
                "Rule-184 block for word and 1-bit readouts; all-time persistence certificates for the "
                "Rule-184 car and Rule-110 glider; exact self-modification machine; exact self-reproduction "
                "construction and three obstructions"
            ),
            "not_achieved_or_refuted": (
                "no autonomous restoration of the persistent modes under single-bit lattice perturbations "
                "without actuation; on the declared 2-cell block the constant open-loop boundary input "
                "u=1 already maintains/restores the accepting mode, so sensing is a verified "
                "channel property but not necessary for regulation there; no general self-reproducing "
                "glider/composite construction was found; no biological/agency/universal-computation claim"
            ),
        },
    }


def build_results() -> Dict[str, Any]:
    loaded = stage_a.load_stage_a(ROOT)
    stage_a_summary = stage_a.extract_stage_a_summary(loaded)
    primary = loaded["closure_chemistry"]["data"]["primary_rule110"]
    panel = loaded["closure_chemistry"]["data"]["panel"]

    # --- Level II ---------------------------------------------------------
    finite_ground = chemistry.finite_ground_table_demo()
    concat = chemistry.concatenation_schema_demo(CAPS["closure_demo_max_rounds"])
    exhaustive = chemistry.finite_closure_exhaustive_check(
        CAPS["finite_closure_exhaustive_n"]
    )
    tightness = {
        str(n): chemistry.chain_grammar_tightness(n)
        for n in CAPS["chain_tightness_n"]
    }
    network = chemistry.analyze_reaction_network(
        primary["experiments"], primary["species"], modulus=14
    )
    panel_classification = chemistry.classify_panel(panel)
    self_constructing_charges = _self_constructing_witness_charges(primary, 14)

    # --- Level III --------------------------------------------------------
    canonical_controls = cybernetics.canonical_transducer_controls()

    bg_word = CAPS["rule110_background_word"]
    bg_s = CAPS["rule110_background_s"]
    bg_cert = ca.pure_shift_certificate(110, bg_word)
    glider_cert = cybernetics.glider_induction_certificate(
        110,
        bg_word,
        bg_s,
        CAPS["glider_t0"],
        CAPS["glider_q"],
        CAPS["glider_d"],
        CAPS["glider_defect_support"],
    )
    glider_sim = cybernetics.simulate_localized_defect(
        110,
        bg_word,
        bg_s,
        CAPS["glider_t0"],
        CAPS["glider_defect_support"],
        CAPS["glider_direct_window"],
        CAPS["glider_direct_horizon"],
    )
    glider_closed_form = cybernetics.closed_form_check(
        glider_sim,
        bg_word,
        bg_s,
        CAPS["glider_t0"],
        CAPS["glider_q"],
        CAPS["glider_d"],
        CAPS["glider_defect_support"],
    )
    glider_perturbations = cybernetics.perturbation_scan(
        110,
        bg_word,
        bg_s,
        CAPS["glider_t0"],
        CAPS["glider_defect_support"],
        CAPS["glider_direct_window"],
        CAPS["glider_perturbation_horizon"],
        CAPS["glider_perturbation_cells"],
        CAPS["glider_mode_width_cap"],
    )

    car_word = "0"
    car_cert = cybernetics.glider_induction_certificate(
        184,
        car_word,
        0,
        0,
        CAPS["rule184_car_q"],
        CAPS["rule184_car_d"],
        [CAPS["rule184_car_position"]],
    )
    car_sim = cybernetics.simulate_localized_defect(
        184,
        car_word,
        0,
        0,
        [CAPS["rule184_car_position"]],
        CAPS["rule184_car_window"],
        CAPS["rule184_car_horizon"],
    )
    car_closed_form = cybernetics.closed_form_check(
        car_sim,
        car_word,
        0,
        0,
        CAPS["rule184_car_q"],
        CAPS["rule184_car_d"],
        [CAPS["rule184_car_position"]],
    )
    car_perturbations = cybernetics.perturbation_scan(
        184,
        car_word,
        0,
        0,
        [CAPS["rule184_car_position"]],
        CAPS["rule184_car_window"],
        CAPS["rule184_car_horizon"],
        CAPS["rule184_car_perturbation_cells"],
        CAPS["rule184_car_mode_width_cap"],
    )
    car_perturbations["single_particle_mode_restored"] = sum(
        1 for row in car_perturbations["perturbations"]
        if row["final_defect_count"] == 1
    )

    rule30_scan = cybernetics.rigidity_scan(
        30,
        "0",
        0,
        0,
        [CAPS["rule30_seed_position"]],
        CAPS["rule30_window"],
        CAPS["rule30_horizon"],
        CAPS["rule30_rigidity_max_q"],
        CAPS["rule30_rigidity_max_d"],
    )
    rule30_summary = cybernetics.simulate_localized_defect(
        30,
        "0",
        0,
        0,
        [CAPS["rule30_seed_position"]],
        CAPS["rule30_window"],
        CAPS["rule30_horizon"],
    )
    rule30_spans = [
        ca.support_summary(d, CAPS["rule30_window"])["span"]
        for d in rule30_summary["defects"]
    ]
    rule30_scan["defect_spans_t0_to_horizon"] = rule30_spans
    rule30_scan["spans_match_2t_plus_1"] = rule30_spans == [
        2 * t + 1 for t in range(CAPS["rule30_horizon"] + 1)
    ]

    domain_wall = cybernetics.rule184_alternating_domain_wall(
        CAPS["rule184_alternating_ring"],
        tuple(CAPS["rule184_alternating_interval"]),
        CAPS["rule184_alternating_horizon"],
    )
    block_cybernetics = cybernetics.rule184_block_cybernetics(
        CAPS["block_regulation_k_enter"]
    )
    self_mod = cybernetics.program_machine()
    rule90_scan = cybernetics.rule90_duplication_scan()
    rule90_lucas = cybernetics.rule90_lucas_certificate(
        CAPS["rule90_lucas_horizon"], CAPS["rule90_lucas_window"]
    )
    rule184_conservation = cybernetics.rule184_conservation_obstruction(
        CAPS["rule184_conservation_max_n"]
    )
    modular_obstruction = cybernetics.modular_charge_obstruction(
        CAPS["modular_charge_moduli"]
    )
    mass_obstruction = cybernetics.mass_multiplicity_obstruction_check()

    # ------------------------------------------------------------------
    results: Dict[str, Any] = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "command": COMMAND,
        "evidence_type": (
            "exact integer/Boolean/finite-state enumeration and SHA-256; bounded finite "
            "caps only; no floating point, no sampling, no asymptotic inference"
        ),
        "conventions": CONVENTIONS,
        "caps": CAPS,
        "three_level_programme": _three_level_programme(),
        "stage_a_provenance": stage_a_summary,
        "level2_chemistry": {
            "abstract_demos": {
                "finite_ground_table": finite_ground,
                "concatenation_schema": concat,
                "finite_closure_exhaustive_n2": exhaustive,
                "chain_grammar_tightness": tightness,
            },
            "reaction_network_rule110": network,
            "panel_classification": panel_classification,
            "self_constructing_witness_charges": self_constructing_charges,
        },
        "level3_cybernetics": {
            "canonical_transducer_controls": canonical_controls,
            "persistent_modes": {
                "rule110_ether_pure_shift_certificate": bg_cert,
                "rule110_glider": {
                    "induction_certificate": glider_cert,
                    "direct_simulation_closed_form_check": glider_closed_form,
                    "perturbation_scan": glider_perturbations,
                },
                "rule184_car": {
                    "induction_certificate": car_cert,
                    "direct_simulation_closed_form_check": car_closed_form,
                    "perturbation_scan": car_perturbations,
                },
                "rule30_spread_negative_control": rule30_scan,
                "rule184_alternating_domain_wall": domain_wall,
                "separating_composite_stage_a": stage_a_summary[
                    "closure_chemistry_ring1120_witness"
                ],
            },
            "rule184_block_cybernetics": block_cybernetics,
            "self_modification": self_mod,
            "self_reproduction": {
                "rule90_duplication_scan": rule90_scan,
                "rule90_lucas_closed_form": rule90_lucas,
                "rule184_particle_number_obstruction": rule184_conservation,
                "modular_charge_obstruction": modular_obstruction,
                "mass_multiplicity_obstruction": mass_obstruction,
                "stage_a_self_constructing_witness_charges": self_constructing_charges,
            },
        },
    }

    checks = {
        "ground_table_closed": finite_ground["closed"]
        and finite_ground["stabilized_in_one_round"],
        "concat_constant_grammar_grows": concat["constant_grammar_growing_species"],
        "concat_truncated_fixed_point_not_global": concat[
            "truncated_fixed_point_not_global"
        ],
        "finite_closure_exhaustive_holds": exhaustive["holds"],
        "chain_tightness_4": tightness["4"]["tight"],
        "chain_tightness_8": tightness["8"]["tight"],
        "reaction_network_charge_resolved_clean": network[
            "resolved_charge_failures"
        ]
        == 0,
        "reaction_network_core_closed": network[
            "self_sustaining_core_product_leaks"
        ]
        == 0,
        "reaction_network_autocatalytic_present": network[
            "autocatalytic_reaction_count"
        ]
        > 0,
        "panel_classification_agrees": panel_classification["all_agree"],
        "stage_a_self_constructing_balanced": self_constructing_charges[
            "all_charge_balanced"
        ],
        "feedthrough_control_sensor_immediate": canonical_controls["feedthrough"][
            "sensor_channels"
        ]["0"]["differ_step"]
        == 0,
        "feedthrough_control_actuator_feedthrough": canonical_controls["feedthrough"][
            "actuator_channels"
        ]["0"]["kind"]
        == "feedthrough",
        "delay2_control_sensor_delayed_2": canonical_controls["delay2_memory"][
            "sensor_channels"
        ]["0"]["differ_step"]
        == 2,
        "delay2_control_hidden_memory": canonical_controls["delay2_memory"][
            "memory"
        ]["hidden_memory"],
        "latch_control_sensor_delayed_1": canonical_controls["latch_accumulator"][
            "sensor_channels"
        ]["0"]["differ_step"]
        == 1,
        "latch_control_no_hidden_memory": not canonical_controls["latch_accumulator"][
            "memory"
        ]["hidden_memory"],
        "rule110_background_certified": bg_cert["pure_shift"]
        and bg_cert["s"] == bg_s
        and bg_cert["L"] == 7,
        "rule110_glider_induction": glider_cert["verified"],
        "rule110_glider_direct_matches": glider_closed_form["matches_closed_form"],
        "rule110_glider_restored_count_zero": glider_perturbations[
            "restored_to_identical"
        ]
        == 0,
        "rule184_car_induction": car_cert["verified"],
        "rule184_car_direct_matches": car_closed_form["matches_closed_form"],
        "rule184_car_restored_count_zero": car_perturbations[
            "single_particle_mode_restored"
        ]
        == 0,
        "rule30_no_rigid_candidates": rule30_scan["rigid_candidates"] == [],
        "rule30_spans_2t_plus_1": rule30_scan["spans_match_2t_plus_1"],
        "rule184_domain_wall_piecewise": domain_wall[
            "piecewise_two_domain_all_checked"
        ],
        "rule184_domain_wall_count_conserved": domain_wall[
            "particle_count_conserved"
        ],
        "rule184_domain_wall_finite_cycle": domain_wall["eventual_cycle"][
            "cycle_length"
        ]
        == 2,
        "block_sensors_both_ports": all(
            row["is_sensor"]
            for row in block_cybernetics["sensor_channels"].values()
        ),
        "block_actuators_state_controlled": all(
            row["kind"] == "state_controlled"
            for row in block_cybernetics["actuator_channels"].values()
        ),
        "block_memory_no_hidden": not block_cybernetics["memory"]["hidden_memory"],
        "block_environment_not_invariant_open_loop": not block_cybernetics[
            "environment_dependency"
        ]["invariant_under_background"],
        "block_regulation_word_policies_exist": block_cybernetics[
            "regulation_policy_searches"
        ]["word"]["valid_policy_count"]
        > 0,
        "block_regulation_first_policy_certified": block_cybernetics[
            "regulation_policy_searches"
        ]["word"]["first_valid_policy"]["all_invariant"]
        and block_cybernetics["regulation_policy_searches"]["word"][
            "first_valid_policy"
        ]["all_enter_within_k"],
        "block_regulation_parity_policies_exist": block_cybernetics[
            "regulation_policy_searches"
        ]["parity"]["valid_policy_count"]
        > 0,
        "block_zero_input_open_loop_fails": block_cybernetics[
            "zero_input_open_loop_fails"
        ],
        "block_constant_open_loop_works_without_sensing": block_cybernetics[
            "open_loop_constant_input_works_without_sensing"
        ],
        "block_constant_maintaining_inputs_exact": block_cybernetics[
            "constant_inputs_maintaining_A_without_sensing"
        ]
        == [1],
        "self_modification_switch_occurs": self_mod["self_modification_step"] is not None,
        "self_modification_input_independent": self_mod[
            "program_dynamics_input_independent"
        ],
        "self_modification_laws_differ": self_mod["program_laws_differ"],
        "self_modification_negative_control": self_mod[
            "negative_control_zero_self_modification"
        ],
        "rule90_scan_16_rules": rule90_scan["duplicating_rule_count"] == 16
        and rule90_scan["bit_characterisation_matches_scan"],
        "rule90_duplicates": rule90_scan["rule90_duplicates_in_one_step"],
        "rule90_lucas_matches": rule90_lucas["matches_lucas_closed_form"],
        "rule184_conservation_obstruction": rule184_conservation[
            "obstruction_holds"
        ],
        "modular_charge_obstruction": modular_obstruction[
            "p14_nonzero_charge_single_copy_duplication_impossible"
        ],
        "mass_multiplicity_obstruction": mass_obstruction["obstructions_hold"],
    }
    failed = sorted(k for k, v in checks.items() if not v)
    results["checks"] = {
        "total": len(checks),
        "failed": len(failed),
        "failed_keys": failed,
        "verdicts": checks,
    }
    results["negative_controls"] = {
        "vacuous_panel_rules": [
            row["rule"]
            for row in panel_classification["table"]
            if row["our_class"] == "vacuum_no_species"
        ],
        "rule30_no_bound_state_within_caps": rule30_scan["rigid_candidates"] == []
        and rule30_scan["spans_match_2t_plus_1"],
        "zero_background_open_loop_block_regulation_fails": block_cybernetics[
            "zero_input_open_loop_fails"
        ],
        "constant_open_loop_inputs_maintain_mode_without_sensing": block_cybernetics[
            "constant_inputs_maintaining_A_without_sensing"
        ],
        "single_bit_perturbations_restore_modes": {
            "rule110_glider": glider_perturbations["restored_to_identical"],
            "rule184_car": car_perturbations["single_particle_mode_restored"],
        },
        "truncated_width_cap_not_global_closure": concat[
            "truncated_fixed_point_not_global"
        ],
        "unresolved_rows_excluded_from_charge_check": network[
            "unresolved_or_foreign_charge_failures"
        ]
        > 0
        and network["resolved_charge_failures"] == 0,
        "fixed_program_machine_zero_self_modification": self_mod[
            "negative_control_zero_self_modification"
        ],
    }
    results["limitations"] = [
        "All Stage-A panel counts are exact observations inside the committed Stage-A caps; no asymptotic claim is implied.",
        "The Rule-110 pure-shift background word is taken from Stage-A data and certified locally as the declared pure-shift phase; background selection is a declared policy, not intrinsic.",
        "All-time persistence certificates are exact for the declared infinite pure-shift background and the declared compact defect support; they are not claims about arbitrary configurations.",
        "Single-bit perturbation scans are bounded finite scans over declared cells and horizons and do not prove no error-correcting structure exists at other sizes.",
        "The regulation policy is found on a declared 2-cell Rule-184 block transducer with declared readouts; it is not a general controller synthesis theorem for arbitrary CA objects. In this tiny block the constant open-loop boundary input u=1 (left=1, right=0) also maintains A and drives every state into A within 1 step, so sensing is a verified channel property but is not necessary for regulation here.",
        "Self-modification is operationalized on a declared finite program-indexed machine with no external program port; the chemistry-side coarse template-class count uses a declared observable equivalence (kind, charge, q, e) and is not an identity of physical objects.",
        "The 21-species self-sustaining core is computed exactly on the committed resolved reaction records inside Stage-A caps; unresolved entries are excluded and the core is not a global chemistry claim.",
        "No biological reproduction, agency, universal computation or physical-constant claim is made.",
    ]
    results["summary"] = {
        "level2_classes": panel_classification["class_counts"],
        "panel_classification_agreement": f"{panel_classification['agreement_count']}/{panel_classification['entry_count']}",
        "reaction_network_distinct_rules": network["distinct_multiset_rules"],
        "reaction_network_self_sustaining_core_size": network[
            "self_sustaining_core_size"
        ],
        "catalytic_autocatalytic_counts": {
            "catalytic": network["catalytic_reaction_count"],
            "autocatalytic": network["autocatalytic_reaction_count"],
            "catalytic_synthesis": network["catalytic_synthesis_count"],
        },
        "persistent_modes_verified": {
            "rule110_glider": glider_cert["verified"],
            "rule184_car": car_cert["verified"],
        },
        "regulation_valid_policies": {
            k: v["valid_policy_count"]
            for k, v in block_cybernetics["regulation_policy_searches"].items()
        },
        "rule90_duplicating_rules": rule90_scan["duplicating_rule_count"],
        "checks_total": len(checks),
        "checks_failed": len(failed),
    }
    if failed:
        raise RuntimeError(f"internal checks failed: {failed}")
    return results


def write_outputs() -> Dict[str, Any]:
    results = build_results()
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results_path = data_dir / "results.json"
    raw = (json.dumps(results, indent=1, sort_keys=True) + "\n").encode("utf-8")
    results_path.write_bytes(raw)
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "command": COMMAND,
        "results_file": "data/results.json",
        "results_sha256": hashlib.sha256(raw).hexdigest(),
        "results_bytes": len(raw),
        "parameters": CAPS,
        "source_sha256": {rel: _sha256_file(rel) for rel in SOURCE_FILES},
    }
    manifest_path = LANE_DIR / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=1, sort_keys=True) + "\n", encoding="utf-8"
    )
    return {"results_sha256": manifest["results_sha256"], "results_bytes": len(raw)}


if __name__ == "__main__":
    info = write_outputs()
    print(json.dumps(info, sort_keys=True))
