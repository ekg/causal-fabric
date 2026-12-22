"""Exact trajectories, contextual quotients, coupled verification and baselines.

Distinctions kept explicit:

* ``contextual quotient``: exact minimum layer-wise partition quotient on the
  actual product trajectories, with deterministic transitions on exercised
  (class,input) pairs.
* ``arbitrary layered replacement`` (h <= 2 when used here): deterministic
  clocked machine with occurrence splitting and don't-care unexercised entries.
* ``open-loop product verification``: iterates every accepted automaton path
  from every hidden generator initial state crossed with every region initial
  state; the boundary stream is independent of region outputs.
* ``feedback-coupled product verification``: iterates every initial global
  configuration; the exterior process is driven by the replacement's emitted
  endpoint interface outputs, which may differ from the region's endpoints.

No prescribed trajectory list is accepted as a certificate for a claimed
witness: every claimed replacement is checked by one of the two product
verifiers above.
"""

from __future__ import annotations

from itertools import product
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple

from experiments.contextual_ca import core
from experiments.context4_ca_partial import replacement as rp

from . import processes as proc

Trajectory = Tuple[Tuple[int, ...], Tuple[int, ...]]


def ceil_log2(n: int) -> int:
    return core.ceil_log2(max(1, n))


def trace_label_from_endpoint_pair(epair: int, mode: str) -> int:
    left = (int(epair) >> 1) & 1
    right = int(epair) & 1
    if mode == "pair":
        return int(epair)
    if mode == "left":
        return left
    if mode == "right":
        return right
    if mode == "parity":
        return left ^ right
    if mode == "none":
        return 0
    raise KeyError(f"unknown trace mode {mode!r}")


# ---------------------------------------------------------------------------
# Generic trajectory helpers
# ---------------------------------------------------------------------------


def trajs_from_words(
    step_fn: Callable[[int, int], int],
    initial_states: Sequence[int],
    words: Iterable[Sequence[int]],
    h: int,
) -> Tuple[Trajectory, ...]:
    out = set()
    for x0 in sorted({int(x) for x in initial_states}):
        for word in words:
            word_t = tuple(int(b) for b in word)
            if len(word_t) != h:
                raise ValueError("word length must equal h")
            states = [x0]
            x = x0
            for b in word_t:
                x = step_fn(x, b)
                states.append(int(x))
            out.add((tuple(states), word_t))
    return tuple(sorted(out))


def per_time_alphabets_from_trajs(
    trajectories: Sequence[Trajectory], h: int
) -> Tuple[Tuple[int, ...], ...]:
    trans = core.exercised_transitions(trajectories, h)
    out = []
    for t in range(h):
        bs = tuple(sorted({int(b) for (_, b, _) in trans[t]}))
        if not bs:
            raise ValueError(f"no exercised boundary input at layer {t}")
        out.append(bs)
    return tuple(out)


def robust_td_trajectories(
    step_fn: Callable[[int, int], int],
    trajectories: Sequence[Trajectory],
    h: int,
) -> Tuple[Tuple[Trajectory, ...], Tuple[Tuple[int, ...], ...], proc.BoundaryAutomaton]:
    """Robust time-dependent alphabet abstraction as Cartesian trajectories."""
    S = core.traj_states_layers(trajectories, h)
    B = per_time_alphabets_from_trajs(trajectories, h)
    robust_words = tuple(product(*B))
    robust_trajs = trajs_from_words(step_fn, S[0], robust_words, h)
    automaton = proc.cartesian_alphabet_automaton(
        "robust_td_" + str(len(robust_words)), B, h
    )
    return robust_trajs, B, automaton


def robust_ti_trajectories(
    step_fn: Callable[[int, int], int],
    trajectories: Sequence[Trajectory],
    h: int,
) -> Tuple[Tuple[Trajectory, ...], Tuple[int, ...]]:
    S = core.traj_states_layers(trajectories, h)
    B_t = per_time_alphabets_from_trajs(trajectories, h)
    union = tuple(sorted({b for bs in B_t for b in bs}))
    words = tuple(product(union, repeat=h))
    return trajs_from_words(step_fn, S[0], words, h), union


# ---------------------------------------------------------------------------
# Quotients, interface-faithful quotient, replacement normalisation
# ---------------------------------------------------------------------------


