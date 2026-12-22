"""Deterministic driver for lane 9: cross-model contextual bridge.

Run from repository root:
    python3 experiments/contextual_bridge/run_experiments.py

Writes experiments/contextual_bridge/results.json.  All computations are exact
GF(2) / integer rational arithmetic; no randomness, floating point, or SVD.
"""

from __future__ import annotations

import json
import platform
import sys
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.contextual_bridge.counterexamples import (
    extra_observation_feedback_counterexample,
    nonlinear_feedback_counterexample,
    nonlinear_output_counterexample,
    nonsubspace_input_counterexample,
    output_feedback_invariance_report,
    rule110_counterexample,
    state_feedback_counterexample,
)
from experiments.contextual_bridge.fixtures import (
    linear_fixture_report,
    nonlinear_fixture_report,
    static_tensor_fixture_report,
    zero_init_fixture_report,
)
from experiments.contextual_bridge.linear_bridge import (
    compare_linear_quotient_and_rank,
    contextual_hankel_matrix,
    contextual_rank_profile,
    full_observability_rows,
    ordinary_observability_rank,
    reachable_restriction_report,
)
from experiments.contextual_bridge.tensor_bridge import (
    bell_state_local_replacement_counterexample,
    delay_chain_static_vs_memory,
    exhaustive_min_replacement_rank,
    graph_tensor_flattening_matrix,
    unconstrained_replacement_lift,
    w_state_cp_rank_report,
)
from experiments.observability.gf2 import rank
from experiments.observability.linear import LINEAR_RULES, ca_matrix

I3 = [1, 2, 4]


def _compact_compare(comp: dict) -> dict:
    return {
        "contextual_ranks": [
            layer["contextual_rank"] for layer in comp["profile"]["layers"]
        ],
        "class_counts": comp["quotient"]["class_counts"],
        "reachable_difference_dims": [
            layer["reachable_difference_dim"] for layer in comp["profile"]["layers"]
        ],
        "persistent_bits": comp["quotient"]["persistent_bits"],
        "expected_class_counts": comp["expected_class_counts"],
        "counts_match": comp["counts_match"],
        "bits_match": comp["bits_match"],
        "affine_coset_partition": comp["affine_coset_partition"],
        "transitions_well_defined": comp["transitions_well_defined"],
        "all_ok": comp["all_ok"],
    }


def linear_finite_quotient_scan() -> dict:
    cases: List[dict] = []

    def add(
        name: str,
        a_rows,
        b_cols,
        c_rows,
        T: int,
        x0_basis=None,
        u_basis=None,
        w_rows=None,
        observed_times=None,
    ):
        comp = compare_linear_quotient_and_rank(
            a_rows,
            b_cols,
            c_rows,
            T,
            x0_basis=x0_basis,
            u_basis=u_basis,
            w_rows=w_rows,
            observed_times=observed_times,
        )
        entry = {"name": name, "T": T, "n": len(a_rows)}
        entry.update(_compact_compare(comp))
        cases.append(entry)

    # Canonical linear fixtures.
    add(
        "fixture_swap_x0_full",
        [0b10, 0b01],
        [0b01],
        [0b01],
        2,
    )
    add(
        "fixture_swap_x0_zero",
        [0b10, 0b01],
        [0b01],
        [0b01],
        2,
        x0_basis=[],
    )
    # Delay chain.
    add("delay_chain_T2_zero", [0], [1], [1], 2, x0_basis=[])
    # Control/identity examples.
    add("identity_control_x0_e1", [1, 2], [1], [1, 2], 1, x0_basis=[2])
    add("identity_control_x0_full_W_out0", [1, 2], [1], [1, 2], 1, w_rows=[1])
    # Linear CA rules n=3, full sensor C=I and single sensor C=e0.
    for rule in LINEAR_RULES:
        a_rows = ca_matrix(rule, 3)
        add(
            f"ca_rule{rule}_n3_CI_T2",
            a_rows,
            [],
            I3,
            2,
            x0_basis=None,
            u_basis=[],
            w_rows=None,
            observed_times=None,
        )
        add(
            f"ca_rule{rule}_n3_cell0_T2",
            a_rows,
            [],
            [1],
            2,
            x0_basis=None,
            u_basis=[],
            w_rows=None,
            observed_times=None,
        )
    # A few n=4 linear CA cases.
    for rule in (90, 150, 170, 204):
        a_rows = ca_matrix(rule, 4)
        add(
            f"ca_rule{rule}_n4_cell0_T3",
            a_rows,
            [],
            [1],
            3,
            x0_basis=None,
            u_basis=[],
            w_rows=None,
            observed_times=None,
        )
    return {
        "cases": cases,
        "all_ok": all(c["all_ok"] for c in cases),
        "num_cases": len(cases),
    }


