"""Exact small counterexamples for nonlinear and feedback contexts.

All computations are exact over GF(2) / finite enumeration.
"""

from __future__ import annotations

from typing import Callable, Dict, List, Optional, Sequence, Tuple

from experiments.observability.gf2 import mat_vec, parity, xor_selected

from .linear_bridge import (
    affine_coset_partition_check,
    backward_context_quotient,
    compare_linear_quotient_and_rank,
    input_state_effect,
    observed_state_rows,
    span_vectors,
)


def output_code(
    x: int,
    c_rows: Sequence[int],
    w_rows: Sequence[int],
) -> int:
    """Observed output code W C x as an integer (bit i)."""
    rows = observed_state_rows(c_rows, w_rows)
    code = 0
    for i, row in enumerate(rows):
        if parity(row & x):
            code |= 1 << i
    return code


def partition_by_streams(
    states: Sequence[int], streams: Dict[int, tuple]
) -> dict:
    groups: Dict[tuple, int] = {}
    class_of: Dict[int, int] = {}
    classes: List[List[int]] = []
    for x in sorted(states):
        key = streams[x]
        if key not in groups:
            groups[key] = len(groups)
            classes.append([])
        cid = groups[key]
        class_of[x] = cid
        classes[cid].append(x)
    return {
        "class_of": class_of,
        "classes": classes,
        "class_counts": [len(c) for c in classes],
        "num_classes": len(classes),
        "persistent_bits": (len(classes) - 1).bit_length(),
    }


# ---------------------------------------------------------------------------
# Generic finite machine helper
# ---------------------------------------------------------------------------

def generic_machine(
    layer_states: Sequence[Sequence[int]],
    transitions: Sequence[Dict[int, Dict[int, int]]],
    outputs: Sequence[Dict[int, object]],
    input_alphabet: Sequence[int],
    T: int,
    observed_layers: Optional[Sequence[bool]] = None,
) -> dict:
    if observed_layers is None:
        observed_layers = [True] * (T + 1)
    return {
        "T": T,
        "layer_states": [list(s) for s in layer_states],
        "transitions": list(transitions),
        "outputs": list(outputs),
        "input_alphabet": list(input_alphabet),
        "observed_layers": list(observed_layers),
        "output_dim": None,
    }


# ---------------------------------------------------------------------------
# Nonlinear output / nonlinear dynamics
# ---------------------------------------------------------------------------

def nonlinear_output_counterexample() -> dict:
    """Linear state dynamics A=I on 2 bits with nonlinear observation h.

    h(x0,x1) = (x0, x0 AND x1), encoded as integer bit0=x0, bit1=x0*x1.
    With no input and horizon T=1, the four states split into three residual
    classes {00,01}, {10}, {11} (sizes 2,1,1): not a power of two of classes
    and not an affine coset partition.  Linear observability of the first
    output coordinate alone has rank 1 (2 classes), and the linear part of h
    also has rank 1.
    """
    states = [0, 1, 2, 3]
    input_symbol = 0
    # Identity dynamics under the single (zero) input symbol.
    def h(x: int) -> int:
        x0 = x & 1
        x1 = (x >> 1) & 1
        return x0 | ((x0 & x1) << 1)

    outputs = [{x: h(x) for x in states} for _ in range(2)]
    transitions = [{x: {input_symbol: x} for x in states} for _ in range(1)]
    machine = generic_machine(
        [states, states], transitions, outputs, [input_symbol], 1
    )
    quotient = backward_context_quotient(machine)
    class_of = [quotient["class_of"][0], quotient["class_of"][1]]
    return {
        "name": "nonlinear_output_three_classes",
        "n": 2,
        "T": 1,
        "states": states,
        "outputs": {x: h(x) for x in states},
        "class_counts": quotient["class_counts"],
        "classes": quotient["classes"],
        "persistent_bits": quotient["persistent_bits"],
        "not_power_of_two": any(
            (c & (c - 1)) != 0 for c in quotient["class_counts"]
        ),
        "affine_coset_partition": affine_coset_partition_check(
            machine["layer_states"], class_of
        ),
        "linear_part_rank": 1,
        "transitions_well_defined": quotient["transitions_well_defined"],
    }


