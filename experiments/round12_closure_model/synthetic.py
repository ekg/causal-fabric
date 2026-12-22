"""Exact synthetic closure-status cases and canonicalization invariance checks.

All synthetic languages are declared abstract instances of the formal language
state (exact deterministic evaluators with explicit caps), not claims about a
physical CA universe.  The vacuous controls additionally run exact bounded
scans on real ECA rules (0, 255, 90 negative controls; 184 zero-background
positive control).
"""

from __future__ import annotations

import json
from typing import Callable, Dict, Optional, Sequence, Tuple

from . import collision, core, language

SYNTHETIC_RULE = 184
SYNTHETIC_BACKGROUND_WORD = "0"
SYNTHETIC_SHIFT_S = 0


def _bg() -> Dict:
    return core.canonicalize_background_from_pure_shift(
        SYNTHETIC_RULE, SYNTHETIC_BACKGROUND_WORD, SYNTHETIC_SHIFT_S
    )


def synthetic_species(shapes: Sequence[Sequence[int]]) -> Dict:
    """Build a q=1, d=0 canonical species on the synthetic zero background."""
    return core.canonicalize_species(
        rule=SYNTHETIC_RULE,
        background=_bg(),
        q=1,
        d=0,
        shapes=shapes,
        steps=[0],
        readout="defect_support_cycle",
    )


def _raw(
    kind: str,
    outgoing_known: Optional[Sequence[str]] = None,
    emergent: Optional[Dict] = None,
    residual: Optional[Dict] = None,
    escape_witness: Optional[Dict] = None,
    alignments: Optional[Sequence[Dict]] = None,
) -> Dict:
    return {
        "outcome_kind": kind,
        "outgoing_known": list(outgoing_known or []),
        "emergent": emergent,
        "certificate": (
            {"type": "synthetic_declared_product"} if emergent is not None else None
        ),
        "residual": residual or {"kind": kind},
        "escape_witness": escape_witness,
        "alignments": list(alignments or []),
    }


def raw_annihilation() -> Dict:
    return _raw("annihilation", residual={"kind": "none", "cells_at_T": 0, "span_at_T": 0})


def raw_resolved_known(ids: Sequence[str]) -> Dict:
    return _raw("resolved_known", outgoing_known=ids)


def raw_emergent(rep: Dict, alignments: Optional[Sequence[Dict]] = None) -> Dict:
    return _raw("emergent_resolved", emergent=rep, alignments=alignments, residual={"kind": "rigid_emergent"})


def raw_unresolved() -> Dict:
    return _raw("unresolved", residual={"kind": "unresolved", "cells_at_T": 3, "span_at_T": 4})


def raw_foreign(witness: Dict) -> Dict:
    return _raw("foreign", escape_witness=witness, residual={"kind": "foreign"})


def _clone(raw: Dict) -> Dict:
    return json.loads(json.dumps(raw))


def make_pair_evaluator(
    rules: Dict[Tuple[str, str], Callable[[], Dict]],
) -> Callable[[language.LanguageState, Dict, Dict], Dict]:
    """Deterministic abstract evaluator keyed by ordered canonical species pair."""

    def evaluator(state, key: Dict, caps: Dict) -> Dict:
        if int(key.get("arity", 2)) != 2:
            return raw_unresolved()
        pair = (key["species_pair"][0], key["species_pair"][1])
        builder = rules.get(pair)
        if builder is None:
            return raw_unresolved()
        return _clone(builder())

    return evaluator


def make_state(
    species: Sequence[Dict],
    evaluator_rules: Dict[Tuple[str, str], Callable[[], Dict]],
    caps: Dict,
    alignments: Optional[Dict[str, Sequence[Dict]]] = None,
) -> language.LanguageState:
    bg = _bg()
    species_dict = {rep["id"]: rep for rep in species}
    alignments = alignments or {}
    return language.LanguageState(
        rule=SYNTHETIC_RULE,
        backgrounds=[bg],
        species={sid: species_dict[sid] for sid in sorted(species_dict)},
        alignments={
            sid: sorted(
                [
                    {"phase": int(a["phase"]), "anchor_residue": int(a["anchor_residue"])}
                    for a in alignments.get(sid, [{"phase": 0, "anchor_residue": 0}])
                ],
                key=lambda a: (a["phase"], a["anchor_residue"]),
            )
            for sid in sorted(species_dict)
        },
        reaction_table={},
        conservation_basis={},
        caps=dict(caps),
        provenance={
            "species_origins": {
                sid: {"kind": "synthetic_seed"} for sid in sorted(species_dict)
            },
            "discovery_edges": [],
            "minimization_removed": {},
        },
    )


