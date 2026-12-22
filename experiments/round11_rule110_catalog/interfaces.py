"""Exact causal moving-window interfaces, Moore quotients and cybernetic summaries.

Per-lab-step moving-window transducer (Round-11 brief convention):

* Declared moving window schedule ``W_t = [a_t, a_t + w - 1]`` with period
  ``q``, displacement ``d`` per period and phase offsets ``c_r``; the schedule
  used for the catalogue is the minimal-width balanced schedule (increments in
  ``{floor(d/q), ceil(d/q)}``).
* State = ``(phase r, window word x in {0,1}^w)``; the phase is a declared
  clock coordinate.
* External input at lab step ``t`` = the row at time ``t`` restricted to
  ``(backward cone of W_{t+1}) \\ W_t``.  With increment
  ``Delta = a_{t+1} - a_t`` the interface has ``n_L = max(0, 1 - Delta)``
  left cells and ``n_R = max(0, 1 + Delta)`` right cells; for
  ``Delta in {-1, 0, 1}`` this is exactly two input bits per lab step:
  ``n_L + n_R = 2``.
* Transition: ``x' = F_R(u_L + x + u_R)`` interior (one local CA step).
* Outputs (two declared readout conventions): the full ``w``-bit window word,
  or the two edge ports ``(x[0], x[w-1])``.
* Minimal boundary transducer = exact Moore partition refinement over all
  states reachable from the species' object phase states under the full input
  alphabet.

Also provides sensor channel counts, actuator/state controllability, memory
residuals, environmental fixed-point/recovery summaries, and a block-step
reference transducer for the minimal catalogue species (independent check of
the Round-9 q=3,d=2,w=7 numbers).

All arithmetic is exact integer / boolean arithmetic.
"""

from __future__ import annotations

from collections import Counter, deque
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from .rules import (
    ceil_log2,
    rational_string,
    sha256_text,
    shrink_row,
    step_bits,
)

INTERFACE_CAPS = {
    "reachable_state_cap": 250000,
    "sensor_horizon_blocks": 3,
    "recovery_horizon_blocks": 3,
    "registration_example_output_bits": 2,
}


def edge_output_int(x: int, w: int) -> int:
    """Declared edge-port readout: bit0 = leftmost cell, bit1 = rightmost."""
    return (x & 1) | (((x >> (w - 1)) & 1) << 1)


def moore_refine(
    ids: Sequence[int],
    row_fn: Callable[[int], Sequence[int]],
    out_fn: Callable[[int], int],
    label: str = "",
) -> Dict:
    """Exact Moore quotient over ``ids``; ``row_fn`` returns next-state ids."""
    state_ids = list(ids)
    n_states = len(state_ids)
    index = {s: i for i, s in enumerate(state_ids)}
    rows = [[index[v] for v in row_fn(s)] for s in state_ids]
    out_vals = [out_fn(s) for s in state_ids]
    mp: Dict[int, int] = {}
    cls = [mp.setdefault(v, len(mp)) for v in out_vals]
    iterations = 0
    while True:
        iterations += 1
        mp2: Dict[Tuple, int] = {}
        new = [0] * n_states
        for i in range(n_states):
            sig = (cls[i],) + tuple(cls[j] for j in rows[i])
            c = mp2.get(sig)
            if c is None:
                c = len(mp2)
                mp2[sig] = c
            new[i] = c
        if len(mp2) == len(mp):
            cls = new
            break
        cls = new
        mp = mp2
    remap: Dict[int, int] = {}
    canon = [0] * n_states
    for i in range(n_states):
        c = cls[i]
        if c not in remap:
            remap[c] = len(remap)
        canon[i] = remap[c]
    class_counts = Counter(canon)
    size_dist = Counter(class_counts.values())
    fingerprint = sha256_text(
        "|".join(f"{state_ids[i]}:{canon[i]}" for i in range(n_states))
    )
    return {
        "label": label,
        "state_set_size": n_states,
        "quotient_states": len(class_counts),
        "iterations": iterations,
        "class_size_distribution": {
            str(k): v for k, v in sorted(size_dist.items())
        },
        "fingerprint_sha256": fingerprint,
        "class_of_index": canon,
        "index_of_state": index,
    }


