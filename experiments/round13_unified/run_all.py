"""Generate ``data/results.json`` and ``manifest.json`` for lane round13_unified."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Dict, List

from . import classify
from . import core
from . import reconcile
from . import sources

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

LANE = "round13_unified"
OWNER = "round13-unified"
COMMAND = "python3 -m experiments.round13_unified.run_all"

SOURCE_FILES = [
    "experiments/round13_unified/__init__.py",
    "experiments/round13_unified/core.py",
    "experiments/round13_unified/sources.py",
    "experiments/round13_unified/reconcile.py",
    "experiments/round13_unified/classify.py",
    "experiments/round13_unified/run_all.py",
    "experiments/round13_unified/notes.md",
    "experiments/round13_unified/claims.tsv",
    "tests/test_round13_unified.py",
]

PANEL = [110, 54, 184, 30, 45, 22, 90, 0, 255, 8, 170, 204]
REQUIRED_PANEL = [110, 54, 184, 30, 45, 22, 90, 0, 255]


def _flatten_checks(prefix: str, checks: Dict, out: Dict[str, bool]) -> None:
    for key, value in checks.items():
        if isinstance(value, dict):
            _flatten_checks(f"{prefix}.{key}", value, out)
        else:
            out[f"{prefix}.{key}"] = bool(value)


def build_negative_controls(records: Dict[str, Dict], criteria: Dict, coarse: Dict) -> Dict:
    rc = {}
    r0 = records["0"]
    r255 = records["255"]
    r8 = records["8"]
    checks = {}
    checks["trivial_fixed_0_vacuous_and_empty_closure"] = (
        r0["closure_classification"]["C1_reference_free_closure"]["unified_class"]
        == "vacuous"
        and r0["closure_classification"]["C4_domain_aware_closure"]["closure_size"] == 0
        and r0["closure_classification"]["C3_intrinsic_identifiability"]["center_only"]
        is True
    )
    checks["trivial_fixed_1_vacuous_and_empty_closure"] = (
        r255["closure_classification"]["C1_reference_free_closure"]["unified_class"]
        == "vacuous"
        and r255["closure_classification"]["C4_domain_aware_closure"]["closure_size"]
        == 0
        and r255["closure_classification"]["C3_intrinsic_identifiability"]["center_only"]
        is True
    )
    checks["rule8_out_of_bench_and_intrinsic_tracked"] = (
        r8["closure_classification"]["C1_reference_free_closure"]["unified_class"]
        == "vacuous"
        and r8["closure_classification"]["C4_domain_aware_closure"]["evaluated"] is False
        and r8["closure_classification"]["C3_intrinsic_identifiability"]["evaluated"]
        is False
    )
    checks["controls_170_204_ballistic_not_chemistry"] = all(
        records[str(r)]["closure_classification"]["C1_reference_free_closure"][
            "unified_class"
        ]
        == "ballistic_no_products_within_caps"
        and records[str(r)]["hierarchy_growth_summary"]["composite"] == 0
        and records[str(r)]["hierarchy_growth_summary"]["species_total"] == 16
        for r in (170, 204)
    )
    checks["additive_control_90_not_conflated"] = (
        records["90"]["coarse_exact_rule_profile"]["linear_gf2"] is True
        and records["90"]["closure_classification"]["C3_intrinsic_identifiability"][
            "additive_control_r90"
        ]["superposition_mismatches"]
        == 0
        and records["90"]["closure_classification"]["C1_reference_free_closure"][
            "unified_class"
        ]
        == "vacuous"
        and records["90"]["closure_classification"]["C4_domain_aware_closure"][
            "closure_size"
        ]
        == 49
    )
    divergence_pairs = {
        (d["pair"], d["rule"]) for d in criteria["divergences"]
    }
    checks["chaotic_rules_domain_closure_divergence_recorded"] = all(
        ("C1_vs_C4", r) in divergence_pairs for r in (30, 45, 22)
    )
    checks["additive_control_divergence_recorded"] = ("C1_vs_C4", 90) in divergence_pairs
    checks["domain_closure_fixed_point_does_not_imply_species_closure"] = all(
        records[str(r)]["closure_classification"]["C4_domain_aware_closure"][
            "fixed_point_reached"
        ]
        is True
        and records[str(r)]["closure_classification"]["C1_reference_free_closure"][
            "finite_closure_certified"
        ]
        is False
        for r in (110, 54, 184, 30, 45, 22, 90)
    )
    checks["elementary_composite_not_trajectory_identifiable_witness"] = (
        records["184"]["hierarchy_growth_summary"]["composite"] == 0
        and records["184"]["closure_classification"]["C3_intrinsic_identifiability"][
            "w5_decomposition_ambiguity"
        ]["both_exact"]
        is True
    )
    checks["rule54_weak_fixed_point_not_strong"] = (
        records["54"]["closure_classification"]["C1_reference_free_closure"][
            "lane_closure_status"
        ]
        == "weak_fixed_point"
        and records["54"]["closure_classification"]["C1_reference_free_closure"][
            "finite_closure_certified"
        ]
        is False
        and records["54"]["closure_classification"]["C1_reference_free_closure"][
            "flags"
        ]["breakdown_present_final_round"]
        is True
    )
    checks["background_selection_not_lane_independent"] = (
        records["184"]["vacuum_domain_structure"]["closure_chemistry_primary_background"][
            "word"
        ]
        != records["184"]["vacuum_domain_structure"]["bench_observation_primary"]["word"]
        and records["30"]["vacuum_domain_structure"][
            "closure_chemistry_primary_background"
        ]["word"]
        != records["30"]["vacuum_domain_structure"]["bench_observation_primary"]["word"]
    )
    checks["affine_does_not_determine_chemistry"] = (
        "vacuous" in coarse["exact_algebraic_predicates"]["counterexamples"][
            "affine_does_not_determine_class"
        ]["classes"]
        and "ballistic_no_products_within_caps"
        in coarse["exact_algebraic_predicates"]["counterexamples"][
            "affine_does_not_determine_class"
        ]["classes"]
    )
    checks["no_unclassified_panel_rule"] = all(
        records[str(r)]["closure_classification"]["C1_reference_free_closure"][
            "class_crosswalk_agrees"
        ]
        for r in PANEL
    )
    return {
        "controls": {
            "rule0": "fixed zero vacuum: vacuous species, empty track closure, centre-only",
            "rule255": "fixed one vacuum: vacuous species, empty track closure, centre-only",
            "rule8": "vacuous fixed-zero control absent from bench and intrinsic panels",
            "rule170": "all-primitive shift control: 16 ballistic species, 0 composites",
            "rule204": "all-primitive identity control: 16 static ballistic species, centre-only",
            "rule90": "additive GF(2)-linear control: 0 superposition mismatches, vacuous species, nonzero track closure",
            "rules30_45_22": "chaotic negative controls: vacuous species while track closure is nonzero",
            "rule184": "composition-ambiguity witness refutes trajectory-identified elementary/composite labelling",
            "rule54": "weak fixed point with unresolved outcomes is not a strong closure certificate",
        },
        "checks": checks,
        "all_checks_passed": all(checks.values()),
    }


def build_bounds_and_limits(data: Dict) -> List[str]:
    cc = data["closure_chemistry"]
    bench = data["bench"]
    return [
        (
            "All species/closure metrics are parsed from committed Stage-A results "
            "computed under each lane's declared finite caps; this lane does not "
            "re-run Stage-A searches and does not enlarge those caps."
        ),
        (
            "Independent recomputations in this lane are exact finite checks: Rule-110 "
            "ring-1120 piecewise certificate over t=0..420 (421 time slices, 1120 cells) "
            "and transitive closure of 9 finite bench track graphs; they validate "
            "reconciliation of committed certificates, not unbounded claims."
        ),
        (
            "A domain-aware track-closure fixed point certifies closure of a finite "
            "declared track-morphism graph only (closure_theory T1.2 finite-universe "
            "bound); it does not imply reference-free species closure, grammar "
            "completeness or absence of objects outside the declared family. Exact "
            "divergences are recorded for rules 110, 54, 184, 30, 45, 22 and 90."
        ),
        (
            "Bounded scans never establish unbounded closure, hierarchy growth or "
            "asymptotic structure; global closure requires a fixed point of the "
            "untruncated operator or an analytic argument (closure_theory T1.2/T2.3)."
        ),
        (
            "Primary backgrounds are declared inputs, not intrinsic observables: "
            "lanes disagree on 184, 30, 22 and 90 because closure_chemistry selects "
            "maximal p<=8 pure-shift classes while bench selects by LCG observation "
            "agreement; intrinsic_id w1 independently shows background choice changes "
            "defect verdicts."
        ),
        (
            "The phase-label sign swap (phase_minus 8 vs phase_plus 6 for the "
            "ring-1120 interior) and left-interface clock difference (q=2 vs q=4) are "
            "declared convention/cut differences; reduced interface velocities agree "
            "exactly as rationals (-1/2, 2/3)."
        ),
        (
            "No Wolfram-class label or other literature scalar is assigned; coarse "
            "comparison uses exact committed Round-11 particle-existence verdicts and "
            "exact algebraic predicates computed from each truth table, each with "
            "explicit counterexamples."
        ),
        (
            "Every finite classification here is bounded to the declared panel (12 "
            "rules) and declared caps; no quantum/SR/physics, agency/biology, "
            "completed-theory or asymptotic novelty claim is made."
        ),
        (
            "Inputs are the committed Stage-A results with recorded SHA-256; if any "
            "Stage-A file changes, rerunning this lane is required to refresh "
            "reconciliation and hashes."
        ),
    ]


def main() -> None:
    loaded = sources.load_sources(ROOT)
    data = loaded["data"]
    provenance = loaded["provenance"]

    own_witness = core.ring1120_independent_witness()

    # Cross-lane reconciliation sections.
    ether = reconcile.reconcile_rule110_ether(data, own_witness)
    background_cmp = reconcile.background_selection_comparison(data)
    orbit_cmp = reconcile.orbit_census_comparison(data)
    phase_vel = reconcile.phase_velocity_reconciliation(data, own_witness)
    species_labels = reconcile.species_label_reconciliation(data)
    gauge = reconcile.gauge_group_reconciliation(data)

    records = classify.build_unified_records(data, own_witness)
    criteria = classify.criteria_comparison(data, records)
    coarse = classify.coarse_comparison(data, records)
    negative = build_negative_controls(records, criteria, coarse)
    bounds = build_bounds_and_limits(data)

    # Unified panel summary table (compact, hashed).
    unified_panel_table = []
    for rule in PANEL:
        rec = records[str(rule)]
        c1 = rec["closure_classification"]["C1_reference_free_closure"]
        c2 = rec["closure_classification"]["C2_round11_reference_biased_closure"]
        c3 = rec["closure_classification"]["C3_intrinsic_identifiability"]
        c4 = rec["closure_classification"]["C4_domain_aware_closure"]
        unified_panel_table.append(
            {
                "rule": rule,
                "declared_role": rec["declared_role"],
                "unified_reference_free_class": c1["unified_class"],
                "lane_closure_status": c1["lane_closure_status"],
                "species_total": c1["grammar_vs_molecule_count"]["species_total"],
                "elementary": c1["grammar_vs_molecule_count"]["elementary_species_count"],
                "composite": c1["grammar_vs_molecule_count"]["composite_species_count"],
                "generating_grammar_size": c1["grammar_vs_molecule_count"][
                    "generating_grammar_size"
                ],
                "round_new_species_counts": c1["round_new_species_counts"],
                "round_max_new_widths": c1["round_max_new_widths"],
                "self_constructing_witness_count": c1["self_constructing"][
                    "witness_count"
                ],
                "c2_evaluated": c2["evaluated"],
                "c2_verdict": c2["verdict"],
                "c3_evaluated": c3["evaluated"],
                "c3_verdict": c3["verdict"],
                "c4_evaluated": c4["evaluated"],
                "c4_verdict": c4["verdict"],
                "c4_base_to_closure": [c4.get("base_size"), c4.get("closure_size")]
                if c4["evaluated"]
                else None,
                "c4_growth_rounds": c4.get("growth_rounds")
                if c4["evaluated"]
                else None,
            }
        )

    # Collect every boolean check in the lane.
    flat_checks: Dict[str, bool] = {}
    for rule in PANEL:
        rec = records[str(rule)]
        _flatten_checks(
            f"closure_recompute.{rule}",
            rec["recomputation"]["closure_chemistry_checks"],
            flat_checks,
        )
        _flatten_checks(
            f"c3.{rule}",
            rec["closure_classification"]["C3_intrinsic_identifiability"].get(
                "checks", {}
            ),
            flat_checks,
        )
        if rec["closure_classification"]["C4_domain_aware_closure"]["evaluated"]:
            _flatten_checks(
                f"c4.{rule}",
                rec["closure_classification"]["C4_domain_aware_closure"]["checks"],
                flat_checks,
            )
        flat_checks[
            f"closure_recompute_primary.{rule}_all_passed"
        ] = rec["recomputation"]["closure_chemistry_all_checks_passed"]
    _flatten_checks("ring1120_independent", own_witness["checks"], flat_checks)
    _flatten_checks("reconcile.ether110", ether["checks"], flat_checks)
    _flatten_checks("reconcile.backgrounds", background_cmp["checks"], flat_checks)
    _flatten_checks("reconcile.orbits", orbit_cmp["checks"], flat_checks)
    _flatten_checks("reconcile.phase_velocity", phase_vel["checks"], flat_checks)
    _flatten_checks("reconcile.species_labels", species_labels["checks"], flat_checks)
    _flatten_checks("reconcile.gauge", gauge["checks"], flat_checks)
    _flatten_checks("criteria", criteria["checks"], flat_checks)
    _flatten_checks("coarse", coarse["checks"], flat_checks)
    _flatten_checks("negative_controls", negative["checks"], flat_checks)
    flat_checks["panel_contains_required_9_rules"] = all(
        r in PANEL for r in REQUIRED_PANEL
    )
    flat_checks["panel_size_12"] = len(PANEL) == 12
    flat_checks["all_sources_present"] = all(
        p["present"] for p in provenance.values()
    )
    failed_keys = [k for k, v in flat_checks.items() if not v]
    checks_summary = {
        "total": len(flat_checks),
        "failed": len(failed_keys),
        "failed_keys": failed_keys,
    }

    c1_classes = Counter(
        records[str(r)]["closure_classification"]["C1_reference_free_closure"][
            "unified_class"
        ]
        for r in PANEL
    )
    summary = {
        "panel_rules": len(PANEL),
        "panel": PANEL,
        "unified_reference_free_class_counts": dict(sorted(c1_classes.items())),
        "c2_evaluated_rules": [
            r
            for r in PANEL
            if records[str(r)]["closure_classification"][
                "C2_round11_reference_biased_closure"
            ]["evaluated"]
        ],
        "c3_evaluated_rules": [
            r
            for r in PANEL
            if records[str(r)]["closure_classification"][
                "C3_intrinsic_identifiability"
            ]["evaluated"]
        ],
        "c4_evaluated_rules": [
            r
            for r in PANEL
            if records[str(r)]["closure_classification"][
                "C4_domain_aware_closure"
            ]["evaluated"]
        ],
        "criteria_agreement_entries": criteria["agreement_count"],
        "criteria_divergence_entries": criteria["divergence_count"],
        "background_comparison_counts": background_cmp["counts"],
        "background_disagreement_rules": background_cmp["disagreements"],
        "domain_aware_closure_recomputed_exact_rules": [
            r
            for r in PANEL
            if records[str(r)]["closure_classification"][
                "C4_domain_aware_closure"
            ]["evaluated"]
            and records[str(r)]["closure_classification"][
                "C4_domain_aware_closure"
            ]["recomputation_exact"]
        ],
        "closure_chemistry_recomputed_exact_rules": [
            r
            for r in PANEL
            if records[str(r)]["recomputation"][
                "closure_chemistry_all_checks_passed"
            ]
        ],
        "ring1120_independent_all_checks_passed": own_witness[
            "all_checks_passed"
        ],
        "round11_particle_existence_comparison": {
            "agreements": coarse["round11_object_discovery_particle_existence"][
                "agreements"
            ],
            "disagreements": coarse["round11_object_discovery_particle_existence"][
                "disagreements"
            ],
            "not_evaluated": coarse["round11_object_discovery_particle_existence"][
                "not_evaluated"
            ],
        },
        "checks": checks_summary,
        "hashes": {
            "unified_panel_table_sha256": core.sha256_canonical_json(
                unified_panel_table
            ),
            "unified_classification_sha256": core.sha256_canonical_json(records),
            "criteria_summary_table_sha256": criteria["summary_table_sha256"],
            "criteria_comparison_sha256": core.sha256_canonical_json(criteria),
            "reconciliation_sha256": core.sha256_canonical_json(
                {
                    "rule110_ether": ether,
                    "background_selection": background_cmp,
                    "orbit_census": orbit_cmp,
                    "phase_velocity": phase_vel,
                    "species_labels": species_labels,
                    "gauge": gauge,
                    "ring1120_independent": own_witness,
                }
            ),
            "coarse_comparison_sha256": core.sha256_canonical_json(coarse),
            "negative_controls_sha256": core.sha256_canonical_json(negative),
        },
    }

    results = {
        "lane": LANE,
        "round": 13,
        "owner": OWNER,
        "evidence_type": (
            "exact integer/Boolean/rational (Fraction) arithmetic, exact graph "
            "transitive closure, independent exact Rule-110 ring-1120 recomputation, "
            "SHA-256 over canonical serializations; no floating point; Stage-A "
            "committed JSON parsed as data only"
        ),
        "status_labels": [
            "proved",
            "independently reproduced",
            "numerically supported",
            "conjectural",
            "refuted",
        ],
        "conventions": {
            "eca_rule": core.RULE_CONVENTION,
            "ring": core.RING_CONVENTION,
            "shift": core.SHIFT_CONVENTION,
            "phase_minus": core.PHASE_MINUS_CONVENTION,
            "phase_plus": core.PHASE_PLUS_CONVENTION,
            "intrinsic_placement": core.INTRINSIC_PLACEMENT_CONVENTION,
            "velocity": "reduced exact rational d/q; clocks q are declared per lane",
            "gauge": (
                "spatial translation, temporal-origin shift and background-phase "
                "rotation; reflection only for reflection-symmetric rules"
            ),
            "unified_class_definition": (
                "normalized from closure_chemistry closure_status + observed finite-round "
                "flags + recomputed species/round counts; exact crosswalk recorded per rule"
            ),
        },
        "caps": {
            "panel": PANEL,
            "required_panel": REQUIRED_PANEL,
            "own_computation": {
                "ring1120_rule": 110,
                "ring1120_ring_size": core.RULE110_RING_N,
                "ring1120_interval": list(core.RULE110_INTERVAL),
                "ring1120_horizon": core.RULE110_HORIZON,
                "ring1120_sample_times": list(core.RULE110_SAMPLE_TIMES),
                "ring1120_phase_minus_interior": core.RULE110_PHI_MINUS,
                "ring1120_phase_plus_interior": core.RULE110_PHI_PLUS,
                "transitive_closure_max_iterations": 64,
                "arithmetic": "exact int/bool/Fraction; no float; no RNG",
            },
            "inherited_stage_a_caps_note": (
                "Stage-A caps are declared inside each parsed JSON record and are not "
                "changed or re-run here; key caps referenced in reconciliation are "
                "recorded under reconciliation.background_selection.comparisons.closures"
            ),
            "stage_a_key_caps": {
                "closure_chemistry_panel_background_p_max": data["closure_chemistry"][
                    "caps"
                ]["panel_caps"]["background_p_max_panel"],
                "closure_chemistry_panel_max_rounds": data["closure_chemistry"]["caps"][
                    "panel_caps"
                ]["max_rounds"],
                "closure_chemistry_primary_max_rounds": data["closure_chemistry"]["caps"][
                    "primary_caps"
                ]["max_rounds"],
                "bench_census_p_max": data["bench"]["caps"]["census"]["p_max"],
                "bench_family_p_max": data["bench"]["caps"]["family"]["p_family_max"],
                "refdom_discovery_p_max": data["refdom_discovery"]["caps"]["p_max"],
                "refdom_discovery_vocab_cap": data["refdom_discovery"]["caps"][
                    "vocab_cap"
                ],
                "intrinsic_main_p_max": data["intrinsic_id"]["e1_gauge_library"][
                    "orbit_library"
                ]["110"]["p_max"],
                "intrinsic_controls_p_max": data["intrinsic_id"]["e1_gauge_library"][
                    "orbit_library"
                ]["204"]["p_max"],
            },
        },
        "provenance": provenance,
        "panel": [
            {
                "rule": rule,
                "declared_role": records[str(rule)]["declared_role"],
                "membership": records[str(rule)]["panel_membership"],
            }
            for rule in PANEL
        ],
        "unified_panel_table": unified_panel_table,
        "unified_classification": records,
        "criteria_comparison": criteria,
        "reconciliation": {
            "rule110_primary_ether": ether,
            "background_selection": background_cmp,
            "orbit_census": orbit_cmp,
            "phase_velocity_witness": phase_vel,
            "species_labels": species_labels,
            "gauge_groups": gauge,
            "ring1120_independent_certificate": own_witness,
        },
        "coarse_comparison": coarse,
        "negative_controls": negative,
        "bounds_and_limits": bounds,
        "checks_summary": checks_summary,
        "summary": summary,
    }

    results_path = BASE / "data" / "results.json"
    results_path.parent.mkdir(parents=True, exist_ok=True)
    results_path.write_text(
        json.dumps(results, indent=1, sort_keys=True) + "\n", encoding="utf-8"
    )

    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "command": COMMAND,
        "results_file": "data/results.json",
        "results_sha256": sources.sha256_file(results_path),
        "source_sha256": {
            rel: sources.sha256_file(ROOT / rel)
            for rel in SOURCE_FILES
            if (ROOT / rel).exists()
        },
        "parameters": {
            "panel": PANEL,
            "required_panel": REQUIRED_PANEL,
            "own_caps": results["caps"]["own_computation"],
            "stage_a_inputs": {
                name: {
                    "path": prov["path"],
                    "sha256": prov["sha256"],
                    "bytes": prov["bytes"],
                }
                for name, prov in provenance.items()
            },
            "stage_a_key_caps": results["caps"]["stage_a_key_caps"],
            "checks_summary": checks_summary,
            "summary_hashes": summary["hashes"],
        },
    }
    (BASE / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