def run_synthetic_closure_cases() -> Dict:
    """Exact tiny declared cases for every closure modality."""
    A = synthetic_species([[0, 1]])  # width 2
    B = synthetic_species([[0, 1, 2, 3]])  # width 4
    C = synthetic_species([[0, 1, 2, 3, 4, 5]])  # width 6
    a, b, c = A["id"], B["id"], C["id"]
    base_caps = {
        "pair_domain": "all_ordered",
        "separation_scales": [0],
        "horizon": 10,
        "max_keys": 100,
        "q_max": 8,
        "width_max": 32,
        "arity3_probes": [],
    }

    # ---- vacuous: empty species set ----
    empty_state = make_state([], {}, base_caps)
    vacuous_status = language.evaluate_closure_modalities(empty_state)

    # ---- strong closure: all declared pair outcomes resolved inside S ----
    strong_rules = {
        (a, a): raw_annihilation,
        (a, b): lambda: raw_resolved_known([a, b]),
        (b, a): lambda: raw_resolved_known([a, b]),
        (b, b): lambda: raw_resolved_known([b]),
    }
    strong_state = make_state([A, B], strong_rules, base_caps)
    strong_iter = language.iterate_closure(
        strong_state,
        make_pair_evaluator(strong_rules),
        caps=base_caps,
        max_rounds=4,
    )

    # ---- weak closure / round fixed point with unresolved outcomes ----
    weak_rules = {(a, a): raw_unresolved}
    weak_state = make_state([A], weak_rules, base_caps)
    weak_iter = language.iterate_closure(
        weak_state,
        make_pair_evaluator(weak_rules),
        caps=base_caps,
        max_rounds=4,
    )

    # ---- hierarchy: two consecutive growth rounds with increasing widths ----
    def hierarchy_evaluator(state, key: Dict, caps: Dict) -> Dict:
        pair = (key["species_pair"][0], key["species_pair"][1])
        if pair == (a, a):
            return raw_emergent(B)
        if pair == (b, b):
            return raw_emergent(C)
        return raw_annihilation()

    hierarchy_state = make_state([A], {}, base_caps)
    hierarchy_iter = language.iterate_closure(
        hierarchy_state,
        hierarchy_evaluator,
        caps=base_caps,
        max_rounds=6,
    )

    # ---- non-closure: persistent product escapes declared width cap ----
    nonclosure_caps = dict(base_caps, width_max=2)
    nonclosure_rules = {(a, a): lambda: raw_emergent(C)}
    nonclosure_state = make_state([A], nonclosure_rules, nonclosure_caps)
    nonclosure_phi = language.phi(
        nonclosure_state,
        make_pair_evaluator(nonclosure_rules),
        caps=nonclosure_caps,
    )
    nonclosure_status = language.evaluate_closure_modalities(
        nonclosure_phi, next_state=None, round_fixed_point=False
    )

    # ---- synthetic foreign outcome with exact declared witness ----
    foreign_witness = {
        "type": "synthetic_foreign_witness",
        "q": 99,
        "width": 99,
        "q_cap": 8,
        "width_cap": 32,
    }
    foreign_rules = {(a, a): lambda: raw_foreign(foreign_witness)}
    foreign_state = make_state([A], foreign_rules, base_caps)
    foreign_phi = language.phi(
        foreign_state,
        make_pair_evaluator(foreign_rules),
        caps=base_caps,
    )
    foreign_status = language.evaluate_closure_modalities(
        foreign_phi, next_state=None, round_fixed_point=False
    )

    # ---- deduplication and optional composite minimization ----
    A0 = synthetic_species([[0]])  # width 1
    composite = synthetic_species([[0, 1]])  # width 2, decomposes into A0 + A0 shifted
    dedup_state = language.LanguageState(
        rule=SYNTHETIC_RULE,
        backgrounds=[_bg()],
        species={"alias_one": A0, "alias_two": A0},
        alignments={
            "alias_one": [{"phase": 0, "anchor_residue": 0}],
            "alias_two": [{"phase": 0, "anchor_residue": 0}],
        },
        reaction_table={},
        conservation_basis={},
        caps=dict(base_caps),
        provenance={"species_origins": {}, "discovery_edges": [], "minimization_removed": {}},
    )
    dedup_rules = {(A0["id"], A0["id"]): raw_annihilation}
    dedup_phi = language.phi(
        dedup_state,
        make_pair_evaluator(dedup_rules),
        caps=base_caps,
    )
    dedup_ok = list(dedup_phi.species) == [A0["id"]]
    minimize_state = make_state(
        [A0, composite],
        {(A0["id"], A0["id"]): raw_annihilation, (A0["id"], composite["id"]): raw_annihilation,
         (composite["id"], A0["id"]): raw_annihilation, (composite["id"], composite["id"]): raw_annihilation},
        base_caps,
    )
    minimize_eval = make_pair_evaluator(
        {
            (A0["id"], A0["id"]): raw_annihilation,
            (A0["id"], composite["id"]): raw_annihilation,
            (composite["id"], A0["id"]): raw_annihilation,
            (composite["id"], composite["id"]): raw_annihilation,
        }
    )
    minimize_off = language.phi(minimize_state, minimize_eval, caps=base_caps, minimize=False)
    minimize_on = language.phi(minimize_state, minimize_eval, caps=base_caps, minimize=True)
    minimize_ok = (
        composite["id"] in minimize_off.species
        and composite["id"] not in minimize_on.species
        and A0["id"] in minimize_on.species
        and composite["id"] in minimize_on.provenance["minimization_removed"]
    )

    # ---- vacuous real ECA controls (exact bounded scans) ----
    scan_caps = {
        "ring_periods": 40,
        "seed_len_max": 2,
        "horizon": 12,
        "q_max": 4,
        "min_checks": 4,
        "span_max": 4,
        "t0_max": 2,
    }
    vacuous_controls = {}
    for rule in (0, 255, 90):
        bg = core.canonicalize_background_from_pure_shift(
            rule, "1" if rule == 255 else "0", 0
        )
        scan = collision.bounded_localized_species_scan(rule, bg, scan_caps)
        vacuous_controls[str(rule)] = {
            "species_count": scan["species_count"],
            "seeds_tested": scan["seeds_tested"],
            "seeds_accepted": scan["seeds_accepted"],
            "vacuous": scan["species_count"] == 0,
            "species_ids": scan["species_ids"],
        }
    bg184 = core.canonicalize_background_from_pure_shift(184, "0", 0)
    scan184 = collision.bounded_localized_species_scan(184, bg184, scan_caps)

    cases = {
        "vacuous_empty_species": {
            "status": vacuous_status,
            "passed": vacuous_status["primary"] == "vacuous"
            and vacuous_status["vacuous"] is True,
        },
        "strong_closure": {
            "status": strong_iter["status"],
            "history": strong_iter["history"],
            "termination": strong_iter["termination"],
            "passed": strong_iter["status"]["strong_closure"] is True
            and strong_iter["status"]["primary"] == "strong_closure",
        },
        "weak_closure_unresolved": {
            "status": weak_iter["status"],
            "history": weak_iter["history"],
            "termination": weak_iter["termination"],
            "passed": weak_iter["status"]["weak_closure"] is True
            and weak_iter["status"]["strong_closure"] is False
            and weak_iter["status"]["unresolved_count"] > 0
            and weak_iter["status"]["primary"] == "weak_closure",
        },
        "hierarchy": {
            "status": hierarchy_iter["status"],
            "history": hierarchy_iter["history"],
            "termination": hierarchy_iter["termination"],
            "passed": hierarchy_iter["status"]["hierarchy"] is True
            and hierarchy_iter["status"]["primary"] == "hierarchy"
            and hierarchy_iter["status"]["hierarchy_evidence"][
                "bounded_evidence_only"
            ]
            is True,
        },
        "non_closure_width_escape": {
            "status": nonclosure_status,
            "passed": nonclosure_status["non_closure"] is True
            and nonclosure_status["primary"] == "non_closure"
            and len(nonclosure_status["escape_witnesses"]) == 1,
        },
        "foreign_witness": {
            "status": foreign_status,
            "passed": foreign_status["non_closure"] is True
            and foreign_status["primary"] == "non_closure"
            and foreign_status["escape_witnesses"] == [foreign_witness],
        },
        "dedup": {"passed": bool(dedup_ok), "species": list(dedup_phi.species)},
        "minimize": {
            "passed": bool(minimize_ok),
            "minimize_off_species": list(minimize_off.species),
            "minimize_on_species": list(minimize_on.species),
            "minimization_removed": minimize_on.provenance["minimization_removed"],
        },
        "vacuous_real_controls": vacuous_controls,
        "rule184_zero_positive_control": {
            "species_count": scan184["species_count"],
            "seeds_tested": scan184["seeds_tested"],
            "seeds_accepted": scan184["seeds_accepted"],
            "species_ids": scan184["species_ids"],
            "non_vacuous": scan184["species_count"] >= 1,
        },
    }
    failures = 0
    for name in (
        "vacuous_empty_species",
        "strong_closure",
        "weak_closure_unresolved",
        "hierarchy",
        "non_closure_width_escape",
        "foreign_witness",
        "dedup",
        "minimize",
    ):
        if not cases[name]["passed"]:
            failures += 1
    if not all(v["vacuous"] for v in vacuous_controls.values()):
        failures += 1
    if not cases["rule184_zero_positive_control"]["non_vacuous"]:
        failures += 1
    return {
        "cases": cases,
        "failures": failures,
        "passed": failures == 0,
        "synthetic_species": {
            "A": A["id"],
            "B": B["id"],
            "C": C["id"],
            "A0": A0["id"],
            "composite": composite["id"],
        },
    }


