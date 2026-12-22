#!/usr/bin/env python3
"""Run all lane-7 adversarial checks and write deterministic results.json."""

from __future__ import annotations

import json
from pathlib import Path

from . import coarse_grain as cg
from . import finite_state as fs
from . import gluing as gl
from . import linear_context as lc


def build_results() -> dict:
    return {
        "lane": "round3-l7-contextual-adversarial",
        "finite_state": {
            "minimal_context_vs_ordinary_mealy": fs.minimal_context_vs_ordinary_mealy(),
            "observation_filter_witness": fs.observation_filter_witness(),
            "empty_and_full_context_limits": fs.empty_and_full_context_limits(),
            "verify_limits_and_monotonicity_exhaustive": fs.verify_limits_and_monotonicity_exhaustive(),
            "monotonicity_initial_set_counterexample": fs.monotonicity_initial_set_counterexample(),
            "feedback_monotonicity_counterexample": fs.feedback_monotonicity_counterexample(),
        },
        "linear_context": {
            "unrestricted_rank_theorem_gf2": lc.verify_unrestricted_rank_theorem_gf2(),
            "structured_diagonal_failure_gf2": lc.structured_diagonal_failure_gf2(),
            "integrator_context_sweep": lc.integrator_context_sweep(),
            "linear_system_examples": lc.linear_system_examples(),
        },
        "rule90_coarse_grain": cg.coarse_grain_all(),
        "identical_cut_spectra_gluing": gl.gluing_all(),
    }


def main() -> None:
    out = build_results()
    path = Path(__file__).resolve().parent / "results.json"
    path.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