def contextual_quotient(
    trajectories: Sequence[Trajectory],
    w: int,
    h: int,
    trace_modes: Sequence[str],
    final_mode: str,
) -> dict:
    return core.min_contextual_quotient(
        trajectories, h, list(trace_modes), final_mode, w
    )


def interface_faithful_quotient(
    trajectories: Sequence[Trajectory],
    w: int,
    h: int,
    trace_modes: Sequence[str],
    final_mode: str,
) -> dict:
    """Quotient preserving declared observation *and* endpoint-pair interface.

    The trace label is encoded as ``declared_label * 16 + endpoint_pair_code``.
    This is a coupled-valid upper bound: each class determines the emitted
    endpoint pair and the declared trace/final observation.
    """
    def trace_fn(x: int, mode: str) -> int:
        return core.trace_label(x, w, mode) * 16 + core.endpoint_pair_code(x, w)

    return core.min_contextual_quotient(
        trajectories,
        h,
        list(trace_modes),
        final_mode,
        w,
        trace_label_fn=trace_fn,
    )


def interface_faithful_replacement(quot: dict, h: int) -> dict:
    repl = quotient_to_replacement(quot, h)
    interface_outputs = []
    for t in range(h):
        row = {}
        for u, combined in enumerate(quot["trace_class_labels"][t]):
            declared = combined // 16
            epair = combined % 16
            row[int(u)] = int(epair)
            # Keep the declared trace label in the replacement table.
            repl["trace_class_labels"][t][int(u)] = int(declared)
        interface_outputs.append(row)
    repl["interface_outputs"] = interface_outputs
    return repl


def quotient_to_replacement(quot: dict, h: int) -> dict:
    kk = tuple(int(k) for k in quot["class_counts"])
    transition_table = []
    for t in range(h):
        tab: Dict[Tuple[int, int], int] = {}
        for u, row in enumerate(quot["transition_table"][t]):
            for b, nu in row.items():
                tab[(int(u), int(b))] = int(nu)
        transition_table.append(tab)
    trace = [
        {int(u): int(quot["trace_class_labels"][t][u]) for u in range(kk[t])}
        for t in range(h)
    ]
    final = {int(u): int(quot["final_class_labels"][u]) for u in range(kk[h])}
    initial_map = {int(x): int(c) for x, c in quot["class_of"][0].items()}
    return {
        "class_counts": kk,
        "initial_map": initial_map,
        "transition_table": transition_table,
        "trace_class_labels": trace,
        "final_class_labels": final,
        "reachable_states": quot.get("reachable_states"),
    }


def normalise_prescribed_replacement(pres: dict) -> dict:
    kk = tuple(int(k) for k in pres["class_counts"])
    return {
        "class_counts": kk,
        "initial_map": {int(x): int(u) for x, u in pres["initial_map"].items()},
        "transition_table": [
            {(int(u), int(a)): int(nu) for (u, a), nu in tab.items()}
            for tab in pres["transition_table"]
        ],
        "trace_class_labels": [
            {int(u): int(lab) for u, lab in row.items()}
            for row in pres["trace_class_labels"]
        ],
        "final_class_labels": {
            int(u): int(lab) for u, lab in pres["final_class_labels"].items()
        },
        "reachable_states": pres.get("reachable_states"),
    }


def exact_h2_arbitrary_replacement(
    trajectories: Sequence[Trajectory],
    w: int,
    trace_modes: Sequence[str],
    final_mode: str,
    *,
    trace_label_fn=None,
    final_label_fn=None,
) -> dict:
    pres = rp.prescribed_arbitrary_h2(
        trajectories,
        w,
        list(trace_modes),
        final_mode,
        trace_label_fn=trace_label_fn,
        final_label_fn=final_label_fn,
    )
    return normalise_prescribed_replacement(pres)


def extend_transition_tables_total(
    repl: dict, alphabet: Sequence[int] = (0, 1, 2, 3)
) -> dict:
    """Total extension filling unexercised `(u,b)` entries with state 0."""
    kk = tuple(int(k) for k in repl["class_counts"])
    out = dict(repl)
    out["transition_table"] = []
    for t, tab in enumerate(repl["transition_table"]):
        new_tab = dict(tab)
        for u in range(kk[t]):
            for b in alphabet:
                new_tab.setdefault((int(u), int(b)), 0)
        out["transition_table"].append(new_tab)
    return out


