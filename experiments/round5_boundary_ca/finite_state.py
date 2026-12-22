"""Generic finite-state region witnesses for temporal boundary correlations.

A finite-state region is ``n_states`` states with a deterministic transition
``delta[state][symbol]`` over a small input alphabet and state observation
labels; the boundary process is a ``BoundaryAutomaton`` over the same symbols.
This isolates temporal-correlation effects from CA-specific structure and gives
the smallest state-count witnesses.
"""

from __future__ import annotations

from itertools import product
from typing import Dict, List, Optional, Sequence, Tuple

from experiments.contextual_ca import core
from experiments.context4_ca_partial import replacement as rp

from . import accounting, analysis, processes as proc

Trajectory = Tuple[Tuple[int, ...], Tuple[int, ...]]


def fsm_trajectories(
    delta: Sequence[Sequence[int]],
    h: int,
    words: Sequence[Sequence[int]],
    initial_states: Optional[Sequence[int]] = None,
) -> Tuple[Trajectory, ...]:
    n_states = len(delta)
    initials = (
        tuple(range(n_states))
        if initial_states is None
        else tuple(sorted({int(x) for x in initial_states}))
    )
    step = lambda x, b: int(delta[int(x)][int(b)])
    return analysis.trajs_from_words(step, initials, words, h)


def fsm_trace_fn(trace_labels_by_time: Sequence[Dict[int, int]]):
    def fn(state: int, t: int) -> int:
        return int(trace_labels_by_time[t][int(state)])
    return fn


def fsm_final_fn(final_labels: Sequence[int]):
    def fn(state: int) -> int:
        return int(final_labels[int(state)])
    return fn


def fsm_quotient(
    delta: Sequence[Sequence[int]],
    final_labels: Sequence[int],
    h: int,
    words: Sequence[Sequence[int]],
    trace_labels_by_time: Optional[Sequence[Dict[int, int]]] = None,
) -> dict:
    n_states = len(delta)
    if trace_labels_by_time is None:
        trace_labels_by_time = [{x: 0 for x in range(n_states)} for _ in range(h)]
    trajs = fsm_trajectories(delta, h, words)
    modes = [str(t) for t in range(h)]

    def trace_fn(x: int, mode: str) -> int:
        return int(trace_labels_by_time[int(mode)][int(x)])

    def final_fn(x: int, mode: str) -> int:
        return int(final_labels[int(x)])

    return core.min_contextual_quotient(
        trajs, h, modes, "none", 1,
        trace_label_fn=trace_fn, final_label_fn=final_fn,
    )


def fsm_exact_h2_replacement(
    delta: Sequence[Sequence[int]],
    final_labels: Sequence[int],
    h: int,
    words: Sequence[Sequence[int]],
    trace_labels_by_time: Optional[Sequence[Dict[int, int]]] = None,
) -> dict:
    if h != 2:
        raise ValueError("exact arbitrary finite-state solver is bounded to h=2")
    n_states = len(delta)
    if trace_labels_by_time is None:
        trace_labels_by_time = [{x: 0 for x in range(n_states)} for _ in range(h)]
    trajs = fsm_trajectories(delta, h, words)
    modes = [str(t) for t in range(h)]

    def trace_fn(x: int, mode: str) -> int:
        return int(trace_labels_by_time[int(mode)][int(x)])

    def final_fn(x: int, mode: str) -> int:
        return int(final_labels[int(x)])

    pres = rp.prescribed_arbitrary_h2(
        trajs, 1, modes, "none",
        trace_label_fn=trace_fn, final_label_fn=final_fn,
    )
    repl = analysis.normalise_prescribed_replacement(pres)
    repl["reachable_states"] = core.traj_states_layers(trajs, h)
    return repl


def verify_fsm_replacement(
    automaton: proc.BoundaryAutomaton,
    delta: Sequence[Sequence[int]],
    final_labels: Sequence[int],
    h: int,
    repl: dict,
    trace_labels_by_time: Optional[Sequence[Dict[int, int]]] = None,
    *,
    collect_rollouts: bool = False,
) -> dict:
    n_states = len(delta)
    if trace_labels_by_time is None:
        trace_labels_by_time = [{x: 0 for x in range(n_states)} for _ in range(h)]
    step = lambda x, b: int(delta[int(x)][int(b)])
    trace_fn = fsm_trace_fn(trace_labels_by_time)
    final_fn = fsm_final_fn(final_labels)
    return analysis.verify_open_loop_replacement(
        automaton,
        step,
        trace_fn,
        final_fn,
        h,
        list(range(n_states)),
        repl,
        collect_rollouts=collect_rollouts,
    )


