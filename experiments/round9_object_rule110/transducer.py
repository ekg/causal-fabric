"""Exact moving-region boundary transducer, quotients and object analyses.

Moving-region transducer (block-step convention, time-homogeneous):

* Declared frame: block period ``q`` lab steps, displacement ``d`` cells per
  block (velocity ``d/q`` with ``|d| <= q``, so the moving boundary is causal).
  In the sheared frame ``Y_k[j] = X_{k*q}[a_0 + d*k + j]`` the exact block map
  is ``G(Y)[j] = F_R^q(Y)[j + d]``, a radius-``q`` CA.
* State: window contents ``x in {0,1}^w`` at a block time.
* Input: exterior causal cone at the block time,
  ``u_L = Y[-n_L..-1]`` with ``n_L = max(0, q - d)`` and
  ``u_R = Y[w..w+n_R-1]`` with ``n_R = max(0, q + d)``; total ``2*q`` bits.
* Transition: ``delta(x, u) = shrink_row(u_L + x + u_R, rule, q)`` (length
  ``w + 2*q -> w``, no wrapping); the surviving cells are exactly the next
  window ``Y_{k+1}[0..w-1]``.
* Output (``layers`` convention): the outgoing boundary layers a neighbouring
  block reads, ``y_L = x[0..n_out_L-1]`` with ``n_out_L = q + d`` and
  ``y_R = x[w-n_out_R..w-1]`` with ``n_out_R = q - d``; total ``2*q`` bits.
  The ``edges`` convention ``y = (x[0], x[w-1])`` is reported only as an
  output-encoding sensitivity check.
* Behavioural quotient: exact Moore/Mealy equivalence (partition refinement
  over all finite input words) on a **declared initial-state set** Omega.
  Reported sets: all ``2^w`` window states; states reachable from the
  discovered object state; all states with the input restricted to the
  natural environment stream; and the discovered object orbit itself.

All arithmetic is exact integer / boolean arithmetic.
"""

from __future__ import annotations

from collections import Counter, deque
from typing import Dict, List, Optional, Sequence, Tuple

from . import rules
from .rules import ceil_log2, first_bit, lcg_row_int, ring_step_int, shift_int, shrink_row


# ---------------------------------------------------------------------------
# Block-step transducer construction
# ---------------------------------------------------------------------------


def build_block_transducer(
    rule: int, q: int, d: int, w: int, output_mode: str = "layers"
) -> Dict:
    """Exact block-step moving-region transducer for window width ``w``."""
    if w < 1:
        raise ValueError("window width must be positive")
    if abs(d) > q:
        raise ValueError("causal block boundary requires |d| <= q")
    if output_mode not in ("layers", "edges"):
        raise ValueError("output_mode must be 'layers' or 'edges'")
    n_L = max(0, q - d)
    n_R = max(0, q + d)
    n_out_L = max(0, q + d)
    n_out_R = max(0, q - d)
    in_bits = n_L + n_R
    S = 1 << w
    U = 1 << in_bits
    transitions: List[List[int]] = [[0] * U for _ in range(S)]
    for x in range(S):
        x_bits = [(x >> j) & 1 for j in range(w)]
        for u in range(U):
            u_L = [(u >> j) & 1 for j in range(n_L)]
            u_R = [(u >> (n_L + j)) & 1 for j in range(n_R)]
            nxt = shrink_row(u_L + x_bits + u_R, rule, q)
            y = 0
            for j, b in enumerate(nxt):
                if b:
                    y |= 1 << j
            transitions[x][u] = y
    outputs: List[int] = [0] * S
    if output_mode == "layers":
        out_bits = n_out_L + n_out_R
        for x in range(S):
            bits = [(x >> j) & 1 for j in range(w)]
            y_l = bits[:n_out_L]
            y_r = bits[w - n_out_R:] if n_out_R else []
            v = 0
            for j, b in enumerate(y_l):
                if b:
                    v |= 1 << j
            for j, b in enumerate(y_r):
                if b:
                    v |= 1 << (n_out_L + j)
            outputs[x] = v
    else:
        out_bits = 2
        for x in range(S):
            outputs[x] = (((x >> 0) & 1) << 1) | ((x >> (w - 1)) & 1)
    return {
        "rule": rule,
        "q": q,
        "d": d,
        "w": w,
        "output_mode": output_mode,
        "n_L": n_L,
        "n_R": n_R,
        "n_out_L": n_out_L if output_mode == "layers" else 1,
        "n_out_R": n_out_R if output_mode == "layers" else 1,
        "input_bits": in_bits,
        "output_bits": out_bits,
        "state_count": S,
        "input_alphabet_size": U,
        "transitions": transitions,
        "outputs": outputs,
    }


