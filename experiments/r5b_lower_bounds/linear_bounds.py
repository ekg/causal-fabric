"""Linear-systems Hankel/observability/static-tensor rank comparisons.

Model and hypotheses for this module follow Round 3 lane 9
(``experiments/contextual_bridge/``): a finite-horizon GF(2) linear system
``x_{t+1} = A x_t + B u_t``, ``y_t = C x_t`` with initial state in an affine
subspace ``X0``, allowed product input subspace ``U^T``, per-time observed
output quotient ``W`` and observed time set.  Ranks are exact GF(2) ranks;
static graph-tensor flattening ranks are exact rational ranks.

The linear quotient convention uses Moore-style observed output at each layer
(including the terminal observed time); this is the convention of
``contextual_bridge.linear_bridge.compare_linear_quotient_and_rank`` and is
kept separate from the Mealy open-loop convention in ``core.py``.
"""

from __future__ import annotations

from typing import Any, Optional, Sequence

from experiments.contextual_bridge.linear_bridge import (
    classical_hankel_matrix,
    compare_linear_quotient_and_rank,
    contextual_hankel_matrix,
    ordinary_observability_rank,
)
from experiments.contextual_bridge.tensor_bridge import delay_chain_static_vs_memory
from experiments.observability.gf2 import rank as gf2_rank
from experiments.observability.linear import LINEAR_RULES, ca_matrix


def linear_case_report(
    name: str,
    a_rows: Sequence[int],
    b_cols: Sequence[int],
    c_rows: Sequence[int],
    T: int,
    x0_basis: Optional[Sequence[int]] = None,
    u_basis: Optional[Sequence[int]] = None,
    w_rows: Optional[Sequence[int]] = None,
    observed_times: Optional[Sequence[int]] = None,
) -> dict[str, Any]:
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
    profile = comp["profile"]
    ranks = [layer["contextual_rank"] for layer in profile["layers"]]
    hankel_ranks = [
        contextual_hankel_matrix(
            a_rows,
            b_cols,
            c_rows,
            T,
            t_cut=t,
            x0_basis=x0_basis,
            u_basis=u_basis,
            w_rows=w_rows,
            observed_times=observed_times,
        )["rank"]
        for t in range(T + 1)
    ]
    obs_rank = ordinary_observability_rank(list(a_rows), list(c_rows))
    bits = profile["persistent_bits"]
    return {
        "name": name,
        "T": T,
        "contextual_ranks": ranks,
        "class_counts": comp["quotient"]["class_counts"],
        "persistent_bits": bits,
        "all_ok": comp["all_ok"],
        "hankel_ranks": hankel_ranks,
        "hankel_equals_contextual_ranks": hankel_ranks == ranks,
        "contextual_hankel_max": max(hankel_ranks) if hankel_ranks else 0,
        "ordinary_observability_rank": obs_rank,
        "observability_ge_contextual_bits": obs_rank >= bits,
        "observability_equals_contextual_bits": obs_rank == bits,
    }


def ca_single_final_vs_two_time_report() -> dict[str, Any]:
    """Single final time vs observing both x0 and x1 for all 8 linear n=3 rules."""
    results = {}
    for rule in LINEAR_RULES:
        a_rows = ca_matrix(rule, 3)
        c_rows = [1, 2, 4]
        single = linear_case_report(
            f"rule{rule}_single_final_time",
            a_rows,
            [],
            c_rows,
            1,
            observed_times=(1,),
        )
        both = linear_case_report(
            f"rule{rule}_x0_and_x1",
            a_rows,
            [],
            c_rows,
            1,
            observed_times=(0, 1),
        )
        results[str(rule)] = {
            "matrix_rank_A": gf2_rank(list(a_rows)),
            "single_final_time_ranks": single["contextual_ranks"],
            "single_final_time_bits": single["persistent_bits"],
            "two_time_ranks": both["contextual_ranks"],
            "two_time_bits": both["persistent_bits"],
            "static_log2_rank_equals_single_final_bits": (
                single["contextual_ranks"][0] == single["persistent_bits"]
            ),
            "multitime_strictly_exceeds_static_log_rank": (
                both["persistent_bits"] > single["contextual_ranks"][0]
            ),
            "ordinary_observability_rank": single["ordinary_observability_rank"],
        }
    return results


def linear_hierarchy_report() -> dict[str, Any]:
    fixture = linear_case_report(
        "canonical_swap_full_X0",
        [0b10, 0b01],
        [0b01],
        [0b01],
        2,
    )
    zero_init = linear_case_report(
        "canonical_swap_zero_X0",
        [0b10, 0b01],
        [0b01],
        [0b01],
        2,
        x0_basis=[],
    )
    output_quotient_strict = linear_case_report(
        "identity_output_quotient_W_coord0",
        [1, 2],
        [],
        [1, 2],
        1,
        x0_basis=None,
        u_basis=[],
        w_rows=[1],
        observed_times=(0, 1),
    )
    rule170_horizons = {}
    for T in (0, 1, 2):
        rule170_horizons[str(T)] = linear_case_report(
            f"rule170_T{T}",
            ca_matrix(170, 3),
            [],
            [1],
            T,
            u_basis=[],
        )
    linear_rules_n3_sensor0 = {}
    for rule in LINEAR_RULES:
        linear_rules_n3_sensor0[str(rule)] = linear_case_report(
            f"rule{rule}_n3_sensor0_T2",
            ca_matrix(rule, 3),
            [],
            [1],
            2,
            u_basis=[],
        )
    single_vs_two_time = ca_single_final_vs_two_time_report()
    delay_chain = {
        str(T): delay_chain_static_vs_memory(T)
        for T in (2, 3)
    }
    # Classical block Hankel vs contextual cut Hankel on the zero-init swap case.
    classical_cut1 = classical_hankel_matrix(
        [0b10, 0b01], [0b01], [0b01], 2, t_cut=1, observed_times=(0, 1, 2)
    )
    classical_cut2 = classical_hankel_matrix(
        [0b10, 0b01], [0b01], [0b01], 2, t_cut=2, observed_times=(0, 1, 2)
    )
    return {
        "canonical_swap_full_X0": fixture,
        "canonical_swap_zero_X0": zero_init,
        "output_quotient_strict": output_quotient_strict,
        "rule170_horizons": rule170_horizons,
        "linear_rules_n3_sensor0_T2": linear_rules_n3_sensor0,
        "ca_single_final_vs_two_time": single_vs_two_time,
        "delay_chain_static_vs_memory": delay_chain,
        "classical_hankel_swap_zero_init": {
            "cut1_rank": classical_cut1["rank"],
            "cut2_rank": classical_cut2["rank"],
            "cut2_matrix": classical_cut2["matrix"],
        },
        "all_cases_all_ok": all(
            item["all_ok"]
            for item in [
                fixture,
                zero_init,
                output_quotient_strict,
                *rule170_horizons.values(),
                *linear_rules_n3_sensor0.values(),
            ]
        ),
        "all_hankel_equal_contextual": all(
            item["hankel_equals_contextual_ranks"]
            for item in [
                fixture,
                zero_init,
                output_quotient_strict,
                *rule170_horizons.values(),
                *linear_rules_n3_sensor0.values(),
            ]
        ),
    }
