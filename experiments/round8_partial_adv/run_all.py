"""Deterministic runner for Round 8 lane C4 (partial/feedback adversarial).

Run from the repository root:

    python3 -m experiments.round8_partial_adv.run_all
    python3 -m pytest -q tests/test_round8_partial_adv.py
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from experiments.round8_partial_adv import c1_audit
from experiments.round8_partial_adv.checks import run_all_checks

LANE_DIR = Path(__file__).resolve().parent
SOURCE_FILES = (
    "__init__.py",
    "core.py",
    "partial.py",
    "feedback.py",
    "clock.py",
    "checks.py",
    "c1_audit.py",
    "run_all.py",
)


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _jsonable(obj: Any) -> Any:
    """Recursively make results plain JSON (dict keys become strings)."""
    if isinstance(obj, dict):
        return {str(k): _jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_jsonable(v) for v in obj]
    if isinstance(obj, (set, frozenset)):
        return sorted(_jsonable(v) for v in obj)
    if isinstance(obj, (str, int, float, bool)) or obj is None:
        return obj
    return repr(obj)


def build_results() -> dict[str, Any]:
    checks = run_all_checks()
    c1 = c1_audit.run_c1_audit()
    summary = {
        "bus_trace_formula_zero_mismatch": (
            checks["bus_trace_formula"]["trace_formula_mismatches"] == 0
            and checks["bus_trace_formula"]["observed_commutation_mismatches"] == 0
        ),
        "observed_congruence_counterexample": (
            checks["observation_congruence_boundaries"]["witness"]["local_observed_equal"]
            and checks["observation_congruence_boundaries"]["witness"]["product_observed_differs"]
        ),
        "observed_congruence_restricted_partner_counterexample": (
            checks["observation_congruence_boundaries"][
                "global_horizon_restricted_partner_scan"
            ]["mismatches"]
            > 0
            and checks["observation_congruence_boundaries"][
                "global_horizon_restricted_partner_scan"
            ]["minimal_witness"]["component_observed_equal"]
            and checks["observation_congruence_boundaries"][
                "global_horizon_restricted_partner_scan"
            ]["minimal_witness"]["product_observed_differs"]
            and checks["observation_congruence_boundaries"][
                "global_horizon_restricted_partner_scan"
            ]["minimal_witness"][
                "observed_horizon_differs_for_raw_horizon_pair"
            ]
        ),
        "horizon_convention_separation": checks["observation_congruence_boundaries"]["horizon_convention"]["observed_horizon_differs"],
        "hidden_quotient_not_right_congruent": (
            checks["hidden_observation_quotient"]["observed_languages_by_state"]["1"]
            == checks["hidden_observation_quotient"]["observed_languages_by_state"]["2"]
            and not checks["hidden_observation_quotient"]["hidden_transition_well_defined_on_merged_class"]
        ),
        "hidden_quotient_min_replacement_two": (
            checks["hidden_observation_quotient"]["one_state_replacements_matching"] == 0
            and checks["hidden_observation_quotient"]["two_state_matches"]
        ),
        "partial_S3_cover_gap": (
            checks["partial_cover_scan"]["S3"]["min_closed_cover"]["blocks"] == 2
            and checks["partial_cover_scan"]["S3"]["min_partition_congruence"]["blocks"] == 3
            and checks["partial_cover_scan"]["S3"]["brute_force"]["min_states"] == 2
        ),
        "partial_exhaustive_counts": (
            checks["partial_cover_scan"]["n2_total_transition_scan"]["total_specs"] == 36
            and checks["partial_cover_scan"]["n2_free_transition_scan"]["total_specs"] == 81
            and checks["partial_cover_scan"]["n3_total_transition_scan"]["total_specs"] == 729
            and checks["partial_cover_scan"]["n3_free_transition_scan"]["total_specs"] == 1728
            and checks["partial_cover_scan"]["n2_total_transition_scan"]["gaps"] == 0
            and checks["partial_cover_scan"]["n2_free_transition_scan"]["gaps"] == 0
            and checks["partial_cover_scan"]["n3_total_transition_scan"]["gaps"] == 6
            and checks["partial_cover_scan"]["n3_free_transition_scan"]["gaps"] == 6
            and checks["partial_cover_scan"]["n3_total_gaps_all_S3"]
        ),
        "time_indexed_vs_static_separation": (
            checks["time_indexed_vs_static_observation"]["time_indexed_min_states"]
            < checks["time_indexed_vs_static_observation"]["static_identity_map"]["min_states"]
            and checks["time_indexed_vs_static_observation"][
                "static_maps_matching_time_validity_pattern"
            ]
            == 0
        ),
        "finite_horizon_cycle_reuse": (
            checks["finite_horizon_cycle_reuse"]["one_state_loop_matches_horizon2"]
            and checks["finite_horizon_cycle_reuse"]["naive_state_residual_count"]
            == 3
            and checks["finite_horizon_cycle_reuse"]["one_state_loop_cost"]["bits"]
            == 0
            and checks["finite_horizon_cycle_reuse"][
                "one_state_loop_fails_horizon3"
            ]
        ),
        "initial_set_union_vs_per_initial": (
            checks["initial_sets_union_vs_per_initial"]["M1_union_matches"]
            and checks["initial_sets_union_vs_per_initial"]["M1_per_initial_fails_both"]
            and checks["initial_sets_union_vs_per_initial"]["M2_per_initial_matches"]
            and checks["initial_sets_union_vs_per_initial"]["one_state_per_initial_hits"]
            == 0
        ),
        "exact_vs_distributional_separation": (
            checks["exact_vs_distributional"]["uniform_two_mode"]["per_step_marginals_equal"]
            and not checks["exact_vs_distributional"]["uniform_two_mode"]["trace_distributions_equal"]
            and checks["exact_vs_distributional"]["zero_weight_mode"][
                "M0_matches_zero_weight_distribution"
            ]
            and checks["exact_vs_distributional"]["zero_weight_mode"]["M0_cost"]["bits"]
            == 0
            and checks["exact_vs_distributional"]["zero_weight_mode"][
                "one_state_per_initial_hits"
            ]
            == 0
        ),
        "feedback_histogram_2_12_2": (
            checks["feedback_well_definedness"]["pair_feedback_table"]["count_histogram"]
            == {"0": 2, "1": 12, "2": 2}
        ),
        "feedback_pairwise_not_global": (
            checks["feedback_well_definedness"]["pairwise_vs_global"]["global_unsatisfiable"]
            and checks["feedback_well_definedness"]["pairwise_vs_global"]["pairwise_all_satisfiable"]
        ),
        "feedback_observation_well_definedness": (
            checks["feedback_well_definedness"]["observation_well_definedness"][
                "coarse_current_observation_unique"
            ]
            and checks["feedback_well_definedness"]["observation_well_definedness"][
                "future_time_indexed_observation_nonunique"
            ]
        ),
        "event_bus_vs_fixpoint_distinct": (
            not checks["feedback_well_definedness"]["event_bus_vs_fixpoint"]["bus_equals_least"]
            and not checks["feedback_well_definedness"]["event_bus_vs_fixpoint"][
                "bus_equals_greatest"
            ]
            and checks["feedback_well_definedness"]["event_bus_vs_fixpoint"][
                "bus_contains_both"
            ]
        ),
        "feedback_bus_deterministic": (
            checks["feedback_well_definedness"]["event_bus_determinism"]["mismatches"] == 0
        ),
        "clock_convention_split": (
            checks["clock_phase_checks"]["phase_clock_cost_table"]["bit_difference_T"]
            == [1, 2, 4, 8]
        ),
        "clock_min_source_T1_T2": (
            checks["clock_phase_checks"]["min_acyclic_source_T1"]["min_states"] == 2
            and checks["clock_phase_checks"]["min_acyclic_source_T2"]["min_states"] == 3
        ),
        "phase_partial_observation_collapse": (
            checks["clock_phase_checks"]["phase_partial_observation_witness"][
                "full_region_exact"
            ]
            and checks["clock_phase_checks"]["phase_partial_observation_witness"][
                "full_region_one_state_candidates"
            ]
            == 0
        ),
        "hidden_tick_no_2state_match": (
            checks["clock_phase_checks"]["hidden_tick_bounded_search"][
                "matches_by_states"
            ]["1"]["matches"]
            == 0
            and checks["clock_phase_checks"]["hidden_tick_bounded_search"][
                "matches_by_states"
            ]["2"]["matches"]
            == 0
            and checks["clock_phase_checks"]["hidden_tick_bounded_search"][
                "explicit_source_matches"
            ]
        ),
        "bare_tick_relabeling": (
            checks["clock_phase_checks"]["bare_tick_relabeling"]["trace_bijection"]
            and checks["clock_phase_checks"]["bare_tick_relabeling"]["profiles_equal"]
        ),
        "c1_followup_audit_checks_expected": c1["all_audit_checks_passed"],
        "c1_interface_testing_equality_refuted": c1["checks"][
            "c1_7_interface_testing_refuted_finite_horizon"
        ],
        "c1_scan_2601_reproduced": c1["checks"]["c1_10_scan_reproduced"],
    }
    return {
        "lane": "round8-lane-C4-partial-adv",
        "status_labels": ["proved", "independently reproduced", "numerically supported", "conjectural", "refuted"],
        "checks": checks,
        "c1_audit": c1,
        "c1_audit_verdict": c1["verdict"]["overall"],
        "summary": summary,
        "all_checks_passed": all(summary.values()),
    }


def build_manifest(results_bytes: bytes) -> dict[str, Any]:
    return {
        "lane": "round8-lane-C4-partial-adv",
        "results_file": "results.json",
        "results_bytes": len(results_bytes),
        "results_sha256": _sha256(results_bytes),
        "source_sha256": {
            name: _sha256((LANE_DIR / name).read_bytes()) for name in SOURCE_FILES
        },
    }


def main() -> None:
    results = build_results()
    if not results["all_checks_passed"]:
        failed = [k for k, v in results["summary"].items() if not v]
        raise SystemExit(f"checks failed: {failed}")
    results_clean = _jsonable(results)
    results_bytes = (json.dumps(results_clean, indent=2, sort_keys=True) + "\n").encode()
    (LANE_DIR / "results.json").write_bytes(results_bytes)
    manifest = build_manifest(results_bytes)
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    print(
        "round8_partial_adv: all summary checks passed; "
        f"results.json {len(results_bytes)} bytes sha256={manifest['results_sha256']}"
    )


if __name__ == "__main__":
    main()