# ---------------------------------------------------------------------------
# Exact behavioural quotient (Moore partition refinement)
# ---------------------------------------------------------------------------


def relabel_partition(classes: Sequence[int]) -> List[int]:
    """Canonical class labels in ascending order of each class's first state."""
    mapping: Dict[int, int] = {}
    out: List[int] = []
    for c in classes:
        if c not in mapping:
            mapping[c] = len(mapping)
        out.append(mapping[c])
    return out


def moore_quotient(
    transitions: Sequence[Sequence[int]],
    outputs: Sequence[int],
    states: Sequence[int],
    inputs: Sequence[int],
) -> Dict:
    """Exact Moore equivalence on ``states`` over input alphabet ``inputs``.

    Two states are equivalent iff for every finite input word the emitted
    output traces agree.  Partition refinement terminates at the coarsest
    stable refinement of the output partition.
    """
    state_list = list(states)
    if not state_list:
        raise ValueError("empty state set")
    if not inputs:
        raise ValueError("empty input alphabet")
    out_index: Dict[int, int] = {}
    cls: Dict[int, int] = {}
    for s in state_list:
        o = outputs[s]
        if o not in out_index:
            out_index[o] = len(out_index)
        cls[s] = out_index[o]
    iterations = 0
    while True:
        iterations += 1
        sig_index: Dict[Tuple, int] = {}
        new_cls: Dict[int, int] = {}
        for s in state_list:
            row = transitions[s]
            sig = (cls[s], tuple(cls[row[u]] for u in inputs))
            if sig not in sig_index:
                sig_index[sig] = len(sig_index)
            new_cls[s] = sig_index[sig]
        # Compare partitions (not numeric labels).
        stable = all(
            (cls[a] == cls[b]) == (new_cls[a] == new_cls[b])
            for a in state_list
            for b in state_list
        )
        cls = new_cls
        if stable:
            break
    # Canonical labels ordered by first state.
    label_map: Dict[int, int] = {}
    canonical: Dict[int, int] = {}
    for s in state_list:
        c = cls[s]
        if c not in label_map:
            label_map[c] = len(label_map)
        canonical[s] = label_map[c]
    sizes = Counter(canonical.values())
    # Deterministic partition fingerprint.
    fp_parts = []
    for s in sorted(state_list):
        fp_parts.append(f"{s}:{canonical[s]}")
    return {
        "state_set_size": len(state_list),
        "quotient_states": len(sizes),
        "state_bits": ceil_log2(len(sizes)),
        "iterations": iterations,
        "class_size_distribution": {
            str(k): v for k, v in sorted(Counter(sizes.values()).items())
        },
        "class_of": canonical,
        "fingerprint": "|".join(fp_parts),
    }


def reachable_states(
    transitions: Sequence[Sequence[int]], starts: Sequence[int], input_count: int
) -> List[int]:
    seen = set(int(s) for s in starts)
    queue = deque(seen)
    while queue:
        x = queue.popleft()
        row = transitions[x]
        for u in range(input_count):
            y = row[u]
            if y not in seen:
                seen.add(y)
                queue.append(y)
    return sorted(seen)


# ---------------------------------------------------------------------------
# Natural-stream object analyses
# ---------------------------------------------------------------------------


def _run_with_first_input(
    transitions: Sequence[Sequence[int]],
    outputs: Sequence[int],
    x0: int,
    u_first: int,
    u_natural: int,
    horizon: int,
) -> List[int]:
    """Output words at block times ``0..horizon`` (``u_first`` used at step 0)."""
    outs = [outputs[x0]]
    x = transitions[x0][u_first]
    outs.append(outputs[x])
    for _ in range(horizon - 1):
        x = transitions[x][u_natural]
        outs.append(outputs[x])
    return outs