# ---------------------------------------------------------------------------
# Open-loop product verification
# ---------------------------------------------------------------------------


def verify_open_loop_replacement(
    automaton: proc.BoundaryAutomaton,
    region_step_fn: Callable[[int, int], int],
    region_trace_fn: Callable[[int, int], int],
    region_final_fn: Callable[[int], int],
    h: int,
    initial_states: Sequence[int],
    repl: dict,
    *,
    collect_rollouts: bool = False,
) -> dict:
    """Exact product rollout over every accepted automaton path x initial state."""
    paths = automaton.paths()
    errors: List[str] = []
    rollouts: List[dict] = []
    initial_map = repl["initial_map"]
    trace_tables = repl["trace_class_labels"]
    trans_tables = repl["transition_table"]
    final_table = repl["final_class_labels"]
    initial_sorted = sorted({int(x) for x in initial_states})

    # Per word, simulate region once (independent of hidden generator path).
    region_by_word_x0: Dict[Tuple[Tuple[int, ...], int], Tuple[List[int], List[int]]] = {}
    for _, word in paths:
        for x0 in initial_sorted:
            key = (word, x0)
            if key in region_by_word_x0:
                continue
            states = [x0]
            x = x0
            for b in word:
                x = region_step_fn(x, b)
                states.append(int(x))
            target_obs = [region_trace_fn(states[t], t) for t in range(h)]
            target_obs.append(region_final_fn(states[h]))
            region_by_word_x0[key] = (states, target_obs)

    for init_q, word in paths:
        for x0 in initial_sorted:
            states, target_obs = region_by_word_x0[(word, x0)]
            u = initial_map.get(int(x0))
            if u is None:
                errors.append(f"path q0={init_q} word={word} x0={x0}: unmapped initial state")
                continue
            u = int(u)
            us: List[int] = []
            obs: List[int] = []
            ok = True
            for t in range(h + 1):
                us.append(u)
                if t < h:
                    if u not in trace_tables[t]:
                        errors.append(f"x0={x0} word={word} t={t}: missing trace label for u={u}")
                        ok = False
                        break
                    obs.append(int(trace_tables[t][u]))
                    key = (u, int(word[t]))
                    if key not in trans_tables[t]:
                        errors.append(f"x0={x0} word={word} t={t}: missing transition {key}")
                        ok = False
                        break
                    u = int(trans_tables[t][key])
                else:
                    if u not in final_table:
                        errors.append(f"x0={x0} word={word} t=h: missing final label for u={u}")
                        ok = False
                        break
                    obs.append(int(final_table[u]))
            if ok and obs != target_obs:
                errors.append(
                    f"x0={x0} word={word}: replacement obs {obs} != region obs {target_obs}"
                )
            if collect_rollouts:
                rollouts.append({
                    "generator_initial": int(init_q),
                    "word": list(word),
                    "initial_block": int(x0),
                    "region_states": list(states),
                    "replacement_states": us,
                    "region_observations": list(target_obs),
                    "replacement_observations": obs,
                })
    return {
        "ok": not errors,
        "errors": errors[:20],
        "path_count": len(paths),
        "initial_state_count": len(initial_sorted),
        "rollout_count": len(paths) * len(initial_sorted),
        "rollouts": rollouts if collect_rollouts else None,
        "validity": "open_loop_product_all_automaton_paths",
    }


# ---------------------------------------------------------------------------
# Feedback-coupled ring verification helpers
# ---------------------------------------------------------------------------


def _exterior_step_after_interface(
    process: proc.FeedbackRingProcess, ext_state: int, epair: int
) -> int:
    """Update exterior cells using the replacement's emitted endpoint pair."""
    g = int(ext_state)
    for p in process.block_positions:
        g &= ~(1 << p)
    left_out = (int(epair) >> 1) & 1
    right_out = int(epair) & 1
    p_left = process.block_positions[0]
    p_right = process.block_positions[-1]
    if left_out:
        g |= 1 << p_left
    else:
        g &= ~(1 << p_left)
    if right_out:
        g |= 1 << p_right
    else:
        g &= ~(1 << p_right)
    ng = 0
    for c in process.exterior_positions:
        left = core.bit(g, (c - 1) % process.N)
        center = core.bit(g, c)
        right = core.bit(g, (c + 1) % process.N)
        y = core.rule_bit(process.cell_rules[c], left, center, right)
        ng |= y << c
    return ng


