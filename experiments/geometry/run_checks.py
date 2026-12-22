#!/usr/bin/env python3
"""Deterministic summary of lane 3 geometry checks (prints JSON).

Run from the repository root:
    python3 -m experiments.geometry.run_checks
Exact checks live in the imported modules and in tests/test_geometry.py.
"""

import json
from fractions import Fraction

from .projections import CONTROL_RULES, NONLINEAR_RULES, run_search_table
from .ranks import rule102_rank_bounds, verification_t1
from .restrictions import (
    local_map_full_rank_obstruction,
    price_monotonicity_checks,
    verify_calibration_normal_forms,
    verify_diag7_to_matmul2,
    verify_epr_from_ghz,
    verify_ghz_from_star_edges,
    verify_ghz_from_two_epr,
)
from .tripod import omega_parameterized_summary, predictions


def _default(obj):
    return str(obj)


def main():
    out = {
        "tripod_predictions": {str(t): predictions(t) for t in (1, 2, 4)},
        "omega_parameterized": omega_parameterized_summary(),
        "rank_t1": verification_t1(),
        "rank_scaled_bounds": {str(t): rule102_rank_bounds(t) for t in (1, 2, 4)},
        "calibration_normal_form_connectors": {str(t): verify_calibration_normal_forms(t) for t in (1, 2)},
        "restrictions": {
            "ghz_from_two_epr": verify_ghz_from_two_epr()[0] == verify_ghz_from_two_epr()[1],
            "ghz_from_star_edges": verify_ghz_from_star_edges()[0] == verify_ghz_from_star_edges()[1],
            "epr_from_ghz": verify_epr_from_ghz()[0] == verify_epr_from_ghz()[1],
            "diag7_to_matmul2": verify_diag7_to_matmul2()[0] == verify_diag7_to_matmul2()[1],
            "price_monotonicity": price_monotonicity_checks(),
            "calibration_rank_obstruction": local_map_full_rank_obstruction(),
        },
        "nonlinear_projection_search": {
            str(rule): {
                "single_copy": sorted(row["single_copy_resources"]),
                "flattening_ranks": row["flattening_ranks"],
                "block": row["block"],
            }
            for rule, row in run_search_table(NONLINEAR_RULES + CONTROL_RULES).items()
        },
    }
    print(json.dumps(out, indent=2, sort_keys=True, default=_default))


if __name__ == "__main__":
    main()