def ordinary_observability_section() -> dict:
    # Horizon sweep for shift rule 170, n=3, sensor at cell 0.
    a170 = ca_matrix(170, 3)
    rule170_horizons = []
    for T in range(3):
        prof = contextual_rank_profile(
            a170,
            [],
            [1],
            T,
            x0_basis=None,
            u_basis=[],
            w_rows=None,
            observed_times=None,
        )
        rule170_horizons.append(
            {
                "T": T,
                "contextual_ranks": [
                    layer["contextual_rank"] for layer in prof["layers"]
                ],
                "layer0_rank": prof["layers"][0]["contextual_rank"],
                "persistent_bits": prof["persistent_bits"],
                "ordinary_observability_rank": ordinary_observability_rank(
                    a170, [1]
                ),
                "full_horizon_observability_rank": rank(
                    full_observability_rows(a170, [1], T)
                ),
            }
        )

    # All linear rules n=3, single sensor e0: layer0 rank vs ordinary rank at T=2.
    rule_scan = []
    for rule in LINEAR_RULES:
        a_rows = ca_matrix(rule, 3)
        prof = contextual_rank_profile(
            a_rows, [], [1], 2, x0_basis=None, u_basis=[], w_rows=None, observed_times=None
        )
        comp = compare_linear_quotient_and_rank(
            a_rows, [], [1], 2, x0_basis=None, u_basis=[], w_rows=None, observed_times=None
        )
        obs_rank = ordinary_observability_rank(a_rows, [1])
        rule_scan.append(
            {
                "rule": rule,
                "contextual_layer0_rank": prof["layers"][0]["contextual_rank"],
                "persistent_bits": prof["persistent_bits"],
                "ordinary_observability_rank": obs_rank,
                "finite_quotient_all_ok": comp["all_ok"],
            }
        )

    # Output quotient W killing an observable direction: A=I, C=I, W selects y0.
    identity = [1, 2]
    w_full = compare_linear_quotient_and_rank(
        identity, [], identity, 1, w_rows=[1, 2], observed_times=(0, 1)
    )
    w_kill = compare_linear_quotient_and_rank(
        identity, [], identity, 1, w_rows=[1], observed_times=(0, 1)
    )
    # Time-slice quotient: A=I, C=I, only y0 observed (drops y1).
    time_kill = compare_linear_quotient_and_rank(
        identity, [], identity, 1, w_rows=[1, 2], observed_times=(0,)
    )
    w_example = {
        "ordinary_observability_rank": ordinary_observability_rank(identity, identity),
        "full_W_ranks": [
            layer["contextual_rank"] for layer in w_full["profile"]["layers"]
        ],
        "full_W_persistent_bits": w_full["profile"]["persistent_bits"],
        "quotient_W_select_y0_ranks": [
            layer["contextual_rank"] for layer in w_kill["profile"]["layers"]
        ],
        "quotient_W_select_y0_persistent_bits": w_kill["profile"]["persistent_bits"],
        "time_slice_y0_only_ranks": [
            layer["contextual_rank"] for layer in time_kill["profile"]["layers"]
        ],
        "time_slice_y0_only_persistent_bits": time_kill["profile"]["persistent_bits"],
    }

    return {
        "rule170_horizon_sweep": rule170_horizons,
        "linear_rules_n3_sensor0_horizon2": rule_scan,
        "all_layer0_equal_ordinary_at_horizon2": all(
            r["contextual_layer0_rank"] == r["ordinary_observability_rank"]
            and r["finite_quotient_all_ok"]
            for r in rule_scan
        ),
        "output_quotient_example": w_example,
    }