def region_observations_for_states(
    block_states: Sequence[int],
    w: int,
    h: int,
    trace_modes: Sequence[str],
    final_mode: str,
) -> List[int]:
    obs = [core.trace_label(block_states[t], w, trace_modes[t]) for t in range(h)]
    obs.append(core.final_label(block_states[h], w, final_mode))
    return obs


def verify_coupled_feedback_ring(
    process: proc.FeedbackRingProcess,
    repl: dict,
    trace_modes: Sequence[str],
    final_mode: str,
    *,
    collect_rollouts: bool = False,
) -> dict:
    """Exact coupled product rollout over all initial global configurations."""
    h = process.h
    w = process.w
    rows = proc.feedback_ring_rows(process)
    target_by_global: Dict[int, List[int]] = {}
    for row in rows:
        target_by_global[row["initial_global"]] = region_observations_for_states(
            row["block_states"], w, h, trace_modes, final_mode
        )
    ext_mask = process.exterior_mask()
    errors: List[str] = []
    rollouts: List[dict] = []
    for g0 in process.initial_globals:
        g0 = int(g0)
        x0 = core.extract_positions(g0, process.block_positions)
        target = target_by_global[g0]
        u = repl["initial_map"].get(int(x0))
        if u is None:
            errors.append(f"g0={g0}: initial block state {x0} not mapped")
            continue
        u = int(u)
        ext = g0 & ext_mask
        us: List[int] = []
        eps: List[int] = []
        a_hist: List[int] = []
        obs: List[int] = []
        ok = True
        for t in range(h + 1):
            us.append(u)
            if t < h:
                ep = repl["interface_outputs"][t].get(u)
                if ep is None:
                    errors.append(f"g0={g0} t={t}: missing interface output for u={u}")
                    ok = False
                    break
                ep = int(ep)
                if ep < 0 or ep > 3:
                    errors.append(f"g0={g0} t={t}: invalid endpoint pair code {ep}")
                    ok = False
                    break
                if w == 1 and ((ep >> 1) & 1) != (ep & 1):
                    errors.append(f"g0={g0} t={t}: invalid w=1 endpoint pair {ep}")
                    ok = False
                    break
                declared_lab = repl["trace_class_labels"][t].get(u)
                trace_ep = trace_label_from_endpoint_pair(ep, trace_modes[t])
                if declared_lab is not None and int(declared_lab) != trace_ep:
                    errors.append(
                        f"g0={g0} t={t}: interface {ep} trace {trace_ep} != declared class label {declared_lab}"
                    )
                    ok = False
                    break
                eps.append(ep)
                obs.append(trace_ep)
                L = core.bit(ext, (process.pos - 1) % process.N)
                R = core.bit(ext, (process.pos + w) % process.N)
                a = (L << 1) | R
                a_hist.append(a)
                key = (u, a)
                if key not in repl["transition_table"][t]:
                    errors.append(f"g0={g0} t={t}: missing coupled transition {key}")
                    ok = False
                    break
                u = int(repl["transition_table"][t][key])
                ext = _exterior_step_after_interface(process, ext, ep)
            else:
                if u not in repl["final_class_labels"]:
                    errors.append(f"g0={g0} t=h: missing final label for u={u}")
                    ok = False
                    break
                obs.append(int(repl["final_class_labels"][u]))
        if ok and obs != target:
            errors.append(f"g0={g0}: observations {obs} != region {target}")
        if collect_rollouts:
            rollouts.append({
                "initial_global": g0,
                "initial_block": int(x0),
                "target_observations": list(target),
                "replacement_states": us,
                "interface_outputs": eps,
                "coupled_inputs": a_hist,
                "replacement_observations": obs,
            })
    return {
        "ok": not errors,
        "errors": errors[:20],
        "initial_global_count": len(process.initial_globals),
        "rollout_count": len(process.initial_globals),
        "rollouts": rollouts if collect_rollouts else None,
        "validity": "feedback_coupled_product_all_initial_globals",
    }