def rule110_counterexample() -> dict:
    """CA-specific nonlinear quotient: Rule 110, w=2, h=2, zero init, final interior.

    Reproduces lane 6's benchmark convention and reports the exact finite
    quotient class count.  Rule 110 is not GF(2)-affine, so no linear
    observability rank exists; class counts include a non-power-of-two layer.
    """
    from experiments.transducer.benchmark import (
        build_quotient,
        linear_observability_profile,
    )

    q = build_quotient(
        rule=110,
        w=2,
        h=2,
        init_mode="zero",
        final_interior=True,
    )
    lin = linear_observability_profile(
        rule=110, w=2, h=2, init_mode="zero", final_interior=True
    )
    return {
        "name": "ca_rule110_nonlinear_quotient",
        "rule": 110,
        "w": 2,
        "h": 2,
        "init_mode": "zero",
        "final_interior": True,
        "reachable_counts": q["reachable_counts"],
        "class_counts": q["class_counts"],
        "classes": q["classes"],
        "max_class_count": q["max_class_count"],
        "persistent_bits": q["persistent_bits"],
        "not_power_of_two": any(
            (c & (c - 1)) != 0 for c in q["class_counts"]
        ),
        "linear_observability_profile_is_none": lin is None,
    }


# ---------------------------------------------------------------------------
# Feedback experiments for linear systems
# ---------------------------------------------------------------------------

def simulate_closed_loop_partition(
    a_rows: Sequence[int],
    b_cols: Sequence[int],
    c_rows: Sequence[int],
    task_w_rows: Sequence[int],
    env_observe: Callable[[int, Sequence[int]], object],
    policy: Callable[[List[object], int], int],
    initial_states: Sequence[int],
    T: int,
    observed_times: Optional[Sequence[int]] = None,
) -> dict:
    """Closed-loop task-output partition for a deterministic feedback policy.

    Environment observation env_observe(x, full_output_code) may expose extra
    outputs or the full state.  policy(env_history, t) returns an input vector
    (bitmask over the p input coordinates) using the observed environment
    history up to time t (before update t).  Task output is W C x_t.
    """
    if observed_times is None:
        observed_times = tuple(range(T + 1))
    observed = set(observed_times)
    streams: Dict[int, tuple] = {}
    for x0 in sorted(initial_states):
        x = x0
        env_history: List[object] = []
        task_stream: List[int] = []
        for t in range(T + 1):
            full_y_code = 0
            for i, row in enumerate(c_rows):
                if parity(row & x):
                    full_y_code |= 1 << i
            if t in observed:
                task_stream.append(output_code(x, c_rows, task_w_rows))
            if t < T:
                env_obs = env_observe(x, full_y_code)
                env_history.append(env_obs)
                u = policy(env_history, t)
                x = mat_vec(list(a_rows), x) ^ input_state_effect(b_cols, u)
        streams[x0] = tuple(task_stream)
    return partition_by_streams(initial_states, streams)


def output_feedback_invariance_report() -> dict:
    """Deterministic output feedback using exactly the task-observed W history.

    Linear system n=2 swap dynamics, B=e0, C=e0 (1-bit y=x0), T=2, full X0.
    Enumerates all time-dependent memoryless policies pi_t(y_t) -> u_t, plus
    representative history-dependent policies, and compares the closed-loop
    partition with the open-loop contextual quotient at layer 0.
    """
    a_rows = [0b10, 0b01]  # swap: (x0,x1) -> (x1,x0)
    b_cols = [0b01]  # u adds e0
    c_rows = [0b01]  # observe x0
    w_rows = [0b01]  # task observes y0 = x0
    T = 2
    observed_times = tuple(range(T + 1))
    initial_states = list(range(1 << 2))
    open_loop = compare_linear_quotient_and_rank(
        a_rows,
        b_cols,
        c_rows,
        T,
        x0_basis=None,
        u_basis=None,
        w_rows=w_rows,
        observed_times=observed_times,
    )
    open_partition = open_loop["quotient"]["class_of"][0]
    open_classes = open_loop["quotient"]["class_counts"][0]

    def env_observe(x: int, full_y_code: int) -> object:
        return output_code(x, c_rows, w_rows)

    policies: List[Tuple[str, Callable[[List[object], int], int]]] = []
    # All time-dependent memoryless policies: bits p_t(0), p_t(1) for t=0,1.
    for bits in range(1 << 4):
        decisions = []
        for t in range(T):
            p0 = (bits >> (2 * t)) & 1
            p1 = (bits >> (2 * t + 1)) & 1
            decisions.append((p0, p1))

        def make_policy(dec=decisions):
            return lambda hist, t: dec[t][int(hist[-1])]

        policies.append((f"time_dep_memoryless_{bits:04b}", make_policy()))
    # Representative history-dependent policies.
    policies.append(("u_t = XOR of observed outputs", lambda hist, t: sum(int(v) for v in hist) & 1))
    policies.append(("u_0=0, u_t=1 for t>=1", lambda hist, t: 0 if t == 0 else 1))
    policies.append(("u_t = last observed output", lambda hist, t: int(hist[-1])))

    reports = []
    all_match = True
    for name, policy in policies:
        part = simulate_closed_loop_partition(
            a_rows,
            b_cols,
            c_rows,
            w_rows,
            env_observe,
            policy,
            initial_states,
            T,
            observed_times,
        )
        same = part["class_of"] == open_partition
        all_match = all_match and same
        reports.append(
            {
                "policy": name,
                "num_classes": part["num_classes"],
                "classes": part["classes"],
                "matches_open_loop_partition": same,
            }
        )
    return {
        "name": "output_feedback_preserves_quotient",
        "open_loop_classes_at_layer0": open_classes,
        "open_loop_rank_profile": [
            layer["contextual_rank"] for layer in open_loop["profile"]["layers"]
        ],
        "policies_checked": len(reports),
        "all_match_open_loop": all_match,
        "reports": reports,
    }