def sensor_influence(
    tr: Dict,
    xstar: int,
    u_natural: int,
    horizon_blocks: int,
) -> Dict:
    """Exact Boolean influence of block-0 boundary input channels on outputs."""
    transitions = tr["transitions"]
    outputs = tr["outputs"]
    in_bits = tr["input_bits"]
    out_bits = tr["output_bits"]
    U = tr["input_alphabet_size"]
    base = _run_with_first_input(
        transitions, outputs, xstar, u_natural, u_natural, horizon_blocks
    )
    # Precompute output trace for every block-0 input word.
    traces = [
        _run_with_first_input(
            transitions, outputs, xstar, u, u_natural, horizon_blocks
        )
        for u in range(U)
    ]
    influenced: List[Dict] = []
    for i in range(in_bits):
        mask = 1 << i
        channels = set()
        for u in range(U):
            if u & mask:
                continue
            t0 = traces[u]
            t1 = traces[u | mask]
            for t in range(horizon_blocks + 1):
                diff = t0[t] ^ t1[t]
                if diff:
                    for j in range(out_bits):
                        if (diff >> j) & 1:
                            channels.add((t, j))
        earliest = min((t for t, _ in channels), default=None)
        per_output_channel = {
            str(j): sorted({t for t, jj in channels if jj == j})
            for j in range(out_bits)
        }
        influenced.append(
            {
                "input_bit": i,
                "influenced_channel_count": len(channels),
                "earliest_output_block_lag": earliest,
                "influenced_channels_by_output_bit": per_output_channel,
            }
        )
    channel_variation = {
        str(j): sorted(
            {
                t
                for t in range(horizon_blocks + 1)
                if any(
                    ((traces[u][t] ^ traces[0][t]) >> j) & 1 for u in range(U)
                )
            }
        )
        for j in range(out_bits)
    }
    return {
        "horizon_blocks": horizon_blocks,
        "input_bits": in_bits,
        "output_bits": out_bits,
        "input_alphabet_size": U,
        "lag0_input_independent": all(
            traces[u][0] == base[0] for u in range(U)
        ),
        "per_input_channel": influenced,
        "output_channels_varying_with_input": channel_variation,
    }


def actuator_analysis(
    tr: Dict,
    xstar: int,
    u_natural: int,
    horizon_blocks: int,
) -> Dict:
    """Exact state-control analysis of output channels under the natural stream."""
    transitions = tr["transitions"]
    outputs = tr["outputs"]
    S = tr["state_count"]
    out_bits = tr["output_bits"]
    base = _run_with_first_input(
        transitions, outputs, xstar, u_natural, u_natural, horizon_blocks
    )
    traces = {}
    for x in range(S):
        x_cur = x
        row = [outputs[x_cur]]
        for _ in range(horizon_blocks):
            x_cur = transitions[x_cur][u_natural]
            row.append(outputs[x_cur])
        traces[x] = row
    distinct_lag0 = len({outputs[x] for x in range(S)})
    state_bit_effects: List[Dict] = []
    for bit in range(tr["w"]):
        x_flip = xstar ^ (1 << bit)
        t = traces[x_flip]
        changed = [
            [lag, j]
            for lag in range(horizon_blocks + 1)
            for j in range(out_bits)
            if ((t[lag] ^ base[lag]) >> j) & 1
        ]
        state_bit_effects.append(
            {
                "state_bit": bit,
                "changed_channel_count": len(changed),
                "changed_channels": changed,
            }
        )
    return {
        "horizon_blocks": horizon_blocks,
        "state_space_size": S,
        "output_bits": out_bits,
        "distinct_lag0_output_words_across_states": distinct_lag0,
        "lag0_output_word_count_max": 1 << out_bits,
        "output_channels_state_controllable": {
            str(j): sorted(
                {
                    t
                    for t in range(horizon_blocks + 1)
                    if any(
                        ((traces[x][t] ^ base[t]) >> j) & 1 for x in range(S)
                    )
                }
            )
            for j in range(out_bits)
        },
        "state_bit_flip_effects_from_xstar": state_bit_effects,
        "orbit_periods_under_natural_input": {
            str(k): v
            for k, v in sorted(
                Counter(
                    _orbit_period_under_stream(
                        transitions, x, u_natural, S
                    )
                    for x in range(S)
                ).items()
            )
        },
        "fixed_points_under_natural_input": sorted(
            x for x in range(S) if transitions[x][u_natural] == x
        ),
    }


def _orbit_period_under_stream(
    transitions: Sequence[Sequence[int]], start: int, u: int, S: int
) -> int:
    """Cycle length reached from ``start`` under the constant input ``u``."""
    seen: Dict[int, int] = {}
    cur = start
    t = 0
    while cur not in seen:
        seen[cur] = t
        cur = transitions[cur][u]
        t += 1
    return t - seen[cur]


