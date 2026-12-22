"""Run every lane-5 finite check and write data/results.json."""

from __future__ import annotations

import json
from pathlib import Path

from . import witnesses as w

ROOT = Path(__file__).resolve().parent


def collect() -> dict:
    return {
        "model": "finite deterministic Mealy region + finite deterministic feedback environment (machines.py)",
        "cost_units": "C_states = number of classes of coarsest E-congruence; C_bits = ceil(log2 C_states); table bits reported separately",
        "sanity_limits": w.sanity_limits_check(),
        "quotient_validation": w.quotient_validation_check(),
        "congruence_minimality": w.congruence_minimality_check(),
        "profile_invariance": w.profile_invariance_certificate(),
        "monotonicity": w.monotonicity_profile_check(),
        "feedback_projection_monotonicity": w.feedback_projection_monotonicity_check(),
        "composition_theorems": w.composition_theorem_checks(),
        "bit_rounding": w.bit_rounding_check(),
        "ordering_reversal": {
            "search": w.minimal_reversal_search(),
            "witness": {
                "machine_a": {
                    "states": list(w.reversal_machine_a().states),
                    "inputs": list(w.reversal_machine_a().inputs),
                    "outputs": list(w.reversal_machine_a().outputs),
                    "delta": {f"{s},{x}": v for (s, x), v in w.reversal_machine_a().delta.items()},
                    "lambda": {f"{s},{x}": v for (s, x), v in w.reversal_machine_a().lam.items()},
                },
                "machine_b": {
                    "states": list(w.reversal_machine_b().states),
                    "inputs": list(w.reversal_machine_b().inputs),
                    "outputs": list(w.reversal_machine_b().outputs),
                    "delta": {f"{s},{x}": v for (s, x), v in w.reversal_machine_b().delta.items()},
                    "lambda": {f"{s},{x}": v for (s, x), v in w.reversal_machine_b().lam.items()},
                },
            },
        },
        "feedback_raising": w.feedback_raising_witness(),
        "feedback_cheaper": w.feedback_cheaper_witness(),
        "cascade_strict": w.cascade_strict_witness(),
        "cascade_trimmed_failure": w.cascade_trimmed_failure_witness(),
        "parallel_tight": w.parallel_tight_witness(),
        "parallel_additive_counterexample": w.parallel_additive_counterexample(),
        "parallel_reachability_gap": w.parallel_reachability_gap_witness(),
        "gluing_interface": w.gluing_interface_witness(),
    }


def main() -> None:
    results = collect()
    out = ROOT / "data" / "results.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, indent=2, sort_keys=True, default=str) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
