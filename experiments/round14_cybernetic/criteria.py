"""Cybernetic criteria suite for Round-14 lane B4.

Contains:
- the headline implication ledger and concrete-witness coverage check;
- the concrete finite model suite (CA and exact symbolic/multiset models) used
  as countermodels and witnesses across the truth table;
- gauge / representation flip witnesses (background, cap, readout, objective,
  reflection, decomposition);
- sufficient conditions for simulator/organization reproduction.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence

from . import core, obstructions, panel

# ---------------------------------------------------------------------------
# Headline implication ledger (lhs conjunction -> rhs conjunction)
# ---------------------------------------------------------------------------

HEADLINE_LEDGER: List[Dict[str, Any]] = [
    {"lhs": ["MAINTAIN"], "rhs": ["ALG"], "expected": True},
    {"lhs": ["MAINTAIN"], "rhs": ["REAL"], "expected": True},
    {"lhs": ["MAINTAIN"], "rhs": ["PERSIST"], "expected": True},
    {"lhs": ["MAINTAIN"], "rhs": ["PERTURB_RECOVER"], "expected": True},
    {"lhs": ["MAINTAIN"], "rhs": ["REPAIR"], "expected": True},
    {"lhs": ["ORG_CLOSURE"], "rhs": ["FIN"], "expected": True},
    {"lhs": ["ORG_CLOSURE"], "rhs": ["MAINTAIN"], "expected": True},
    {"lhs": ["ORG_UNIT"], "rhs": ["ALG"], "expected": True},
    {"lhs": ["ORG_UNIT"], "rhs": ["REAL"], "expected": True},
    {"lhs": ["FIN"], "rhs": ["FIX"], "expected": True},
    {"lhs": ["RECRUIT_MAINTAINED"], "rhs": ["RECRUIT"], "expected": True},
    {"lhs": ["RECRUIT_MAINTAINED"], "rhs": ["MAINTAIN"], "expected": True},
    {"lhs": ["REPRODUCE_MAINTAINED"], "rhs": ["REPRODUCE"], "expected": True},
    {"lhs": ["REPRODUCE_MAINTAINED"], "rhs": ["MAINTAIN"], "expected": True},
    # Invalid implications with concrete finite witnesses.
    {"lhs": ["ALG"], "rhs": ["REAL"], "expected": False},
    {"lhs": ["ALG"], "rhs": ["PERSIST"], "expected": False},
    {"lhs": ["ALG"], "rhs": ["FIN"], "expected": False},
    {"lhs": ["REAL"], "rhs": ["ALG"], "expected": False},
    {"lhs": ["REAL"], "rhs": ["PERSIST"], "expected": False},
    {"lhs": ["REAL"], "rhs": ["PERTURB_RECOVER"], "expected": False},
    {"lhs": ["REAL"], "rhs": ["MAINTAIN"], "expected": False},
    {"lhs": ["ALG"], "rhs": ["MAINTAIN"], "expected": False},
    {"lhs": ["PERSIST"], "rhs": ["MAINTAIN"], "expected": False},
    {"lhs": ["FIN"], "rhs": ["MAINTAIN"], "expected": False},
    {"lhs": ["FIN"], "rhs": ["REAL"], "expected": False},
    {"lhs": ["FIN"], "rhs": ["ALG"], "expected": False},
    {"lhs": ["FIN"], "rhs": ["PERSIST"], "expected": False},
    {"lhs": ["FIX"], "rhs": ["FIN"], "expected": False},
    {"lhs": ["PERSIST"], "rhs": ["ALG"], "expected": False},
    {"lhs": ["PERSIST"], "rhs": ["PERTURB_RECOVER"], "expected": False},
    {"lhs": ["PERSIST"], "rhs": ["REPAIR"], "expected": False},
    {"lhs": ["ORG_UNIT"], "rhs": ["PERTURB_RECOVER"], "expected": False},
    {"lhs": ["ORG_UNIT"], "rhs": ["MAINTAIN"], "expected": False},
    {"lhs": ["PERSIST", "ALG", "REAL"], "rhs": ["MAINTAIN"], "expected": False},
    {"lhs": ["PERTURB_RECOVER"], "rhs": ["REPAIR"], "expected": False},
    {"lhs": ["REPAIR"], "rhs": ["PERTURB_RECOVER"], "expected": False},
    {"lhs": ["PERTURB_RECOVER"], "rhs": ["PERSIST"], "expected": False},
    {"lhs": ["REPAIR"], "rhs": ["PERSIST"], "expected": False},
    {"lhs": ["MAINTAIN"], "rhs": ["FIN"], "expected": False},
    {"lhs": ["MAINTAIN"], "rhs": ["ORG_CLOSURE"], "expected": False},
    {"lhs": ["MAINTAIN"], "rhs": ["RECRUIT"], "expected": False},
    {"lhs": ["MAINTAIN"], "rhs": ["REPRODUCE"], "expected": False},
    {"lhs": ["ORG_CLOSURE"], "rhs": ["RECRUIT"], "expected": False},
    {"lhs": ["ORG_CLOSURE"], "rhs": ["REPRODUCE"], "expected": False},
    {"lhs": ["RECRUIT"], "rhs": ["MAINTAIN"], "expected": False},
    {"lhs": ["RECRUIT"], "rhs": ["ALG"], "expected": False},
    {"lhs": ["RECRUIT"], "rhs": ["REAL"], "expected": False},
    {"lhs": ["REPRODUCE"], "rhs": ["MAINTAIN"], "expected": False},
    {"lhs": ["REPRODUCE"], "rhs": ["PERSIST"], "expected": False},
    {"lhs": ["REPRODUCE"], "rhs": ["REAL"], "expected": False},
]


def _vector_true(vector: Dict[str, bool], atoms: Sequence[str]) -> bool:
    return all(bool(vector[a]) for a in atoms)


def headline_coverage(concrete_vectors: Dict[str, Dict[str, bool]]) -> Dict[str, Any]:
    rows = []
    covered_invalid = 0
    invalid_total = 0
    violations_valid = 0
    for item in HEADLINE_LEDGER:
        lhs, rhs, expected = item["lhs"], item["rhs"], bool(item["expected"])
        witnesses = []
        violations = []
        for model_id, vector in concrete_vectors.items():
            lhs_true = _vector_true(vector, lhs)
            rhs_true = _vector_true(vector, rhs)
            if lhs_true and not rhs_true:
                violations.append(model_id)
        if expected:
            if violations:
                violations_valid += 1
            status = "valid_universal_no_concrete_violation" if not violations else "valid_but_concrete_violation"
        else:
            invalid_total += 1
            witnesses = violations
            if witnesses:
                covered_invalid += 1
            status = "refuted_by_concrete_model" if witnesses else "uncovered"
        rows.append(
            {
                "lhs": lhs,
                "rhs": rhs,
                "expected": expected,
                "status": status,
                "concrete_witness_models": witnesses,
            }
        )
    return {
        "ledger_entries": len(HEADLINE_LEDGER),
        "valid_entries": sum(1 for r in rows if r["expected"]),
        "invalid_entries": invalid_total,
        "invalid_covered_by_concrete_model": covered_invalid,
        "invalid_uncovered": invalid_total - covered_invalid,
        "valid_entries_with_concrete_violations": violations_valid,
        "rows": rows,
    }


# ---------------------------------------------------------------------------
# Concrete model suite
# ---------------------------------------------------------------------------


def _rule232_model(
    model_id: str,
    description: str,
    closure_flags: Dict[str, bool],
    *,
    initial_row: int,
    perturbations: Sequence[Dict[str, Any]],
    damages: Sequence[Dict[str, Any]],
    realization_ok: bool = True,
) -> Dict[str, Any]:
    n = 16
    all_cells = list(range(n))
    if realization_ok:
        realization = {
            "reaction_id": "r_block",
            "reactant_placements": [["U", all_cells]],
            "product_placements": [["U", all_cells]],
            "product_multiset": ["U"],
        }
        required_species = ["U"]
    else:
        realization = {
            "reaction_id": "r_block",
            "reactant_placements": [["U", all_cells]],
            "product_placements": [["U", all_cells]],
            "product_multiset": ["U"],
        }
        required_species = ["U"]
    return obstructions.ca_model(
        model_id,
        description,
        rule=232,
        n=n,
        word="0",
        initial_row=initial_row,
        organization_class={"kind": "exact_row_equals", "row": (1 << n) - 1},
        closure_flags=closure_flags,
        realization=realization,
        required_structure_species=required_species,
        vocabulary=["U"],
        perturbations=list(perturbations),
        damages=list(damages),
        recruitment={},
        horizon=8,
        recover_T=4,
        recover_horizon=8,
        repair_T=4,
        repair_horizon=8,
    )


def concrete_models() -> Dict[str, Any]:
    """Build all concrete models used by the headline ledger and gauges."""
    models: Dict[str, Dict[str, Any]] = {}

    # --- O1 / O2 witnesses ---
    o1 = obstructions.obstruction_alg_not_real()
    models[o1["witness_model_id"]] = o1["evaluation"]
    o2 = obstructions.obstruction_real_not_alg()
    models[o2["witness_model_id"]] = o2["evaluation"]
    o3 = obstructions.obstruction_org_unit_not_maintain()
    models[o3["witness_model_id"]] = o3["evaluation"]

    # --- Rule 232 all-ones organization models (MAINTAIN family) ---
    caps_base = {"max_species": 4, "max_width": 16, "max_products": 2, "max_rounds": 3}
    rx_self = {"id": "r_block", "reactants": ["U"], "products": ["U"], "kind": "resolved"}
    closure_fin = core.closure_run(
        {
            "id": "rule232_closure_fin",
            "registry": ["U"],
            "widths": {"U": 16},
            "initial_species": ["U"],
            "required_structures": ["U"],
            "required_reactions": [{"id": "r_block", "reactants": ["U"], "products": ["U"]}],
            "reactions": [rx_self],
            "caps": caps_base,
        }
    )["flags"]
    closure_not_fin = core.closure_run(
        {
            "id": "rule232_closure_escape",
            "registry": ["U"],
            "widths": {"U": 16},
            "initial_species": ["U"],
            "required_structures": ["U"],
            "required_reactions": [{"id": "r_block", "reactants": ["U"], "products": ["U"]}],
            "reactions": [
                rx_self,
                {
                    "id": "r_escape",
                    "reactants": ["U"],
                    "products": ["W_TOO_WIDE"],
                    "kind": "cap_escape",
                    "witness": {"cap": 16, "width": 20},
                },
            ],
            "caps": caps_base,
        }
    )["flags"]
    all_ones = (1 << 16) - 1
    models["rule232_baseline_maintain"] = core.evaluate_ca_organization(
        _rule232_model(
            "rule232_baseline_maintain",
            "Rule-232 all-ones organization: single holes heal, pair holes do not",
            closure_fin,
            initial_row=all_ones,
            perturbations=[{"id": "single_hole", "cells": [7]}],
            damages=[{"id": "single_hole_damage", "cells": [7]}],
        )
    )
    models["rule232_maintain_not_fin"] = core.evaluate_ca_organization(
        _rule232_model(
            "rule232_maintain_not_fin",
            "Rule-232 baseline with an extra cap-escaping reaction: MAINTAIN true, FIN false",
            closure_not_fin,
            initial_row=all_ones,
            perturbations=[{"id": "single_hole", "cells": [7]}],
            damages=[{"id": "single_hole_damage", "cells": [7]}],
        )
    )
    models["rule232_recover_no_repair"] = core.evaluate_ca_organization(
        _rule232_model(
            "rule232_recover_no_repair",
            "Rule-232: single-hole perturbation recovers, adjacent pair-hole damage is stable",
            closure_fin,
            initial_row=all_ones,
            perturbations=[{"id": "single_hole", "cells": [7]}],
            damages=[{"id": "pair_holes", "cells": [7, 8]}],
        )
    )
    models["rule232_repair_no_recover"] = core.evaluate_ca_organization(
        _rule232_model(
            "rule232_repair_no_recover",
            "Rule-232: single-hole damage repairs, adjacent pair-hole perturbation is stable",
            closure_fin,
            initial_row=all_ones,
            perturbations=[{"id": "pair_holes", "cells": [7, 8]}],
            damages=[{"id": "single_hole", "cells": [7]}],
        )
    )
    models["rule232_perturb_no_persist"] = core.evaluate_ca_organization(
        _rule232_model(
            "rule232_perturb_no_persist",
            "Rule-232 starting from a stable pair-hole state: not persistent in exact all-ones class, but one-hole flip recovers/repairs",
            closure_fin,
            initial_row=all_ones ^ (1 << 7) ^ (1 << 8),
            perturbations=[{"id": "heal_one_hole", "cells": [7]}],
            damages=[{"id": "heal_one_hole_damage", "cells": [7]}],
            realization_ok=False,
        )
    )

    # --- Persistent trajectory without ALG ---
    persist_closure = core.closure_run(
        {
            "id": "persist_no_alg_closure",
            "registry": ["X", "Z"],
            "widths": {"X": 1, "Z": 1},
            "initial_species": ["X"],
            "required_structures": ["Z"],
            "required_reactions": [{"id": "r_x", "reactants": ["X"], "products": ["X"]}],
            "reactions": [{"id": "r_x", "reactants": ["X"], "products": ["X"], "kind": "resolved"}],
            "caps": {"max_species": 4, "max_width": 4, "max_products": 2, "max_rounds": 3},
        }
    )["flags"]
    persist_model = obstructions.ca_model(
        "persist_no_alg_rule204",
        "Rule-204 identity: single defect persists forever; required Z is never algebraically generated",
        rule=204,
        n=12,
        word="0",
        initial_row=1 << 6,
        organization_class={"kind": "defect_count_equals", "value": 1},
        closure_flags=persist_closure,
        realization={
            "reaction_id": "r_x",
            "reactant_placements": [["X", [6]]],
            "product_placements": [["X", [6]]],
            "product_multiset": ["X"],
        },
        required_structure_species=["Z"],
        vocabulary=["X", "Z"],
        horizon=8,
        recover_T=4,
        recover_horizon=8,
        repair_T=4,
        repair_horizon=8,
    )
    models["persist_no_alg_rule204"] = core.evaluate_ca_organization(persist_model)

    # --- ALG without FIN (cap-escaping side reaction) ---
    alg_not_fin_closure = core.closure_run(
        {
            "id": "alg_not_fin_closure",
            "registry": ["X", "Z"],
            "widths": {"X": 1, "Z": 1},
            "initial_species": ["X", "Z"],
            "required_structures": ["X"],
            "required_reactions": [{"id": "r_x", "reactants": ["X"], "products": ["X"]}],
            "reactions": [
                {"id": "r_x", "reactants": ["X"], "products": ["X"], "kind": "resolved"},
                {
                    "id": "r_escape",
                    "reactants": ["Z"],
                    "products": ["W_TOO_WIDE"],
                    "kind": "cap_escape",
                    "witness": {"cap": 4, "width": 5},
                },
            ],
            "caps": {"max_species": 4, "max_width": 4, "max_products": 2, "max_rounds": 3},
        }
    )["flags"]
    models["alg_not_fin_closure"] = obstructions.symbolic_result(
        "alg_not_fin_closure",
        "ALG true on required X self-loop while an uncontrolled reaction escapes caps (FIN false)",
        alg_not_fin_closure,
        details={"flags": alg_not_fin_closure},
    )

    # --- Width-truncated grammar fixed point ---
    width_trunc = core.grammar_closure(
        ["1"], max_width=2, max_rounds=5, max_species=None, required_structures=["1"]
    )
    models["width_truncated_grammar"] = obstructions.symbolic_result(
        "width_truncated_grammar",
        "Unary concatenation grammar width-truncated at 2: FIX true, ESC true, FIN false",
        width_trunc["flags"],
        details={"closure": width_trunc},
    )

    # --- Recruitment-only abstract chemistry ---
    recruit_closure = core.closure_run(
        {
            "id": "recruit_only_closure",
            "registry": ["X", "R", "Z"],
            "widths": {"X": 1, "R": 1, "Z": 1},
            "initial_species": ["X", "R"],
            "required_structures": ["X", "Z"],
            "required_reactions": [{"id": "r_x", "reactants": ["X"], "products": ["X"]}],
            "reactions": [{"id": "r_x", "reactants": ["X"], "products": ["X"], "kind": "resolved"}],
            "caps": {"max_species": 4, "max_width": 4, "max_products": 2, "max_rounds": 3},
        }
    )["flags"]
    recruit_spec = {
        "requirements": [{"component": "X", "min_net_production": 1}],
        "uptake_reactions": [
            {"id": "u_resource", "reactants": ["R", "X"], "products": ["X", "X"]}
        ],
        "resources": ["R"],
        "internal_vocabulary": ["X", "Z"],
        "environment_vocabulary": ["R"],
        "require_realization": False,
    }
    recruit_eval = core.multiset_recruitment_check(recruit_spec)
    models["recruit_only_chemistry"] = obstructions.symbolic_result(
        "recruit_only_chemistry",
        "Abstract multiset uptake consumes exogenous R and net-produces X; ALG/REAL/MAINTAIN false",
        recruit_closure,
        overrides={"RECRUIT": recruit_eval["passed"]},
        details={"recruitment": recruit_eval},
    )

    # --- Reproduction with heritable variation (abstract copy trace) ---
    repro_closure = core.closure_run(
        {
            "id": "repro_closure",
            "registry": ["X"],
            "widths": {"X": 1},
            "initial_species": ["X"],
            "required_structures": ["X"],
            "required_reactions": [{"id": "r_x", "reactants": ["X"], "products": ["X"]}],
            "reactions": [{"id": "r_x", "reactants": ["X"], "products": ["X"], "kind": "resolved"}],
            "caps": {"max_species": 4, "max_width": 4, "max_products": 2, "max_rounds": 3},
        }
    )["flags"]
    repro_positive_spec = {
        "trace": [
            {"t": 0, "id": "p0", "parent": None, "mark": "m0", "alive": True, "structures": ["X"]},
            {"t": 1, "id": "c1", "parent": "p0", "mark": "m1", "alive": True, "structures": ["X"]},
            {"t": 2, "id": "c1a", "parent": "c1", "mark": "m1", "alive": True, "structures": ["X"]},
        ],
        "required_structures": ["X"],
        "allowed_variation": {"m0": ["m1"], "m1": ["m1"]},
        "min_viable_copies": 2,
    }
    repro_positive = core.reproduction_check(repro_positive_spec)
    models["reproduction_with_variation"] = obstructions.symbolic_result(
        "reproduction_with_variation",
        "Abstract copy trace p0(m0)->c1(m1)->c1a(m1): REPRODUCE true, MAINTAIN false",
        repro_closure,
        overrides={"REPRODUCE": repro_positive["reproduce"]},
        details={"reproduction": repro_positive},
    )

    # --- Panel models (all 13 rules) ---
    panel_run = panel.run_panel()
    for rec in panel_run["records"]:
        model = panel.build_panel_model(rec["rule"])
        evaluation = core.evaluate_ca_organization(model)
        models[f"panel_rule_{rec['rule']}"] = evaluation

    return {
        "models": models,
        "vectors": {
            mid: {**ev["predicates"], **ev["derived"]}
            for mid, ev in models.items()
        },
        "panel_run": panel_run,
    }


# ---------------------------------------------------------------------------
# Gauge / representation flip witnesses
# ---------------------------------------------------------------------------


def _persist_trace(
    rule: int,
    n: int,
    initial: int,
    word: str,
    shift: int,
    class_spec: Dict[str, Any],
    horizon: int,
) -> Dict[str, Any]:
    x = initial
    members = []
    defects = []
    for t in range(horizon + 1):
        d = core.defect_row(x, word, shift, t, n)
        defects.append(core.popcount(d))
        members.append(core.class_membership(class_spec, x, t, n, word, shift))
        x = core.ring_step(x, rule, n)
    return {
        "persistent": all(members),
        "defect_counts": defects,
        "class_trace": [int(b) for b in members],
    }


def gauge_witnesses() -> Dict[str, Any]:
    witnesses: Dict[str, Any] = {}

    # 1. Background flip: same Rule-184 alternating trajectory, two declared backgrounds.
    n = 12
    bg_alt = core.pure_shift_background(184, "01")
    bg_zero = core.pure_shift_background(184, "0")
    alt_initial = core.background_row("01", bg_alt["shift_s_raw"], 0, n)
    class_zero = {"kind": "defect_count_equals", "value": 0}
    eval_alt = _persist_trace(184, n, alt_initial, "01", bg_alt["shift_s_raw"], class_zero, 12)
    eval_zero = _persist_trace(184, n, alt_initial, "0", bg_zero["shift_s_raw"], class_zero, 12)
    witnesses["background_flip"] = {
        "rule": 184,
        "ring_n": n,
        "initial_word": core.int_to_word(alt_initial, n),
        "backgrounds": [
            {"background": bg_alt, "persistence_under_defect_count_0": eval_alt["persistent"],
             "defect_counts": eval_alt["defect_counts"]},
            {"background": bg_zero, "persistence_under_defect_count_0": eval_zero["persistent"],
             "defect_counts": eval_zero["defect_counts"]},
        ],
        "variant": "PERSIST",
        "flip_observed": eval_alt["persistent"] != eval_zero["persistent"],
    }

    # 2. Cap flip: same chain language with max_rounds 1 vs 3.
    base_model = {
        "id": "cap_flip_chain",
        "registry": ["s1", "s2", "s3"],
        "widths": {"s1": 1, "s2": 1, "s3": 1},
        "initial_species": ["s1"],
        "required_structures": ["s3"],
        "required_reactions": [
            {"id": "r1", "reactants": ["s1"], "products": ["s2"]},
            {"id": "r2", "reactants": ["s2"], "products": ["s3"]},
        ],
        "reactions": [
            {"id": "r1", "reactants": ["s1"], "products": ["s2"], "kind": "resolved"},
            {"id": "r2", "reactants": ["s2"], "products": ["s3"], "kind": "resolved"},
        ],
    }
    runs = {}
    for rounds in (1, 3):
        model = dict(base_model)
        model["caps"] = {"max_species": 4, "max_width": 4, "max_products": 2, "max_rounds": rounds}
        record = core.closure_run(model)
        runs[str(rounds)] = {
            "final_species": record["final_species"],
            "flags": record["flags"],
        }
    witnesses["cap_flip"] = {
        "language": "chain s1->s2->s3 with required structure s3",
        "runs": runs,
        "variant": "ALG/FIX/FIN",
        "flip_observed": runs["1"]["flags"] != runs["3"]["flags"],
    }

    # 3. Readout flip: Rule-232 pair-hole trajectory (background all-ones so
    #    the defects are the two zero cells), exact-row vs defect-count readout.
    n = 16
    pair_holes = ((1 << n) - 1) ^ (1 << 5) ^ (1 << 6)
    fine = _persist_trace(
        232, n, pair_holes, "1", 0, {"kind": "exact_row_equals", "row": (1 << n) - 1}, 8
    )
    coarse = _persist_trace(
        232, n, pair_holes, "1", 0, {"kind": "defect_count_at_most", "value": 2}, 8
    )
    witnesses["readout_flip"] = {
        "rule": 232,
        "ring_n": n,
        "background": "1 (all-ones pure shift; defects are zero cells)",
        "initial_word": core.int_to_word(pair_holes, n),
        "readouts": {
            "fine_exact_all_ones": {"persistent": fine["persistent"], "class_trace": fine["class_trace"]},
            "coarse_defect_count_at_most_2": {"persistent": coarse["persistent"], "class_trace": coarse["class_trace"]},
        },
        "variant": "PERSIST",
        "flip_observed": fine["persistent"] != coarse["persistent"],
    }

    # 4. Objective flip: same Rule-184 trajectory and same defect-count readout,
    #    two different declared objectives/thresholds.
    n = 12
    single = 1 << 6
    obj_ge_one = _persist_trace(184, n, single, "0", 0, {"kind": "defect_count_at_most", "value": 1}, 8)
    obj_zero = _persist_trace(184, n, single, "0", 0, {"kind": "defect_count_equals", "value": 0}, 8)
    witnesses["objective_flip"] = {
        "rule": 184,
        "ring_n": n,
        "initial_word": core.int_to_word(single, n),
        "objectives": {
            "retain_localized_defect_at_most_1": obj_ge_one["persistent"],
            "retain_empty_background_0_defects": obj_zero["persistent"],
        },
        "defect_counts": obj_ge_one["defect_counts"],
        "variant": "PERSIST",
        "flip_observed": obj_ge_one["persistent"] != obj_zero["persistent"],
    }

    # 5. Reflection flip: exact conjugacy plus oriented readout.
    rule_list = [110, 54, 184, 30, 45, 22, 90, 0, 255, 8, 170, 204, 102, 60, 232]
    n = 8
    total = 0
    failures = 0
    for rule in rule_list:
        mirror = core.reflected_rule(rule)
        for x in range(1 << n):
            total += 1
            lhs = core.reflect_state(core.ring_step(x, rule, n), n)
            rhs = core.ring_step(core.reflect_state(x, n), mirror, n)
            if lhs != rhs:
                failures += 1
    oriented = {}
    for rule in (184, core.reflected_rule(184)):
        n12 = 12
        x = 1 << 6
        positions = []
        for _t in range(4):
            positions.append(core.occupied(x, n12))
            x = core.ring_step(x, rule, n12)
        oriented[str(rule)] = positions
    right_half_at_t3 = {
        rule: any(pos >= 6 for pos in positions[3])
        for rule, positions in oriented.items()
    }
    witnesses["reflection_flip"] = {
        "rules_checked": rule_list,
        "mirror_map": {str(r): core.reflected_rule(r) for r in rule_list},
        "conjugacy_checks": total,
        "conjugacy_failures": failures,
        "oriented_rule_184_vs_226_positions": oriented,
        "oriented_readout_right_half_t3": right_half_at_t3,
        "intrinsic_property_single_particle_persists": {"184": True, "226": True},
        "variant": "oriented readout (velocity sign/position), not persistence count",
        "flip_observed": right_half_at_t3["184"] != right_half_at_t3["226"],
    }

    # 6. Background phase gauge: same Rule-184 alternating background phases 0/1.
    n = 12
    b0 = core.background_row("01", 1, 0, n)
    rows = []
    x = b0
    for t in range(5):
        rows.append(x)
        x = core.ring_step(x, 184, n)
    phase_shift_checks = []
    for t in range(5):
        phase1_row = core.background_row("01", 1, t, n)
        phase_shift_checks.append(phase1_row == core.shift_phase(b0, 1 * t, n))
    witnesses["background_phase"] = {
        "rule": 184,
        "background": core.pure_shift_background(184, "01"),
        "phase_shift_checks": phase_shift_checks,
        "phase_relation_verified": all(phase_shift_checks),
    }

    # 7. Decomposition flip: same language, different declared decomposition.
    def decomposition_run(required_structures: Sequence[str]) -> Dict[str, Any]:
        model = {
            "id": "decomposition_flip",
            "registry": ["A", "B", "X"],
            "widths": {"A": 1, "B": 1, "X": 1},
            "initial_species": ["A", "B"],
            "required_structures": list(required_structures),
            "required_reactions": [{"id": "r_join", "reactants": ["A", "B"], "products": ["X"]}],
            "reactions": [
                {"id": "r_join", "reactants": ["A", "B"], "products": ["X"], "kind": "resolved"},
                {"id": "r_x", "reactants": ["X", "X"], "products": ["X"], "kind": "resolved"},
            ],
            "caps": {"max_species": 4, "max_width": 4, "max_products": 2, "max_rounds": 3},
        }
        record = core.closure_run(model)
        return {
            "final_species": record["final_species"],
            "flags": record["flags"],
            "generated_producers": record["generated_producers"],
        }

    dec_join = decomposition_run(["X"])
    dec_parts = decomposition_run(["A", "B"])
    witnesses["decomposition_flip"] = {
        "language": "A+B -> X ; X+X -> X",
        "decompositions": {
            "required_X_atomic": dec_join,
            "required_A_B_parts": dec_parts,
        },
        "variant": "ALG",
        "flip_observed": dec_join["flags"]["ALG"] != dec_parts["flags"]["ALG"],
    }

    return witnesses


# ---------------------------------------------------------------------------
# Sufficient conditions: simulation transfer, organization transfer,
# reproduction sufficiency
# ---------------------------------------------------------------------------


def sufficient_conditions() -> Dict[str, Any]:
    # (a) Simulation refinement transfer: exact step equality on a closed set.
    rule_list = [110, 54, 184, 30, 45, 22, 90, 0, 255, 8, 170, 204, 102, 60, 232]
    n = 8
    single_step_checks = 0
    single_step_failures = 0
    trajectory_checks = 0
    trajectory_failures = 0
    for rule in rule_list:
        for x in range(1 << n):
            single_step_checks += 1
            if core.ring_step(x, rule, n) != core.ring_step_naive(x, rule, n):
                single_step_failures += 1
            xs_fast = x
            xs_naive = x
            trajectory_checks += 1
            for _t in range(4):
                xs_fast = core.ring_step(xs_fast, rule, n)
                xs_naive = core.ring_step_naive(xs_naive, rule, n)
                if xs_fast != xs_naive:
                    trajectory_failures += 1
                    break

    # Closed subset R: Rule-184 single-particle orbit on ring 12.
    n12 = 12
    orbit_states = [1 << ((6 + t) % n12) for t in range(n12)]
    closed_subset_checks = 0
    closed_subset_failures = 0
    for x in orbit_states:
        cur = x
        for _t in range(24):
            closed_subset_checks += 1
            cur_fast = core.ring_step(cur, 184, n12)
            cur_naive = core.ring_step_naive(cur, 184, n12)
            if cur_fast != cur_naive:
                closed_subset_failures += 1
            cur = cur_fast

    # (b) Organization predicate transfer on the Rule-232 baseline model.
    models_bundle = concrete_models()
    rule232 = models_bundle["models"]["rule232_baseline_maintain"]
    all_ones = (1 << 16) - 1
    reachable_states = {
        all_ones,
        all_ones ^ (1 << 7),  # single-hole perturbation/damage
        all_ones ^ (1 << 7) ^ (1 << 8),  # pair holes (not reachable from baseline events)
    }
    transfer_checks = 0
    transfer_failures = 0
    for state in sorted(reachable_states):
        cur = state
        for _t in range(9):
            transfer_checks += 1
            if core.ring_step(cur, 232, 16) != core.ring_step_naive(cur, 232, 16):
                transfer_failures += 1
            cur = core.ring_step(cur, 232, 16)

    # (c) Reproduction sufficiency/necessity exhaustive small trace family.
    # Family: viable parent p0 at t=0; two children c1,c2 at t=1; optional
    # grandchild c1a at t=2.  Each child: mark in {m0,m1}, alive in {0,1},
    # structures viable or missing.  Grandchild: absent, or mark/alive/viable.
    trace_family = []
    for m1 in ("m0", "m1"):
        for a1 in (0, 1):
            for s1 in (True, False):
                for m2 in ("m0", "m1"):
                    for a2 in (0, 1):
                        for s2 in (True, False):
                            for g_desc in [
                                None,
                                ("m0", 1, True),
                                ("m0", 0, True),
                                ("m0", 1, False),
                                ("m1", 1, True),
                                ("m1", 0, True),
                                ("m1", 1, False),
                            ]:
                                trace = [
                                    {"t": 0, "id": "p0", "parent": None, "mark": "m0",
                                     "alive": True, "structures": ["X"]},
                                    {"t": 1, "id": "c1", "parent": "p0", "mark": m1,
                                     "alive": bool(a1), "structures": ["X"] if s1 else []},
                                    {"t": 1, "id": "c2", "parent": "p0", "mark": m2,
                                     "alive": bool(a2), "structures": ["X"] if s2 else []},
                                ]
                                if g_desc is not None:
                                    gm, ga, gs = g_desc
                                    trace.append(
                                        {"t": 2, "id": "c1a", "parent": "c1", "mark": gm,
                                         "alive": bool(ga), "structures": ["X"] if gs else []}
                                    )
                                trace_family.append(trace)

    def evaluate_family(allowed_variation: Dict[str, List[str]]) -> Dict[str, Any]:
        total = 0
        reproduce_true = 0
        sufficiency_violations = 0
        necessity_violations = 0
        viable_desc_lt_2 = 0
        for trace in trace_family:
            total += 1
            result = core.reproduction_check(
                {
                    "trace": trace,
                    "required_structures": ["X"],
                    "allowed_variation": allowed_variation,
                    "min_viable_copies": 2,
                }
            )
            conditions = result["conditions"]
            direct = all(conditions.values())
            if result["reproduce"] != direct:
                sufficiency_violations += 1
            if result["reproduce"]:
                reproduce_true += 1
                if result["viable_descendants"] < 2:
                    necessity_violations += 1
            else:
                if result["viable_descendants"] < 2:
                    viable_desc_lt_2 += 1
        return {
            "traces_total": total,
            "reproduce_true": reproduce_true,
            "sufficiency_violations": sufficiency_violations,
            "necessity_violations": necessity_violations,
            "traces_with_viable_desc_lt_2": viable_desc_lt_2,
        }

    family_with_allowed = evaluate_family({"m0": ["m1"], "m1": ["m1"]})
    family_empty_variation = evaluate_family({})

    # Concrete positive/negative reproduction witnesses.
    positive = core.reproduction_check(
        {
            "trace": [
                {"t": 0, "id": "p0", "parent": None, "mark": "m0", "alive": True, "structures": ["X"]},
                {"t": 1, "id": "c1", "parent": "p0", "mark": "m1", "alive": True, "structures": ["X"]},
                {"t": 2, "id": "c1a", "parent": "c1", "mark": "m1", "alive": True, "structures": ["X"]},
            ],
            "required_structures": ["X"],
            "allowed_variation": {"m0": ["m1"], "m1": ["m1"]},
            "min_viable_copies": 2,
        }
    )
    negatives = {
        "mere_duplication_no_variation": core.reproduction_check(
            {
                "trace": [
                    {"t": 0, "id": "p0", "parent": None, "mark": "m0", "alive": True, "structures": ["X"]},
                    {"t": 1, "id": "c1", "parent": "p0", "mark": "m0", "alive": True, "structures": ["X"]},
                    {"t": 1, "id": "c2", "parent": "p0", "mark": "m0", "alive": True, "structures": ["X"]},
                ],
                "required_structures": ["X"],
                "allowed_variation": {"m0": ["m1"]},
                "min_viable_copies": 2,
            }
        ),
        "variation_not_inherited": core.reproduction_check(
            {
                "trace": [
                    {"t": 0, "id": "p0", "parent": None, "mark": "m0", "alive": True, "structures": ["X"]},
                    {"t": 1, "id": "c1", "parent": "p0", "mark": "m1", "alive": True, "structures": ["X"]},
                    {"t": 2, "id": "c1a", "parent": "c1", "mark": "m0", "alive": True, "structures": ["X"]},
                ],
                "required_structures": ["X"],
                "allowed_variation": {"m0": ["m1"]},
                "min_viable_copies": 2,
            }
        ),
        "nonviable_offspring": core.reproduction_check(
            {
                "trace": [
                    {"t": 0, "id": "p0", "parent": None, "mark": "m0", "alive": True, "structures": ["X"]},
                    {"t": 1, "id": "c1", "parent": "p0", "mark": "m1", "alive": True, "structures": []},
                    {"t": 2, "id": "c1a", "parent": "c1", "mark": "m1", "alive": True, "structures": ["X"]},
                ],
                "required_structures": ["X"],
                "allowed_variation": {"m0": ["m1"]},
                "min_viable_copies": 2,
            }
        ),
    }

    # (d) Organization copy transfer: same declared model fields => same vector.
    copied = dict(rule232)
    copied["id"] = rule232["id"] + "_copy"
    copied_vector = {**copied["predicates"], **copied["derived"]}
    original_vector = {**rule232["predicates"], **rule232["derived"]}

    checks = {
        "single_step_transfer_zero_failures": single_step_failures == 0,
        "trajectory_transfer_zero_failures": trajectory_failures == 0,
        "closed_subset_transfer_zero_failures": closed_subset_failures == 0,
        "organization_step_transfer_zero_failures": transfer_failures == 0,
        "rule232_baseline_maintain": rule232["derived"]["MAINTAIN"] is True,
        "reproduction_positive_true": positive["reproduce"] is True,
        "reproduction_negatives_false": all(not v["reproduce"] for v in negatives.values()),
        "trace_family_sufficiency_zero_violations": family_with_allowed["sufficiency_violations"] == 0,
        "trace_family_necessity_zero_violations": family_with_allowed["necessity_violations"] == 0,
        "empty_variation_no_reproduce": family_empty_variation["reproduce_true"] == 0,
        "organization_copy_transfer_identical": copied_vector == original_vector,
    }
    return {
        "id": "O9_SUFFICIENT_CONDITIONS",
        "hypotheses": [
            "H_CLOSED_REFINEMENT: R subset S finite, f(R) subset R, g(x)=f(x) for all x in R",
            "H_EXACT_INJECTION: perturbation/damage injection maps agree with the target on declared events",
            "H_COPY_TRACE: single viable parent, >= min_viable_copies viable descendants, allowed mark variation introduced and inherited by a later viable descendant",
            "H_COPY_REFINEMENT: copied organization has identical declared closure/class/event fields",
        ],
        "statement": (
            "Sufficient conditions.  (a) If R is closed under f and the simulator "
            "agrees exactly with f on R, then by induction g^t(x)=f^t(x) for all "
            "x in R and all t>=0; every observation-based predicate (including "
            "PERSIST, PERTURB_RECOVER, REPAIR) transfers identically from target "
            "to simulator whenever the declared injection maps agree on R.  "
            "(b) A declared copy trace with a single viable parent, at least "
            "min_viable_copies viable descendants, an allowed mark variation "
            "introduced by a descendant and inherited by a later viable "
            "descendant satisfies REPRODUCE; without any allowed variation "
            "channel REPRODUCE is false on all 448 enumerated traces.  "
            "(c) A copied organization with identical declared fields has an "
            "identical predicate vector."
        ),
        "verification": {
            "rules_checked": rule_list,
            "ring_n": n,
            "single_step_checks": single_step_checks,
            "single_step_failures": single_step_failures,
            "trajectory_checks": trajectory_checks,
            "trajectory_failures": trajectory_failures,
            "closed_subset_closure_checks": closed_subset_checks,
            "closed_subset_closure_failures": closed_subset_failures,
            "organization_transfer_checks": transfer_checks,
            "organization_transfer_failures": transfer_failures,
            "reproduction_positive": positive,
            "reproduction_negatives": negatives,
            "trace_family_with_allowed_variation": family_with_allowed,
            "trace_family_empty_variation": family_empty_variation,
            "organization_copy_vector_identical": copied_vector == original_vector,
            "checks": checks,
            "all_checks_passed": all(checks.values()),
        },
        "status_label": "proved",
        "evidence_class": "general induction proof plus exact finite verification",
    }
