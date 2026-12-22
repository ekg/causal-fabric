"""Run every Round-4 lane-6 exact check and write data/results.json."""

from __future__ import annotations

import json
from pathlib import Path

from . import checks as c
from . import witnesses as w

ROOT = Path(__file__).resolve().parent


def collect() -> dict:
    return {
        "model": (
            "finite deterministic Mealy regions and feedback environments/controllers "
            "(Round-3 lane-5 model extended by unified algebraic/delayed feedback)"
        ),
        "cost_units": (
            "C_quot = classes of coarsest E-congruence; C_arb = minimum states of an "
            "arbitrary valid replacement; bits = ceil(log2 states); table bits reported separately"
        ),
        "exact_arithmetic": "integer/boolean tables only; no floating point or numerical rank",
        "minimal_quotient_obstruction": w.minimal_quotient_obstruction_witness(),
        "minimal_domain_gap_scan": w.minimal_domain_gap_scan(),
        "parity_feedback_scope_audit": w.parity_feedback_scope_audit(),
        "composition_quotient_gap": w.composition_quotient_gap_witness(),
        "observation_difference": w.observation_difference_witness(),
        "algebraic_feedback": w.algebraic_feedback_witness(),
        "additive_bound_revisit": w.additive_bound_revisit(),
        "trimmed_bound_revisit": w.trimmed_bound_revisit(),
        "table_accounting_audit": w.table_accounting_audit(),
        "preservation_checks": c.preservation_checks(),
        "cost_invariance_checks": c.cost_invariance_check(n_envs=8),
        "rectangular_trim_bound_check": c.rectangular_trim_bound_check(trials=300),
        "algebraic_pathology_scan": c.algebraic_pathology_scan(),
    }


def main() -> None:
    results = collect()
    out = ROOT / "data" / "results.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, indent=2, sort_keys=True, default=str) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
