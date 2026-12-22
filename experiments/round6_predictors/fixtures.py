"""Exact small examples and boundary counterexamples (Round 6 lane 3)."""

from __future__ import annotations

from typing import Any

from experiments.context4_partial.semantics import (
    DC,
    MealyMachine,
    PartialObservationContext,
)

from experiments.r5b_predictors.core import cost_summary
from experiments.r5b_predictors.linear import (
    linear_span_basis,
    mat_vec,
    observability_rows,
    reachable_direction_basis,
    restricted_rank,
)

from .core import (
    build_unary_region,
    minimal_preperiod_period,
    unary_summary,
    unary_trajectory,
)
from .bounds import full_observation_context


# ---------------------------------------------------------------------------
# Positive unary examples
# ---------------------------------------------------------------------------


def unary_positive_examples() -> list[dict[str, Any]]:
    """Small exact examples with distinct (p, q) profiles and p+q costs."""
    specs = [
        ("constant_zero", 1, (0,), (0,), (0,), {0: 0}),
        ("period2_alternating", 2, (1, 0), (0, 1), (0, 1), {0: 0, 1: 1}),
        (
            "preperiod2_period2",
            4,
            (1, 2, 3, 2),
            (0, 1, 2, 3),
            (0, 1, 2, 3),
            {0: "x", 1: "y", 2: "a", 3: "b"},
        ),
        ("unary_chain4", 4, (1, 2, 3, 3), (0, 0, 0, 1), (0, 1), {0: 0, 1: 1}),
    ]
    results = []
    for name, n, transitions, outputs, alphabet, obs_map in specs:
        region = build_unary_region(
            n,
            transitions,
            outputs,
            0,
            output_alphabet=alphabet,
            name=name,
        )
        ctx = PartialObservationContext(
            name=f"E_{name}",
            allowed_inputs=("a",),
            observation_map=dict(obs_map),
        )
        summary = unary_summary(region, ctx)
        exact = cost_summary(region, ctx)
        results.append(
            {
                "name": name,
                "n": n,
                "p_obs": summary["p_obs"],
                "q_obs": summary["q_obs"],
                "summary_bits": summary["summary_bits"],
                "predicted_c_arb_states": summary["predicted_c_arb_states"],
                "exact_c_arb_states": exact["c_arb_states"],
                "exact_c_arb_bits": exact["c_arb_bits"],
                "exact_c_quot_states": exact["c_quot_states"],
                "matches": (
                    summary["predicted_c_arb_states"] == exact["c_arb_states"]
                    and summary["predicted_c_arb_bits"] == exact["c_arb_bits"]
                    and exact["c_quot_states"] == exact["c_arb_states"]
                ),
            }
        )
    return results


# ---------------------------------------------------------------------------
# Boundary counterexamples
# ---------------------------------------------------------------------------


def unary_dc_counterexample() -> dict[str, Any]:
    """Free DC on a unary trajectory: literal (p,q) fails, C_arb=1, C_quot=2."""
    region = build_unary_region(
        2,
        transitions=(0, 0),
        outputs=(0, 1),
        initial=1,
        name="R_unary_dc",
    )
    ctx = PartialObservationContext(
        name="E_unary_dc",
        allowed_inputs=("a",),
        observation_map={0: DC, 1: "A"},
    )
    traj = unary_trajectory(region, ctx)
    literal_p, literal_q = minimal_preperiod_period(
        traj["observed"], traj["mu"], traj["lambda"]
    )
    exact = cost_summary(region, ctx)
    return {
        "name": "unary_dc_boundary",
        "literal_p": literal_p,
        "literal_q": literal_q,
        "literal_p_plus_q": literal_p + literal_q,
        "exact_c_arb_states": exact["c_arb_states"],
        "exact_c_arb_bits": exact["c_arb_bits"],
        "exact_c_quot_states": exact["c_quot_states"],
        "exact_c_quot_bits": exact["c_quot_bits"],
        "observed_stream_prefix": [str(x) for x in traj["observed"]],
        "has_dc": exact["has_dc"],
    }


