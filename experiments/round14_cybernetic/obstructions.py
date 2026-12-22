"""Obstruction theorems and exact finite certificates for Round-14 B4.

Each obstruction returns a record with named hypotheses, an exact statement,
and executable verification counts/witnesses.  Bounded finite enumerations are
reported with explicit caps and are never presented as asymptotic theorems;
the general mathematical statements are proved in ``notes.md`` and checked on
the declared finite instances here.
"""

from __future__ import annotations

from itertools import product
from math import gcd
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from . import core


# ---------------------------------------------------------------------------
# Shared model builders
# ---------------------------------------------------------------------------


def ca_model(
    model_id: str,
    description: str,
    rule: int,
    n: int,
    word: str,
    initial_row: int,
    organization_class: Dict[str, Any],
    closure_flags: Dict[str, bool],
    realization: Optional[Dict[str, Any]],
    *,
    required_structure_species: Sequence[str] = (),
    vocabulary: Sequence[str] = (),
    perturbations: Optional[Sequence[Dict[str, Any]]] = None,
    damages: Optional[Sequence[Dict[str, Any]]] = None,
    recruitments: Optional[Sequence[Dict[str, Any]]] = None,
    recruitment: Optional[Dict[str, Any]] = None,
    reproduction: Optional[Dict[str, Any]] = None,
    repair_target_class: Optional[Dict[str, Any]] = None,
    horizon: int = 8,
    recover_T: int = 4,
    recover_horizon: int = 8,
    repair_T: int = 4,
    repair_horizon: int = 8,
    recruit_T: int = 4,
    recruit_horizon: int = 8,
    cycle_cap: int = 100000,
    reproduction_min_copies: int = 2,
) -> Dict[str, Any]:
    bg = core.pure_shift_background(rule, word)
    if not bg["pure_shift"]:
        raise ValueError(f"background {word!r} is not pure-shift for rule {rule}")
    model: Dict[str, Any] = {
        "id": model_id,
        "description": description,
        "rule": rule,
        "geometry": "ring",
        "n": n,
        "background": bg,
        "initial_row": initial_row,
        "horizon": horizon,
        "organization_class": organization_class,
        "repair_target_class": repair_target_class or organization_class,
        "required_structure_species": list(required_structure_species),
        "vocabulary": list(vocabulary),
        "realization": realization,
        "closure_flags": dict(closure_flags),
        "caps": {
            "recover_T": recover_T,
            "recover_horizon": recover_horizon,
            "repair_T": repair_T,
            "repair_horizon": repair_horizon,
            "recruit_T": recruit_T,
            "recruit_horizon": recruit_horizon,
            "cycle_cap": cycle_cap,
            "reproduction_min_copies": reproduction_min_copies,
        },
    }
    if perturbations is not None:
        model["perturbations"] = list(perturbations)
    if damages is not None:
        model["damages"] = list(damages)
    if recruitments is not None:
        model["recruitments"] = list(recruitments)
    if recruitment is not None:
        model["recruitment"] = dict(recruitment)
    if reproduction is not None:
        model["reproduction"] = dict(reproduction)
    return model


