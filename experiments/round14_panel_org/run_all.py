"""Deterministic driver for Round-14 lane A3 ``panel-org``.

Run from repository root::

    python3 -m experiments.round14_panel_org.run_all

Writes ``data/results.json`` and ``manifest.json``.  Every number is produced
by exact Boolean / integer enumeration and SHA-256 over deterministic ASCII
serializations; no floating point and no wall-clock dependence.  Prior lanes'
committed JSON files are parsed as read-only data with SHA-256 provenance; no
sibling-lane code is imported.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from . import core

LANE = "round14_panel_org"
OWNER = "round14-panel-org"
ROUND = 14
ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent

SOURCE_FILES = [
    "experiments/round14_panel_org/__init__.py",
    "experiments/round14_panel_org/core.py",
    "experiments/round14_panel_org/run_all.py",
    "experiments/round14_panel_org/notes.md",
    "experiments/round14_panel_org/claims.tsv",
    "tests/test_round14_panel_org.py",
]

INPUT_FILES = {
    "round12_panel_closure": "experiments/round12_panel_closure/data/results.json",
    "round12_closure_model": "experiments/round12_closure_model/data/results.json",
    "round13_closure_chemistry": "experiments/round13_closure_chemistry/data/results.json",
    "round11_rule110_catalog": "experiments/round11_rule110_catalog/data/results.json",
    "round11_collisions": "experiments/round11_collisions/data/results.json",
}


def _load_json(rel: str) -> Tuple[Dict, Dict]:
    path = ROOT / rel
    payload = json.loads(path.read_text(encoding="utf-8"))
    meta = {
        "path": rel,
        "sha256": core.sha256_file(path),
        "bytes": path.stat().st_size,
    }
    return payload, meta


def _background_summary(bg: Dict) -> Dict:
    return {
        "p": int(bg["p"]),
        "L": int(bg["L"]),
        "kind": bg.get("kind", "pure_shift"),
        "pure_shift": bool(bg["pure_shift"]),
        "shift_s": bg.get("shift_s"),
        "signed_shift": bg.get("signed_shift"),
        "canonical_word": bg["canonical_word"],
        "canonical_words": list(bg["canonical_words"]),
        "canonical_sha256": bg["canonical_sha256"],
    }


def _species_summary(rec: Dict) -> Dict:
    rep = rec["rep"]
    return {
        "id": rep["id"],
        "canonical_sha256": rep["canonical_sha256"],
        "q": int(rep["q"]),
        "d": int(rep["d"]),
        "reduced_velocity": rep["reduced_velocity"],
        "minimal_window_width": int(rep["minimal_window_width"]),
        "shapes": [list(sh) for sh in rep["shapes"]],
        "steps": [int(x) for x in rep["steps"]],
        "occurrences": int(rec["occurrences"]),
        "first_hit": rec["first_hit"],
        "alignments": list(rec.get("alignments", [])),
    }


def _analyze_rule(rule: int, species_scan_caps: Optional[Dict] = None) -> Dict:
    primary = core.select_primary_background(rule)
    bg = primary["primary_background"]
    species = primary["species"]
    alg = core.algebraic_closure(rule, bg)
    realized = core.realized_algebraic_words(
        alg["final_species"], [species[sid]["rep"] for sid in sorted(species)]
    )
    dyn = core.dynamic_closure(rule, bg, species)
    maint = core.maintenance_tests(rule, bg, species)
    classification = core.classify_rule_record(alg, len(species), dyn, maint)

    species_rows = []
    verification_checks = 0
    verification_failures = 0
    for sid in sorted(
        species,
        key=lambda s: (
            int(species[s]["rep"]["q"]),
            int(species[s]["rep"]["minimal_window_width"]),
            abs(int(species[s]["rep"]["d"])),
            s,
        ),
    ):
        rec = species[sid]
        aligns = rec.get("alignments", [])
        ver = (
            core.verify_species_template(
                rule, bg, rec["rep"], alignment=aligns[0]
            )
            if aligns
            else {"verified": False, "checks": 0, "failures": 1}
        )
        verification_checks += int(ver.get("checks", 0))
        verification_failures += int(ver.get("failures", 1))
        row = _species_summary(rec)
        row["verification"] = {
            "verified": bool(ver.get("verified", False)),
            "checks": int(ver.get("checks", 0)),
            "failures": int(ver.get("failures", 0)),
            "alignment": ver.get("alignment"),
        }
        species_rows.append(row)

    record = {
        "rule": int(rule),
        "role": core.PANEL_ROLES[rule],
        "symmetry": {
            "reflected_rule": core.reflected_rule(rule),
            "reflection_symmetric": core.is_reflection_symmetric(rule),
            "default_reflection_equivalence": False,
        },
        "background_census": primary["census_stats"],
        "background_scan": primary["background_scan"],
        "backgrounds_scanned": int(primary["backgrounds_scanned"]),
        "backgrounds_skipped": int(primary["backgrounds_skipped"]),
        "primary_background": _background_summary(bg),
        "primary_score": primary["primary_score"],
        "discovery": {
            "ring_width": int(primary["ring_width"]),
            "seeds_tested": int(primary["scan"]["seeds_tested"]),
            "seeds_accepted": int(primary["scan"]["seeds_accepted"]),
            "species_count": len(species),
            "patch_consistency_failures": int(
                primary["scan"]["patch_consistency_failures"]
            ),
            "species_with_zero_alignments": sum(
                1 for rec in species.values() if not rec.get("alignments")
            ),
            "template_verification_checks": verification_checks,
            "template_verification_failures": verification_failures,
            "species": species_rows,
        },
        "algebraic": {
            "elementary_tested_words": int(alg["elementary"]["tested_words"]),
            "elementary_active_count": int(alg["elementary"]["active_count"]),
            "elementary_active_words": list(alg["elementary"]["active_words"]),
            "elementary_witness_first3": [
                [w, alg["elementary"]["witness"][w]]
                for w in alg["elementary"]["active_words"][:3]
            ],
            "word_len_max": int(alg["word_len_max"]),
            "elementary_len_max": int(alg["elementary_len_max"]),
            "max_rounds": int(alg["max_rounds"]),
            "initial_species": list(alg["initial_species"]),
            "final_species": list(alg["final_species"]),
            "final_count": int(alg["final_count"]),
            "rounds_run": int(alg["rounds_run"]),
            "rounds": alg["rounds"],
            "fixed_point_at_width_cap": bool(alg["fixed_point_at_width_cap"]),
            "width_cap_escape_products_total": int(
                alg["width_cap_escape_products_total"]
            ),
            "width_cap_truncated": bool(alg["width_cap_truncated"]),
            "status": alg["status"],
            "scope": alg["scope"],
            "spatial_realization": realized,
        },
        "dynamic_closure": dyn,
        "maintenance": maint,
        "classification": classification,
    }
    record["rule_table_sha256"] = core.sha256_json(
        {
            "rule": record["rule"],
            "primary_background": record["primary_background"],
            "species_ids": [sp["id"] for sp in species_rows],
            "algebraic_final": record["algebraic"]["final_species"],
            "dynamic_modality": dyn["modality"],
            "maintenance_candidate_criteria_met": maint.get(
                "candidate_criteria_met", False
            ),
            "classification": classification,
        }
    )
    return record


# ---------------------------------------------------------------------------
# Structural lemmas (exact finite checks)
# ---------------------------------------------------------------------------


def _fast_step_checks() -> Dict:
    checks = 0
    failures = 0
    for rule in core.PANEL:
        for n in (1, 2, 3, 4, 5):
            for x in range(1 << n):
                checks += 1
                if core.fast_ring_step(x, rule, n) != core.ring_step(x, rule, n):
                    failures += 1
    shift_ok = (
        core.int_to_word(
            core.shift_int(core.word_to_int("001"), 1, 3), 3
        )
        == "100"
        and core.int_to_word(
            core.shift_int(core.word_to_int("100"), -1, 3), 3
        )
        == "001"
    )
    return {
        "checks": checks,
        "failures": failures,
        "shift_convention_ok": shift_ok,
    }


def _trivial_vacuity_lemma(results_by_rule: Dict[int, Dict]) -> Dict:
    rows = []
    total_checks = 0
    total_failures = 0
    for rule, expected_bit in ((0, 0), (255, 1)):
        checks = 0
        failures = 0
        for n in range(1, 9):
            target = ((1 << n) - 1) if expected_bit else 0
            for x in range(1 << n):
                checks += 1
                if core.fast_ring_step(x, rule, n) != target:
                    failures += 1
        total_checks += checks
        total_failures += failures
        res = results_by_rule[rule]
        rows.append(
            {
                "rule": rule,
                "exhaustive_ring_widths": "1..8",
                "checks": checks,
                "failures": failures,
                "one_step_constant_target": "all-1" if expected_bit else "all-0",
                "spatial_species_count": int(res["discovery"]["species_count"]),
                "algebraic_active_count": int(
                    res["algebraic"]["elementary_active_count"]
                ),
                "classification": res["classification"]["category"],
            }
        )
    return {
        "statement": (
            "F_0 maps every ring row to the uniform 0 row in one step and F_255 "
            "maps every ring row to the uniform 1 row in one step; their only "
            "pure-shift backgrounds are the uniform fixed points, so every "
            "finite defect decays in one step and no persistent localized "
            "species or rule-active algebraic word exists under the declared "
            "caps."
        ),
        "scope": "exhaustive over ring widths 1..8 (510 checks per rule) plus the declared bounded scans",
        "rows": rows,
        "total_checks": total_checks,
        "total_failures": total_failures,
    }


def _affine_and_structural_lemma(results_by_rule: Dict[int, Dict]) -> Dict:
    affine = []
    nonlinear = []
    superposition_checks = 0
    superposition_failures = 0
    n = 4
    n_states = 1 << n
    for rule in core.PANEL:
        rep = core.affine_representation(rule)
        if rep is not None:
            rule_checks = 0
            rule_failures = 0
            for x in range(n_states):
                fx = core.fast_ring_step(x, rule, n)
                for y in range(n_states):
                    fp = core.fast_ring_step(y, rule, n)
                    for b in range(n_states):
                        rule_checks += 1
                        lhs = core.fast_ring_step(x ^ y ^ b, rule, n)
                        rhs = fx ^ fp ^ core.fast_ring_step(b, rule, n)
                        if lhs != rhs:
                            rule_failures += 1
            superposition_checks += rule_checks
            superposition_failures += rule_failures
            affine.append(
                {
                    "rule": rule,
                    "coefficients": rep,
                    "ring_width": n,
                    "triples_checked": rule_checks,
                    "failures": rule_failures,
                }
            )
        else:
            witness = None
            for x in range(n_states):
                fx = core.fast_ring_step(x, rule, n)
                for y in range(n_states):
                    fy = core.fast_ring_step(y, rule, n)
                    for b in range(n_states):
                        lhs = core.fast_ring_step(x ^ y ^ b, rule, n)
                        rhs = fx ^ fy ^ core.fast_ring_step(b, rule, n)
                        if lhs != rhs and witness is None:
                            witness = {"x": x, "y": y, "b": b, "lhs": lhs, "rhs": rhs}
            nonlinear.append({"rule": rule, "superposition_witness": witness})
    # Exact ring identities / conserved quantities for structural rules.
    identities = {}
    for name, fn in (
        (
            "rule170_shift_minus1",
            lambda x, n: core.fast_ring_step(x, 170, n) == core.shift_int(x, -1, n),
        ),
        (
            "rule204_identity",
            lambda x, n: core.fast_ring_step(x, 204, n) == x,
        ),
        (
            "rule90_left_xor_right",
            lambda x, n: core.fast_ring_step(x, 90, n)
            == (core.shift_int(x, -1, n) ^ core.shift_int(x, 1, n)),
        ),
        (
            "rule184_particle_number_conservation",
            lambda x, n: core.fast_ring_step(x, 184, n).bit_count() == x.bit_count(),
        ),
    ):
        checks = 0
        failures = 0
        for width in range(1, 9):
            for x in range(1 << width):
                checks += 1
                if not fn(x, width):
                    failures += 1
        identities[name] = {
            "rings": "1..8 exhaustive",
            "checks": checks,
            "failures": failures,
        }
    # Rule-184 signed background charge on even rings, horizon 4.
    charge_checks = 0
    charge_failures = 0
    for width in (2, 4, 6):
        bg_ones = width // 2
        for x in range(1 << width):
            cur = x
            for _ in range(4):
                charge_checks += 1
                if cur.bit_count() - bg_ones != x.bit_count() - bg_ones:
                    charge_failures += 1
                cur = core.fast_ring_step(cur, 184, width)
    identities["rule184_signed_background_charge"] = {
        "rings": "2,4,6 horizon 4",
        "checks": charge_checks,
        "failures": charge_failures,
    }
    return {
        "affine_rules": affine,
        "nonlinear_rules": nonlinear,
        "superposition_checks": superposition_checks,
        "superposition_failures": superposition_failures,
        "exact_identities": identities,
        "panel_rule90_behavior": {
            "rule": 90,
            "identity": "F_90(x) = shift_{-1}(x) XOR shift_{+1}(x)",
            "spatial_species_count": int(
                results_by_rule[90]["discovery"]["species_count"]
            ),
            "algebraic_active_count": int(
                results_by_rule[90]["algebraic"]["elementary_active_count"]
            ),
            "classification": results_by_rule[90]["classification"]["category"],
            "note": "affine single-defect light cone spreads; no rigid localized species within declared caps",
        },
        "panel_rule170_behavior": {
            "rule": 170,
            "identity": "F_170(x) = shift_{-1}(x)",
            "spatial_species_count": int(
                results_by_rule[170]["discovery"]["species_count"]
            ),
            "velocity_classes": results_by_rule[170]["primary_score"][
                "velocity_classes"
            ],
            "classification": results_by_rule[170]["classification"]["category"],
            "note": "every localized word is a rigid q=1,d=-1 species; one velocity class -> empty approaching domain",
        },
        "panel_rule204_behavior": {
            "rule": 204,
            "identity": "F_204(x) = x",
            "spatial_species_count": int(
                results_by_rule[204]["discovery"]["species_count"]
            ),
            "velocity_classes": results_by_rule[204]["primary_score"][
                "velocity_classes"
            ],
            "classification": results_by_rule[204]["classification"]["category"],
            "note": "every localized word is a fixed q=1,d=0 species; one velocity class -> empty approaching domain",
        },
    }


def _rule184_lemma(results_by_rule: Dict[int, Dict]) -> Dict:
    res = results_by_rule[184]
    return {
        "rule": 184,
        "primary_background": res["primary_background"],
        "spatial_species_count": int(res["discovery"]["species_count"]),
        "species_parameters": [
            [sp["id"], sp["q"], sp["d"], sp["minimal_window_width"], sp["shapes"]]
            for sp in res["discovery"]["species"]
        ],
        "dynamic_modality": res["dynamic_closure"]["modality"],
        "dynamic_outcome_totals": res["dynamic_closure"]["outcome_totals"],
        "classification": res["classification"]["category"],
        "prior_round12_outcomes": {
            "note": "compared in prior_comparison table; round12 strong_closure with 5 annihilation and 4 resolved_known at full alignment domain",
        },
    }


def _receipt_for_scan(rule: int, bg: Dict, scan_caps: Optional[Dict] = None) -> Dict:
    scan = core.scan_species_on_background(rule, bg, scan_caps)
    species = scan["species"]
    for sid in sorted(species):
        al = core.valid_alignments(rule, bg, species[sid]["rep"])
        species[sid]["alignments"] = al["alignments"]
    alg = core.algebraic_closure(rule, bg)
    dyn = core.dynamic_closure(rule, bg, species)
    maint = core.maintenance_tests(rule, bg, species)
    classification = core.classify_rule_record(alg, len(species), dyn, maint)
    return {
        "rule": rule,
        "background": _background_summary(bg),
        "scan_caps": dict(scan_caps if scan_caps is not None else core.CAPS["species_scan"]),
        "seeds_tested": int(scan["seeds_tested"]),
        "seeds_accepted": int(scan["seeds_accepted"]),
        "species_count": len(species),
        "species_parameters": [
            [
                sid,
                int(species[sid]["rep"]["q"]),
                int(species[sid]["rep"]["d"]),
                int(species[sid]["rep"]["minimal_window_width"]),
                species[sid]["rep"]["shapes"],
            ]
            for sid in sorted(species)
        ],
        "algebraic_final_count": int(alg["final_count"]),
        "algebraic_status": alg["status"],
        "dynamic_modality": dyn["modality"],
        "dynamic_outcome_totals": dyn["outcome_totals"],
        "maintenance_candidate_criteria_met": bool(
            maint.get("candidate_criteria_met", False)
        ),
        "classification": classification["category"],
        "classification_reason": classification["reason"],
    }


def _cap_and_gauge_witnesses(results_by_rule: Dict[int, Dict]) -> Dict:
    witnesses: Dict[str, Dict] = {}

    # 1. Rule 110 q_max cap witness.
    prim110 = core.select_primary_background(110)
    bg110 = prim110["primary_background"]
    scan_caps_q4 = copy.deepcopy(core.CAPS["species_scan"])
    scan_caps_q4["q_max"] = 4
    w110q4 = _receipt_for_scan(110, bg110, scan_caps_q4)
    witnesses["rule110_q_max_4"] = {
        "baseline": {
            "q_max": int(core.CAPS["species_scan"]["q_max"]),
            "species_count": int(results_by_rule[110]["discovery"]["species_count"]),
            "species_parameters": [
                [sp["id"], sp["q"], sp["d"], sp["minimal_window_width"]]
                for sp in results_by_rule[110]["discovery"]["species"]
            ],
            "dynamic_modality": results_by_rule[110]["dynamic_closure"]["modality"],
            "classification": results_by_rule[110]["classification"]["category"],
        },
        "variant": w110q4,
        "verdict_changed": (
            results_by_rule[110]["classification"]["category"]
            != w110q4["classification"]
        ),
    }

    # 2. Rule 110 background choice witness: uniform 0 vs ether.
    census110 = core.enumerate_pure_shift_backgrounds(110)
    bg0 = next(o for o in census110["orbits"] if int(o["p"]) == 1)
    w110bg0 = _receipt_for_scan(110, bg0)
    witnesses["rule110_background_zero"] = {
        "baseline": {
            "background": results_by_rule[110]["primary_background"],
            "species_count": int(results_by_rule[110]["discovery"]["species_count"]),
            "classification": results_by_rule[110]["classification"]["category"],
        },
        "variant": w110bg0,
        "verdict_changed": (
            results_by_rule[110]["classification"]["category"]
            != w110bg0["classification"]
        ),
    }

    # 3. Rule 54 background-family witness: pure-shift primary vs general
    # temporal-cycle ether 0001.
    bg54_general = core.background_from_cycle_words(
        54, ["0001", "1011", "0100", "1110"]
    )
    w54_general = _receipt_for_scan(54, bg54_general)
    witnesses["rule54_background_family_general_cycle"] = {
        "baseline": {
            "background": results_by_rule[54]["primary_background"],
            "species_count": int(results_by_rule[54]["discovery"]["species_count"]),
            "dynamic_modality": results_by_rule[54]["dynamic_closure"]["modality"],
            "classification": results_by_rule[54]["classification"]["category"],
        },
        "variant": w54_general,
        "verdict_changed": (
            results_by_rule[54]["classification"]["category"]
            != w54_general["classification"]
        ),
    }

    # 4. Rule 54 seed_len_max cap witness on the general-cycle ether.
    for seed_len in (2, 3):
        caps = copy.deepcopy(core.CAPS["species_scan"])
        caps["seed_len_max"] = seed_len
        w = _receipt_for_scan(54, bg54_general, caps)
        key = f"rule54_general_cycle_seed_len_max_{seed_len}"
        witnesses[key] = {
            "baseline": {
                "seed_len_max": int(core.CAPS["species_scan"]["seed_len_max"]),
                "species_count": int(w54_general["species_count"]),
                "dynamic_modality": w54_general["dynamic_modality"],
                "classification": w54_general["classification"],
            },
            "variant": w,
            "verdict_changed": w54_general["classification"] != w["classification"],
        }

    # 5. Rule 54 reflection-equivalence witness on the general-cycle ether.
    scan54 = core.scan_species_on_background(54, bg54_general)
    species54 = scan54["species"]
    for sid in sorted(species54):
        species54[sid]["alignments"] = core.valid_alignments(
            54, bg54_general, species54[sid]["rep"]
        )["alignments"]
    refl_classes = {}
    refl_rows = []
    for sid in sorted(species54):
        rep = species54[sid]["rep"]
        rc = core.reflection_canonical_id(rep, bg54_general, 54)
        refl_rows.append(
            {
                "species_id": sid,
                "q": int(rep["q"]),
                "d": int(rep["d"]),
                "width": int(rep["minimal_window_width"]),
                "reflection_class_id": rc["id"],
            }
        )
        refl_classes.setdefault(rc["id"], []).append(sid)
    witnesses["rule54_reflection_equivalence_general_cycle"] = {
        "rule_reflection_symmetric": core.is_reflection_symmetric(54),
        "background": _background_summary(bg54_general),
        "default_reflection_equivalence": False,
        "species_count_default": len(species54),
        "species_count_under_declared_reflection": len(refl_classes),
        "rows": refl_rows,
        "reflection_classes": {k: sorted(v) for k, v in sorted(refl_classes.items())},
        "merged_pairs": sorted(
            sorted(v) for v in refl_classes.values() if len(v) > 1
        ),
        "verdict_note": (
            "declaring reflection merges opposite-velocity mirror partners; "
            "this lane keeps reflection off by default"
        ),
    }

    # 6. Rule 54 pure-shift seed_len_max species-cap witness.
    caps_sl2 = copy.deepcopy(core.CAPS["species_scan"])
    caps_sl2["seed_len_max"] = 2
    w54_sl2 = _receipt_for_scan(
        54,
        core.select_primary_background(54)["primary_background"],
        caps_sl2,
    )
    witnesses["rule54_pure_shift_seed_len_max_2"] = {
        "baseline": {
            "seed_len_max": int(core.CAPS["species_scan"]["seed_len_max"]),
            "species_count": int(results_by_rule[54]["discovery"]["species_count"]),
            "classification": results_by_rule[54]["classification"]["category"],
        },
        "variant": w54_sl2,
        "verdict_changed": (
            results_by_rule[54]["classification"]["category"]
            != w54_sl2["classification"]
        ),
    }
    return witnesses


def _counterexamples(
    results_by_rule: Dict[int, Dict],
    witnesses: Dict,
) -> List[Dict]:
    ce: List[Dict] = []
    r30 = results_by_rule[30]
    ce.append(
        {
            "id": "CE1",
            "separates": "algebraic closure vs spatial realization",
            "claim": "Rule 30 has a non-empty declared algebraic vocabulary (fixed point within the width cap) and zero spatially realized species within caps.",
            "evidence": {
                "rule": 30,
                "algebraic_active_count": int(
                    r30["algebraic"]["elementary_active_count"]
                ),
                "algebraic_final_count": int(r30["algebraic"]["final_count"]),
                "algebraic_final_species": r30["algebraic"]["final_species"],
                "spatial_species_count": int(r30["discovery"]["species_count"]),
                "classification": r30["classification"]["category"],
            },
        }
    )
    r110 = results_by_rule[110]
    ce.append(
        {
            "id": "CE2",
            "separates": "dynamical realization vs organizational self-maintenance",
            "claim": "Rule 110 realizes two exact periodic localized species on the ether, yet every declared maintenance criterion fails within caps.",
            "evidence": {
                "rule": 110,
                "species_count": int(r110["discovery"]["species_count"]),
                "species_parameters": [
                    [sp["id"], sp["q"], sp["d"], sp["minimal_window_width"]]
                    for sp in r110["discovery"]["species"]
                ],
                "template_verification_failures": int(
                    r110["discovery"]["template_verification_failures"]
                ),
                "dynamic_modality": r110["dynamic_closure"]["modality"],
                "maintenance_candidate_criteria": r110["maintenance"][
                    "candidate_criteria"
                ],
                "perturbation_recovery": [
                    r110["maintenance"]["perturbation_recovery"]["recovered"],
                    r110["maintenance"]["perturbation_recovery"]["trials"],
                ],
                "classification": r110["classification"]["category"],
            },
        }
    )
    r184 = results_by_rule[184]
    ce.append(
        {
            "id": "CE3",
            "separates": "persistence without perturbation recovery",
            "claim": "Rule 184 has a strongly closed realized particle/hole vocabulary (9/9 pair outcomes resolved as 5 annihilation and 4 known) but zero single-cell perturbation recoveries and zero resource recruitments.",
            "evidence": {
                "rule": 184,
                "dynamic_modality": r184["dynamic_closure"]["modality"],
                "dynamic_outcome_totals": r184["dynamic_closure"]["outcome_totals"],
                "persistence_verified": bool(
                    r184["maintenance"]["persistence"]["verified"]
                ),
                "perturbation_recovery": [
                    r184["maintenance"]["perturbation_recovery"]["recovered"],
                    r184["maintenance"]["perturbation_recovery"]["trials"],
                ],
                "deletion_repair": [
                    r184["maintenance"]["deletion_repair"]["recovered"],
                    r184["maintenance"]["deletion_repair"]["trials"],
                ],
                "resource_recruitment": [
                    r184["maintenance"]["resource_recruitment"]["recruited"],
                    r184["maintenance"]["resource_recruitment"]["trials"],
                ],
                "classification": r184["classification"]["category"],
            },
        }
    )
    ce.append(
        {
            "id": "CE4",
            "separates": "background gauge: algebraic-only vs dynamically realized",
            "claim": "Rule 110 on the uniform 0 background is algebraic_only (0 species), while on the p=14 ether it is unresolved_non_closure with 2 verified species.",
            "evidence": witnesses["rule110_background_zero"],
        }
    )
    ce.append(
        {
            "id": "CE5",
            "separates": "background-family gauge: pure-shift vs general temporal cycle",
            "claim": "Rule 54 on the pure-shift primary background is dynamically closed (degenerate, 4 species, one velocity class); on the general temporal cycle 0001 it has 5 species and weak_closure_unresolved (2 annihilation, 2 resolved_known, 4 unresolved).",
            "evidence": witnesses["rule54_background_family_general_cycle"],
        }
    )
    ce.append(
        {
            "id": "CE6",
            "separates": "reflection equivalence gauge",
            "claim": "Declaring reflection on symmetric Rule 54 merges 5 discovered species of the 0001 cycle into 3 reflection classes (two mirror pairs merged).",
            "evidence": witnesses["rule54_reflection_equivalence_general_cycle"],
        }
    )
    ce.append(
        {
            "id": "CE7",
            "separates": "cap-relative verdict",
            "claim": "Lowering the Rule-110 scan cap q_max from 8 to 4 removes the q=7 stationary species, empties the approaching domain, and flips the category from unresolved_non_closure to dynamically_closed_no_maintenance.",
            "evidence": witnesses["rule110_q_max_4"],
        }
    )
    ce.append(
        {
            "id": "CE8",
            "separates": "algebraic width-cap truncation",
            "claim": "Every non-vacuous panel rule has a non-empty width-capped algebraic fixed point with width-cap escape products; the fixed point is relative to the declared word width cap and is not a global closure certificate.",
            "evidence": {
                "rules": {
                    str(rule): {
                        "final_count": int(
                            results_by_rule[rule]["algebraic"]["final_count"]
                        ),
                        "width_cap_escape_products_total": int(
                            results_by_rule[rule]["algebraic"][
                                "width_cap_escape_products_total"
                            ]
                        ),
                        "fixed_point_at_width_cap": bool(
                            results_by_rule[rule]["algebraic"][
                                "fixed_point_at_width_cap"
                            ]
                        ),
                    }
                    for rule in core.PANEL
                }
            },
        }
    )
    ce.append(
        {
            "id": "CE9",
            "separates": "affine status does not determine organization verdict",
            "claim": "Affine panel rules split across algebraic_only (90,60,102), vacuous (0,255), and dynamically_closed_no_maintenance (170,204); nonlinear rules split across algebraic_only (30,45,22), dynamically_closed_no_maintenance (54,184), and unresolved_non_closure (110).",
            "evidence": {
                "affine_rules": [0, 60, 90, 102, 170, 204, 255],
                "nonlinear_rules": [110, 54, 184, 30, 45, 22],
                "categories_by_rule": {
                    str(rule): results_by_rule[rule]["classification"]["category"]
                    for rule in core.PANEL
                },
            },
        }
    )
    return ce


def _prior_comparison(results_by_rule: Dict[int, Dict], witnesses: Dict) -> Dict:
    provenance = {}
    prior12, meta12 = _load_json(INPUT_FILES["round12_panel_closure"])
    prior12_model, meta12_model = _load_json(INPUT_FILES["round12_closure_model"])
    prior13, meta13 = _load_json(INPUT_FILES["round13_closure_chemistry"])
    prior11_catalog, meta11_catalog = _load_json(INPUT_FILES["round11_rule110_catalog"])
    prior11_collisions, meta11_collisions = _load_json(INPUT_FILES["round11_collisions"])
    provenance = {
        "round12_panel_closure": meta12,
        "round12_closure_model": meta12_model,
        "round13_closure_chemistry": meta13,
        "round11_rule110_catalog": meta11_catalog,
        "round11_collisions": meta11_collisions,
    }
    r12_by_rule = {int(r["rule"]): r for r in prior12["panel_results"]}
    r13_by_rule = {int(r["rule"]): r for r in prior13["panel"]}
    rows = []
    for rule in core.PANEL:
        ours = results_by_rule[rule]
        row = {
            "rule": rule,
            "our_classification": ours["classification"]["category"],
            "our_primary_background_word": ours["primary_background"]["canonical_word"],
            "our_species_count": int(ours["discovery"]["species_count"]),
            "our_dynamic_modality": ours["dynamic_closure"]["modality"],
        }
        r12 = r12_by_rule.get(rule)
        if r12 is not None:
            row["round12"] = {
                "background_word": r12["primary_background"]["canonical_words"][0],
                "background_pure_shift": bool(r12["primary_background"]["pure_shift"]),
                "species_count_initial": int(r12["discovery"]["species_count"]),
                "species_count_final": int(r12["closure"]["final_species_count"]),
                "closure_primary": r12["closure"]["primary"],
                "outcome_counts": r12["closure"]["collision_class_summary"],
                "interaction_domain_empty": bool(
                    r12["closure"].get("interaction_domain_empty", False)
                ),
                "wolfram_class_reported": r12.get("wolfram_class_reported"),
            }
            row["our_class_maps_to_round12_family"] = bool(
                (
                    ours["classification"]["category"]
                    in ("vacuous", "algebraic_only")
                    and r12["closure"]["primary"] == "vacuous"
                )
                or (
                    ours["classification"]["category"]
                    == "dynamically_closed_no_maintenance"
                    and r12["closure"]["primary"] in ("strong_closure", "weak_closure")
                )
                or (
                    ours["classification"]["category"] == "unresolved_non_closure"
                    and r12["closure"]["primary"] == "weak_closure"
                )
            )
        r13 = r13_by_rule.get(rule)
        if r13 is not None:
            row["round13_closure_chemistry"] = {
                "closure_status": r13["classification"]["closure_status"],
                "background_word": r13.get("background", {}).get("word"),
                "species_total": r13.get("species_total"),
                "elementary_species_count": r13["classification"][
                    "grammar_vs_molecule_count"
                ].get("elementary_species_count"),
                "generating_grammar_size": r13["classification"][
                    "grammar_vs_molecule_count"
                ].get("generating_grammar_size"),
            }
        rows.append(row)
    def _params(recs: Sequence[Dict]) -> List[List[int]]:
        return sorted(
            [[int(q), int(d), int(w)] for q, d, w in recs]
        )

    prior_params = {
        110: _params(
            [
                (sp["q"], sp["d"], sp["minimal_window_width"])
                for sp in r12_by_rule[110]["discovery"]["species"]
            ]
        ),
        184: _params(
            [
                (sp["q"], sp["d"], sp["minimal_window_width"])
                for sp in r12_by_rule[184]["discovery"]["species"]
            ]
        ),
        54: _params(
            [
                (sp["q"], sp["d"], sp["minimal_window_width"])
                for sp in r12_by_rule[54]["discovery"]["species"]
            ]
        ),
    }
    our_params = {
        110: _params(
            [
                (sp["q"], sp["d"], sp["minimal_window_width"])
                for sp in results_by_rule[110]["discovery"]["species"]
            ]
        ),
        184: _params(
            [
                (sp["q"], sp["d"], sp["minimal_window_width"])
                for sp in results_by_rule[184]["discovery"]["species"]
            ]
        ),
        54: _params(
            [
                (row[1], row[2], row[3])
                for row in witnesses["rule54_background_family_general_cycle"][
                    "variant"
                ]["species_parameters"]
            ]
        ),
    }
    species_parameter_matches = {
        str(rule): {
            "prior_round12_parameters": prior_params[rule],
            "our_parameters": our_params[rule],
            "exact_multiset_match": prior_params[rule] == our_params[rule],
            "note": (
                "Rule 54 comparison uses our general temporal-cycle 0001 witness; "
                "our panel primary for Rule 54 is the declared pure-shift background"
                if rule == 54
                else "our panel primary background"
            ),
        }
        for rule in (110, 184, 54)
    }
    return {
        "input_provenance": provenance,
        "rows": rows,
        "species_parameter_matches_vs_round12": species_parameter_matches,
        "round12_closure_model_mapping_rows": len(
            prior12_model.get("round11_reconciliation", {}).get("mapping_table", [])
        ),
        "round11_rule110_catalog": {
            "catalogue_entries": len(prior11_catalog.get("catalogue", [])),
            "selected_species_id": prior11_catalog.get("selected_species_id"),
            "ether": {
                "word": prior11_catalog.get("ether", {}).get("background", {}).get("word"),
                "p": prior11_catalog.get("ether", {}).get("background", {}).get("p"),
                "s": prior11_catalog.get("ether", {}).get("background", {}).get("s"),
                "L": prior11_catalog.get("ether", {}).get("background", {}).get(
                    "temporal_period"
                ),
            },
        },
        "round11_collisions_summary": {
            "rule110_keys": sorted(prior11_collisions.get("rule110", {}).keys()),
            "rule54_keys": sorted(prior11_collisions.get("rule54", {}).keys()),
            "rule184_keys": sorted(prior11_collisions.get("rule184", {}).keys()),
        },
    }


def _counts(
    results: List[Dict],
    witnesses: Dict,
    counterexamples: List[Dict],
    prior: Dict,
) -> Dict:
    category_counts: Dict[str, int] = {}
    for res in results:
        key = res["classification"]["category"]
        category_counts[key] = category_counts.get(key, 0) + 1
    species_counts = {
        str(res["rule"]): int(res["discovery"]["species_count"]) for res in results
    }
    total_seeds_tested = sum(res["discovery"]["seeds_tested"] for res in results)
    total_seeds_accepted = sum(res["discovery"]["seeds_accepted"] for res in results)
    total_template_checks = sum(
        res["discovery"]["template_verification_checks"] for res in results
    )
    total_template_failures = sum(
        res["discovery"]["template_verification_failures"] for res in results
    )
    return {
        "rules_total": len(results),
        "category_counts": {k: category_counts[k] for k in sorted(category_counts)},
        "vacuous_rules": [
            res["rule"]
            for res in results
            if res["classification"]["category"] == "vacuous"
        ],
        "algebraic_only_rules": [
            res["rule"]
            for res in results
            if res["classification"]["category"] == "algebraic_only"
        ],
        "dynamically_closed_no_maintenance_rules": [
            res["rule"]
            for res in results
            if res["classification"]["category"]
            == "dynamically_closed_no_maintenance"
        ],
        "organizationally_self_maintaining_candidate_rules": [
            res["rule"]
            for res in results
            if res["classification"]["category"]
            == "organizationally_self_maintaining_candidate"
        ],
        "unresolved_non_closure_rules": [
            res["rule"]
            for res in results
            if res["classification"]["category"] == "unresolved_non_closure"
        ],
        "species_counts_by_rule": species_counts,
        "total_spatial_species": sum(species_counts.values()),
        "total_seeds_tested": total_seeds_tested,
        "total_seeds_accepted": total_seeds_accepted,
        "total_template_verification_checks": total_template_checks,
        "total_template_verification_failures": total_template_failures,
        "total_background_orbits": sum(
            int(res["background_census"]["orbits_total"]) for res in results
        ),
        "total_background_states_enumerated": sum(
            int(res["background_census"]["states_enumerated"]) for res in results
        ),
        "total_dynamic_pairs_probed": sum(
            int(res["dynamic_closure"]["total_pairs_probed"]) for res in results
        ),
        "total_dynamic_unresolved": sum(
            int(res["dynamic_closure"]["unresolved_total"]) for res in results
        ),
        "total_dynamic_foreign": sum(
            int(res["dynamic_closure"]["foreign_total"]) for res in results
        ),
        "total_maintenance_trials": {
            "perturbation": sum(
                int(res["maintenance"]["perturbation_recovery"]["trials"])
                for res in results
            ),
            "deletion": sum(
                int(res["maintenance"]["deletion_repair"]["trials"])
                for res in results
            ),
            "resource_recruitment": sum(
                int(res["maintenance"]["resource_recruitment"]["trials"])
                for res in results
            ),
            "reproduction_max_copies_sum": sum(
                int(res["maintenance"]["reproduction"]["max_copies"])
                for res in results
            ),
        },
        "cap_witness_verdict_changes": {
            name: bool(w.get("verdict_changed", False))
            for name, w in sorted(witnesses.items())
            if "verdict_changed" in w
        },
        "counterexample_count": len(counterexamples),
        "prior_comparison_rows": len(prior["rows"]),
    }


def collect() -> Dict:
    results: List[Dict] = []
    for rule in core.PANEL:
        results.append(_analyze_rule(rule))
    results_by_rule = {int(r["rule"]): r for r in results}

    fast_checks = _fast_step_checks()
    trivial = _trivial_vacuity_lemma(results_by_rule)
    affine = _affine_and_structural_lemma(results_by_rule)
    rule184 = _rule184_lemma(results_by_rule)
    witnesses = _cap_and_gauge_witnesses(results_by_rule)
    counterexamples = _counterexamples(results_by_rule, witnesses)
    prior = _prior_comparison(results_by_rule, witnesses)
    counts = _counts(results, witnesses, counterexamples, prior)

    total_alignment_zero = sum(
        int(r["discovery"]["species_with_zero_alignments"]) for r in results
    )
    total_patch_failures = sum(
        int(r["discovery"]["patch_consistency_failures"]) for r in results
    )
    checks_summary = {
        "fast_ring_step_vs_naive": fast_checks,
        "species_zero_valid_alignments_total": total_alignment_zero,
        "species_patch_consistency_failures_total": total_patch_failures,
        "template_verification": {
            "checks": sum(
                int(r["discovery"]["template_verification_checks"])
                for r in results
            ),
            "failures": sum(
                int(r["discovery"]["template_verification_failures"])
                for r in results
            ),
        },
        "trivial_vacuity": {
            "checks": trivial["total_checks"],
            "failures": trivial["total_failures"],
        },
        "affine_superposition": {
            "checks": affine["superposition_checks"],
            "failures": affine["superposition_failures"],
        },
        "exact_identities": affine["exact_identities"],
    }

    results_doc = {
        "lane": LANE,
        "round": ROUND,
        "owner": OWNER,
        "evidence_type": (
            "exact finite Boolean/integer enumeration and SHA-256 over "
            "deterministic ASCII serializations; no floating point"
        ),
        "panel": list(core.PANEL),
        "panel_roles": {str(k): v for k, v in sorted(core.PANEL_ROLES.items())},
        "caps": copy.deepcopy(core.CAPS),
        "definitions": {
            "categories": {
                "vacuous": "algebraic elementary vocabulary empty AND zero spatially realized species within caps",
                "algebraic_only": "non-empty algebraic vocabulary but zero spatially realized species within caps",
                "dynamically_closed_no_maintenance": "spatial species exist, dynamic pair closure has no unresolved/foreign/capped-open outcome, and declared maintenance criteria fail",
                "organizationally_self_maintaining_candidate": "spatial species exist, no foreign/unresolved/capped-open dynamic outcome, and persistence + perturbation recovery + deletion repair + resource recruitment + duplication all pass",
                "unresolved_non_closure": "spatial species exist and dynamic closure has unresolved/foreign/capped-open outcomes or algebraic closure did not stabilize within the round cap",
            },
            "algebraic_closure_operator": "P_{n+1} = P_n U {a+b : a,b in P_n, len(a)+len(b) <= word_len_max}; elementary words are rule-active defect words of length <= elementary_len_max",
            "dynamic_closure_operator": "ordered approaching species pairs (v_a > v_b), one declared separation/horizon/alignment per pair; outcome classes annihilation, resolved_known, emergent_resolved, non_colliding, foreign, unresolved",
            "maintenance_criteria": "persistence template replay + single-cell perturbation recovery + defect deletion repair + exogenous single-cell resource recruitment + bounded duplication count; heritable variation is explicitly not tested here",
        },
        "background_policy": {
            "family": "pure-shift backgrounds over p <= p_max",
            "enumeration": "all words with minimal spatial period p; exact F_R(w) = shift_s(w); canonical spatial rotation; deduplicated",
            "scan_order": "ascending (p, canonical_word)",
            "selection_score_maximized": "(velocity_class_count, species_count, -p, lexicographically smaller canonical word)",
            "backgrounds_scan_max": int(core.CAPS["background"]["backgrounds_scan_max"]),
        },
        "panel_results": results,
        "lemmas": {
            "trivial_vacuity_rule0_rule255": trivial,
            "affine_and_structural": affine,
            "rule184": rule184,
            "rule110_prior_relation": {
                "rule": 110,
                "our_species_count": int(results_by_rule[110]["discovery"]["species_count"]),
                "our_species_parameters": [
                    [sp["id"], sp["q"], sp["d"], sp["minimal_window_width"]]
                    for sp in results_by_rule[110]["discovery"]["species"]
                ],
                "our_dynamic_modality": results_by_rule[110]["dynamic_closure"]["modality"],
                "our_outcome_totals": results_by_rule[110]["dynamic_closure"]["outcome_totals"],
                "prior_round12_comparison": next(
                    (row.get("round12") for row in prior["rows"] if row["rule"] == 110),
                    None,
                ),
                "prior_round11_catalog": prior["round11_rule110_catalog"],
            },
            "rule54_prior_relation": {
                "rule": 54,
                "our_pure_shift_primary": results_by_rule[54]["primary_background"],
                "our_pure_shift_species_count": int(
                    results_by_rule[54]["discovery"]["species_count"]
                ),
                "our_pure_shift_classification": results_by_rule[54]["classification"][
                    "category"
                ],
                "general_cycle_witness": witnesses[
                    "rule54_background_family_general_cycle"
                ],
                "prior_round12_comparison": next(
                    (row.get("round12") for row in prior["rows"] if row["rule"] == 54),
                    None,
                ),
            },
        },
        "cap_and_gauge_witnesses": witnesses,
        "counterexamples": counterexamples,
        "prior_comparison": prior,
        "checks_summary": checks_summary,
        "counts": counts,
        "limitations": [
            "All classifications are bounded by the declared finite caps; no asymptotic, completeness or unbounded-hierarchy claim is made.",
            "The algebraic closure is a declared syntactic concatenation grammar over local rule-active defect words; it is not a physical or chemical reaction prediction.",
            "Dynamic pair closure probes one declared alignment per approaching species pair, not all alignment placements; prior lanes used wider alignment domains, so exact outcome counts are ours only.",
            "Maintenance tests use one deterministic primary species per organization and declared single-cell perturbation/resource caps; heritable variation is outside this Stage-A lane.",
            "No biological-agency, actual-life, physical-constant or completed-theory claim is made.",
        ],
    }
    return results_doc


def _write_outputs(results_doc: Dict) -> Dict:
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results_path = data_dir / "results.json"
    text = json.dumps(results_doc, sort_keys=True, indent=2, ensure_ascii=True) + "\n"
    results_path.write_text(text, encoding="utf-8")
    results_bytes = results_path.read_bytes()
    results_sha = core.sha256_file(results_path)
    source_sha = {}
    for rel in SOURCE_FILES:
        path = ROOT / rel
        if not path.exists():
            raise FileNotFoundError(f"missing owned source file {rel}")
        source_sha[rel] = core.sha256_file(path)
    manifest = {
        "command": "python3 -m experiments.round14_panel_org.run_all",
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "parameters": {
            "panel": list(core.PANEL),
            "caps": copy.deepcopy(core.CAPS),
            "background_policy": results_doc["background_policy"],
            "input_provenance": {
                k: {"path": v["path"], "sha256": v["sha256"]}
                for k, v in results_doc["prior_comparison"][
                    "input_provenance"
                ].items()
            },
        },
        "results_file": "data/results.json",
        "results_sha256": results_sha,
        "results_bytes": len(results_bytes),
        "source_sha256": source_sha,
        "test_command": "python3 -m pytest -q tests/test_round14_panel_org.py",
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2, ensure_ascii=True) + "\n",
        encoding="utf-8",
    )
    return manifest


def main() -> None:
    results_doc = collect()
    _write_outputs(results_doc)
    counts = results_doc["counts"]
    print(
        f"{LANE}: rules={counts['rules_total']} categories={counts['category_counts']} "
        f"species={counts['total_spatial_species']} prior_rows={counts['prior_comparison_rows']}"
    )


if __name__ == "__main__":
    main()
