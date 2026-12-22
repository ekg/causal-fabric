"""Synthetic exact cases for Round-14 lane A1 (``org_formalism``).

Every case is a finite exact computation inside declared caps.  The cases:

* exercise every declared closure modality and outcome class of ``Phi``;
* separate algebraic closure from dynamical/spacetime realization, including
  exact Rule-0 (unrealizable), Rule-90 (replication), Rule-184 (car) and Rule-232
  (all-ones homogeneous maintenance) witnesses;
* produce concrete counterexamples for every invalid headline implication of the
  predicate truth table;
* exercise recruitment uptake, reproduction-with-heritable-variation and
  gauge/readout/window/decomposition sensitivity.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import core

DEFAULT_BG_ZERO = {"word": "0", "shift": 0, "phase": 0}
DEFAULT_WINDOW = {"mode": "full"}


def make_witness(
    rule: int,
    geometry: str,
    n: int,
    initial_word: str,
    horizon: int,
    background: Optional[Dict[str, Any]] = None,
    observation_window: Optional[Dict[str, Any]] = None,
    event_certificate: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    witness: Dict[str, Any] = {
        "rule": int(rule),
        "geometry": geometry,
        "n": int(n),
        "background": dict(background or DEFAULT_BG_ZERO),
        "initial_word": initial_word,
        "horizon": int(horizon),
        "observation_window": dict(observation_window or DEFAULT_WINDOW),
    }
    if event_certificate is not None:
        witness["event_certificate"] = event_certificate
    return core.attach_witness_hashes(witness)


def observations_for(witness: Dict[str, Any], window: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    ev = core.evolve_witness(witness)
    return core.observations_from_evolution(ev, window or witness.get("observation_window", DEFAULT_WINDOW))


# ---------------------------------------------------------------------------
# Algebraic closure cases (every modality / outcome class)
# ---------------------------------------------------------------------------


def strong_closure_state() -> Dict[str, Any]:
    species = {
        "a": {"width": 1},
        "b": {"width": 1},
        "c": {"width": 2},
    }
    table = {
        ("a", "a"): ("a",),
        ("a", "b"): ("c",),
        ("b", "a"): ("b",),
        ("b", "b"): ("a",),
        ("a", "c"): ("a",),
        ("c", "a"): ("c",),
        ("b", "c"): ("b",),
        ("c", "b"): ("a",),
        ("c", "c"): (),
    }
    return {
        "species": {k: dict(species[k]) for k in ("a", "b")},
        "registry": species,
        "reaction_table": table,
        "collision_arity": 2,
        "collision_mode": "all_keys",
        "declared_keys": [],
        "caps": {"max_species_width": 2, "max_species": 4, "max_products_per_reaction": 2},
        "round": 0,
        "provenance": [],
    }


def closure_cases() -> Dict[str, Any]:
    cases: Dict[str, Any] = {}

    # (1) strong closure: emergent c discovered in round 1, fixed in round 2.
    state = strong_closure_state()
    report = core.phi_iterate(state, max_rounds=5)
    report_repeat = core.phi_iterate(state, max_rounds=5)
    cases["strong_closure"] = {
        "orbit": core.orbit_report_to_json(report),
        "modalities": report["modalities"],
        "repeat_deterministic": (
            report["deterministic_state_hashes"] == report_repeat["deterministic_state_hashes"]
            and report["final_species"] == report_repeat["final_species"]
            and core.language_state_hash(report["final_state"]) == core.language_state_hash(report_repeat["final_state"])
        ),
        "expected_verdict": "strong_closure",
        "expected_final_species": ["a", "b", "c"],
        "expected_new_species_round1": ["c"],
    }

    # (2) weak closure / round fixed point with unresolved outcomes.
    state_weak = {
        "species": {"a": {"width": 1}, "b": {"width": 1}},
        "registry": {"a": {"width": 1}, "b": {"width": 1}},
        "reaction_table": {
            ("a", "a"): {"kind": "unresolved", "reason": "undeclared_pair"},
            ("a", "b"): ("a",),
            ("b", "a"): ("b",),
            ("b", "b"): {"kind": "unresolved", "reason": "undeclared_pair"},
        },
        "collision_arity": 2,
        "collision_mode": "all_keys",
        "declared_keys": [],
        "caps": {"max_species_width": 1, "max_species": 4, "max_products_per_reaction": 2},
        "round": 0,
        "provenance": [],
    }
    report_weak = core.phi_iterate(state_weak, max_rounds=4)
    cases["weak_closure_unresolved"] = {
        "orbit": core.orbit_report_to_json(report_weak),
        "modalities": report_weak["modalities"],
        "expected_verdict": "weak_closure_unresolved",
    }

    # (3) cap escape: product width exceeds the declared width cap.
    state_cap = {
        "species": {"a": {"width": 1}},
        "registry": {"a": {"width": 1}, "z": {"width": 3}},
        "reaction_table": {("a",): ("z",)},
        "collision_arity": 1,
        "collision_mode": "all_keys",
        "declared_keys": [],
        "caps": {"max_species_width": 2, "max_species": 4, "max_products_per_reaction": 2},
        "round": 0,
        "provenance": [],
    }
    report_cap = core.phi_iterate(state_cap, max_rounds=4)
    cases["cap_escape"] = {
        "orbit": core.orbit_report_to_json(report_cap),
        "modalities": report_cap["modalities"],
        "expected_verdict": "cap_escape_non_closure",
    }

    # (4) foreign product outside declared vocabulary.
    state_foreign = {
        "species": {"a": {"width": 1}},
        "registry": {"a": {"width": 1}},
        "reaction_table": {("a",): ("q",)},
        "collision_arity": 1,
        "collision_mode": "all_keys",
        "declared_keys": [],
        "caps": {"max_species_width": 2, "max_species": 4, "max_products_per_reaction": 2},
        "round": 0,
        "provenance": [],
    }
    report_foreign = core.phi_iterate(state_foreign, max_rounds=4)
    cases["foreign"] = {
        "orbit": core.orbit_report_to_json(report_foreign),
        "modalities": report_foreign["modalities"],
        "expected_verdict": "foreign_non_closure",
    }

    # (5) hierarchy bounded by max_rounds (no fixed point inside cap).
    registry_h = {f"s{i}": {"width": i} for i in range(1, 5)}
    table_h = {
        ("s1", "s1"): ("s2",),
        ("s1", "s2"): ("s3",),
        ("s1", "s3"): ("s4",),
    }
    state_h = {
        "species": {"s1": {"width": 1}},
        "registry": registry_h,
        "reaction_table": table_h,
        "collision_arity": 2,
        "collision_mode": "declared_keys",
        "declared_keys": list(table_h.keys()),
        "caps": {"max_species_width": 8, "max_species": 8, "max_products_per_reaction": 2},
        "round": 0,
        "provenance": [],
    }
    report_h = core.phi_iterate(state_h, max_rounds=2)
    cases["hierarchy_bounded"] = {
        "orbit": core.orbit_report_to_json(report_h),
        "modalities": report_h["modalities"],
        "expected_verdict": "hierarchy_bounded",
        "expected_orbit_species": [["s1"], ["s1", "s2"], ["s1", "s2", "s3"]],
    }

    # (6) vacuous: empty species language.
    state_vac = {
        "species": {},
        "registry": {},
        "reaction_table": {},
        "collision_arity": 2,
        "collision_mode": "all_keys",
        "declared_keys": [],
        "caps": {"max_species_width": 2, "max_species": 4, "max_products_per_reaction": 2},
        "round": 0,
        "provenance": [],
    }
    report_vac = core.phi_iterate(state_vac, max_rounds=2)
    cases["vacuous"] = {
        "orbit": core.orbit_report_to_json(report_vac),
        "modalities": report_vac["modalities"],
        "expected_verdict": "vacuous",
    }

    # (7) declared realize hook: algebraic default vs explicit realizability filter.
    state_realize = {
        "species": {"a": {"width": 1}},
        "registry": {"a": {"width": 1}, "b": {"width": 1}},
        "reaction_table": {("a",): ("b",)},
        "collision_arity": 1,
        "collision_mode": "declared_keys",
        "declared_keys": [("a",)],
        "caps": {"max_species_width": 1, "max_species": 4, "max_products_per_reaction": 2},
        "round": 0,
        "provenance": [],
    }
    report_default = core.phi_iterate(state_realize, max_rounds=3)
    report_filtered = core.phi_iterate(
        state_realize, max_rounds=3, realize_hook=lambda sid: sid != "b"
    )
    cases["realize_hook_separation"] = {
        "default_orbit": core.orbit_report_to_json(report_default),
        "filtered_orbit": core.orbit_report_to_json(report_filtered),
        "default_verdict": report_default["modalities"]["closure_verdict"],
        "filtered_verdict": report_filtered["modalities"]["closure_verdict"],
        "default_final_species": report_default["final_species"],
        "filtered_final_species": report_filtered["final_species"],
        "filtered_realize_rejected": report_filtered["steps"][-1]["phase_records"]["realize"],
    }

    # Outcome class vocabulary used across the cases.
    seen_classes = set()
    for case in cases.values():
        for orbit_key in ("orbit", "default_orbit", "filtered_orbit"):
            orbit = case.get(orbit_key)
            if not orbit:
                continue
            for rnd in orbit["rounds"]:
                seen_classes.update(rnd["outcome_counts"].keys())
    cases["outcome_class_vocabulary"] = {
        "declared_outcome_classes": list(core.OUTCOME_CLASSES),
        "observed_in_cases": sorted(seen_classes),
        "all_observed_in_declared_vocabulary": seen_classes.issubset(set(core.OUTCOME_CLASSES)),
    }
    return cases


# ---------------------------------------------------------------------------
# Dynamical closure witnesses and reaction-realization relation
# ---------------------------------------------------------------------------


def rule90_duplication_case() -> Dict[str, Any]:
    witness = make_witness(
        rule=90,
        geometry="line",
        n=9,
        initial_word="000010000",
        horizon=1,
        background=DEFAULT_BG_ZERO,
        event_certificate={
            "method": "event_interface_checkpoints",
            "events": [
                {"t": 1, "kind": "split", "description": "single X defect at anchor 4 yields two X defects at anchors 3 and 5"}
            ],
            "checkpoints": [
                {"t": 0, "row_word": "000010000"},
                {"t": 1, "row_word": "000101000"},
            ],
        },
    )
    verification = core.verify_witness(witness)
    reaction = {"id": "r90_x_to_2x", "reactants": ["X"], "products": ["X", "X"]}
    embeddings = {"X": (0,)}
    mapping = {
        "reaction_id": "r90_x_to_2x",
        "reactant_placements": [{"species": "X", "anchor": 4}],
        "decode_species": ["X"],
        "anchor_range": {"lo": 0, "hi": 8},
        "observation_window": {"mode": "full"},
        "time": 1,
        "max_solutions": 100,
    }
    realization = core.verify_reaction_realization(
        witness, reaction, mapping, embeddings, ["X"]
    )
    bg_check = core.verify_pure_shift_background(90, "0", 0, 0, "line", 9, 2)
    return {
        "witness": witness,
        "rows": verification["evolution"]["rows"],
        "verification": {
            "verified": verification["verified"],
            "hash_checks": verification["hash_checks"],
            "event_certificate": verification["event_certificate"],
            "initial_sha256": verification["evolution"]["initial_sha256"],
            "final_sha256": verification["evolution"]["final_sha256"],
            "trajectory_sha256": verification["evolution"]["trajectory_sha256"],
        },
        "background_check": bg_check,
        "reaction": reaction,
        "embeddings": embeddings,
        "mapping": mapping,
        "realization": realization,
        "expected_rows": ["000010000", "000101000"],
        "rows_match_expected": verification["evolution"]["rows"] == ["000010000", "000101000"],
    }


def rule184_car_case() -> Dict[str, Any]:
    n = 16
    initial = "1000000000000000"
    horizon = 8
    predicted_rows = [core.rotate_word(initial, t) for t in range(horizon + 1)]
    event_cert = {
        "method": "event_interface_checkpoints",
        "events": [
            {"t": t, "kind": "car_move_right", "description": "single Rule-184 car moves right by one cell"}
            for t in range(horizon)
        ],
        "checkpoints": [{"t": t, "row_word": predicted_rows[t]} for t in range(horizon + 1)],
    }
    witness = make_witness(
        rule=184,
        geometry="ring",
        n=n,
        initial_word=initial,
        horizon=horizon,
        background=DEFAULT_BG_ZERO,
        event_certificate=event_cert,
    )
    verification = core.verify_witness(witness)
    reaction = {"id": "r184_car_persist", "reactants": ["CAR"], "products": ["CAR"]}
    embeddings = {"CAR": (0,)}
    mapping = {
        "reaction_id": "r184_car_persist",
        "reactant_placements": [{"species": "CAR", "anchor": 0}],
        "decode_species": ["CAR"],
        "anchor_range": {"lo": 0, "hi": n - 1},
        "observation_window": {"mode": "full"},
        "time": horizon,
        "max_solutions": 100,
    }
    realization = core.verify_reaction_realization(
        witness, reaction, mapping, embeddings, ["CAR"]
    )
    # Perturbation / damage witnesses: remove the car (flip cell 0) and add a second car at cell 8.
    witnesses_by_id = {}
    records_perturb = []
    records_damage = []
    patterns = [
        {"id": "flip_car_cell_0", "perturbed_cells": [0]},
        {"id": "add_car_cell_8", "perturbed_cells": [8]},
    ]
    for pattern in patterns:
        bits = [1 if ch == "1" else 0 for ch in initial]
        for cell in pattern["perturbed_cells"]:
            bits[cell] ^= 1
        pert_word = "".join(str(b) for b in bits)
        pert_witness = make_witness(
            rule=184, geometry="ring", n=n, initial_word=pert_word, horizon=horizon
        )
        ev = core.evolve_witness(pert_witness)
        obs = core.observations_from_evolution(ev, {"mode": "full"})
        entry = {
            "id": pattern["id"],
            "initial_word": pert_word,
            "rows": ev["rows"],
            "row_one_counts": [r.count("1") for r in ev["rows"]],
            "trajectory_sha256": ev["trajectory_sha256"],
            "modeled_witness": pert_witness,
            "observations": obs,
            "row_canonical_rotations_all_single_one": all(
                r.count("1") == 1 for r in ev["rows"]
            ),
        }
        witnesses_by_id[pattern["id"]] = entry
        records_perturb.append(
            {"id": pattern["id"], "witness": pert_witness, "observations": obs}
        )
        records_damage.append(
            {"id": pattern["id"], "witness": pert_witness, "observations": obs}
        )
    base_org = {
        "id": "rule184_car_org",
        "structures": ["CAR"],
        "reactions": [reaction],
        "organization_class": {"kind": "ones_count_equals", "value": 1},
        "repair_target_class": {"kind": "ones_count_equals", "value": 1},
        "caps": {
            "persist_horizon": horizon,
            "recover_horizon": horizon,
            "recover_T": horizon,
            "repair_horizon": horizon,
            "repair_T": horizon,
        },
        "environment": {"resources": [], "boundary": "ring"},
        "gauge": ["translation_mod_16", "temporal_shift", "background_phase"],
        "readout": "ones_count_over_full_ring",
        "perturbations": patterns,
        "damages": patterns,
        "language": {
            "species": {"CAR": {"width": 1}},
            "registry": {"CAR": {"width": 1}},
            "reaction_table": {("CAR",): ("CAR",)},
            "collision_arity": 1,
            "collision_mode": "all_keys",
            "declared_keys": [],
            "caps": {"max_species_width": 1, "max_species": 2, "max_products_per_reaction": 1},
            "round": 0,
            "provenance": [],
        },
    }
    evidence = {
        "base_witness": witness,
        "observations": core.observations_from_evolution(verification["evolution"], {"mode": "full"}),
        "realization_records": [realization],
        "perturbation_records": records_perturb,
        "damage_records": records_damage,
    }
    return {
        "org": base_org,
        "evidence": evidence,
        "witness": witness,
        "verification": verification,
        "realization": realization,
        "perturbation_witnesses": witnesses_by_id,
        "predicate_evaluation": core.evaluate_organization_predicates(base_org, evidence, max_rounds=4),
    }


def rule0_failure_case() -> Dict[str, Any]:
    witness = make_witness(
        rule=0,
        geometry="line",
        n=9,
        initial_word="000010000",
        horizon=1,
        background=DEFAULT_BG_ZERO,
    )
    verification = core.verify_witness(witness)
    reaction = {"id": "r0_x_to_x", "reactants": ["X"], "products": ["X"]}
    embeddings = {"X": (0,)}
    mapping = {
        "reaction_id": "r0_x_to_x",
        "reactant_placements": [{"species": "X", "anchor": 4}],
        "decode_species": ["X"],
        "anchor_range": {"lo": 0, "hi": 8},
        "observation_window": {"mode": "full"},
        "time": 1,
    }
    realization = core.verify_reaction_realization(
        witness, reaction, mapping, embeddings, ["X"]
    )
    org = {
        "id": "alg_only_rule0_org",
        "structures": ["X"],
        "reactions": [reaction],
        "organization_class": {"kind": "ones_count_equals", "value": 1},
        "repair_target_class": {"kind": "ones_count_equals", "value": 1},
        "caps": {"persist_horizon": 1, "recover_horizon": 1, "recover_T": 1, "repair_horizon": 1, "repair_T": 1},
        "environment": {"resources": [], "boundary": "line_zero_padded"},
        "gauge": ["translation", "temporal_shift"],
        "readout": "ones_count",
        "perturbations": [],
        "damages": [],
        "language": {
            "species": {"X": {"width": 1}},
            "registry": {"X": {"width": 1}},
            "reaction_table": {("X",): ("X",)},
            "collision_arity": 1,
            "collision_mode": "all_keys",
            "declared_keys": [],
            "caps": {"max_species_width": 1, "max_species": 2, "max_products_per_reaction": 1},
            "round": 0,
            "provenance": [],
        },
    }
    evidence = {"realization_records": [realization]}
    return {
        "org": org,
        "evidence": evidence,
        "witness": witness,
        "verification": verification,
        "realization": realization,
        "predicate_evaluation": core.evaluate_organization_predicates(org, evidence, max_rounds=3),
    }


def rule232_pair_witnesses() -> Dict[str, Any]:
    """Local realization of (U,U)->(U,U) plus static PAIR structure witness."""
    witness_uu = make_witness(
        rule=232,
        geometry="line",
        n=5,
        initial_word="00011",
        horizon=1,
        background=DEFAULT_BG_ZERO,
    )
    reaction_uu = {"id": "r232_uu", "reactants": ["U", "U"], "products": ["U", "U"]}
    embeddings_u = {"U": (0,)}
    mapping_uu = {
        "reaction_id": "r232_uu",
        "reactant_placements": [
            {"species": "U", "anchor": 3},
            {"species": "U", "anchor": 4},
        ],
        "decode_species": ["U"],
        "anchor_range": {"lo": 0, "hi": 4},
        "observation_window": {"mode": "full"},
        "time": 1,
    }
    realization_uu = core.verify_reaction_realization(
        witness_uu, reaction_uu, mapping_uu, embeddings_u, ["U"]
    )
    # Static PAIR structure witness using the same line row at t=0.
    witness_pair = make_witness(
        rule=232,
        geometry="line",
        n=5,
        initial_word="00011",
        horizon=0,
        background=DEFAULT_BG_ZERO,
    )
    embeddings_pair = {"PAIR": (0, 1)}
    pair_structure = core.verify_structure_realization(
        witness_pair,
        "PAIR",
        embeddings_pair,
        {"lo": 0, "hi": 4},
        time=0,
        observation_window={"mode": "full"},
    )
    return {
        "witness_uu": witness_uu,
        "reaction_uu": reaction_uu,
        "embeddings_u": embeddings_u,
        "mapping_uu": mapping_uu,
        "realization_uu": realization_uu,
        "witness_pair": witness_pair,
        "embeddings_pair": embeddings_pair,
        "pair_structure": pair_structure,
    }


def real_without_alg_case(pair_case: Dict[str, Any]) -> Dict[str, Any]:
    dupl = rule90_duplication_case()
    org = {
        "id": "real_without_alg_org",
        "structures": ["X", "PAIR"],
        "reactions": [dupl["reaction"]],
        "organization_class": {"kind": "ones_count_equals", "value": 1},
        "repair_target_class": {"kind": "ones_count_equals", "value": 1},
        "caps": {},
        "environment": {"resources": [], "boundary": "declared"},
        "gauge": ["translation", "temporal_shift"],
        "readout": "declared",
        "perturbations": [],
        "damages": [],
        "language": {
            "species": {"X": {"width": 1}},
            "registry": {"X": {"width": 1}},
            "reaction_table": {("X",): ("X", "X")},
            "collision_arity": 1,
            "collision_mode": "all_keys",
            "declared_keys": [],
            "caps": {"max_species_width": 1, "max_species": 2, "max_products_per_reaction": 2},
            "round": 0,
            "provenance": [],
        },
    }
    evidence = {
        "realization_records": [dupl["realization"]],
        "structure_records": [pair_case["pair_structure"]],
    }
    return {
        "org": org,
        "evidence": evidence,
        "predicate_evaluation": core.evaluate_organization_predicates(org, evidence, max_rounds=3),
    }


# ---------------------------------------------------------------------------
# Rule-232 all-ones homogeneous organization variants
# ---------------------------------------------------------------------------


def _ones_base_assets() -> Dict[str, Any]:
    n = 16
    bg = {"word": "1", "shift": 0, "phase": 0}
    base_witness = make_witness(
        rule=232,
        geometry="ring",
        n=n,
        initial_word="1" * n,
        horizon=4,
        background=bg,
        event_certificate={
            "method": "event_interface_checkpoints",
            "events": [
                {"t": 0, "kind": "uniform_ones_persist", "description": "all-ones row persists under Rule 232"}
            ],
            "checkpoints": [
                {"t": 0, "row_word": "1" * n},
                {"t": 4, "row_word": "1" * n},
            ],
        },
    )
    base_ev = core.evolve_witness(base_witness)
    base_obs = core.observations_from_evolution(base_ev, {"mode": "full"})
    patterns = {
        "flip_cell_0": {
            "id": "flip_cell_0",
            "perturbed_cells": [0],
            "initial_word": "0" + "1" * (n - 1),
        },
        "pair_holes_0_1": {
            "id": "pair_holes_0_1",
            "perturbed_cells": [0, 1],
            "initial_word": "00" + "1" * (n - 2),
        },
    }
    assets = {
        "n": n,
        "background": bg,
        "base_witness": base_witness,
        "base_observations": base_obs,
        "patterns": patterns,
        "pattern_witnesses": {},
    }
    for pid, pattern in patterns.items():
        w = make_witness(
            rule=232,
            geometry="ring",
            n=n,
            initial_word=pattern["initial_word"],
            horizon=4,
            background=bg,
        )
        ev = core.evolve_witness(w)
        assets["pattern_witnesses"][pid] = {
            "witness": w,
            "observations": core.observations_from_evolution(ev, {"mode": "full"}),
            "rows": ev["rows"],
            "row_one_counts": [r.count("1") for r in ev["rows"]],
            "trajectory_sha256": ev["trajectory_sha256"],
        }
    # Local realization witness for (U,U)->(U,U) from rule232_pair_witnesses.
    return assets


def _ones_org(
    org_id: str,
    perturbations: Sequence[Dict[str, Any]],
    damages: Sequence[Dict[str, Any]],
    language_table: Optional[Dict[Tuple[str, ...], Any]] = None,
) -> Dict[str, Any]:
    if language_table is None:
        language_table = {("U", "U"): ("U", "U")}
    return {
        "id": org_id,
        "structures": ["U"],
        "reactions": [
            {"id": "r232_uu", "reactants": ["U", "U"], "products": ["U", "U"]}
        ],
        "language": {
            "species": {"U": {"width": 1}},
            "registry": {"U": {"width": 1}},
            "reaction_table": language_table,
            "collision_arity": 2,
            "collision_mode": "all_keys",
            "declared_keys": [],
            "caps": {"max_species_width": 1, "max_species": 2, "max_products_per_reaction": 2},
            "round": 0,
            "provenance": [],
        },
        "organization_class": {"kind": "ones_count_equals", "value": 16},
        "repair_target_class": {"kind": "ones_count_equals", "value": 16},
        "caps": {
            "persist_horizon": 4,
            "recover_horizon": 4,
            "recover_T": 4,
            "repair_horizon": 4,
            "repair_T": 4,
        },
        "environment": {"resources": [], "boundary": "ring"},
        "gauge": ["translation_mod_16", "temporal_shift", "background_phase"],
        "readout": "ones_count_over_full_ring",
        "perturbations": list(perturbations),
        "damages": list(damages),
    }


def ones_all_ones_cases(pair_case: Dict[str, Any]) -> Dict[str, Any]:
    assets = _ones_base_assets()
    patterns = assets["patterns"]
    # Records are keyed by pattern id; build both perturbation and damage records.
    impulse_records = []
    for pid, pat in patterns.items():
        entry = assets["pattern_witnesses"][pid]
        impulse_records.append(
            {"id": pid, "witness": entry["witness"], "observations": entry["observations"]}
        )
    realization_uu = pair_case["realization_uu"]

    def eval_case(org, perturbation_ids, damage_ids):
        evidence = {
            "base_witness": assets["base_witness"],
            "observations": assets["base_observations"],
            "realization_records": [realization_uu],
            "perturbation_records": [r for r in impulse_records if r["id"] in perturbation_ids],
            "damage_records": [r for r in impulse_records if r["id"] in damage_ids],
        }
        return core.evaluate_organization_predicates(org, evidence, max_rounds=4)

    cases: Dict[str, Any] = {}
    cases["ones_baseline_single"] = {
        "org": _ones_org(
            "ones_baseline_single",
            perturbations=[patterns["flip_cell_0"]],
            damages=[patterns["flip_cell_0"]],
        )
    }
    cases["ones_recover_no_repair"] = {
        "org": _ones_org(
            "ones_recover_no_repair",
            perturbations=[patterns["flip_cell_0"]],
            damages=[patterns["flip_cell_0"], patterns["pair_holes_0_1"]],
        )
    }
    cases["ones_repair_no_recover"] = {
        "org": _ones_org(
            "ones_repair_no_recover",
            perturbations=[patterns["flip_cell_0"], patterns["pair_holes_0_1"]],
            damages=[patterns["flip_cell_0"]],
        )
    }
    cases["ones_persist_no_alg"] = {
        "org": _ones_org(
            "ones_persist_no_alg",
            perturbations=[],
            damages=[],
            language_table={("U", "U"): {"kind": "unresolved", "reason": "declared_unresolved_example"}},
        ),
        "no_realization_records": True,
    }
    for name, entry in cases.items():
        org = entry["org"]
        pids = {p["id"] for p in org["perturbations"]}
        dids = {d["id"] for d in org["damages"]}
        if entry.get("no_realization_records"):
            evidence = {
                "base_witness": assets["base_witness"],
                "observations": assets["base_observations"],
            }
        else:
            evidence = {
                "base_witness": assets["base_witness"],
                "observations": assets["base_observations"],
                "realization_records": [realization_uu],
                "perturbation_records": [r for r in impulse_records if r["id"] in pids],
                "damage_records": [r for r in impulse_records if r["id"] in dids],
            }
        entry["predicate_evaluation"] = core.evaluate_organization_predicates(
            org, evidence, max_rounds=4
        )
        entry["evidence_summary"] = {
            "base_trajectory_sha256": assets["base_witness"]["hashes"]["trajectory_sha256"],
            "pattern_trajectory_sha256": {
                pid: assets["pattern_witnesses"][pid]["trajectory_sha256"] for pid in sorted(patterns)
            },
            "pair_holes_row_one_counts": assets["pattern_witnesses"]["pair_holes_0_1"]["row_one_counts"],
            "single_hole_row_one_counts": assets["pattern_witnesses"]["flip_cell_0"]["row_one_counts"],
        }
    return {
        "assets": {
            "base_witness": assets["base_witness"],
            "pattern_witnesses": {
                pid: {k: v for k, v in entry.items() if k != "witness"} | {"witness_keys": sorted(entry["witness"].keys())}
                for pid, entry in assets["pattern_witnesses"].items()
            },
            "patterns": patterns,
        },
        "cases": cases,
    }


# ---------------------------------------------------------------------------
# Recruitment, reproduction, gauge cases
# ---------------------------------------------------------------------------


def recruitment_cases() -> Dict[str, Any]:
    base_org = {
        "id": "recruit_only_chemistry",
        "structures": ["X", "Z"],
        "reactions": [{"id": "internal_x", "reactants": ["X"], "products": ["X"]}],
        "language": {
            "species": {"X": {"width": 1}},
            "registry": {"X": {"width": 1}},
            "reaction_table": {("X",): ("X",)},
            "collision_arity": 1,
            "collision_mode": "all_keys",
            "declared_keys": [],
            "caps": {"max_species_width": 1, "max_species": 2, "max_products_per_reaction": 1},
            "round": 0,
            "provenance": [],
        },
        "environment": {"resources": ["R"], "boundary": "declared_environment"},
        "gauge": ["species_rename"],
        "readout": "declared",
        "organization_class": {"kind": "ones_count_equals", "value": 1},
        "repair_target_class": {"kind": "ones_count_equals", "value": 1},
        "caps": {},
        "perturbations": [],
        "damages": [],
        "uptake_reactions": [
            {"id": "uptake_rx", "reactants": ["R", "X"], "products": ["X", "X"]}
        ],
        "recruitment_requirements": [
            {"id": "req_X_from_R", "component": "X", "exogenous_resources": ["R"], "require_realization": False}
        ],
    }
    positive_eval = core.evaluate_organization_predicates(base_org, {}, max_rounds=3)
    negative_variants: Dict[str, Any] = {}
    for name, uptake, req in (
        (
            "resource_not_consumed",
            [{"id": "noop_x", "reactants": ["X"], "products": ["X"]}],
            {"id": "req_X_from_R", "component": "X", "exogenous_resources": ["R"], "require_realization": False},
        ),
        (
            "component_not_produced",
            [{"id": "consume_r_make_z", "reactants": ["R", "X"], "products": ["Z"]}],
            {"id": "req_X_from_R", "component": "X", "exogenous_resources": ["R"], "require_realization": False},
        ),
        (
            "undeclared_species",
            [{"id": "bad_q", "reactants": ["Q", "X"], "products": ["X", "X"]}],
            {"id": "req_X_from_R", "component": "X", "exogenous_resources": ["R"], "require_realization": False},
        ),
        (
            "realization_required_but_absent",
            [{"id": "uptake_rx", "reactants": ["R", "X"], "products": ["X", "X"]}],
            {"id": "req_X_from_R", "component": "X", "exogenous_resources": ["R"], "require_realization": True},
        ),
    ):
        org = dict(base_org)
        org = {**base_org, "id": f"recruit_negative_{name}", "uptake_reactions": uptake, "recruitment_requirements": [req]}
        res = core.pred_recruit(org, recruitment_records=[])
        negative_variants[name] = {"truth": res["truth"], "per_requirement": res["per_requirement"]}
    return {
        "org": base_org,
        "positive_predicate_evaluation": positive_eval,
        "negative_variants": negative_variants,
    }


def reproduction_cases(dupl_case: Dict[str, Any]) -> Dict[str, Any]:
    schema = {
        "id": "bounded_reproduce_schema",
        "max_steps": 2,
        "max_copies": 4,
        "min_viable_copies": 2,
        "required_structures": ["X"],
        "mark_key": "mark",
        "allowed_marks": ["m0", "m1"],
        "variation_relation": [["m0", "m1"]],
    }

    def copy(cid, parent, mark, structures=None, alive=True):
        return {
            "id": cid,
            "parent": parent,
            "mark": mark,
            "structures": ["X"] if structures is None else list(structures),
            "alive": alive,
        }

    traces = {
        "with_heritable_variation": [
            {"step": 0, "copies": [copy("p0", None, "m0")]},
            {"step": 1, "copies": [copy("p0", None, "m0"), copy("c1", "p0", "m1")]},
            {"step": 2, "copies": [copy("p0", None, "m0"), copy("c1", "p0", "m1"), copy("c1a", "c1", "m1")]},
        ],
        "mere_duplication_no_variation": [
            {"step": 0, "copies": [copy("p0", None, "m0")]},
            {"step": 1, "copies": [copy("p0", None, "m0"), copy("c1", "p0", "m0")]},
            {"step": 2, "copies": [copy("p0", None, "m0"), copy("c1", "p0", "m0"), copy("c1a", "c1", "m0")]},
        ],
        "variation_not_inherited": [
            {"step": 0, "copies": [copy("p0", None, "m0")]},
            {"step": 1, "copies": [copy("p0", None, "m0"), copy("c1", "p0", "m1")]},
            {"step": 2, "copies": [copy("p0", None, "m0"), copy("c1", "p0", "m1"), copy("c1a", "c1", "m0")]},
        ],
        "nonviable_offspring": [
            {"step": 0, "copies": [copy("p0", None, "m0")]},
            {"step": 1, "copies": [copy("p0", None, "m0"), copy("c1", "p0", "m1", structures=[])]},
            {"step": 2, "copies": [copy("p0", None, "m0"), copy("c1", "p0", "m1", structures=[]), copy("c1a", "c1", "m1", structures=[])]},
        ],
    }
    trace_checks = {name: core.check_reproduction(schema, trace) for name, trace in traces.items()}

    # CA (Rule 90) duplication adapted to the copy trace schema: two identical copies.
    dupl_evolution = core.evolve_witness(dupl_case["witness"])
    t0_defects = dupl_evolution["defect_positions_by_time"][0]
    t1_defects = dupl_evolution["defect_positions_by_time"][1]
    assert len(t0_defects) == 1 and len(t1_defects) == 2
    ca_trace = [
        {"step": 0, "copies": [copy("p0", None, "m0")]},
        {
            "step": 1,
            "copies": [
                {"id": "c1", "parent": "p0", "mark": "m0", "structures": ["X"], "alive": True},
                {"id": "c2", "parent": "p0", "mark": "m0", "structures": ["X"], "alive": True},
            ],
        },
    ]
    ca_check = core.check_reproduction(schema, ca_trace)
    ca_org = {
        "id": "rule90_duplication_org",
        "structures": ["X"],
        "reactions": [dupl_case["reaction"]],
        "language": {
            "species": {"X": {"width": 1}},
            "registry": {"X": {"width": 1}},
            "reaction_table": {("X",): ("X", "X")},
            "collision_arity": 1,
            "collision_mode": "all_keys",
            "declared_keys": [],
            "caps": {"max_species_width": 1, "max_species": 2, "max_products_per_reaction": 2},
            "round": 0,
            "provenance": [],
        },
        "environment": {"resources": [], "boundary": "line_zero_padded"},
        "gauge": ["translation"],
        "readout": "defect_positions",
        "organization_class": {"kind": "ones_count_equals", "value": 1},
        "repair_target_class": {"kind": "ones_count_equals", "value": 1},
        "caps": {},
        "perturbations": [],
        "damages": [],
        "reproduction_schema": schema,
    }
    ca_eval = core.evaluate_organization_predicates(
        ca_org,
        {
            "realization_records": [dupl_case["realization"]],
            "reproduction_trace": ca_trace,
        },
        max_rounds=3,
    )

    reproduce_only_org = {
        "id": "reproduction_with_variation_model",
        "structures": ["X"],
        "reactions": [],
        "environment": {"resources": [], "boundary": "declared_finite_model"},
        "gauge": ["copy_relabel"],
        "readout": "copy_records",
        "organization_class": {"kind": "always"},
        "repair_target_class": {"kind": "always"},
        "caps": {},
        "perturbations": [],
        "damages": [],
        "reproduction_schema": schema,
    }
    reproduce_only_eval = core.evaluate_organization_predicates(
        reproduce_only_org, {"reproduction_trace": traces["with_heritable_variation"]}, max_rounds=2
    )
    return {
        "schema": schema,
        "traces": traces,
        "trace_checks": trace_checks,
        "rule90_ca_trace": ca_trace,
        "rule90_ca_copy_check": ca_check,
        "rule90_ca_org_evaluation": ca_eval,
        "reproduce_only_org": reproduce_only_org,
        "reproduce_only_evaluation": reproduce_only_eval,
        "expected": {
            "with_heritable_variation": {"COPY": True, "VARIATION_INTRODUCED": True, "VARIATION_INHERITED": True, "REPRODUCE": True},
            "mere_duplication_no_variation": {"COPY": True, "VARIATION_INTRODUCED": False, "VARIATION_INHERITED": False, "REPRODUCE": False},
            "variation_not_inherited": {"COPY": True, "VARIATION_INTRODUCED": True, "VARIATION_INHERITED": False, "REPRODUCE": False},
            "nonviable_offspring": {"COPY": False, "REPRODUCE": False},
            "rule90_ca": {"COPY": True, "REPRODUCE": False},
        },
    }


def gauge_cases(dupl_case: Dict[str, Any], pair_case: Dict[str, Any]) -> Dict[str, Any]:
    n = 16
    # (1) spatial translation gauge on Rule-184 single-car ring trajectory.
    initial_a = "1" + "0" * (n - 1)
    initial_b = core.rotate_word(initial_a, 5)
    rows_a = [initial_a]
    rows_b = [initial_b]
    for _ in range(8):
        rows_a.append(core.ring_step_word(rows_a[-1], 184))
        rows_b.append(core.ring_step_word(rows_b[-1], 184))
    commutation_checks = 0
    commutation_failures = 0
    for t in range(8):
        commutation_checks += 1
        lhs = core.ring_step_word(core.rotate_word(rows_a[t], 5), 184)
        rhs = core.rotate_word(core.ring_step_word(rows_a[t], 184), 5)
        if lhs != rhs:
            commutation_failures += 1
    normalized_hash_a = core.sha256_json([core.canonical_rotation_word(r) for r in rows_a])
    normalized_hash_b = core.sha256_json([core.canonical_rotation_word(r) for r in rows_b])
    translation = {
        "rule": 184,
        "n": n,
        "shift": 5,
        "horizon": 8,
        "commutation_checks": commutation_checks,
        "commutation_failures": commutation_failures,
        "translation_commutes": commutation_failures == 0,
        "normalized_trajectory_hash_a": normalized_hash_a,
        "normalized_trajectory_hash_b": normalized_hash_b,
        "normalized_hashes_equal": normalized_hash_a == normalized_hash_b,
        "raw_trajectory_hashes_differ": core.sha256_json(rows_a) != core.sha256_json(rows_b),
        "ones_counts_a": [r.count("1") for r in rows_a],
        "ones_counts_b": [r.count("1") for r in rows_b],
    }

    # (2) background/phase gauge with pure-shift alternating background Rule 184.
    word = "01"
    bg0 = {"word": word, "shift": 1, "phase": 0}
    bg1 = {"word": word, "shift": 1, "phase": 1}
    phase_checks = 0
    phase_failures = 0
    phase_rows: Dict[str, List[str]] = {"phase0": [], "phase1": []}
    for name, bg in (("phase0", bg0), ("phase1", bg1)):
        row = core.background_row_word(word, 1, bg["phase"], 0, n)
        phase_rows[name].append(row)
        for _ in range(4):
            row = core.ring_step_word(row, 184)
            phase_rows[name].append(row)
    for t in range(5):
        phase_checks += 1
        if phase_rows["phase1"][t] != core.rotate_word(phase_rows["phase0"][t], 1):
            phase_failures += 1
    phase = {
        "rule": 184,
        "n": n,
        "word": word,
        "shift": 1,
        "phase0": 0,
        "phase1": 1,
        "phase_diff_shift": 1,
        "phase_relation_checks": phase_checks,
        "phase_relation_failures": phase_failures,
        "phase_rows_shift_related": phase_failures == 0,
        "rows_phase0": phase_rows["phase0"],
        "rows_phase1": phase_rows["phase1"],
        "pure_shift_phase0": core.verify_pure_shift_background(184, word, 1, 0, "ring", n, 4),
        "pure_shift_phase1": core.verify_pure_shift_background(184, word, 1, 1, "ring", n, 4),
    }

    # (3) readout sensitivity on the all-ones Rule-232 pair-holes trajectory.
    pair_witness = make_witness(
        rule=232,
        geometry="ring",
        n=n,
        initial_word="00" + "1" * (n - 2),
        horizon=4,
        background={"word": "1", "shift": 0, "phase": 0},
    )
    pair_obs = observations_for(pair_witness)
    fine_spec = {"kind": "exact_row_equals", "word": "1" * n}
    coarse_spec = {"kind": "at_most_defects", "value": 2}
    fine_eval = core.observations_all_in_class(pair_obs, fine_spec)
    coarse_eval = core.observations_all_in_class(pair_obs, coarse_spec)
    readout = {
        "rule": 232,
        "n": n,
        "initial_word": "00" + "1" * (n - 2),
        "horizon": 4,
        "defect_counts_by_time": [o["defect_count"] for o in pair_obs],
        "fine_class_spec": fine_spec,
        "fine_persist": fine_eval["truth"],
        "coarse_class_spec": coarse_spec,
        "coarse_persist": coarse_eval["truth"],
        "verdict_changes_with_readout": fine_eval["truth"] != coarse_eval["truth"],
        "fine_evaluation": fine_eval,
        "coarse_evaluation": coarse_eval,
    }

    # (4) observation-window sensitivity on the moving Rule-184 car.
    car_witness = make_witness(
        rule=184,
        geometry="ring",
        n=n,
        initial_word=initial_a,
        horizon=8,
        background=DEFAULT_BG_ZERO,
    )
    car_ev = core.evolve_witness(car_witness)
    obs_full = core.observations_from_evolution(car_ev, {"mode": "full"})
    obs_window = core.observations_from_evolution(car_ev, {"mode": "interval", "lo": 0, "hi": 4})
    spec = {"kind": "ones_count_equals", "value": 1}
    full_eval = core.observations_all_in_class(obs_full, spec)
    window_eval = core.observations_all_in_class(obs_window, spec)
    window = {
        "rule": 184,
        "n": n,
        "initial_word": initial_a,
        "horizon": 8,
        "full_window_persist": full_eval["truth"],
        "restricted_window_persist": window_eval["truth"],
        "verdict_changes_with_window": full_eval["truth"] != window_eval["truth"],
        "restricted_window_failure_times": window_eval["failure_times"],
        "full_evaluation": full_eval,
        "window_evaluation": window_eval,
        "full_ones_by_time": [o["ones_in_window"] for o in obs_full],
        "restricted_ones_by_time": [o["ones_in_window"] for o in obs_window],
    }

    # (5) species-representation relabeling gauge on strong closure.
    state = strong_closure_state()
    relabel = {"a": "sa", "b": "sb", "c": "sc"}
    relabeled = {
        "species": {relabel[k]: dict(v) for k, v in state["species"].items()},
        "registry": {relabel[k]: dict(v) for k, v in state["registry"].items()},
        "reaction_table": {
            tuple(relabel[x] for x in key): tuple(relabel[x] for x in outcome)
            for key, outcome in state["reaction_table"].items()
        },
        "collision_arity": state["collision_arity"],
        "collision_mode": state["collision_mode"],
        "declared_keys": [],
        "caps": dict(state["caps"]),
        "round": 0,
        "provenance": [],
    }
    report_a = core.phi_iterate(state, max_rounds=5)
    report_b = core.phi_iterate(relabeled, max_rounds=5)
    mod_a = {k: report_a["modalities"][k] for k in sorted(report_a["modalities"])}
    mod_b = {k: report_b["modalities"][k] for k in sorted(report_b["modalities"])}
    relabel_gauge = {
        "relabel": relabel,
        "modalities_equal": mod_a == mod_b,
        "final_species_counts_equal": len(report_a["final_species"]) == len(report_b["final_species"]),
        "rounds_run_equal": report_a["rounds_run"] == report_b["rounds_run"],
        "strict_rounds_equal": report_a["strict_rounds"] == report_b["strict_rounds"],
        "raw_state_hashes_differ": core.language_state_hash(state) != core.language_state_hash(relabeled),
        "modalities": mod_a,
    }

    # (6) declared decomposition sensitivity: X atomic vs A+B parts.
    decomposition_state = {
        "species": {"A": {"width": 1}, "B": {"width": 1}},
        "registry": {"A": {"width": 1}, "B": {"width": 1}, "X": {"width": 2}},
        "reaction_table": {
            ("A", "B"): ("X",),
            ("X", "X"): ("X",),
        },
        "collision_arity": 2,
        "collision_mode": "declared_keys",
        "declared_keys": [("A", "B"), ("X", "X")],
        "caps": {"max_species_width": 2, "max_species": 4, "max_products_per_reaction": 2},
        "round": 0,
        "provenance": [],
    }
    orbit_dec = core.phi_iterate(decomposition_state, max_rounds=3)
    org_atomic = {
        "structures": ["X"],
        "reactions": [],
        "language": decomposition_state,
    }
    org_decomposed = {
        "structures": ["A", "B"],
        "reactions": [],
        "language": decomposition_state,
    }
    alg_atomic = core.pred_alg(org_atomic, orbit_dec)
    alg_decomposed = core.pred_alg(org_decomposed, orbit_dec)
    decomposition = {
        "orbit_final_species": orbit_dec["final_species"],
        "orbit_modalities": orbit_dec["modalities"],
        "atomic_structures": ["X"],
        "atomic_alg_truth": alg_atomic["truth"],
        "atomic_self_generation": alg_atomic["self_generation"],
        "decomposed_structures": ["A", "B"],
        "decomposed_alg_truth": alg_decomposed["truth"],
        "decomposed_self_generation": alg_decomposed["self_generation"],
        "verdict_changes_with_decomposition": alg_atomic["truth"] != alg_decomposed["truth"],
    }

    return {
        "translation": translation,
        "background_phase": phase,
        "readout_sensitivity": readout,
        "observation_window_sensitivity": window,
        "representation_relabel": relabel_gauge,
        "decomposition_sensitivity": decomposition,
    }