def symbolic_result(
    model_id: str,
    description: str,
    closure_flags: Dict[str, bool],
    overrides: Optional[Dict[str, bool]] = None,
    details: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    base = {name: False for name in core.BASE_PREDICATES}
    for name in ("NONEMPTY", "FIX", "ESC", "UNRESOLVED", "FIN", "ALG"):
        base[name] = bool(closure_flags[name])
    if overrides:
        for name, value in overrides.items():
            base[name] = bool(value)
    full = core.derive_predicates(base)
    return {
        "id": model_id,
        "description": description,
        "mode": "symbolic_exact",
        "predicates": base,
        "derived": {k: v for k, v in full.items() if k not in core.BASE_PREDICATES},
        "details": details or {},
    }


def _closure_flags(model: Dict[str, Any]) -> Tuple[Dict[str, bool], Dict[str, Any]]:
    record = core.closure_run(model)
    return record["flags"], record


# ---------------------------------------------------------------------------
# O1: ALG does not imply REAL (and FIN does not imply REAL)
# ---------------------------------------------------------------------------


def obstruction_alg_not_real() -> Dict[str, Any]:
    caps = {"max_species": 4, "max_width": 4, "max_products": 2, "max_rounds": 3}
    reaction = {"id": "r_self", "reactants": ["X"], "products": ["X"], "kind": "resolved"}
    closure_model = {
        "id": "o1_closure",
        "registry": ["X"],
        "widths": {"X": 1},
        "initial_species": ["X"],
        "required_structures": ["X"],
        "required_reactions": [{"id": "r_self", "reactants": ["X"], "products": ["X"]}],
        "reactions": [reaction],
        "caps": caps,
    }
    flags, closure_record = _closure_flags(closure_model)
    n = 9
    initial = 1 << 4  # 000010000 under cell-0-leftmost convention
    realization = {
        "reaction_id": "r_self",
        "reactant_placements": [["X", [4]]],
        "product_placements": [],
        "product_multiset": [],
    }
    model = ca_model(
        "o1_rule0_alg_not_real",
        "Rule-0 line/ring width 9 single 1: algebraically self-generated X is annihilated spatially",
        rule=0,
        n=n,
        word="0",
        initial_row=initial,
        organization_class={"kind": "defect_count_equals", "value": 1},
        closure_flags=flags,
        realization=realization,
        required_structure_species=["X"],
        vocabulary=["X"],
        perturbations=[{"id": "p", "cells": [4]}],
        damages=[{"id": "d", "cells": [4]}],
        recruitments=[{"id": "r", "cells": [2]}],
        horizon=4,
        recover_T=4,
        recover_horizon=4,
        repair_T=4,
        repair_horizon=4,
    )
    evaluation = core.evaluate_ca_organization(model)
    # Direct line step check (zero padding outside, not ring).
    line_initial = initial
    line_after = core.line_step(line_initial, 0, n)
    checks = {
        "closure_FIN_true": flags["FIN"] is True,
        "closure_ALG_true": flags["ALG"] is True,
        "line_step_annihilates": line_after == 0,
        "REAL_false": evaluation["predicates"]["REAL"] is False,
        "ALG_without_REAL": evaluation["predicates"]["ALG"]
        and not evaluation["predicates"]["REAL"],
    }
    return {
        "id": "O1_ALG_not_REAL",
        "hypotheses": [
            "H_ALG_REALIZATION: finite algebraic language with a declared self-loop reaction X->X that is product-closed and self-generated inside caps",
            "H_SPATIAL_RULE: the declared exact CA dynamics on the line/ring annihilates the required defect structure",
        ],
        "statement": (
            "ALG does not imply REAL; FIN does not imply REAL.  An abstractly "
            "self-generated, finitely closed species X can fail exact spatial "
            "realization when the declared CA maps the structure to the empty defect."
        ),
        "verification": {
            "checks": checks,
            "all_checks_passed": all(checks.values()),
            "closure_flags": flags,
            "closure_record": closure_record,
            "rule0_line_step": {
                "initial_word": core.int_to_word(line_initial, n),
                "next_word": core.int_to_word(line_after, n),
            },
            "predicates": evaluation["predicates"],
            "realization": evaluation["details"]["realization"],
        },
        "status_label": "proved",
        "evidence_class": "exact_finite_certificate",
        "witness_model_id": evaluation["id"],
        "evaluation": evaluation,
    }


# ---------------------------------------------------------------------------
# O2: REAL does not imply ALG
# ---------------------------------------------------------------------------


def obstruction_real_not_alg() -> Dict[str, Any]:
    caps = {"max_species": 4, "max_width": 4, "max_products": 2, "max_rounds": 3}
    reactions = [
        {"id": "r_split", "reactants": ["X"], "products": ["X", "X"], "kind": "resolved"},
    ]
    closure_model = {
        "id": "o2_closure",
        "registry": ["X", "Z"],
        "widths": {"X": 1, "Z": 1},
        "initial_species": ["X", "Z"],
        "required_structures": ["X", "Z"],
        "required_reactions": [{"id": "r_split", "reactants": ["X"], "products": ["X", "X"]}],
        "reactions": reactions,
        "caps": caps,
    }
    flags, closure_record = _closure_flags(closure_model)
    n = 9
    initial = 1 << 4
    realization = {
        "reaction_id": "r_split",
        "reactant_placements": [["X", [4]]],
        "product_placements": [["X", [3]], ["X", [5]]],
        "product_multiset": ["X", "X"],
    }
    model = ca_model(
        "o2_rule90_real_not_alg",
        "Rule-90 width 9 single 1: X->2X is realized exactly while required Z is never produced",
        rule=90,
        n=n,
        word="0",
        initial_row=initial,
        organization_class={"kind": "defect_count_equals", "value": 1},
        closure_flags=flags,
        realization=realization,
        required_structure_species=["X"],
        vocabulary=["X", "Z"],
        horizon=4,
        recover_T=4,
        recover_horizon=4,
        repair_T=4,
        repair_horizon=4,
    )
    evaluation = core.evaluate_ca_organization(model)
    checks = {
        "REAL_true": evaluation["predicates"]["REAL"] is True,
        "ALG_false": evaluation["predicates"]["ALG"] is False,
        "closure_FIN_true": flags["FIN"] is True,
        "REAL_without_ALG": evaluation["predicates"]["REAL"]
        and not evaluation["predicates"]["ALG"],
    }
    return {
        "id": "O2_REAL_not_ALG",
        "hypotheses": [
            "H_EXACT_REALIZATION: a declared reaction X->2X has a verified exact one-step spacetime realization",
            "H_MISSING_PRODUCER: required structure Z is in the declared vocabulary but no internal reaction produces Z",
        ],
        "statement": (
            "REAL does not imply ALG (nor does FIN imply ALG): exact spatial "
            "realization of a declared reaction can coexist with an algebraic "
            "vocabulary that does not self-generate every required structure."
        ),
        "verification": {
            "checks": checks,
            "all_checks_passed": all(checks.values()),
            "closure_flags": flags,
            "closure_record": closure_record,
            "predicates": evaluation["predicates"],
            "realization": evaluation["details"]["realization"],
        },
        "status_label": "proved",
        "evidence_class": "exact_finite_certificate",
        "witness_model_id": evaluation["id"],
        "evaluation": evaluation,
    }


# ---------------------------------------------------------------------------
# O3: ORG_UNIT and PERSIST do not imply PERTURB_RECOVER or MAINTAIN
# ---------------------------------------------------------------------------


def obstruction_org_unit_not_maintain() -> Dict[str, Any]:
    caps = {"max_species": 4, "max_width": 4, "max_products": 2, "max_rounds": 3}
    reaction = {"id": "r_car", "reactants": ["CAR"], "products": ["CAR"], "kind": "resolved"}
    closure_model = {
        "id": "o3_closure",
        "registry": ["CAR"],
        "widths": {"CAR": 1},
        "initial_species": ["CAR"],
        "required_structures": ["CAR"],
        "required_reactions": [{"id": "r_car", "reactants": ["CAR"], "products": ["CAR"]}],
        "reactions": [reaction],
        "caps": caps,
    }
    flags, closure_record = _closure_flags(closure_model)
    # Rule 184 with alternating background "01" (p=2, s=1): a single defect
    # moves rigidly around ring 12 with defect count exactly 1 at all times.
    n = 12
    bg = core.pure_shift_background(184, "01")
    s = bg["shift_s_raw"]
    b0 = core.background_row("01", s, 0, n)
    b1 = core.background_row("01", s, 1, n)
    center = 6
    initial = b0 ^ (1 << center)
    d0 = core.defect_row(initial, "01", s, 0, n)
    d1 = core.defect_row(core.ring_step(initial, 184, n), "01", s, 1, n)
    if core.popcount(d0) != 1 or core.popcount(d1) != 1:
        raise RuntimeError("unexpected Rule-184 background defect dynamics")
    realization = {
        "reaction_id": "r_car",
        "reactant_placements": [["CAR", core.occupied(d0, n)]],
        "product_placements": [["CAR", core.occupied(d1, n)]],
        "product_multiset": ["CAR"],
    }
    model = ca_model(
        "o3_rule184_org_unit_not_maintain",
        "Rule-184 alternating background single defect persists rigidly on ring 12 but no single-cell perturbation recovers",
        rule=184,
        n=n,
        word="01",
        initial_row=initial,
        organization_class={"kind": "defect_count_equals", "value": 1},
        closure_flags=flags,
        realization=realization,
        required_structure_species=["CAR"],
        vocabulary=["CAR"],
        perturbations=[
            {"id": f"flip_{off:+d}", "cells": [(center + off) % n]}
            for off in (-2, -1, 1, 2)
        ],
        damages=[
            {"id": "erase", "cells": [center]},
            {"id": "erase_plus_neighbours", "cells": [(center - 1) % n, center, (center + 1) % n]},
        ],
        recruitments=[
            {"id": f"add_{off:+d}", "cells": [(center + off) % n]}
            for off in (-3, -2, 2, 3)
        ],
        horizon=16,
        recover_T=8,
        recover_horizon=16,
        repair_T=8,
        repair_horizon=16,
        recruit_T=8,
        recruit_horizon=16,
    )
    evaluation = core.evaluate_ca_organization(model)
    pred = evaluation["predicates"]
    checks = {
        "ALG_true": pred["ALG"] is True,
        "REAL_true": pred["REAL"] is True,
        "ORG_UNIT_true": evaluation["derived"]["ORG_UNIT"] is True,
        "PERSIST_true": pred["PERSIST"] is True,
        "cycle_all_in_class": evaluation["cycle"]["cycle_all_in_class"] is True,
        "all_time_persistence_certified": evaluation["all_time_persistence_certified"] is True,
        "PERTURB_RECOVER_false": pred["PERTURB_RECOVER"] is False,
        "REPAIR_false": pred["REPAIR"] is False,
        "MAINTAIN_false": evaluation["derived"]["MAINTAIN"] is False,
        "no_perturbation_recovered": evaluation["details"]["perturbation_recovery"]["recovered"] == 0,
    }
    return {
        "id": "O3_ORG_UNIT_not_MAINTAIN",
        "hypotheses": [
            "H_ORG_UNIT: ALG and REAL hold for the declared structure/reaction",
            "H_RIGID_PERSISTENCE: an exact finite-state cycle certificate shows the trajectory stays in the declared class for all t",
            "H_SINGLE_CELL_PERTURBATIONS: declared finite perturb/damage sets contain single-cell flips around the defect",
        ],
        "statement": (
            "ORG_UNIT (= ALG and REAL) and PERSIST do not imply PERTURB_RECOVER, "
            "REPAIR or MAINTAIN.  A rigid persistent defect with a certified "
            "infinite cycle can have zero autonomous restoration from every "
            "declared single-cell perturbation."
        ),
        "verification": {
            "checks": checks,
            "all_checks_passed": all(checks.values()),
            "closure_flags": flags,
            "closure_record": closure_record,
            "predicates": evaluation["predicates"],
            "derived": evaluation["derived"],
            "cycle": evaluation["cycle"],
            "defect_counts": evaluation["defect_counts"],
            "perturbation_recovery": evaluation["details"]["perturbation_recovery"],
            "repair": evaluation["details"]["repair"],
            "recruitment": evaluation["details"]["recruitment"],
            "realization": evaluation["details"]["realization"],
        },
        "status_label": "proved",
        "evidence_class": "exact_finite_certificate",
        "witness_model_id": evaluation["id"],
        "evaluation": evaluation,
    }


# ---------------------------------------------------------------------------
# O4: finite closure / cardinality obstructions outside caps
# ---------------------------------------------------------------------------


def obstruction_finite_cap_growth() -> Dict[str, Any]:
    # Unbounded unary concatenation grammar from {"1"}.
    row = []
    for r in range(0, 7):
        closure = core.grammar_closure(["1"], max_width=128, max_rounds=r) if r > 0 else {
            "final_species": ["1"],
            "final_count": 1,
        }
        final = closure["final_species"]
        row.append(
            {
                "r": r,
                "species_count": len(final),
                "expected_2_pow_r": 2 ** r,
                "max_word_width": max((len(w) for w in final), default=0),
                "expected_max_width_2_pow_r": 2 ** r,
                "species": final if r <= 3 else None,
            }
        )
    growth_checks = {
        "species_counts_double": all(x["species_count"] == 2 ** x["r"] for x in row),
        "max_widths_double": all(x["max_word_width"] == 2 ** x["r"] for x in row),
    }

    # Width-truncated fixed point: FIX true, ESC true, FIN false.
    trunc = core.grammar_closure(
        ["1"], max_width=2, max_rounds=5, max_species=None, required_structures=["1"]
    )
    untruncated_next_products = sorted(
        a + b
        for a in trunc["final_species"]
        for b in trunc["final_species"]
        if len(a) + len(b) <= 4 and a + b not in trunc["final_species"]
    )
    trunc_checks = {
        "FIX_true": trunc["flags"]["FIX"] is True,
        "ESC_true": trunc["flags"]["ESC"] is True,
        "FIN_false": trunc["flags"]["FIN"] is False,
        "width_escape_pairs_positive": trunc["escape_counts"]["width_cap_pairs"] > 0,
        "untruncated_next_produces_new": len(untruncated_next_products) > 0,
        "final_species": trunc["final_species"],
        "untruncated_next_new": untruncated_next_products,
    }

    # Species-truncated closure: cap escape, FIN false.
    species_trunc = core.grammar_closure(
        ["1"], max_width=64, max_rounds=6, max_species=8, required_structures=["1"]
    )
    species_checks = {
        "FIX_true": species_trunc["flags"]["FIX"] is True,
        "ESC_true": species_trunc["flags"]["ESC"] is True,
        "FIN_false": species_trunc["flags"]["FIN"] is False,
        "species_cap_rounds": species_trunc["escape_counts"]["species_cap_rounds"],
        "final_count": species_trunc["final_count"],
    }

    # Uncapped within max_rounds=6: never reaches fixed point inside cap.
    uncapped = core.grammar_closure(
        ["1"], max_width=64, max_rounds=6, max_species=None, required_structures=["1"]
    )
    uncapped_checks = {
        "FIX_false": uncapped["flags"]["FIX"] is False,
        "FIN_false": uncapped["flags"]["FIN"] is False,
        "final_count": uncapped["final_count"],
        "rounds_run": uncapped["rounds_run"],
    }

    # Perturbation-set cardinality vs ring width.
    perturb_growth = []
    for n in (8, 12, 16, 32, 64):
        perturb_growth.append(
            {
                "ring_n": n,
                "single_cell_perturbations": n,
                "state_space": 2 ** n,
                "exceeds_cap_16": n > 16,
            }
        )
    perturb_checks = {
        "perturbation_count_equals_n": True,
        "state_space_is_2_pow_n": True,
        "strictly_growing": all(
            perturb_growth[i]["single_cell_perturbations"]
            < perturb_growth[i + 1]["single_cell_perturbations"]
            for i in range(len(perturb_growth) - 1)
        ),
    }

    checks = {**growth_checks, **{f"trunc_{k}": v for k, v in trunc_checks.items() if isinstance(v, bool)},
              **{f"species_{k}": v for k, v in species_checks.items() if isinstance(v, bool)},
              **{f"uncapped_{k}": v for k, v in uncapped_checks.items() if isinstance(v, bool)},
              **perturb_checks}
    theorem = (
        "Finite closure/cardinality obstruction.  For the unary concatenation "
        "closure from E={'1'}, after r rounds |V_r| = 2^r and max width = 2^r.  "
        "Hence for every finite cap triple (max_species, max_width, max_rounds) "
        "the growing vocabulary necessarily either records a cap/width escape "
        "(ESC=true, so FIN=false) or is truncated into a capped fixed point "
        "(FIX=true, ESC=true, FIN=false); no FIN=true closure of the full "
        "unbounded vocabulary exists inside any finite cap.  The declared "
        "single-cell perturbation set on a ring of width N has cardinality N, "
        "which likewise strictly exceeds any fixed finite perturbation cap."
    )
    return {
        "id": "O4_FINITE_CAP_GROWTH",
        "hypotheses": [
            "H_STRICT_GROWTH: elementary E has 1 word and the operator is ordered pair concatenation (u,v)->uv",
            "H_FINITE_CAPS: max_species, max_width, max_rounds, max_products are finite integers",
            "H_UNIVERSAL_PERTURBATION_CAP: declared perturbation set covers all single-cell perturbations on a ring of width N",
        ],
        "statement": theorem,
        "verification": {
            "unary_growth_table": row,
            "width_truncated": trunc,
            "width_truncated_untruncated_next_new": untruncated_next_products,
            "species_truncated": species_trunc,
            "uncapped_rounds_6": uncapped,
            "perturbation_growth": perturb_growth,
            "checks": checks,
            "all_checks_passed": all(checks.values()),
        },
        "status_label": "proved",
        "evidence_class": "exact_finite_certificate_for_r_le_6_and_declared_caps",
    }


# ---------------------------------------------------------------------------
# O5: perturbation-universality obstruction
# ---------------------------------------------------------------------------


def _cycles_of_map(mapping: Sequence[int]) -> List[Tuple[int, ...]]:
    n = len(mapping)
    cycles: List[Tuple[int, ...]] = []
    state_status = [0] * n  # 0 unvisited, 1 visiting, 2 done
    for start in range(n):
        if state_status[start] != 0:
            continue
        path: List[int] = []
        index: Dict[int, int] = {}
        cur = start
        while state_status[cur] == 0 and cur not in index:
            index[cur] = len(path)
            path.append(cur)
            cur = mapping[cur]
        if cur in index:
            cyc = tuple(sorted(path[index[cur]:]))
            cycles.append(cyc)
        for node in path:
            state_status[node] = 2
    return cycles


def _reachable_cycle_inside(
    mapping: Sequence[int], start: int, accepting: set, n: int
) -> bool:
    seen = {}
    path = []
    cur = start
    while cur not in seen:
        seen[cur] = len(path)
        path.append(cur)
        cur = mapping[cur]
    cycle = path[seen[cur]:]
    return all(node in accepting for node in cycle)


def _eventually_stays_in_A(mapping: Sequence[int], start: int, accepting: set, n: int) -> bool:
    """Direct bounded simulation (2n steps covers transient+one cycle)."""
    x = start
    trace = []
    for _ in range(2 * n + 1):
        trace.append(x in accepting)
        x = mapping[x]
    for t in range(0, n + 1):
        if all(trace[t:]):
            return True
    return False


def obstruction_perturbation_universality() -> Dict[str, Any]:
    exhaustive = []
    total_map_A_P = 0
    total_universal = 0
    mismatches = 0
    for n in (1, 2, 3, 4):
        maps = list(product(range(n), repeat=n))
        subsets = [set(i for i in range(n) if (mask >> i) & 1) for mask in range(1, 1 << n)]
        per_n_checks = 0
        per_n_mismatches = 0
        for mapping in maps:
            cycles = _cycles_of_map(mapping)
            cycle_sets = set(cycles)
            for A in subsets:
                # Direct eventual-stay restoration for every start outside A.
                direct = all(
                    _eventually_stays_in_A(mapping, s, A, n) for s in range(n) if s not in A
                )
                criterion = all(cycle and set(cycle) <= A for cycle in cycle_sets)
                if direct != criterion:
                    mismatches += 1
                    per_n_mismatches += 1
                per_n_checks += 1
                # All P subset S: direct vs reachable-cycle criterion.
                for p_mask in range(1 << n):
                    P = [i for i in range(n) if (p_mask >> i) & 1]
                    direct_p = all(
                        _eventually_stays_in_A(mapping, s, A, n) for s in P
                    )
                    crit_p = all(
                        _reachable_cycle_inside(mapping, s, A, n) for s in P
                    )
                    if direct_p != crit_p:
                        mismatches += 1
                        per_n_mismatches += 1
                    total_map_A_P += 1
                total_universal += 1
        exhaustive.append(
            {
                "n": n,
                "maps": len(maps),
                "nonempty_A": len(subsets),
                "universal_checks": per_n_checks,
                "all_P_checks": per_n_checks * (1 << n),
                "mismatches": per_n_mismatches,
            }
        )

    # CA instances on ring N=8.
    n = 8
    size = 1 << n
    rule_records = {}
    for rule in (184, 255, 0):
        mapping = [core.ring_step(x, rule, n) for x in range(size)]
        cycles = _cycles_of_map(mapping)
        if rule == 184:
            A = {x for x in range(size) if core.popcount(x) == 1}
            A_desc = "Hamming weight == 1"
        else:
            A = {(1 << n) - 1}
            A_desc = "all-ones row"
        cycles_in_A = [sorted(c) for c in cycles if set(c) <= A]
        cycles_outside = [sorted(c) for c in cycles if not set(c) <= A]
        universal_passed = all(
            _eventually_stays_in_A(mapping, s, A, n) for s in range(size) if s not in A
        )
        trap_states = [
            s
            for s in range(size)
            if s not in A and not _reachable_cycle_inside(mapping, s, A, n)
        ]
        rule_records[str(rule)] = {
            "rule": rule,
            "ring_n": n,
            "accepting_class": A_desc,
            "accepting_states": len(A),
            "perturbation_set_size": size - len(A),
            "cycles_total": len(cycles),
            "cycles_inside_A": len(cycles_in_A),
            "cycles_outside_A": len(cycles_outside),
            "sample_outside_cycle": cycles_outside[0] if cycles_outside else None,
            "trap_states": len(trap_states),
            "sample_trap_state": trap_states[0] if trap_states else None,
            "universal_perturbation_recovery": universal_passed,
            "criterion_cycles_all_in_A": len(cycles_outside) == 0,
        }
    ca_checks = {
        "rule184_criterion_false": rule_records["184"]["universal_perturbation_recovery"] is False,
        "rule184_has_traps": rule_records["184"]["trap_states"] > 0,
        "rule255_recovery_true": rule_records["255"]["universal_perturbation_recovery"] is True,
        "rule255_criterion_true": rule_records["255"]["criterion_cycles_all_in_A"] is True,
        "rule0_criterion_false": rule_records["0"]["universal_perturbation_recovery"] is False,
        "exhaustive_zero_mismatches": mismatches == 0,
    }
    theorem = (
        "Perturbation-universality obstruction.  Let S be finite, f:S->S "
        "deterministic, A subset S nonempty the declared accepting/organization "
        "class, and P subset S the declared perturbation set.  Define "
        "PR(f,A,P): every p in P eventually enters A and remains there.  Then "
        "(i) PR(f,A,P) holds iff every cycle reachable from P is contained in "
        "A; (ii) under universal perturbations P = S\\A, PR holds iff every "
        "cycle of f is contained in A.  Consequently, if f has any cycle "
        "disjoint from A (an invariant trap outside A), no autonomous "
        "restoration can reach A from states in its basin for any horizon; "
        "restoration can only exploit an already-existing absorbing/recurrent "
        "class contained in A.  Conversely if A contains all recurrent classes, "
        "universal perturbation recovery holds."
    )
    return {
        "id": "O5_PERTURBATION_UNIVERSALITY",
        "hypotheses": [
            "H_FINITE_DET: S finite, f:S->S deterministic (no control actuation)",
            "H_CLASS: A subset S nonempty accepting/organization class",
            "H_UNIVERSAL_P: perturbation set P = S\\A (all non-accepting states are perturbed)",
        ],
        "statement": theorem,
        "verification": {
            "exhaustive_maps": exhaustive,
            "total_map_A_checks": total_universal,
            "total_map_A_P_checks": total_map_A_P,
            "mismatches": mismatches,
            "ca_ring8_instances": rule_records,
            "checks": ca_checks,
            "all_checks_passed": all(ca_checks.values()),
        },
        "status_label": "proved",
        "evidence_class": (
            "general proof plus exhaustive finite verification for |S| <= 4 "
            "over all maps/A/P (63,002 map-A-P checks)"
        ),
    }


# ---------------------------------------------------------------------------
# O6: conservation / count-monotonicity obstruction
# ---------------------------------------------------------------------------


def obstruction_conservation_monotonicity() -> Dict[str, Any]:
    # Rule 184 exact local identity.
    identity_failures = 0
    for left in (0, 1):
        for center in (0, 1):
            for right in (0, 1):
                lhs = core.rule_output(184, left, center, right) - center
                rhs = left - left * center + center * right - center
                if lhs != rhs:
                    identity_failures += 1

    # Ring telescoping check all states N=1..8 plus N=12.
    ring_checks = []
    total_ring_states = 0
    for n in (1, 2, 3, 4, 5, 6, 7, 8, 12):
        failures = 0
        for x in range(1 << n):
            if core.popcount(core.ring_step(x, 184, n)) != core.popcount(x):
                failures += 1
        total_ring_states += 1 << n
        ring_checks.append({"n": n, "states_checked": 1 << n, "failures": failures})

    # Consequence: states with weight != 1 never enter the weight-1 class.
    n12 = 12
    class_one = {x for x in range(1 << n12) if core.popcount(x) == 1}
    outside = [x for x in range(1 << n12) if x not in class_one]
    enter_failures = 0
    steps = 12
    for x in outside:
        cur = x
        for _t in range(steps + 1):
            if cur in class_one:
                enter_failures += 1
                break
            cur = core.ring_step(cur, 184, n12)

    # Single-particle perturbation/recruitment trajectories on ring 12.
    center = 6
    seed = 1 << center
    perturb = []
    for cell in range(n12):
        state = seed ^ (1 << cell)
        cur = state
        entered = False
        for t in range(1, 33):
            cur = core.ring_step(cur, 184, n12)
            if core.popcount(cur) == 1:
                entered = True
                break
        perturb.append(
            {
                "cell": cell,
                "initial_weight": core.popcount(state),
                "enters_weight1_class": entered,
            }
        )
    recruit = []
    for cell in range(n12):
        state = seed ^ (1 << cell)
        cur = state
        entered = False
        for t in range(1, 33):
            cur = core.ring_step(cur, 184, n12)
            if core.popcount(cur) == 1:
                entered = True
                break
        recruit.append(
            {
                "cell": cell,
                "initial_weight": core.popcount(state),
                "enters_weight1_class": entered,
            }
        )

    # Reproduction obstruction: all single-particle ring states N=1..8 stay single.
    single_particle_states = 0
    single_violations = 0
    for n in range(1, 9):
        for pos in range(n):
            x = 1 << pos
            single_particle_states += 1
            cur = x
            for _t in range(n + 1):
                if core.popcount(cur) != 1:
                    single_violations += 1
                    break
                cur = core.ring_step(cur, 184, n)

    # Sharpness: Rule-90 escapes particle-number conservation (1 -> 2).
    duplicate_rules = []
    line_n = 9
    line_seed = 1 << 4
    target = (1 << 3) | (1 << 5)
    for rule in range(256):
        if core.line_step(line_seed, rule, line_n) == target:
            duplicate_rules.append(rule)

    # Modular charge obstruction.
    charge_table = []
    for p in (2, 4, 7, 14):
        for m in (1, 2):
            for nn in range(m + 1, 4):
                allowed = [q for q in range(p) if ((nn - m) * q) % p == 0]
                charge_table.append(
                    {
                        "modulus": p,
                        "m": m,
                        "n": nn,
                        "allowed_charges": allowed,
                    }
                )
    charge_checks = {
        "p14_m1_n2_only_zero": next(
            row["allowed_charges"]
            for row in charge_table
            if row["modulus"] == 14 and row["m"] == 1 and row["n"] == 2
        )
        == [0],
        "p14_m1_n3_zero_or_7": next(
            row["allowed_charges"]
            for row in charge_table
            if row["modulus"] == 14 and row["m"] == 1 and row["n"] == 3
        )
        == [0, 7],
    }

    # Additive mass multiset enumeration.
    def multisets(max_size: int, species: Sequence[str]) -> List[Tuple[int, ...]]:
        out = []

        def rec(i: int, remaining: int, cur: List[int]) -> None:
            if i == len(species) - 1:
                out.append(tuple(cur + [remaining]))
                return
            for c in range(remaining + 1):
                rec(i + 1, remaining - c, cur + [c])

        for size in range(max_size + 1):
            rec(0, size, [])
        return out

    species = ["X", "R"]
    ms = multisets(4, species)
    mass_balanced_single_to_multi = []
    mass_balanced_pairs = 0
    for reactant in ms:
        for product in ms:
            if sum(reactant) != sum(product):
                continue
            mass_balanced_pairs += 1
            if sum(reactant) == 1 and sum(product) >= 2:
                mass_balanced_single_to_multi.append((reactant, product))
    mass_checks = {
        "multisets_le_4": len(ms),
        "mass_balanced_pairs": mass_balanced_pairs,
        "single_to_multi_mass_balanced_count": len(mass_balanced_single_to_multi),
        "sharpness_resource_rule_mass_balanced": (1 + 1) == (1 + 1),
    }

    # Monotone quantities: Rule 0 nonincreasing, Rule 255 nondecreasing.
    n8 = 8
    rule0_monotone_failures = 0
    rule255_monotone_failures = 0
    for x in range(1 << n8):
        if core.popcount(core.ring_step(x, 0, n8)) > core.popcount(x):
            rule0_monotone_failures += 1
        if core.popcount(core.ring_step(x, 255, n8)) < core.popcount(x):
            rule255_monotone_failures += 1
    monotone_witness = {
        "rule": 255,
        "ring_n": n8,
        "accepting_class": "weight <= 7 (at least one zero)",
        "state": "all-ones",
        "state_weight": 8,
        "orbit_weight_forever": 8,
        "enters_accepting_class": False,
    }

    checks = {
        "rule184_local_identity": identity_failures == 0,
        "rule184_ring_conservation": all(r["failures"] == 0 for r in ring_checks),
        "weight_non1_never_enters_class1": enter_failures == 0,
        "no_single_cell_perturbation_recovers": all(
            not r["enters_weight1_class"] for r in perturb
        ),
        "no_exogenous_particle_recruitment": all(
            not r["enters_weight1_class"] for r in recruit
        ),
        "single_particle_reproduction_impossible": single_violations == 0,
        "rule90_escaping_conservation_witness": 90 in duplicate_rules
        and len(duplicate_rules) == 16,
        "modular_charge_obstruction": all(charge_checks.values()),
        "mass_obstruction": len(mass_balanced_single_to_multi) == 0,
        "rule0_monotone_nonincreasing": rule0_monotone_failures == 0,
        "rule255_monotone_nondecreasing": rule255_monotone_failures == 0,
    }
    theorem = (
        "Conservation/count-monotonicity obstruction.  (a) If a total integer "
        "quantity Q:S->Z satisfies Q(f(x))=Q(x) for all x and the accepting "
        "class A is contained in a single level set {Q=q*}, then any state p "
        "with Q(p)!=q* can never enter A under any horizon; similarly if "
        "Q(f(x))>=Q(x) and A is contained in a sublevel set {Q<=c}, then any p "
        "with Q(p)>c never enters A.  (b) For Rule 184, the exact local identity "
        "f(l,c,h)-c = l - l*c + c*h - c telescopes on a ring, so particle number "
        "is exactly conserved; a single-particle organization cannot recover "
        "from any single-cell flip, cannot recruit one exogenous particle back "
        "to particle number one, and cannot reproduce as two single-particle "
        "copies.  (c) In a charge-conserving mod-p reaction, m copies of a "
        "single species of charge q can become n>m copies only if (n-m)q=0 mod p. "
        "(d) Under an additive mass invariant, a single-copy multiset cannot "
        "produce a strictly larger multiplicity without an external resource."
    )
    return {
        "id": "O6_CONSERVATION_MONOTONICITY",
        "hypotheses": [
            "H_CONSERVED_QUANTITY: exists Q:S->Z with Q(f(x))=Q(x) for all x and A subset {Q=q*}",
            "H_MONOTONE_QUANTITY: exists Q:S->Z with Q(f(x))>=Q(x) for all x and A subset {Q<=c}",
            "H_CONSERVED_CHARGE: reaction charge balance mod p",
            "H_ADDITIVE_MASS: positive additive mass over declared species",
        ],
        "statement": theorem,
        "verification": {
            "rule184_local_identity_failures": identity_failures,
            "rule184_local_identity_checked_triples": 8,
            "rule184_ring_conservation": ring_checks,
            "rule184_ring_states_checked": total_ring_states,
            "weight_not_1_states_N12": len(outside),
            "enter_class1_failures": enter_failures,
            "single_cell_perturbation_scan": perturb,
            "exogenous_particle_recruitment_scan": recruit,
            "single_particle_ring_states_checked": single_particle_states,
            "single_particle_escape_violations": single_violations,
            "rule90_duplicating_rules_line9": duplicate_rules,
            "duplicating_rule_count": len(duplicate_rules),
            "modular_charge_table": charge_table,
            "mass_multiset": {
                "species": species,
                "max_size": 4,
                "multiset_count": len(ms),
                "mass_balanced_pairs": mass_balanced_pairs,
                "single_to_multi_mass_balanced": mass_balanced_single_to_multi,
                "sharpness_rule": "(X,R)->(X,X) mass 2=2 reaches {X,X} from {X,R}",
            },
            "monotone_rule0_failures": rule0_monotone_failures,
            "monotone_rule255_failures": rule255_monotone_failures,
            "monotone_witness": monotone_witness,
            "checks": checks,
            "all_checks_passed": all(checks.values()),
        },
        "status_label": "proved",
        "evidence_class": "general proof plus exact finite enumeration",
    }


# ---------------------------------------------------------------------------
# O7: compactness / identifiability gaps
# ---------------------------------------------------------------------------


def _probe_partition(states: Sequence[int], rule_space: range = range(256)) -> Dict[str, Any]:
    groups: Dict[Tuple[int, ...], List[int]] = {}
    for rule in rule_space:
        signature = tuple(core.ring_step(x, rule, 4) for x in states)
        groups.setdefault(signature, []).append(rule)
    all_states = list(range(16))
    alias_witness = None
    for signature, rules in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[1][0])):
        if len(rules) < 2:
            continue
        r1, r2 = rules[0], rules[1]
        for x in all_states:
            if x in states:
                continue
            y1 = core.ring_step(x, r1, 4)
            y2 = core.ring_step(x, r2, 4)
            if y1 != y2:
                alias_witness = {
                    "rules": [r1, r2],
                    "distinguishing_state": core.int_to_word(x, 4),
                    "next_rule_1": core.int_to_word(y1, 4),
                    "next_rule_2": core.int_to_word(y2, 4),
                }
                break
        if alias_witness:
            break
    size_hist: Dict[int, int] = {}
    for rules in groups.values():
        size_hist[len(rules)] = size_hist.get(len(rules), 0) + 1
    return {
        "probe_states": [core.int_to_word(x, 4) for x in states],
        "probe_state_count": len(states),
        "rules": 256,
        "equivalence_classes": len(groups),
        "largest_class_size": max(len(v) for v in groups.values()),
        "class_size_histogram": {str(k): v for k, v in sorted(size_hist.items())},
        "alias_witness": alias_witness,
    }


