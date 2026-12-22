"""Deterministic driver for Round 7B lane 3 (clock/phase information cost).

Run from the repository root:

    python3 -m experiments.round7b_clock_cost.run_all
    python3 -m pytest -q tests/test_round7b_clock_cost.py
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from .scans import run_scans
from .witnesses import (
    formula_family_report,
    named_witness_report,
    shared_clock_report,
)

LANE_DIR = Path(__file__).resolve().parent


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build_results() -> dict[str, Any]:
    named = named_witness_report()
    families = formula_family_report()
    shared = shared_clock_report()
    scans = run_scans()

    named_checks = {
        "rows": len(named["rows"]),
        "all_bounds_ok": all(
            row["bounds_ok_simulation"]
            and row["bounds_ok_bits"]
            and row["congruence_ok"]
            and row["verification"]["valid"]
            for row in named["rows"]
        ),
        "all_verifications_reachable": all(
            row["verification"]["reachable_state_count"] == row["clocked_states"]
            for row in named["rows"]
        ),
    }
    family_checks = {
        "rows": len(families["rows"]),
        "all_formula_matches": all(row["matches_formula"] for row in families["rows"]),
        "all_bounds_ok": all(
            row["bounds_ok_simulation"]
            and row["bounds_ok_bits"]
            and row["congruence_ok"]
            and row["verification"]["valid"]
            for row in families["rows"]
        ),
    }
    # Protocol-rounding overhead and binary-clock state saving on chain family.
    chain_rows = [
        row
        for row in families["rows"]
        if row["family"] == "chain_family" and row["horizon"] <= 9
    ]
    chain_overhead = {
        "min": min(row["port_rounding_overhead_bits"] for row in chain_rows),
        "max": max(row["port_rounding_overhead_bits"] for row in chain_rows),
        "example_overhead_one": next(
            (
                {
                    "T": row["horizon"],
                    "P": row["period"],
                    "stationary_bits": row["stationary_bits"],
                    "clocked_bits": row["clocked_bits"],
                    "port_bits": row["clock_port_bits"],
                    "total_state_plus_port_bits": row["total_state_plus_port_bits"],
                }
                for row in chain_rows
                if row["port_rounding_overhead_bits"] == 1
            ),
            None,
        ),
    }
    chain_binary = [
        row
        for row in chain_rows
        if row["period"] == 2 and row["horizon"] >= 2
    ]
    binary_saving = {
        "all_save_one_bit": all(
            row["stationary_bits"] - row["clocked_bits"] == 1
            for row in chain_binary
        ),
        "values": sorted(
            {
                (row["horizon"], row["stationary_bits"], row["clocked_bits"])
                for row in chain_binary
            }
        ),
    }
    shared_checks = {
        "rows": len(shared["rows"]),
        "all_formula_matches": all(row["joint"]["matches_formula"] for row in shared["rows"]),
        "all_shared_ports_charged_once": all(
            all(
                summary["broadcast_port_bits_paid_once"]
                == row["joint"]["clocked"][period]["clock_port_bits"]
                and summary["separate_ports_total_bits"]
                == row["num_regions"] * summary["broadcast_port_bits_paid_once"]
                for period, summary in row["per_period"].items()
            )
            for row in shared["rows"]
        ),
        "all_joint_coding_not_worse_than_sum_bits": all(
            row["joint_free_bits"] <= row["free_bits_sum_components"]
            and row["joint_stationary_bits"] <= row["stationary_bits_sum_components"]
            for row in shared["rows"]
        ),
    }
    checks = {
        "named": named_checks,
        "families": family_checks,
        "shared_clock": shared_checks,
        "scans": {
            "total_rows": scans["total_rows"],
            "total_violations": scans["total_violations"],
            "all_scans_clean": scans["total_violations"] == 0,
        },
        "chain_protocol_rounding_overhead": chain_overhead,
        "chain_binary_clock_state_saving": binary_saving,
    }
    results = {
        "lane": "round7b_clock_cost",
        "declared_units": {
            "persistent_state_bits": "ceil(log2(number of reachable states within horizon))",
            "clock_port_bits": "ceil(log2(declared periodic clock alphabet size P)); width of one delivered clock symbol",
            "program_entries": "state-input table entries; layered=sum_{t<T} q_t*|A|, stationary=N_T*|A|, dense clocked=N_T^(P)*P*|A|",
            "no_exchange_rate": "state bits, interface symbol bits, and program entries are separate accounting units; no physical-energy claim",
        },
        "named_witnesses": named,
        "formula_families": families,
        "shared_clock": shared,
        "scans": scans,
        "checks": checks,
    }
    return results


def write_outputs(results: dict[str, Any]) -> dict[str, str]:
    results_path = LANE_DIR / "results.json"
    results_text = json.dumps(results, sort_keys=True, indent=2) + "\n"
    results_path.write_text(results_text)
    source_files = ["core.py", "witnesses.py", "scans.py", "run_all.py"]
    manifest = {
        "lane": "round7b_clock_cost",
        "results_sha256": _sha256(results_text.encode("utf-8")),
        "source_sha256": {
            name: _sha256((LANE_DIR / name).read_bytes()) for name in source_files
        },
    }
    manifest_path = LANE_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n")
    return {
        "results_sha256": manifest["results_sha256"],
        "results_path": str(results_path),
        "manifest_path": str(manifest_path),
    }


def main() -> None:
    results = build_results()
    info = write_outputs(results)
    print(json.dumps({"checks": results["checks"], **info}, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
