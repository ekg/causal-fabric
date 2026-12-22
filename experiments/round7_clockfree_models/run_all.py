"""Deterministic driver for Round 7 lane 2 (clock-free interface models).

Run from the repository root:

    python3 -m experiments.round7_clockfree_models.run_all
    python3 -m pytest -q tests/test_round7_clockfree_models.py
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from experiments.round6_invariant.witnesses import (
    bit_equal_state_gap_witness,
    branch_hidden_phase,
    chain_family,
    single_input_three_state_witness,
    toggle_two_phase,
)
from experiments.round7_clockfree_models.analysis import (
    analyze_witness,
    composition_report,
    feedback_report,
    model_separation_scan_two_state,
    scan_open_ca_blocks,
    scan_ring_ca_blocks,
)
from experiments.round7_clockfree_models.core import (
    brute_force_min_clocked,
    constant_clock_word,
    from_mealy,
    restricted_growth_words,
)
from experiments.round7_clockfree_models.witnesses import (
    open_ca_blocks,
    open_ca_block,
    round6_catalog,
)

LANE_DIR = Path(__file__).resolve().parent

SELECTED_WORDS_T8 = (
    (0, 0, 0, 0, 0, 0, 0, 0),
    (0, 1, 2, 3, 4, 5, 6, 7),
    (0, 0, 0, 0, 0, 0, 0, 1),
    (0, 1, 0, 1, 0, 1, 0, 1),
    (0, 1, 1, 1, 1, 1, 1, 1),
)


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _brute_force_certificates() -> dict[str, Any]:
    """Independent bounded enumeration of all small clocked candidates."""
    cases: list[tuple[str, Any, int, tuple[int, ...], int, int]] = [
        (
            "toggle_T2_constant",
            from_mealy(toggle_two_phase(), name="bf_toggle"),
            2,
            constant_clock_word(2),
            2,
            50_000,
        ),
        (
            "toggle_T2_phase",
            from_mealy(toggle_two_phase(), name="bf_toggle"),
            2,
            (0, 1),
            1,
            50_000,
        ),
        (
            "chain_T3_constant",
            from_mealy(chain_family(3), name="bf_chain3"),
            3,
            constant_clock_word(3),
            3,
            50_000,
        ),
        (
            "chain_T3_two_symbol",
            from_mealy(chain_family(3), name="bf_chain3"),
            3,
            (0, 0, 1),
            1,
            50_000,
        ),
        (
            "branch_T2_constant",
            from_mealy(branch_hidden_phase(), name="bf_branch"),
            2,
            constant_clock_word(2),
            3,
            200_000,
        ),
        (
            "branch_T2_phase",
            from_mealy(branch_hidden_phase(), name="bf_branch"),
            2,
            (0, 1),
            2,
            200_000,
        ),
        (
            "single_input_T2_constant",
            from_mealy(single_input_three_state_witness(), name="bf_single"),
            2,
            constant_clock_word(2),
            3,
            50_000,
        ),
        (
            "single_input_T2_phase",
            from_mealy(single_input_three_state_witness(), name="bf_single"),
            2,
            (0, 1),
            2,
            50_000,
        ),
        (
            "bit_equal_T2_constant",
            from_mealy(bit_equal_state_gap_witness(), name="bf_bitequal"),
            2,
            constant_clock_word(2),
            4,
            400_000,
        ),
        (
            "bit_equal_T2_phase",
            from_mealy(bit_equal_state_gap_witness(), name="bf_bitequal"),
            2,
            (0, 1),
            2,
            400_000,
        ),
        (
            "ca_r51_w1_pair_T2_constant",
            from_mealy(open_ca_block(51, 1, "pair", (0,)), name="bf_ca51"),
            2,
            constant_clock_word(2),
            2,
            200_000,
        ),
        (
            "ca_r51_w1_pair_T2_phase",
            from_mealy(open_ca_block(51, 1, "pair", (0,)), name="bf_ca51"),
            2,
            (0, 1),
            1,
            200_000,
        ),
        (
            "ca_r255_w2_pair_T3_init01_constant",
            from_mealy(open_ca_block(255, 2, "pair", (0, 1)), name="bf_ca255"),
            3,
            constant_clock_word(3),
            1,
            200_000,
        ),
    ]
    out = {}
    for name, source, horizon, word, max_states, cap in cases:
        out[name] = brute_force_min_clocked(
            source, horizon, word, max_states, max_machines=cap
        )
    return out


def _protocol_words_for(horizon: int, name: str) -> tuple[tuple[int, ...], ...] | None:
    if horizon <= 5:
        return None  # exhaustive over restricted-growth clock words
    if horizon == 8 and name.startswith("chain_family_T8"):
        return SELECTED_WORDS_T8
    raise ValueError(f"no bounded protocol word selection for {name} horizon {horizon}")


def build_results() -> dict[str, Any]:
    witnesses: dict[str, Any] = {}
    for name, source, horizon, meta in round6_catalog():
        entry = analyze_witness(
            source,
            horizon,
            protocol_words=_protocol_words_for(horizon, name),
            max_nodes=500_000,
            include_records=True,
        )
        entry["metadata"] = meta
        witnesses[name] = entry
    ca_witnesses: dict[str, Any] = {}
    for name, source, horizon, meta in open_ca_blocks():
        entry = analyze_witness(
            source,
            horizon,
            protocol_words=None,  # exhaustive over canonical words (T <= 3)
            max_nodes=500_000,
            include_records=True,
        )
        entry["metadata"] = {k: v for k, v in meta.items() if k != "mealy"}
        ca_witnesses[name] = entry
    brute = _brute_force_certificates()
    # Check brute-force results against the exact solver results above.
    expected_brute = {
        "toggle_T2_constant": (2, 2),
        "toggle_T2_phase": (1, 2),
        "chain_T3_constant": (3, 3),
        "chain_T3_two_symbol": (1, 2),
        "branch_T2_constant": (3, 6),
        "branch_T2_phase": (2, 6),
        "single_input_T2_constant": (3, 3),
        "single_input_T2_phase": (2, 4),
        "bit_equal_T2_constant": (4, 4),
        "bit_equal_T2_phase": None,
        "ca_r51_w1_pair_T2_constant": (2, 8),
        "ca_r51_w1_pair_T2_phase": (1, 8),
        "ca_r255_w2_pair_T3_init01_constant": None,
    }
    for name, expected in expected_brute.items():
        if expected is None:
            assert brute[name]["min_states"] is None and not brute[name]["bounded"], (
                f"expected no valid candidate in bounded brute force for {name}: {brute[name]}"
            )
            continue
        assert (
            brute[name]["min_states"] == expected[0]
            and brute[name]["min_entries"] == expected[1]
            and not brute[name]["bounded"]
        ), f"brute-force certificate mismatch for {name}: {brute[name]}"

    scans = {
        "open_ca_blocks_w1_T234_w2_T23": scan_open_ca_blocks(),
        "ring_ca_blocks_N12_T23": scan_ring_ca_blocks(),
        "two_state_all_clock_protocols_T2": model_separation_scan_two_state(),
        "two_state_all_clock_protocols_T3": model_separation_scan_two_state(horizon=3),
    }
    composition = composition_report()
    feedback = feedback_report()

    checks = {
        "witness_round6_cross_checks_ok": all(
            e["round6_cross_check"]["constant_matches_round6"]
            and e["round6_cross_check"]["layered_matches_round6"]
            for e in witnesses.values()
        ),
        "witness_recovery_checks_ok": all(
            all(e["recovery_checks"].values()) for e in witnesses.values()
        ),
        "ca_witness_round6_cross_checks_ok": all(
            e["round6_cross_check"]["constant_matches_round6"]
            and e["round6_cross_check"]["layered_matches_round6"]
            for e in ca_witnesses.values()
        ),
        "ca_witness_recovery_checks_ok": all(
            all(e["recovery_checks"].values()) for e in ca_witnesses.values()
        ),
        "all_protocol_searches_complete": all(
            e["protocol_scan"]["all_searches_complete"]
            for e in list(witnesses.values()) + list(ca_witnesses.values())
        ),
        "open_ca_phase_recovery_complete": (
            scans["open_ca_blocks_w1_T234_w2_T23"]["phase_recovery_checks"][
                "gap_rows_checked"
            ]
            == scans["open_ca_blocks_w1_T234_w2_T23"]["gap_count"]
            and scans["open_ca_blocks_w1_T234_w2_T23"]["phase_recovery_checks"][
                "phase_state_count_equals_q"
            ]
            == scans["open_ca_blocks_w1_T234_w2_T23"]["gap_count"]
            and scans["open_ca_blocks_w1_T234_w2_T23"]["phase_recovery_checks"][
                "phase_entries_equal_layered"
            ]
            == scans["open_ca_blocks_w1_T234_w2_T23"]["gap_count"]
            and scans["open_ca_blocks_w1_T234_w2_T23"]["phase_recovery_checks"][
                "phase_verification_valid"
            ]
            == scans["open_ca_blocks_w1_T234_w2_T23"]["gap_count"]
        ),
        "ring_ca_no_gap": scans["ring_ca_blocks_N12_T23"]["gap_count"] == 0,
        "two_state_T2_scan_ok": (
            scans["two_state_all_clock_protocols_T2"]["counts"]["bounds_ok"]
            == scans["two_state_all_clock_protocols_T2"]["counts"]["declarations"]
            and scans["two_state_all_clock_protocols_T2"]["counts"][
                "constant_matches_round6"
            ]
            == scans["two_state_all_clock_protocols_T2"]["counts"]["declarations"]
            and scans["two_state_all_clock_protocols_T2"]["counts"][
                "phase_entries_eq_layered"
            ]
            == scans["two_state_all_clock_protocols_T2"]["counts"]["declarations"]
            and scans["two_state_all_clock_protocols_T2"]["counts"][
                "phase_entries_lt_layered"
            ]
            == 0
        ),
        "two_state_T3_scan_ok": (
            scans["two_state_all_clock_protocols_T3"]["counts"]["bounds_ok"]
            == scans["two_state_all_clock_protocols_T3"]["counts"]["declarations"]
            and scans["two_state_all_clock_protocols_T3"]["counts"][
                "constant_matches_round6"
            ]
            == scans["two_state_all_clock_protocols_T3"]["counts"]["declarations"]
            and scans["two_state_all_clock_protocols_T3"]["counts"][
                "phase_entries_eq_layered"
            ]
            == scans["two_state_all_clock_protocols_T3"]["counts"]["declarations"]
        ),
        "composition_checks_ok": all(
            case["mismatches"] == 0 and case["quiescent_preserved"]
            for case in composition["constant_clock_cases"]
        )
        and composition["clocked_cascade"]["trace_mismatches"] == 0
        and composition["clocked_cascade"]["product_bound_holds"]
        and composition["clocked_cascade"]["left_recovery_valid"]
        and composition["clocked_cascade"]["right_recovery_valid"],
        "feedback_checks_ok": (
            feedback["probe"]["trace_mismatches"] == 0
            and feedback["stateful_feedback"]["trace_matches"]
            and feedback["quiescence"]["coupled_declared_quiescent"]
            == feedback["quiescence"]["coupled_all_quiescent"]
            and feedback["feedback_costs"]["no_clock_valid"]
            and feedback["clocked_feedback"]["trace_mismatches"] == 0
            and feedback["clocked_feedback"]["region_recovery_valid"]
        ),
    }

    results = {
        "lane": "round7-lane2-interface-clockfree-models",
        "round": 7,
        "model": {
            "region": "finite deterministic interactive transducer (S,A,C,B,delta,lambda,S0,Q)",
            "no_clock": "singleton dummy clock alphabet (0,), zero clock information",
            "explicit_clock": "declared clock alphabet C and clock word c_0..c_{T-1}; used-entry and full-table program conventions",
            "free_clock_baseline": "Round-3 layered residual transducer: q_t classes, persistent bits ceil(log2 max q_t), sum_t q_t |A| entries, zero clock charge",
            "quiescence": "absorbing input-insensitive states with constant output across all (data,clock) events; declared Q subset of intrinsic quiescent states",
            "composition": "cascade with shared clock port; left outputs feed right data inputs; initial product; quiescence preserved on Q_left x Q_right",
            "feedback": "deterministic environment emits (data,clock) from external input, observes region output, updates state; coupled system on external input alphabet",
            "search_bounds": {
                "clock_word_enumeration": "all restricted-growth words length T for T<=5; selected 5 words for chain T=8",
                "solver_node_budget": 500_000,
                "ca_scan_declarations": {
                    k: v["declarations"] for k, v in scans.items() if "declarations" in v
                },
            },
        },
        "witnesses_round6": witnesses,
        "witnesses_ca_blocks": ca_witnesses,
        "brute_force_certificates": brute,
        "bounded_scans": scans,
        "composition": composition,
        "feedback": feedback,
        "checks": checks,
    }
    return results


def main() -> None:
    results = build_results()
    data = json.dumps(results, indent=2, sort_keys=True).encode()
    results_path = LANE_DIR / "results.json"
    results_path.write_bytes(data)
    source_files = ["core.py", "witnesses.py", "analysis.py", "run_all.py"]
    manifest = {
        "lane": "round7-lane2-interface-clockfree-models",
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
