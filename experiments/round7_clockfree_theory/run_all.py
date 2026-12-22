"""Deterministic runner for Round 7 lane 1 clock-free theory checks.

Writes ``results.json`` and ``manifest.json`` (source hashes) in this lane
directory.  All checks are exact finite/bounded computations.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from experiments.round7_clockfree_theory.checks import (
    acceptance_criteria_report,
    associativity_checks,
    blocking_quiescence_feedback_checks,
    compositionality_checks,
    minimal_witness_checks,
    phase_source_checks,
    recovery_report,
    scan_two_state_one_input,
    substitutivity_check,
    witness_cases,
    witness_reports,
)

LANE_DIR = Path(__file__).resolve().parent


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_results() -> dict[str, Any]:
    witness = witness_reports()
    acceptance = acceptance_criteria_report()
    return {
        "lane": "round7-lane1-clockfree-theory",
        "status_labels": ["proved", "independently reproduced", "conjectural", "refuted"],
        "model": {
            "region": "time-invariant deterministic interface process (states, initial set, declared port-event alphabet, partial transition)",
            "composition": "synchronous bus composition with partial event projections; blocking when a projected local event is undefined; quiescence when no global bus event is enabled",
            "observation": "projection of global traces to declared observable events/labels; internal events hidden without state change",
            "feedback": "event wiring/sharing on the bus (cyclic buses allowed); no implicit clock",
            "clock": "explicit phase source process emitting ('phase', t) for t=0..T-1 then quiescent, charged T+1 states, T entries, T events, ceil(log2(T+1)) state bits",
            "cost_vector": ["states_le_h", "state_bits", "table_entries", "declared_alphabet_size", "used_event_count", "port_count"],
        },
        "theorems": {
            "T1_trace_compositionality": "Tr(compose(P_i)) = {w in E* : pi_i(w) in Tr(P_i) for all i}",
            "T2_blocking_quiescence": "En(product state) = {e in E : for all projecting i, pi_i(e) in En_i(s_i)}; product quiescent iff intersection empty; composition only removes enabled events",
            "T3_trace_congruence": "equality of truncated trace languages is a congruence for bus composition and observation, hence local minimization is contextually sound",
            "T4_collapse": "unclocked open-loop interface model is exactly isomorphic to Round-6 time-invariant Mealy replacement: min states N_T, min bits b_stat, min entries N_T*|A|, min alphabet |A|*|B|",
            "T5_recovery": "explicit phase-clock region has exact min states q=max_t q_t, bits b_free, entries sum_{t<T} q_t*|A| (free-clock optimum); explicit clock adds charged source cost; bare tick does not reduce N_T",
            "T6_cost_relations": "q<=N_T<=sum_{t<T}q_t<=T*q; b_free<=b_stat<=b_free+ceil(log2 T); b_free+ceil(log2(T+1))>=b_stat; sum_{t<T}q_t+1>=N_T; stationary entries N_T*|A| <= layered entries sum_{t<T}q_t*|A|; equality conditions stated",
        },
        "witness_reports": witness,
        "bounded_scans": {
            "two_state_one_input_horizon2": scan_two_state_one_input(2),
            "two_state_one_input_horizon3": scan_two_state_one_input(3),
        },
        "minimal_witness_checks": minimal_witness_checks(),
        "phase_source_checks": phase_source_checks(),
        "compositionality": compositionality_checks(max_len=3),
        "associativity": associativity_checks(max_len=4),
        "blocking_quiescence_feedback": blocking_quiescence_feedback_checks(),
        "substitutivity": substitutivity_check(),
        "acceptance_criteria": acceptance,
    }


def main() -> None:
    results = build_results()
    results_path = LANE_DIR / "results.json"
    results_path.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    source_files = ["core.py", "checks.py", "run_all.py"]
    manifest = {
        "lane": results["lane"],
        "results_file": "results.json",
        "results_sha256": _sha256(results_path),
        "source_sha256": {name: _sha256(LANE_DIR / name) for name in source_files},
        "checks": {
            "witness_cases": results["witness_reports"]["case_count"],
            "witness_all_ok": results["witness_reports"]["all_ok"],
            "scan_h2_rows": results["bounded_scans"]["two_state_one_input_horizon2"]["rows"],
            "scan_h2_all_ok": results["bounded_scans"]["two_state_one_input_horizon2"]["all_ok"],
            "scan_h3_rows": results["bounded_scans"]["two_state_one_input_horizon3"]["rows"],
            "scan_h3_all_ok": results["bounded_scans"]["two_state_one_input_horizon3"]["all_ok"],
            "acceptance_all_satisfied": results["acceptance_criteria"]["all_satisfied"],
        },
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    print(
        json.dumps(
            {
                "results": str(results_path),
                "witness_cases": manifest["checks"]["witness_cases"],
                "acceptance_all_satisfied": manifest["checks"]["acceptance_all_satisfied"],
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