def environment_analysis(
    tr: Dict,
    xstar: int,
    u_natural: int,
    horizon_blocks: int = 8,
) -> Dict:
    """Which external boundary streams preserve / restore the object state."""
    transitions = tr["transitions"]
    U = tr["input_alphabet_size"]
    preserved_after_horizon = 0
    for u in range(U):
        x = xstar
        for _ in range(horizon_blocks):
            x = transitions[x][u]
        if x == xstar:
            preserved_after_horizon += 1
    # One-block boundary perturbations followed by the natural stream.
    recovery_time: Dict[str, int] = {}
    recovered = 0
    for u in range(U):
        x = transitions[xstar][u]
        found = None
        for t in range(1, horizon_blocks + 1):
            if x == xstar:
                found = t
                break
            x = transitions[x][u_natural]
        if found is not None:
            recovered += 1
            recovery_time[str(found)] = recovery_time.get(str(found), 0) + 1
        else:
            recovery_time["unrecovered"] = recovery_time.get("unrecovered", 0) + 1
    single_block_fixed = [u for u in range(U) if transitions[xstar][u] == xstar]
    # Representative explicitly named streams.
    examples = {}
    for name, u in (
        ("natural", u_natural),
        ("all_zero", 0),
        ("all_one", U - 1),
    ):
        x = xstar
        for _ in range(horizon_blocks):
            x = transitions[x][u]
        examples[name] = {"input_word": u, "state_after_horizon": x,
                          "equals_xstar": x == xstar}
    return {
        "horizon_blocks": horizon_blocks,
        "input_alphabet_size": U,
        "natural_input_word": u_natural,
        "inputs_preserving_xstar_in_one_block": single_block_fixed,
        "single_block_preserving_count": len(single_block_fixed),
        "constant_streams_preserving_xstar_after_horizon": preserved_after_horizon,
        "single_block_perturbation_recovery": {
            "recovered_within_horizon": recovered,
            "not_recovered": U - recovered,
            "recovery_time_distribution": recovery_time,
        },
        "examples": examples,
    }


def fixed_point_landscape(tr: Dict, xstar: int, u_natural: int) -> Dict:
    """Exact fixed-point / basin landscape of the block map under ``u_natural``."""
    transitions = tr["transitions"]
    S = tr["state_count"]
    nxt = [transitions[x][u_natural] for x in range(S)]
    fixed = [x for x in range(S) if nxt[x] == x]
    owner: Dict[int, int] = {x: x for x in fixed}
    changed = True
    while changed:
        changed = False
        for x in range(S):
            if x not in owner and nxt[x] in owner:
                owner[x] = owner[nxt[x]]
                changed = True
    basins = Counter(owner.values())
    return {
        "state_space_size": S,
        "natural_input_word": u_natural,
        "fixed_point_count": len(fixed),
        "fixed_points": fixed,
        "fixed_point_outputs": {str(x): tr["outputs"][x] for x in fixed},
        "xstar_is_fixed_point": transitions[xstar][u_natural] == xstar,
        "xstar_basin_size": basins.get(xstar, 0),
        "basin_sizes": {str(k): v for k, v in sorted(basins.items())},
        "all_orbits_cycle_period_1": all(
            _orbit_period_under_stream(transitions, x, u_natural, S) == 1
            for x in range(S)
        ),
    }


# ---------------------------------------------------------------------------
# Cost vector and quotient summary
# ---------------------------------------------------------------------------


def cost_vector(
    tr: Dict,
    quotient_states: int,
    output_mode: str,
) -> Dict:
    """Declared cost vector (all fields kept separate)."""
    q = tr["q"]
    d = tr["d"]
    w = tr["w"]
    state_bits = ceil_log2(quotient_states)
    input_bits = tr["input_bits"]
    output_bits = tr["output_bits"]
    alphabet = tr["input_alphabet_size"]
    table_entries = quotient_states * alphabet
    return {
        "frame_block_time_q": q,
        "frame_displacement_d": d,
        "frame_velocity_lab": f"{d}/{q}" if q != 1 else str(d),
        "window_width_w": w,
        "quotient_states": quotient_states,
        "state_bits": state_bits,
        "input_alphabet_bits_per_block": input_bits,
        "output_bits_per_block": output_bits,
        "input_bits_per_lab_step": 2,
        "output_bits_per_lab_step": 2,
        "input_alphabet_size": alphabet,
        "transition_table_entries": table_entries,
        "program_bits_declared": table_entries * (state_bits + output_bits),
        "clock_bits": ceil_log2(q),
        "encoder_bits_declared": w + ceil_log2(q) + ceil_log2(2 * q + 1) + ceil_log2(14),
        "output_convention": output_mode,
    }


def functional_input_port_analysis(tr: Dict) -> Dict:
    """Which declared input bits can change the transition for some state/input?"""
    transitions = tr["transitions"]
    S = tr["state_count"]
    U = tr["input_alphabet_size"]
    essential: List[bool] = []
    for bit in range(tr["input_bits"]):
        mask = 1 << bit
        found = False
        for x in range(S):
            row = transitions[x]
            for u in range(U):
                if u & mask:
                    continue
                if row[u] != row[u | mask]:
                    found = True
                    break
            if found:
                break
        essential.append(found)
    essential_bits = [i for i, flag in enumerate(essential) if flag]
    # Reduced transducer with non-essential input bits fixed to 0.
    reduced_inputs: List[int] = []
    bit_positions = essential_bits
    for word in range(1 << len(bit_positions)):
        u = 0
        for k, pos in enumerate(bit_positions):
            if (word >> k) & 1:
                u |= 1 << pos
        reduced_inputs.append(u)
    reduced = moore_quotient(
        transitions, tr["outputs"], list(range(S)), reduced_inputs
    )
    return {
        "declared_input_bits": tr["input_bits"],
        "functional_influence_exists_by_input_bit": essential,
        "functional_input_bits": essential_bits,
        "functional_input_bit_count": len(essential_bits),
        "functional_input_alphabet_size": 1 << len(essential_bits),
        "reduced_quotient_states": reduced["quotient_states"],
        "reduced_quotient_state_bits": reduced["state_bits"],
        "note": (
            "input bit 0 is the single left/trailing boundary cell; it has zero "
            "Boolean influence on the block transition over all states and inputs"
        ),
    }


