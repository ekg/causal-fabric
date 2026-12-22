"""Bounded deterministic driver for Round 6 lane 3.

Reproduction from the repository root:

    python3 -m experiments.round6_predictors.run_all

Writes ``experiments/round6_predictors/results.json``.  Every computation is
exact integer/table arithmetic; there is no randomness, floating point, SVD, or
unbounded search.  The largest enumeration is all n<=4 unary machines crossed
with two total observation maps (32,768 instances at n=4).
"""

from __future__ import annotations

import json
from itertools import product
from pathlib import Path
from typing import Any

from experiments.context4_partial.semantics import MealyMachine, PartialObservationContext

from experiments.r5b_predictors.core import cost_summary

from .bounds import (
    chain_query_evidence,
    exact_minimax_full_n2,
    exact_minimax_unary,
    index_family_evidence,
    unary_chain_query_evidence,
)
from .core import unary_summary
from .fixtures import (
    affine_nonzero_initial_linear_evidence,
    unary_dc_counterexample,
    unary_hidden_input_cquot_pair,
    unary_positive_examples,
)

RESULTS_PATH = Path(__file__).resolve().parent / "results.json"


def check_unary_theorem_exhaustive(max_n: int = 4) -> list[dict[str, Any]]:
    """Exhaust all n-state unary binary-output machines for n=1..max_n.

    Observation maps: identity (injective, no DC) and constant (non-injective,
    no DC).  These cover all total observation maps on a binary raw output
    alphabet up to label renaming.  Initial state ranges over all states.
    """
    obs_maps = [
        ("identity", {0: 0, 1: 1}),
        ("constant", {0: "A", 1: "A"}),
    ]
    report = []
    for n in range(1, max_n + 1):
        total = 0
        arb_mismatches = 0
        quot_mismatches = 0
        max_trajectory_states = 0
        max_summary_bits = 0
        for transitions in product(range(n), repeat=n):
            for outputs in product((0, 1), repeat=n):
                for initial in range(n):
                    for _map_name, obs_map in obs_maps:
                        region = MealyMachine(
                            name="R_unary_exhaustive",
                            states=tuple(range(n)),
                            inputs=("a",),
                            outputs=(0, 1),
                            transition={
                                (s, "a"): transitions[s] for s in range(n)
                            },
                            output={(s, "a"): outputs[s] for s in range(n)},
                            initial=(initial,),
                        )
                        ctx = PartialObservationContext(
                            name="E_unary_exhaustive",
                            allowed_inputs=("a",),
                            observation_map=dict(obs_map),
                        )
                        summary = unary_summary(region, ctx)
                        exact = cost_summary(region, ctx)
                        total += 1
                        max_trajectory_states = max(
                            max_trajectory_states, summary["trajectory_states"]
                        )
                        max_summary_bits = max(
                            max_summary_bits, summary["summary_bits"]
                        )
                        if (
                            summary["predicted_c_arb_states"]
                            != exact["c_arb_states"]
                            or summary["predicted_c_arb_bits"]
                            != exact["c_arb_bits"]
                        ):
                            arb_mismatches += 1
                        if (
                            summary["predicted_c_quot_states"]
                            != exact["c_quot_states"]
                            or summary["predicted_c_quot_bits"]
                            != exact["c_quot_bits"]
                        ):
                            quot_mismatches += 1
        report.append(
            {
                "n": n,
                "instances": total,
                "c_arb_mismatches": arb_mismatches,
                "c_quot_mismatches": quot_mismatches,
                "max_trajectory_states": max_trajectory_states,
                "max_summary_bits": max_summary_bits,
                "trajectory_states_le_n": max_trajectory_states <= n,
                "query_upper_bound_2n": 2 * n,
            }
        )
    return report


def build_results() -> dict[str, Any]:
    unary_exhaustive = check_unary_theorem_exhaustive(max_n=4)
    unary_examples = unary_positive_examples()
    full_chain = [chain_query_evidence(n) for n in range(2, 8)]
    unary_chain = [unary_chain_query_evidence(n) for n in range(2, 8)]
    minimax = {
        "full_binary_n2_exact_queries": exact_minimax_full_n2(),
        "unary_binary_n2_exact_queries": exact_minimax_unary(2),
        "unary_binary_n3_exact_queries": exact_minimax_unary(3),
    }
    index_family = [index_family_evidence(k) for k in range(1, 5)]
    boundaries = {
        "unary_dc": unary_dc_counterexample(),
        "unary_hidden_input_cquot_pair": unary_hidden_input_cquot_pair(),
        "affine_nonzero_initial_linear": affine_nonzero_initial_linear_evidence(),
    }
    return {
        "lane": "round6-l3-compact-predictors",
        "model": {
            "region": "total deterministic Mealy machine",
            "context": "one-state open-loop partial-observation context (allowed_inputs, mu), unbounded horizon",
            "costs": "C_arb (arbitrary total deterministic replacement) and C_quot (coarsest full-interface Mealy quotient represented on active-reachable states); bits=ceil(log2 states)",
            "arithmetic": "exact integer/table computations; no floating point or sampling",
        },
        "definitions_of_cheap": {
            "size_cheap": "summary has s(n) bits; centrally with full access ceil(log2 n) bits always suffices, so nontrivial size lower bounds are one-sided/distributed (see one_way_communication)",
            "query_cheap": "deterministic oracle algorithm on transition/output table entries with q(n) queries",
            "one_way_cheap": "summary of one party's part sent to a predictor who also sees the other party's part",
            "horizon_cheap": "bounded observed-prefix/simulation horizon (delay no-go inherited from Round 5B)",
            "time_cheap": "polynomial time in explicit table size; no DC is polynomial, free-DC cover is NP-hard (inherited)",
        },
        "unary_theorem": {
            "exhaustive": unary_exhaustive,
            "examples": unary_examples,
            "summary_bits_formula": "2*ceil(log2(n+1)) bits for two integers p in [0,n], q in [1,n]",
            "query_algorithm_upper_bound": "2n table-entry queries to follow the trajectory and detect the state repeat",
        },
        "query_lower_bound": {
            "full_observation_chain": full_chain,
            "unary_chain": unary_chain,
            "exact_minimax": minimax,
            "proved_bounds": {
                "general_n": "n <= Q(n) <= 4n table-entry queries (both C_arb and C_quot); no sublinear-query exact predictor",
                "unary_n": "n <= Q_unary(n) <= 2n table-entry queries for C_arb",
                "n2_exact": "full binary Q(2)=6; unary Q_unary(2)=3, Q_unary(3)=6 (exact minimax by exhaustive decision-tree DP)",
            },
        },
        "one_way_communication": {
            "index_family": index_family,
            "proved": "deterministic one-way Alice->Bob complexity of exact C_arb or C_quot prediction on the INDEX family is exactly k=n-1 bits; direction Bob->Alice is only ceil(log2 k) bits",
        },
        "boundaries": boundaries,
    }


def main() -> None:
    results = build_results()
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    RESULTS_PATH.write_text(text, encoding="utf-8")
    print(f"wrote {RESULTS_PATH} ({len(text)} bytes)")


if __name__ == "__main__":
    main()