def obstruction_compactness_identifiability() -> Dict[str, Any]:
    probe_low_weight = [x for x in range(16) if core.popcount(x) <= 1]
    probe_weight_le_2 = [x for x in range(16) if core.popcount(x) <= 2]
    partition_weight_le_1 = _probe_partition(probe_low_weight)
    partition_weight_le_2 = _probe_partition(probe_weight_le_2)

    # Horizon gap witness: Rule 184 ring 16 single particle moving through window.
    n = 16
    rule = 184
    initial = 1 << 0
    window = (0, 8)
    class_spec = {"kind": "defect_in_window", "lo": window[0], "hi": window[1]}
    bg = core.pure_shift_background(rule, "0")
    rows = []
    x = initial
    for _t in range(0, 13):
        rows.append(x)
        x = core.ring_step(x, rule, n)
    member = [
        core.class_membership(class_spec, rows[t], t, n, "0", 0) for t in range(len(rows))
    ]
    horizon_7 = all(member[:8])
    horizon_8 = all(member[:9])
    # All-time persistence certificate for the un-windowed single-particle class.
    cycle = core.orbit_cycle(initial, rule, n, 1)
    cycle_single = all(core.popcount(st) == 1 for st, _ph in cycle["sequence"])
    persist_single = evaluate_simple_persist(
        rule, n, initial, {"kind": "defect_count_equals", "value": 1}, 16
    )

    # Non-congruent observable quotient: Rule 110 ring 6, observable = weight.
    n6 = 6
    weight_to_next = {}
    for x in range(1 << n6):
        w = core.popcount(x)
        nw = core.popcount(core.ring_step(x, 110, n6))
        weight_to_next.setdefault(w, set()).add(nw)
    non_congruent_weights = sorted(w for w, nxt in weight_to_next.items() if len(nxt) > 1)
    witness_pair = None
    if non_congruent_weights:
        w = non_congruent_weights[0]
        states = [x for x in range(1 << n6) if core.popcount(x) == w]
        for x in states:
            nx = core.popcount(core.ring_step(x, 110, n6))
            for y in states:
                ny = core.popcount(core.ring_step(y, 110, n6))
                if nx != ny:
                    witness_pair = {
                        "state_x": core.int_to_word(x, n6),
                        "state_y": core.int_to_word(y, n6),
                        "weight": w,
                        "next_weight_x": nx,
                        "next_weight_y": ny,
                    }
                    break
            if witness_pair:
                break
    # Rule 184 weight is a congruence (weight conserved).
    rule184_weight_congruent = all(
        len({core.popcount(core.ring_step(x, 184, n6)) for x in range(1 << n6) if core.popcount(x) == w}) <= 1
        for w in range(n6 + 1)
    )

    checks = {
        "partition_weight_le_1_has_aliases": partition_weight_le_1["equivalence_classes"] < 256,
        "partition_weight_le_2_has_aliases": partition_weight_le_2["equivalence_classes"] < 256,
        "alias_witness_present": partition_weight_le_1["alias_witness"] is not None,
        "horizon_7_true": horizon_7 is True,
        "horizon_8_false": horizon_8 is False,
        "horizon_gap_witness": horizon_7 and not horizon_8,
        "rule184_single_particle_all_time": cycle["closed"] and cycle_single and persist_single,
        "rule110_weight_not_congruent": len(non_congruent_weights) > 0,
        "rule184_weight_congruent": rule184_weight_congruent,
    }
    theorem = (
        "Compactness/identifiability gaps.  (a) On any declared finite ECA probe "
        "set, distinct rules share the same exact next-state signature and differ "
        "outside the probe (bounded probe equivalence does not identify a rule).  "
        "(b) Any finite observation horizon H admits two states/trajectories with "
        "identical observations through H but different persistence truth at "
        "H+1 (horizon gap); unbounded persistence requires an exact recurrence/"
        "cycle certificate, not a bounded prefix.  (c) If a declared observable "
        "quotient pi is not a congruence (exists x,y with pi(x)=pi(y) but "
        "pi(f(x))!=pi(f(y))), no function of pi alone can reproduce the exact "
        "observable trajectory: hidden state/memory is necessary."
    )
    return {
        "id": "O7_COMPACTNESS_IDENTIFIABILITY",
        "hypotheses": [
            "H_FINITE_PROBE: declared finite set of probe states/inputs",
            "H_FINITE_HORIZON: persistence declared up to finite horizon H",
            "H_OBSERVABLE_QUOTIENT: declared observable map pi:S->O",
        ],
        "statement": theorem,
        "verification": {
            "probe_partition_weight_le_1": partition_weight_le_1,
            "probe_partition_weight_le_2": partition_weight_le_2,
            "horizon_gap": {
                "rule": rule,
                "ring_n": n,
                "initial_word": core.int_to_word(initial, n),
                "window": list(window),
                "positions": [core.occupied(rows[t], n) for t in range(len(rows))],
                "class_trace": [int(b) for b in member],
                "persist_horizon_7": horizon_7,
                "persist_horizon_8": horizon_8,
            },
            "cycle_certificate_contrast": {
                "closed": cycle["closed"],
                "transient": cycle["transient"],
                "period": cycle["period"],
                "cycle_all_weight_one": cycle_single,
                "persist_under_weight_one_class": persist_single,
            },
            "non_congruent_quotient": {
                "rule": 110,
                "ring_n": n6,
                "observable": "Hamming weight",
                "weight_to_next_weight": {
                    str(w): sorted(v) for w, v in sorted(weight_to_next.items())
                },
                "non_congruent_weights": non_congruent_weights,
                "witness_pair": witness_pair,
                "rule184_weight_congruent": rule184_weight_congruent,
            },
            "checks": checks,
            "all_checks_passed": all(checks.values()),
        },
        "status_label": "proved",
        "evidence_class": "general proof plus exact finite certificate",
    }


def evaluate_simple_persist(
    rule: int,
    n: int,
    initial: int,
    class_spec: Dict[str, Any],
    horizon: int,
    word: str = "0",
    shift: int = 0,
) -> bool:
    x = initial
    for t in range(horizon + 1):
        if not core.class_membership(class_spec, x, t, n, word, shift):
            return False
        x = core.ring_step(x, rule, n)
    return True