def reachability_restriction_section() -> dict:
    cases = [
        {
            "name": "initial_e1_unreachable_observed_fails",
            "report": reachable_restriction_report(
                [1, 2], [1], [1, 2], 1, x0_basis=[2], u_basis=None
            ),
        },
        {
            "name": "initial_e1_unobservable_reachable_suffices",
            "report": reachable_restriction_report(
                [1, 2], [1], [1], 1, x0_basis=[2], u_basis=None
            ),
        },
        {
            "name": "full_X0_and_full_control_layer0_differs_persistent_equal",
            "report": reachable_restriction_report(
                [1, 2], [1, 2], [1, 2], 1, x0_basis=None, u_basis=None
            ),
        },
        {
            "name": "nilpotent_A_initial_effect_fades",
            "report": reachable_restriction_report(
                [0, 0], [1], [1, 2], 1, x0_basis=[2], u_basis=None
            ),
        },
    ]
    return {
        "cases": cases,
        "all_conditions_consistent": all(
            case["report"]["restriction_preserves_every_layer"]
            == all(
                layer["rank_full"] == layer["rank_reachable_only"]
                for layer in case["report"]["layers"]
            )
            for case in cases
        ),
    }


def input_subspace_section() -> dict:
    identity = [1, 2]
    # Initial subspace X0=span(e1), observe full state, T=1.
    by_u = {}
    for label, ub in (("full_U", None), ("zero_U", [])):
        prof = contextual_rank_profile(
            identity,
            [1],
            identity,
            1,
            x0_basis=[2],
            u_basis=ub,
            w_rows=None,
            observed_times=(0, 1),
        )
        hankel = contextual_hankel_matrix(
            identity,
            [1],
            identity,
            1,
            t_cut=1,
            x0_basis=[],
            u_basis=ub,
            w_rows=None,
            observed_times=(0, 1),
        )
        by_u[label] = {
            "contextual_ranks": [
                layer["contextual_rank"] for layer in prof["layers"]
            ],
            "layer0_rank": prof["layers"][0]["contextual_rank"],
            "persistent_bits": prof["persistent_bits"],
            "reachable_difference_dims": [
                layer["reachable_difference_dim"] for layer in prof["layers"]
            ],
            "zero_init_hankel_rank_at_cut1": hankel["rank"],
        }
    # Same system with fixed zero initial state.
    zero_init = {}
    for label, ub in (("full_U", None), ("zero_U", [])):
        prof = contextual_rank_profile(
            identity,
            [1],
            [1],
            1,
            x0_basis=[],
            u_basis=ub,
            w_rows=None,
            observed_times=(0, 1),
        )
        hankel = contextual_hankel_matrix(
            identity,
            [1],
            [1],
            1,
            t_cut=1,
            x0_basis=[],
            u_basis=ub,
            w_rows=None,
            observed_times=(0, 1),
        )
        zero_init[label] = {
            "contextual_ranks": [
                layer["contextual_rank"] for layer in prof["layers"]
            ],
            "persistent_bits": prof["persistent_bits"],
            "hankel_rank_at_cut1": hankel["rank"],
        }
    return {
        "x0_span_e1_full_observation": by_u,
        "initial_layer0_independent_of_U": (
            by_u["full_U"]["layer0_rank"] == by_u["zero_U"]["layer0_rank"]
        ),
        "reachable_memory_depends_on_U": (
            by_u["full_U"]["persistent_bits"] > by_u["zero_U"]["persistent_bits"]
        ),
        "zero_init_full_observation": zero_init,
        "zero_init_hankel_depends_on_U": (
            zero_init["full_U"]["hankel_rank_at_cut1"]
            > zero_init["zero_U"]["hankel_rank_at_cut1"]
        ),
    }


def nonlinear_section() -> dict:
    return {
        "examples": [
            nonlinear_output_counterexample(),
            rule110_counterexample(),
            nonsubspace_input_counterexample(),
        ]
    }


def feedback_section() -> dict:
    return {
        "output_feedback_invariance": output_feedback_invariance_report(),
        "state_feedback_merges": state_feedback_counterexample(),
        "extra_observation_feedback_splits": extra_observation_feedback_counterexample(),
        "nonlinear_feedback_three_classes": nonlinear_feedback_counterexample(),
    }


