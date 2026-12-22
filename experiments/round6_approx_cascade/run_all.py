"""Regenerate Round 6 lane 8 results.json and assert headline finite claims."""

from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path
from typing import Any

from .witnesses import all_witnesses


def _key(value: Any) -> str:
    if isinstance(value, tuple):
        return repr(value)
    return str(value)


def jsonable(obj: Any) -> Any:
    if isinstance(obj, Fraction):
        return str(obj)
    if isinstance(obj, dict):
        return {_key(k): jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [jsonable(v) for v in obj]
    if isinstance(obj, (set, frozenset)):
        return sorted(jsonable(v) for v in obj)
    if isinstance(obj, (int, float, bool, str)) or obj is None:
        return obj
    return repr(obj)


def build_results() -> dict[str, Any]:
    return {
        "lane": "round6-lane8-approximate-cascade-error-theory",
        "model": {
            "objects": [
                "finite deterministic Mealy machines over exact tables",
                "stationary replacement Candidate with initial map",
                "cascade down o up with same-external-word coupling",
                "feedback Environment convention from contextual_theory.model",
                "product product with flat tuple outputs and additive nested discrete metric",
            ],
            "error_regimes": [
                "pointwise worst-case per-step discrepancy",
                "pointwise worst-case trace Hamming distance and rate",
                "distributional marginal trace TV under an explicit input law",
                "distributional same-input expected trace Hamming and rate",
                "exact pointwise = zero worst-case trace error",
            ],
            "derived_quantity": (
                "A_T(M) = max output-trace Hamming distance over input word pairs "
                "in X^T differing at exactly one coordinate, computed by finite enumeration"
            ),
            "arithmetic": "exact integers and fractions.Fraction only; no floating point",
        },
        "witnesses": all_witnesses(),
    }


def main() -> None:
    results = build_results()
    out = Path(__file__).resolve().parent / "results.json"
    out.write_text(json.dumps(jsonable(results), indent=2, sort_keys=True) + "\n")
    print(f"wrote {out}")

    w = results["witnesses"]

    # Memoryless scan.
    scan = w["memoryless_contraction_scan"]
    assert scan["upstream_pairs_checked"] == 1024
    assert scan["exact_downstream_comparisons"] == 4096
    assert scan["exact_violation_total"] == 0
    assert scan["approx_downstream_comparisons"] == 16384
    assert scan["approx_pointwise_bound_violations"] == 0
    assert scan["approx_eh_bound_violations"] == 0
    assert scan["approx_tv_bound_violations"] == 0

    tight = w["memoryless_additive_tight_witness"]
    assert tight["tight"]["worst_trace_additive"]
    assert tight["tight"]["expected_hamming_additive"]
    assert tight["tight"]["distribution_tv_additive"]
    assert str(tight["component_upstream"]["expected_hamming"]) == "3/4"
    assert str(tight["downstream_true_law"]["expected_hamming"]) == "1/4"
    assert str(tight["cascade"]["expected_hamming"]) == "1"

    # Amplification tightness.
    amp = w["amplification_tightness"]
    head = amp["headline"]
    assert head["T8_wire_worst_trace"] == 1
    assert head["T8_delay1_worst_trace"] == 1
    assert head["T8_window_m1_worst_trace"] == 2
    assert head["T8_window_m2_worst_trace"] == 3
    assert head["T8_latch_worst_trace"] == 8
    assert head["latch_equals_A_T_all_T"]
    assert head["window_m1_constant_two_from_T2"]
    assert head["window_m2_equals_min_T_3"]
    for row in amp["rows"]:
        assert row["downstreams"]["latch"]["A_T"] == row["T"]
        assert row["downstreams"]["latch"]["cascade_worst_trace"] == row["T"]
        assert row["downstreams"]["wire"]["A_T"] == 1
        assert row["downstreams"]["window_parity_m1"]["A_T"] == min(row["T"], 2)
        assert row["downstreams"]["window_parity_m2"]["A_T"] == min(row["T"], 3)

    # Rare event TV vs EH.
    rare = w["rare_event_tv_eh"]
    assert rare["headline"]["tv_preserved_all_T"]
    assert rare["headline"]["latch_eh_equals_pT"]
    for row in rare["rows"]:
        assert str(row["downstreams"]["wire"]["cascade_distribution_tv"]) == "1/2"
        assert row["downstreams"]["latch"]["cascade_worst_trace"] == row["T"]
        assert str(row["downstreams"]["latch"]["cascade_distribution_tv"]) == "1/2"
        assert str(row["downstreams"]["latch"]["cascade_expected_hamming"]) == str(
            Fraction(row["T"], 2)
        )

    # True-law vs replacement-law stateful approximate downstream.
    tls = w["true_law_stateful_failure"]
    assert tls["headline"]["first_T_true_law_bound_violated"] == 3
    assert tls["headline"]["T8_true_law_bound"] == 1
    assert tls["headline"]["T8_replacement_law_bound"] == 7
    assert tls["headline"]["T8_replacement_law_bound_tight"]
    assert tls["headline"]["all_replacement_law_bounds_tight"]
    assert all(row["tv_bound_holds"] for row in tls["rows"])

    # Feedback amplification and masking.
    fb = w["feedback_amplification"]
    assert fb["headline"]["T8_component_on_true_path_worst_trace"] == 1
    assert fb["headline"]["T8_closed_latch_worst_trace"] == 8
    assert fb["headline"]["T8_closed_mask_worst_trace"] == 0
    assert fb["headline"]["T8_open_loop_worst_trace"] == 8
    assert fb["headline"]["amplification_starts_at_T2"]
    assert fb["headline"]["closed_latch_equals_T_all_T"]
    assert fb["headline"]["component_on_true_path_equals_one_all_T"]

    # Feedback TV observation failure.
    ftv = w["feedback_tv_observation_failure"]
    assert ftv["headline"]["component_tv_under_induced_law_all_zero"]
    assert ftv["headline"]["closed_observation_tv_all_one"]
    assert ftv["headline"]["closed_raw_y_tv_all_zero"]
    assert str(ftv["headline"]["T2_component_tv"]) == "0"
    assert str(ftv["headline"]["T2_closed_observation_tv"]) == "1"

    raw_search = w["feedback_raw_y_bounded_search"]
    assert raw_search["component_pairs"] == 12
    assert raw_search["environments"] == 729
    assert raw_search["found_count"] == 0

    # Parallel reuse.
    par = w["parallel_reuse"]
    assert str(par["headline"]["parity_component_tv"]) == "0"
    assert par["headline"]["parity_m2_worst_trace"] == 2
    assert str(par["headline"]["parity_m2_expected_hamming"]) == "1"
    assert str(par["headline"]["parity_m2_tv"]) == "0"
    assert par["headline"]["parity_m2_exact_persistent_bits"] == 2
    assert par["headline"]["parity_m2_approx_persistent_bits"] == 0
    assert str(par["headline"]["not_m3_tv"]) == "0"
    assert str(par["headline"]["not_m3_eh"]) == "6"
    assert par["headline"]["const0_tv_formula_matches"]
    assert par["headline"]["const0_eh_formula_matches"]
    assert par["headline"]["const0_tv_subadditive"]
    assert par["headline"]["const0_tv_growth"] == ["1/2", "3/4", "7/8"]

    # Sequential reuse cancellation.
    seq = w["sequential_reuse_cancellation"]
    assert seq["headline"]["even_stages_exact"]
    assert seq["headline"]["odd_stages_match_component"]
    assert seq["headline"]["m2_error"] == 0

    # Minimality scan.
    mini = w["minimality_scan"]
    assert mini["headline"]["no_one_state_amplification_above_one"]
    assert mini["headline"]["two_state_reaches_T_each_scanned_T"]
    assert mini["headline"]["T4_two_state_machines_with_A_eq_T"] > 0
    assert mini["one_state_binary_machines"]["max_A_T_all_le_one"]
    assert mini["two_state_binary_machines"]["max_A_T_equals_T_all_scanned"]

    print("internal assertions passed")


if __name__ == "__main__":
    main()