def coupled_inputs_constant_interface(
    process: proc.FeedbackRingProcess, g0: int, interface_schedule: Sequence[int]
) -> Tuple[int, Tuple[int, ...]]:
    """Coupled boundary input sequence for an exterior driven by fixed epairs."""
    ext_mask = process.exterior_mask()
    ext = int(g0) & ext_mask
    x0 = core.extract_positions(int(g0), process.block_positions)
    inputs: List[int] = []
    for t in range(process.h):
        L = core.bit(ext, (process.pos - 1) % process.N)
        R = core.bit(ext, (process.pos + process.w) % process.N)
        inputs.append((L << 1) | R)
        ext = _exterior_step_after_interface(process, ext, interface_schedule[t])
    return int(x0), tuple(inputs)


def find_two_state_coupled_h2_replacement(
    process: proc.FeedbackRingProcess,
    trace_modes: Sequence[str],
    final_mode: str,
) -> Optional[dict]:
    """Bounded exact search over constant-interface 2-state h=2 machines.

    Deterministic enumeration of endpoint-output schedules, initial maps and
    first-layer tables; second-layer constraints are solved and the candidate
    is verified in the full coupled product over all initial global
    configurations.  Returns the first verified candidate or ``None``.
    """
    if process.h != 2:
        raise ValueError("two-state coupled search is implemented for h=2")
    if any(bool(tm != "none") for tm in trace_modes):
        return None
    rows = proc.feedback_ring_rows(process)
    target = {
        row["initial_global"]: region_observations_for_states(
            row["block_states"], process.w, process.h, trace_modes, final_mode
        )
        for row in rows
    }
    globals0 = sorted(target)
    finals = {g: target[g][-1] for g in globals0}
    labels = sorted(set(finals.values()))
    if len(labels) != 2:
        return None
    label_to_state = {labels[0]: 0, labels[1]: 1}
    x0_values = sorted({core.extract_positions(g, process.block_positions) for g in globals0})
    ep_choices = (0, 3) if process.w == 1 else (0, 1, 2, 3)
    for eps in product(ep_choices, repeat=2):
        info = {
            g: coupled_inputs_constant_interface(process, g, eps) for g in globals0
        }
        for init_template in product(range(2), repeat=len(x0_values)):
            init_map = {int(x): int(u) for x, u in zip(x0_values, init_template)}
            for t0_flat in product(range(2), repeat=8):
                T0 = {
                    (u, b): int(t0_flat[u * 4 + b])
                    for u in range(2) for b in range(4)
                }
                key_labels: Dict[Tuple[int, int], int] = {}
                ok = True
                for g in globals0:
                    x0, a_hist = info[g]
                    u0 = init_map[x0]
                    u1 = T0[(u0, a_hist[0])]
                    key = (u1, a_hist[1])
                    want = label_to_state[finals[g]]
                    if key in key_labels and key_labels[key] != want:
                        ok = False
                        break
                    key_labels[key] = want
                if not ok:
                    continue
                T1 = {(u, b): 0 for u in range(2) for b in range(4)}
                for key, target_state in key_labels.items():
                    T1[key] = int(target_state)
                repl = {
                    "class_counts": (2, 2, 2),
                    "initial_map": init_map,
                    "transition_table": [T0, T1],
                    "trace_class_labels": [
                        {0: 0, 1: 0}, {0: 0, 1: 0}
                    ],
                    "final_class_labels": {0: labels[0], 1: labels[1]},
                    "interface_outputs": [
                        {0: int(eps[t]), 1: int(eps[t])} for t in range(2)
                    ],
                }
                check = verify_coupled_feedback_ring(
                    process, repl, trace_modes, final_mode
                )
                if check["ok"]:
                    repl["interface_constant_eps"] = [int(x) for x in eps]
                    repl["verification"] = {
                        "ok": True,
                        "initial_global_count": check["initial_global_count"],
                        "rollout_count": check["rollout_count"],
                    }
                    return repl
    return None


