"""Regenerate Round 5B lane 3 results.json and assert headline finite claims."""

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
        "lane": "round5b-lane3-approximate-contextual-minimization",
        "model": {
            "region": "finite deterministic Mealy machine (contextual_theory.model.MealyMachine)",
            "environment": "finite deterministic transducer with omega/eta/nu as in Round 3/4",
            "replacement_stationary": "finite lattice table with same interface alphabets plus initial_map on declared initial states",
            "replacement_layered": "finite clocked transducer, one state set per layer, free layer clock in persistent bits but layer tables in total storage",
            "error_regimes": [
                "pointwise worst-case per-step discrepancy",
                "pointwise worst-case trace Hamming count and rate (count/T)",
                "distributional marginal total variation under declared input law and initial prior",
                "distributional same-input expected trace Hamming and rate under declared law/prior",
                "exact pointwise = zero worst-case trace error",
            ],
            "cost_units": [
                "persistent_bits = ceil(log2(coupled-reachable replacement states))",
                "table_bits = k_reach*|X|*(ceil(log2 k_reach)+ceil(log2|Y|))",
                "total_storage_bits_free_initial = persistent_bits + table_bits",
                "total_storage_bits_charged_initial_min = free + (|S0|-1)*ceil(log2 k_reach)",
                "total_storage_bits_charged_initial_full = free + |S0|*ceil(log2 k_reach)",
                "quotient_encoder_bits = |S|*ceil(log2 k_reach) reported separately",
            ],
            "curves": "operational minimum error over explicit finite replacement classes at explicit costs; no asymptotic claim",
        },
        "witnesses": all_witnesses(),
    }


def main() -> None:
    results = build_results()
    out = Path(__file__).resolve().parent / "results.json"
    out.write_text(json.dumps(jsonable(results), indent=2, sort_keys=True) + "\n")
    print(f"wrote {out}")

    w = results["witnesses"]
    parity = w["parity_curves"]["headline"]
    assert parity["T2_uniform_zero_tv_at_zero_bits"]
    assert parity["T2_uniform_zero_bits_pointwise_worst_trace"] == 1
    assert parity["T2_uniform_expected_hamming_at_zero_bits"] == "1/2"
    assert parity["T2_fixed_zero_exact_pointwise_at_zero_bits"]
    assert parity["T3_uniform_zero_tv_at_zero_bits"]
    assert parity["T2_tv_vs_expected_ordering_reversal"]["reversed"]
    assert parity["law_dependence"]["map_(1,0)_T2_uniform_tv"] == "0"
    assert parity["law_dependence"]["map_(1,0)_T2_fixed_zero_tv"] == "1"

    toggle = w["toggle_stationary_layered"]["headline"]
    assert toggle["stationary_zero_bit_exact_T1"] is True
    assert toggle["stationary_zero_bit_exact_T2"] is False
    rev = toggle["persistent_vs_total_storage_reversal"]
    assert rev is not None and rev["T"] == 6
    assert rev["layered_persistent_bits"] == 0 and rev["stationary_persistent_bits"] == 1
    assert rev["layered_total_storage"] == 6 and rev["stationary_total_storage"] == 5
    assert rev["both_worst_trace_zero"]

    cycle = w["cycle4_initial_ensemble_accounting"]["headline"]
    assert cycle["state_bits_vs_full_tie"] is True
    assert cycle["free_total_k3_beats_full"] is True
    assert cycle["charged_total_k3_loses_to_full"] is True
    assert w["cycle4_initial_ensemble_accounting"]["rows"]["k3"]["expected_hamming"] == "1/4"
    assert w["cycle4_initial_ensemble_accounting"]["rows"]["k3"]["worst_trace"] == 1

    scan = w["minimal_pointwise_distributional_scan"]
    assert scan["inequality_check"]["violations"] == 0
    assert scan["results"]["T2"]["regions_with_tv_zero_mixture_but_no_pointwise_exact"] > 0
    assert scan["results"]["T2"]["separations_by_initial_set"].get("(0,)", 0) > 0
    assert scan["first_strict_witness"] is not None
    assert scan["first_ordering_reversal"] is not None

    lump = w["lumping_gap_scan"]
    assert lump["two_state_k1"]["counts"]["containment_violations"] == 0
    assert lump["three_state_one_input_k2"]["counts"]["containment_violations"] == 0
    assert lump["two_state_k1"]["counts"]["arbitrary_strict_better_tv"] > 0
    assert lump["two_state_k1"]["counts"]["arbitrary_strict_better_worst"] == 0
    assert lump["three_state_one_input_k2"]["counts"]["arbitrary_strict_better_worst"] == 0

    casc = w["cascade_amplification"]["headline"]
    assert casc["T2_R1_error"] == 1
    assert casc["T8_latch_cascade_error"] == 7
    assert casc["T8_wire_cascade_error"] == 1
    assert casc["amplification_grows_with_horizon"]

    par = w["parallel_reuse"]["headline"]
    assert par["m2_map_worst_trace"] == 2
    assert par["m2_map_expected_hamming"] == "1"
    assert par["m2_map_tv"] == "0"
    assert par["linear_scaling_observed"]

    rd = w["rate_distortion_static_bridge"]
    for ex in rd["examples"]:
        for row in ex["rows"]:
            assert row["matches_formula"], f"quantizer formula mismatch: {ex['name']} k={row['k']}"

    print("internal assertions passed")


if __name__ == "__main__":
    main()