def run_canonicalization_invariance_checks(recon: Dict) -> Dict:
    """Exact idempotence and declared-symmetry invariance checks."""
    species_by_id = recon["internal"]["species_by_canonical_id"]
    checks = 0
    failures = 0
    idempotence_failures = 0
    rotation_failures = 0
    anchor_failures = 0
    background_failures = 0
    background_phase_failures = 0

    for cid in sorted(species_by_id):
        rep = species_by_id[cid]
        # Idempotence.
        checks += 1
        again = core.recanonicalize_species(rep)
        if core.canonical_json(core.species_canonical_payload(again)) != core.canonical_json(
            core.species_canonical_payload(rep)
        ) or again["id"] != rep["id"]:
            idempotence_failures += 1
            failures += 1

        # Temporal phase-shift invariance (cyclic rotation of cycle + steps).
        shapes = [tuple(sh) for sh in rep["canonical_shape_cycle"]]
        steps = list(rep["canonical_anchor_steps"])
        q = rep["temporal_period_q"]
        d = rep["displacement_d"]
        if q > 1:
            checks += 1
            rot_shapes = shapes[1:] + shapes[:1]
            rot_steps = steps[1:] + steps[:1]
            rot_rep = core.canonicalize_species(
                rule=rep["rule"],
                background=rep["background_orbit"],
                q=q,
                d=d,
                shapes=rot_shapes,
                steps=rot_steps,
                readout=rep["readout"],
                window_convention=rep["window_width_convention"],
                allow_reflection=rep["reflection_symmetry_allowed"],
            )
            if rot_rep["id"] != rep["id"]:
                rotation_failures += 1
                failures += 1

        # Anchor / spatial-translation / per-phase anchor choice invariance.
        checks += 1
        anchors = [13]
        for r in range(q - 1):
            anchors.append(anchors[-1] + steps[r])
        raw_supports = [
            [anchors[r] + o for o in shapes[r]] for r in range(q)
        ]
        norm_shapes, norm_steps = core.normalize_trajectory_cycle(raw_supports, d)
        anchor_rep = core.canonicalize_species(
            rule=rep["rule"],
            background=rep["background_orbit"],
            q=q,
            d=d,
            shapes=norm_shapes,
            steps=norm_steps,
            readout=rep["readout"],
            window_convention=rep["window_width_convention"],
            allow_reflection=rep["reflection_symmetry_allowed"],
        )
        if anchor_rep["id"] != rep["id"]:
            anchor_failures += 1
            failures += 1

    # Background orbit rotational invariance (each distinct orbit).
    seen_bg = set()
    for cid in sorted(species_by_id):
        bg = species_by_id[cid]["background_orbit"]
        sha = bg["canonical_sha256"]
        if sha in seen_bg:
            continue
        seen_bg.add(sha)
        words = bg["canonical_words"]
        p, L = bg["p"], bg["L"]
        checks += 1
        rotated = tuple(
            core.shift_word(words[(i + (1 if L > 1 else 0)) % L], 1 if p > 1 else 0)
            for i in range(L)
        )
        bg_again = core.canonicalize_background_orbit(bg["rule"], list(rotated))
        if bg_again["canonical_sha256"] != sha:
            background_failures += 1
            failures += 1
        # Species canonicalization under the rotated raw background phase.
        rep = species_by_id[cid]
        checks += 1
        rep_rot_bg = core.canonicalize_species(
            rule=rep["rule"],
            background=list(rotated),
            q=rep["temporal_period_q"],
            d=rep["displacement_d"],
            shapes=rep["canonical_shape_cycle"],
            steps=rep["canonical_anchor_steps"],
            readout=rep["readout"],
            window_convention=rep["window_width_convention"],
            allow_reflection=rep["reflection_symmetry_allowed"],
        )
        if rep_rot_bg["id"] != rep["id"]:
            background_phase_failures += 1
            failures += 1

    # Reflection is NOT a Rule-110 equivalence.
    rule110_species = [
        species_by_id[cid] for cid in sorted(species_by_id) if species_by_id[cid]["rule"] == 110
    ]
    sample = rule110_species[0]
    r_shapes, r_steps, r_d = core.reflect_cycle(
        [tuple(sh) for sh in sample["canonical_shape_cycle"]],
        sample["canonical_anchor_steps"],
        sample["displacement_d"],
    )
    reflected_same_rule = core.canonicalize_species(
        rule=110,
        background=sample["background_orbit"],
        q=sample["temporal_period_q"],
        d=r_d,
        shapes=r_shapes,
        steps=r_steps,
        readout=sample["readout"],
        allow_reflection=False,
    )
    forced_reflection_rejected = False
    try:
        core.canonicalize_species(
            rule=110,
            background=sample["background_orbit"],
            q=sample["temporal_period_q"],
            d=r_d,
            shapes=r_shapes,
            steps=r_steps,
            readout=sample["readout"],
            allow_reflection=True,
        )
    except ValueError:
        forced_reflection_rejected = True
    reflection = {
        "rule": 110,
        "reflected_rule": core.reflected_rule(110),
        "rule110_reflection_symmetric": core.is_reflection_symmetric(110),
        "sample_species_id": sample["id"],
        "reflected_cycle_shapes": [list(sh) for sh in r_shapes],
        "reflected_cycle_steps": list(r_steps),
        "reflected_displacement": r_d,
        "reflected_cycle_canonical_id_under_rule110": reflected_same_rule["id"],
        "rule110_reflection_changes_id": reflected_same_rule["id"] != sample["id"],
        "forced_reflection_on_nonsymmetric_rule_rejected": forced_reflection_rejected,
    }
    checks += 1
    if not (
        not reflection["rule110_reflection_symmetric"]
        and reflection["reflected_rule"] == 124
        and reflection["rule110_reflection_changes_id"]
        and reflection["forced_reflection_on_nonsymmetric_rule_rejected"]
    ):
        failures += 1

    # Symmetric rule (Rule 90): reflection is quotiented when explicitly declared.
    bg90 = core.canonicalize_background_from_pure_shift(90, "0", 0)
    sym_a = core.canonicalize_species(
        rule=90,
        background=bg90,
        q=1,
        d=0,
        shapes=[[0, 1, 3]],
        steps=[0],
        readout="defect_support_cycle",
        allow_reflection=True,
    )
    sym_b = core.canonicalize_species(
        rule=90,
        background=bg90,
        q=1,
        d=0,
        shapes=[[0, 2, 3]],
        steps=[0],
        readout="defect_support_cycle",
        allow_reflection=True,
    )
    checks += 1
    symmetric_reflection_ok = (
        core.is_reflection_symmetric(90) and sym_a["id"] == sym_b["id"]
    )
    if not symmetric_reflection_ok:
        failures += 1
    # Symmetric rule without declared reflection keeps mirror orientations separate.
    sym_a_no_decl = core.canonicalize_species(
        rule=90,
        background=bg90,
        q=1,
        d=0,
        shapes=[[0, 1, 3]],
        steps=[0],
        readout="defect_support_cycle",
    )
    sym_b_no_decl = core.canonicalize_species(
        rule=90,
        background=bg90,
        q=1,
        d=0,
        shapes=[[0, 2, 3]],
        steps=[0],
        readout="defect_support_cycle",
    )
    checks += 1
    undeclared_reflection_keeps_distinct = sym_a_no_decl["id"] != sym_b_no_decl["id"]
    if not undeclared_reflection_keeps_distinct:
        failures += 1
    checks += 1
    r110_reflection_declaration_rejected = False
    try:
        core.canonicalize_species(
            rule=110,
            background=rule110_species[0]["background_orbit"],
            q=1,
            d=0,
            shapes=[[0, 1, 3]],
            steps=[0],
            readout="defect_support_cycle",
            allow_reflection=True,
        )
    except ValueError:
        r110_reflection_declaration_rejected = True
    if not r110_reflection_declaration_rejected:
        failures += 1
    checks += 1
    r110_a = core.canonicalize_species(
        rule=110,
        background=rule110_species[0]["background_orbit"],
        q=1,
        d=0,
        shapes=[[0, 1, 3]],
        steps=[0],
        readout="defect_support_cycle",
    )
    r110_b = core.canonicalize_species(
        rule=110,
        background=rule110_species[0]["background_orbit"],
        q=1,
        d=0,
        shapes=[[0, 2, 3]],
        steps=[0],
        readout="defect_support_cycle",
    )
    asymmetric_110_ok = r110_a["id"] != r110_b["id"]
    if not asymmetric_110_ok:
        failures += 1

    # Balanced vs periodic minimal window widths for q=7 rule-110 species.
    width_examples = []
    for cid in sorted(species_by_id):
        rep = species_by_id[cid]
        if rep["rule"] == 110 and rep["temporal_period_q"] == 7:
            shapes = [tuple(sh) for sh in rep["canonical_shape_cycle"]]
            steps = rep["canonical_anchor_steps"]
            q = rep["temporal_period_q"]
            anchors = [0]
            for r in range(q - 1):
                anchors.append(anchors[-1] + steps[r])
            absolute_supports = [
                tuple(anchors[r] + o for o in shapes[r]) for r in range(q)
            ]
            bal = core.balanced_min_window_width(
                absolute_supports,
                q,
                rep["displacement_d"],
            )
            width_examples.append(
                {
                    "canonical_id": cid,
                    "periodic_min_width": rep["minimal_window_width"],
                    "balanced_min_width": bal["width"],
                    "balanced_schedule": bal["schedule"],
                }
            )
            checks += 1
            if rep["minimal_window_width"] > bal["width"]:
                failures += 1

    # Forced-prefix collision resolution registry check.
    reps_list = [species_by_id[cid] for cid in sorted(species_by_id)]
    reg12 = core.assign_id_registry(reps_list, min_prefix=12)
    reg1 = core.assign_id_registry(reps_list, min_prefix=1)
    checks += 2
    if reg12["collisions_at_min_prefix"] or reg12["prefix_length"] != 12:
        failures += 1
    if len(set(reg1["id_by_sha256"].values())) != len(reps_list):
        failures += 1

    return {
        "checks": checks,
        "failures": failures,
        "idempotence_failures": idempotence_failures,
        "rotation_failures": rotation_failures,
        "anchor_failures": anchor_failures,
        "background_failures": background_failures,
        "background_phase_failures": background_phase_failures,
        "reflection": reflection,
        "symmetric_rule90_reflection_quotiented_when_declared": symmetric_reflection_ok,
        "undeclared_reflection_keeps_mirror_orientations_distinct": undeclared_reflection_keeps_distinct,
        "rule110_reflection_declaration_rejected": r110_reflection_declaration_rejected,
        "rule110_reflection_not_quotiented": asymmetric_110_ok,
        "balanced_width_examples": width_examples,
        "id_registry_check": {
            "prefix12_collisions": len(reg12["collisions_at_min_prefix"]),
            "prefix12_length": reg12["prefix_length"],
            "forced_prefix1_resolved": reg1["collisions_resolved"],
            "forced_prefix1_final_prefix_length": reg1["prefix_length"],
            "forced_prefix1_unique_ids": len(set(reg1["id_by_sha256"].values())),
        },
    }