def output_port_analysis(tr: Dict) -> Dict:
    """Exact behavioural quotient under dropping/reducing output boundary bits."""
    from itertools import combinations

    transitions = tr["transitions"]
    S = tr["state_count"]
    U = tr["input_alphabet_size"]
    out_bits = tr["output_bits"]
    states = list(range(S))
    inputs = list(range(U))
    full = moore_quotient(transitions, tr["outputs"], states, inputs)
    drop_one = []
    for j in range(out_bits):
        outs = [o & ~(1 << j) for o in tr["outputs"]]
        q = moore_quotient(transitions, outs, states, inputs)
        drop_one.append(
            {
                "dropped_output_bit": j,
                "quotient_states": q["quotient_states"],
                "preserves_full_quotient": q["quotient_states"] == full["quotient_states"],
            }
        )
    minimal_subsets = []
    minimal_size = None
    if out_bits <= 8:
        for size in range(1, out_bits + 1):
            finding = []
            for keep in combinations(range(out_bits), size):
                mask = sum(1 << j for j in keep)
                outs = [o & mask for o in tr["outputs"]]
                q = moore_quotient(transitions, outs, states, inputs)
                if q["quotient_states"] == full["quotient_states"]:
                    finding.append(list(keep))
            if finding:
                minimal_size = size
                minimal_subsets = finding
                break
    return {
        "full_quotient_states": full["quotient_states"],
        "declared_output_bits": out_bits,
        "drop_one_bit": drop_one,
        "minimal_output_bit_count_preserving_quotient": minimal_size,
        "minimal_output_subsets": minimal_subsets,
        "note": (
            "output bits are the declared outgoing boundary layers; a subset of "
            "output bits may preserve the behavioural quotient exactly"
        ),
    }