def residual_signatures(
    delta: Sequence[Sequence[int]],
    final_labels: Sequence[int],
    h: int,
    words: Sequence[Sequence[int]],
) -> dict:
    """Final-label behavior vectors per initial state (diagnostic only)."""
    n_states = len(delta)
    vectors = {}
    for x0 in range(n_states):
        vec = []
        for word in words:
            x = x0
            for b in word:
                x = int(delta[x][int(b)])
            vec.append(int(final_labels[x]))
        vectors[x0] = tuple(vec)
    distinct = sorted(set(vectors.values()))
    return {
        "behavior_vectors": {str(k): list(v) for k, v in sorted(vectors.items())},
        "distinct_behavior_count": len(distinct),
        "distinct_behaviors": [list(v) for v in distinct],
    }


def robust_words_for(
    h: int, actual_words: Sequence[Sequence[int]]
) -> List[Tuple[int, ...]]:
    if not actual_words:
        raise ValueError("empty word set")
    B_t = []
    for t in range(h):
        B_t.append(tuple(sorted({int(w[t]) for w in actual_words})))
    return list(product(*B_t))


def fsm_process_and_words(
    family: str, h: int
) -> Tuple[proc.BoundaryAutomaton, Tuple[Tuple[int, ...], ...]]:
    """Build generic binary-alphabet process and its robust Cartesian words."""
    if family == "constant":
        aut = proc.constant_streams("fsm_constant", (0, 1), h)
    elif family == "periodic_phase":
        aut = proc.periodic_phase_streams("fsm_periodic", (0, 1), h)
    elif family == "parity_even":
        aut = proc.parity_streams("fsm_parity_even", (0, 1), h, parity=0)
    else:
        raise KeyError(family)
    words = aut.allowed_words()
    robust = tuple(robust_words_for(h, words))
    return aut, robust


def exhaustive_small_search(
    n_states: int,
    h: int,
    families: Sequence[str],
) -> dict:
    """Exact enumeration over all binary-transition, binary-label FSM regions."""
    n_transition_tables = n_states ** (2 * n_states)
    n_final_label_maps = 2 ** n_states
    total_machines = n_transition_tables * n_final_label_maps
    summary = {
        "n_states": n_states,
        "h": h,
        "families": list(families),
        "transition_tables": n_transition_tables,
        "final_label_maps": n_final_label_maps,
        "total_machines": total_machines,
        "by_family": {},
    }
    for family in families:
        aut, robust_words = fsm_process_and_words(family, h)
        actual_words = aut.allowed_words()
        strict_bits = 0
        strict_bits_example = None
        machines_with_both_final_labels = 0
        for flat in product(range(n_states), repeat=2 * n_states):
            delta = tuple(
                tuple(int(flat[s * 2 + a]) for a in range(2))
                for s in range(n_states)
            )
            for final_tuple in product(range(2), repeat=n_states):
                if len(set(final_tuple)) < 2:
                    continue
                machines_with_both_final_labels += 1
                q_actual = fsm_quotient(
                    delta, final_tuple, h, actual_words
                )
                q_robust = fsm_quotient(
                    delta, final_tuple, h, robust_words
                )
                if q_actual["persistent_bits"] < q_robust["persistent_bits"]:
                    strict_bits += 1
                    if strict_bits_example is None:
                        strict_bits_example = {
                            "delta": [list(row) for row in delta],
                            "final_labels": list(final_tuple),
                            "actual_quotient": analysis.quotient_summary(q_actual),
                            "robust_quotient": analysis.quotient_summary(q_robust),
                        }
        summary["by_family"][family] = {
            "actual_word_count": len(actual_words),
            "robust_word_count": len(robust_words),
            "per_time_alphabets": [list(a) for a in aut.per_time_alphabets()],
            "machines_with_both_final_labels": machines_with_both_final_labels,
            "strict_persistent_bit_reduction_count": strict_bits,
            "strict_persistent_bit_example": strict_bits_example,
        }
    return summary
