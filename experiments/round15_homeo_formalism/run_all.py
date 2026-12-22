"""Deterministic driver for Round-15 lane A1 (``homeo_formalism``).

Run from the repository root::

    python3 -m experiments.round15_homeo_formalism.run_all

Writes ``data/results.json`` and ``manifest.json`` (SHA-256 of results, byte
count, repo-relative source hashes, command, lane, test command and caps).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Sequence

from . import cases, core

LANE = "round15_homeo_formalism"
OWNER = "round15-homeostasis-formalism"
ROUND = 15
COMMAND = "python3 -m experiments.round15_homeo_formalism.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round15_homeo_formalism.py"
LANE_DIR = Path(__file__).resolve().parent
ROOT = LANE_DIR.parents[1]

SOURCE_FILES = [
    "experiments/round15_homeo_formalism/__init__.py",
    "experiments/round15_homeo_formalism/core.py",
    "experiments/round15_homeo_formalism/cases.py",
    "experiments/round15_homeo_formalism/run_all.py",
    "experiments/round15_homeo_formalism/notes.md",
    "experiments/round15_homeo_formalism/claims.tsv",
    "tests/test_round15_homeo_formalism.py",
]

PRIOR_ARTIFACT_PATHS = [
    "experiments/round14_competitive_hunt/data/results.json",
    "experiments/round14_org_formalism/data/results.json",
    "experiments/round14_cybernetic/data/results.json",
]

CAPS: Dict[str, Any] = {
    "base_atoms": len(core.BASE_ATOMS),
    "derived_predicates": len(core.DERIVED_PREDICATES),
    "truth_table_assignments_total": 2 ** len(core.BASE_ATOMS),
    "finite_structure_levels": [0, 1, 2, 3, 4],
    "finite_memory_states": ["H", "S"],
    "finite_env_levels": {"none": 0, "nominal": 1, "excess": 2},
    "finite_persist_horizon_max": 8,
    "finite_damage_horizon_max": 10,
    "finite_damage_trials_max": 2,
    "finite_excess_horizon_max": 8,
    "finite_fluctuation_episode_steps_max": 5,
    "finite_fluctuation_episodes_max": 3,
    "uptake_probe_steps_max": 1,
    "ca_ring_n": 8,
    "ca_ring_horizon_max": 6,
    "ca_gauge_translation_shifts": [1, 2, 3],
    "ca_gauge_temporal_origin_shift": 2,
    "ca_gauge_window_sensitivity": {"lo": 0, "hi": 2},
    "ca_uptake_ring_n": 7,
    "ca_uptake_probe_steps": 1,
    "deterministic_seed": "none (no RNG used)",
}


class Checks:
    def __init__(self) -> None:
        self.items: List[Dict[str, Any]] = []

    def add(self, name: str, condition: bool, detail: Any = "") -> None:
        self.items.append(
            {
                "name": name,
                "passed": bool(condition),
                "detail": str(detail)[:400],
            }
        )

    def to_dict(self) -> Dict[str, Any]:
        failed = [item for item in self.items if not item["passed"]]
        return {
            "total": len(self.items),
            "failures": len(failed),
            "failed_keys": [item["name"] for item in failed],
            "all_passed": len(failed) == 0,
            "items": self.items,
        }


def axiom_census() -> List[Dict[str, Any]]:
    return [
        {
            "id": "A1",
            "statement": "ECA rule convention f_R(l,c,h)=(R>>(4*l+2*c+h))&1 on synchronous radius-one finite rings; ring cell i is bit i, cell 0 leftmost, neighbours (i-1) mod N and (i+1) mod N.",
            "role": "CA rule and geometry convention",
        },
        {
            "id": "A2",
            "statement": "Pure-shift background word w of minimal period p satisfies F_R(w)=shift_s(w), shift_s(w)[i]=w[(i-s) mod p], temporal period L=p/gcd(p,s), B_t[i]=w[(i-s*t-phase) mod p]; general temporal-cycle background B_t[i]=words[(cycle_phase+t) mod L][(i-phase_shift) mod p] with raw/signed s null.",
            "role": "background convention (both kinds declared)",
        },
        {
            "id": "A3",
            "statement": "Defect D_t=X_t XOR B_t is computed relative to the declared background phase; the readout and observation window are declared choices.",
            "role": "defect/readout convention",
        },
        {
            "id": "A4",
            "statement": "A finite_control model declares finite structure_levels, memory_states, env_levels (numeric supply amounts), nominal_env, target_class, overgrowth_bound, initial_state, explicit transition table (w,m,env)->(w',m'), has_uptake_channel, uptake_probe and deterministic schedules; an eca_ring model declares rule, n, background, initial_word, window, target_class, gauge, supply_actions, uptake_probe and schedules.",
            "role": "reference schema data model",
        },
        {
            "id": "A5",
            "statement": "Internal state/readout is the declared finite memory/controller coordinate m (finite_control) or declared ring configuration/observation record (eca_ring); all observations are recorded at every t in 0..H and hashed deterministically.",
            "role": "internal state/readout semantics",
        },
        {
            "id": "A6",
            "statement": "The target/set-point class is a declared predicate (structure_equals, structure_in, structure_at_most, state_equals, defect_count_equals/in/at_most, defect_signature_equals, window_defect_count_equals, window_ones_equals, ones_count_equals, window_word_equals, row_word_equals) evaluated on declared observations; gauge actions are spatial translation, temporal origin, background/ether phase and declared reflection, and target-class membership is intrinsic only relative to the declared gauge quotient.",
            "role": "target class and gauge/identifiability semantics",
        },
        {
            "id": "A7",
            "statement": "A disturbance/environment schedule is a declared deterministic finite trajectory recipe: persist env_sequence/horizon; damage_trials with event/time/env_sequence/horizon/recovery_T; excess env_sequence/horizon; fluctuation episodes with disturbance/recovery_steps/recovery_T; and external_control events (t, kind, payload).",
            "role": "disturbance/environment schedule model",
        },
        {
            "id": "A8",
            "statement": "Environment resource supply (env_levels / supply_actions) is an exogenous disturbance and is not external control; external control events are declared schedule events that write organization state/internal component outside the microscopic rule and define EXT_CONTROL_PRESENT.",
            "role": "environment supply vs external control separation",
        },
        {
            "id": "A9",
            "statement": "The uptake/refusal response table is exact: for each internal readout state r and supply level e, response(r,e) = observable delta under e minus observable delta under the declared baseline supply; categories uptake/refuse/decay are the sign of response; REG_INTERNAL holds iff the response table is non-constant in the internal-state coordinate and a declared uptake channel exists.",
            "role": "internal-state-conditioned uptake/refusal definition",
        },
        {
            "id": "A10",
            "statement": "RESTORE requires a non-empty declared damage set; for each trial the damaged state is outside the target class, the exact autonomous trajectory (external control disabled) re-enters the target class within declaration recovery_T and stays in class through the declared horizon; empty damage sets are false, not vacuously true.",
            "role": "autonomous damaged-structure restoration definition",
        },
        {
            "id": "A11",
            "statement": "OVERGROWTH_RESIST requires a declared uptake channel and a non-empty excess schedule with supply above nominal; the autonomous trajectory stays inside the bounded target class (size <= overgrowth_bound) at every time through H and exhibits a refusal/decay/saturation signature (size delta <= 0 on an excess-supplied step); missing channel or trivial excess schedules are false.",
            "role": "overgrowth resistance definition",
        },
        {
            "id": "A12",
            "statement": "FLUCT_PERSIST requires a declared uptake channel and non-empty fluctuation episodes; each episode starts in target class, has a non-trivial disturbance (a level differs from nominal), recovery_T <= recovery_steps, and the autonomous trajectory is in target class at every t >= disturbance_steps + recovery_T through the episode horizon.",
            "role": "fluctuation persistence definition",
        },
        {
            "id": "A13",
            "statement": "Causal intervention semantics are declared and kept separate: do_internal (set m), do_structure (set w or CA cells), do_env (change supply level), do_damage (structural damage at a declared time), do_actuator (external control write), do_readout (change readout/window/target class only), do_background (change declared background/gauge only); an intervention trajectory resumes the exact declared dynamics after the intervention.",
            "role": "causal intervention semantics",
        },
        {
            "id": "A14",
            "statement": "The causal loop/feedback graph is built from exact one-step do() probes over declared finite alphabets: sensor edge STRUCT->INTERNAL iff changing structure changes next internal state; actuator edge INTERNAL->UPTAKE iff changing internal state changes uptake delta; response edge UPTAKE->STRUCT iff differing uptake yields differing next structure; INTERNAL_FEEDBACK = all three edges (closed INTERNAL->UPTAKE->STRUCT->INTERNAL cycle).",
            "role": "causal loop/feedback graph definition",
        },
        {
            "id": "A15",
            "statement": "External-control ablation runs every behavioral predicate with external control enabled and disabled: EXT_CONTROL_REQUIRED iff at least one of PERSIST/RESTORE/OVERGROWTH_RESIST/FLUCT_PERSIST is true with control and false without; EXOGENOUS = EXT_CONTROL_PRESENT and EXT_CONTROL_REQUIRED; ENDOGENOUS = INTERNAL_FEEDBACK and not EXT_CONTROL_PRESENT.",
            "role": "exogenous vs endogenous classification",
        },
        {
            "id": "A16",
            "statement": "MAINTAIN = PERSIST and REG_INTERNAL and RESTORE and OVERGROWTH_RESIST and FLUCT_PERSIST; PERSIST_ONLY = PERSIST and not REG_INTERNAL and not RESTORE and not OVERGROWTH_RESIST and not EXT_CONTROL_PRESENT; HOMEOSTATIC_REGULATION = MAINTAIN and ENDOGENOUS. No claim is made that MAINTAIN implies ENDOGENOUS or biological agency.",
            "role": "composite predicate formulas",
        },
        {
            "id": "A17",
            "statement": "The truth table is exact over all 256 assignments of the 8 base atoms filtered by the declared definitional axioms AX1 INTERNAL_FEEDBACK->REG_INTERNAL, AX2 EXT_CONTROL_REQUIRED->EXT_CONTROL_PRESENT, AX3 MAINTAIN->not EXT_CONTROL_REQUIRED; concrete models must satisfy all axioms and cover declared invalid headline implications.",
            "role": "truth table and definitional axioms",
        },
        {
            "id": "A18",
            "statement": "Background, caps, target class, readout, observation window and declared gauge actions are representation choices, not intrinsic properties; exact synthetic gauge witnesses demonstrate translation/temporal-origin invariance and readout/window/background-phase sensitivity, and relabeling representation invariance of the predicate vector.",
            "role": "intrinsic-vs-representation/gauge/identifiability scope",
        },
        {
            "id": "A19",
            "statement": "All computations are exact integer/Boolean/finite-set arithmetic with SHA-256 over deterministic ASCII JSON; every scan is bounded by declared finite caps; bounded scans never establish unbounded, asymptotic or absolute claims.",
            "role": "exactness/finite-scope declaration",
        },
        {
            "id": "A20",
            "statement": "Committed prior artifacts are parsed read-only as data with recorded SHA-256; no prior-lane code is imported. 'Organization', 'homeostasis', 'repair', 'uptake', 'regulation' and 'thermostat' are operational terms under declared finite definitions and caps; no biological-agency, actual-life, physical-thermostat/hardware, physical-constant, completed-theory or absolute 'first thermostat in the universe' claim is made.",
            "role": "provenance and no-overclaim scope",
        },
    ]


def reference_control_tables(model: Dict[str, Any]) -> Dict[str, Any]:
    """Machine-readable sensor/memory/control transition table for a finite model."""
    rows = []
    for w in model["structure_levels"]:
        for m in model["memory_states"]:
            for e in model["env_levels"]:
                w2, m2 = core.step_finite(model, (w, m), e)
                delta = w2 - w
                rows.append(
                    {
                        "structure": w,
                        "memory": m,
                        "supply": e,
                        "next_structure": w2,
                        "next_memory": m2,
                        "structure_delta": delta,
                        "category": "uptake" if delta > 0 else ("decay" if delta < 0 else "refuse"),
                    }
                )
    uptake = core.evaluate_uptake_table(model)
    graph = core.build_causal_graph(model)
    return {
        "model_id": model["id"],
        "transition_rows": rows,
        "sensor_table_edges": graph.get("edge_witnesses", {}),
        "actuator_control_table": {
            "delta_table": uptake.get("delta_table", {}),
            "response_table": uptake.get("response_table", {}),
            "categories": uptake.get("categories", {}),
            "baseline_supply": uptake.get("baseline_supply"),
        },
        "causal_graph_edges": graph.get("edges", []),
        "causal_graph_loop": graph.get("loop"),
        "note": "memory/sensor column is next internal readout m'; actuator/control table is the exact internal-state x supply response probe",
    }


def formalism_summary(positive_model: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "schemas": {
            "finite_control": {
                "fields": [
                    "id, kind, description",
                    "structure_levels (finite structural/observable alphabet)",
                    "memory_states (finite internal controller/memory alphabet)",
                    "env_levels (name -> declared numeric resource supply amount)",
                    "nominal_env, overgrowth_bound",
                    "target_class (declared set-point/readout predicate)",
                    "initial_state [w, m]",
                    "transition table w|m|env -> [w', m']",
                    "has_uptake_channel, uptake_probe",
                    "schedules {persist, damage_trials, excess, fluctuation, external_control}",
                ],
                "step": "exact deterministic table lookup (w, m, env_level) -> (w', m')",
            },
            "eca_ring": {
                "fields": [
                    "id, kind, description",
                    "rule (0..255 under f_R convention), n (ring width)",
                    "background (pure-shift word/shift/phase or general words/cycle_phase/phase_shift)",
                    "initial_word, window, target_class, gauge",
                    "supply_actions {env_level -> cell mask before step}",
                    "uptake_probe, schedules",
                ],
                "step": "apply declared supply mask (if any) before stepping by exact ring rule; cell-level interventions applied at declared times; exact row/trajectory SHA-256",
            },
            "hash_convention": "canonical ASCII JSON of model spec and trajectory payload, SHA-256",
        },
        "readout_target_gauge": {
            "readout_records": [
                "finite_control observation: {t, state, structure, memory, readout}",
                "eca_ring observation: {t, row_word, background_word, defect_positions, defect_count, defect_signature, ones_count, window, window_word, window_ones, window_defect_positions, window_defect_count, readout}",
            ],
            "target_class_kinds": [
                "structure_equals",
                "structure_in",
                "structure_at_most",
                "state_equals",
                "defect_count_equals",
                "defect_count_in",
                "defect_count_at_most",
                "defect_signature_equals",
                "window_defect_count_equals",
                "window_ones_equals",
                "ones_count_equals",
                "window_word_equals",
                "row_word_equals",
            ],
            "gauge_components": [
                "spatial translation on ring (translation gauge; raw row hashes change, canonical rotation hashes agree)",
                "temporal origin / time-shift of the trajectory segment",
                "background/ether phase (pure-shift phase or general cycle phase)",
                "declared reflection (only if declared; orientation-sensitive signatures otherwise)",
                "readout/target-class declaration (fine vs coarse set-point class)",
                "observation window (full ring vs declared interval)",
                "representation relabeling of internal-state labels",
            ],
            "gauge_actions": {
                "translation": "rotate initial word and background phase by declared shift; target-class verdicts invariant if the declared target class quotients translation",
                "temporal_origin": "start from state/background at t_shift; subtrajectory equals original tail; raw hashes differ",
                "background_phase": "mismatched declared phase changes raw defect sets; gap signature invariant only when the declared phase matches the configuration",
                "readout_window": "same exact trajectory can satisfy or fail a declared target class under different readout/window declarations",
                "relabel": "bijective relabeling of internal memory labels leaves predicate vector invariant while raw state strings differ",
            },
            "intrinsic_statement": (
                "What is intrinsic means invariant under the declared gauge action of the declared representation (translation, temporal origin, declared phase/relabeling). "
                "Target class, readout, window, background, caps and decomposition are declared choices; predicate truth is always relative to them. "
                "Witnesses explicitly show both invariance (translation/temporal origin/relabeling) and sensitivity (window/readout/phase mismatch)."
            ),
        },
        "disturbance_environment": {
            "persist": "{env_sequence, horizon, optional initial_state} with no damage and no external control",
            "damage_trials": "[{id, time, event, env_sequence, horizon, recovery_T}] applied as declared structural/intervention events",
            "excess": "{env_sequence, horizon} with declared supply levels numerically above nominal",
            "fluctuation": "{episodes: [{id, disturbance, recovery_steps, recovery_T}]} with disturbance sequence followed by nominal recovery steps",
            "external_control": "[{t, kind, payload}] declared external control events outside the microscopic rule",
            "ordering": "env_sequence[t] supplies step t->t+1; at time t external-control events are applied first, then damage/intervention events, then observation",
            "supply_vs_control": "environment supply is an exogenous resource/damage channel; external control writes organization state outside the microscopic rule",
        },
        "uptake_and_control": {
            "uptake_probe_fields": [
                "finite_control: structure, memory_states, supply_levels, baseline_supply, steps",
                "eca_ring: configurations, supply_levels, baseline_supply, steps, observable (window_ones/window_defect_count/defect_count/cell_value)",
            ],
            "response_definition": "response(r,e) = observable/delta under supply e minus baseline-supply delta; category = sign(response)",
            "REG_INTERNAL_definition": "declared uptake channel and response table non-constant in the internal readout coordinate",
            "reference_positive_control_table": reference_control_tables(positive_model),
        },
        "predicates": {
            "base_atoms": list(core.BASE_ATOMS),
            "derived_predicates": list(core.DERIVED_PREDICATES),
            "predicate_formulas": {k: list(v) for k, v in core.PREDICATE_FORMULAS.items()},
            "semantics": core.PREDICATE_SEMANTICS,
            "definitional_axioms": core.AXIOMS,
        },
        "causal_interventions": {
            "semantics": core.INTERVENTION_SEMANTICS,
            "graph_nodes": ["ENV", "STRUCT", "INTERNAL", "UPTAKE"],
            "graph_edges": [
                "ENV->UPTAKE",
                "ENV->INTERNAL",
                "ENV->STRUCT",
                "STRUCT->INTERNAL (sensor)",
                "INTERNAL->UPTAKE (actuator)",
                "UPTAKE->STRUCT (response)",
            ],
            "INTERNAL_FEEDBACK": "sensor edge and actuator edge and response edge all present (closed INTERNAL->UPTAKE->STRUCT->INTERNAL cycle)",
            "trajectory_interventions": "damage/do_structure and do_actuator events are applied as exact cell/state events with recorded trajectory SHA-256",
        },
        "exogenous_endogenous": {
            "ablation": "run every behavioral predicate with external_control enabled and disabled",
            "EXT_CONTROL_PRESENT": "declared external_control schedule non-empty",
            "EXT_CONTROL_REQUIRED": "at least one behavioral predicate true with control and false without",
            "ENDOGENOUS": "INTERNAL_FEEDBACK and not EXT_CONTROL_PRESENT",
            "EXOGENOUS": "EXT_CONTROL_PRESENT and EXT_CONTROL_REQUIRED",
            "redundant_control_gap": "declared external control present but not required yields ENDOGENOUS=false, EXOGENOUS=false (explicit witness M_EXTERNAL_REDUNDANT)",
            "biological_agency_statement": "No biological agency, actual-life, physical thermostat/hardware, physical constant, completed theory of regulation or absolute first-thermostat claim is made; terms are operational under declared finite definitions and caps.",
        },
    }


def load_prior_artifacts() -> Dict[str, Any]:
    items: List[Dict[str, Any]] = []
    parsed: Dict[str, Any] = {}
    for rel in PRIOR_ARTIFACT_PATHS:
        path = ROOT / rel
        if not path.exists():
            items.append({"path": rel, "exists": False})
            continue
        raw = path.read_bytes()
        data = json.loads(raw.decode("utf-8"))
        parsed[rel] = data
        items.append(
            {
                "path": rel,
                "exists": True,
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
                "top_level_keys": sorted(data.keys()),
            }
        )
    baseline: Dict[str, Any] = {"parsed": False}
    hunt = parsed.get("experiments/round14_competitive_hunt/data/results.json")
    if isinstance(hunt, dict):
        bg = hunt.get("background", {})
        catalog = hunt.get("organization_catalog", {})
        growth_rows = hunt.get("resource_uptake_growth", {}).get("rows", [])
        growth_success = 0
        growth_safe = 0
        for row in growth_rows:
            for sp in row.get("species", {}).values():
                growth_success += int(sp.get("success_to_next_order", 0))
                growth_safe += int(sp.get("n_safe_anchors", 0))
        damage_rows = hunt.get("component_damage_tables", {}).get("A4_all_phases", [])
        damage_success = 0
        damage_safe = 0
        alone_counts: Dict[str, int] = {}
        for row in damage_rows:
            alone = row.get("alone_outcome", "unknown")
            alone_counts[alone] = alone_counts.get(alone, 0) + 1
            for sp in row.get("resources", {}).values():
                damage_success += int(sp.get("success_to_target", 0))
                damage_safe += int(sp.get("n_safe_anchors", 0))
        sustained = hunt.get("sustained_protocols", {})
        baseline = {
            "parsed": True,
            "rule": 54,
            "background_words": bg.get("background_words"),
            "background_spatial_period_p": bg.get("spatial_period_p"),
            "background_temporal_period_L": bg.get("temporal_period_L"),
            "background_pure_shift_applicable": bg.get("pure_shift_applicable"),
            "background_pure_shift_s": bg.get("pure_shift_s"),
            "background_signed_s": bg.get("signed_s"),
            "named_class_count": catalog.get("named_class_count"),
            "expected_named_class_count": catalog.get("expected_named_class_count"),
            "resource_growth_rows": len(growth_rows),
            "resource_growth_success_total": growth_success,
            "resource_growth_safe_anchors_total": growth_safe,
            "component_damage_A4_rows": len(damage_rows),
            "component_damage_A4_success_total": damage_success,
            "component_damage_A4_safe_anchors_total": damage_safe,
            "component_damage_A4_alone_outcome_counts": dict(sorted(alone_counts.items())),
            "sustained_all_M": {
                "ok": sustained.get("all_M", {}).get("ok"),
                "rounds_completed": sustained.get("all_M", {}).get("rounds_completed"),
                "rounds_requested": sustained.get("all_M", {}).get("rounds_requested"),
                "cell_step_cost": sustained.get("all_M", {}).get("cell_step_cost"),
                "damage_events": sustained.get("all_M", {}).get("damage_events"),
                "resource_uptake_events": sustained.get("all_M", {}).get("resource_uptake_events"),
                "trajectory_sha256": sustained.get("all_M", {}).get("trajectory_sha256"),
            },
            "sustained_alternating_MP": {
                "ok": sustained.get("alternating_MP", {}).get("ok"),
                "rounds_completed": sustained.get("alternating_MP", {}).get("rounds_completed"),
                "cell_step_cost": sustained.get("alternating_MP", {}).get("cell_step_cost"),
                "species_sequence": sustained.get("alternating_MP", {}).get("species_sequence"),
            },
            "region_repair_A4_autonomous_target_by_length": [
                {"length": row.get("length"), "autonomous_target": row.get("autonomous_target"), "starts_scanned": row.get("starts_scanned")}
                for row in hunt.get("region_repair_A4", [])
            ],
            "reproduction_obstruction": {
                "reproduce_with_heritable_variation_found": hunt.get("reproduction_search", {}).get("reproduce_with_heritable_variation_found"),
                "trials_with_preexisting_A4": hunt.get("reproduction_search", {}).get("trials_with_preexisting_A4"),
                "separated_multi_object_count": hunt.get("reproduction_search", {}).get("separated_multi_object_count"),
                "separated_stationary_period4_count": hunt.get("reproduction_search", {}).get("separated_stationary_period4_count"),
            },
        }
    org = parsed.get("experiments/round14_org_formalism/data/results.json")
    org_summary: Dict[str, Any] = {"parsed": False}
    if isinstance(org, dict):
        tt = org.get("truth_table", {})
        org_summary = {
            "parsed": True,
            "truth_table_models_total": tt.get("models_total"),
            "truth_table_implication_count": tt.get("implication_count"),
            "truth_table_non_implication_count": tt.get("non_implication_count"),
            "owner": org.get("owner"),
        }
    cyber = parsed.get("experiments/round14_cybernetic/data/results.json")
    cyber_summary: Dict[str, Any] = {"parsed": False}
    if isinstance(cyber, dict):
        tt = cyber.get("truth_table", {})
        cyber_summary = {
            "parsed": True,
            "truth_table_implication_count": tt.get("implication_count"),
            "truth_table_non_implication_count": tt.get("non_implication_count"),
            "owner": cyber.get("owner"),
        }
    return {
        "note": "Committed prior results are parsed as data only with recorded SHA-256; no prior-lane code is imported.",
        "files": items,
        "round14_competitive_hunt_baseline_summary": baseline,
        "round14_org_formalism_summary": org_summary,
        "round14_cybernetic_summary": cyber_summary,
    }


def _state_only_sha256(traj: Dict[str, Any]) -> str:
    return core.sha256_json(traj["state_sequence"])


def build_results() -> Dict[str, Any]:
    checks = Checks()
    prior = load_prior_artifacts()

    # ---- Evaluate all reference models -----------------------------------
    models = cases.all_models()
    evaluations: Dict[str, Dict[str, Any]] = {}
    vectors: Dict[str, Dict[str, bool]] = {}
    for name, model in models.items():
        ev = core.evaluate_model(model)
        evaluations[name] = ev
        vectors[name] = ev["predicate_vector"]
        checks.add(
            f"model.{name}.axioms_satisfied",
            not ev["axiom_violations"],
            ev["axiom_violations"],
        )
        checks.add(f"model.{name}.model_sha256_64", len(ev["model_sha256"]) == 64, ev["model_sha256"])

    # Explicit expected vectors for headline witnesses.
    expected_vectors: Dict[str, Dict[str, bool]] = {
        "endogenous_positive": {
            "PERSIST": True, "REG_INTERNAL": True, "RESTORE": True, "OVERGROWTH_RESIST": True,
            "FLUCT_PERSIST": True, "INTERNAL_FEEDBACK": True, "EXT_CONTROL_PRESENT": False,
            "EXT_CONTROL_REQUIRED": False, "ENDOGENOUS": True, "EXOGENOUS": False,
            "MAINTAIN": True, "PERSIST_ONLY": False, "HOMEOSTATIC_REGULATION": True,
        },
        "persist_only_fixed": {
            "PERSIST": True, "REG_INTERNAL": False, "RESTORE": False, "OVERGROWTH_RESIST": False,
            "FLUCT_PERSIST": False, "INTERNAL_FEEDBACK": False, "EXT_CONTROL_PRESENT": False,
            "EXT_CONTROL_REQUIRED": False, "ENDOGENOUS": False, "EXOGENOUS": False,
            "MAINTAIN": False, "PERSIST_ONLY": True, "HOMEOSTATIC_REGULATION": False,
        },
        "structure_only": {
            "PERSIST": True, "REG_INTERNAL": False, "RESTORE": True, "OVERGROWTH_RESIST": True,
            "FLUCT_PERSIST": True, "INTERNAL_FEEDBACK": False, "EXT_CONTROL_PRESENT": False,
            "EXT_CONTROL_REQUIRED": False, "ENDOGENOUS": False, "EXOGENOUS": False,
            "MAINTAIN": False, "PERSIST_ONLY": False, "HOMEOSTATIC_REGULATION": False,
        },
        "no_sensor": {
            "PERSIST": True, "REG_INTERNAL": True, "RESTORE": True, "OVERGROWTH_RESIST": True,
            "FLUCT_PERSIST": True, "INTERNAL_FEEDBACK": False, "EXT_CONTROL_PRESENT": False,
            "EXT_CONTROL_REQUIRED": False, "ENDOGENOUS": False, "EXOGENOUS": False,
            "MAINTAIN": True, "PERSIST_ONLY": False, "HOMEOSTATIC_REGULATION": False,
        },
        "overgrowth_susceptible": {
            "PERSIST": False, "REG_INTERNAL": True, "RESTORE": False, "OVERGROWTH_RESIST": False,
            "FLUCT_PERSIST": False, "INTERNAL_FEEDBACK": True, "EXT_CONTROL_PRESENT": False,
            "EXT_CONTROL_REQUIRED": False, "ENDOGENOUS": True, "EXOGENOUS": False,
            "MAINTAIN": False, "PERSIST_ONLY": False, "HOMEOSTATIC_REGULATION": False,
        },
        "slow_recovery": {
            "PERSIST": True, "REG_INTERNAL": False, "RESTORE": True, "OVERGROWTH_RESIST": True,
            "FLUCT_PERSIST": False, "INTERNAL_FEEDBACK": False, "EXT_CONTROL_PRESENT": False,
            "EXT_CONTROL_REQUIRED": False, "ENDOGENOUS": False, "EXOGENOUS": False,
            "MAINTAIN": False, "PERSIST_ONLY": False, "HOMEOSTATIC_REGULATION": False,
        },
        "fluct_no_overgrowth": {
            "PERSIST": False, "REG_INTERNAL": False, "RESTORE": False, "OVERGROWTH_RESIST": False,
            "FLUCT_PERSIST": True, "INTERNAL_FEEDBACK": False, "EXT_CONTROL_PRESENT": False,
            "EXT_CONTROL_REQUIRED": False, "ENDOGENOUS": False, "EXOGENOUS": False,
            "MAINTAIN": False, "PERSIST_ONLY": False, "HOMEOSTATIC_REGULATION": False,
        },
        "exogenous_forced": {
            "PERSIST": False, "REG_INTERNAL": False, "RESTORE": False, "OVERGROWTH_RESIST": False,
            "FLUCT_PERSIST": False, "INTERNAL_FEEDBACK": False, "EXT_CONTROL_PRESENT": True,
            "EXT_CONTROL_REQUIRED": True, "ENDOGENOUS": False, "EXOGENOUS": True,
            "MAINTAIN": False, "PERSIST_ONLY": False, "HOMEOSTATIC_REGULATION": False,
        },
        "external_restore": {
            "PERSIST": True, "REG_INTERNAL": True, "RESTORE": False, "OVERGROWTH_RESIST": True,
            "FLUCT_PERSIST": True, "INTERNAL_FEEDBACK": True, "EXT_CONTROL_PRESENT": True,
            "EXT_CONTROL_REQUIRED": True, "ENDOGENOUS": False, "EXOGENOUS": True,
            "MAINTAIN": False, "PERSIST_ONLY": False, "HOMEOSTATIC_REGULATION": False,
        },
        "external_redundant": {
            "PERSIST": True, "REG_INTERNAL": True, "RESTORE": True, "OVERGROWTH_RESIST": True,
            "FLUCT_PERSIST": True, "INTERNAL_FEEDBACK": True, "EXT_CONTROL_PRESENT": True,
            "EXT_CONTROL_REQUIRED": False, "ENDOGENOUS": False, "EXOGENOUS": False,
            "MAINTAIN": True, "PERSIST_ONLY": False, "HOMEOSTATIC_REGULATION": False,
        },
        "relabeled_positive": {
            "PERSIST": True, "REG_INTERNAL": True, "RESTORE": True, "OVERGROWTH_RESIST": True,
            "FLUCT_PERSIST": True, "INTERNAL_FEEDBACK": True, "EXT_CONTROL_PRESENT": False,
            "EXT_CONTROL_REQUIRED": False, "ENDOGENOUS": True, "EXOGENOUS": False,
            "MAINTAIN": True, "PERSIST_ONLY": False, "HOMEOSTATIC_REGULATION": True,
        },
    }
    for name, expected in expected_vectors.items():
        got = vectors[name]
        mismatches = {k: (got.get(k), v) for k, v in expected.items() if got.get(k) != v}
        checks.add(f"model.{name}.expected_vector", not mismatches, mismatches)

    # Specific evidence checks.
    ev_pos = evaluations["endogenous_positive"]
    checks.add(
        "positive.control_table_refusal_signature",
        ev_pos["evidence"]["overgrowth"]["refusal_or_decay_steps"],
        ev_pos["evidence"]["overgrowth"]["refusal_or_decay_steps"],
    )
    checks.add(
        "positive.causal_loop_edges",
        set(ev_pos["evidence"]["causal_graph"]["edges"]) >= {"STRUCT->INTERNAL", "INTERNAL->UPTAKE", "UPTAKE->STRUCT"},
        ev_pos["evidence"]["causal_graph"]["edges"],
    )
    checks.add(
        "positive.restore_return_steps",
        all(t["returned_within_T"] and t["stayed_in_class"] for t in ev_pos["evidence"]["restore_autonomous"]["trials"]),
        [(t["trial_id"], t["steps_to_return"]) for t in ev_pos["evidence"]["restore_autonomous"]["trials"]],
    )
    ev_ext = evaluations["exogenous_forced"]
    checks.add(
        "exogenous_forced.ablation_gained_behaviors",
        set(ev_ext["evidence"]["external_control_ablation"]["gained_with_control"]) >= {"PERSIST", "RESTORE"},
        ev_ext["evidence"]["external_control_ablation"],
    )
    ev_red = evaluations["external_redundant"]
    checks.add(
        "external_redundant.no_required_control",
        ev_red["atoms"]["EXT_CONTROL_PRESENT"] and not ev_red["atoms"]["EXT_CONTROL_REQUIRED"],
        ev_red["evidence"]["external_control_ablation"],
    )
    ev_extr = evaluations["external_restore"]
    checks.add(
        "external_restore.restore_only_with_control",
        (not ev_extr["atoms"]["RESTORE"])
        and ev_extr["atoms"]["EXT_CONTROL_REQUIRED"]
        and "RESTORE" in ev_extr["evidence"]["external_control_ablation"]["gained_with_control"],
        ev_extr["evidence"]["external_control_ablation"],
    )
    # Relabel representation gauge.
    pos_ev = evaluations["endogenous_positive"]
    rel_ev = evaluations["relabeled_positive"]
    checks.add(
        "gauge.relabel.predicate_vector_equal",
        pos_ev["predicate_vector"] == rel_ev["predicate_vector"],
        pos_ev["predicate_vector"],
    )
    pos_persist_seq = pos_ev["evidence"]["persist"]["state_sequence"]
    rel_persist_seq = rel_ev["evidence"]["persist"]["state_sequence"]
    checks.add(
        "gauge.relabel.state_labels_differ",
        pos_persist_seq != rel_persist_seq,
        {"positive": pos_persist_seq, "relabeled": rel_persist_seq},
    )
    checks.add(
        "gauge.relabel.raw_trajectory_hash_differs",
        pos_ev["evidence"]["persist"]["trajectory_sha256"] != rel_ev["evidence"]["persist"]["trajectory_sha256"],
        [pos_ev["evidence"]["persist"]["trajectory_sha256"], rel_ev["evidence"]["persist"]["trajectory_sha256"]],
    )

    # ---- Truth table and headline ledger --------------------------------
    truth_table = core.build_truth_table()
    checks.add("truth_table.models_total", truth_table["models_total"] == 256, truth_table["models_total"])
    checks.add("truth_table.admissible_models", truth_table["admissible_models"] == 142, truth_table["admissible_models"])
    checks.add("truth_table.inadmissible_models", truth_table["inadmissible_models"] == 114, truth_table["inadmissible_models"])
    checks.add("truth_table.implication_count", truth_table["implication_count"] == 21, truth_table["implication_count"])
    checks.add("truth_table.non_implication_count", truth_table["non_implication_count"] == 135, truth_table["non_implication_count"])
    named_implications = [
        ("INTERNAL_FEEDBACK", "REG_INTERNAL"),
        ("ENDOGENOUS", "REG_INTERNAL"),
        ("ENDOGENOUS", "INTERNAL_FEEDBACK"),
        ("MAINTAIN", "PERSIST"),
        ("MAINTAIN", "REG_INTERNAL"),
        ("MAINTAIN", "RESTORE"),
        ("MAINTAIN", "OVERGROWTH_RESIST"),
        ("MAINTAIN", "FLUCT_PERSIST"),
        ("PERSIST_ONLY", "PERSIST"),
        ("HOMEOSTATIC_REGULATION", "MAINTAIN"),
        ("HOMEOSTATIC_REGULATION", "ENDOGENOUS"),
        ("EXOGENOUS", "EXT_CONTROL_PRESENT"),
    ]
    tt_valid_pairs = {(e["lhs"], e["rhs"]) for e in truth_table["implications"]}
    checks.add(
        "truth_table.named_implications_present",
        all(pair in tt_valid_pairs for pair in named_implications),
        [pair for pair in named_implications if pair not in tt_valid_pairs],
    )
    named_non_implications = [
        ("PERSIST", "RESTORE"),
        ("PERSIST", "REG_INTERNAL"),
        ("PERSIST", "MAINTAIN"),
        ("PERSIST", "ENDOGENOUS"),
        ("REG_INTERNAL", "RESTORE"),
        ("REG_INTERNAL", "MAINTAIN"),
        ("REG_INTERNAL", "ENDOGENOUS"),
        ("REG_INTERNAL", "INTERNAL_FEEDBACK"),
        ("RESTORE", "MAINTAIN"),
        ("RESTORE", "REG_INTERNAL"),
        ("OVERGROWTH_RESIST", "FLUCT_PERSIST"),
        ("FLUCT_PERSIST", "OVERGROWTH_RESIST"),
        ("INTERNAL_FEEDBACK", "MAINTAIN"),
        ("INTERNAL_FEEDBACK", "ENDOGENOUS"),
        ("ENDOGENOUS", "MAINTAIN"),
        ("MAINTAIN", "ENDOGENOUS"),
        ("MAINTAIN", "INTERNAL_FEEDBACK"),
        ("EXOGENOUS", "MAINTAIN"),
        ("EXOGENOUS", "RESTORE"),
    ]
    tt_invalid_pairs = {(e["lhs"], e["rhs"]) for e in truth_table["non_implications"]}
    checks.add(
        "truth_table.named_non_implications_present",
        all(pair in tt_invalid_pairs for pair in named_non_implications),
        [pair for pair in named_non_implications if pair not in tt_invalid_pairs],
    )
    coverage = core.headline_coverage(cases.HEADLINE_LEDGER, vectors, truth_table)
    checks.add("headline.invalid_all_covered", coverage["invalid_uncovered"] == 0, coverage["uncovered_invalid"])
    checks.add(
        "headline.invalid_count",
        coverage["invalid_entries"] == 32 and coverage["invalid_covered_by_concrete_model"] == 32,
        {
            "invalid_entries": coverage["invalid_entries"],
            "covered": coverage["invalid_covered_by_concrete_model"],
        },
    )
    checks.add(
        "headline.valid_all_truth_table_valid",
        coverage["valid_entries_not_truth_table_valid"] == 0,
        coverage["valid_entries_not_truth_table_valid"],
    )
    checks.add(
        "headline.valid_no_concrete_violations",
        coverage["valid_entries_with_concrete_violations"] == 0,
        coverage["concrete_violations_valid"],
    )

    # ---- CA gauge and intervention witnesses -----------------------------
    ca_model = cases.ca_gauge_model()
    ca_gauge = core.ca_gauge_cases(ca_model)
    ca_bg_check = core.verify_pure_shift_background(
        int(ca_model["rule"]),
        str(ca_model["background"]["word"]),
        int(ca_model["background"]["shift"]),
        int(ca_model["background"]["phase"]),
        int(ca_model["n"]),
        6,
    )
    expected_ca_rows = [
        "01100101",
        "11001010",
        "10010101",
        "00101011",
        "01010110",
        "10101100",
        "01011001",
    ]
    checks.add("ca.background.pure_shift_verified", ca_bg_check["pure_shift_verified"], ca_bg_check)
    checks.add("ca.background.temporal_period_L_2", ca_bg_check["temporal_period_L"] == 2, ca_bg_check["temporal_period_L"])
    checks.add("ca.rows_expected", ca_gauge["base"]["rows"] == expected_ca_rows, ca_gauge["base"]["rows"])
    checks.add("ca.base.target_all_times", ca_gauge["base"]["target_all_times"], ca_gauge["base"]["target_all_times"])
    checks.add("ca.translation.commutes", ca_gauge["translation"]["all_commute"], ca_gauge["translation"]["records"])
    checks.add(
        "ca.translation.raw_hash_differs",
        ca_gauge["translation"]["all_raw_hashes_differ"],
        [r["shift"] for r in ca_gauge["translation"]["records"]],
    )
    checks.add(
        "ca.translation.normalized_hash_equal",
        ca_gauge["translation"]["all_normalized_equal"],
        ca_gauge["translation"]["records"],
    )
    checks.add(
        "ca.translation.target_invariant",
        ca_gauge["translation"]["all_target_invariant"],
        ca_gauge["translation"]["records"],
    )
    checks.add(
        "ca.temporal_origin.subtrajectory_matches",
        ca_gauge["temporal_origin"]["subtrajectory_matches"],
        ca_gauge["temporal_origin"],
    )
    checks.add(
        "ca.temporal_origin.raw_hash_differs",
        ca_gauge["temporal_origin"]["raw_trajectory_hashes_differ"],
        ca_gauge["temporal_origin"],
    )
    checks.add(
        "ca.temporal_origin.target_invariant",
        ca_gauge["temporal_origin"]["target_class_invariant"],
        ca_gauge["temporal_origin"],
    )
    checks.add(
        "ca.window.verdict_changes",
        ca_gauge["window_sensitivity"]["verdict_changes_with_window"],
        ca_gauge["window_sensitivity"],
    )
    checks.add(
        "ca.window.narrow_fails_some_times",
        bool(ca_gauge["window_sensitivity"]["narrow_failure_times"]),
        ca_gauge["window_sensitivity"]["narrow_failure_times"],
    )
    checks.add(
        "ca.background_phase.raw_defect_sets_differ",
        ca_gauge["background_phase"]["raw_defect_sets_differ"],
        ca_gauge["background_phase"],
    )
    checks.add(
        "ca.background_phase.signature_changes_on_mismatch",
        not ca_gauge["background_phase"]["gap_signature_invariant_under_phase_mismatch"],
        ca_gauge["background_phase"],
    )
    ca_do = core.ca_do_interventions(ca_model)
    checks.add("ca.do_damage.changes_trajectory", ca_do["damage_changes_trajectory"], ca_do["damage_trajectory_sha256"])
    checks.add("ca.do_actuator.changes_trajectory", ca_do["actuator_changes_trajectory"], ca_do["actuator_trajectory_sha256"])
    checks.add(
        "ca.do_damage.rows_differ_from_base",
        ca_do["damage_rows"] != ca_do["base_rows"],
        ca_do["damage_rows"],
    )

    # CA uptake probe.
    ca_uptake_model = cases.ca_uptake_model()
    ca_uptake = core.evaluate_uptake_table(ca_uptake_model)
    checks.add("ca_uptake.evaluated", ca_uptake["evaluated"], ca_uptake)
    checks.add("ca_uptake.reg_internal", ca_uptake["reg_internal"], ca_uptake["witness_pairs"])
    checks.add(
        "ca_uptake.response_table_expected",
        ca_uptake["response_table"] == {
            "internal_marker_off": {"none": 0, "nominal": 1},
            "internal_marker_on": {"none": 0, "nominal": 0},
        },
        ca_uptake["response_table"],
    )

    # ---- Readout / target-class declaration sensitivity ------------------
    sus_model = cases.overgrowth_susceptible()
    coarse_model = json.loads(json.dumps(core.to_jsonable(sus_model)))
    coarse_model["id"] = "M_OVERGROWTH_SUSCEPTIBLE_COARSE_TARGET"
    coarse_model["target_class"] = {"kind": "structure_in", "values": [2, 3]}
    sus_persist = core.evaluate_persist(sus_model)
    coarse_persist = core.evaluate_persist(coarse_model)
    same_states = sus_persist["state_sequence"] == coarse_persist["state_sequence"]
    readout_sensitivity = {
        "model_transition_id": "M_OVERGROWTH_SUSCEPTIBLE vs M_OVERGROWTH_SUSCEPTIBLE_COARSE_TARGET",
        "trajectory_states_identical": same_states,
        "state_sequence_sha256_fine": core.sha256_json(sus_persist["state_sequence"]),
        "state_sequence_sha256_coarse": core.sha256_json(coarse_persist["state_sequence"]),
        "fine_target_class": sus_model["target_class"],
        "coarse_target_class": coarse_model["target_class"],
        "fine_persist": sus_persist["truth"],
        "coarse_persist": coarse_persist["truth"],
        "state_sequence": sus_persist["state_sequence"],
        "verdict_changes_with_readout": (sus_persist["truth"] != coarse_persist["truth"]),
    }
    checks.add("gauge.readout.same_exact_trajectory", same_states, readout_sensitivity)
    checks.add(
        "gauge.readout.fine_false_coarse_true",
        (not sus_persist["truth"]) and coarse_persist["truth"],
        readout_sensitivity,
    )

    # ---- Gauge sensitivity finite: positive fine vs coarse target is trivial
    # (positive stays in target), so use the overgrowth-susceptible witness above.
    gauge_witnesses = {
        "ca_ring_witness": {
            "model_id": ca_model["id"],
            "rule": ca_model["rule"],
            "n": ca_model["n"],
            "background": ca_model["background"],
            "initial_word": ca_model["initial_word"],
            "pure_shift_check": ca_bg_check,
            "background_observed_rows": ca_gauge["base"]["observations"],
            "rows": ca_gauge["base"]["rows"],
            "trajectory_sha256": ca_gauge["base"]["trajectory_sha256"],
            "normalized_rotation_trajectory_sha256": ca_gauge["base"]["normalized_rotation_trajectory_sha256"],
            "target_all_times": ca_gauge["base"]["target_all_times"],
            "translation": ca_gauge["translation"],
            "temporal_origin": ca_gauge["temporal_origin"],
            "window_sensitivity": ca_gauge["window_sensitivity"],
            "background_phase": ca_gauge["background_phase"],
            "do_interventions": ca_do,
        },
        "readout_target_class_sensitivity": readout_sensitivity,
        "representation_relabel": {
            "model_a": "M_ENDO_POS",
            "model_b": "M_ENDO_POS_RELABELED",
            "predicate_vector_equal": pos_ev["predicate_vector"] == rel_ev["predicate_vector"],
            "positive_persist_states": pos_persist_seq,
            "relabeled_persist_states": rel_persist_seq,
            "state_labels_differ": pos_persist_seq != rel_persist_seq,
            "raw_trajectory_hashes_differ": (
                pos_ev["evidence"]["persist"]["trajectory_sha256"]
                != rel_ev["evidence"]["persist"]["trajectory_sha256"]
            ),
        },
        "gauge_scope_statement": (
            "Translation and temporal-origin invariance are certified for the declared CA witness; "
            "the same exact trajectory changes verdict under declared window/readout/background-phase changes; "
            "internal-memory relabeling leaves the predicate vector invariant while raw state strings change. "
            "No readout-free or representation-free structure is claimed."
        ),
    }

    # ---- CA uptake model record ------------------------------------------
    ca_uptake_record = {
        "model": core.to_jsonable({k: v for k, v in ca_uptake_model.items() if not str(k).startswith("_")}),
        "evaluation": ca_uptake,
    }

    # ---- Prior artifact provenance ---------------------------------------
    for item in prior["files"]:
        checks.add(f"provenance.{Path(item['path']).parts[1]}.exists", item.get("exists", False), item["path"])
        if item.get("exists"):
            actual = hashlib.sha256((ROOT / item["path"]).read_bytes()).hexdigest()
            checks.add(f"provenance.{Path(item['path']).parts[1]}.sha256", actual == item["sha256"], actual)
    baseline = prior["round14_competitive_hunt_baseline_summary"]
    checks.add("provenance.round14_baseline_parsed", baseline.get("parsed", False), baseline.get("parsed"))
    if baseline.get("parsed"):
        checks.add(
            "provenance.round14_background_general_cycle",
            baseline["background_words"] == ["1000", "1101", "0010", "0111"]
            and baseline["background_spatial_period_p"] == 4
            and baseline["background_temporal_period_L"] == 4
            and baseline["background_pure_shift_applicable"] is False
            and baseline["background_pure_shift_s"] is None,
            baseline["background_words"],
        )
        checks.add(
            "provenance.round14_growth_255_255",
            baseline["resource_growth_success_total"] == 255
            and baseline["resource_growth_safe_anchors_total"] == 255,
            {
                "success": baseline["resource_growth_success_total"],
                "safe": baseline["resource_growth_safe_anchors_total"],
            },
        )
        checks.add(
            "provenance.round14_named_classes_14",
            baseline["named_class_count"] == 14,
            baseline["named_class_count"],
        )
        checks.add(
            "provenance.round14_sustained_all_M",
            baseline["sustained_all_M"]["ok"] is True
            and baseline["sustained_all_M"]["rounds_completed"] == 4
            and baseline["sustained_all_M"]["cell_step_cost"] == 12400,
            baseline["sustained_all_M"],
        )
    org_sum = prior["round14_org_formalism_summary"]
    checks.add("provenance.round14_org_formalism_parsed", org_sum.get("parsed", False), org_sum)
    cyber_sum = prior["round14_cybernetic_summary"]
    checks.add("provenance.round14_cybernetic_parsed", cyber_sum.get("parsed", False), cyber_sum)
    if cyber_sum.get("parsed"):
        checks.add(
            "provenance.round14_cybernetic_truth_table_counts",
            cyber_sum.get("truth_table_implication_count") == 54
            and cyber_sum.get("truth_table_non_implication_count") == 366,
            cyber_sum,
        )

    checks_dict = checks.to_dict()
    results: Dict[str, Any] = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "evidence_type": "exact integer/Boolean/finite-set arithmetic and SHA-256 over deterministic ASCII JSON; no floating point, RNG, wall clock or unordered iteration",
        "status_labels": ["proved", "independently reproduced", "numerically supported", "conjectural", "refuted"],
        "conventions": core.CONVENTIONS,
        "caps": CAPS,
        "axiom_census": axiom_census(),
        "formalism": formalism_summary(models["endogenous_positive"]),
        "prior_artifact_provenance": prior,
        "reference_model_evaluations": evaluations,
        "truth_table": truth_table,
        "headline_coverage": coverage,
        "gauge_witnesses": gauge_witnesses,
        "ca_uptake_probe": ca_uptake_record,
        "checks": checks_dict,
    }
    checks_final = checks_dict
    results["summary"] = {
        "base_atoms": len(core.BASE_ATOMS),
        "derived_predicates": len(core.DERIVED_PREDICATES),
        "all_predicates": len(core.ALL_PREDICATES),
        "reference_models": len(evaluations),
        "concrete_axiom_violations": sum(len(e["axiom_violations"]) for e in evaluations.values()),
        "truth_table_models_total": truth_table["models_total"],
        "truth_table_admissible_models": truth_table["admissible_models"],
        "truth_table_implications": truth_table["implication_count"],
        "truth_table_non_implications": truth_table["non_implication_count"],
        "headline_entries": coverage["ledger_entries"],
        "headline_valid_entries": coverage["valid_entries"],
        "headline_invalid_entries": coverage["invalid_entries"],
        "headline_invalid_covered_by_concrete_model": coverage["invalid_covered_by_concrete_model"],
        "headline_valid_with_concrete_violation": coverage["valid_entries_with_concrete_violations"],
        "checks_total": checks_final["total"],
        "checks_failures": checks_final["failures"],
        "all_checks_passed": checks_final["all_passed"],
        "notable_results": {
            "positive_endogenous_model": "M_ENDO_POS: PERSIST, REG_INTERNAL, RESTORE, OVERGROWTH_RESIST, FLUCT_PERSIST, INTERNAL_FEEDBACK all true; ENDOGENOUS and HOMEOSTATIC_REGULATION true; zero axiom violations",
            "persistence_only_witness": "M_PERSIST_FIXED: PERSIST_ONLY true; REG_INTERNAL/RESTORE/OVERGROWTH_RESIST/FLUCT_PERSIST false",
            "structure_only_witness": "M_STRUCTURE_ONLY: PERSIST/RESTORE/OVERGROWTH_RESIST/FLUCT_PERSIST true but REG_INTERNAL=false and INTERNAL_FEEDBACK=false -> MAINTAIN false",
            "open_loop_internal_witness": "M_NO_SENSOR: MAINTAIN true but INTERNAL_FEEDBACK false -> ENDOGENOUS false (MAINTAIN does not imply ENDOGENOUS)",
            "endogenous_without_homeostasis_witness": "M_OVERGROWTH_SUSCEPTIBLE: ENDOGENOUS true, REG_INTERNAL true, INTERNAL_FEEDBACK true, MAINTAIN false",
            "exogenous_forced_witness": "M_EXOGENOUS_FORCED: EXOGENOUS true, PERSIST false autonomously; external control ablation gains PERSIST and RESTORE",
            "exogenous_with_internal_feedback_witness": "M_EXTERNAL_RESTORE: EXOGENOUS true, REG_INTERNAL and INTERNAL_FEEDBACK true, RESTORE false autonomously",
            "redundant_control_gap_witness": "M_EXTERNAL_REDUNDANT: MAINTAIN true, EXT_CONTROL_PRESENT true, EXT_CONTROL_REQUIRED false -> ENDOGENOUS false and EXOGENOUS false",
            "ca_gauge_witness": "CA_RULE170_BG01_W8: translation/temporal-origin invariance, window/background-phase sensitivity, exact do() cell interventions",
            "ca_uptake_witness": "CA_RULE54_UPTAKE_W7: supply response at test cell 1 is uptake(off)=+1 vs refuse(on)=0 under Rule 54, exact Rule-54 ring N=7",
        },
    }
    results["limitations"] = [
        "This is a scoping/formalism milestone (Stage A): no CA closure theorem, no CA endogenous thermostat existence claim and no biological-agency/life claim is made.",
        "All predicate values are finite-cap evidence relative to declared models, schedules, readouts, target classes and caps; bounded scans never prove unbounded/asymptotic/absolute properties.",
        "The finite_control schemas are synthetic reference schemas; constructing an endogenous homeostatic thermostat in Rule-54 (or another declared ECA rule/background) is left to Stage-A discovery lanes A2/A3/A6 and Stage-B mechanism lanes.",
        "The CA causal feedback graph is not computed for eca_ring models here; INTERNAL_FEEDBACK is evaluated only on finite_control models (declared unavailable for CA in this lane).",
        "External control is defined as declared schedule events writing organization state outside the microscopic rule; environment supply/damage schedules are exogenous disturbances, not control. A redundant external control event present but not required yields ENDOGENOUS=false and EXOGENOUS=false (explicit gap witness).",
        "Target class, readout, observation window, background phase, translation/temporal-origin gauge and internal-memory relabeling are declared representation choices; witnesses show both invariance and sensitivity. No readout-free or representation-free homeostatic property is claimed.",
        "Truth-table implications are exact over the 8 base atoms filtered by the declared definitional axioms; they do not rule out operational dependencies beyond those truth functions (those are tested separately on the concrete model suite).",
        "Prior Round-14 artifacts are parsed read-only as data with recorded SHA-256; this lane does not independently re-run the Rule-54 baseline experiments.",
    ]
    results["next_step"] = (
        "Stage-A/B lanes can reuse core.py schemas/evaluators for Rule-54 and panel candidate witnesses: declare the model schema, schedules, target class/gauge/readout, "
        "exact trajectories/hashes, uptake response table, causal graph, external-control ablation and finite caps. Any endogenous CA thermostat claim must supply exact "
        "witnesses for REG_INTERNAL, RESTORE, OVERGROWTH_RESIST, FLUCT_PERSIST, INTERNAL_FEEDBACK and no external control, or an explicit bounded obstruction."
    )
    return core.to_jsonable(results)


def _sha256_file(rel: str) -> str:
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def write_outputs() -> Dict[str, Any]:
    results = build_results()
    results_path = LANE_DIR / "data" / "results.json"
    results_path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(results, indent=2, sort_keys=True, ensure_ascii=True) + "\n"
    results_path.write_text(text, encoding="utf-8")
    raw = results_path.read_bytes()
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "results_file": "data/results.json",
        "results_sha256": hashlib.sha256(raw).hexdigest(),
        "results_bytes": len(raw),
        "parameters": CAPS,
        "source_sha256": {rel: _sha256_file(rel) for rel in SOURCE_FILES},
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True, ensure_ascii=True) + "\n",
        encoding="utf-8",
    )
    return manifest


if __name__ == "__main__":
    manifest_out = write_outputs()
    print(
        json.dumps(
            {
                "lane": manifest_out["lane"],
                "results_sha256": manifest_out["results_sha256"],
                "results_bytes": manifest_out["results_bytes"],
            },
            sort_keys=True,
        )
    )
