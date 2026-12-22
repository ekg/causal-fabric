"""Deterministic driver for Round-14 lane B4 (``cybernetic``).

Run from the repository root:

    python3 -m experiments.round14_cybernetic.run_all

Writes ``experiments/round14_cybernetic/data/results.json`` and
``experiments/round14_cybernetic/manifest.json``.  All arithmetic is exact and
all outputs are deterministic ASCII JSON (no RNG, wall clock or floating point).
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, List

from . import core, criteria, obstructions, panel

LANE = "round14_cybernetic"
OWNER = "round14-cybernetic"
ROUND = 14
LANE_DIR = Path(__file__).resolve().parent
REPO_ROOT = LANE_DIR.parents[1]
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"

COMMAND = "python3 -m experiments.round14_cybernetic.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round14_cybernetic.py"

PROVENANCE_FILES = [
    "experiments/round14_org_formalism/data/results.json",
    "experiments/round14_org_discovery/data/results.json",
    "experiments/round14_panel_org/data/results.json",
    "experiments/round14_bench/data/results.json",
    "experiments/round14_competitive_org/data/results.json",
    "experiments/round13_cybernetics/data/results.json",
    "sources/round14_claims.tsv",
    "sources/round14_findings.md",
    "sources/round14_sources.md",
]

OWNED_SOURCE_FILES = [
    "experiments/round14_cybernetic/__init__.py",
    "experiments/round14_cybernetic/core.py",
    "experiments/round14_cybernetic/criteria.py",
    "experiments/round14_cybernetic/obstructions.py",
    "experiments/round14_cybernetic/panel.py",
    "experiments/round14_cybernetic/run_all.py",
    "experiments/round14_cybernetic/notes.md",
    "experiments/round14_cybernetic/claims.tsv",
    "tests/test_round14_cybernetic.py",
]


def _rel(path: Path) -> str:
    return str(path.relative_to(REPO_ROOT)).replace(os.sep, "/")


def load_provenance() -> Dict[str, Any]:
    entries = []
    loaded: Dict[str, Any] = {}
    for rel in PROVENANCE_FILES:
        path = REPO_ROOT / rel
        if not path.exists():
            entries.append({"path": rel, "exists": False, "bytes": None, "sha256": None})
            continue
        data = path.read_bytes()
        entries.append(
            {
                "path": rel,
                "exists": True,
                "bytes": len(data),
                "sha256": core.sha256_file(str(path)),
            }
        )
        if rel.endswith(".json"):
            loaded[rel] = json.loads(data.decode("utf-8"))
        else:
            loaded[rel] = data.decode("utf-8")
    return {"entries": entries, "loaded": loaded}


def _safe_get(obj: Any, *keys: Any, default: Any = None) -> Any:
    cur = obj
    for key in keys:
        if isinstance(cur, dict) and key in cur:
            cur = cur[key]
        else:
            return default
    return cur


def stage_a_summary(loaded: Dict[str, Any]) -> Dict[str, Any]:
    panel_org = loaded.get("experiments/round14_panel_org/data/results.json", {})
    org_formalism = loaded.get("experiments/round14_org_formalism/data/results.json", {})
    org_discovery = loaded.get("experiments/round14_org_discovery/data/results.json", {})
    bench = loaded.get("experiments/round14_bench/data/results.json", {})
    competitive = loaded.get("experiments/round14_competitive_org/data/results.json", {})

    prior_categories = {}
    prior_algebraic = {}
    for rec in _safe_get(panel_org, "panel_results", default=[]) or []:
        rule = str(rec.get("rule"))
        classification = rec.get("classification", {})
        if isinstance(classification, dict):
            prior_categories[rule] = classification.get("category")
        alg = rec.get("algebraic", {})
        prior_algebraic[rule] = {
            "status": alg.get("status"),
            "final_count": alg.get("final_count"),
            "width_cap_escape_products_total": alg.get("width_cap_escape_products_total"),
            "fixed_point_at_width_cap": alg.get("fixed_point_at_width_cap"),
        }

    return {
        "org_formalism": {
            "summary": _safe_get(org_formalism, "summary", default={}),
            "truth_table": {
                "models_total": _safe_get(org_formalism, "truth_table", "models_total"),
                "base_predicates": _safe_get(org_formalism, "truth_table", "base_predicates"),
                "implication_count": _safe_get(org_formalism, "truth_table", "implication_count"),
                "non_implication_count": _safe_get(
                    org_formalism, "truth_table", "non_implication_count"
                ),
                "headline_invalid": _safe_get(
                    org_formalism, "summary", "headline_invalid_implications"
                ),
                "headline_covered": _safe_get(
                    org_formalism, "summary", "headline_invalid_covered_by_concrete_case"
                ),
            },
        },
        "org_discovery": {
            "summary": _safe_get(org_discovery, "summary", default={}),
            "lane_config": _safe_get(org_discovery, "lane_config", default=[]),
        },
        "panel_org": {
            "category_counts": _safe_get(panel_org, "counts", "category_counts", default={}),
            "categories_by_rule": prior_categories,
            "algebraic_by_rule": prior_algebraic,
            "rules_total": _safe_get(panel_org, "counts", "rules_total"),
        },
        "bench": {
            "panel": _safe_get(bench, "panel", default={}),
            "checks_summary": _safe_get(bench, "checks_summary", default={}),
            "counts": _safe_get(bench, "counts", default={}),
        },
        "competitive_org": {
            "summary": _safe_get(competitive, "summary", default={}),
            "predicate_separation": _safe_get(
                competitive, "predicate_separation", "logical_checks", default={}
            ),
        },
        "round13_cybernetics": {
            "summary": _safe_get(
                loaded.get("experiments/round13_cybernetics/data/results.json", {}),
                "summary",
                default={},
            ),
            "negative_controls": _safe_get(
                loaded.get("experiments/round13_cybernetics/data/results.json", {}),
                "negative_controls",
                default={},
            ),
        },
        "sources_round14": {
            "claims_tsv_lines": len(
                str(loaded.get("sources/round14_claims.tsv", "")).strip().split("\n")
            ),
            "findings_md_bytes": len(
                str(loaded.get("sources/round14_findings.md", "")).encode("utf-8")
            ),
            "sources_md_bytes": len(
                str(loaded.get("sources/round14_sources.md", "")).encode("utf-8")
            ),
        },
    }


def panel_stage_a_comparison(
    panel_run: Dict[str, Any], provenance_loaded: Dict[str, Any]
) -> Dict[str, Any]:
    panel_org = provenance_loaded.get("experiments/round14_panel_org/data/results.json", {})
    prior_by_rule = {}
    for rec in _safe_get(panel_org, "panel_results", default=[]) or []:
        classification = rec.get("classification", {})
        alg = rec.get("algebraic", {})
        prior_by_rule[rec.get("rule")] = {
            "category": classification.get("category")
            if isinstance(classification, dict)
            else None,
            "algebraic_final_count": alg.get("final_count"),
            "algebraic_width_escapes": alg.get("width_cap_escape_products_total"),
            "algebraic_status": alg.get("status"),
        }
    rows = []
    agreement = 0
    comparable = 0
    differences = []
    for rec in panel_run["records"]:
        rule = rec["rule"]
        prior = prior_by_rule.get(rule, {})
        prior_present = prior.get("category") is not None
        same_category = (prior.get("category") == rec["classification"]) if prior_present else None
        if prior_present:
            comparable += 1
            if same_category:
                agreement += 1
            else:
                differences.append(
                    {
                        "rule": rule,
                        "our_classification": rec["classification"],
                        "stage_a_classification": prior.get("category"),
                        "reason": (
                            "different declared model/caps: our uniform single-defect "
                            "class (exact defect count 1) on ring "
                            f"{rec['n']} with horizon {panel.PANEL_CAPS['horizon']} does not "
                            "admit the multi-defect/multi-wall organization classes used "
                            "in Stage-A panel-org; this is a declared class/cap difference, "
                            "not a contradiction"
                        ),
                    }
                )
        same_alg_counts = None
        if prior_present:
            same_alg_counts = (
                prior.get("algebraic_final_count") == rec["algebraic_closure"]["final_count"]
                and prior.get("algebraic_width_escapes")
                == rec["algebraic_closure"]["escape_counts"]["width_cap_pairs"]
            )
        rows.append(
            {
                "rule": rule,
                "our_classification": rec["classification"],
                "stage_a_classification": prior.get("category"),
                "stage_a_present": prior_present,
                "category_agreement": same_category,
                "our_algebraic_final_count": rec["algebraic_closure"]["final_count"],
                "our_algebraic_width_escapes": rec["algebraic_closure"]["escape_counts"][
                    "width_cap_pairs"
                ],
                "stage_a_algebraic_final_count": prior.get("algebraic_final_count"),
                "stage_a_algebraic_width_escapes": prior.get("algebraic_width_escapes"),
                "algebraic_counts_agree": same_alg_counts,
            }
        )
    return {
        "rows": rows,
        "rules_compared": comparable,
        "our_rules_total": len(rows),
        "category_agreement_count": agreement,
        "category_differences": differences,
        "algebraic_counts_agreement_count": sum(
            1 for row in rows if row["algebraic_counts_agree"] is True
        ),
    }


def build_results() -> Dict[str, Any]:
    provenance = load_provenance()
    loaded = provenance["loaded"]
    stage_a = stage_a_summary(loaded)

    truth = core.truth_table()
    truth_implication_pairs = {(i["lhs"], i["rhs"]) for i in truth["implications"]}

    bundle = criteria.concrete_models()
    vectors = bundle["vectors"]
    panel_run = bundle["panel_run"]

    coverage = criteria.headline_coverage(vectors)
    gauges = criteria.gauge_witnesses()
    sufficient = criteria.sufficient_conditions()
    obstructions_list = [
        obstructions.obstruction_alg_not_real(),
        obstructions.obstruction_real_not_alg(),
        obstructions.obstruction_org_unit_not_maintain(),
        obstructions.obstruction_finite_cap_growth(),
        obstructions.obstruction_perturbation_universality(),
        obstructions.obstruction_conservation_monotonicity(),
        obstructions.obstruction_compactness_identifiability(),
    ]
    panel_comparison = panel_stage_a_comparison(panel_run, loaded)

    # Axiom check on all concrete operational vectors.
    axiom_failures = []
    for model_id, vector in vectors.items():
        for axiom_name, axiom_fn in core.AXIOMS:
            if not axiom_fn(vector):
                axiom_failures.append({"model": model_id, "axiom": axiom_name})

    # Concrete model summaries (avoid repeating large panel records).
    panel_ids = {f"panel_rule_{rec['rule']}" for rec in panel_run["records"]}
    concrete_model_summaries = []
    for model_id, evaluation in sorted(bundle["models"].items()):
        if model_id in panel_ids:
            continue
        summary = {
            "id": model_id,
            "description": evaluation.get("description"),
            "mode": evaluation.get("mode", "ca_exact"),
            "predicates": evaluation["predicates"],
            "derived": evaluation["derived"],
        }
        details = evaluation.get("details", {})
        if details:
            summary["details"] = details
        concrete_model_summaries.append(summary)

    # Single-atom headline ledger consistency with the pure truth table.
    single_atom_truth_checks = []
    for item in criteria.HEADLINE_LEDGER:
        if len(item["lhs"]) == 1 and len(item["rhs"]) == 1:
            lhs, rhs = item["lhs"][0], item["rhs"][0]
            if lhs in truth["base_predicates"] + [
                d["name"] for d in truth["derived_predicates"]
            ] and rhs in truth["base_predicates"] + [
                d["name"] for d in truth["derived_predicates"]
            ]:
                truth_valid = (lhs, rhs) in truth_implication_pairs
                single_atom_truth_checks.append(
                    {
                        "lhs": lhs,
                        "rhs": rhs,
                        "ledger_expected_valid": bool(item["expected"]),
                        "truth_table_valid": truth_valid,
                        "consistent": truth_valid == bool(item["expected"]),
                    }
                )

    checks: List[Dict[str, Any]] = []

    def add_check(name: str, passed: bool, detail: Any = None) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    add_check(
        "truth_table_constrained_models_positive",
        truth["models_after_axioms"] > 0,
        truth["models_after_axioms"],
    )
    add_check(
        "truth_table_headline_single_atom_consistent",
        all(c["consistent"] for c in single_atom_truth_checks),
        sum(1 for c in single_atom_truth_checks if not c["consistent"]),
    )
    for query in (
        ("ALG", "REAL", False),
        ("REAL", "ALG", False),
        ("FIN", "ALG", False),
        ("FIN", "FIX", True),
        ("ORG_UNIT", "ALG", True),
        ("MAINTAIN", "ALG", True),
        ("ORG_CLOSURE", "MAINTAIN", True),
        ("RECRUIT_MAINTAINED", "RECRUIT", True),
        ("REPRODUCE_MAINTAINED", "REPRODUCE", True),
    ):
        lhs, rhs, expected = query
        add_check(
            f"truth_table_{lhs}_implies_{rhs}",
            ((lhs, rhs) in truth_implication_pairs) == expected,
            {"expected": expected},
        )
    add_check("concrete_axioms_hold", len(axiom_failures) == 0, axiom_failures)
    add_check(
        "headline_invalid_all_covered_by_concrete_model",
        coverage["invalid_uncovered"] == 0,
        coverage["invalid_uncovered"],
    )
    add_check(
        "headline_valid_no_concrete_violation",
        coverage["valid_entries_with_concrete_violations"] == 0,
        coverage["valid_entries_with_concrete_violations"],
    )
    for obs in obstructions_list:
        add_check(
            f"{obs['id']}_all_checks_passed",
            bool(obs["verification"]["all_checks_passed"]),
            obs["id"],
        )
    add_check(
        "gauges_all_flip",
        all(
            g.get("flip_observed", g.get("phase_relation_verified")) is True
            for g in gauges.values()
        ),
        {k: g.get("flip_observed", g.get("phase_relation_verified")) for k, g in gauges.items()},
    )
    add_check(
        "sufficient_conditions_all_passed",
        bool(sufficient["verification"]["all_checks_passed"]),
        sufficient["id"],
    )
    add_check(
        "panel_all_backgrounds_pure_shift",
        all(rec["background"]["pure_shift"] for rec in panel_run["records"]),
        len(panel_run["records"]),
    )
    add_check(
        "panel_rule_count",
        len(panel_run["records"])
        == len(panel.PANEL_REQUIRED) + len(panel.PANEL_CONTROLS),
        len(panel_run["records"]),
    )
    add_check(
        "panel_distinct_classifications_nonempty",
        set(panel_run["category_counts"].keys())
        >= {"vacuous", "algebraic_only", "dynamically_closed_no_maintenance"},
        panel_run["category_counts"],
    )
    add_check(
        "panel_algebraic_counts_match_stage_a_active_rules",
        panel_comparison["algebraic_counts_agreement_count"] >= 11,
        panel_comparison["algebraic_counts_agreement_count"],
    )
    add_check(
        "panel_category_agreement_recorded",
        panel_comparison["category_agreement_count"] >= 11,
        {
            "agreement": panel_comparison["category_agreement_count"],
            "compared": panel_comparison["rules_compared"],
        },
    )
    add_check(
        "provenance_all_files_hashed",
        all(e["exists"] and e["sha256"] for e in provenance["entries"]),
        len(provenance["entries"]),
    )
    add_check(
        "concrete_models_minimum_count",
        len(bundle["models"]) >= 20,
        len(bundle["models"]),
    )

    failures = [c for c in checks if not c["passed"]]

    results: Dict[str, Any] = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "evidence_type": (
            "exact integer/Boolean/finite-set/multiset enumeration and SHA-256 over "
            "deterministic ASCII JSON; bounded caps declared for every search; no "
            "floating point, RNG or wall-clock dependence"
        ),
        "status_labels": ["proved", "independently reproduced", "numerically supported", "conjectural", "refuted"],
        "evidence_classes": [
            "proved",
            "exact_finite_certificate",
            "exact_finite_certificate_for_r_le_6_and_declared_caps",
            "general proof plus exhaustive finite verification",
            "general proof plus exact finite enumeration",
            "general proof plus exact finite certificate",
            "general induction proof plus exact finite verification",
            "bounded finite check",
            "conjectural",
        ],
        "conventions": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "ring": "cell i is bit i, cell 0 leftmost, neighbours (i-1) mod N and (i+1) mod N",
            "line": "cells 0..n-1, zero padding outside",
            "shift": "shift_s(w)[i] = w[(i - s) mod p] (pattern moves right for s > 0)",
            "background": "minimal period p word w with F_R(w)=shift_s(w); L=p/gcd(p,s); B_t[i]=w[(i-s*t) mod p]",
            "defect": "D_t = X_t XOR B_t relative to the declared background phase",
            "exactness": "exact integer/Boolean/finite-set/multiset arithmetic and SHA-256; caps declared; bounded scans never prove unbounded claims",
            "labels": "organizational terms are operational under declared finite definitions and caps; no biological-agency/life/physics overclaim",
        },
        "caps": {
            "panel": panel.PANEL_CAPS,
            "exhaustive_maps_max_states": 4,
            "probe_ring_width": 4,
            "probe_weights": [1, 2],
            "rule184_ring_width_conservation_max": 12,
            "rule184_single_particle_rings": [1, 2, 3, 4, 5, 6, 7, 8],
            "plus_one_scan_rules": 256,
            "plus_one_scan_line_width": 9,
            "unary_growth_rounds": 6,
            "reproduction_trace_family_size": 448,
            "simulation_transfer_ring_width": 8,
            "simulation_transfer_rules": len(
                [110, 54, 184, 30, 45, 22, 90, 0, 255, 8, 170, 204, 102, 60, 232]
            ),
            "cycle_cap_default": 100000,
        },
        "closure_semantics": {
            "outcome_classes": list(core.OUTCOME_CLASSES),
            "base_predicates": list(core.BASE_PREDICATES),
            "derived_predicates": [
                {"name": name, "formula": formula}
                for name, formula, _fn in core.DERIVED_PREDICATES
            ],
            "axioms": [name for name, _fn in core.AXIOMS],
            "definitions": {
                "NONEMPTY": "initial algebraic species vocabulary nonempty",
                "FIX": "closure orbit reaches a round adding no new species within max_rounds (capped fixed point)",
                "ESC": "at least one foreign or cap_escape outcome occurred in the orbit, including at a capped fixed round",
                "UNRESOLVED": "at least one declared unresolved outcome occurred",
                "FIN": "FIX and not ESC and not UNRESOLVED (certified finite closure inside caps)",
                "ALG": "required structures are self-generated by declared internal reactions inside the final vocabulary and required reactions are product-closed",
                "REAL": "declared required reaction has a verified exact one-step realization (exact masks, nonempty products, product species in vocabulary, required structure covered)",
                "PERSIST": "all exact observations through declared horizon stay in the declared organization class",
                "PERTURB_RECOVER": "nonempty declared perturbation set; each base-XOR-cells witness re-enters the class within T and stays through horizon",
                "REPAIR": "nonempty declared damage set; each reaches and retains the repair target class within T",
                "RECRUIT": "nonempty requirements; each satisfied by exact CA trajectory entry or exact multiset uptake consuming a declared exogenous resource and net-producing the component",
                "REPRODUCE": "single viable parent, >= min_viable_copies viable descendants with lineage, allowed mark variation introduced and inherited by a later viable descendant",
            },
            "empty_set_convention": "empty perturbation/damage/recruitment requirement sets yield false, never vacuous truth",
        },
        "provenance": provenance["entries"],
        "stage_a_summary": stage_a,
        "truth_table": truth,
        "concrete_models": concrete_model_summaries,
        "concrete_model_vectors": vectors,
        "concrete_axiom_failures": axiom_failures,
        "headline_coverage": coverage,
        "headline_truth_table_consistency": single_atom_truth_checks,
        "obstructions": obstructions_list,
        "gauges": gauges,
        "sufficient_conditions": sufficient,
        "panel": panel_run,
        "panel_stage_a_comparison": panel_comparison,
        "checks": {
            "total": len(checks),
            "failures": len(failures),
            "failed_names": [c["name"] for c in failures],
            "all_passed": len(failures) == 0,
            "items": checks,
        },
        "summary": {
            "truth_table_models_after_axioms": truth["models_after_axioms"],
            "truth_table_atoms": len(truth["atoms"]),
            "truth_table_implications": truth["implication_count"],
            "truth_table_non_implications": truth["non_implication_count"],
            "headline_entries": coverage["ledger_entries"],
            "headline_invalid_covered": coverage["invalid_covered_by_concrete_model"],
            "headline_invalid_uncovered": coverage["invalid_uncovered"],
            "concrete_models": len(bundle["models"]),
            "obstruction_count": len(obstructions_list),
            "obstruction_all_checks_passed": sum(
                1 for o in obstructions_list if o["verification"]["all_checks_passed"]
            ),
            "gauge_witnesses": len(gauges),
            "gauge_flips_true": sum(
                1
                for g in gauges.values()
                if g.get("flip_observed", g.get("phase_relation_verified")) is True
            ),
            "panel_rules": len(panel_run["records"]),
            "panel_category_counts": panel_run["category_counts"],
            "panel_stage_a_category_agreement": panel_comparison["category_agreement_count"],
            "panel_stage_a_algebraic_counts_agreement": panel_comparison[
                "algebraic_counts_agreement_count"
            ],
            "checks_total": len(checks),
            "checks_failed": len(failures),
            "exhaustive_map_A_P_checks": obstructions_list[4]["verification"][
                "total_map_A_P_checks"
            ],
            "exhaustive_map_mismatches": obstructions_list[4]["verification"]["mismatches"],
            "reproduction_trace_family_traces": sufficient["verification"][
                "trace_family_with_allowed_variation"
            ]["traces_total"],
            "reproduction_trace_family_reproduce_true": sufficient["verification"][
                "trace_family_with_allowed_variation"
            ]["reproduce_true"],
        },
        "limitations": [
            "All predicate truth on concrete models is exact for the declared finite models and caps; bounded checks do not prove unbounded/asymptotic claims.",
            "The panel test uses our own uniform declared single-defect class (exact defect count 1) on small rings (12/14/16) and a short horizon; classification differences from Stage-A panel-org reflect declared class/cap choices, not contradictions.",
            "The algebraic closure vocabulary is a declared syntactic concatenation grammar over in-house rule-active elementary defect words; it is not a claim of spatial realizability or of generic complexity.",
            "ALG admits declared self-loop/nucleation reactions and is a weak algebraic self-generation notion; no RAF/autocatalytic-strength claim is made.",
            "The reproduction positive witness is an abstract finite copy trace with declared marks/viability; plain ECA panel trajectories have no declared heritable mark channel and are all REPRODUCE=false.",
            "The perturbation-universality theorem is proved in general and exhaustively checked for |S| <= 4; CA instances are finite ring-8 exact function graphs.",
            "No biological-agency, actual-life, physical-constant or completed-theory claim is made; organizational terms are operational under declared finite definitions.",
        ],
        "next_step": (
            "Hand the obstruction certificates (O1-O7), gauge flip witnesses and the "
            "12-predicate truth table to Stage-C adversarial lanes; test whether a "
            "declared multi-defect class on a larger ring (e.g. Rule-54 interface "
            "organizations) changes the panel classification while keeping the "
            "obstruction theorems intact."
        ),
    }
    return results


def write_results_and_manifest() -> Dict[str, Any]:
    results = build_results()
    results_text = json.dumps(results, indent=1, sort_keys=True, ensure_ascii=True) + "\n"
    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_PATH.write_text(results_text, encoding="utf-8")
    results_bytes = RESULTS_PATH.read_bytes()
    results_sha = core.sha256_text(results_text)

    source_sha: Dict[str, str] = {}
    missing: List[str] = []
    for rel in OWNED_SOURCE_FILES:
        path = REPO_ROOT / rel
        if path.exists():
            source_sha[rel] = core.sha256_file(str(path))
        else:
            missing.append(rel)

    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "results_file": "data/results.json",
        "results_sha256": results_sha,
        "results_bytes": len(results_bytes),
        "source_sha256": source_sha,
        "missing_source_files": missing,
        "parameters": {
            "panel": panel.PANEL_CAPS,
            "panel_required_rules": list(panel.PANEL_REQUIRED),
            "panel_control_rules": list(panel.PANEL_CONTROLS),
            "base_predicates": list(core.BASE_PREDICATES),
            "axioms": [name for name, _fn in core.AXIOMS],
            "concrete_models": results["summary"]["concrete_models"],
            "truth_table_models_after_axioms": results["summary"][
                "truth_table_models_after_axioms"
            ],
            "deterministic_seed": "none (no RNG used)",
        },
    }
    MANIFEST_PATH.write_text(
        json.dumps(manifest, indent=2, sort_keys=True, ensure_ascii=True) + "\n",
        encoding="utf-8",
    )
    return {
        "results_sha256": results_sha,
        "results_bytes": len(results_bytes),
        "missing_source_files": missing,
        "checks_failed": results["checks"]["failed_names"],
    }


if __name__ == "__main__":
    info = write_results_and_manifest()
    print(json.dumps(info, indent=2, sort_keys=True))