def find_one_state_coupled_h2_replacement(
    process: proc.FeedbackRingProcess,
    trace_modes: Sequence[str],
    final_mode: str,
) -> Optional[dict]:
    """Search for a 0-bit (one state per layer) coupled-valid h=2 machine."""
    if process.h != 2:
        raise ValueError("one-state coupled search is implemented for h=2")
    if any(bool(tm != "none") for tm in trace_modes):
        return None
    rows = proc.feedback_ring_rows(process)
    target = {
        row["initial_global"]: region_observations_for_states(
            row["block_states"], process.w, process.h, trace_modes, final_mode
        )
        for row in rows
    }
    labels = sorted({target[g][-1] for g in target})
    if len(labels) != 1:
        return None
    ep_choices = (0, 3) if process.w == 1 else (0, 1, 2, 3)
    for eps in product(ep_choices, repeat=2):
        repl = {
            "class_counts": (1, 1, 1),
            "initial_map": {
                int(x): 0
                for x in sorted({
                    core.extract_positions(g, process.block_positions)
                    for g in target
                })
            },
            "transition_table": [
                {(0, b): 0 for b in range(4)},
                {(0, b): 0 for b in range(4)},
            ],
            "trace_class_labels": [{0: 0}, {0: 0}],
            "final_class_labels": {0: labels[0]},
            "interface_outputs": [{0: int(eps[t])} for t in range(2)],
        }
        check = verify_coupled_feedback_ring(
            process, repl, trace_modes, final_mode
        )
        if check["ok"]:
            repl["interface_constant_eps"] = [int(x) for x in eps]
            repl["verification"] = {
                "ok": True,
                "initial_global_count": check["initial_global_count"],
                "rollout_count": check["rollout_count"],
            }
            return repl
    return None


# ---------------------------------------------------------------------------
# Summary comparisons
# ---------------------------------------------------------------------------


def quotient_summary(
    quot: dict,
    *,
    include_classes: bool = False,
) -> dict:
    out = {
        "class_counts": list(int(k) for k in quot["class_counts"]),
        "max_class_count": int(quot["max_class_count"]),
        "persistent_bits": int(quot["persistent_bits"]),
        "method": quot.get("method"),
        "optimal_sequence_count": quot.get("optimal_sequence_count"),
    }
    if include_classes:
        out["classes"] = quot["classes"]
        out["trace_class_labels"] = quot["trace_class_labels"]
        out["final_class_labels"] = quot["final_class_labels"]
    return out


def open_loop_ca_analysis(
    rule: int,
    w: int,
    h: int,
    automaton: proc.BoundaryAutomaton,
    trace_modes: Sequence[str],
    final_mode: str,
    *,
    initial_states: Optional[Sequence[int]] = None,
    include_classes: bool = False,
) -> dict:
    """Exact actual and robust-alphabet quotient analysis for a CA block."""
    S0 = tuple(sorted(range(1 << w))) if initial_states is None else tuple(sorted(initial_states))
    words = automaton.allowed_words()
    step = lambda x, b: core.block_step(rule, w, x, b)
    actual_trajs = trajs_from_words(step, S0, words, h)
    B_t = automaton.per_time_alphabets()
    # Verify the declared projection equals the trajectory projection.
    traj_B = per_time_alphabets_from_trajs(actual_trajs, h)
    if traj_B != B_t:
        raise AssertionError(f"per-time alphabet mismatch: {traj_B} != {B_t}")
    robust_trajs, B_t2, robust_automaton = robust_td_trajectories(step, actual_trajs, h)
    assert B_t2 == B_t
    robust_ti_trajs, ti_union = robust_ti_trajectories(step, actual_trajs, h)
    q_actual = contextual_quotient(actual_trajs, w, h, trace_modes, final_mode)
    q_robust = contextual_quotient(robust_trajs, w, h, trace_modes, final_mode)
    q_robust_ti = contextual_quotient(robust_ti_trajs, w, h, trace_modes, final_mode)
    q_iface = interface_faithful_quotient(actual_trajs, w, h, trace_modes, final_mode)
    return {
        "rule": rule,
        "w": w,
        "h": h,
        "trace_modes": list(trace_modes),
        "final_mode": final_mode,
        "initial_states": list(S0),
        "process_name": automaton.name,
        "process_family": automaton.family,
        "per_time_alphabets": [list(a) for a in B_t],
        "robust_ti_alphabet": list(ti_union),
        "actual_word_count": simul_word_count(actual_trajs),
        "robust_word_count": robust_automaton.word_count(),
        "actual_unique_trajectory_count": len(actual_trajs),
        "robust_unique_trajectory_count": len(robust_trajs),
        "actual_quotient": quotient_summary(q_actual, include_classes=include_classes),
        "robust_td_quotient": quotient_summary(q_robust, include_classes=include_classes),
        "robust_ti_quotient": quotient_summary(q_robust_ti, include_classes=include_classes),
        "interface_faithful_actual_quotient": quotient_summary(q_iface, include_classes=include_classes),
        "profile_differs": list(q_actual["class_counts"]) != list(q_robust["class_counts"]),
        "persistent_bit_drop": int(q_robust["persistent_bits"]) - int(q_actual["persistent_bits"]),
        "persistent_bit_increase": int(q_actual["persistent_bits"]) - int(q_robust["persistent_bits"]),
        "max_class_count_drop": int(q_robust["max_class_count"]) - int(q_actual["max_class_count"]),
        "_actual_trajs": actual_trajs,
        "_robust_trajs": robust_trajs,
        "_robust_automaton": robust_automaton,
        "_q_actual": q_actual,
        "_q_robust": q_robust,
        "_q_iface": q_iface,
    }