def tensor_section() -> dict:
    # Static contextual rank cases.
    static_cases_specs = [
        ("swap_U_e0_W_full", [0b10, 0b01], [0b01], [0b01, 0b10]),
        ("swap_U_e0_W_out0", [0b10, 0b01], [0b01], [0b01]),
        ("3x3_dim2_U_W_full", [0b011, 0b101, 0b110], [0b001, 0b010], [1, 2, 4]),
        ("zero_map", [0, 0], [0b01, 0b10], [1, 2]),
    ]
    static_cases = []
    for name, m_rows, u_basis, w_rows in static_cases_specs:
        flat = graph_tensor_flattening_matrix(m_rows, u_basis, w_rows)
        static_cases.append(
            {
                "name": name,
                "r": flat["r"],
                "rank_over_Q": flat["rank_over_Q"],
                "expected_rank_over_Q": flat["expected_rank_over_Q"],
                "rank_formula_holds": flat["rank_formula_holds"],
                "q_obs": flat["q_obs"],
                "num_rows": len(flat["matrix"]),
            }
        )

    # CA one-step graph tensor vs single/multi-time contextual quotient.
    ca_cases = []
    for rule in LINEAR_RULES:
        a_rows = ca_matrix(rule, 3)
        flat = graph_tensor_flattening_matrix(a_rows, I3, I3)
        single = compare_linear_quotient_and_rank(
            a_rows,
            [],
            I3,
            1,
            x0_basis=None,
            u_basis=[],
            w_rows=None,
            observed_times=(1,),
        )
        multi = compare_linear_quotient_and_rank(
            a_rows,
            [],
            I3,
            1,
            x0_basis=None,
            u_basis=[],
            w_rows=None,
            observed_times=(0, 1),
        )
        ca_cases.append(
            {
                "rule": rule,
                "static_log2_rank": flat["r"],
                "static_raw_rank_Q": flat["rank_over_Q"],
                "static_rank_formula_holds": flat["rank_formula_holds"],
                "single_final_time_contextual_ranks": [
                    layer["contextual_rank"] for layer in single["profile"]["layers"]
                ],
                "single_final_time_persistent_bits": single["profile"]["persistent_bits"],
                "single_time_matches_static_log_rank": (
                    single["profile"]["persistent_bits"] == flat["r"]
                ),
                "multi_time_contextual_ranks": [
                    layer["contextual_rank"] for layer in multi["profile"]["layers"]
                ],
                "multi_time_persistent_bits": multi["profile"]["persistent_bits"],
                "multi_time_strictly_larger": multi["profile"]["persistent_bits"]
                > flat["r"],
                "finite_quotients_all_ok": single["all_ok"] and multi["all_ok"],
            }
        )

    # Unconstrained replacement min-rank examples.
    replacement_examples = []
    replacement_specs = [
        ("identity_2x2_U_e0_W_full", [0b01, 0b10], [0b01], [0b01, 0b10], 2, 2),
        ("rank1_row_U_full_W_out0", [0b11, 0b00], [0b01, 0b10], [0b01], 2, 2),
        ("zero_U", [0b10, 0b01], [], [0b01, 0b10], 2, 2),
    ]
    for name, m_rows, u_basis, w_rows, p, q in replacement_specs:
        lift = unconstrained_replacement_lift(m_rows, u_basis, w_rows, p=p)
        exh = exhaustive_min_replacement_rank(m_rows, u_basis, w_rows, p=p, q=q)
        replacement_examples.append(
            {
                "name": name,
                "r": lift["r"],
                "lift_rank": lift["rank_S"],
                "lift_attains_lower_bound": lift["attains_lower_bound"],
                "equal_on_U_after_W": lift["equality_on_U_after_W"],
                "exhaustive_min_rank": exh["min_rank"],
                "matrices_checked": exh["matrices_checked"],
                "min_rank_matches_r": exh["min_rank"] == lift["r"],
            }
        )

    return {
        "static_contextual_rank_cases": static_cases,
        "all_static_rank_formulas_hold": all(
            c["rank_formula_holds"] for c in static_cases
        ),
        "ca_single_vs_multi_time": ca_cases,
        "all_ca_single_time_match": all(
            c["single_time_matches_static_log_rank"] for c in ca_cases
        ),
        "delay_chain": [
            delay_chain_static_vs_memory(2),
            delay_chain_static_vs_memory(3),
        ],
        "unconstrained_replacement_examples": replacement_examples,
        "all_replacement_min_ranks_match": all(
            e["min_rank_matches_r"]
            and e["lift_attains_lower_bound"]
            and e["equal_on_U_after_W"]
            for e in replacement_examples
        ),
        "bell_local_replacement": bell_state_local_replacement_counterexample(),
        "w_state_cp_rank": w_state_cp_rank_report(),
    }