def _quotient_summary(result: Dict, output_bits: int, selected_ids: Sequence[int]) -> Dict:
    quotient_states = result["quotient_states"]
    state_bits = ceil_log2(quotient_states)
    index = result["index_of_state"]
    canon = result["class_of_index"]
    selected_classes = [canon[index[s]] for s in selected_ids if s in index]
    return {
        "state_set_size": result["state_set_size"],
        "quotient_states": quotient_states,
        "state_bits": state_bits,
        "output_bits": output_bits,
        "residual_bits_state_minus_output": state_bits - output_bits,
        "residual_bits_nonnegative": max(0, state_bits - output_bits),
        "iterations": result["iterations"],
        "class_size_distribution": result["class_size_distribution"],
        "fingerprint_sha256": result["fingerprint_sha256"],
        "object_phase_class_labels": selected_classes,
        "object_phase_classes_distinct": len(set(selected_classes)),
    }


class PerStepGraph:
    """Lazily cached per-step moving-window transition graph."""

    def __init__(self, rule: int, q: int, d: int, w: int, increments: Sequence[int]):
        self.rule = rule
        self.q = q
        self.d = d
        self.w = w
        self.increments = tuple(increments)
        self.size = 1 << w
        self.n_left = [max(0, 1 - delta) for delta in self.increments]
        self.n_right = [max(0, 1 + delta) for delta in self.increments]
        self.input_bits = [self.n_left[r] + self.n_right[r] for r in range(q)]
        self.rows: Dict[int, Tuple[int, ...]] = {}

    def row(self, sid: int) -> Tuple[int, ...]:
        cached = self.rows.get(sid)
        if cached is not None:
            return cached
        r = sid // self.size
        x = sid - r * self.size
        next_phase = (r + 1) % self.q
        base = next_phase * self.size
        out: List[int] = []
        for u in range(1 << self.input_bits[r]):
            x2 = step_bits(
                x, self.w, u, self.n_left[r], self.n_right[r], self.rule
            )
            out.append(base + x2)
        row = tuple(out)
        self.rows[sid] = row
        return row

    def reachable(self, starts: Sequence[int], state_cap: int) -> List[int]:
        seen = set(int(s) for s in starts)
        queue = deque(seen)
        while queue:
            sid = queue.popleft()
            for nxt in self.row(sid):
                if nxt not in seen:
                    seen.add(nxt)
                    if len(seen) > state_cap:
                        raise RuntimeError("reachable state cap exceeded")
                    queue.append(nxt)
        return sorted(seen)