def simul_word_count(trajectories: Sequence[Trajectory]) -> int:
    return len({tuple(inputs) for _, inputs in trajectories})


def feedback_ring_analysis(
    process: proc.FeedbackRingProcess,
    trace_modes: Sequence[str],
    final_mode: str,
    *,
    include_classes: bool = False,
) -> dict:
    """Exact actual/robust quotient analysis for a feedback-coupled ring."""
    rows = proc.feedback_ring_rows(process)
    w, h = process.w, process.h
    actual_trajs = tuple(sorted({
        (tuple(row["block_states"]), tuple(row["inputs"])) for row in rows
    }))
    B_t = per_time_alphabets_from_trajs(actual_trajs, h)
    step = lambda x, b: core.block_step(process.rule, w, x, b)
    robust_trajs, B_t2, robust_automaton = robust_td_trajectories(step, actual_trajs, h)
    robust_ti_trajs, ti_union = robust_ti_trajectories(step, actual_trajs, h)
    q_actual = contextual_quotient(actual_trajs, w, h, trace_modes, final_mode)
    q_robust = contextual_quotient(robust_trajs, w, h, trace_modes, final_mode)
    q_robust_ti = contextual_quotient(robust_ti_trajs, w, h, trace_modes, final_mode)
    q_iface = interface_faithful_quotient(actual_trajs, w, h, trace_modes, final_mode)
    return {
        "process_name": process.name,
        "family": process.family,
        "rule": process.rule,
        "w": w,
        "h": h,
        "N": process.N,
        "pos": process.pos,
        "initial_mode": process.initial_mode,
        "trace_modes": list(trace_modes),
        "final_mode": final_mode,
        "per_time_alphabets": [list(a) for a in B_t],
        "robust_ti_alphabet": list(ti_union),
        "joint_initial_global_count": len(process.initial_globals),
        "actual_unique_trajectory_count": len(actual_trajs),
        "actual_word_count": simul_word_count(actual_trajs),
        "robust_word_count": robust_automaton.word_count(),
        "robust_unique_trajectory_count": len(robust_trajs),
        "actual_quotient": quotient_summary(q_actual, include_classes=include_classes),
        "robust_td_quotient": quotient_summary(q_robust, include_classes=include_classes),
        "robust_ti_quotient": quotient_summary(q_robust_ti, include_classes=include_classes),
        "interface_faithful_actual_quotient": quotient_summary(q_iface, include_classes=include_classes),
        "profile_differs": list(q_actual["class_counts"]) != list(q_robust["class_counts"]),
        "persistent_bit_drop": int(q_robust["persistent_bits"]) - int(q_actual["persistent_bits"]),
        "persistent_bit_increase": int(q_actual["persistent_bits"]) - int(q_robust["persistent_bits"]),
        "max_class_count_drop": int(q_robust["max_class_count"]) - int(q_actual["max_class_count"]),
        "_rows": rows,
        "_actual_trajs": actual_trajs,
        "_robust_trajs": robust_trajs,
        "_q_actual": q_actual,
        "_q_robust": q_robust,
        "_q_iface": q_iface,
    }