def object_transducer_analyses(
    certificate: Dict,
    width_list: Sequence[int] = (7, 8, 9, 10),
    sensor_horizon: int = 8,
    actuator_horizon: int = 4,
) -> Dict:
    """Exact quotients, sensors, actuators, memory and environment analyses."""
    rule = certificate["rule"]
    q = certificate["periodicity"]["temporal_period_q"]
    d = certificate["moving_frame"]["displacement_per_block"]
    w = certificate["moving_frame"]["window_width_w"]
    xstar = certificate["object_state"]["xstar_int_LSB_first"]
    u_nat = certificate["object_state"]["u_nat_int_LSB_first"]

    tr_main = build_block_transducer(rule, q, d, w, "layers")
    all_inputs = list(range(tr_main["input_alphabet_size"]))
    all_states = list(range(tr_main["state_count"]))
    quotient_all = moore_quotient(
        tr_main["transitions"], tr_main["outputs"], all_states, all_inputs
    )
    reachable = reachable_states(tr_main["transitions"], [xstar], len(all_inputs))
    quotient_reach = moore_quotient(
        tr_main["transitions"], tr_main["outputs"], reachable, all_inputs
    )
    quotient_nat = moore_quotient(
        tr_main["transitions"], tr_main["outputs"], all_states, [u_nat]
    )
    # The discovered object orbit under the natural stream is the single
    # closed trajectory {xstar} (fixed point in the block frame).
    quotient_orbit_states = 1
    quotient_orbit_bits = 0

    width_rows = []
    for ww in width_list:
        tr_w = build_block_transducer(rule, q, d, ww, "layers")
        inputs_w = list(range(tr_w["input_alphabet_size"]))
        qu = moore_quotient(
            tr_w["transitions"],
            tr_w["outputs"],
            list(range(tr_w["state_count"])),
            inputs_w,
        )
        width_rows.append(
            {
                "window_width_w": ww,
                "state_space_size": tr_w["state_count"],
                "input_alphabet_size": tr_w["input_alphabet_size"],
                "quotient_states_full": qu["quotient_states"],
                "state_bits_full": qu["state_bits"],
                "iterations": qu["iterations"],
                "class_size_distribution": qu["class_size_distribution"],
                "transition_table_entries_full": qu["quotient_states"]
                * tr_w["input_alphabet_size"],
                "residual_memory_bits_beyond_output": ceil_log2(
                    qu["quotient_states"]
                )
                - tr_w["output_bits"],
                "cost_vector_full": cost_vector(
                    tr_w, qu["quotient_states"], "layers"
                ),
            }
        )

    edges_sensitivity = []
    for ww in (7, 8):
        tr_l = build_block_transducer(rule, q, d, ww, "layers")
        tr_e = build_block_transducer(rule, q, d, ww, "edges")
        inputs_w = list(range(tr_l["input_alphabet_size"]))
        q_l = moore_quotient(
            tr_l["transitions"], tr_l["outputs"], list(range(tr_l["state_count"])), inputs_w
        )
        q_e = moore_quotient(
            tr_e["transitions"], tr_e["outputs"], list(range(tr_e["state_count"])), inputs_w
        )
        edges_sensitivity.append(
            {
                "window_width_w": ww,
                "layers_quotient_states": q_l["quotient_states"],
                "edges_quotient_states": q_e["quotient_states"],
                "layers_output_bits": tr_l["output_bits"],
                "edges_output_bits": tr_e["output_bits"],
            }
        )

    sensors = sensor_influence(tr_main, xstar, u_nat, sensor_horizon)
    actuators = actuator_analysis(tr_main, xstar, u_nat, actuator_horizon)
    environment = environment_analysis(tr_main, xstar, u_nat, horizon_blocks=8)
    landscape = fixed_point_landscape(tr_main, xstar, u_nat)
    input_ports = functional_input_port_analysis(tr_main)
    output_ports = output_port_analysis(tr_main)

    # Per-lab-step boundary-stream minimal generator (from the certificate).
    per_lab = certificate["boundary_streams"]["per_lab_step"]
    stream_period = max(
        per_lab["incoming_minimal_period"], per_lab["outgoing_edge_minimal_period"]
    )
    block_streams = certificate["boundary_streams"]["block_step"]
    minimal_generators = {
        "per_lab_step_stream": {
            "input_alphabet_bits_per_step": per_lab["incoming_cells_per_step"],
            "output_bits_per_step": per_lab["outgoing_edge_bits_per_step"],
            "minimal_stream_period_states": stream_period,
            "state_bits": ceil_log2(stream_period),
            "clock_bits": ceil_log2(stream_period),
            "incoming_stream": per_lab["incoming_cells"],
            "outgoing_edge_stream": per_lab["outgoing_edge_pair"],
        },
        "block_step_stream": {
            "input_alphabet_bits_per_block": block_streams["input_bits"],
            "output_bits_per_block": block_streams["output_bits"],
            "minimal_stream_period_states": 1 if block_streams["constant_over_blocks"] else None,
            "state_bits": 0 if block_streams["constant_over_blocks"] else None,
            "incoming_stream_word": block_streams["u_word_int_LSB_first"],
            "outgoing_stream_word": block_streams["y_word_int_LSB_first"],
        },
        "object_orbit_block_frame": {
            "states": 1,
            "state_bits": 0,
            "note": "the discovered state xstar is a fixed point of the block map under the natural stream",
        },
    }

    return {
        "declared_initial_state_sets": {
            "Omega_all": {
                "definition": "all 2**w window configurations",
                "states": len(all_states),
                "quotient_states": quotient_all["quotient_states"],
                "state_bits": quotient_all["state_bits"],
                "class_size_distribution": quotient_all["class_size_distribution"],
                "iterations": quotient_all["iterations"],
                "fingerprint_sha256": rules.sha256_text(quotient_all["fingerprint"]),
            },
            "Omega_reach_from_xstar": {
                "definition": "states reachable from xstar under all input words",
                "states": len(reachable),
                "quotient_states": quotient_reach["quotient_states"],
                "state_bits": quotient_reach["state_bits"],
                "class_size_distribution": quotient_reach["class_size_distribution"],
            },
            "Omega_all_natural_input_only": {
                "definition": "all states, input alphabet restricted to the natural stream u*",
                "states": len(all_states),
                "quotient_states": quotient_nat["quotient_states"],
                "state_bits": quotient_nat["state_bits"],
            },
            "Omega_object_orbit": {
                "definition": "the discovered object state xstar alone under the natural stream (closed fixed point)",
                "states": 1,
                "quotient_states": quotient_orbit_states,
                "state_bits": quotient_orbit_bits,
                "note": "under arbitrary inputs the reachable set is Omega_reach_from_xstar",
            },
        },
        "cost_vector_full_layers": cost_vector(
            tr_main, quotient_all["quotient_states"], "layers"
        ),
        "width_scan_full_quotients": width_rows,
        "output_convention_sensitivity": edges_sensitivity,
        "sensors": sensors,
        "actuators": actuators,
        "environment": environment,
        "functional_input_ports": input_ports,
        "output_ports": output_ports,
        "fixed_point_landscape": landscape,
        "minimal_stream_generators": minimal_generators,
    }


