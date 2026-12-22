"""Deterministic driver for Round 6 lane 1 (time-invariant vs layered/free clock).

Run from the repository root:

    python3 -m experiments.round6_invariant.run_all
    python3 -m pytest -q tests/test_round6_invariant.py
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .core import (
    scan_three_state_one_input,
    scan_three_state_two_input_singleton,
    scan_two_state_machines,
)
from .witnesses import witness_report

LANE_DIR = Path(__file__).resolve().parent


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build_results() -> dict:
    witnesses = witness_report()
    scans = {
        "two_state_2in_2out_all_S0": {
            "T2": scan_two_state_machines(2),
            "T3": scan_two_state_machines(3),
        },
        "three_state_1in_2out_all_S0": {
            "T2": scan_three_state_one_input(2),
            "T3": scan_three_state_one_input(3),
            "T4": scan_three_state_one_input(4),
        },
        "three_state_2in_2out_S0_singleton": {
            "T2": scan_three_state_two_input_singleton(2),
        },
    }

    all_bounds_ok = True
    all_mapping_ok = True
    all_brute_ok = True
    total_scan_rows = 0
    for family in scans.values():
        for scan in family.values():
            total_scan_rows += scan["machines"]
            violations = scan["violations"]
            for key in (
                "lower",
                "upper",
                "layered_total",
                "source_upper",
                "congruence",
                "profile_row_mismatch",
            ):
                if violations.get(key, 0) != 0:
                    all_bounds_ok = False
            if violations.get("mapping_criterion", 0) != 0:
                all_mapping_ok = False
            if violations.get("brute_force", 0) != 0:
                all_brute_ok = False

    witness_cases = witnesses["cases"]
    witness_expected_ok = all(c["matches_expected_N"] for c in witness_cases)
    witness_bounds_ok = all(c["bounds_ok"] and c["congruence_ok"] for c in witness_cases)
    witness_valid = all(c["verification"]["valid"] for c in witness_cases)
    witness_brute_ok = all(
        c.get("brute_force", {}).get("verified", True) for c in witness_cases
    )
    witness_mapping_ok = all(
        c["mapping_criterion"]["achievable"] == (c["N"] == c["q"])
        for c in witness_cases
    )

    results = {
        "lane": "round6-lane1-time-invariant-vs-layered",
        "round": 6,
        "model": {
            "region": "finite deterministic Mealy machine with nonempty S0",
            "context": "open-loop full input alphabet and full output trace",
            "free_clock_cost": "ceil(log2(max_t q_t))",
            "stationary_cost": "ceil(log2(N_T)), N_T = min states reachable <= T",
            "bounds": "q <= N_T <= min(source_reachable, sum_{t<T} q_t, T*q)",
        },
        "witnesses": witnesses,
        "scans": scans,
        "checks": {
            "total_scan_rows": total_scan_rows,
            "all_scan_bounds_and_profile_checks_passed": all_bounds_ok,
            "mapping_criterion_matches_solver_on_two_state_scans": all_mapping_ok,
            "brute_force_matches_solver_on_small_scans": all_brute_ok,
            "witnesses_match_expected_N": witness_expected_ok,
            "witness_bounds_and_congruence_ok": witness_bounds_ok,
            "witnesses_valid": witness_valid,
            "witness_brute_force_ok": witness_brute_ok,
            "witness_mapping_matches_solver": witness_mapping_ok,
        },
    }
    return results


def main() -> None:
    results = build_results()
    data = json.dumps(results, indent=2, sort_keys=True).encode()
    results_path = LANE_DIR / "results.json"
    results_path.write_bytes(data)
    source_files = ["core.py", "witnesses.py", "run_all.py"]
    manifest = {
        "lane": "round6-lane1-time-invariant-vs-layered",
        "results_file": "results.json",
        "results_bytes": len(data),
        "results_sha256": _sha256(data),
        "source_sha256": {
            name: _sha256((LANE_DIR / name).read_bytes()) for name in source_files
        },
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    print(json.dumps(results["checks"], indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
