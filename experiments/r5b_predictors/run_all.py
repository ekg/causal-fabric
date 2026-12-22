"""Build results.json for Round 5B lane 1 (compact predictors)."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from experiments.r5b_predictors import fixtures, fixtures_results, scan, summaries

HERE = Path(__file__).resolve().parent
RESULTS_PATH = HERE / "results.json"


def build_results(*, include_scans: bool = True) -> dict:
    out = {
        "lane": "round5b-l1-compact-predictors",
        "model": {
            "region": "total deterministic Mealy machine (finite states/inputs/outputs)",
            "context": "one-state open-loop partial-observation context with allowed_inputs and observation_map mu:B->labels U {DC}",
            "horizon": "unbounded (all finite words over allowed_inputs)",
            "cost_units": {
                "c_arb": "minimum states of arbitrary total deterministic replacement valid in E; persistent bits=ceil(log2 states)",
                "c_quot": "minimum reachable states of full-interface Mealy congruence quotient under allowed_inputs; persistent bits=ceil(log2 states)",
            },
            "feature_horizons": {
                "alpha_horizon": summaries.ALPHA_HORIZON,
                "trace_support_horizon": summaries.TRACE_SUPPORT_HORIZON,
                "nerode_horizon": summaries.NERODE_HORIZON,
                "hankel_max_prefix": summaries.HANKEL_MAX_PREFIX,
                "cut_total_length": summaries.CUT_TOTAL_LENGTH,
                "predictive_horizon": summaries.PREDICTIVE_HORIZON,
                "causal_history": summaries.CAUSAL_HISTORY,
                "causal_future": summaries.CAUSAL_FUTURE,
                "word_max_length": summaries.WORD_MAX_LENGTH,
                "behavior_horizon_max": summaries.BEHAVIOR_HORIZON_MAX,
            },
            "feature_groups": {
                name: list(keys) for name, keys in summaries.FEATURE_GROUPS.items()
            },
            "context_panel": [scan.serialize_context(c) for c in fixtures.binary_context_panel()],
        },
        "fixtures": fixtures_results.build_fixture_results(),
    }
    if include_scans:
        out["scans"] = scan.build_scan_results()
    return out


def main() -> int:
    t0 = time.time()
    results = build_results()
    RESULTS_PATH.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    dt = time.time() - t0
    print(f"wrote {RESULTS_PATH} in {dt:.2f}s")
    for name, dom in results["scans"]["domains"].items():
        print(
            f"  domain {name}: machines={dom['total_machines']} "
            f"instances={dom['total_instances']}"
        )
        for group in ("output_image_entropy_rank", "per_time_alphabet",
                      "finite_prefix", "hankel_cut", "causal_state",
                      "all_cheap_no_prefix", "all_cheap",
                      "all_cheap_no_prefix_plus_syntax",
                      "all_cheap_plus_syntax"):
            info = dom["groups"][group]
            arb = info["targets"]["c_arb_bits"]
            quo = info["targets"]["c_quot_bits"]
            print(
                f"    {group}: arb_conflict_keys={arb['all_keys_with_conflict']} "
                f"arb_heldout_acc={arb['heldout_lookup_accuracy']:.4f} "
                f"quo_conflict_keys={quo['all_keys_with_conflict']} "
                f"quo_heldout_acc={quo['heldout_lookup_accuracy']:.4f}"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