def state_feedback_counterexample() -> dict:
    """State feedback can merge open-loop distinguishable states.

    n=2 swap A, B=e0, C=e0; open-loop observability rank 2 (4 classes at layer
    0).  State-feedback policy u_t = x_1 makes closed-loop transition
    (x0,x1) -> (0,x0), so x1 is forgotten after one step; closed-loop
    contextual quotient is 2 classes (persistent bits 1).
    """
    a_rows = [0b10, 0b01]
    b_cols = [0b01]
    c_rows = [0b01]
    w_rows = [0b01]
    T = 2
    observed_times = tuple(range(T + 1))
    open_loop = compare_linear_quotient_and_rank(
        a_rows, b_cols, c_rows, T, w_rows=w_rows, observed_times=observed_times
    )
    initial_states = list(range(4))
    # Environment has full state access: observation is the full state int.
    part = simulate_closed_loop_partition(
        a_rows,
        b_cols,
        c_rows,
        w_rows,
        env_observe=lambda x, ycode: x,
        policy=lambda hist, t: (hist[-1] >> 1) & 1,
        initial_states=initial_states,
        T=T,
        observed_times=observed_times,
    )
    # Also compute closed-loop linear observability rank of (A_cl, C).
    a_closed = [0b00, 0b01]  # (x0,x1) -> (0,x0): row0=0; row1=e0
    closed_rank_profile = compare_linear_quotient_and_rank(
        a_closed, [], c_rows, T, w_rows=w_rows, observed_times=observed_times
    )
    return {
        "name": "state_feedback_merges_classes",
        "open_loop_layer0_classes": open_loop["quotient"]["class_counts"][0],
        "open_loop_persistent_bits": open_loop["quotient"]["persistent_bits"],
        "closed_loop_partition_classes": part["classes"],
        "closed_loop_class_count": part["num_classes"],
        "closed_loop_persistent_bits": part["persistent_bits"],
        "closed_loop_rank_profile": [
            layer["contextual_rank"] for layer in closed_rank_profile["profile"]["layers"]
        ],
        "closed_loop_linear_persistent_bits": closed_rank_profile["profile"]["persistent_bits"],
        "state_feedback_strictly_smaller": part["num_classes"] < open_loop["quotient"]["class_counts"][0],
    }


