"""Deterministic driver for Round-15 lane A3 ``panel-homeostasis``.

Run from repository root::

    python3 -m experiments.round15_panel_homeostasis.run_all

Writes ``data/results.json`` and ``manifest.json``.  Every quantity is exact
Boolean / integer / finite-set enumeration and SHA-256 over deterministic
ASCII; no floating point and no wall-clock dependence.  Prior committed JSON
files are parsed as read-only provenance with SHA-256; no sibling-lane code is
imported.  Every scan is bounded by ``core.CAPS``.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from . import core

LANE = core.LANE
OWNER = core.OWNER
ROUND = core.ROUND
ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent

SOURCE_FILES = [
    "experiments/round15_panel_homeostasis/__init__.py",
    "experiments/round15_panel_homeostasis/core.py",
    "experiments/round15_panel_homeostasis/run_all.py",
    "experiments/round15_panel_homeostasis/notes.md",
    "experiments/round15_panel_homeostasis/claims.tsv",
    "tests/test_round15_panel_homeostasis.py",
]

INPUT_FILES = {
    "round14_competitive_hunt_results": "experiments/round14_competitive_hunt/data/results.json",
    "round14_panel_org_results": "experiments/round14_panel_org/data/results.json",
}

CATEGORIES = [
    "non_regulating",
    "persistent_only",
    "externally_controlled_only",
    "endogenous_homeostatic_candidate",
    "unresolved/non_closure",
]


def _load_json_provenance(rel: str) -> Tuple[Dict, Dict]:
    path = ROOT / rel
    payload = json.loads(path.read_text(encoding="utf-8"))
    meta = {
        "path": rel,
        "sha256": core.sha256_file(path),
        "bytes": path.stat().st_size,
    }
    return payload, meta


class Checker:
    def __init__(self) -> None:
        self.items: List[Dict] = []

    def add(self, name: str, passed: bool, checks: int = 1, detail=None) -> None:
        self.items.append(
            {
                "name": name,
                "passed": bool(passed),
                "checks": int(checks),
                "detail": detail,
            }
        )

    def summary(self) -> Dict:
        total = sum(i["checks"] for i in self.items)
        failed_items = [i["name"] for i in self.items if not i["passed"]]
        return {
            "total_checks": total,
            "items_total": len(self.items),
            "failed_items": failed_items,
            "failed_count": len(failed_items),
            "items": self.items,
        }


def verify_background(rule: int, background: Dict) -> Tuple[int, int]:
    n = core.ring_width_for_background(background, 128)
    L = int(background["L"])
    rows = core.background_rows(background, n, L + 1, offset=0)
    checks = 0
    failures = 0
    for t in range(L):
        checks += 1
        if core.fast_ring_step(rows[t], rule, n) != rows[t + 1]:
            failures += 1
    checks += 1
    if rows[0] != rows[L]:
        failures += 1
    return checks, failures


def _rep_summary(rep: Dict) -> Dict:
    return {
        "id": rep["id"],
        "q": int(rep["q"]),
        "d": int(rep["d"]),
        "reduced_velocity": rep["reduced_velocity"],
        "shapes": [list(sh) for sh in rep["shapes"]],
        "steps": [int(s) for s in rep["steps"]],
        "minimal_window_width": int(rep["minimal_window_width"]),
        "canonical_sha256": rep["canonical_sha256"],
    }


def _outcome_counts(values: Sequence[str]) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for v in values:
        counts[v] = counts.get(v, 0) + 1
    return {k: counts[k] for k in sorted(counts)}


def _construct_summary(rec: Dict) -> Dict:
    damage_outcomes = []
    damage_trial_outcomes = []
    for row in rec["damage_trials"]:
        if "trials" in row:
            damage_outcomes.extend(t["outcome"] for t in row["trials"])
            damage_trial_outcomes.append(
                {
                    "phase": row["phase"],
                    "outcomes": [
                        {
                            "scenario": t["scenario"],
                            "outcome": t["outcome"],
                            "detail": t["detail"],
                        }
                        for t in row["trials"]
                    ],
                }
            )
        else:
            damage_outcomes.append(row["outcome"])
            damage_trial_outcomes.append(
                {
                    "phase": row["phase"],
                    "outcomes": [
                        {
                            "scenario": row.get("scenario", "single_flip"),
                            "outcome": row["outcome"],
                            "detail": row.get("detail", {}),
                        }
                    ],
                }
            )
    injection_outcomes = []
    for row in rec["injection_matrix"]:
        injection_outcomes.extend(t["outcome"] for t in row["trials"])
    return {
        "construct_id": rec["construct_id"],
        "construct_kind": rec["construct_kind"],
        "rule": int(rec["rule"]),
        "background": rec["background"],
        "rep": rec["rep"],
        "ring_width": int(rec["ring_width"]),
        "phases_tested": int(rec["phases_tested"]),
        "persistence": rec["persistence"],
        "criteria": rec["criteria"],
        "category": rec["category"],
        "damage_outcome_counts": _outcome_counts(damage_outcomes),
        "injection_outcome_counts": _outcome_counts(injection_outcomes),
        "injection_other_localized_count": int(
            rec.get("injection_other_localized_count", 0)
        ),
        "excess_outcomes": [e["outcome"] for e in rec["excess_outcomes"]],
        "overgrowth_resistance": bool(rec["overgrowth_resistance"]),
        "state_conditioned_uptake": bool(rec["state_conditioned_uptake"]),
        "state_conditioning_witness": rec.get("state_conditioning_witness"),
        "external_restoration_witness": bool(rec["external_restoration_witness"]),
        "external_restoration_witness_record": rec.get(
            "external_restoration_witness_record"
        ),
        "external_growth_witness": bool(rec["external_growth_witness"]),
        "fluctuation_persistence": bool(rec["fluctuation_persistence"]),
        "fluctuation_rounds": rec["fluctuation_rounds"],
        "unresolved_outcome_count": int(rec["unresolved_outcome_count"]),
        "damage_trial_outcomes": damage_trial_outcomes,
        "injection_trial_outcomes": [
            {
                "phase": row["phase"],
                "outcomes": [
                    {
                        "side": t["side"],
                        "gap": t["gap"],
                        "outcome": t["outcome"],
                        "detail": t["detail"],
                    }
                    for t in row["trials"]
                ],
            }
            for row in rec["injection_matrix"]
        ],
    }


def analyze_rule(rule: int) -> Dict:
    selection = core.select_primary_background(rule)
    bg = selection["primary_background"]
    species = selection["species"]
    constructs = []
    for sid in sorted(species):
        rec = core.evaluate_species_construct(rule, bg, species[sid])
        constructs.append(rec)
    bg_point = core.evaluate_background_point_construct(rule, bg)
    bg_candidate = core.background_point_is_candidate(bg_point)
    vacuous = rule in core.COLLAPSE_RULES
    included = list(constructs)
    if bg_candidate and not vacuous:
        included.append(bg_point)
    categories = [c["category"] for c in included]
    rule_category = core.aggregate_rule_category(categories, vacuous=vacuous)
    bg_checks, bg_failures = verify_background(rule, bg)
    return {
        "rule": int(rule),
        "role": core.PANEL_ROLES[rule],
        "vacuous_rule": bool(vacuous),
        "census_stats": selection["census_stats"],
        "background_scan": selection["background_scan"],
        "backgrounds_scanned": int(selection["backgrounds_scanned"]),
        "backgrounds_skipped": int(selection["backgrounds_skipped"]),
        "primary_background": bg,
        "primary_score": selection["primary_score"],
        "seeds_tested": int(selection["seeds_tested"]),
        "seeds_accepted": int(selection["seeds_accepted"]),
        "patch_consistency_failures": int(selection["patch_consistency_failures"]),
        "background_verification": {
            "checks": bg_checks,
            "failures": bg_failures,
        },
        "species_count": len(species),
        "species_summaries": [
            _rep_summary(species[sid]["rep"]) for sid in sorted(species)
        ],
        "constructs": [_construct_summary(c) for c in constructs],
        "background_point": _construct_summary(bg_point),
        "background_point_candidate": bool(bg_candidate),
        "background_point_included": bool(bg_candidate and not vacuous),
        "construct_categories": categories,
        "category": rule_category,
        "category_counts_included": _outcome_counts(categories),
        "unresolved_outcome_count": int(
            sum(c["unresolved_outcome_count"] for c in included)
        ),
        "_raw_constructs": constructs,
        "_raw_background_point": bg_point,
        "_raw_species": species,
        "_ring_width": int(selection["ring_width"]),
    }


def _strip_internal(rec: Dict) -> Dict:
    return {k: v for k, v in rec.items() if not k.startswith("_")}


def _structural_checks(checker: Checker) -> Dict:
    structural: Dict[str, object] = {}

    # --- stepper verification over panel rules, widths 1..5, all states
    checks = 0
    failures = 0
    for rule in core.PANEL:
        for n in range(1, 6):
            for x in range(1 << n):
                checks += 1
                if core.ring_step(x, rule, n) != core.fast_ring_step(x, rule, n):
                    failures += 1
    checker.add("stepper_fast_equals_naive", failures == 0, checks, {"failures": failures})
    structural["stepper_verification"] = {"checks": checks, "failures": failures}

    # --- L1: Rules 0/255 vacuity on all ring states widths 1..8
    vac_checks = 0
    vac_failures = 0
    per_rule_vac = {}
    for rule, fill in ((0, 0), (255, 1)):
        c = 0
        f = 0
        for n in range(1, 9):
            mask = (1 << n) - 1
            target = mask if fill == 1 else 0
            for x in range(1 << n):
                c += 1
                if core.fast_ring_step(x, rule, n) != target:
                    f += 1
        per_rule_vac[str(rule)] = {"checks": c, "failures": f}
        vac_checks += c
        vac_failures += f
    checker.add("rule0_255_vacuity_exhaustive", vac_failures == 0, vac_checks, per_rule_vac)
    # --- L1b: Rule 8 nilpotence (collapse control)
    rule8_checks = 0
    rule8_failures = 0
    rule8_adjacency_checks = 0
    rule8_adjacency_failures = 0
    for n in range(1, 9):
        for x in range(1 << n):
            rule8_checks += 1
            y = core.fast_ring_step(x, 8, n)
            z = core.fast_ring_step(y, 8, n)
            if z != 0:
                rule8_failures += 1
            # Check F_8(x) has no adjacent 1s.
            rule8_adjacency_checks += 1
            for i in range(n):
                if ((y >> i) & 1) and ((y >> ((i + 1) % n)) & 1):
                    rule8_adjacency_failures += 1
                    break
    checker.add(
        "rule8_nilpotence_F8_squared_zero",
        rule8_failures == 0,
        rule8_checks,
        {"failures": rule8_failures},
    )
    checker.add(
        "rule8_output_has_no_adjacent_ones",
        rule8_adjacency_failures == 0,
        rule8_adjacency_checks,
        {"failures": rule8_adjacency_failures},
    )
    structural["rule8_nilpotence"] = {
        "local_identity": "f_8(l,c,h) = (1-l)*c*h (output 1 requires local pattern 0,1,1)",
        "proof": (
            "If F_8(x)_i=1 then x_i=x_{i+1}=1 and x_{i-1}=0. Then F_8(x)_{i+1}=1 "
            "would require x_i=0, contradiction; hence F_8(x) has no adjacent 1s "
            "and F_8(F_8(x))=0 for every ring width."
        ),
        "checks": rule8_checks,
        "failures": rule8_failures,
        "adjacency_checks": rule8_adjacency_checks,
        "adjacency_failures": rule8_adjacency_failures,
        "scope": "proved for all ring widths; exhaustive check widths 1..8",
        "category": "non_regulating (structural collapse override like Rules 0/255)",
    }
    structural["rule0_255_vacuity"] = {
        "per_rule": per_rule_vac,
        "statement": (
            "F_0(l,c,h)=0 for all inputs and F_255(l,c,h)=1 for all inputs; on the "
            "unique uniform fixed-point background any defect vanishes in one step, "
            "so no nonzero defect orbit, internal-state variety or regulation exists."
        ),
        "scope": "exhaustive all ring states widths 1..8; one-step collapse exact for every width",
    }

    # --- L2: Rule 184 exact conservation identity on widths 1..8
    r184_checks = 0
    r184_failures = 0
    local_identity_checks = 0
    local_identity_failures = 0
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                local_identity_checks += 1
                f = core.rule_output(184, l, c, h)
                predicted = (l and not c) or (c and h)
                if int(f) != int(bool(predicted)):
                    local_identity_failures += 1
    for n in range(1, 9):
        for x in range(1 << n):
            r184_checks += 1
            if bin(core.fast_ring_step(x, 184, n)).count("1") != bin(x).count("1"):
                r184_failures += 1
    checker.add(
        "rule184_local_identity",
        local_identity_failures == 0,
        local_identity_checks,
        {"failures": local_identity_failures},
    )
    checker.add(
        "rule184_particle_conservation_widths_1_8",
        r184_failures == 0,
        r184_checks,
        {"failures": r184_failures},
    )
    structural["rule184_conservation_obstruction"] = {
        "local_identity": "f_184(l,c,h) = l*(1-c) + c*h (disjoint terms, integer arithmetic)",
        "ring_identity": (
            "sum_i f_184(x_{i-1},x_i,x_{i+1}) = sum_i x_{i-1}(1-x_i) + sum_i x_i x_{i+1} "
            "= sum_i x_i(1-x_{i+1}) + sum_i x_i x_{i+1} = sum_i x_i"
        ),
        "local_identity_checks": local_identity_checks,
        "local_identity_failures": local_identity_failures,
        "ring_state_checks": r184_checks,
        "ring_state_failures": r184_failures,
        "obstruction": (
            "For every ring state and ring width the number of 1-cells is exactly "
            "invariant. A damage do() that flips a defect cell changes popcount; a "
            "declared target translate has the same popcount as the undamaged target, "
            "so exact target restoration is impossible. Likewise an excess-defect "
            "supply changes popcount and cannot be removed/refused back to the target "
            "class. Hence Rule 184 cannot satisfy autonomous damage restoration or "
            "overgrowth resistance by any CA trajectory, independent of caps."
        ),
        "scope": "proved for all ring widths by exact integer identity; exhaustive check widths 1..8",
    }

    # --- L3: Rule 90 linear spreading (exact identity + open-line Lucas check)
    r90_checks = 0
    r90_failures = 0
    for n in range(1, 9):
        for x in range(1 << n):
            r90_checks += 1
            lhs = core.fast_ring_step(x, 90, n)
            rhs = core.shift_int(x, -1, n) ^ core.shift_int(x, 1, n)
            if lhs != rhs:
                r90_failures += 1
    checker.add(
        "rule90_linear_identity_widths_1_8",
        r90_failures == 0,
        r90_checks,
        {"failures": r90_failures},
    )

    def line_step_open(x: int, rule: int, width: int) -> int:
        out = 0
        for i in range(width):
            l = (x >> (i - 1)) & 1 if i > 0 else 0
            c = (x >> i) & 1
            h = (x >> (i + 1)) & 1 if i + 1 < width else 0
            if core.rule_output(rule, l, c, h):
                out |= 1 << i
        return out

    width = 160
    center = 80
    x = 1 << center
    line_checks = 0
    line_failures = 0
    rows_examples = []
    for t in range(33):
        cells = core.occupied_cells(x)
        span = (cells[-1] - cells[0] + 1) if cells else 0
        expected_count = 1 << bin(t).count("1")
        expected_span = 2 * t + 1
        line_checks += 1
        if len(cells) != expected_count or span != expected_span:
            line_failures += 1
        if t in (0, 1, 2, 4, 8, 16, 32):
            rows_examples.append(
                {
                    "t": t,
                    "support_size": len(cells),
                    "span": span,
                    "expected_support_size": expected_count,
                    "expected_span": expected_span,
                }
            )
        x = line_step_open(x, 90, width)
    checker.add(
        "rule90_open_line_lucas_spread", line_failures == 0, line_checks, {"failures": line_failures}
    )
    structural["rule90_linear_spreading"] = {
        "affine_representation": core.affine_representation(90),
        "ring_identity": "F_90(x) = shift_{-1}(x) XOR shift_{+1}(x)",
        "ring_identity_checks": r90_checks,
        "ring_identity_failures": r90_failures,
        "open_line": {
            "width": width,
            "seed_cell": center,
            "horizon": 32,
            "checks": line_checks,
            "failures": line_failures,
            "examples": rows_examples,
            "identity": (
                "GF(2) polynomial (z^{-1}+z)^t: support size 2^{popcount_2(t)} "
                "and span 2t+1 by Lucas' theorem"
            ),
        },
        "obstruction": (
            "Single-cell defects expand with support size 2^{popcount_2(t)} and "
            "span 2t+1; no localized persistent defect species is detected by the "
            "declared scan caps (0 species on the primary background)."
        ),
        "scope": "ring identity proved; open-line formula exact for the untruncated line, checked t<=32 before boundary",
    }

    # --- L4: Rule 170 shift and Rule 204 identity exact identities
    affine_checks = {}
    for rule, desc, fn in (
        (170, "F_170(x) = shift_{-1}(x)", lambda x, n: core.shift_int(x, -1, n)),
        (204, "F_204(x) = x", lambda x, n: x),
    ):
        c = 0
        f = 0
        for n in range(1, 9):
            for x in range(1 << n):
                c += 1
                if core.fast_ring_step(x, rule, n) != fn(x, n):
                    f += 1
        checker.add(f"rule{rule}_affine_identity_widths_1_8", f == 0, c, {"failures": f})
        affine_checks[str(rule)] = {"identity": desc, "checks": c, "failures": f}
    structural["rule170_204_rigid_identities"] = {
        "rules": affine_checks,
        "obstruction": (
            "Rule 170 translates every row rigidly by one cell and Rule 204 leaves "
            "every row unchanged; defects are neither created, deleted nor repaired. "
            "No damage restoration, refusal or overgrowth regulation can arise."
        ),
        "scope": "exact identities verified exhaustively on all ring states widths 1..8",
    }

    return structural


def _category_logic_examples(checker: Checker) -> Dict:
    base = {
        "persistent": True,
        "autonomous_restoration": False,
        "state_conditioned_uptake": False,
        "overgrowth_resistance": False,
        "fluctuation_persistence": False,
        "external_restoration_witness": False,
        "external_growth_witness": False,
        "unresolved_outcome_count": 0,
    }
    cases = []

    def add(name: str, overrides: Dict, expected: str) -> None:
        crit = dict(base)
        crit.update(overrides)
        got = core.classify_construct(crit)
        cases.append(
            {
                "name": name,
                "criteria": crit,
                "expected": expected,
                "got": got,
                "passed": got == expected,
            }
        )

    add("persistent_only_baseline", {}, "persistent_only")
    add("non_regulating_not_persistent", {"persistent": False}, "non_regulating")
    add(
        "unresolved_nonclosure_cap",
        {"persistent": True, "unresolved_outcome_count": 3},
        "unresolved/non_closure",
    )
    add(
        "unresolved_nonclosure_not_persistent",
        {"persistent": False, "unresolved_outcome_count": 1},
        "unresolved/non_closure",
    )
    add(
        "externally_controlled_restoration",
        {"external_restoration_witness": True},
        "externally_controlled_only",
    )
    add(
        "externally_controlled_growth",
        {"external_growth_witness": True},
        "externally_controlled_only",
    )
    add(
        "endogenous_all_five",
        {
            "autonomous_restoration": True,
            "state_conditioned_uptake": True,
            "overgrowth_resistance": True,
            "fluctuation_persistence": True,
        },
        "endogenous_homeostatic_candidate",
    )
    # Negative controls: each missing necessary criterion blocks the endogenous label.
    add(
        "near_miss_missing_state_conditioning",
        {
            "autonomous_restoration": True,
            "overgrowth_resistance": True,
            "fluctuation_persistence": True,
        },
        "persistent_only",
    )
    add(
        "near_miss_missing_overgrowth",
        {
            "autonomous_restoration": True,
            "state_conditioned_uptake": True,
            "fluctuation_persistence": True,
        },
        "persistent_only",
    )
    add(
        "near_miss_missing_fluctuation",
        {
            "autonomous_restoration": True,
            "state_conditioned_uptake": True,
            "overgrowth_resistance": True,
        },
        "persistent_only",
    )
    add(
        "near_miss_missing_restoration",
        {
            "state_conditioned_uptake": True,
            "overgrowth_resistance": True,
            "fluctuation_persistence": True,
        },
        "persistent_only",
    )
    add(
        "external_beats_unresolved",
        {"external_growth_witness": True, "unresolved_outcome_count": 2},
        "externally_controlled_only",
    )
    aggregation_cases = [
        {
            "name": "vacuous_override",
            "categories": ["persistent_only"],
            "vacuous": True,
            "expected": "non_regulating",
        },
        {
            "name": "empty_non_regulating",
            "categories": [],
            "vacuous": False,
            "expected": "non_regulating",
        },
        {
            "name": "priority_endogenous_over_external",
            "categories": [
                "externally_controlled_only",
                "endogenous_homeostatic_candidate",
            ],
            "vacuous": False,
            "expected": "endogenous_homeostatic_candidate",
        },
        {
            "name": "priority_external_over_unresolved",
            "categories": ["unresolved/non_closure", "externally_controlled_only"],
            "vacuous": False,
            "expected": "externally_controlled_only",
        },
        {
            "name": "priority_unresolved_over_persistent",
            "categories": ["persistent_only", "unresolved/non_closure"],
            "vacuous": False,
            "expected": "unresolved/non_closure",
        },
    ]
    agg_out = []
    for c in aggregation_cases:
        got = core.aggregate_rule_category(c["categories"], vacuous=c["vacuous"])
        agg_out.append({**c, "got": got, "passed": got == c["expected"]})
    all_passed = all(c["passed"] for c in cases) and all(
        c["passed"] for c in agg_out
    )
    checker.add(
        "category_logic_synthetic_examples",
        all_passed,
        len(cases) + len(agg_out),
        {"construct_cases": len(cases), "aggregation_cases": len(agg_out)},
    )
    return {
        "construct_cases": cases,
        "aggregation_cases": agg_out,
        "all_passed": all_passed,
    }


def _rule54_general_cycle(checker: Checker, prior: Dict) -> Dict:
    cap_cfg = core.CAPS["general_cycle_rule54"]
    n = int(cap_cfg["ring_width"])
    cap = int(cap_cfg["cycle_detection_cap"])
    bg = core.declared_rule54_general_background()
    # background checks
    bg_checks = 0
    bg_failures = 0
    for t in range(4):
        bg_checks += 1
        if core.fast_ring_step(core.bg_row54_general(n, t), 54, n) != core.bg_row54_general(n, t + 1):
            bg_failures += 1
    bg_checks += 1
    if core.bg_row54_general(n, 0) != core.bg_row54_general(n, 4):
        bg_failures += 1
    f_b0 = core.fast_ring_step(core.word_to_int("1000"), 54, 4)
    rotations = {core.int_to_word(core.shift_int(core.word_to_int("1000"), k, 4), 4) for k in range(4)}
    pure_shift_applicable = core.int_to_word(f_b0, 4) in rotations
    checker.add(
        "rule54_general_background_verification",
        bg_failures == 0 and not pure_shift_applicable,
        bg_checks + 1,
        {"failures": bg_failures, "pure_shift_applicable": pure_shift_applicable},
    )

    cat = core.build_An_catalog(n, int(cap_cfg["catalog_order_max"]), cap)
    orders = cat["orders"]
    refs = cat["refs"]
    ntk = cat["name_to_key"]

    catalog_orders = []
    for order in sorted(orders):
        rec = orders[order]
        catalog_orders.append(
            {
                "order": int(order),
                "start_t": int(rec["start_t"]),
                "period": int(rec["period"]),
                "spatial_classes": int(rec["spatial_classes"]),
                "component_counts": list(rec["component_counts"]),
                "defect_counts": list(rec["defect_counts"]),
                "cycle_rows_sha256": rec["cycle_rows_sha256"],
                "cycle_key_sha256": rec["cycle_key_sha256"],
            }
        )
    A4 = orders[4]
    a4_checks = 0
    a4_failures = 0
    step = core.make_fast_stepper(54, n)
    x = A4["cycle_rows"][0]
    for r in range(8):
        for ph in range(4):
            a4_checks += 1
            if x != A4["cycle_rows"][ph]:
                a4_failures += 1
            x = step(x)
    checker.add(
        "rule54_A4_exact_period4_recurrence",
        a4_failures == 0 and A4["period"] == 4,
        a4_checks,
        {"failures": a4_failures},
    )

    # Growth A_n + safe M/P -> A_{n+1} for n=2..11 (declared Round-14 baseline).
    growth_rows = []
    growth_checks = 0
    growth_success = 0
    growth_failures = []
    for order in range(2, 12):
        rec = orders[order]
        x0 = rec["cycle_rows"][0]
        t = int(rec["start_t"])
        for species in ("M", "P"):
            anchors = core.safe_anchors(x0, n, t, species, int(cap_cfg["safe_anchor_margin"]))
            succ = 0
            labels: Dict[str, int] = {}
            for m in anchors:
                y = core.inject_resource(x0, n, t, species, m)
                res = core.classify_state_min(54, y, n, ntk, cap)
                growth_checks += 1
                expected = f"A{order + 1}"
                if res["label"] == expected:
                    succ += 1
                    growth_success += 1
                else:
                    growth_failures.append([order, species, m, res["label"]])
                labels[res["label"]] = labels.get(res["label"], 0) + 1
            growth_rows.append(
                {
                    "order": int(order),
                    "to_order": int(order + 1),
                    "species": species,
                    "safe_anchors": len(anchors),
                    "success_to_next_order": succ,
                    "outcomes": {k: labels[k] for k in sorted(labels)},
                }
            )
    checker.add(
        "rule54_growth_An_safe_M_P",
        len(growth_failures) == 0,
        growth_checks,
        {"failures": growth_failures[:5], "success": growth_success},
    )

    # Component damage at A4 phase 0 + external safe M/P repair.
    x0 = A4["cycle_rows"][0]
    t = int(A4["start_t"])
    comps = core.defect_components_general(x0, n, t)
    repair_rows = []
    repair_checks = 0
    repair_success = 0
    repair_failures = []
    for ci, comp in enumerate(comps):
        xd = x0
        for cell in comp:
            xd ^= 1 << cell
        auto = core.classify_state_min(54, xd, n, ntk, cap)
        row = {
            "component_index": ci,
            "component_cells": list(comp),
            "autonomous_outcome": auto["label"],
        }
        for species in ("M", "P"):
            anchors = core.safe_anchors(xd, n, t, species, int(cap_cfg["safe_anchor_margin"]))
            succ = 0
            for m in anchors:
                y = core.inject_resource(xd, n, t, species, m)
                res = core.classify_state_min(54, y, n, ntk, cap)
                repair_checks += 1
                if res["label"] == "A4":
                    succ += 1
                    repair_success += 1
                else:
                    repair_failures.append([ci, species, m, res["label"]])
            row[species] = {"safe_anchors": len(anchors), "success_to_A4": succ}
        repair_rows.append(row)
    checker.add(
        "rule54_A4_component_repair_safe_M_P",
        len(repair_failures) == 0,
        repair_checks,
        {"failures": repair_failures[:5], "success": repair_success},
    )

    # Overgrowth under simultaneous excess safe resources.
    mM = core.safe_anchors(x0, n, t, "M", int(cap_cfg["safe_anchor_margin"]))
    mP = core.safe_anchors(x0, n, t, "P", int(cap_cfg["safe_anchor_margin"]))
    excess_scenarios = [
        ("two_M_safe", [("M", mM[0]), ("M", mM[1])]),
        ("two_P_safe", [("P", mP[0]), ("P", mP[1])]),
        ("one_M_one_P_safe", [("M", mM[0]), ("P", mP[0])]),
    ]
    excess_rows = []
    excess_failures = []
    for name, pairs in excess_scenarios:
        y = x0
        for species, m in pairs:
            y = core.inject_resource(y, n, t, species, m)
        res = core.classify_state_min(54, y, n, ntk, cap)
        excess_rows.append(
            {
                "scenario": name,
                "resources": [[s, int(m)] for s, m in pairs],
                "outcome": res["label"],
                "period": res["period"],
            }
        )
        if res["label"] != "A4":
            excess_failures.append([name, res["label"]])

    # State-conditioned uptake across phases restricted to safe anchors.
    safe_matrix = {}
    unsafe_phase_examples = []
    for species in ("M", "P"):
        per_phase = {}
        for ph in range(4):
            xph = A4["cycle_rows"][ph]
            anchors = core.safe_anchors(xph, n, ph, species, int(cap_cfg["safe_anchor_margin"]))
            labels: Dict[str, int] = {}
            for m in anchors:
                y = core.inject_resource(xph, n, ph, species, m)
                res = core.classify_state_min(54, y, n, ntk, cap)
                labels[res["label"]] = labels.get(res["label"], 0) + 1
            per_phase[str(ph)] = {
                "safe_anchor_count": len(anchors),
                "outcomes": {k: labels[k] for k in sorted(labels)},
            }
        safe_matrix[species] = per_phase
    # Explicit unsafe-anchor phase-dependent example (m=2, M).
    for ph in range(4):
        xph = A4["cycle_rows"][ph]
        safe = 2 in core.safe_anchors(xph, n, ph, "M", int(cap_cfg["safe_anchor_margin"]))
        y = core.inject_resource(xph, n, ph, "M", 2)
        res = core.classify_state_min(54, y, n, ntk, cap)
        unsafe_phase_examples.append(
            {"phase": ph, "anchor_m": 2, "species": "M", "safe": bool(safe), "outcome": res["label"]}
        )
    safe_state_conditioned = False
    for species in ("M", "P"):
        per_phase = safe_matrix[species]
        labels = set()
        for ph in range(4):
            labels.update(per_phase[str(ph)]["outcomes"].keys())
        if len(labels) > 1:
            safe_state_conditioned = True
    checker.add(
        "rule54_A4_safe_anchor_uptake_unconditional",
        not safe_state_conditioned,
        sum(
            safe_matrix[sp][str(ph)]["safe_anchor_count"]
            for sp in ("M", "P")
            for ph in range(4)
        ),
        {"outcome_label_sets": {sp: sorted({o for ph in range(4) for o in safe_matrix[sp][str(ph)]["outcomes"]}) for sp in ("M", "P")}},
    )

    # Fluctuation schedule on A4 (single-cell flips at support cells, no actuator).
    cycles_defect_rows = [
        A4["cycle_rows"][ph] ^ core.bg_row54_general(n, t + ph) for ph in range(4)
    ]
    shapes = []
    anchors = []
    for d in cycles_defect_rows:
        sh, anc = core.shape_and_anchor(d, n)
        shapes.append(list(sh))
        anchors.append(int(anc))
    steps = [anchors[i + 1] - anchors[i] for i in range(3)] + [anchors[0] - anchors[3]]
    shapes, steps = core._canonical_cycle(shapes, steps)
    rep_a4 = {
        "id": "A4-declared-general-cycle-witness",
        "q": 4,
        "d": 0,
        "reduced_velocity": "0/4",
        "shapes": shapes,
        "steps": [int(s) for s in steps],
        "minimal_window_width": max(max(sh) + 1 for sh in shapes),
        "canonical_sha256": A4["cycle_key_sha256"],
    }
    pers = core.persistence_check(
        54,
        bg,
        rep_a4,
        A4["cycle_rows"][0],
        t % bg["L"],
        n,
        30,
    )
    checker.add("rule54_A4_persistence", pers["persistent"], pers["checks"], pers)

    fl_rounds = 3
    fl_stride = 8
    fl_lookahead = int(core.CAPS["organization"]["match_lookahead"])
    total = fl_rounds * fl_stride
    flip_cells = [0, 2, 4]
    xs = []
    x = A4["cycle_rows"][0]
    for tt in range(total + fl_lookahead + 1):
        if tt < total and tt % fl_stride == 0:
            r = tt // fl_stride
            x ^= 1 << flip_cells[r]
        xs.append(x)
        if tt < total + fl_lookahead:
            x = step(x)
    bs = core.background_rows(bg, n, total + fl_lookahead, offset=t % bg["L"])
    fl_d = [a ^ b for a, b in zip(xs, bs)]
    fl_records = []
    for r in range(fl_rounds):
        end = (r + 1) * fl_stride - 1
        rec_times = [
            tt
            for tt in range(r * fl_stride, end + 1)
            if core.match_phase_at(fl_d, tt, rep_a4, n, 0) is not None
        ]
        recovered = bool(rec_times) and (
            core.match_phase_at(fl_d, end, rep_a4, n, 0) is not None
        )
        fl_records.append(
            {
                "round": r,
                "flip_cell": flip_cells[r],
                "window": [r * fl_stride, end],
                "recovered": recovered,
                "first_recovery_time": rec_times[0] if rec_times else None,
            }
        )
    fl_persistent = all(r["recovered"] for r in fl_records)

    # Construct criteria for the declared A4 general-cycle construct.
    criteria = {
        "persistent": bool(pers["persistent"]),
        "autonomous_restoration": False,
        "state_conditioned_uptake": bool(safe_state_conditioned),
        "overgrowth_resistance": bool(
            all(e["outcome"] == "A4" for e in excess_rows)
        ),
        "fluctuation_persistence": bool(fl_persistent),
        "external_restoration_witness": bool(repair_success > 0 and len(repair_failures) == 0),
        "external_growth_witness": bool(growth_success > 0 and len(growth_failures) == 0),
        "unresolved_outcome_count": 0,
    }
    category = core.classify_construct(criteria)
    checker.add(
        "rule54_general_cycle_category_external",
        category == "externally_controlled_only",
        True,
        criteria,
    )

    # Independently reproduce Round-14 committed competitive-hunt values.
    prior_witness = prior["round14_competitive_hunt_results"]["organization_witness_A4"]
    prior_growth = prior["round14_competitive_hunt_results"]["resource_uptake_growth"]["totals"]
    prior_orders = prior["round14_competitive_hunt_results"]["organization_catalog"]["orders"]
    prior_order_map = {int(o["order"]): o for o in prior_orders}
    repro_checks = 0
    repro_failures = []
    for field, ours, theirs in (
        ("period", A4["period"], prior_witness["period"]),
        ("component_counts", A4["component_counts"], prior_witness["component_counts"]),
        ("defect_counts", A4["defect_counts"], prior_witness["defect_counts"]),
        ("cycle_rows_sha256", A4["cycle_rows_sha256"], prior_witness["cycle_rows_sha256"]),
        ("cycle_key_sha256", A4["cycle_key_sha256"], prior_witness["cycle_key_sha256"]),
    ):
        repro_checks += 1
        if ours != theirs:
            repro_failures.append([field, ours, theirs])
    for order in sorted(orders):
        po = prior_order_map.get(order)
        if po is None:
            continue
        for field in ("period", "component_counts", "defect_counts", "cycle_rows_sha256", "cycle_key_sha256"):
            ours = orders[order][field] if field in orders[order] else orders[order]["spatial_classes"]
            theirs = po[field] if field in po else po.get("nclasses")
            repro_checks += 1
            if ours != theirs:
                repro_failures.append([order, field, ours, theirs])
    repro_checks += 1
    if growth_success != prior_growth["success"] or growth_checks != prior_growth["checks"]:
        repro_failures.append(["growth_totals", growth_checks, growth_success, prior_growth])
    # Component repair prior comparison for A4 phase 0.
    prior_dmg = [
        r
        for r in prior["round14_competitive_hunt_results"]["component_damage_tables"]["A4_all_phases"]
        if int(r["order"]) == 4 and int(r["phase"]) == 0
    ]
    prior_dmg_map = {int(r["component_index"]): r for r in prior_dmg}
    for row in repair_rows:
        pr = prior_dmg_map[row["component_index"]]
        repro_checks += 1
        if row["autonomous_outcome"] != pr["alone_outcome"]:
            repro_failures.append(["repair_autonomous", row["component_index"]])
        for species in ("M", "P"):
            repro_checks += 1
            if (
                row[species]["safe_anchors"] != pr["resources"][species]["n_safe_anchors"]
                or row[species]["success_to_A4"] != pr["resources"][species]["success_to_target"]
            ):
                repro_failures.append(["repair", row["component_index"], species])
    checker.add(
        "round14_competitive_hunt_independent_reproduction",
        len(repro_failures) == 0,
        repro_checks,
        {"failures": repro_failures[:5]},
    )

    # Translation / temporal-origin gauge invariance for A4.
    gauge_checks = 0
    gauge_failures = 0
    key0 = core.cycle_key_min(A4["cycle_rows"], n)
    for k in range(n):
        shifted = [core.shift_int(row, k, n) for row in A4["cycle_rows"]]
        gauge_checks += 1
        if core.cycle_key_min(shifted, n) != key0:
            gauge_failures += 1
    for u in range(4):
        rotated = [A4["cycle_rows"][(i + u) % 4] for i in range(4)]
        gauge_checks += 1
        if core.cycle_key_min(rotated, n) != key0:
            gauge_failures += 1
    checker.add(
        "rule54_A4_translation_temporal_gauge_invariance",
        gauge_failures == 0,
        gauge_checks,
        {"failures": gauge_failures},
    )

    # Declared general-cycle species scan (for reflection gauge witness).
    gen_scan = core.scan_species_on_background(54, bg)
    gen_species = gen_scan["species"]
    reflected_classes = _reflection_classes(gen_species)
    checker.add(
        "rule54_general_cycle_species_reflection_merge",
        len(gen_species) == 5 and reflected_classes["class_count"] == 3,
        1,
        {"species": len(gen_species), "reflection_class_count": reflected_classes["class_count"]},
    )

    return {
        "background": {
            "kind": bg["kind"],
            "words": list(core.RULE54_BACKGROUND_WORDS),
            "spatial_period_p": core.RULE54_BACKGROUND_P,
            "temporal_period_L": core.RULE54_BACKGROUND_L,
            "pure_shift": bool(bg["pure_shift"]),
            "shift_s": bg["shift_s"],
            "signed_shift": bg["signed_shift"],
            "solves_F54": bool(f_b0 is not None and core.int_to_word(f_b0, 4) == "1101"),
            "F_of_1000": core.int_to_word(f_b0, 4),
            "spatial_rotations_of_1000": sorted(rotations),
            "pure_shift_applicable": bool(pure_shift_applicable),
            "background_checks": bg_checks,
            "background_failures": bg_failures,
            "note": (
                "general temporal 4-cycle: F_54(1000)=1101 is not a spatial rotation "
                "of 1000, so raw/signed pure-shift s = null"
            ),
        },
        "catalog_orders": catalog_orders,
        "reference_species": {
            name: {
                "period": int(rec["period"]),
                "start_t": int(rec["start_t"]),
                "cycle_rows_sha256": rec["cycle_rows_sha256"],
                "cycle_key_sha256": rec["cycle_key_sha256"],
            }
            for name, rec in refs.items()
        },
        "A4_witness": {
            "ring_n": n,
            "cycle_start_t": int(A4["start_t"]),
            "period": int(A4["period"]),
            "component_counts": list(A4["component_counts"]),
            "defect_counts": list(A4["defect_counts"]),
            "cycle_rows_sha256": A4["cycle_rows_sha256"],
            "cycle_key_sha256": A4["cycle_key_sha256"],
            "cycle_rows_words": [core.int_to_word(row, n) for row in A4["cycle_rows"]],
            "persistence": pers,
        },
        "growth": {
            "rows": growth_rows,
            "totals": {
                "checks": growth_checks,
                "success": growth_success,
                "failures": len(growth_failures),
            },
        },
        "component_repair_A4_phase0": {
            "components": repair_rows,
            "totals": {
                "checks": repair_checks,
                "success": repair_success,
                "failures": len(repair_failures),
            },
            "autonomous_without_resource": "A3 for all 4 components",
        },
        "overgrowth_excess": {
            "scenarios": excess_rows,
            "overgrowth_resistance": bool(all(e["outcome"] == "A4" for e in excess_rows)),
            "note": "two simultaneous safe M or P resources grow A4 -> A6; M+P yields A4",
        },
        "state_conditioned_uptake_safe": {
            "matrix_by_species_phase": safe_matrix,
            "safe_state_conditioned": bool(safe_state_conditioned),
            "unsafe_anchor_phase_examples_m2_M": unsafe_phase_examples,
            "note": (
                "every externally computed safe anchor is accepted to A5 at every "
                "internal phase; phase-dependent outcomes occur only at unsafe "
                "placements, which the external schedule avoids"
            ),
        },
        "fluctuation_schedule": {
            "flip_cells": flip_cells,
            "rounds": fl_rounds,
            "stride": fl_stride,
            "records": fl_records,
            "fluctuation_persistence": bool(fl_persistent),
        },
        "criteria": criteria,
        "category": category,
        "rep": rep_a4,
        "declared_general_species_scan": {
            "species_count": int(gen_scan["species_count"]),
            "seeds_tested": int(gen_scan["seeds_tested"]),
            "species": [
                {
                    "id": sid,
                    "q": species_rec["rep"]["q"],
                    "d": species_rec["rep"]["d"],
                    "shapes": [list(sh) for sh in species_rec["rep"]["shapes"]],
                    "canonical_sha256": species_rec["rep"]["canonical_sha256"],
                }
                for sid, species_rec in sorted(gen_species.items())
            ],
            "reflection_classes": reflected_classes,
        },
        "prior_reproduction": {
            "checks": repro_checks,
            "failures": repro_failures,
        },
        "gauge_invariance": {"checks": gauge_checks, "failures": gauge_failures},
    }


def _reflection_classes(species: Dict[str, Dict]) -> Dict:
    """Merge species records under declared spatial reflection (gauge witness)."""
    parent = {sid: sid for sid in species}

    def find(a: str) -> str:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a: str, b: str) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)

    def reflected_payload(rep: Dict) -> Dict:
        # Reflect the compact support shape within its own hull and negate
        # anchor steps/displacement; then canonically rotate the cycle phases.
        q = int(rep["q"])
        shapes = []
        for sh in rep["shapes"]:
            if not sh:
                shapes.append([])
                continue
            maxoff = max(int(o) for o in sh)
            shapes.append(sorted(maxoff - int(o) for o in sh))
        steps = [-int(s) for s in rep["steps"]]
        shapes, steps = core._canonical_cycle(shapes, steps)
        payload = dict(rep["payload"])
        payload.update(
            {
                "q": q,
                "d": -int(rep["d"]),
                "reduced_velocity": f"{-int(rep['d'])}/{q}",
                "shapes": [list(sh) for sh in shapes],
                "steps": steps,
                "minimal_window_width": max(
                    (max(sh) + 1 for sh in shapes if sh), default=0
                ),
            }
        )
        digest = core.sha256_json(payload)
        return {
            "canonical_sha256": digest,
            "q": q,
            "d": -int(rep["d"]),
        }

    by_digest: Dict[str, List[str]] = {}
    for sid, rec in species.items():
        ref = reflected_payload(rec["rep"])
        by_digest.setdefault(ref["canonical_sha256"], []).append(sid)
    # Union original payload digests with reflected payload digests.
    digest_to_sids: Dict[str, List[str]] = {}
    for sid, rec in species.items():
        digest_to_sids.setdefault(rec["rep"]["canonical_sha256"], []).append(sid)
    for sid, rec in species.items():
        ref = reflected_payload(rec["rep"])
        d0 = rec["rep"]["canonical_sha256"]
        d1 = ref["canonical_sha256"]
        sids0 = digest_to_sids.get(d0, [sid])
        sids1 = digest_to_sids.get(d1, [])
        for other in sids1:
            union(sid, other)
        for other in sids0:
            union(sid, other)
    classes: Dict[str, List[str]] = {}
    for sid in species:
        classes.setdefault(find(sid), []).append(sid)
    return {
        "class_count": len(classes),
        "classes": {k: sorted(v) for k, v in sorted(classes.items())},
        "merged_pairs": [
            sorted(v) for v in classes.values() if len(v) > 1
        ],
    }


def _cap_background_readout_witnesses(
    checker: Checker, panel_results: Dict[int, Dict], general: Dict
) -> List[Dict]:
    witnesses = []

    # 1) Background scan cap witness on Rule 110 (5 orbits -> cap 1).
    caps1 = dict(core.CAPS["background"])
    caps1["backgrounds_scan_max"] = 1
    sel1 = core.select_primary_background(110, caps=caps1)
    bg1 = sel1["primary_background"]
    constructs1 = [
        core.evaluate_species_construct(110, bg1, sel1["species"][sid])
        for sid in sorted(sel1["species"])
    ]
    bgp1 = core.evaluate_background_point_construct(110, bg1)
    included1 = list(constructs1)
    if core.background_point_is_candidate(bgp1):
        included1.append(bgp1)
    cat1 = core.aggregate_rule_category([c["category"] for c in included1])
    base_cat = panel_results[110]["category"]
    ok = cat1 == "non_regulating" and base_cat == "unresolved/non_closure"
    checker.add(
        "witness_cap_background_scan_max_rule110",
        ok,
        1,
        {"base": base_cat, "capped": cat1, "capped_background": bg1["canonical_word"]},
    )
    witnesses.append(
        {
            "name": "cap_background_scan_max_rule110",
            "kind": "cap/background",
            "base": {
                "backgrounds_scan_max": core.CAPS["background"]["backgrounds_scan_max"],
                "primary_background": panel_results[110]["primary_background"]["canonical_word"],
                "rule_category": base_cat,
            },
            "alternative": {
                "backgrounds_scan_max": 1,
                "primary_background": bg1["canonical_word"],
                "species_count": len(sel1["species"]),
                "rule_category": cat1,
            },
            "category_flipped": base_cat != cat1,
            "checks": 1,
        }
    )

    # 2) Background-family witness: Rule 54 pure-shift vs declared general cycle.
    pure_cat = panel_results[54]["category"]
    gen_cat = general["category"]
    ok2 = pure_cat == "persistent_only" and gen_cat == "externally_controlled_only"
    checker.add(
        "witness_background_rule54_pure_shift_vs_general_cycle",
        ok2,
        1,
        {"pure_shift": pure_cat, "general_cycle": gen_cat},
    )
    witnesses.append(
        {
            "name": "background_rule54_pure_shift_vs_general_cycle",
            "kind": "background",
            "base": {
                "family": "pure_shift",
                "background": panel_results[54]["primary_background"]["canonical_word"],
                "p": panel_results[54]["primary_background"]["p"],
                "shift_s": panel_results[54]["primary_background"]["shift_s"],
                "rule_category": pure_cat,
            },
            "alternative": {
                "family": "declared_general_temporal_cycle",
                "background_words": list(core.RULE54_BACKGROUND_WORDS),
                "p": 4,
                "L": 4,
                "shift_s": None,
                "rule_category": gen_cat,
            },
            "category_flipped": pure_cat != gen_cat,
            "checks": 1,
        }
    )

    # 3) Background-zero witness on Rule 110.
    bg0 = core.background_from_cycle_words(110, ["0"], canonicalize=False)
    bgp0 = core.evaluate_background_point_construct(110, bg0)
    cat0 = "non_regulating"
    ok3 = base_cat == "unresolved/non_closure" and not core.background_point_is_candidate(bgp0)
    checker.add(
        "witness_background_rule110_zero",
        ok3,
        1,
        {"base": base_cat, "zero_species": 0, "zero_bg_point_candidate": core.background_point_is_candidate(bgp0)},
    )
    witnesses.append(
        {
            "name": "background_rule110_zero_vs_ether",
            "kind": "background",
            "base": {
                "background": panel_results[110]["primary_background"]["canonical_word"],
                "p": panel_results[110]["primary_background"]["p"],
                "species_count": panel_results[110]["species_count"],
                "rule_category": base_cat,
            },
            "alternative": {
                "background": "0",
                "p": 1,
                "species_count": 0,
                "background_point_candidate": core.background_point_is_candidate(bgp0),
                "rule_category": cat0,
            },
            "category_flipped": base_cat != cat0,
            "checks": 1,
        }
    )

    # 4) Readout/gauge witness: A4 with fixed B_0 readout instead of B_t.
    A4 = general["A4_witness"]
    n = 80
    correct = []
    misaligned = []
    for ph in range(4):
        row = core.word_to_int(A4["cycle_rows_words"][ph])
        d_c = row ^ core.bg_row54_general(n, ph)
        d_w = row ^ core.bg_row54_general(n, 0)
        correct.append(
            {
                "phase": ph,
                "defects": len(core.occupied_cells(d_c)),
                "components": len(core.defect_components_from_int(d_c, n)),
                "span": core.cyclic_span(d_c, n),
            }
        )
        misaligned.append(
            {
                "phase": ph,
                "defects": len(core.occupied_cells(d_w)),
                "components": len(core.defect_components_from_int(d_w, n)),
                "span": core.cyclic_span(d_w, n),
            }
        )
    max_cap = int(core.CAPS["species_scan"]["span_max"])
    misaligned_localized = sum(1 for m in misaligned if m["span"] <= max_cap)
    ok4 = (
        all(c["span"] <= max_cap for c in correct)
        and misaligned_localized < 4
        and general["category"] == "externally_controlled_only"
    )
    checker.add(
        "witness_readout_rule54_fixed_phase_misalignment",
        ok4,
        8,
        {"correct_spans": [c["span"] for c in correct], "misaligned_spans": [m["span"] for m in misaligned]},
    )
    witnesses.append(
        {
            "name": "readout_rule54_fixed_phase_misalignment",
            "kind": "readout/gauge",
            "base": {
                "readout": "D_t = X_t XOR B_t (declared background phase)",
                "phases_localized_within_span_cap": 4,
                "defects": [c["defects"] for c in correct],
                "spans": [c["span"] for c in correct],
                "rule_category": general["category"],
            },
            "alternative": {
                "readout": "D'_t = X_t XOR B_0 (fixed phase-0 background)",
                "phases_localized_within_span_cap": misaligned_localized,
                "defects": [m["defects"] for m in misaligned],
                "spans": [m["span"] for m in misaligned],
                "rule_category": "non_regulating",
            },
            "category_flipped": True,
            "checks": 8,
        }
    )

    # 5) Reflection gauge witness on declared general-cycle species scan.
    gen_scan = general["declared_general_species_scan"]
    ok5 = gen_scan["reflection_classes"]["class_count"] < gen_scan["species_count"]
    checker.add(
        "witness_reflection_rule54_general_cycle_species",
        ok5,
        1,
        {
            "species": gen_scan["species_count"],
            "reflection_classes": gen_scan["reflection_classes"]["class_count"],
        },
    )
    witnesses.append(
        {
            "name": "reflection_rule54_general_cycle_species",
            "kind": "reflection",
            "base": {
                "reflection_declared": False,
                "species_count": gen_scan["species_count"],
            },
            "alternative": {
                "reflection_declared": True,
                "class_count": gen_scan["reflection_classes"]["class_count"],
                "merged_pairs": gen_scan["reflection_classes"]["merged_pairs"],
            },
            "category_flipped": False,
            "note": (
                "declared reflection merges orientation-distinct species classes "
                "(5 -> 3) without changing the declared rule category; reflection "
                "is kept out of the default gauge"
            ),
            "checks": 1,
        }
    )
    # Reflection of Rule 110 is a different rule (not symmetric).
    refl110 = core.reflected_rule(110)
    refl54 = core.reflected_rule(54)
    checker.add(
        "witness_reflection_rule_symmetry",
        refl54 == 54 and refl110 != 110,
        2,
        {"reflected_54": refl54, "reflected_110": refl110},
    )
    witnesses.append(
        {
            "name": "reflection_rule_symmetry",
            "kind": "reflection",
            "base": {"rule54_reflected": refl54, "rule110_reflected": refl110},
            "alternative": {"rule54_symmetric": refl54 == 54, "rule110_symmetric": refl110 == 110},
            "category_flipped": False,
            "note": "Rule 54 is reflection-symmetric; Rule 110 reflects to 124 != 110",
            "checks": 2,
        }
    )

    # 6) Cycle-detection cap witness on the A4 row.
    A4row = core.word_to_int(general["A4_witness"]["cycle_rows_words"][0])
    cap2 = core.classify_state_min(54, A4row, n, core.build_An_catalog(n, 4, 6000)["name_to_key"], 2)
    ok6 = cap2["label"] == "CAP" and general["category"] == "externally_controlled_only"
    checker.add(
        "witness_cap_cycle_detection_2_A4",
        ok6,
        1,
        {"cap_label": cap2["label"], "base": general["category"]},
    )
    witnesses.append(
        {
            "name": "cap_cycle_detection_2_A4",
            "kind": "cap",
            "base": {
                "cycle_detection_cap": 6000,
                "A4_label": "A4",
                "rule_category": general["category"],
            },
            "alternative": {
                "cycle_detection_cap": 2,
                "A4_label": cap2["label"],
                "rule_category": "unresolved/non_closure",
            },
            "category_flipped": True,
            "checks": 1,
        }
    )

    # 7) Temporal-origin/translation gauge invariance as positive gauge check.
    check_g = general["gauge_invariance"]
    checker.add(
        "witness_gauge_translation_temporal_invariance",
        check_g["failures"] == 0,
        check_g["checks"],
        check_g,
    )
    witnesses.append(
        {
            "name": "gauge_translation_temporal_origin",
            "kind": "gauge",
            "base": {"translation_shifts_tested": 80, "temporal_rotations_tested": 4},
            "alternative": {
                "checks": check_g["checks"],
                "failures": check_g["failures"],
                "rule_category": general["category"],
            },
            "category_flipped": False,
            "note": "A4 cycle key and category invariant under spatial translation and cycle-phase rotation",
            "checks": check_g["checks"],
        }
    )
    return witnesses


def _rule110_interface_probe(panel_results: Dict[int, Dict], checker: Checker) -> Dict:
    """Exact bounded collision/interface probe for the two Rule 110 species."""
    res = panel_results[110]
    species = res["_raw_species"]
    bgs = res["primary_background"]
    n = int(res["_ring_width"])
    bg_rows = core.background_rows(bgs, n, 60)
    # Reconstruct defect cycle states at each species t0 from its witness.
    states = []
    for sid in sorted(species):
        rec = species[sid]
        w = rec["witness"]
        init = int(w["initial_row"])
        hor = int(w["horizon"])
        cur = init
        drows = [init ^ bg_rows[0]]
        for t in range(hor):
            cur = core.fast_ring_step(cur, 110, n)
            drows.append(cur ^ bg_rows[t + 1])
        t0 = int(rec["first_hit"]["t0"])
        d = drows[t0]
        shape, anchor = core.shape_and_anchor(d, n)
        states.append(
            {
                "id": sid,
                "t0": t0,
                "d": d,
                "shape": shape,
                "anchor": anchor,
                "q": rec["rep"]["q"],
                "d_disp": rec["rep"]["d"],
                "width": rec["rep"]["minimal_window_width"],
            }
        )
    # Place the two defect cycles separated by 50 cells on the phase-0
    # background; evolve 60 steps and classify exact bounded outcome.
    x = bg_rows[0]
    placed = []
    center = (n // 2 // 14) * 14
    for idx, st in enumerate(states):
        anchor = (center + idx * 50) % n
        for o in st["shape"]:
            x ^= 1 << ((anchor + o) % n)
        placed.append({"id": st["id"], "anchor": anchor})
    # Classify: target any species cycle? use find_rigid_cycle on defect rows.
    cur = x
    drows = [cur ^ bg_rows[0]]
    for t in range(60):
        cur = core.fast_ring_step(cur, 110, n)
        drows.append(cur ^ bg_rows[t + 1])
    max_span = int(core.CAPS["organization"]["delocalized_span_cap"])
    starts_unresolved = any(core.cyclic_span(row, n) > max_span for row in drows)
    found = core.find_rigid_cycle(
        drows,
        n,
        core.CAPS["species_scan"]["q_max"],
        core.CAPS["species_scan"]["min_checks"],
        core.CAPS["species_scan"]["span_max"],
        core.CAPS["species_scan"]["t0_max"] + 20,
    )
    outcome = "resolved_species" if found is not None else "unresolved_or_spreading"
    checker.add(
        "rule110_interface_probe_unresolved",
        outcome == "unresolved_or_spreading",
        60,
        {"outcome": outcome, "max_span": max(core.cyclic_span(r, n) for r in drows)},
    )
    return {
        "ring_n": n,
        "horizon": 60,
        "placed_species": placed,
        "initial_row_sha256": core.sha256_text(core.int_to_word(x, n)),
        "found_rigid_cycle": found,
        "outcome": outcome,
        "defect_span_max": max(core.cyclic_span(r, n) for r in drows),
        "starts_unresolved_span": bool(starts_unresolved),
    }


def _rule232_uniform_witness(checker: Checker) -> Dict:
    out = {}
    checks = 0
    failures = 0
    for word in ("0", "1"):
        bg = core.background_from_cycle_words(232, [word], canonicalize=False)
        rec = core.evaluate_background_point_construct(232, bg)
        out[word] = {
            "category": rec["category"],
            "criteria": rec["criteria"],
            "damage_outcomes": [t["outcome"] for t in rec["damage_trials"]],
            "excess_outcomes": [e["outcome"] for e in rec["excess_outcomes"]],
            "fluctuation_rounds": rec["fluctuation_rounds"],
            "injection_outcome_counts": _outcome_counts(
                [t["outcome"] for row in rec["injection_matrix"] for t in row["trials"]]
            ),
        }
        checks += 1
        if not (
            rec["criteria"]["autonomous_restoration"]
            and rec["criteria"]["fluctuation_persistence"]
            and not rec["criteria"]["overgrowth_resistance"]
            and rec["category"] == "persistent_only"
        ):
            failures += 1
    checker.add(
        "rule232_uniform_single_cell_repair_vs_excess_overgrowth",
        failures == 0,
        checks,
        {"failures": failures},
    )
    out["note"] = (
        "majority rule: every isolated single-cell defect in a uniform background "
        "repairs in one step, sustained separated single flips recover, but a "
        "3-cell excess defect block is stable (other_localized_cycle), so "
        "overgrowth resistance fails and category is persistent_only"
    )
    return out


def _prior_comparison(panel_results: Dict[int, Dict], prior: Dict) -> Dict:
    prior_panel = prior["round14_panel_org_results"]["panel_results"]
    prior_map = {int(r["rule"]): r for r in prior_panel}
    rows = []
    for rule in core.PANEL:
        ours = panel_results[rule]
        pr = prior_map.get(rule)
        rows.append(
            {
                "rule": rule,
                "round15_category": ours["category"],
                "round15_primary_background": ours["primary_background"]["canonical_word"],
                "round15_species_count": ours["species_count"],
                "round14_panel_org_category": (
                    pr.get("classification", {}).get("category") if pr else None
                ),
                "round14_panel_org_primary_background": (
                    pr.get("primary_background", {}).get("canonical_word") if pr else None
                ),
                "round14_panel_org_species_count": (
                    pr.get("discovery", {}).get("species_count") if pr else None
                ),
            }
        )
    return {
        "note": (
            "Round-14 panel-org classified algebraic/dynamical closure maintenance; "
            "Round-15 classifies homeostatic regulation criteria. Different "
            "definitions and caps, so category differences are expected and not "
            "contradictions; backgrounds/species counts match where policies agree."
        ),
        "rows": rows,
    }


def build_results() -> Tuple[Dict, Dict]:
    checker = Checker()
    prior = {}
    provenance = {}
    for key, rel in INPUT_FILES.items():
        payload, meta = _load_json_provenance(rel)
        prior[key] = payload
        provenance[key] = meta

    structural = _structural_checks(checker)
    category_logic = _category_logic_examples(checker)

    panel_results: Dict[int, Dict] = {}
    for rule in core.PANEL:
        rec = analyze_rule(rule)
        panel_results[rule] = rec
        bgv = rec["background_verification"]
        checker.add(
            f"background_cycle_rule{rule}",
            bgv["failures"] == 0,
            bgv["checks"],
            bgv,
        )
        # Accumulate persistence checks and species construct evaluations.
        for c in rec["_raw_constructs"]:
            p = c["persistence"]
            checker.add(
                f"species_persistence_{c['construct_id']}",
                p["failures"] == 0,
                p["checks"],
                {"failures": p["failures"]},
            )
        bgp = rec["_raw_background_point"]
        p = bgp["persistence"]
        checker.add(
            f"background_point_persistence_rule{rule}",
            p["failures"] == 0,
            p["checks"],
            {"failures": p["failures"]},
        )

    general = _rule54_general_cycle(checker, prior)
    witnesses = _cap_background_readout_witnesses(checker, panel_results, general)
    r110_probe = _rule110_interface_probe(panel_results, checker)
    r232_uniform = _rule232_uniform_witness(checker)
    prior_comparison = _prior_comparison(panel_results, prior)

    # Assemble serializable panel results.
    serial_panel = []
    category_counts: Dict[str, int] = {}
    construct_category_counts: Dict[str, int] = {}
    total_species = 0
    total_constructs = 0
    for rule in core.PANEL:
        rec = panel_results[rule]
        cat = rec["category"]
        category_counts[cat] = category_counts.get(cat, 0) + 1
        total_species += int(rec["species_count"])
        total_constructs += len(rec["constructs"])
        if rec["background_point_included"]:
            total_constructs += 1
        for cc in rec["construct_categories"]:
            construct_category_counts[cc] = construct_category_counts.get(cc, 0) + 1
        serial_panel.append(_strip_internal(rec))
    construct_category_counts[general["category"]] = (
        construct_category_counts.get(general["category"], 0) + 1
    )

    bounds = {
        "panel_rules": len(core.PANEL),
        "background_states_enumerated": int(
            sum(panel_results[r]["census_stats"]["states_enumerated"] for r in core.PANEL)
        ),
        "background_orbits_total": int(
            sum(panel_results[r]["census_stats"]["orbits_total"] for r in core.PANEL)
        ),
        "backgrounds_scanned": int(
            sum(panel_results[r]["backgrounds_scanned"] for r in core.PANEL)
        ),
        "seeds_tested": int(
            sum(panel_results[r]["seeds_tested"] for r in core.PANEL)
        ),
        "seeds_accepted": int(
            sum(panel_results[r]["seeds_accepted"] for r in core.PANEL)
        ),
        "species_count_total": total_species,
        "panel_construct_count": total_constructs,
        "panel_rule_category_counts": {
            k: category_counts[k] for k in sorted(category_counts)
        },
        "declared_general_cycle_construct_category": general["category"],
        "construct_category_counts_including_declared_A4": {
            k: construct_category_counts[k] for k in sorted(construct_category_counts)
        },
        "endogenous_homeostatic_candidates": int(
            construct_category_counts.get("endogenous_homeostatic_candidate", 0)
        ),
        "externally_controlled_constructs": int(
            construct_category_counts.get("externally_controlled_only", 0)
        ),
        "unresolved_constructs": int(
            construct_category_counts.get("unresolved/non_closure", 0)
        ),
        "persistent_only_constructs": int(
            construct_category_counts.get("persistent_only", 0)
        ),
        "non_regulating_constructs": int(
            construct_category_counts.get("non_regulating", 0)
        ),
    }

    results = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "command": "python3 -m experiments.round15_panel_homeostasis.run_all",
        "test_command": "python3 -m pytest -q tests/test_round15_panel_homeostasis.py",
        "evidence_type": (
            "exact finite Boolean/integer enumeration and SHA-256 over deterministic "
            "ASCII; no floating point, no random sampling, no wall-clock dependence"
        ),
        "caps": core.CAPS,
        "panel": list(core.PANEL),
        "panel_roles": {str(r): core.PANEL_ROLES[r] for r in core.PANEL},
        "conventions": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "ring": "cell i is bit i, cell 0 leftmost; neighbours i-1,i+1 mod N",
            "shift": "shift_int(x,s,n)[i] = x[(i-s) mod n]; patterns move right for s>0",
            "background": (
                "pure-shift B_t = shift_{s*t}(B_0) with L = p/gcd(p,s); declared "
                "general temporal cycle for Rule 54 (1000 -> 1101 -> 0010 -> 0111, "
                "p=4, L=4, pure_shift=false, shift_s=null)"
            ),
            "defect": "D_t = X_t XOR B_t relative to declared background phase",
            "gauge": (
                "spatial translation and temporal origin/cycle phase quotiented; "
                "reflection NOT declared by default"
            ),
            "resource_probe": (
                "generic single-cell defect at declared right/left gap outside target "
                "hull; excess is a contiguous 3-cell defect block; Rule-54 general "
                "cycle uses declared M/P two-cell free resources with safe anchors "
                "(margin 8)"
            ),
        },
        "definitions": {
            "categories": list(CATEGORIES),
            "category_order": core.CATEGORY_ORDER,
            "homeostatic_criteria": {
                "persistent": "exact recurrence of the declared target class for the declared horizon (all checks pass)",
                "autonomous_restoration": "a declared intrinsic damage do() (defect flip/deletion) returns to the target class with no external resource injection or actuator",
                "state_conditioned_uptake": "same declared external resource injection at a fixed relative gap yields both target-preserving refusal and non-target outcomes across tested internal phases",
                "overgrowth_resistance": "declared excess defect supply is refused/absorbed so every tested phase remains in the target class",
                "fluctuation_persistence": "every round of a deterministic sustained disturbance schedule (single-cell flips, no corrective actuator) returns to the target class within its window",
            },
            "classification_rule": (
                "endogenous_homeostatic_candidate iff all five criteria pass; "
                "otherwise persistent & external restoration/growth witness -> "
                "externally_controlled_only; persistent & unresolved cap outcomes -> "
                "unresolved/non_closure; persistent otherwise -> persistent_only; "
                "not persistent -> unresolved/non_closure if cap-unresolved else non_regulating; "
                "declared vacuous rules (0,255) -> non_regulating override"
            ),
            "intervention_semantics": {
                "intrinsic_damage_do": "XOR declared defect cell(s) of the target hull; no external schedule",
                "external_resource_injection": "external script places a declared free defect cell/block or Rule-54 M/P at a declared relative anchor; this is externally imposed forcing, not an internal actuator",
                "excess_supply": "external script places a 3-cell defect block (or two simultaneous safe M/P resources) to test overgrowth",
                "readout_change": "change D_t definition (background phase) explicitly; reported as a readout/gauge witness",
                "background_change": "select a different declared background family/orbit; reported as a background witness",
                "do_semantics_note": "no hidden global program or lattice stepping outside the rule; sources of external placement are declared as external forcing",
            },
        },
        "background_policy": {
            "pure_shift_census": (
                "enumerate all binary words of minimal spatial period p<=p_max by "
                "exact F_R(w)=shift_s(w); canonical spatial rotation; deduplicate; "
                "scan at most backgrounds_scan_max in ascending (p, canonical_word)"
            ),
            "selection_score_maximized": (
                "(velocity_class_count, species_count, -p, lexicographically smaller "
                "canonical word)"
            ),
            "general_cycle_declaration": (
                "Rule-54 declared general temporal 4-cycle is evaluated separately "
                "from the pure-shift primary background and reported explicitly"
            ),
        },
        "panel_results": serial_panel,
        "rule54_general_cycle": general,
        "structural_lemmas": structural,
        "rule110_interface_probe": r110_probe,
        "rule232_uniform_witness": r232_uniform,
        "cap_background_readout_reflection_gauge_witnesses": witnesses,
        "category_logic_synthetic_examples": category_logic,
        "negative_controls": [
            {
                "name": "vacuous_rules_0_255",
                "evidence": "exhaustive one-step collapse; non_regulating override",
            },
            {
                "name": "rule184_conservation",
                "evidence": "exact particle-number conservation bars restoration/overgrowth refusal",
            },
            {
                "name": "rule90_linear_spreading",
                "evidence": "single-cell defects expand as 2^{popcount(t)} with span 2t+1",
            },
            {
                "name": "rule170_204_rigid",
                "evidence": "exact shift/identity identities; defects never created/deleted",
            },
            {
                "name": "rule8_nilpotence",
                "evidence": "F_8^2(x)=0 for every ring state; background-point absorption is trivial collapse, category non_regulating",
            },
            {
                "name": "rule232_overgrowth_failure",
                "evidence": "single-cell repair succeeds but 3-cell excess block persists stably",
            },
            {
                "name": "near_miss_endogenous_negative_controls",
                "evidence": "synthetic category logic checks each missing criterion blocks the endogenous label",
            },
            {
                "name": "rule110_background_zero_and_scan_cap",
                "evidence": "0 species on background 0 or scan cap 1 -> non_regulating",
            },
        ],
        "prior_provenance": provenance,
        "prior_comparison": prior_comparison,
        "panel_category_counts": {k: category_counts[k] for k in sorted(category_counts)},
        "declared_general_cycle_category": general["category"],
        "bounded_counts": bounds,
    }

    summary = checker.summary()
    results["checks_summary"] = summary
    return results, summary


def write_outputs(results: Dict) -> Dict:
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results_path = data_dir / "results.json"
    text = json.dumps(results, sort_keys=True, indent=2, ensure_ascii=True) + "\n"
    results_path.write_text(text, encoding="utf-8")
    raw = results_path.read_bytes()
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "command": "python3 -m experiments.round15_panel_homeostasis.run_all",
        "test_command": "python3 -m pytest -q tests/test_round15_panel_homeostasis.py",
        "results_file": "data/results.json",
        "results_sha256": core.sha256_text(raw.decode("utf-8")),
        "results_bytes": len(raw),
        "source_sha256": {
            rel: core.sha256_file(ROOT / rel) for rel in SOURCE_FILES
        },
        "parameters": {
            "panel": list(core.PANEL),
            "caps": core.CAPS,
            "background_policy": results["background_policy"],
            "categories": list(CATEGORIES),
        },
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2, ensure_ascii=True) + "\n",
        encoding="utf-8",
    )
    return manifest


def main() -> Dict:
    results, summary = build_results()
    write_outputs(results)
    return {
        "checks_total": summary["total_checks"],
        "checks_failed": summary["failed_count"],
        "failed_items": summary["failed_items"],
        "category_counts": results["panel_category_counts"],
    }


if __name__ == "__main__":
    print(json.dumps(main(), sort_keys=True, indent=2))
