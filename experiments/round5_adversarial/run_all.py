"""Run the Round-5 lane-8 adversarial audit and write results.json."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

from . import amortized_audit, boundary_audit, core, hierarchy_audit

ROOT = Path(__file__).resolve().parent


def jsonable(x: Any) -> Any:
    if isinstance(x, dict):
        return {str(k): jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [jsonable(v) for v in x]
    if isinstance(x, (set, frozenset)):
        return sorted((jsonable(v) for v in x), key=repr)
    if isinstance(x, (int, float, str, bool)) or x is None:
        return x
    return str(x)


def build_results(lane2_results_path: str | None = None) -> dict:
    t0 = time.time()
    results: dict = {
        "lane": "round5_adversarial",
        "generated_unix": int(time.time()),
        "amortized": {
            "threshold_grid": amortized_audit.threshold_grid_audit(),
            "independent_ca_examples": amortized_audit.independent_examples(),
        },
        "boundary": {
            "fixtures": boundary_audit.fixture_audit(h=3),
            "monotonicity": boundary_audit.monotonicity_audit(h=2),
            "ca_language_example": boundary_audit.ca_language_example(),
        },
        "hierarchy": {
            "equality_audit": hierarchy_audit.equality_audit(),
            "series_composition": hierarchy_audit.series_composition_audit(),
            "cone_query": hierarchy_audit.cone_query_audit(),
            "accounting": hierarchy_audit.accounting_audit(),
            "accounting_sweep": hierarchy_audit.accounting_sweep(),
        },
    }
    if lane2_results_path:
        lane2 = amortized_audit.audit_lane2_results(lane2_results_path)
        results["amortized"]["lane2_results_audit"] = lane2
        (ROOT / "lane2_audit.json").write_text(
            json.dumps(jsonable(lane2), indent=1, sort_keys=True) + "\n"
        )
    results["runtime_seconds"] = round(time.time() - t0, 3)
    return results


def validate(results: dict) -> None:
    a = results["amortized"]
    assert a["threshold_grid"]["mismatches"] == 0
    for ex in a["independent_ca_examples"]:
        for name, row in ex["thresholds"].items():
            assert row["n_star_strict_a_win"] == row["bruteforce_n_star"], (ex, name)
            assert row["n_star_strict_a_win"] is None or row["n_star_strict_a_win"] >= 1
    b = results["boundary"]
    fx = b["fixtures"]
    assert fx["per_time_alphabets_equal"] is True
    assert fx["feedback_observer"]["memoryless_layered_valid_const"]["valid"] is True
    assert fx["feedback_observer"]["memoryless_layered_valid_full"]["valid"] is False
    assert fx["feedback_observer"]["min_persistent_bits_const"] == 0
    assert fx["feedback_observer"]["min_persistent_bits_full"] == 1
    assert fx["feedback_observer"]["one_state_stationary_valid_const"]
    assert fx["feedback_observer"]["one_state_stationary_valid_full"] == []
    assert fx["feedback_self_read"]["streams_are_constant_pair"] is True
    assert fx["feedback_self_read"]["all_environment_initial_states_checked"] is True
    assert fx["feedback_self_read"]["memoryless_output_equals_input_valid"] is True
    assert fx["memory_coupling"]["min_persistent_bits_const"] == 0
    assert fx["memory_coupling"]["min_persistent_bits_full"] == 1
    assert fx["swapped_output"]["pointwise_response_equal"] is False
    assert fx["swapped_output"]["uniform_output_distributions_equal"] is True
    mono = b["monotonicity"]
    assert mono["monotonicity_violations"] == 0
    assert mono["abstraction_violations"] == 0
    ca = b["ca_language_example"]
    assert ca["same_per_time_alphabets"] is True
    assert ca["languages_differ"] is True
    for er, info in ca["exterior_rules"].items():
        assert info["all_global_initial_checked"] is True
    h = results["hierarchy"]
    assert h["equality_audit"]["mismatches"] == 0
    assert h["equality_audit"]["checks"] > 1000
    assert h["series_composition"]["mismatches"] == 0
    assert h["cone_query"]["mismatches"] == 0
    assert h["cone_query"]["cone_formula_mismatches"] == 0
    acc = h["accounting"]
    assert acc["dag_bits_over_unrolled_circuit_bits"] < 1.0
    assert acc["flat_bits_over_dag_bits"] > 1.0
    sweep = h["accounting_sweep"]
    assert any(row["slp_exceeds_flat"] for row in sweep)
    assert any(not row["slp_exceeds_flat"] for row in sweep)
    assert max(row["unrolled_over_slp"] for row in sweep) < 4.0


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    lane2_path = None
    if "--lane2-results" in argv:
        lane2_path = argv[argv.index("--lane2-results") + 1]
    results = build_results(lane2_path)
    validate(results)
    out = ROOT / "results.json"
    out.write_text(json.dumps(jsonable(results), indent=1, sort_keys=True) + "\n")
    print(f"wrote {out} in {results['runtime_seconds']} s")
    print("amortized example thresholds:")
    for ex in results["amortized"]["independent_ca_examples"]:
        print(
            f"  rule {ex['rule']} final={ex['final_mode']} profile={ex['quotient_profile']} "
            f"n*={ex['thresholds']['baseline_storage']['n_star_strict_a_win']} "
            f"runtime_n*={ex['thresholds']['runtime_ops_weight_1']['n_star_strict_a_win']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
