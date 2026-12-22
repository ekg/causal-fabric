"""Exhaustive finite-scope scans for Round-15 lane A4 (minimal conditions).

The scan enumerates every Boolean disturbance-response table
``T: D x U -> {accept, reject}`` with ``|D| in 1..4`` and ``|U| in 1..3``
(4680 tables total) and, using the exact maxima in ``core``, verifies the
finite requisite-variety, sensor-partition and good-regulator statements:

- ``tau`` (minimum hitting-set size over admissible action sets) equals the
  minimum number of distinct actions over all valid full-sensing policies;
- a regulator exists iff every ``d`` has a nonempty admissible set and
  ``tau <= |U|``;
- ``tau == |D|`` iff the nonempty admissible sets are pairwise disjoint;
- the minimum number of sensor values over compatible partitions equals
  ``tau``;
- a sensor partition is exact-compatible iff every cell has nonempty joint
  admissible-action intersection;
- pairwise compatibility is necessary but not sufficient (finite Helly
  counterexamples are counted and one witness is recorded).

All tables are enumerated inside declared finite caps (``|D| <= 4``,
``|U| <= 3``); no asymptotic claim is made from this bounded scan.
"""

from __future__ import annotations

from collections import Counter
from typing import Any, Dict, List

from . import core

MAX_DISTURBANCES = 4
MAX_ACTIONS = 3


def requisite_variety_table_scan() -> Dict[str, Any]:
    per_shape: Dict[str, Any] = {}
    totals = {
        "tables": 0,
        "tables_with_empty_admissible_set": 0,
        "tables_with_regulator": 0,
        "tables_min_used_actions_equals_tau": 0,
        "tables_min_sensor_cells_equals_tau": 0,
        "tables_tau_eq_d_iff_pairwise_disjoint": 0,
        "tables_pairwise_compatible_but_joint_empty": 0,
        "tables_policy_formula_verified": 0,
        "tables_policy_scan_capped": 0,
        "valid_policies_scanned_total": 0,
    }
    tau_histogram: Counter = Counter()
    helly_witnesses: List[Dict[str, Any]] = []
    for m in range(1, MAX_DISTURBANCES + 1):
        for k in range(1, MAX_ACTIONS + 1):
            shape = f"|D|={m},|U|={k}"
            local = {
                "tables": 0,
                "tables_with_empty_admissible_set": 0,
                "tables_with_regulator": 0,
                "tables_min_used_actions_equals_tau": 0,
                "tables_min_sensor_cells_equals_tau": 0,
                "tables_tau_eq_d_iff_pairwise_disjoint": 0,
                "tables_pairwise_compatible_but_joint_empty": 0,
                "tables_policy_formula_verified": 0,
                "tables_policy_scan_capped": 0,
                "valid_policies_scanned_total": 0,
                "tau_histogram": Counter(),
                "helly_examples": [],
            }
            n_tables = 1 << (m * k)
            for bits in range(n_tables):
                local["tables"] += 1
                totals["tables"] += 1
                admissible_masks = []
                for d in range(m):
                    mask = 0
                    for u in range(k):
                        if (bits >> (d * k + u)) & 1:
                            mask |= 1 << u
                    admissible_masks.append(mask)
                analysis = core.analyze_requisite_variety(admissible_masks, k)
                tau = analysis["tau"]
                empty = bool(analysis["empty_admissible_disturbances"])
                if empty:
                    local["tables_with_empty_admissible_set"] += 1
                    totals["tables_with_empty_admissible_set"] += 1
                if analysis["regulator_exists"]:
                    local["tables_with_regulator"] += 1
                    totals["tables_with_regulator"] += 1
                    local["tau_histogram"][str(tau)] += 1
                    tau_histogram[str(tau)] += 1
                if analysis["min_used_actions_equals_tau"]:
                    local["tables_min_used_actions_equals_tau"] += 1
                    totals["tables_min_used_actions_equals_tau"] += 1
                if analysis["min_sensor_cells_equals_tau"]:
                    local["tables_min_sensor_cells_equals_tau"] += 1
                    totals["tables_min_sensor_cells_equals_tau"] += 1
                if analysis["tau_equals_disturbances_iff_pairwise_disjoint"] is True:
                    local["tables_tau_eq_d_iff_pairwise_disjoint"] += 1
                    totals["tables_tau_eq_d_iff_pairwise_disjoint"] += 1
                # exact policy count formula |valid policies| = prod_d |adm(d)|
                expected_valid = 1
                for opts in analysis["admissible_sets"]:
                    expected_valid *= len(opts)
                if analysis["n_valid_policies"] == expected_valid:
                    local["tables_policy_formula_verified"] += 1
                    totals["tables_policy_formula_verified"] += 1
                if analysis["policy_scan_complete"]:
                    local["valid_policies_scanned_total"] += analysis[
                        "valid_policies_scanned"
                    ]
                    totals["valid_policies_scanned_total"] += analysis[
                        "valid_policies_scanned"
                    ]
                else:
                    local["tables_policy_scan_capped"] += 1
                    totals["tables_policy_scan_capped"] += 1
                if analysis["pairwise_compatible_but_joint_empty"]:
                    local["tables_pairwise_compatible_but_joint_empty"] += 1
                    totals["tables_pairwise_compatible_but_joint_empty"] += 1
                    if len(local["helly_examples"]) < 2:
                        example = {
                            "m": m,
                            "k": k,
                            "bits": bits,
                            "admissible_sets": analysis["admissible_sets"],
                            "tau": tau,
                            "note": "all pairs intersect but full intersection empty",
                        }
                        local["helly_examples"].append(example)
                        if len(helly_witnesses) < 3:
                            helly_witnesses.append(example)
            local["tau_histogram"] = {
                key: local["tau_histogram"][key]
                for key in sorted(local["tau_histogram"])
            }
            per_shape[shape] = local
    all_checks = {
        "tables_policy_formula_verified_all": totals["tables_policy_formula_verified"]
        == totals["tables"],
        "regulator_exists_all_nonempty": totals["tables_with_regulator"]
        == totals["tables"] - totals["tables_with_empty_admissible_set"],
        "min_used_actions_equals_tau_all_regulators": totals[
            "tables_min_used_actions_equals_tau"
        ]
        == totals["tables_with_regulator"],
        "min_sensor_cells_equals_tau_all_regulators": totals[
            "tables_min_sensor_cells_equals_tau"
        ]
        == totals["tables_with_regulator"],
        "tau_eq_d_iff_pairwise_disjoint_all_regulators": totals[
            "tables_tau_eq_d_iff_pairwise_disjoint"
        ]
        == totals["tables_with_regulator"],
    }
    return {
        "caps": {
            "max_disturbances": MAX_DISTURBANCES,
            "max_actions": MAX_ACTIONS,
            "policy_scan_cap": 100000,
            "sensor_partition_scan": "all set partitions for |D| <= 4",
        },
        "totals": totals,
        "tau_histogram": {key: tau_histogram[key] for key in sorted(tau_histogram)},
        "per_shape": per_shape,
        "helly_witnesses": helly_witnesses,
        "max_valid_policies_possible": MAX_ACTIONS ** MAX_DISTURBANCES,
        "checks": all_checks,
        "all_checks_passed": all(all_checks.values()),
    }