def summary_section(result: dict) -> dict:
    lin = result["linear_finite_quotient_scan"]
    obs = result["ordinary_observability_section"]
    reach = result["reachability_restriction_section"]
    inp = result["input_subspace_section"]
    tensor = result["tensor_section"]
    fixtures = result["fixtures"]
    feedback = result["feedback_section"]
    nonlinear = result["nonlinear_section"]
    return {
        "fixtures_all_match": all(
            fixtures[k]["matches_expected"] for k in fixtures
        ),
        "linear_finite_quotient_cases": lin["num_cases"],
        "linear_finite_quotient_all_ok": lin["all_ok"],
        "ordinary_all_layer0_equal_at_horizon2": obs[
            "all_layer0_equal_ordinary_at_horizon2"
        ],
        "reachability_conditions_consistent": reach[
            "all_conditions_consistent"
        ],
        "input_subspace_initial_independent": inp[
            "initial_layer0_independent_of_U"
        ],
        "input_subspace_reachable_depends": inp["reachable_memory_depends_on_U"],
        "output_feedback_all_policies_match_open_loop": feedback[
            "output_feedback_invariance"
        ]["all_match_open_loop"],
        "state_feedback_strictly_merges": feedback["state_feedback_merges"][
            "state_feedback_strictly_smaller"
        ],
        "extra_observation_feedback_strictly_splits": feedback[
            "extra_observation_feedback_splits"
        ]["closed_loop_strictly_larger"],
        "nonlinear_feedback_not_power_two": nonlinear["examples"][0][
            "not_power_of_two"
        ]
        and feedback["nonlinear_feedback_three_classes"]["not_power_of_two"],
        "static_tensor_all_formulas_hold": tensor[
            "all_static_rank_formulas_hold"
        ],
        "ca_single_time_all_match": tensor["all_ca_single_time_match"],
        "delay_chain_strict_gap": all(
            case["strict_gap"] for case in tensor["delay_chain"]
        ),
        "replacement_min_ranks_match": tensor[
            "all_replacement_min_ranks_match"
        ],
        "bell_local_rank_obstruction": tensor["bell_local_replacement"][
            "local_rank_obstruction"
        ],
        "w_state_cp_rank_3": tensor["w_state_cp_rank"]["cp_rank_over_GF2"] == 3,
    }


def main() -> dict:
    result = {
        "meta": {
            "lane": "9-cross-model-bridge",
            "python": platform.python_version(),
            "command": "python3 experiments/contextual_bridge/run_experiments.py",
            "arithmetic": "exact GF(2), integer, rational; no floating point rank",
        },
        "fixtures": {
            "linear": linear_fixture_report(),
            "zero_init": zero_init_fixture_report(),
            "nonlinear": nonlinear_fixture_report(),
            "static_tensor": static_tensor_fixture_report(),
        },
        "linear_finite_quotient_scan": linear_finite_quotient_scan(),
        "ordinary_observability_section": ordinary_observability_section(),
        "reachability_restriction_section": reachability_restriction_section(),
        "input_subspace_section": input_subspace_section(),
        "nonlinear_section": nonlinear_section(),
        "feedback_section": feedback_section(),
        "tensor_section": tensor_section(),
    }
    result["summary"] = summary_section(result)
    out_path = Path(__file__).resolve().parent / "results.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, sort_keys=True)
        f.write("\n")
    print("wrote", out_path)
    print(json.dumps(result["summary"], indent=2, sort_keys=True))
    return result


if __name__ == "__main__":
    main()