def unary_hidden_input_cquot_pair() -> dict[str, Any]:
    """Same unary observed stream and C_arb=1, but C_quot 1 vs 2."""
    # Both machines have inputs {0,1}, active input only 0, and observation map
    # sending both raw outputs to the same label 'A'.
    ctx = PartialObservationContext(
        name="E_unary_coarse",
        allowed_inputs=(0,),
        observation_map={0: "A", 1: "A"},
    )

    def make(region_b_outputs: dict[tuple[int, int], int], name: str) -> MealyMachine:
        trans = {
            (0, 0): 1,
            (1, 0): 1,
            (0, 1): 1,
            (1, 1): 1,
        }
        out = {}
        for s in (0, 1):
            for a in (0, 1):
                out[(s, a)] = region_b_outputs[(s, a)]
        return MealyMachine(
            name=name,
            states=(0, 1),
            inputs=(0, 1),
            outputs=(0, 1),
            transition=trans,
            output=out,
            initial=(0,),
        )

    r_same = make({(s, a): 0 for s in (0, 1) for a in (0, 1)}, "R_hidden_same")
    r_distinct = make(
        {
            (0, 0): 0,
            (0, 1): 0,
            (1, 0): 0,
            (1, 1): 1,
        },
        "R_hidden_distinct",
    )
    results = {}
    for label, region in (("same", r_same), ("distinct", r_distinct)):
        summary = unary_summary(region, ctx)
        exact = cost_summary(region, ctx)
        results[label] = {
            "n": 2,
            "p_obs": summary["p_obs"],
            "q_obs": summary["q_obs"],
            "predicted_c_arb_states": summary["predicted_c_arb_states"],
            "predicted_c_quot_states": summary["predicted_c_quot_states"],
            "exact_c_arb_states": exact["c_arb_states"],
            "exact_c_arb_bits": exact["c_arb_bits"],
            "exact_c_quot_states": exact["c_quot_states"],
            "exact_c_quot_bits": exact["c_quot_bits"],
        }
    return results


def affine_nonzero_initial_linear_evidence() -> dict[str, Any]:
    """Linear GF(2) machine with affine offset and nonzero orbit: rank formulas fail.

    Dimension n=3, M=[[1,1,1],[1,0,0],[0,1,0]] as row bitmasks (7,1,2),
    N=0, c=(1,0,0), P=identity (1,2,4), Q=0, d=0, initial state 0.
    Reachable orbit is {0,1,2,4} (4 states); exact C_arb=C_quot=4 states / 2 bits.

    The Round-5B zero-initial formula has W=span{M^k N u}=0 and predicts 1
    state / 0 bits.  The naive difference-span generalization
    span{s-s'} = F_2^3 with full observable rank 3 predicts 8 states / 3 bits.
    """
    n = 3
    M_rows = (7, 1, 2)
    N_rows = (0, 0, 0)
    P_rows = (1, 2, 4)
    Q_rows = (0, 0, 0)
    c_offset = 1
    states = tuple(range(8))
    inputs = (0, 1)
    outputs = tuple(range(8))
    trans = {}
    out = {}
    for s in states:
        for a in inputs:
            trans[(s, a)] = mat_vec(M_rows, s) ^ mat_vec(N_rows, a) ^ c_offset
            out[(s, a)] = mat_vec(P_rows, s) ^ mat_vec(Q_rows, a)
    region = MealyMachine(
        name="R_affine_nonzero_initial",
        states=states,
        inputs=inputs,
        outputs=outputs,
        transition=trans,
        output=out,
        initial=(0,),
    )
    ctx = full_observation_context(inputs=inputs, outputs=outputs, name="E_full_3bit")
    exact = cost_summary(region, ctx)

    # Active-reachable states.
    seen = {0}
    queue = [0]
    while queue:
        s = queue.pop()
        for a in inputs:
            t = trans[(s, a)]
            if t not in seen:
                seen.add(t)
                queue.append(t)
    reachable = sorted(seen)

    # Round-5B zero-initial direction space W from N only.
    W_zero_initial = reachable_direction_basis(M_rows, N_rows, inputs, n)
    obs_rows = observability_rows(P_rows, M_rows, n)
    predicted_zero_initial = 1 << restricted_rank(obs_rows, W_zero_initial)

    # Naive difference-span rank generalization.
    differences = [reachable[0] ^ s for s in reachable[1:]]
    W_diff = linear_span_basis(differences)
    diff_rank = restricted_rank(obs_rows, W_diff)
    predicted_difference_span = 1 << diff_rank

    return {
        "name": "affine_nonzero_initial_linear",
        "n_dimension": n,
        "M_rows": list(M_rows),
        "N_rows": list(N_rows),
        "P_rows": list(P_rows),
        "Q_rows": list(Q_rows),
        "c_offset": c_offset,
        "reachable_states": reachable,
        "reachable_count": len(reachable),
        "difference_span_dimension": len(W_diff),
        "observability_rank_on_difference_span": diff_rank,
        "exact_c_arb_states": exact["c_arb_states"],
        "exact_c_arb_bits": exact["c_arb_bits"],
        "exact_c_quot_states": exact["c_quot_states"],
        "exact_c_quot_bits": exact["c_quot_bits"],
        "round5b_zero_initial_W_dimension": len(W_zero_initial),
        "round5b_zero_initial_predicted_c_arb_states": predicted_zero_initial,
        "difference_span_predicted_c_arb_states": predicted_difference_span,
        "difference_span_predicted_c_arb_bits": diff_rank,
        "naive_formulas_fail": (
            predicted_zero_initial != exact["c_arb_states"]
            and (
                predicted_difference_span != exact["c_arb_states"]
                or diff_rank != exact["c_arb_bits"]
            )
        ),
    }
