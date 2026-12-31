"""Run the Autonomous Organization Dialectic Stage-1 studies and write data.

Aggregates ``build_study()`` from the three Stage-1 modules into one raw
artifact with schema ``autonomous_dialectic_stage1_v1`` and writes a concise
results artifact with schema ``autonomous_dialectic_stage1_results_v1`` plus the
SHA-256 of the raw file.

All three module studies are called directly with no monkeypatching or
compatibility aliases; each family module exposes ``first_role_removed_total``
which ``cross_family.build_study()`` reads directly.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any, Dict

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]            # experiments/autonomous_organization
ROOT = HERE.parents[3]            # repository root
for _p in (str(HERE), str(BASE), str(ROOT)):
    if _p not in sys.path:
        sys.path.append(_p)

import generational_organization  # noqa: E402
import resource_condensation  # noqa: E402
import cross_family  # noqa: E402

RAW_SCHEMA = "autonomous_dialectic_stage1_v1"
RESULTS_SCHEMA = "autonomous_dialectic_stage1_results_v1"
GRAPHS = ("path", "cycle", "star", "grid2x3")
LEAN_THEOREMS = [
    "first_writer_necessity",
    "autonomous_accumulation_lower_bound",
    "combined_structure_growth_lower_bound",
]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _ec_compact(row: Dict[str, Any]) -> Dict[str, Any]:
    ec = row["equal_cost_control"]
    return {
        "retained_prefix": ec["retained"]["prefix"],
        "removed_prefix": ec["removed"]["prefix"],
        "noop_prefix": ec["noop_initial_control"]["prefix"],
        "prefix_cost": ec["retained"]["prefix_cost"],
        "retained_post_goal_min": ec["retained_post_goal_min"],
        "removed_post_goal_min": ec["removed_post_goal_min"],
        "retained_total_min": ec["retained_total_min"],
        "removed_total_min": ec["removed_total_min"],
        "matched_equal_prefix_budget": ec["matched_equal_prefix_budget"],
        "retained_goal_success_at_matched_budget": ec["goal_success_at_matched_budget"]["retained"],
        "removed_goal_success_at_matched_budget": ec["goal_success_at_matched_budget"]["removed"],
        "noop_total_min": ec["noop_total_min"],
        "noop_equals_removed_total": ec["noop_equals_removed_total"],
    }


def _gen_summary(study: Dict[str, Any]) -> Dict[str, Any]:
    by_graph: Dict[str, Any] = {}
    for graph in GRAPHS:
        row = study["by_graph"][graph]
        opt = row["intact"]["optimal"]
        ce = row["causal_enablement"]
        by_graph[graph] = {
            "intact_reachable": opt["reachable"],
            "intact_min_events": opt["min_events"],
            "intact_witness": opt["witness"],
            "prevented_reachable": row["prevented"]["optimal"]["reachable"],
            "removed_post_equals_initial": row["removed"]["post_equals_initial"],
            "removed_total_min": row["removed"]["total_min"],
            "first_scaffold_intact": ce["first_scaffold_intact"]["min_events"],
            "first_role_intact": ce["first_role_intact"]["min_events"],
            "first_role_prevented_reachable": ce["first_role_prevented"]["reachable"],
            "first_role_removed_total": ce["first_role_removed_total"],
            "all_single_site_recoverable": row["all_single_site_recoverable"],
            "max_repair_cost": row["max_repair_cost"],
            "matched_budget_goal_reached": row["removed"]["at_matched_budget"]["goal_reached"],
            "equal_cost_control": _ec_compact(row),
        }
    rule_variants = {
        label: {"goal_reachable": v["goal_reachable"], "min_events": v["min_events"]}
        for label, v in study["rule_variants_path6"].items()
    }
    rep = study["representation_variant"]
    scale = study["scale"]
    return {
        "goal": study["goal"],
        "by_graph": by_graph,
        "star_role_scaffold_adjacency_witness": study["star_role_scaffold_adjacency_witness"],
        "intact_no_catalyze_grid": study["intact_no_catalyze_grid"],
        "rule_variants": rule_variants,
        "representation_invariant": rep["representation_invariant"],
        "representation_canonical_min_events": rep["canonical_min_events"],
        "representation_symbolic_min_events": rep["symbolic_min_events"],
        "representation_witnesses_equal": rep["witnesses_equal"],
        "scale": {
            "principle": scale["principle"],
            "min_events_formula": scale["min_events_formula"],
            "capacity_formula": scale["capacity_formula"],
            "checks_total": scale["checks_total"],
            "all_schedules_optimal": scale["all_schedules_optimal"],
            "exact_n6_L4_min_events": scale["exact_n6_L4_check"]["min_events"],
            "exact_n6_L4_matches": scale["exact_n6_L4_check"]["matches"],
            "exact_n6_L6_min_events": scale["exact_n6_L6_check"]["min_events"],
            "exact_n6_L6_matches": scale["exact_n6_L6_check"]["matches"],
        },
        "counterexample_names": [c["name"] for c in study["counterexamples"]],
    }


def _con_summary(study: Dict[str, Any]) -> Dict[str, Any]:
    by_graph: Dict[str, Any] = {}
    for graph in GRAPHS:
        row = study["by_graph"][graph]
        opt = row["intact"]["optimal"]
        ce = row["causal_enablement"]
        by_graph[graph] = {
            "intact_reachable": opt["reachable"],
            "intact_min_events": opt["min_events"],
            "intact_witness": opt["witness"],
            "prevented_reachable": row["prevented"]["optimal"]["reachable"],
            "removed_post_equals_initial": row["removed"]["post_equals_initial"],
            "removed_total_min": row["removed"]["total_min"],
            "first_catalyst_intact": ce["first_catalyst_intact"]["min_events"],
            "first_role_intact": ce["first_role_intact"]["min_events"],
            "first_role_prevented_reachable": ce["first_role_prevented"]["reachable"],
            "first_role_removed_total": ce["first_role_removed_total"],
            "all_single_site_recoverable": row["all_single_site_recoverable"],
            "max_repair_cost": row["max_repair_cost"],
            "matched_budget_goal_reached": row["removed"]["at_matched_budget"]["goal_reached"],
            "equal_cost_control": _ec_compact(row),
        }
    rule_variants = {
        label: {"goal_reachable": v["goal_reachable"], "min_events": v["min_events"]}
        for label, v in study["rule_variants_path6"].items()
    }
    scale = study["scale"]
    return {
        "rule_summary": study["rule_summary"],
        "organize_allowed_old_states": study["organize_allowed_old_states"],
        "by_graph": by_graph,
        "rule_variants": rule_variants,
        "scale": {
            "checks_total": scale["checks_total"],
            "all_schedules_optimal": scale["all_schedules_optimal"],
            "exact_n6_all_match": scale["exact_n6_all_match"],
        },
        "counterexample_names": [c["name"] for c in study["counterexamples"]],
    }


def _cross_summary(study: Dict[str, Any]) -> Dict[str, Any]:
    fa = study["family_A_role_catalyzed_generations"]
    fb = study["family_B_resource_condensation"]
    fa_keys = (
        "path_intact_min_events",
        "path_removed_total_min",
        "path_prevented_reachable",
        "first_role_intact",
        "first_role_removed_total",
        "star_alternating_goal_reachable",
        "star_count_only_min",
        "scale_checks",
        "scale_all_optimal",
        "representation_invariant",
    )
    fb_keys = (
        "path_intact_min_events",
        "path_removed_total_min",
        "path_prevented_reachable",
        "first_catalyst_intact",
        "first_role_intact",
        "first_role_removed_total",
        "all_topologies_intact_cost6",
        "all_topologies_prevented_unreachable",
        "all_topologies_removed_total9",
        "scale_checks",
        "scale_all_optimal",
    )
    return {
        "study": study["study"],
        "family_A_invariants": {k: fa[k] for k in fa_keys},
        "family_B_invariants": {k: fb[k] for k in fb_keys},
        "equal_cost_control": study["equal_cost_control"],
        "shared_principles_count": len(study["shared_principles"]),
        "tensions_keys": sorted(study["tensions_resolved_scoped"].keys()),
    }


def build_summary(
    gen_study: Dict[str, Any],
    con_study: Dict[str, Any],
    cross_study: Dict[str, Any],
) -> Dict[str, Any]:
    return {
        "study": "autonomous_organization_dialectic_stage1",
        "generational_organization": _gen_summary(gen_study),
        "resource_condensation": _con_summary(con_study),
        "cross_family": _cross_summary(cross_study),
        "lean_theorems": list(LEAN_THEOREMS),
        "scope": cross_study["scope"],
    }


def build_raw() -> Dict[str, Any]:
    gen_study = generational_organization.build_study()
    con_study = resource_condensation.build_study()
    cross_study = cross_family.build_study()
    return {
        "schema": RAW_SCHEMA,
        "generational_organization": gen_study,
        "resource_condensation": con_study,
        "cross_family": cross_study,
    }


def main() -> None:
    data_dir = HERE / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    raw = build_raw()
    raw_path = data_dir / "raw.json"
    raw_bytes = (json.dumps(raw, indent=2, sort_keys=True) + "\n").encode()
    raw_path.write_bytes(raw_bytes)
    summary = build_summary(
        raw["generational_organization"],
        raw["resource_condensation"],
        raw["cross_family"],
    )
    results = {
        "schema": RESULTS_SCHEMA,
        "summary": summary,
        "data_files": {"raw.json": sha256_bytes(raw_bytes)},
    }
    (data_dir / "results.json").write_text(
        json.dumps(results, indent=2, sort_keys=True) + "\n"
    )
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
