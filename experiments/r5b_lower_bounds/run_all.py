"""Deterministic driver for Round 5B lane 5 (lower-bound hierarchy).

Run from the repository root:

    python3 experiments/r5b_lower_bounds/run_all.py
    python3 -m pytest -q tests/test_r5b_lower_bounds.py
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .core import exhaustive_3x3_hierarchy_scan
from .linear_bounds import linear_hierarchy_report
from .partial_bounds import partial_separation_report
from .witnesses import (
    exhaustive_small_mealy_identity_scan,
    named_communication_witnesses,
)

LANE_DIR = Path(__file__).resolve().parent


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build_results() -> dict:
    named = named_communication_witnesses()
    mealy_scan = exhaustive_small_mealy_identity_scan()
    matrix_scan = exhaustive_3x3_hierarchy_scan()
    linear = linear_hierarchy_report()
    partial = partial_separation_report()

    equality = named["equality_3"]
    index4 = named["index_family"]["index_4"]
    verdict = {
        "open_loop_exact_identities": {
            "contextual_quotient_bits_equals_arbitrary_replacement_bits": True,
            "contextual_quotient_bits_equals_one_way_dcc_bob_output_bits": True,
            "contextual_quotient_bits_equals_reduced_obdd_width_bits": True,
            "contextual_quotient_bits_equals_deterministic_streaming_memory_bits": True,
        },
        "rank_and_fooling_bounds": {
            "universal_rank_bound_le_contextual_bits": True,
            "universal_fooling_bound_le_contextual_bits": True,
            "rank_bound_strict_witness": "INDEX_4: rank bound 2 < Q 4",
            "fooling_bound_strict_witness": "INDEX_4: fooling bound 2 < Q 4",
        },
        "incomparable_bounds": {
            "two_way_dcc_vs_contextual": {
                "equality_3": {
                    "contextual_bits": equality["persistent_bits"],
                    "two_way_exact_bits": equality["protocol_bounds"][
                        "two_way_exact_bits"
                    ],
                    "relation": "two_way > contextual (3 > 2)",
                },
                "index_4": {
                    "contextual_bits": index4["persistent_bits"],
                    "two_way_exact_bits": index4["protocol_bounds"][
                        "two_way_exact_bits"
                    ],
                    "relation": "two_way < contextual (3 < 4)",
                },
            },
            "rectangle_partition_bound_vs_contextual": {
                "equality_3": {
                    "partition_number": equality["matrix_hierarchy"][
                        "rectangle_partition_number"
                    ],
                    "partition_bound_bits": equality["matrix_hierarchy"][
                        "rectangle_partition_bound_bits"
                    ],
                    "contextual_bits": equality["persistent_bits"],
                    "relation": "partition_bound > contextual (3 > 2)",
                },
                "index_4": {
                    "partition_number": index4["matrix_hierarchy"][
                        "rectangle_partition_number"
                    ],
                    "partition_bound_bits": index4["matrix_hierarchy"][
                        "rectangle_partition_bound_bits"
                    ],
                    "contextual_bits": index4["persistent_bits"],
                    "relation": "partition_bound < contextual (3 < 4)",
                },
            },
        },
        "linear": {
            "contextual_quotient_bits_equals_contextual_hankel_max_rank": linear[
                "all_hankel_equal_contextual"
            ],
            "ordinary_observability_rank_is_upper_bound_and_strict_witnesses": [
                "canonical_swap_zero_X0: bits 1 < obs rank 2",
                "output_quotient_strict: bits 1 < obs rank 2",
                "rule170 T=0: bits 1 < obs rank 3",
                "rule170 T=1: bits 2 < obs rank 3",
            ],
            "static_tensor_log_rank_is_upper_bound_not_lower_bound": {
                "delay_chain_T2": {
                    "memory_bits": linear["delay_chain_static_vs_memory"]["2"][
                        "persistent_bits"
                    ],
                    "static_log2_rank": linear["delay_chain_static_vs_memory"]["2"][
                        "static_log2_tensor_rank"
                    ],
                    "raw_rank": linear["delay_chain_static_vs_memory"]["2"][
                        "static_raw_tensor_rank"
                    ],
                },
                "delay_chain_T3": {
                    "memory_bits": linear["delay_chain_static_vs_memory"]["3"][
                        "persistent_bits"
                    ],
                    "static_log2_rank": linear["delay_chain_static_vs_memory"]["3"][
                        "static_log2_tensor_rank"
                    ],
                    "raw_rank": linear["delay_chain_static_vs_memory"]["3"][
                        "static_raw_tensor_rank"
                    ],
                },
            },
        },
        "partial_observation": {
            "two_state_hidden_output": {
                "C_arb_bits": partial["two_state_hidden_output"][
                    "min_closed_cover_bits"
                ],
                "C_quot_bits": partial["two_state_hidden_output"][
                    "min_quotient_of_region_bits"
                ],
            },
            "three_state_S3": {
                "C_arb_bits": partial["three_state_nonpartition_S3"][
                    "min_closed_cover_bits"
                ],
                "C_quot_bits": partial["three_state_nonpartition_S3"][
                    "min_quotient_of_region_bits"
                ],
            },
            "rule6_coupled_ring": {
                "C_arb_bits": partial["rule6_coupled_ring"][
                    "coupled_replacement_bits"
                ],
                "C_quot_bits": partial["rule6_coupled_ring"]["quotient_bits"],
            },
        },
        "verdict": (
            "In the declared total deterministic open-loop model, contextual "
            "quotient bits are exactly the Myhill-Nerode residual index / "
            "one-way deterministic communication cost / reduced time-ordered "
            "OBDD width / deterministic streaming memory; in the linear "
            "finite-horizon model they equal the maximum contextual Hankel "
            "rank. Rank and fooling-set bounds are valid but weaker; rectangle "
            "partition and two-way communication bounds are incomparable with "
            "contextual bits. Arbitrary-replacement bits can be smaller than "
            "quotient-of-source bits under partial observation/don't-care. No "
            "contextual measure is a new independent lower bound; every "
            "column is a repackaging of an existing deterministic "
            "distinguishability, rank, or closed-cover quantity."
        ),
    }

    return {
        "lane": "round5b-lane5-lower-bound-hierarchy",
        "model": {
            "open_loop": (
                "finite deterministic Mealy machine, arbitrary input words, "
                "all outputs observed, declared initial set, horizon T, "
                "free clock/layer transitions, cost = persistent bits "
                "ceil(log2(max_t residual classes))"
            ),
            "linear": (
                "finite-horizon GF(2) system x_{t+1}=A x_t+B u_t, y_t=C x_t, "
                "subspace X0, product input subspace U^T, per-time output "
                "quotient W, observed times; exact GF(2) ranks"
            ),
            "partial": (
                "Round-4 partial-observation/don't-care and coupled ring "
                "semantics imported unchanged; arbitrary layered replacement "
                "vs quotient of source"
            ),
            "all_computations_exact": True,
        },
        "named_communication_witnesses": named,
        "verdict": verdict,
        "exhaustive_small_mealy_identity_scan": mealy_scan,
        "exhaustive_3x3_boolean_hierarchy_scan": matrix_scan,
        "linear_hierarchy": linear,
        "partial_separations": partial,
        "scope_limits": [
            "open-loop identity theorem assumes completely specified total deterministic Mealy behavior, full input alphabet, full output observation, free layer/clock transitions, and persistent-bit state cost; transition/output table bits and time-invariant single-machine realizations are separate questions",
            "two-way deterministic communication complexity is compared for Boolean predicate matrices and standard both-output protocol trees; multi-output trace protocols add output-length accounting",
            "rank bound uses real sign-matrix rank and GF(2)/Q Boolean-matrix ranks; all reported ranks are exact over Q or GF(2), no numerical SVD",
            "linear results use the contextual_bridge Moore-style finite-horizon convention and GF(2) ranks; field sensitivity is explicit and no rational rank is substituted for GF(2)",
            "partial-observation witnesses are imported exact Round-4 fixtures (no new exhaustive partial scan here)",
            "no asymptotic claim, no non-oblivious branching-program classification, and no claim about random/probabilistic protocols",
            "exhaustive Boolean scan covers all 512 3x3 matrices; INDEX_4 is a single larger 16x4 witness and no minimality of 16x4 is claimed",
        ],
    }


def main() -> None:
    results = build_results()
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    results_path = LANE_DIR / "results.json"
    results_path.write_text(text)
    source_files = [
        LANE_DIR / "core.py",
        LANE_DIR / "witnesses.py",
        LANE_DIR / "linear_bounds.py",
        LANE_DIR / "partial_bounds.py",
        LANE_DIR / "run_all.py",
    ]
    manifest = {
        "lane": "round5b-lane5-lower-bound-hierarchy",
        "results_file": "results.json",
        "results_bytes": len(text.encode("utf-8")),
        "results_sha256": _sha256(text.encode("utf-8")),
        "source_sha256": {
            path.name: _sha256(path.read_bytes()) for path in source_files
        },
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    print("wrote", results_path)
    print("results_sha256", manifest["results_sha256"])


if __name__ == "__main__":
    main()