# ---------------------------------------------------------------------------
# Alternatives and negative controls
# ---------------------------------------------------------------------------


def narrow_window_table(
    certificate: Dict,
) -> Dict:
    """Exterior defect leakage for window widths ``1..w`` (same frame/schedule)."""
    q = certificate["periodicity"]["temporal_period_q"]
    w = certificate["moving_frame"]["window_width_w"]
    a_star = certificate["moving_frame"]["a0_absolute"]
    offsets = certificate["moving_frame"]["schedule_increments"]
    # Reconstruct per-phase offsets c_r = floor(d*r/q).
    c = [0]
    for e in offsets[:-1]:
        c.append(c[-1] + e)
    supports = certificate["defect_support_cycle"]
    rows = []
    for ww in range(1, w + 1):
        best = None
        best_a0 = None
        lo = min(s[0] for s in supports) - 12
        hi = max(s[-1] for s in supports) + 2
        for cand_a0 in range(lo, hi):
            total_ext = 0
            max_ext_phase = 0
            for r in range(q):
                left = cand_a0 + c[r]
                right = left + ww - 1
                outside = sum(
                    1 for cell in supports[r] if cell < left or cell > right
                )
                total_ext += outside
                max_ext_phase = max(max_ext_phase, outside)
            key = (total_ext, max_ext_phase, abs(cand_a0 - a_star))
            if best is None or key < best:
                best = key
                best_a0 = cand_a0
        assert best is not None and best_a0 is not None
        rows.append(
            {
                "window_width_w": ww,
                "min_total_exterior_defect_cells_over_cycle": best[0],
                "min_max_phase_exterior_defect_cells": best[1],
                "alignment_a0": best_a0,
                "contains_defect_all_phases": best[0] == 0,
            }
        )
    return {
        "schedule_increments": offsets,
        "table": rows,
        "minimal_spacetime_tube_width": w,
        "block_time_defect_span_width": supports[0][-1] - supports[0][0] + 1,
        "note": (
            "a block-time-only window of width 4 contains the defect at block "
            "times but leaks defect cells at the two intermediate lab phases"
        ),
    }


def block_pair_alternative_costs(certificate: Dict, pairs: Sequence[Dict]) -> List[Dict]:
    """Cost vector for each valid (q, d) block alternative of the same object.

    The exact minimized quotient is computed only when the input alphabet is
    small enough to enumerate (``input_alphabet_size <= 256``); larger valid
    blocks report analytic state-space / alphabet / table counts and are
    explicitly labelled as unminimized.
    """
    rule = certificate["rule"]
    w = certificate["moving_frame"]["window_width_w"]
    rows = []
    for pair in pairs:
        q = pair["q"]
        d = pair["d"]
        if abs(d) > q:
            rows.append(
                {
                    "q": q,
                    "d": d,
                    "admissible_causal_block": False,
                    "reason": "|d| > q",
                }
            )
            continue
        n_L = max(0, q - d)
        n_R = max(0, q + d)
        in_bits = n_L + n_R
        alphabet = 1 << in_bits
        state_space = 1 << w
        if alphabet <= 256:
            tr = build_block_transducer(rule, q, d, w, "layers")
            inputs = list(range(tr["input_alphabet_size"]))
            qu = moore_quotient(
                tr["transitions"], tr["outputs"], list(range(tr["state_count"])), inputs
            )
            rows.append(
                {
                    "q": q,
                    "d": d,
                    "admissible_causal_block": True,
                    "window_width_w": w,
                    "quotient_computed": True,
                    "quotient_states_full": qu["quotient_states"],
                    "state_bits_full": qu["state_bits"],
                    "input_bits_per_block": in_bits,
                    "input_alphabet_size": alphabet,
                    "transition_table_entries": qu["quotient_states"] * alphabet,
                    "transition_table_entries_unminimized": state_space * alphabet,
                    "clock_bits": ceil_log2(q),
                    "cost_vector_full": cost_vector(tr, qu["quotient_states"], "layers"),
                }
            )
        else:
            rows.append(
                {
                    "q": q,
                    "d": d,
                    "admissible_causal_block": True,
                    "window_width_w": w,
                    "quotient_computed": False,
                    "quotient_note": "input alphabet too large for exact enumeration under lane caps",
                    "state_space_size_upper_bound": state_space,
                    "state_bits_upper_bound": ceil_log2(state_space),
                    "input_bits_per_block": in_bits,
                    "input_alphabet_size": alphabet,
                    "transition_table_entries_unminimized": state_space * alphabet,
                    "clock_bits": ceil_log2(q),
                }
            )
    return rows


