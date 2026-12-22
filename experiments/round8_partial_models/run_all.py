"""Regenerate Round 8 lane C2 results.json and manifest.json."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .analysis import build_results

LANE_DIR = Path(__file__).resolve().parent


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    results = build_results()
    if not results.get("all_checks_pass"):
        failed = [k for k, v in results.get("checks", {}).items() if not v]
        raise SystemExit(f"lane checks failed: {failed}")
    results_path = LANE_DIR / "results.json"
    results_path.write_text(json.dumps(results, indent=1, sort_keys=True) + "\n")
    source_files = [
        "__init__.py",
        "core.py",
        "solvers.py",
        "analysis.py",
        "run_all.py",
    ]
    manifest = {
        "lane": "round8-c2-partial-observation-feedback-models",
        "round": 8,
        "results_sha256": _sha256(results_path),
        "sources": {
            name: _sha256(LANE_DIR / name) for name in source_files
        },
        "parameters": {
            "direct_spec_domains": {"n": [2, 3], "inputs": 1, "observations": ["DC", 0, 1]},
            "rule6": {"rule": 6, "w": 2, "h": 2, "N": 4, "pos": 0},
            "rule207": {"rule": 207, "w": 2, "h": 2, "N": 4, "pos": 0},
            "clock_domains": {"states": 2, "inputs": 1, "horizons": [2, 3], "initial_sets": 2},
            "feedback_domain": {
                "region_states": 2,
                "region_inputs": 2,
                "iface_outputs": 2,
                "observation_maps": 4,
                "environment_initial_states": [0],
            },
            "solver_limits": {
                "layered_search_node_limit": 300000,
                "shared_state_search_node_limit": 200000,
                "exhaustive_candidate_limit": 5000000,
                "max_layer_states_rule6": 2,
                "max_layer_states_baselines": 3,
                "max_states_clocked": 3,
            },
        },
        "checks": results["checks"],
        "all_checks_pass": results["all_checks_pass"],
        "note": "deterministic exact tables/integer arithmetic; no floating point or timing in results",
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, indent=1, sort_keys=True) + "\n"
    )


if __name__ == "__main__":
    main()