def extra_observation_feedback_counterexample() -> dict:
    """Feedback using an output outside the task quotient W can split classes.

    n=2 identity dynamics A=I, B=e0, C=I (full output y=(x0,x1)), task observes
    only W y = y0 = x0, T=1.  Open-loop W contextual quotient has rank 1
    (2 classes by x0).  Environment sees the extra coordinate y1 and applies
    feedback u_t = y1; task output stream (x0, x0+x1) distinguishes all 4
    states (rank 2), strictly exceeding the open-loop W quotient.
    """
    a_rows = [0b01, 0b10]  # identity
    b_cols = [0b01]
    c_rows = [0b01, 0b10]  # y0=x0, y1=x1
    task_w_rows = [0b01]  # task only observes y0
    T = 1
    observed_times = (0, 1)
    open_loop = compare_linear_quotient_and_rank(
        a_rows,
        b_cols,
        c_rows,
        T,
        w_rows=task_w_rows,
        observed_times=observed_times,
    )
    initial_states = list(range(4))
    # Environment sees full output y (code bit0=y0, bit1=y1) and feeds u=y1.
    part = simulate_closed_loop_partition(
        a_rows,
        b_cols,
        c_rows,
        task_w_rows,
        env_observe=lambda x, ycode: ycode,
        policy=lambda hist, t: (hist[-1] >> 1) & 1,
        initial_states=initial_states,
        T=T,
        observed_times=observed_times,
    )
    return {
        "name": "extra_observation_feedback_splits_classes",
        "open_loop_layer0_classes": open_loop["quotient"]["class_counts"][0],
        "open_loop_persistent_bits": open_loop["quotient"]["persistent_bits"],
        "open_loop_rank": [
            layer["contextual_rank"] for layer in open_loop["profile"]["layers"]
        ],
        "closed_loop_classes": part["classes"],
        "closed_loop_class_count": part["num_classes"],
        "closed_loop_persistent_bits": part["persistent_bits"],
        "closed_loop_strictly_larger": part["num_classes"] > open_loop["quotient"]["class_counts"][0],
    }


def nonlinear_feedback_counterexample() -> dict:
    """Nonlinear feedback on extra observations yields a non-affine partition.

    Same system as extra_observation_feedback_counterexample, but environment
    applies u_t = y0 AND y1 (a nonlinear function of outputs outside the task
    quotient W=y0).  Task streams over states 00,01,10,11 are three distinct
    values, with class sizes 2,1,1 (not affine cosets; not a power of two).
    """
    a_rows = [0b01, 0b10]
    b_cols = [0b01]
    c_rows = [0b01, 0b10]
    task_w_rows = [0b01]
    T = 1
    observed_times = (0, 1)
    initial_states = list(range(4))
    part = simulate_closed_loop_partition(
        a_rows,
        b_cols,
        c_rows,
        task_w_rows,
        env_observe=lambda x, ycode: ycode,
        policy=lambda hist, t: (int(hist[-1]) & 1) & ((int(hist[-1]) >> 1) & 1),
        initial_states=initial_states,
        T=T,
        observed_times=observed_times,
    )
    layer_map = [part["class_of"]]
    return {
        "name": "nonlinear_feedback_three_classes",
        "closed_loop_classes": part["classes"],
        "class_counts": part["class_counts"],
        "num_classes": part["num_classes"],
        "persistent_bits": part["persistent_bits"],
        "not_power_of_two": (part["num_classes"] & (part["num_classes"] - 1)) != 0,
        "affine_coset_partition": affine_coset_partition_check(
            [initial_states], layer_map
        ),
    }


# ---------------------------------------------------------------------------
# Non-subspace allowed input set
# ---------------------------------------------------------------------------

def nonsubspace_input_counterexample() -> dict:
    """Allowed input set not a subspace: reachable image cardinality not 2^rank.

    Model x_1 = B u_0 with B=I on 2 bits, C=I, zero initial state, only y_1
    observed (T=1).  Allowed input set is the three vectors {00,01,10}, which
    is not a GF(2) subspace (span has 4 vectors).  Actual observed image size
    is 3; using the linear span would predict 4.
    """
    input_alphabet = [0, 1, 2]
    layer0 = [0]
    layer1 = sorted(input_alphabet)  # B=I so states are input vectors
    transitions = [{0: {u: u for u in input_alphabet}}]
    outputs = [
        {0: None},
        {x: x for x in layer1},  # C=I, y_1=x_1 observed
    ]
    observed_layers = [False, True]
    machine = generic_machine(
        [layer0, layer1],
        transitions,
        outputs,
        input_alphabet,
        T=1,
        observed_layers=observed_layers,
    )
    quotient = backward_context_quotient(machine)
    # Linear formula using the span of allowed inputs [1,2] would give rank 2.
    span_prediction = 1 << 2
    return {
        "name": "nonsubspace_input_set",
        "allowed_inputs": input_alphabet,
        "reachable_layer1": layer1,
        "actual_class_count_layer1": quotient["class_counts"][1],
        "expected_if_subspace_span_rank2": span_prediction,
        "persistent_bits": quotient["persistent_bits"],
        "not_power_of_two": (quotient["class_counts"][1] & (quotient["class_counts"][1] - 1)) != 0,
    }