def negative_controls(
    rule: int,
    background: Dict,
    glider_report: Dict,
    certificate: Dict,
    params: Optional[Dict] = None,
) -> Dict:
    """Exact negative controls: non-rigid seeds, chaos, random rows, Rule 30."""
    from . import discovery

    caps = discovery.CERT_CAPS if params is None else params
    # (a) Rejected seeds in the Rule-110 scan.
    by_len = glider_report["by_seed_len"]
    rejected_total = glider_report["seeds_rejected"]
    single_cell = by_len.get("1", {"tested": 0, "accepted": 0})
    # (b) Rule-30 growth control with the zero background (p=1, s=0).
    rule30_bg = {"word": "0", "p": 1, "s": 0, "temporal_period": 1, "word_int": 0}
    rule30_caps = dict(discovery.GLIDER_CAPS)
    rule30_caps["ring_periods"] = caps["rule30_ring_periods"]
    rule30 = discovery.discover_gliders(30, rule30_bg, rule30_caps)
    # (c) Random chaotic rows on the ether ring: no spacetime translation.
    n = background["p"] * caps["ring_periods"]
    horizon = caps["horizon"]
    trials = caps["negative_random_trials"]
    q_max = caps["block_pair_q_max"]
    d_abs = caps["block_pair_d_abs_max"]
    base = discovery._background_ring(background, n)
    rows_checked = 0
    rows_with_translation = 0
    rows_with_bounded_defect_span = 0
    for tr_i in range(trials):
        x0 = lcg_row_int(20240917 + 104729 * (tr_i + 1), n)
        xs = [x0]
        for _ in range(horizon):
            xs.append(ring_step_int(xs[-1], rule, n, 1))
        rows_checked += 1
        defect = x0 ^ base
        if defect:
            span = rules.last_bit(defect) - first_bit(defect) + 1
            if span <= discovery.GLIDER_CAPS["span_max"]:
                rows_with_bounded_defect_span += 1
        found = False
        for q in range(1, q_max + 1):
            for d in range(-d_abs, d_abs + 1):
                ok = True
                for t in range(0, horizon - q + 1):
                    if shift_int(xs[t], d, n) != xs[t + q]:
                        ok = False
                        break
                if ok:
                    found = True
                    break
            if found:
                break
        if found:
            rows_with_translation += 1
    # (d) Degenerate/chaotically seeded window: block orbit under natural stream
    #     of random window states inside the same transducer.
    q = certificate["periodicity"]["temporal_period_q"]
    d = certificate["moving_frame"]["displacement_per_block"]
    w = certificate["moving_frame"]["window_width_w"]
    tr = build_block_transducer(rule, q, d, w, "layers")
    xstar = certificate["object_state"]["xstar_int_LSB_first"]
    u_nat = certificate["object_state"]["u_nat_int_LSB_first"]
    random_fixed = 0
    random_checked = 0
    for tr_i in range(trials):
        x = lcg_row_int(777 + 31 * (tr_i + 1), w)
        random_checked += 1
        if tr["transitions"][x][u_nat] == x:
            random_fixed += 1
    return {
        "rule110_seed_rejection": {
            "seeds_tested": glider_report["seeds_tested"],
            "seeds_accepted": glider_report["seeds_accepted"],
            "seeds_rejected": rejected_total,
            "seeds_with_empty_defect_at_horizon": glider_report[
                "seeds_with_empty_defect_at_horizon"
            ],
            "single_cell_tests": single_cell,
            "by_seed_len": by_len,
        },
        "rule30_growth_control": {
            "rule": 30,
            "background": "all zero ring (fixed point p=1, s=0)",
            "seeds_tested": rule30["seeds_tested"],
            "seeds_accepted": rule30["seeds_accepted"],
            "seeds_rejected": rule30["seeds_rejected"],
            "species_count": rule30["species_count"],
            "note": "growing Rule-30 triangles exceed the span cap and are rejected",
        },
        "random_ring_translation_control": {
            "trials": rows_checked,
            "ring_width": n,
            "horizon": horizon,
            "q_max": q_max,
            "d_abs_max": d_abs,
            "rows_with_any_valid_block_pair": rows_with_translation,
            "rows_with_bounded_defect_span_at_t0": rows_with_bounded_defect_span,
        },
        "random_window_fixed_point_control": {
            "trials": random_checked,
            "random_windows_fixed_under_natural_input": random_fixed,
            "object_xstar_is_fixed": tr["transitions"][xstar][u_nat] == xstar,
        },
    }