def analyze_species_interface(
    rule: int,
    entry: Dict,
    witness: Dict,
    caps: Dict,
    graph_cache: Dict,
    quotient_cache: Dict,
) -> Dict:
    """Full per-step interface, quotient and cybernetic analysis for a species."""
    q = entry["q"]
    d = entry["d"]
    w = entry["min_window_width_balanced"]
    increments = tuple(entry["balanced_schedule_increments"])
    window_words = witness["window_words"]
    natural_inputs = witness["natural_inputs"]
    n_left_by_phase = witness["n_left_by_phase"]
    n_right_by_phase = witness["n_right_by_phase"]

    graph_key = (rule, q, d, w, increments)
    graph = graph_cache.get(graph_key)
    if graph is None:
        graph = PerStepGraph(rule, q, d, w, increments)
        graph_cache[graph_key] = graph
    if len(set(graph.input_bits)) != 1:
        raise ValueError("per-step input alphabet size must be phase-independent")
    size = graph.size
    starts = [r * size + window_words[r] for r in range(q)]
    reachable = graph.reachable(starts, caps["reachable_state_cap"])
    total_state_space = q * size

    ids_key = sha256_text(",".join(str(s) for s in reachable))

    def out_word(sid: int) -> int:
        return sid % size

    def out_edges(sid: int) -> int:
        return edge_output_int(sid % size, w)

    def get_quotient(output_mode: str, out_fn: Callable[[int], int]) -> Dict:
        cache_key = (graph_key, output_mode, ids_key)
        result = quotient_cache.get(cache_key)
        if result is None:
            result = moore_refine(reachable, graph.row, out_fn, output_mode)
            quotient_cache[cache_key] = result
        return result

    q_word = get_quotient("window_word", out_word)
    q_edges = get_quotient("edge_ports", out_edges)
    quotient_word = _quotient_summary(q_word, w, starts)
    quotient_edges = _quotient_summary(q_edges, 2, starts)

    # Natural input cycle for the object phase states.
    natural_cycle = list(natural_inputs)
    natural_phase_input = natural_cycle[0]
    horizon_steps = caps["sensor_horizon_blocks"] * q

    def edge_trace_from(start_sid: int, first_input: Optional[int], steps: int) -> List[int]:
        sid = start_sid
        out: List[int] = []
        for step in range(steps):
            r = sid // size
            u = first_input if (step == 0 and first_input is not None) else natural_cycle[r]
            sid = graph.row(sid)[u]
            out.append(out_edges(sid))
        return out

    def changed_channels(base: Sequence[int], pert: Sequence[int]) -> int:
        count = 0
        for lag, (a, b) in enumerate(zip(base, pert), start=1):
            for bit in (0, 1):
                if ((a >> bit) & 1) != ((b >> bit) & 1):
                    count += 1
        return count

    object_sid0 = starts[0]
    base_trace = edge_trace_from(object_sid0, None, horizon_steps)

    # Sensors: first-step input bit influence on future edge-output channels.
    input_bits_total = graph.input_bits[0]
    sensor_counts: List[int] = []
    sensor_influences: List[bool] = []
    for bit in range(input_bits_total):
        mask = 1 << bit
        count = 0
        for u in range(1 << input_bits_total):
            pert = edge_trace_from(object_sid0, u ^ mask, horizon_steps)
            ref = edge_trace_from(object_sid0, u, horizon_steps)
            c = changed_channels(ref, pert)
            if c > count:
                count = c
        sensor_counts.append(count)
        sensor_influences.append(count > 0)

    # Actuators: state controllability of edge readout bits over reachable states.
    realized_edges = set()
    left_values = set()
    right_values = set()
    for sid in reachable:
        x = sid % size
        e = edge_output_int(x, w)
        realized_edges.add(e)
        left_values.add(e & 1)
        right_values.add((e >> 1) & 1)
    edge_state_controlled = [len(left_values) == 2, len(right_values) == 2]

    # Single window-bit flips of the object window at phase 0.
    single_flip_counts: List[int] = []
    for bit in range(w):
        pert_sid = window_words[0] ^ (1 << bit)  # phase 0, same offset
        pert_trace = edge_trace_from(pert_sid, None, horizon_steps)
        single_flip_counts.append(changed_channels(base_trace, pert_trace))

    # Environment: constant input preservation of the object orbit.
    preserving_constants: List[int] = []
    for u in range(1 << input_bits_total):
        ok = True
        for r in range(q):
            nxt = step_bits(
                window_words[r], w, u, n_left_by_phase[r], n_right_by_phase[r], rule
            )
            if nxt != window_words[(r + 1) % q]:
                ok = False
                break
        if ok:
            preserving_constants.append(u)

    # Natural-stream block map on reachable phase-0 windows.
    phase0_windows = sorted({sid % size for sid in reachable if sid < size})
    phase0_set = set(phase0_windows)
    nat_map: Dict[int, int] = {}
    for x in phase0_windows:
        sid = x
        for step in range(q):
            r = sid // size
            sid = graph.row(sid)[natural_cycle[r]]
        nat_map[x] = sid % size
    fixed_points = sorted(x for x in phase0_windows if nat_map.get(x) == x)
    # Functional-graph cycle count on phase-0 reachable windows.
    color: Dict[int, int] = {}
    cycles = 0
    for start in phase0_windows:
        if start in color:
            continue
        path: List[int] = []
        index: Dict[int, int] = {}
        cur = start
        while cur not in color and cur not in index:
            index[cur] = len(path)
            path.append(cur)
            cur = nat_map[cur]
        if cur in index:
            cycles += 1
        for v in path:
            color[v] = 1
    # Basin size of the object window within the reachable phase-0 set.
    reverse: Dict[int, List[int]] = {}
    for x, y in nat_map.items():
        reverse.setdefault(y, []).append(x)
    object_window = window_words[0]
    basin = 0
    if object_window in phase0_set:
        seen = {object_window}
        dq = deque([object_window])
        while dq:
            cur = dq.popleft()
            basin += 1
            for pre in reverse.get(cur, []):
                if pre not in seen:
                    seen.add(pre)
                    dq.append(pre)

    # One-block boundary perturbation recovery (first-step input variation).
    recovery_steps = caps["recovery_horizon_blocks"] * q
    recovered: List[int] = []
    for u in range(1 << input_bits_total):
        sid = graph.row(object_sid0)[u]
        for _ in range(recovery_steps - 1):
            r = sid // size
            sid = graph.row(sid)[natural_cycle[r]]
        if sid % size == object_window and (sid // size) == 0:
            recovered.append(u)

    return {
        "frame": {
            "q": q,
            "d": d,
            "lab_velocity": rational_string(d, q),
            "window_width": w,
            "increments": list(increments),
            "input_bits_per_phase": graph.input_bits,
            "input_bits_per_step": graph.input_bits[0],
            "input_alphabet_size": 1 << graph.input_bits[0],
            "output_readouts": {
                "window_word_bits": w,
                "edge_ports_bits": 2,
            },
        },
        "state_space_total": total_state_space,
        "reachable_states_from_object_orbit": len(reachable),
        "reachable_fraction": rational_string(len(reachable), total_state_space),
        "reachable_within_declared_cap": len(reachable)
        <= caps["reachable_state_cap"],
        "object_phase_state_ids": starts,
        "quotients": {
            "window_word": quotient_word,
            "edge_ports": quotient_edges,
        },
        "sensors": {
            "horizon_steps": horizon_steps,
            "horizon_blocks": caps["sensor_horizon_blocks"],
            "input_bit_future_edge_channel_counts": sensor_counts,
            "input_bit_influences_future_edge_output": sensor_influences,
            "natural_input_cycle": natural_cycle,
        },
        "actuators": {
            "edge_bit_state_controlled": edge_state_controlled,
            "edge_words_realized_count": len(realized_edges),
            "edge_words_realized": sorted(realized_edges),
            "single_window_bit_flip_channel_counts": single_flip_counts,
        },
        "memory": {
            "quotient_states_window_readout": quotient_word["quotient_states"],
            "state_bits_window_readout": quotient_word["state_bits"],
            "residual_bits_window_readout": quotient_word["residual_bits_nonnegative"],
            "quotient_states_edge_readout": quotient_edges["quotient_states"],
            "state_bits_edge_readout": quotient_edges["state_bits"],
            "residual_bits_edge_readout": quotient_edges["residual_bits_nonnegative"],
        },
        "environment": {
            "natural_input_cycle": natural_cycle,
            "constant_inputs_preserving_object_orbit": preserving_constants,
            "natural_block_map_phase0_windows": len(phase0_windows),
            "natural_block_map_phase0_fixed_points_count": len(fixed_points),
            "natural_block_map_phase0_fixed_points": fixed_points
            if len(fixed_points) <= 64
            else fixed_points[:64],
            "natural_block_map_phase0_cycles_count": cycles,
            "object_window_is_natural_fixed_point": object_window in fixed_points,
            "object_window_basin_size_within_reachable": basin,
            "recovery_horizon_steps": recovery_steps,
            "first_step_inputs_recovering_object": recovered,
            "first_step_recovered_count": len(recovered),
        },
        "moore_refinement_object_phase_classes": {
            "window_word": quotient_word["object_phase_class_labels"],
            "edge_ports": quotient_edges["object_phase_class_labels"],
            "window_word_distinct": quotient_word["object_phase_classes_distinct"],
            "edge_ports_distinct": quotient_edges["object_phase_classes_distinct"],
        },
    }


def block_step_reference(rule: int, entry: Dict, witness: Dict) -> Dict:
    """Exact block-step q=3 reference transducer for the minimal species.

    Reconstructs the Round-9 block-step convention (state window at block
    times, ``2q`` exterior input bits, ``layers`` output) using the catalogue
    species' own schedule and window.  No shape is hardcoded: the caller passes
    the minimal species entry.
    """
    q = entry["q"]
    d = entry["d"]
    w = entry["min_window_width_balanced"]
    if abs(d) > q:
        raise ValueError("block boundary requires |d| <= q")
    n_left = max(0, q - d)
    n_right = max(0, q + d)
    n_out_left = max(0, q + d)
    n_out_right = max(0, q - d)
    input_bits = n_left + n_right
    output_bits = n_out_left + n_out_right
    states = 1 << w
    input_count = 1 << input_bits
    transitions: List[List[int]] = []
    for x in range(states):
        x_bits = [(x >> j) & 1 for j in range(w)]
        row: List[int] = []
        for u in range(input_count):
            u_left = [(u >> j) & 1 for j in range(n_left)]
            u_right = [(u >> (n_left + j)) & 1 for j in range(n_right)]
            nxt = shrink_row(u_left + x_bits + u_right, rule, q)
            y = 0
            for j, bit in enumerate(nxt):
                if bit:
                    y |= 1 << j
            row.append(y)
        transitions.append(row)
    outputs: List[int] = []
    for x in range(states):
        bits = [(x >> j) & 1 for j in range(w)]
        y = 0
        for j in range(n_out_left):
            if bits[j]:
                y |= 1 << j
        if n_out_right:
            for j in range(n_out_right):
                if bits[w - n_out_right + j]:
                    y |= 1 << (n_out_left + j)
        outputs.append(y)

    all_ids = list(range(states))
    q_all = moore_refine(
        all_ids,
        lambda s: transitions[s],
        lambda s: outputs[s],
        "block_step_layers_all_states",
    )
    quotient_all = {
        "state_set_size": q_all["state_set_size"],
        "quotient_states": q_all["quotient_states"],
        "state_bits": ceil_log2(q_all["quotient_states"]),
        "iterations": q_all["iterations"],
        "class_size_distribution": q_all["class_size_distribution"],
        "fingerprint_sha256": q_all["fingerprint_sha256"],
    }

    object_state = witness["window_words"][0]
    # Reachable set from the object block state under all block inputs.
    seen = {object_state}
    dq = deque([object_state])
    while dq:
        x = dq.popleft()
        for y in transitions[x]:
            if y not in seen:
                seen.add(y)
                dq.append(y)
    reachable = sorted(seen)
    q_reach = moore_refine(
        reachable,
        lambda s: transitions[s],
        lambda s: outputs[s],
        "block_step_layers_reachable",
    )
    quotient_reachable = {
        "state_set_size": q_reach["state_set_size"],
        "quotient_states": q_reach["quotient_states"],
        "state_bits": ceil_log2(q_reach["quotient_states"]),
        "iterations": q_reach["iterations"],
        "class_size_distribution": q_reach["class_size_distribution"],
        "fingerprint_sha256": q_reach["fingerprint_sha256"],
    }

    # Natural block input cells at block time t_can.
    xs = witness["xs"]
    t_can = witness["t_can"]
    a0 = witness["a0"]
    n_ring = entry["ring_width"]
    natural_block_input = 0
    positions = list(range(a0 - n_left, a0)) + list(
        range(a0 + w, a0 + w + n_right)
    )
    for j, pos in enumerate(positions):
        if (xs[t_can] >> (pos % n_ring)) & 1:
            natural_block_input |= 1 << j
    object_fixed = transitions[object_state][natural_block_input] == object_state
    natural_orbit = [object_state]
    cur = object_state
    for _ in range(q + 2):
        cur = transitions[cur][natural_block_input]
        natural_orbit.append(cur)
    orbit_set = sorted(set(natural_orbit))
    q_orbit = moore_refine(
        orbit_set,
        lambda s: [transitions[s][natural_block_input]],
        lambda s: outputs[s],
        "block_step_layers_natural_orbit",
    )

    # Functional input bit influence on the next window over all states/inputs.
    functional_influence = []
    for bit in range(input_bits):
        mask = 1 << bit
        affected = False
        for x in range(states):
            row = transitions[x]
            for u in range(input_count):
                if row[u] != row[u ^ mask]:
                    affected = True
                    break
            if affected:
                break
        functional_influence.append(affected)

    # Fixed points and basins under the natural block input stream.
    nxt_nat = [transitions[x][natural_block_input] for x in range(states)]
    fixed = [x for x in range(states) if nxt_nat[x] == x]
    reverse: Dict[int, List[int]] = {}
    for x, y in enumerate(nxt_nat):
        reverse.setdefault(y, []).append(x)
    basin = 0
    seen_basin = {object_state}
    dq = deque([object_state])
    while dq:
        cur = dq.popleft()
        basin += 1
        for pre in reverse.get(cur, []):
            if pre not in seen_basin:
                seen_basin.add(pre)
                dq.append(pre)

    return {
        "rule": rule,
        "q": q,
        "d": d,
        "w": w,
        "input_bits": input_bits,
        "output_bits": output_bits,
        "states": states,
        "input_alphabet_size": input_count,
        "transition_table_entries": states * input_count,
        "output_convention": "layers",
        "object_block_state": object_state,
        "natural_block_input": natural_block_input,
        "object_is_fixed_under_natural_input": object_fixed,
        "all_states_quotient": quotient_all,
        "reachable_states_from_object": len(reachable),
        "reachable_quotient": quotient_reachable,
        "natural_orbit_states": orbit_set,
        "natural_orbit_quotient_states": q_orbit["quotient_states"],
        "functional_input_bit_influence": functional_influence,
        "functional_input_interface_bits": sum(1 for v in functional_influence if v),
        "fixed_points_under_natural_input": fixed,
        "fixed_points_count": len(fixed),
        "object_basin_size_under_natural_input": basin,
    }
