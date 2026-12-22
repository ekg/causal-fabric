"""Context atlas builders, baselines, searches and memory accounting."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Mapping, Optional, Sequence, Set, Tuple

from . import core
from . import ranks

# ---------------------------------------------------------------------------
# Rule sets and environment catalog
# ---------------------------------------------------------------------------

CURATED_RULES = (0, 18, 30, 45, 54, 60, 90, 102, 110, 150, 170, 204, 240, 255)
HELDOUT_RULES = (1, 2, 4, 22, 50, 76, 94, 104, 126, 146, 160, 184, 210, 226, 250)
ALL_RULES = tuple(range(256))

# Observation modes: (trace_mode, final_mode) for open blocks.
OBS_DEFAULT = ("pair", "full")  # trace+final
OBS_MODES = {
    "trace+final": ("pair", "full"),
    "trace_only": ("pair", "none"),
    "left_trace+final": ("left", "full"),
    "right_trace+final": ("right", "full"),
    "parity_trace+final": ("parity", "full"),
    "final_only": ("none", "full"),
    "parity_trace+parity_final": ("parity", "parity"),
    "left_trace+parity_final": ("left", "parity"),
    "empty": ("none", "none"),
}

# Closed-ring observation modes: (trace_mode, final_mode).
RING_OBS_MODES = {
    "full": ("full", "full"),
    "parity": ("parity", "parity"),
    "site0": ("site0", "site0"),
    "ends": ("ends", "ends"),
    "final_full": ("none", "full"),
    "final_parity": ("none", "parity"),
    "ends+final_full": ("ends", "full"),
    "empty": ("none", "none"),
}

ALPHABET_ALL = (0, 1, 2, 3)


def alphabet_name(alpha: Sequence[int]) -> str:
    return "alpha_" + "_".join(str(b) for b in sorted(alpha))


# Fixed/all-time alphabets used in broad scans.
SCAN_ALPHABETS = [
    (0, 1, 2, 3),
    (0, 1, 2),
    (0, 1, 3),
    (0, 2, 3),
    (1, 2, 3),
    (0, 3),
    (1, 2),
    (0, 1),
    (0, 2),
    (1, 3),
    (2, 3),
    (0,),
    (1,),
    (2,),
    (3,),
]

# Named environments kept in the detailed curated atlas.
DETAILED_ALPHABET_SPECS = [
    ("all_free_boundary_streams", "free_all", (0, 1, 2, 3)),
    ("open_zero_boundary", "zero_boundary", (0,)),
    ("open_fixed_boundary", "fixed_01", (1,)),
    ("open_fixed_boundary", "fixed_10", (2,)),
    ("open_fixed_boundary", "fixed_11", (3,)),
    ("restricted_boundary_alphabet", "alpha_0_3_equal_neighbors", (0, 3)),
    ("restricted_boundary_alphabet", "alpha_1_2_anticorrelated", (1, 2)),
    ("restricted_boundary_alphabet", "alpha_0_1", (0, 1)),
    ("restricted_boundary_alphabet", "alpha_2_3", (2, 3)),
    ("restricted_boundary_alphabet", "alpha_0_2", (0, 2)),
    ("restricted_boundary_alphabet", "alpha_1_3", (1, 3)),
]

FEEDBACK_NAMES = (
    "delay_right_to_left",
    "parity_same_memory",
    "memoryless_left_to_right",
    "memoryless_parity_same",
    "memoryless_cross",
)


def build_named_open_env(
    rule: int,
    w: int,
    h: int,
    spec: Tuple[str, str, Sequence[int]],
    initial_mode: str = "all",
) -> core.EnvironmentTrajectories:
    family, name, alpha = spec
    if initial_mode == "all":
        initial_states = list(range(1 << w))
    elif initial_mode == "zero":
        initial_states = [0]
    else:
        raise KeyError(initial_mode)
    return core.build_open_env(
        rule,
        w,
        h,
        initial_states,
        [tuple(alpha)] * h,
        family=family,
        name=name,
        params={"alphabet": sorted(alpha), "time_homogeneous": True},
    )


def build_time_varying_open_env(
    rule: int,
    w: int,
    h: int,
    alphabets: Sequence[Sequence[int]],
    name: str,
    initial_mode: str = "all",
) -> core.EnvironmentTrajectories:
    if len(alphabets) != h:
        raise ValueError("need one alphabet per step")
    initial_states = list(range(1 << w)) if initial_mode == "all" else [0]
    return core.build_open_env(
        rule,
        w,
        h,
        initial_states,
        alphabets,
        family="restricted_boundary_alphabet_time_varying",
        name=name,
        params={
            "alphabets": [sorted(a) for a in alphabets],
            "time_homogeneous": False,
        },
    )


# ---------------------------------------------------------------------------
# Observation labels and quotient entry construction
# ---------------------------------------------------------------------------


def open_trace_labels_dict(
    S: Sequence[Sequence[int]], trace_mode: str, w: int
) -> List[Dict[int, int]]:
    return [{x: core.trace_label(x, w, trace_mode) for x in S[t]} for t in range(len(S) - 1)]


def open_final_labels_dict(S_h: Sequence[int], final_mode: str, w: int) -> Dict[int, int]:
    return {x: core.final_label(x, w, final_mode) for x in S_h}


def ring_trace_labels_dict(
    S: Sequence[Sequence[int]], trace_mode: str, N: int
) -> List[Dict[int, int]]:
    return [{x: core.ring_observation(x, N, trace_mode) for x in S[t]} for t in range(len(S) - 1)]


def ring_final_labels_dict(S_h: Sequence[int], final_mode: str, N: int) -> Dict[int, int]:
    return {x: core.ring_observation(x, N, final_mode) for x in S_h}


def observation_bit_widths(model: str, trace_mode: str, final_mode: str, size: int) -> Tuple[int, int]:
    if model == "closed_ring":
        def rw(mode: str) -> int:
            return {"full": size, "parity": 1, "site0": 1, "ends": 2, "none": 0}[mode]
        return rw(trace_mode), rw(final_mode)
    tw = {"pair": 2, "left": 1, "right": 1, "parity": 1, "none": 0}[trace_mode]
    fw = {"full": size, "parity": 1, "site0": 1, "siteR": 1, "none": 0}[final_mode]
    return tw, fw


def memory_metrics(
    quot: dict,
    *,
    model: str,
    w: int,
    h: int,
    trace_mode: str,
    final_mode: str,
    alphabet_size: int = 4,
) -> dict:
    class_counts = quot["class_counts"]
    S = quot["reachable_states"]
    trace_bits, final_bits = observation_bit_widths(model, trace_mode, final_mode, w)
    table = quot["transition_table"]
    exercised_entries_by_layer = []
    full_entries_by_layer = []
    table_bits_exercised_by_layer = []
    table_bits_full_by_layer = []
    for t in range(h):
        ex = sum(len(row) for row in table[t])
        full = class_counts[t] * alphabet_size
        nb = core.ceil_log2(max(1, class_counts[t + 1]))
        exercised_entries_by_layer.append(ex)
        full_entries_by_layer.append(full)
        table_bits_exercised_by_layer.append(ex * nb)
        table_bits_full_by_layer.append(full * nb)
    trace_output_bits = sum(class_counts[t] * trace_bits for t in range(h))
    final_output_bits = class_counts[h] * final_bits
    encoder_bits_reachable = sum(
        len(S[t]) * core.ceil_log2(max(1, class_counts[t])) for t in range(h + 1)
    )
    encoder_bits_full_domain = sum(
        (1 << w) * core.ceil_log2(max(1, class_counts[t])) for t in range(h + 1)
    )
    state_input_pairs = 0
    # Count actual distinct (state,b) pairs exercised from reachable states.
    for t in range(h):
        for x in S[t]:
            cid = quot["class_of"][t][x]
            state_input_pairs += len(table[t][cid])
    full_state_bits = w
    full_table_bits_free = (1 << w) * alphabet_size * w
    return {
        "persistent_bits": quot["persistent_bits"],
        "class_counts": class_counts,
        "max_class_count": quot["max_class_count"],
        "reachable_state_counts": [len(s) for s in S],
        "reachable_state_bits_optimistic": max(
            core.ceil_log2(max(1, len(s))) for s in S
        ),
        "full_state_persistent_bits": full_state_bits,
        "full_state_transition_table_bits_free_alphabet": full_table_bits_free,
        "full_state_runtime_cell_evals_per_step": w,
        "quotient_runtime_table_lookup_ops_per_step": 1,
        "quotient_runtime_cell_evals_per_step": 0,
        "quotient_transition_entries_exercised_by_layer": exercised_entries_by_layer,
        "quotient_transition_entries_full_alphabet_by_layer": full_entries_by_layer,
        "quotient_transition_entries_exercised_total": sum(exercised_entries_by_layer),
        "quotient_transition_table_bits_exercised_total": sum(table_bits_exercised_by_layer),
        "quotient_transition_table_bits_full_alphabet_total": sum(table_bits_full_by_layer),
        "trace_output_storage_bits": trace_output_bits,
        "final_output_storage_bits": final_output_bits,
        "encoder_table_bits_reachable": encoder_bits_reachable,
        "encoder_table_bits_full_domain": encoder_bits_full_domain,
        "quotient_total_description_bits_exercised_incl_encoder": (
            sum(table_bits_exercised_by_layer)
            + trace_output_bits
            + final_output_bits
            + encoder_bits_reachable
        ),
        "build_state_input_pairs": state_input_pairs,
        "build_rule_cell_evaluations": state_input_pairs * w,
        "free_clock_assumption": True,
    }


def quotient_entry_open(
    env: core.EnvironmentTrajectories,
    trace_mode: str,
    final_mode: str,
    *,
    verify: bool = True,
) -> dict:
    w = env.width
    h = env.horizon
    q = core.min_contextual_quotient(
        env.trajectories, h, [trace_mode] * h, final_mode, w
    )
    if verify:
        S = q["reachable_states"]
        tl = open_trace_labels_dict(S, trace_mode, w)
        fl = open_final_labels_dict(S[h], final_mode, w)
        ver = core.verify_contextual_quotient(q, env.trajectories, h, tl, fl)
        if not ver["ok"]:
            raise AssertionError(f"quotient verification failed: {ver['errors']}")
    else:
        ver = {"ok": True, "checked": False}
    mem = memory_metrics(
        q,
        model="open_block",
        w=w,
        h=h,
        trace_mode=trace_mode,
        final_mode=final_mode,
        alphabet_size=4,
    )
    return {
        "rule": env.rule,
        "w": w,
        "h": h,
        "environment": env.description,
        "observation": {"trace": trace_mode, "final": final_mode},
        "quotient": {
            "method": q["method"],
            "total_transitions": q["total_transitions"],
            "class_counts": q["class_counts"],
            "max_class_count": q["max_class_count"],
            "persistent_bits": q["persistent_bits"],
            "optimal_sequence_count": q["optimal_sequence_count"],
            "alphabet_by_time": q["alphabet_by_time"],
            "reachable_state_counts": [len(s) for s in q["reachable_states"]],
            "classes": q["classes"],
            "transition_table": [
                [{str(b): nb for b, nb in row.items()} for row in layer]
                for layer in q["transition_table"]
            ],
        },
        "verification": ver,
        "memory": mem,
        "_qv": q,
    }


def quotient_entry_closed(
    rule: int,
    N: int,
    h: int,
    trace_mode: str,
    final_mode: str,
    initial_mode: str = "all",
    *,
    verify: bool = True,
) -> dict:
    trajs = core.build_closed_ring_trajectories(rule, N, h, initial_mode)
    q = core.min_contextual_quotient(
        trajs,
        h,
        [trace_mode] * h,
        final_mode,
        N,
        trace_label_fn=lambda x, mode: core.ring_observation(x, N, mode),
        final_label_fn=lambda x, mode: core.ring_observation(x, N, mode),
    )
    S = q["reachable_states"]
    if verify:
        tl = ring_trace_labels_dict(S, trace_mode, N)
        fl = ring_final_labels_dict(S[h], final_mode, N)
        ver = core.verify_contextual_quotient(q, trajs, h, tl, fl)
        if not ver["ok"]:
            raise AssertionError(f"closed ring quotient verification failed: {ver['errors']}")
    else:
        ver = {"ok": True, "checked": False}
    mem = memory_metrics(
        q,
        model="closed_ring",
        w=N,
        h=h,
        trace_mode=trace_mode,
        final_mode=final_mode,
        alphabet_size=1,
    )
    return {
        "rule": rule,
        "model": "closed_ring",
        "N": N,
        "h": h,
        "initial_mode": initial_mode,
        "observation": {"trace": trace_mode, "final": final_mode},
        "quotient": {
            "method": q["method"],
            "total_transitions": q["total_transitions"],
            "class_counts": q["class_counts"],
            "max_class_count": q["max_class_count"],
            "persistent_bits": q["persistent_bits"],
            "optimal_sequence_count": q["optimal_sequence_count"],
            "reachable_state_counts": [len(s) for s in S],
            "classes": q["classes"],
            "transition_table": [
                [{str(b): nb for b, nb in row.items()} for row in layer]
                for layer in q["transition_table"]
            ],
        },
        "verification": ver,
        "memory": mem,
        "_qv": q,
    }


# ---------------------------------------------------------------------------
# Port entries, static cuts, time cuts, MPO
# ---------------------------------------------------------------------------


def trajectory_port_entries(
    trajectories: Sequence[core.Trajectory], w: int, h: int
) -> List[Dict[Tuple[str, int], int]]:
    out: List[Dict[Tuple[str, int], int]] = []
    seen = set()
    for states, inputs in trajectories:
        vals: Dict[Tuple[str, int], int] = {}
        for i in range(w):
            vals[("I", i)] = core.bit(states[0], i)
        for t in range(h):
            vals[("L", t)] = core.bit(inputs[t], 1)
            vals[("R", t)] = core.bit(inputs[t], 0)
            vals[("LT", t)] = core.bit(states[t], 0)
            vals[("RT", t)] = core.bit(states[t], w - 1)
        for i in range(w):
            vals[("F", i)] = core.bit(states[h], i)
        key = tuple(sorted(vals.items()))
        if key not in seen:
            seen.add(key)
            out.append(vals)
    out.sort(key=lambda d: tuple(sorted(d.items())))
    return out


PORT_ORDER = ("I", "L", "R", "F", "LT", "RT")
PORT_LENGTHS = {"I": None, "L": None, "R": None, "F": None, "LT": None, "RT": None}
FOUR_PARTY_BLOCKS = {
    "left_wall": (("L", False), ("LT", False)),
    "right_wall": (("R", False), ("RT", False)),
    "bottom": (("I", False),),
    "top": (("F", False),),
}
FOUR_PARTY_CUTS = {
    "left_wall": ("left_wall",),
    "right_wall": ("right_wall",),
    "bottom": ("bottom",),
    "top": ("top",),
    "left_wall+right_wall": ("left_wall", "right_wall"),
    "left_wall+bottom": ("left_wall", "bottom"),
    "left_wall+top": ("left_wall", "top"),
}


def group_ports(w: int, h: int, group: str) -> List[Tuple[str, int]]:
    if group == "I":
        return [("I", i) for i in range(w)]
    if group == "F":
        return [("F", i) for i in range(w)]
    if group in ("L", "R", "LT", "RT"):
        return [(group, t) for t in range(h)]
    raise KeyError(group)


def ports_for_party_names(w: int, h: int, names: Sequence[str]) -> List[Tuple[str, int]]:
    out: List[Tuple[str, int]] = []
    for name in names:
        for group, _ in FOUR_PARTY_BLOCKS[name]:
            out.extend(group_ports(w, h, group))
    return out


def complement_ports(
    w: int, h: int, chosen: Sequence[Tuple[str, int]]
) -> List[Tuple[str, int]]:
    chosen_set = set(chosen)
    out: List[Tuple[str, int]] = []
    for group in PORT_ORDER:
        for p in group_ports(w, h, group):
            if p not in chosen_set:
                out.append(p)
    return out


def canonical_port_entries_key(
    entries: Sequence[Mapping[Tuple[str, int], int]], w: int, h: int
) -> tuple:
    ports = []
    for group in PORT_ORDER:
        ports.extend(group_ports(w, h, group))
    return tuple(sorted(ranks.encode_ports(e, ports) for e in entries))


def static_cut_profile(
    entries: Sequence[Mapping[Tuple[str, int], int]],
    w: int,
    h: int,
    *,
    with_spectrum: bool = False,
    compute_crosschecks: bool = True,
    cuts: Optional[Sequence[str]] = None,
) -> dict:
    cut_names = list(cuts) if cuts is not None else list(FOUR_PARTY_CUTS)
    out = {"cuts": {}, "port_ordering": list(PORT_ORDER)}
    for cname in cut_names:
        side_a = ports_for_party_names(w, h, FOUR_PARTY_CUTS[cname])
        side_b = complement_ports(w, h, side_a)
        out["cuts"][cname] = ranks.flattening_summary(
            entries,
            side_a,
            side_b,
            with_spectrum=with_spectrum,
            compute_crosschecks=compute_crosschecks,
        )
    return out


def time_cut_ports(w: int, h: int, t: int) -> Tuple[List[Tuple[str, int]], List[Tuple[str, int]]]:
    past: List[Tuple[str, int]] = [("I", i) for i in range(w)]
    for s in range(t):
        for g in ("L", "R", "LT", "RT"):
            past.append((g, s))
    future: List[Tuple[str, int]] = []
    for s in range(t, h):
        for g in ("L", "R", "LT", "RT"):
            future.append((g, s))
    for i in range(w):
        future.append(("F", i))
    return past, future


def time_cut_profile(
    entries: Sequence[Mapping[Tuple[str, int], int]],
    w: int,
    h: int,
    *,
    compute_crosschecks: bool = True,
) -> list:
    out = []
    for t in range(h + 1):
        past, future = time_cut_ports(w, h, t)
        info = ranks.flattening_summary(
            entries, past, future, with_spectrum=False, compute_crosschecks=compute_crosschecks
        )
        info["t"] = t
        out.append(info)
    return out


def mpo_ordering(w: int, h: int) -> List[Tuple[str, int]]:
    order: List[Tuple[str, int]] = []
    order.extend(("I", i) for i in range(w))
    for t in range(h):
        for g in ("L", "R", "LT", "RT"):
            order.append((g, t))
    order.extend(("F", i) for i in range(w))
    return order


def mpo_profile(
    entries: Sequence[Mapping[Tuple[str, int], int]],
    w: int,
    h: int,
    *,
    compute_crosschecks: bool = True,
) -> dict:
    order = mpo_ordering(w, h)
    cuts = []
    max_rank = 1
    for k in range(1, len(order)):
        a = order[:k]
        b = order[k:]
        info = ranks.flattening_summary(
            entries, a, b, with_spectrum=False, compute_crosschecks=compute_crosschecks
        )
        rank = info["rank"]["rational_rank"]
        max_rank = max(max_rank, rank)
        cuts.append(
            {
                "cut_after": k,
                "prefix_ports": [f"{g}{i}" for g, i in a],
                "suffix_ports": [f"{g}{i}" for g, i in b],
                "rank": info["rank"],
                "matrix_shape": info["matrix_shape"],
            }
        )
    return {
        "ordering": [f"{g}{i}" for g, i in order],
        "cuts": cuts,
        "max_bond_dimension": max_rank,
        "bit_proxy_ceil_log2_max_bond": core.ceil_log2(max_rank) if max_rank > 0 else 0,
        "note": "Exact minimal contiguous MPO bond dimensions for this fixed open-chain ordering are these flattening ranks.",
    }


# ---------------------------------------------------------------------------
# Closed-ring graph tensor static profiles, g, MPO baseline
# ---------------------------------------------------------------------------


def ring_step_state(rule: int, x: int, N: int) -> int:
    y = 0
    for i in range(N):
        l = core.bit(x, (i - 1) % N)
        c = core.bit(x, i)
        r = core.bit(x, (i + 1) % N)
        y |= core.rule_bit(rule, l, c, r) << i
    return y


def ring_graph_entries(rule: int, N: int, steps: int = 1) -> List[Dict[Tuple[str, int], int]]:
    entries = []
    for x in range(1 << N):
        y = x
        for _ in range(steps):
            y = ring_step_state(rule, y, N)
        vals = {}
        for i in range(N):
            vals[("x", i)] = core.bit(x, i)
            vals[("y", i)] = core.bit(y, i)
        entries.append(vals)
    return entries


def ring_graph_cut_profile(
    rule: int,
    N: int,
    blocks: Sequence[Sequence[int]],
    *,
    steps: int = 1,
    with_spectrum: bool = False,
    compute_crosschecks: bool = True,
) -> dict:
    entries = ring_graph_entries(rule, N, steps)
    out = {}
    for idx, block in enumerate(blocks):
        side_a = []
        for cell in block:
            side_a.extend([("x", cell), ("y", cell)])
        side_a_set = set(side_a)
        all_ports = []
        for cell in range(N):
            all_ports.extend([("x", cell), ("y", cell)])
        side_b = [p for p in all_ports if p not in side_a_set]
        out[f"party_{idx}"] = ranks.flattening_summary(
            entries,
            side_a,
            side_b,
            with_spectrum=with_spectrum,
            compute_crosschecks=compute_crosschecks,
        )
        out[f"party_{idx}"]["cells"] = list(block)
    if len(blocks) == 3:
        out["tripartite"] = ranks.tripartite_g_graph_map(
            ranks.linear_part_rows_ring(rule, N), N, [list(b) for b in blocks]
        ) if ranks.affine_form(rule) is not None and N == 3 else None
    return out


def ring_graph_mpo_profile(rule: int, N: int, steps: int = 1) -> dict:
    """Cell-pair cut bond dimensions for fixed ordering (x0,y0,x1,y1,...)."""
    entries = ring_graph_entries(rule, N, steps)
    order = []
    for cell in range(N):
        order.extend([("x", cell), ("y", cell)])
    cuts = []
    max_rank = 1
    for k in range(2, len(order), 2):
        a, b = order[:k], order[k:]
        info = ranks.flattening_summary(entries, a, b, with_spectrum=False, compute_crosschecks=True)
        max_rank = max(max_rank, info["rank"]["rational_rank"])
        cuts.append(
            {
                "cut_after_cells": k // 2,
                "rank": info["rank"],
                "matrix_shape": info["matrix_shape"],
            }
        )
    return {
        "ordering": [f"{g}{i}" for g, i in order],
        "cuts_between_cell_pairs": cuts,
        "max_bond_dimension": max_rank,
        "bit_proxy_ceil_log2_max_bond": core.ceil_log2(max_rank) if max_rank > 0 else 0,
    }


def g_baseline_for_rule(rule: int, N: int = 3) -> dict:
    if N != 3:
        return {"status": "not_computed", "scope": f"N={N} not in N=3 g scope"}
    if ranks.affine_form(rule) is None:
        return {
            "status": "not_defined",
            "reason": "nonlinear rule; one-step graph tensor is not a stabilizer state",
            "scope": "N=3 one-step graph tensor, parties (x_i,y_i)",
        }
    rows = ranks.linear_part_rows_ring(rule, 3)
    res = ranks.tripartite_g_graph_map(rows, 3, [[0], [1], [2]])
    res["status"] = "defined"
    res["scope"] = "N=3 one-step graph tensor, parties (x_i,y_i); affine rule linear part"
    return res


# ---------------------------------------------------------------------------
# Cached baseline tables
# ---------------------------------------------------------------------------

_UNCONTEXTUAL_CACHE: Dict[tuple, dict] = {}
_LINEAR_CACHE: Dict[tuple, Optional[dict]] = {}
_G_CACHE: Dict[tuple, dict] = {}
_STATIC_REL_CACHE: Dict[tuple, dict] = {}
_TIME_CUT_REL_CACHE: Dict[tuple, list] = {}
_MPO_REL_CACHE: Dict[tuple, dict] = {}
_RING_GRAPH_PROFILE_CACHE: Dict[tuple, dict] = {}
_RING_GRAPH_MPO_CACHE: Dict[tuple, dict] = {}
_FREE_ENTRIES_CACHE: Dict[tuple, List[Dict[Tuple[str, int], int]]] = {}


def free_open_entries(rule: int, w: int, h: int) -> List[Dict[Tuple[str, int], int]]:
    key = (rule, w, h)
    if key not in _FREE_ENTRIES_CACHE:
        env = build_named_open_env(
            rule, w, h, ("all_free_boundary_streams", "free_all", ALPHABET_ALL)
        )
        _FREE_ENTRIES_CACHE[key] = trajectory_port_entries(env.trajectories, w, h)
    return _FREE_ENTRIES_CACHE[key]


def relation_key(
    entries: Sequence[Mapping[Tuple[str, int], int]], w: int, h: int
) -> tuple:
    return canonical_port_entries_key(entries, w, h)


def cached_static_cut_profile(
    entries: Sequence[Mapping[Tuple[str, int], int]],
    w: int,
    h: int,
    *,
    with_spectrum: bool = False,
    compute_crosschecks: bool = True,
) -> dict:
    key = (
        relation_key(entries, w, h),
        with_spectrum,
        compute_crosschecks,
    )
    if key not in _STATIC_REL_CACHE:
        _STATIC_REL_CACHE[key] = static_cut_profile(
            entries,
            w,
            h,
            with_spectrum=with_spectrum,
            compute_crosschecks=compute_crosschecks,
        )
    return _STATIC_REL_CACHE[key]


def cached_time_cut_profile(
    entries: Sequence[Mapping[Tuple[str, int], int]],
    w: int,
    h: int,
    *,
    compute_crosschecks: bool = True,
) -> list:
    key = (relation_key(entries, w, h), compute_crosschecks)
    if key not in _TIME_CUT_REL_CACHE:
        _TIME_CUT_REL_CACHE[key] = time_cut_profile(
            entries, w, h, compute_crosschecks=compute_crosschecks
        )
    return _TIME_CUT_REL_CACHE[key]


def cached_mpo_profile(
    entries: Sequence[Mapping[Tuple[str, int], int]],
    w: int,
    h: int,
    *,
    compute_crosschecks: bool = True,
) -> dict:
    key = (relation_key(entries, w, h), compute_crosschecks)
    if key not in _MPO_REL_CACHE:
        _MPO_REL_CACHE[key] = mpo_profile(
            entries, w, h, compute_crosschecks=compute_crosschecks
        )
    return _MPO_REL_CACHE[key]


def cached_ring_graph_profile(
    rule: int, N: int, with_spectrum: bool = True, compute_crosschecks: bool = True
) -> dict:
    key = (rule, N, with_spectrum, compute_crosschecks)
    if key not in _RING_GRAPH_PROFILE_CACHE:
        _RING_GRAPH_PROFILE_CACHE[key] = ring_graph_cut_profile(
            rule,
            N,
            [[i] for i in range(N)],
            with_spectrum=with_spectrum,
            compute_crosschecks=compute_crosschecks,
        )
    return _RING_GRAPH_PROFILE_CACHE[key]


def cached_ring_graph_mpo(rule: int, N: int) -> dict:
    key = (rule, N)
    if key not in _RING_GRAPH_MPO_CACHE:
        _RING_GRAPH_MPO_CACHE[key] = ring_graph_mpo_profile(rule, N)
    return _RING_GRAPH_MPO_CACHE[key]


def cached_g(rule: int, N: int = 3) -> dict:
    key = (rule, N)
    if key not in _G_CACHE:
        _G_CACHE[key] = g_baseline_for_rule(rule, N)
    return _G_CACHE[key]


def minimal_quotient_fields(q: dict) -> dict:
    return {
        "method": q["method"],
        "total_transitions": q["total_transitions"],
        "class_counts": q["class_counts"],
        "max_class_count": q["max_class_count"],
        "persistent_bits": q["persistent_bits"],
        "optimal_sequence_count": q["optimal_sequence_count"],
        "alphabet_by_time": q["alphabet_by_time"],
        "reachable_state_counts": [len(s) for s in q["reachable_states"]],
    }


def uncontextual_summary_open(
    rule: int, w: int, h: int, trace_mode: str, final_mode: str
) -> dict:
    key = (rule, w, h, trace_mode, final_mode)
    if key not in _UNCONTEXTUAL_CACHE:
        env = build_named_open_env(
            rule, w, h, ("all_free_boundary_streams", "free_all", ALPHABET_ALL)
        )
        q = core.min_contextual_quotient(
            env.trajectories, h, [trace_mode] * h, final_mode, w
        )
        _UNCONTEXTUAL_CACHE[key] = minimal_quotient_fields(q)
    return _UNCONTEXTUAL_CACHE[key]


def alphabet_by_time_from_trajectories(
    trajectories: Sequence[core.Trajectory], h: int
) -> List[List[int]]:
    trans = core.exercised_transitions(trajectories, h)
    return [sorted({b for (_, b, _) in trans[t]}) or [0] for t in range(h)]


def initial_all_from_trajectories(
    trajectories: Sequence[core.Trajectory], w: int
) -> bool:
    S0 = sorted({states[0] for states, _ in trajectories})
    return S0 == list(range(1 << w))


def linear_baseline_block(
    rule: int,
    w: int,
    h: int,
    init_all: bool,
    alphabet_by_time: Sequence[Sequence[int]],
    trace_mode: str,
    final_mode: str,
) -> Optional[dict]:
    key = (
        rule,
        w,
        h,
        init_all,
        tuple(tuple(sorted(set(a))) for a in alphabet_by_time),
        trace_mode,
        final_mode,
    )
    if key not in _LINEAR_CACHE:
        _LINEAR_CACHE[key] = ranks.linear_observability_block(
            rule,
            w,
            h,
            init_all=init_all,
            alphabet_by_time=alphabet_by_time,
            trace_mode=trace_mode,
            final_mode=final_mode,
        )
    return _LINEAR_CACHE[key]


def compact_open_entry(
    env: core.EnvironmentTrajectories,
    trace_mode: str,
    final_mode: str,
    *,
    verify: bool = True,
    include_free_baselines: bool = True,
    include_restricted_baselines: bool = False,
    include_linear: bool = True,
) -> dict:
    w = env.width
    h = env.horizon
    q = core.min_contextual_quotient(
        env.trajectories, h, [trace_mode] * h, final_mode, w
    )
    S = q["reachable_states"]
    if verify:
        tl = open_trace_labels_dict(S, trace_mode, w)
        fl = open_final_labels_dict(S[h], final_mode, w)
        ver = core.verify_contextual_quotient(q, env.trajectories, h, tl, fl)
        if not ver["ok"]:
            raise AssertionError(f"quotient verification failed: {ver['errors']}")
        verification_ok = True
    else:
        verification_ok = None
    mem = memory_metrics(
        q,
        model="open_block",
        w=w,
        h=h,
        trace_mode=trace_mode,
        final_mode=final_mode,
        alphabet_size=4,
    )
    entry = {
        "model": "open_block",
        "rule": env.rule,
        "w": w,
        "h": h,
        "environment": env.description,
        "observation": {"trace": trace_mode, "final": final_mode},
        "quotient": minimal_quotient_fields(q),
        "verification_ok": verification_ok,
        "memory_summary": {
            "persistent_bits": mem["persistent_bits"],
            "full_state_persistent_bits": mem["full_state_persistent_bits"],
            "reachable_state_bits_optimistic": mem["reachable_state_bits_optimistic"],
            "quotient_transition_entries_exercised_total": mem[
                "quotient_transition_entries_exercised_total"
            ],
            "quotient_transition_table_bits_exercised_total": mem[
                "quotient_transition_table_bits_exercised_total"
            ],
            "quotient_total_description_bits_exercised_incl_encoder": mem[
                "quotient_total_description_bits_exercised_incl_encoder"
            ],
            "full_state_transition_table_bits_free_alphabet": mem[
                "full_state_transition_table_bits_free_alphabet"
            ],
        },
    }
    # Static comparison baselines of the free w x h block relation.  These
    # are cached per (rule,w,h) and repeated compactly in each entry so the
    # comparison is explicit; full spectra/profiles are in baselines_*.json.
    free_entries = free_open_entries(env.rule, w, h)
    free_cut = cached_static_cut_profile(
        free_entries, w, h, with_spectrum=False, compute_crosschecks=True
    )
    free_time = cached_time_cut_profile(free_entries, w, h, compute_crosschecks=True)
    free_mpo = cached_mpo_profile(free_entries, w, h, compute_crosschecks=True)
    entry["free_static_cut_ranks"] = {
        k: free_cut["cuts"][k]["rank"]["rational_rank"] for k in free_cut["cuts"]
    }
    entry["free_time_cut_ranks"] = [
        x["rank"]["rational_rank"] for x in free_time
    ]
    entry["free_time_cut_bit_proxy"] = max(
        (x["bit_proxy_ceil_log2_rank"] for x in free_time), default=0
    )
    entry["free_mpo_max_bond_dimension"] = free_mpo["max_bond_dimension"]
    entry["free_mpo_bit_proxy"] = free_mpo["bit_proxy_ceil_log2_max_bond"]
    uq = uncontextual_summary_open(env.rule, w, h, trace_mode, final_mode)
    entry["uncontextual_quotient"] = {
        "persistent_bits": uq["persistent_bits"],
        "max_class_count": uq["max_class_count"],
        "class_counts": uq["class_counts"],
    }
    if include_linear:
        init_all = initial_all_from_trajectories(env.trajectories, w)
        alph = alphabet_by_time_from_trajectories(env.trajectories, h)
        lin = linear_baseline_block(
            env.rule, w, h, init_all, alph, trace_mode, final_mode
        )
        entry["linear_observability_block"] = (
            None
            if lin is None
            else {
                "field": lin["field"],
                "method": lin["method"],
                "persistent_bits": lin["persistent_bits"],
                "implied_max_classes": lin["implied_max_classes"],
                "init_all_assumption": init_all,
                "alphabet_by_time": alph,
                "note": "GF(2) linear observability of the affine open block using the per-time input union; for coupled contexts this ignores environment-state coupling.",
            }
        )
    gres = cached_g(env.rule, 3)
    entry["g_N3_t1"] = (
        {"status": "defined", "g": gres.get("g"), "s_A_s_B_s_C_bits": gres.get("s_bits")}
        if gres.get("status") == "defined"
        else {"status": gres.get("status")}
    )
    if include_restricted_baselines:
        entries = trajectory_port_entries(env.trajectories, w, h)
        rcut = cached_static_cut_profile(
            entries, w, h, with_spectrum=False, compute_crosschecks=True
        )
        rtime = cached_time_cut_profile(entries, w, h, compute_crosschecks=True)
        rmpo = cached_mpo_profile(entries, w, h, compute_crosschecks=True)
        entry["restricted_static_cut_ranks"] = {
            k: rcut["cuts"][k]["rank"]["rational_rank"] for k in rcut["cuts"]
        }
        entry["restricted_time_cut_ranks"] = [
            x["rank"]["rational_rank"] for x in rtime
        ]
        entry["restricted_mpo_max_bond_dimension"] = rmpo["max_bond_dimension"]
        entry["restricted_mpo_bit_proxy"] = rmpo["bit_proxy_ceil_log2_max_bond"]
    return entry


def compact_closed_entry(
    rule: int,
    N: int,
    h: int,
    trace_mode: str,
    final_mode: str,
    initial_mode: str = "all",
    *,
    verify: bool = True,
) -> dict:
    trajs = core.build_closed_ring_trajectories(rule, N, h, initial_mode)
    q = core.min_contextual_quotient(
        trajs,
        h,
        [trace_mode] * h,
        final_mode,
        N,
        trace_label_fn=lambda x, mode: core.ring_observation(x, N, mode),
        final_label_fn=lambda x, mode: core.ring_observation(x, N, mode),
    )
    S = q["reachable_states"]
    if verify:
        tl = ring_trace_labels_dict(S, trace_mode, N)
        fl = ring_final_labels_dict(S[h], final_mode, N)
        ver = core.verify_contextual_quotient(q, trajs, h, tl, fl)
        if not ver["ok"]:
            raise AssertionError(f"closed ring verification failed: {ver['errors']}")
        verification_ok = True
    else:
        verification_ok = None
    mem = memory_metrics(
        q,
        model="closed_ring",
        w=N,
        h=h,
        trace_mode=trace_mode,
        final_mode=final_mode,
        alphabet_size=1,
    )
    # Uncontextual closed-ring baseline: full-state observation at all layers.
    key = ("closed_uncontextual", rule, N, h, initial_mode)
    if key not in _UNCONTEXTUAL_CACHE:
        qfull = core.min_contextual_quotient(
            trajs,
            h,
            ["full"] * h,
            "full",
            N,
            trace_label_fn=lambda x, mode: core.ring_observation(x, N, mode),
            final_label_fn=lambda x, mode: core.ring_observation(x, N, mode),
        )
        _UNCONTEXTUAL_CACHE[key] = minimal_quotient_fields(qfull)
    g = cached_g(rule, N)
    rg = cached_ring_graph_profile(rule, N, with_spectrum=False, compute_crosschecks=True) if N == 3 else None
    rmpo = cached_ring_graph_mpo(rule, N) if N == 3 else None
    return {
        "model": "closed_ring",
        "rule": rule,
        "N": N,
        "h": h,
        "initial_mode": initial_mode,
        "observation": {"trace": trace_mode, "final": final_mode},
        "quotient": minimal_quotient_fields(q),
        "verification_ok": verification_ok,
        "memory_summary": {
            "persistent_bits": mem["persistent_bits"],
            "full_state_persistent_bits": mem["full_state_persistent_bits"],
            "reachable_state_bits_optimistic": mem["reachable_state_bits_optimistic"],
            "quotient_transition_entries_exercised_total": mem[
                "quotient_transition_entries_exercised_total"
            ],
            "quotient_transition_table_bits_exercised_total": mem[
                "quotient_transition_table_bits_exercised_total"
            ],
            "quotient_total_description_bits_exercised_incl_encoder": mem[
                "quotient_total_description_bits_exercised_incl_encoder"
            ],
            "full_state_transition_table_bits_free_alphabet": mem[
                "full_state_transition_table_bits_free_alphabet"
            ],
        },
        "uncontextual_quotient": _UNCONTEXTUAL_CACHE[key],
        "g_N3_t1": g,
        "ring_graph_static_cut_ranks_N3": (
            None
            if rg is None
            else {
                f"party_{i}": rg[f"party_{i}"]["rank"]["rational_rank"]
                for i in range(N)
            }
        ),
        "ring_graph_mpo_max_bond_N3": (
            None if rmpo is None else rmpo["max_bond_dimension"]
        ),
    }


# ---------------------------------------------------------------------------
# Compact mini summaries and exhaustive scans
# ---------------------------------------------------------------------------


def mini_quot(q: dict) -> dict:
    return {
        "pb": q["persistent_bits"],
        "mcc": q["max_class_count"],
        "cc": q["class_counts"],
        "method": q["method"],
        "opt": q["optimal_sequence_count"],
    }


def mini_open(
    rule: int,
    w: int,
    h: int,
    spec: Tuple[str, str, Sequence[int]],
    trace_mode: str = "pair",
    final_mode: str = "full",
    initial_mode: str = "all",
) -> dict:
    env = build_named_open_env(rule, w, h, spec, initial_mode=initial_mode)
    q = core.min_contextual_quotient(
        env.trajectories, h, [trace_mode] * h, final_mode, w
    )
    return mini_quot(q)


def build_all256_w2h1() -> dict:
    out: dict = {"model": "open_block", "w": 2, "h": 1, "sections": {}}
    sec = out["sections"]
    sec["alphabets_default_trace_final"] = {}
    for alpha in SCAN_ALPHABETS:
        name = alphabet_name(alpha)
        sec["alphabets_default_trace_final"][name] = {
            str(r): mini_open(
                r,
                2,
                1,
                ("restricted_boundary_alphabet", name, alpha),
            )
            for r in ALL_RULES
        }
    sec["observation_restrictions"] = {}
    for alpha, ename in (
        (ALPHABET_ALL, "free_all"),
        ((0,), "zero"),
        ((0, 3), "alpha_0_3"),
    ):
        sec["observation_restrictions"][ename] = {}
        for oname, (tm, fm) in OBS_MODES.items():
            spec = (
                "all_free_boundary_streams" if ename == "free_all" else
                ("open_zero_boundary" if ename == "zero" else "restricted_boundary_alphabet"),
                ename,
                alpha,
            )
            sec["observation_restrictions"][ename][oname] = {
                str(r): mini_open(
                    r, 2, 1, spec, trace_mode=tm, final_mode=fm
                )
                for r in ALL_RULES
            }
    sec["periodic_homogeneous_ring"] = {}
    for N in (3, 4, 5):
        sec["periodic_homogeneous_ring"][f"N{N}_all"] = {
            str(r): mini_quot(
                core.min_contextual_quotient(
                    core.build_ring_env(r, 2, 1, N, pos=0, initial_mode="all").trajectories,
                    1,
                    ["pair"],
                    "full",
                    2,
                )
            )
            for r in ALL_RULES
        }
    sec["periodic_ring_block_zero_ext_all"] = {
        "N3_all": {
            str(r): mini_quot(
                core.min_contextual_quotient(
                    core.build_ring_env(
                        r, 2, 1, 3, pos=0, initial_mode="block_zero_ext_all"
                    ).trajectories,
                    1,
                    ["pair"],
                    "full",
                    2,
                )
            )
            for r in ALL_RULES
        }
    }
    sec["feedback"] = {}
    for fname in FEEDBACK_NAMES:
        sec["feedback"][fname] = {
            str(r): mini_quot(
                core.min_contextual_quotient(
                    core.build_feedback_env(r, 2, 1, fname, "all").trajectories,
                    1,
                    ["pair"],
                    "full",
                    2,
                )
            )
            for r in ALL_RULES
        }
    return out


def build_all256_w3h1() -> dict:
    out: dict = {"model": "open_block", "w": 3, "h": 1, "sections": {}}
    sec = out["sections"]
    sec["alphabets_default_trace_final"] = {}
    for alpha in SCAN_ALPHABETS:
        name = alphabet_name(alpha)
        sec["alphabets_default_trace_final"][name] = {
            str(r): mini_open(
                r,
                3,
                1,
                ("restricted_boundary_alphabet", name, alpha),
            )
            for r in ALL_RULES
        }
    sec["observation_restrictions"] = {}
    for alpha, ename in (
        (ALPHABET_ALL, "free_all"),
        ((0,), "zero"),
        ((0, 3), "alpha_0_3"),
    ):
        sec["observation_restrictions"][ename] = {}
        for oname, (tm, fm) in OBS_MODES.items():
            spec = (
                "all_free_boundary_streams" if ename == "free_all" else
                ("open_zero_boundary" if ename == "zero" else "restricted_boundary_alphabet"),
                ename,
                alpha,
            )
            sec["observation_restrictions"][ename][oname] = {
                str(r): mini_open(
                    r, 3, 1, spec, trace_mode=tm, final_mode=fm
                )
                for r in ALL_RULES
            }
    sec["periodic_homogeneous_ring"] = {}
    for N in (4, 5):
        sec["periodic_homogeneous_ring"][f"N{N}_all"] = {
            str(r): mini_quot(
                core.min_contextual_quotient(
                    core.build_ring_env(r, 3, 1, N, pos=0, initial_mode="all").trajectories,
                    1,
                    ["pair"],
                    "full",
                    3,
                )
            )
            for r in ALL_RULES
        }
    sec["feedback"] = {}
    for fname in FEEDBACK_NAMES:
        sec["feedback"][fname] = {
            str(r): mini_quot(
                core.min_contextual_quotient(
                    core.build_feedback_env(r, 3, 1, fname, "all").trajectories,
                    1,
                    ["pair"],
                    "full",
                    3,
                )
            )
            for r in ALL_RULES
        }
    return out


def build_all256_w2h2_ring_and_scan() -> dict:
    out: dict = {"model": "open_block", "w": 2, "h": 2, "sections": {}}
    sec = out["sections"]
    sec["alphabets_default_trace_final"] = {}
    for alpha in [(0, 1, 2, 3), (0,), (0, 3), (1, 2), (0, 1)]:
        name = alphabet_name(alpha)
        sec["alphabets_default_trace_final"][name] = {
            str(r): mini_open(
                r,
                2,
                2,
                ("restricted_boundary_alphabet", name, alpha),
            )
            for r in ALL_RULES
        }
    sec["periodic_homogeneous_ring_N3_all"] = {
        str(r): mini_quot(
            core.min_contextual_quotient(
                core.build_ring_env(r, 2, 2, 3, pos=0, initial_mode="all").trajectories,
                2,
                ["pair", "pair"],
                "full",
                2,
            )
        )
        for r in ALL_RULES
    }
    return out


def build_all256_closed_ring() -> dict:
    out: dict = {"model": "closed_ring", "sections": {}}
    sec = out["sections"]
    for N in (3, 4):
        sec[f"N{N}_h1"] = {}
        for oname, (tm, fm) in RING_OBS_MODES.items():
            sec[f"N{N}_h1"][oname] = {}
            for r in ALL_RULES:
                trajs = core.build_closed_ring_trajectories(r, N, 1, "all")
                q = core.min_contextual_quotient(
                    trajs,
                    1,
                    [tm],
                    fm,
                    N,
                    trace_label_fn=lambda x, m: core.ring_observation(x, N, m),
                    final_label_fn=lambda x, m: core.ring_observation(x, N, m),
                )
                sec[f"N{N}_h1"][oname][str(r)] = mini_quot(q)
    sec["N3_h2"] = {}
    for oname in ("full", "parity", "site0", "ends", "final_full", "final_parity", "empty"):
        tm, fm = RING_OBS_MODES[oname]
        sec["N3_h2"][oname] = {}
        for r in ALL_RULES:
            trajs = core.build_closed_ring_trajectories(r, 3, 2, "all")
            q = core.min_contextual_quotient(
                trajs,
                2,
                [tm, tm],
                fm,
                3,
                trace_label_fn=lambda x, m: core.ring_observation(x, 3, m),
                final_label_fn=lambda x, m: core.ring_observation(x, 3, m),
            )
            sec["N3_h2"][oname][str(r)] = mini_quot(q)
    sec["N5_h1_selected"] = {}
    for oname in ("full", "parity", "site0", "final_full", "final_parity"):
        tm, fm = RING_OBS_MODES[oname]
        sec["N5_h1_selected"][oname] = {}
        for r in ALL_RULES:
            trajs = core.build_closed_ring_trajectories(r, 5, 1, "all")
            q = core.min_contextual_quotient(
                trajs,
                1,
                [tm],
                fm,
                5,
                trace_label_fn=lambda x, m: core.ring_observation(x, 5, m),
                final_label_fn=lambda x, m: core.ring_observation(x, 5, m),
            )
            sec["N5_h1_selected"][oname][str(r)] = mini_quot(q)
    return out


# ---------------------------------------------------------------------------
# Cut-spectrum collision and separation search
# ---------------------------------------------------------------------------


def spectrum_signature(profile: dict, cuts: Sequence[str]) -> tuple:
    sig = []
    for cname in cuts:
        c = profile["cuts"][cname]
        spec = c["spectrum"]
        sig.append(
            (
                cname,
                c["rank"]["rational_rank"],
                tuple(c["matrix_shape"]),
                spec["gram_side"],
                spec["gram_dim"],
                tuple(spec["gram_charpoly_coefficients"]),
            )
        )
    return tuple(sig)


def build_cut_spectra_w2h1() -> dict:
    full_groups: Dict[tuple, List[int]] = {}
    party_groups: Dict[tuple, List[int]] = {}
    per_rule = {}
    for r in ALL_RULES:
        entries = free_open_entries(r, 2, 1)
        prof = cached_static_cut_profile(
            entries, 2, 1, with_spectrum=True, compute_crosschecks=True
        )
        sig_full = spectrum_signature(prof, list(FOUR_PARTY_CUTS))
        sig_party = spectrum_signature(
            prof, ["left_wall", "right_wall", "bottom", "top"]
        )
        full_groups.setdefault(sig_full, []).append(r)
        party_groups.setdefault(sig_party, []).append(r)
        mpo = cached_mpo_profile(entries, 2, 1, compute_crosschecks=True)
        per_rule[str(r)] = {
            "cuts": {
                cname: {
                    "matrix_shape": c["matrix_shape"],
                    "rank": c["rank"],
                    "spectrum": c["spectrum"],
                }
                for cname, c in prof["cuts"].items()
            },
            "signature_full_7cut": [list(x) for x in sig_full],
            "signature_party_4cut": [list(x) for x in sig_party],
            "free_mpo_max_bond_dimension": mpo["max_bond_dimension"],
            "free_mpo_bit_proxy": mpo["bit_proxy_ceil_log2_max_bond"],
            "free_mpo_cut_ranks": [
                c["rank"]["rational_rank"] for c in mpo["cuts"]
            ],
        }
    def group_summary(groups):
        members = sorted(
            [sorted(v) for v in groups.values() if len(v) > 1], key=lambda g: (g[0], len(g))
        )
        sizes = {}
        for v in groups.values():
            sizes[str(len(v))] = sizes.get(str(len(v)), 0) + 1
        return {
            "num_rules": len(ALL_RULES),
            "num_distinct_signatures": len(groups),
            "num_collision_groups": len(members),
            "largest_group": max(len(v) for v in groups.values()),
            "group_size_histogram": {k: sizes[k] for k in sorted(sizes, key=int)},
            "collision_groups": members,
        }
    return {
        "domain": "all 256 elementary rules; open block w=2,h=1; free boundary all four streams; init all; trace+final",
        "full_7cut": group_summary(full_groups),
        "party_4cut": group_summary(party_groups),
        "per_rule": per_rule,
    }


def build_ring_n3_graph_spectra() -> dict:
    groups: Dict[tuple, List[int]] = {}
    per_rule = {}
    for r in ALL_RULES:
        prof = cached_ring_graph_profile(
            r, 3, with_spectrum=True, compute_crosschecks=True
        )
        sig = []
        for i in range(3):
            c = prof[f"party_{i}"]
            spec = c["spectrum"]
            sig.append(
                (
                    f"party_{i}",
                    c["rank"]["rational_rank"],
                    tuple(c["matrix_shape"]),
                    spec["gram_side"],
                    spec["gram_dim"],
                    tuple(spec["gram_charpoly_coefficients"]),
                )
            )
        sig_t = tuple(sig)
        groups.setdefault(sig_t, []).append(r)
        mpo = cached_ring_graph_mpo(r, 3)
        per_rule[str(r)] = {
            "party_cuts": {
                f"party_{i}": {
                    "matrix_shape": prof[f"party_{i}"]["matrix_shape"],
                    "rank": prof[f"party_{i}"]["rank"],
                    "spectrum": prof[f"party_{i}"]["spectrum"],
                }
                for i in range(3)
            },
            "signature_3party": [list(x) for x in sig_t],
            "g": cached_g(r, 3),
            "ring_graph_mpo_max_bond_dimension": mpo["max_bond_dimension"],
            "ring_graph_mpo_cut_ranks": [
                c["rank"]["rational_rank"] for c in mpo["cuts_between_cell_pairs"]
            ],
        }
    members = sorted(
        [sorted(v) for v in groups.values() if len(v) > 1], key=lambda g: (g[0], len(g))
    )
    return {
        "domain": "all 256 elementary rules; N=3 periodic ring one-step graph tensor; parties cells (x_i,y_i)",
        "num_distinct_signatures": len(groups),
        "num_collision_groups": len(members),
        "largest_group": max(len(v) for v in groups.values()),
        "collision_groups": members,
        "per_rule": per_rule,
    }


def _context_map_w2h1(scan_w2h1: dict) -> Dict[str, Dict[int, tuple]]:
    """Flatten scan into context_name -> rule -> (pb, mcc, tuple(cc))."""
    out: Dict[str, Dict[int, tuple]] = {}
    sec = scan_w2h1["sections"]
    for name, per_rule in sec["alphabets_default_trace_final"].items():
        out[f"alphabet[{name}]|pair/full"] = {
            int(r): (v["pb"], v["mcc"], tuple(v["cc"])) for r, v in per_rule.items()
        }
    for ename, obs_dict in sec["observation_restrictions"].items():
        for oname, per_rule in obs_dict.items():
            out[f"obs[{ename}:{oname}]"] = {
                int(r): (v["pb"], v["mcc"], tuple(v["cc"])) for r, v in per_rule.items()
            }
    for Nkey, per_rule in sec["periodic_homogeneous_ring"].items():
        out[f"ring[{Nkey}]|pair/full"] = {
            int(r): (v["pb"], v["mcc"], tuple(v["cc"])) for r, v in per_rule.items()
        }
    for fname, per_rule in sec["feedback"].items():
        out[f"feedback[{fname}]|pair/full"] = {
            int(r): (v["pb"], v["mcc"], tuple(v["cc"])) for r, v in per_rule.items()
        }
    return out


def search_cut_spectrum_separations(
    cut_data: dict,
    scan_w2h1: dict,
    ring_graph_data: dict,
    scan_closed_n3: dict,
) -> dict:
    cmap = _context_map_w2h1(scan_w2h1)
    contexts = sorted(cmap)
    full_groups = cut_data["full_7cut"]["collision_groups"]
    sep_groups = 0
    bit_sep_groups = 0
    examples = []
    pairs_total = 0
    pairs_with_any_diff = 0
    pairs_with_bit_diff = 0
    for g in full_groups:
        grp_any = False
        grp_bit = False
        for i in range(len(g)):
            for j in range(i + 1, len(g)):
                r1, r2 = g[i], g[j]
                pairs_total += 1
                diffs = []
                bitdiffs = []
                for cname in contexts:
                    v1, v2 = cmap[cname][r1], cmap[cname][r2]
                    if v1 != v2:
                        diffs.append((cname, v1, v2))
                        if v1[0] != v2[0]:
                            bitdiffs.append((cname, v1, v2))
                if diffs:
                    pairs_with_any_diff += 1
                    grp_any = True
                if bitdiffs:
                    pairs_with_bit_diff += 1
                    grp_bit = True
                    examples.append(
                        {
                            "group": g,
                            "rules": [r1, r2],
                            "context": bitdiffs[0][0],
                            "rule1_value": bitdiffs[0][1],
                            "rule2_value": bitdiffs[0][2],
                            "num_bit_differing_contexts": len(bitdiffs),
                            "num_any_differing_contexts": len(diffs),
                        }
                    )
        if grp_any:
            sep_groups += 1
        if grp_bit:
            bit_sep_groups += 1
    examples.sort(key=lambda e: (e["rules"][0], e["rules"][1], e["context"]))

    # Preferred explicit witnesses: strict persistent-bit separation with the
    # same environment and observation for both rules.
    preferred = [
        {
            "rules": [90, 150],
            "why": "both affine, both g=2, identical full 7-cut spectra at w=2,h=1",
            "context": "obs[zero:final_only]",
            "detail": "zero boundary, trace observation none, final observation full state",
        },
        {
            "rules": [10, 95],
            "why": "same 7-cut group; persistent-bit separation under zero boundary final-only",
            "context": "obs[zero:final_only]",
            "detail": "zero boundary, final full only",
        },
    ]
    preferred_out = []
    for pref in preferred:
        r1, r2 = pref["rules"]
        cname = pref["context"]
        # Canonicalise context name matching _context_map_w2h1.
        key = cname.replace("obs[zero:", "obs[zero:")
        # actual key format: obs[zero:final_only]
        if key not in cmap:
            # fall back to any observation_restrictions key containing zero and final_only
            cands = [k for k in contexts if "zero" in k and "final_only" in k]
            key = cands[0]
        preferred_out.append(
            {
                **pref,
                "resolved_context": key,
                "rule1_value": list(cmap[key][r1]),
                "rule2_value": list(cmap[key][r2]),
            }
        )

    # Ring N=3 graph party-cut spectra search.
    ring_contexts = {}
    sec = scan_closed_n3["sections"]["N3_h1"]
    for oname, per_rule in sec.items():
        ring_contexts[f"closed_ring_N3_h1[{oname}]"] = {
            int(r): (v["pb"], v["mcc"], tuple(v["cc"])) for r, v in per_rule.items()
        }
    ring_sep = []
    ring_same_g_sep = []
    ring_pairs_total = 0
    ring_pairs_any = 0
    ring_pairs_same_g = 0
    for g in ring_graph_data["collision_groups"]:
        for i in range(len(g)):
            for j in range(i + 1, len(g)):
                r1, r2 = g[i], g[j]
                ring_pairs_total += 1
                diffs = []
                for cname in sorted(ring_contexts):
                    v1, v2 = ring_contexts[cname][r1], ring_contexts[cname][r2]
                    if v1 != v2:
                        diffs.append((cname, v1, v2))
                if diffs:
                    ring_pairs_any += 1
                    g1res = ring_graph_data["per_rule"][str(r1)]["g"]
                    g2res = ring_graph_data["per_rule"][str(r2)]["g"]
                    g1_ok = g1res.get("status") == "defined"
                    g2_ok = g2res.get("status") == "defined"
                    if g1_ok and g2_ok and g1res.get("g") == g2res.get("g"):
                        ring_pairs_same_g += 1
                        ring_same_g_sep.append(
                            {
                                "rules": [r1, r2],
                                "g": g1res.get("g"),
                                "context": diffs[0][0],
                                "rule1_value": list(diffs[0][1]),
                                "rule2_value": list(diffs[0][2]),
                                "num_differing_contexts": len(diffs),
                            }
                        )
                    if len(ring_sep) < 30:
                        ring_sep.append(
                            {
                                "rules": [r1, r2],
                                "context": diffs[0][0],
                                "rule1_value": list(diffs[0][1]),
                                "rule2_value": list(diffs[0][2]),
                            }
                        )
    ring_same_g_sep.sort(key=lambda e: (e["rules"][0], e["rules"][1], e["context"]))
    # Preferred ring witness: 102 vs 170 (identical 3-party cut spectra, g=0,
    # e=1, MPO=4) under closed ring final_full observation.
    ring_witness = {
        "rules": [102, 170],
        "context": "closed_ring_N3_h1[final_full]",
        "rule1_value": list(
            (scan_closed_n3["sections"]["N3_h1"]["final_full"]["102"]["pb"],
             scan_closed_n3["sections"]["N3_h1"]["final_full"]["102"]["mcc"],
             tuple(scan_closed_n3["sections"]["N3_h1"]["final_full"]["102"]["cc"]))
        ),
        "rule2_value": list(
            (scan_closed_n3["sections"]["N3_h1"]["final_full"]["170"]["pb"],
             scan_closed_n3["sections"]["N3_h1"]["final_full"]["170"]["mcc"],
             tuple(scan_closed_n3["sections"]["N3_h1"]["final_full"]["170"]["cc"]))
        ),
        "note": "identical 3-party party cut ranks/spectra, g=0, e_AB=e_BC=e_CA=1, ring graph MPO max bond 4; closed-ring final-full observation distinguishes image sizes.",
    }
    return {
        "open_w2h1_7cut": {
            "num_collision_groups": len(full_groups),
            "pairs_in_collision_groups": pairs_total,
            "pairs_with_any_context_difference": pairs_with_any_diff,
            "pairs_with_persistent_bit_difference": pairs_with_bit_diff,
            "groups_with_any_context_difference": sep_groups,
            "groups_with_persistent_bit_difference": bit_sep_groups,
            "examples_persistent_bit": examples[:20],
            "preferred_witnesses": preferred_out,
            "negative_result": "No pair with identical full 7-cut spectra had a persistent-bit difference under the same default trace+final observation at w=2,h=1; differences under default observation appear only in later-layer class counts, while persistent-bit differences appear under observation restrictions (e.g., final-only).",
        },
        "closed_ring_N3_3party_spectra": {
            "num_collision_groups": ring_graph_data["num_collision_groups"],
            "pairs_in_collision_groups": ring_pairs_total,
            "pairs_with_any_closed_ring_context_difference": ring_pairs_any,
            "pairs_with_same_g_and_difference": ring_pairs_same_g,
            "same_g_examples": ring_same_g_sep[:20],
            "preferred_witness": ring_witness,
        },
    }


def build_all256_w3h2_scan() -> dict:
    out = {"model": "open_block", "w": 3, "h": 2, "sections": {}}
    sec = out["sections"]
    sec["alphabets_default_trace_final"] = {}
    for alpha in [(0, 1, 2, 3), (0,), (0, 3), (1, 2), (0, 1)]:
        name = alphabet_name(alpha)
        sec["alphabets_default_trace_final"][name] = {
            str(r): mini_open(
                r, 3, 2, ("restricted_boundary_alphabet", name, alpha)
            )
            for r in ALL_RULES
        }
    return out


def _mini_tuple(v: dict) -> tuple:
    return (v["pb"], v["mcc"], tuple(v["cc"]))


def search_ordering_reversals(
    scan_w2h1: dict,
    scan_w3h1: dict,
    scan_w3h2: dict,
) -> dict:
    def search_env_pairs(
        contexts: Dict[str, Dict[str, dict]], metric: str = "pb"
    ) -> dict:
        names = sorted(contexts)
        idx = 0 if metric == "pb" else 1
        total = 0
        examples = []
        by_env_pair = {}
        canon = None
        canon_key = None
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                n1, n2 = names[i], names[j]
                c1, c2 = contexts[n1], contexts[n2]
                cnt = 0
                first = None
                for r1 in range(256):
                    v1a, v1b = c1[str(r1)], c2[str(r1)]
                    m1a, m1b = _mini_tuple(v1a), _mini_tuple(v1b)
                    for r2 in range(r1 + 1, 256):
                        v2a, v2b = c1[str(r2)], c2[str(r2)]
                        m2a, m2b = _mini_tuple(v2a), _mini_tuple(v2b)
                        a1, a2 = m1a[idx], m2a[idx]
                        b1, b2 = m1b[idx], m2b[idx]
                        if (a1 < a2 and b1 > b2) or (a1 > a2 and b1 < b2):
                            cnt += 1
                            rec = {
                                "rules": [r1, r2],
                                "env1": n1,
                                "env2": n2,
                                "value_rule1_env1": list(_mini_tuple(v1a)),
                                "value_rule2_env1": list(_mini_tuple(v2a)),
                                "value_rule1_env2": list(_mini_tuple(v1b)),
                                "value_rule2_env2": list(_mini_tuple(v2b)),
                            }
                            if first is None:
                                first = rec
                            if len(examples) < 20:
                                examples.append(rec)
                            key = (r1, r2, n1, n2)
                            if canon_key is None or key < canon_key:
                                canon_key = key
                                canon = rec
                if cnt:
                    total += cnt
                    by_env_pair[f"{n1} vs {n2}"] = {"reversal_count": cnt, "first": first}
        return {
            "metric": metric,
            "context_names": names,
            "total_reversing_pairs_env_rule": total,
            "env_pairs_with_reversals": len(by_env_pair),
            "by_env_pair": by_env_pair,
            "canonical_witness": canon,
            "examples": examples[:10],
        }

    # Boundary environments, same observation trace+final.
    w3h1_boundary_pb = search_env_pairs(
        scan_w3h1["sections"]["alphabets_default_trace_final"], metric="pb"
    )
    w3h1_boundary_mcc = search_env_pairs(
        scan_w3h1["sections"]["alphabets_default_trace_final"], metric="mcc"
    )
    w2h1_boundary_pb = search_env_pairs(
        scan_w2h1["sections"]["alphabets_default_trace_final"], metric="pb"
    )
    w3h2_boundary_pb = search_env_pairs(
        scan_w3h2["sections"]["alphabets_default_trace_final"], metric="pb"
    )
    w3h2_boundary_mcc = search_env_pairs(
        scan_w3h2["sections"]["alphabets_default_trace_final"], metric="mcc"
    )

    # Observation restrictions, same boundary alphabet.
    obs_scan = scan_w2h1["sections"]["observation_restrictions"]["zero"]
    obs_contexts = {name: per_rule for name, per_rule in obs_scan.items()}
    w2h1_zero_obs_pb = search_env_pairs(obs_contexts, metric="pb")
    w2h1_zero_obs_mcc = search_env_pairs(obs_contexts, metric="mcc")

    # Curated strict witness values for observation reversal (zero boundary).
    curated_obs_witness = {}
    for r in (90, 170):
        curated_obs_witness[str(r)] = {
            oname: list(_mini_tuple(obs_scan[oname][str(r)]))
            for oname in ("final_only", "parity_trace+parity_final", "trace+final")
        }

    # Boundary reversal witness 80 vs 95 at w=3,h=1: exact values for all
    # default alphabets.
    w3h1_80_95 = {}
    for r in (80, 95):
        w3h1_80_95[str(r)] = {
            name: list(_mini_tuple(per_rule[str(r)]))
            for name, per_rule in scan_w3h1["sections"][
                "alphabets_default_trace_final"
            ].items()
        }

    return {
        "ordering_metric_definitions": {
            "pb": "persistent_bits = ceil(log2(max_t class_count_t)); strict reversal requires pb(r1|E1)<pb(r2|E1) and pb(r1|E2)>pb(r2|E2)",
            "mcc": "max_class_count = max_t class_count_t; strict reversal similarly; coarser/weaker than pb when bits tie",
        },
        "boundary_env_w3h1_default_obs": {
            "pb": w3h1_boundary_pb,
            "mcc": w3h1_boundary_mcc,
            "witness_rules_80_95_values": w3h1_80_95,
        },
        "boundary_env_w2h1_default_obs": {
            "pb": w2h1_boundary_pb,
            "note": "No persistent-bit reversal: trace pair at t=0 is full state for w=2, so layer-0 has 4 classes for every rule and default trace+final persistent bits are always 2.",
        },
        "boundary_env_w3h2_default_obs": {
            "pb": w3h2_boundary_pb,
            "mcc": w3h2_boundary_mcc,
        },
        "observation_restriction_w2h1_zero": {
            "pb": w2h1_zero_obs_pb,
            "mcc": w2h1_zero_obs_mcc,
            "curated_90_170_values": curated_obs_witness,
        },
    }


# ---------------------------------------------------------------------------
# Rule 90 closed-ring vs open trace-preserving coupling report
# ---------------------------------------------------------------------------


def build_rule90_closed_open_report() -> dict:
    # 1. Closed ring parity quotient, N=3..6, h=1,2.
    closed_ring = {}
    for N in (3, 4, 5, 6):
        parity_zero_after_one = True
        for x in range(1 << N):
            y = ring_step_state(90, x, N)
            if (y.bit_count() & 1) != 0:
                parity_zero_after_one = False
        # P(x)=parity(x) is a congruence of F with G=(0,0).
        parity_congruence = parity_zero_after_one
        entries = {}
        for h in (1, 2):
            trajs = core.build_closed_ring_trajectories(90, N, h, "all")
            q = core.min_contextual_quotient(
                trajs,
                h,
                ["parity"] * h,
                "parity",
                N,
                trace_label_fn=lambda x, m: core.ring_observation(x, N, m),
                final_label_fn=lambda x, m: core.ring_observation(x, N, m),
            )
            entries[f"h{h}"] = {
                "class_counts": q["class_counts"],
                "max_class_count": q["max_class_count"],
                "persistent_bits": q["persistent_bits"],
                "method": q["method"],
                "classes": q["classes"],
            }
        closed_ring[f"N{N}"] = {
            "parity_zero_after_one_step_all_states": parity_zero_after_one,
            "P_parity_congruence_G_constant_zero": parity_congruence,
            "parity_observation_trace_and_final": entries,
        }

    # 2. Open block Rule 90 table across environments (default trace+final).
    def open_envs_for(w: int, h: int):
        specs = [
            ("free_all", ("all_free_boundary_streams", "free_all", (0, 1, 2, 3)), "all"),
            ("zero", ("open_zero_boundary", "zero_boundary", (0,)), "all"),
            ("fixed_01", ("open_fixed_boundary", "fixed_01", (1,)), "all"),
            ("fixed_10", ("open_fixed_boundary", "fixed_10", (2,)), "all"),
            ("fixed_11", ("open_fixed_boundary", "fixed_11", (3,)), "all"),
            ("alpha_0_3", ("restricted_boundary_alphabet", "alpha_0_3", (0, 3)), "all"),
            ("alpha_1_2", ("restricted_boundary_alphabet", "alpha_1_2", (1, 2)), "all"),
            ("alpha_0_1", ("restricted_boundary_alphabet", "alpha_0_1", (0, 1)), "all"),
        ]
        out = {}
        for name, spec, init in specs:
            env = build_named_open_env(90, w, h, spec, initial_mode=init)
            out[name] = mini_quot(
                core.min_contextual_quotient(
                    env.trajectories, h, ["pair"] * h, "full", w
                )
            )
        for N in (w + 1, w + 2, w + 3):
            env = core.build_ring_env(90, w, h, N, pos=0, initial_mode="all")
            out[f"ring_homogeneous_N{N}_all"] = mini_quot(
                core.min_contextual_quotient(
                    env.trajectories, h, ["pair"] * h, "full", w
                )
            )
        env = core.build_ring_env(
            90, w, h, w + 2, pos=0, initial_mode="block_zero_ext_all"
        )
        out[f"ring_homogeneous_N{w+2}_block_zero_ext_all"] = mini_quot(
            core.min_contextual_quotient(
                env.trajectories, h, ["pair"] * h, "full", w
            )
        )
        if w + 2 >= 4:
            ext = (170, 0)[: max(1, 2)]
            if len(ext) == 2:
                env = core.build_ring_env(
                    90, w, h, w + 2, pos=0, exterior_rules=ext, initial_mode="all"
                )
                out["ring_heterogeneous_ext170_0_all"] = mini_quot(
                    core.min_contextual_quotient(
                        env.trajectories, h, ["pair"] * h, "full", w
                    )
                )
        if w + 1 >= 4:
            env = core.build_ring_env(
                90, w, h, w + 1, pos=0, exterior_rules=(170,), initial_mode="all"
            )
            out["ring_heterogeneous_one_cell_ext170_all"] = mini_quot(
                core.min_contextual_quotient(
                    env.trajectories, h, ["pair"] * h, "full", w
                )
            )
        for fname in FEEDBACK_NAMES:
            env = core.build_feedback_env(90, w, h, fname, "all")
            out[f"feedback_{fname}"] = mini_quot(
                core.min_contextual_quotient(
                    env.trajectories, h, ["pair"] * h, "full", w
                )
            )
        return out

    open_env_table = {}
    for (w, h) in ((2, 1), (3, 1), (3, 2), (4, 1)):
        open_env_table[f"w{w}_h{h}"] = open_envs_for(w, h)

    # 3. Observation restriction table for Rule 90.
    open_obs_table = {}
    for (w, h) in ((2, 1), (3, 1), (3, 2)):
        open_obs_table[f"w{w}_h{h}"] = {}
        chosen_envs = [
            ("free_all", ("all_free_boundary_streams", "free_all", (0, 1, 2, 3))),
            ("zero", ("open_zero_boundary", "zero_boundary", (0,))),
            ("alpha_0_3", ("restricted_boundary_alphabet", "alpha_0_3", (0, 3))),
        ]
        for ename, spec in chosen_envs:
            env_base = build_named_open_env(90, w, h, spec)
            open_obs_table[f"w{w}_h{h}"][ename] = {}
            for oname, (tm, fm) in OBS_MODES.items():
                q = core.min_contextual_quotient(
                    env_base.trajectories, h, [tm] * h, fm, w
                )
                open_obs_table[f"w{w}_h{h}"][ename][oname] = mini_quot(q)
        env_ring = core.build_ring_env(90, w, h, w + 2, pos=0, initial_mode="all")
        open_obs_table[f"w{w}_h{h}"][f"ring_homogeneous_N{w+2}_all"] = {}
        for oname, (tm, fm) in OBS_MODES.items():
            q = core.min_contextual_quotient(
                env_ring.trajectories, h, [tm] * h, fm, w
            )
            open_obs_table[f"w{w}_h{h}"][f"ring_homogeneous_N{w+2}_all"][
                oname
            ] = mini_quot(q)

    # 4. Parity partition rejection witnesses on the open block.
    parity_rejection = {}
    for (w, h) in ((2, 1), (3, 1)):
        bad_pairs = []
        example = None
        for x in range(1 << w):
            px = x.bit_count() & 1
            for y in range(x + 1, 1 << w):
                if (y.bit_count() & 1) != px:
                    continue
                # Does any boundary stream separate the full trace+final
                # behavior? For h=1 enumerate all four single-step streams.
                differs = False
                for b in (0, 1, 2, 3):
                    bx = core.block_step(90, w, x, b)
                    by = core.block_step(90, w, y, b)
                    tx = (core.endpoint_pair_code(x, w), bx)
                    ty = (core.endpoint_pair_code(y, w), by)
                    if tx != ty:
                        differs = True
                        if example is None:
                            example = {
                                "x": x,
                                "y": y,
                                "same_parity": px,
                                "boundary_code": b,
                                "trace_pair_x": core.endpoint_pair_code(x, w),
                                "trace_pair_y": core.endpoint_pair_code(y, w),
                                "final_x": bx,
                                "final_y": by,
                            }
                        break
                if differs:
                    bad_pairs.append([x, y])
        parity_rejection[f"w{w}_h{h}"] = {
            "same_parity_pairs_total": sum(
                1
                for x in range(1 << w)
                for y in range(x + 1, 1 << w)
                if ((x.bit_count() ^ y.bit_count()) & 1) == 0
            ),
            "same_parity_pairs_separated_by_trace_or_final": len(bad_pairs),
            "explicit_witness": example,
        }

    # 5. Lane-8 compositional quotient condition reproduction (rule 90, w=3).
    compositional = {
        mode: core.compositional_quotient_counts(90, 3, mode)
        for mode in ("traces+final", "traces", "final")
    }

    # 6. Quantification summary.
    free_w3_h1 = open_env_table["w3_h1"]["free_all"]
    zero_w3_h1 = open_env_table["w3_h1"]["zero"]
    free_w2_h1 = open_env_table["w2_h1"]["free_all"]
    summary = {
        "closed_ring_parity": {
            "N3_h1": closed_ring["N3"]["parity_observation_trace_and_final"]["h1"],
            "N3_h2": closed_ring["N3"]["parity_observation_trace_and_final"]["h2"],
            "N4_h1": closed_ring["N4"]["parity_observation_trace_and_final"]["h1"],
            "N5_h1": closed_ring["N5"]["parity_observation_trace_and_final"]["h1"],
        },
        "open_trace_final_free": {
            "w2_h1": free_w2_h1,
            "w3_h1": free_w3_h1,
            "w3_h2": open_env_table["w3_h2"]["free_all"],
        },
        "open_trace_final_zero": {
            "w2_h1": open_env_table["w2_h1"]["zero"],
            "w3_h1": zero_w3_h1,
            "w3_h2": open_env_table["w3_h2"]["zero"],
        },
        "parity_quotient_disappearance_statement": (
            "Closed ring N=3 (all states) with parity observation has the exact "
            "2-class parity quotient (persistent_bits=1, class_counts=[2,1] at "
            "h=1; [2,1,1] at h=2), and P(x)=parity(x) satisfies P(F(x))=0. "
            "Under open trace+final coupling at w=3,h=1 the all-free quotient "
            "has class_counts=[8,8], persistent_bits=3 (no compression); the "
            "parity partition is rejected because endpoint traces/final states "
            "separate same-parity states. At w=2,h=1 trace pair already equals "
            "the full state, giving persistent_bits=2 instead of 1."
        ),
    }
    return {
        "rule": 90,
        "convention": "trace at t=0..h-1 before update; final x^h after h updates; boundary pair b=2L+R",
        "closed_ring": closed_ring,
        "open_environment_table_default_trace_final": open_env_table,
        "open_observation_restriction_table": open_obs_table,
        "parity_partition_rejection": parity_rejection,
        "lane8_compositional_quotient_reproduction": compositional,
        "summary": summary,
    }


# ---------------------------------------------------------------------------
# Curated / held-out atlases, baselines, memory examples
# ---------------------------------------------------------------------------


def build_curated_env_catalog(
    rule: int, w: int, h: int
) -> List[Tuple[str, core.EnvironmentTrajectories]]:
    out: List[Tuple[str, core.EnvironmentTrajectories]] = []
    for family, name, alpha in DETAILED_ALPHABET_SPECS:
        env = build_named_open_env(
            rule, w, h, (family, name, alpha), initial_mode="all"
        )
        out.append((f"{family}:{name}", env))
    if h >= 2:
        env_tv = build_time_varying_open_env(
            rule,
            w,
            h,
            [(0, 1)] + [(2, 3)] * (h - 1),
            name="time_varying_01_then_23",
            initial_mode="all",
        )
        out.append(("restricted_boundary_alphabet_time_varying:time_varying_01_then_23", env_tv))
    for N in (w + 1, w + 2):
        env = core.build_ring_env(
            rule, w, h, N, pos=0, initial_mode="all",
            family="periodic_homogeneous_ring", name=f"ring_homogeneous_N{N}_pos0_all",
        )
        out.append((f"periodic_homogeneous_ring:N{N}_pos0_all", env))
    env = core.build_ring_env(
        rule, w, h, w + 2, pos=1, initial_mode="all",
        family="periodic_homogeneous_ring", name=f"ring_homogeneous_N{w+2}_pos1_all",
    )
    out.append((f"periodic_homogeneous_ring:N{w+2}_pos1_all", env))
    for N in (w + 1, w + 2):
        env = core.build_ring_env(
            rule, w, h, N, pos=0, initial_mode="block_zero_ext_all",
            family="periodic_homogeneous_ring", name=f"ring_homogeneous_N{N}_block_zero_ext_all",
        )
        out.append((f"periodic_homogeneous_ring:N{N}_block_zero_ext_all", env))
    # Heterogeneous exterior: two-cell exterior with distinct rules, and
    # one-cell exterior feedback ring.
    env = core.build_ring_env(
        rule, w, h, w + 2, pos=0, exterior_rules=(170, 0), initial_mode="all",
        family="periodic_heterogeneous_ring", name="ring_heterogeneous_ext170_0_all",
    )
    out.append(("periodic_heterogeneous_ring:ext170_0_Nw+2", env))
    env = core.build_ring_env(
        rule, w, h, w + 1, pos=0, exterior_rules=(170,), initial_mode="all",
        family="periodic_heterogeneous_ring", name="ring_heterogeneous_one_cell_ext170_all",
    )
    out.append(("periodic_heterogeneous_ring:one_cell_ext170_Nw+1", env))
    for fname in FEEDBACK_NAMES:
        env = core.build_feedback_env(rule, w, h, fname, "all")
        out.append((f"simple_feedback:{fname}", env))
    return out


def detailed_open_record(
    env: core.EnvironmentTrajectories,
    trace_mode: str,
    final_mode: str,
) -> dict:
    base = compact_open_entry(
        env,
        trace_mode,
        final_mode,
        verify=True,
        include_free_baselines=True,
        include_restricted_baselines=True,
        include_linear=True,
    )
    # Add full quotient class members/table and full memory breakdown.
    w, h = env.width, env.horizon
    q = core.min_contextual_quotient(
        env.trajectories, h, [trace_mode] * h, final_mode, w
    )
    base["quotient_full"] = {
        "classes_by_layer": q["classes"],
        "trace_class_labels": q["trace_class_labels"],
        "final_class_labels": q["final_class_labels"],
        "transition_table": [
            [{str(b): nb for b, nb in row.items()} for row in layer]
            for layer in q["transition_table"]
        ],
    }
    mem = memory_metrics(
        q,
        model="open_block",
        w=w,
        h=h,
        trace_mode=trace_mode,
        final_mode=final_mode,
        alphabet_size=4,
    )
    base["memory_full"] = mem
    base["restricted_time_cut_profile"] = cached_time_cut_profile(
        trajectory_port_entries(env.trajectories, w, h), w, h, compute_crosschecks=True
    )
    base["restricted_mpo_profile"] = cached_mpo_profile(
        trajectory_port_entries(env.trajectories, w, h), w, h, compute_crosschecks=True
    )
    return base


def build_curated_atlas() -> dict:
    # Bulky exact static spectra/time-cut/MPO baselines per rule and size.
    baseline_sizes = [(2, 1), (2, 2), (3, 1), (3, 2)]
    baselines = {}
    for w, h in baseline_sizes:
        for r in CURATED_RULES:
            entries = free_open_entries(r, w, h)
            static = cached_static_cut_profile(
                entries, w, h, with_spectrum=True, compute_crosschecks=True
            )
            tcut = cached_time_cut_profile(entries, w, h, compute_crosschecks=True)
            mpo = cached_mpo_profile(entries, w, h, compute_crosschecks=True)
            lin = linear_baseline_block(
                r, w, h, True, [ALPHABET_ALL] * h, "pair", "full"
            )
            key = f"rule{r}_w{w}_h{h}"
            baselines[key] = {
                "rule": r,
                "w": w,
                "h": h,
                "free_static_cut_profile": static,
                "free_time_cut_profile": tcut,
                "free_mpo_profile": mpo,
                "uncontextual_trace_final": uncontextual_summary_open(
                    r, w, h, "pair", "full"
                ),
                "linear_observability_free_trace_final": lin,
                "g_N3_t1": cached_g(r, 3),
            }

    # Bulk environment-family table.
    env_entries = []
    for (w, h) in baseline_sizes:
        for r in CURATED_RULES:
            for ename, env in build_curated_env_catalog(r, w, h):
                entry = compact_open_entry(
                    env,
                    "pair",
                    "full",
                    verify=True,
                    include_free_baselines=False,
                    include_restricted_baselines=False,
                    include_linear=True,
                )
                entry["rule_set"] = "curated"
                entry["catalog_name"] = ename
                env_entries.append(entry)

    # Observation restriction table.
    obs_entries = []
    for (w, h) in ((2, 1), (2, 2), (3, 1), (3, 2)):
        for r in CURATED_RULES:
            base_envs = [
                ("all_free_boundary_streams:free_all", build_named_open_env(
                    r, w, h, ("all_free_boundary_streams", "free_all", ALPHABET_ALL)
                )),
                ("open_zero_boundary:zero_boundary", build_named_open_env(
                    r, w, h, ("open_zero_boundary", "zero_boundary", (0,))
                )),
                ("restricted_boundary_alphabet:alpha_0_3_equal_neighbors", build_named_open_env(
                    r, w, h, ("restricted_boundary_alphabet", "alpha_0_3_equal_neighbors", (0, 3))
                )),
                (f"periodic_homogeneous_ring:N{w+2}_all", core.build_ring_env(
                    r, w, h, w + 2, pos=0, initial_mode="all",
                    family="periodic_homogeneous_ring", name=f"ring_homogeneous_N{w+2}_all",
                )),
            ]
            for ename, env in base_envs:
                for oname, (tm, fm) in OBS_MODES.items():
                    entry = compact_open_entry(
                        env,
                        tm,
                        fm,
                        verify=True,
                        include_free_baselines=False,
                        include_restricted_baselines=False,
                        include_linear=True,
                    )
                    entry["rule_set"] = "curated"
                    entry["catalog_name"] = ename
                    entry["observation_name"] = oname
                    obs_entries.append(entry)

    # Detailed records with classes, transition tables and restricted cuts.
    detailed = []
    for (w, h) in ((2, 1), (3, 1), (3, 2)):
        for r in (30, 45, 90, 102, 110, 150, 170):
            envs = [
                ("free_all", build_named_open_env(
                    r, w, h, ("all_free_boundary_streams", "free_all", ALPHABET_ALL)
                )),
                ("zero", build_named_open_env(
                    r, w, h, ("open_zero_boundary", "zero_boundary", (0,))
                )),
                ("alpha_0_3", build_named_open_env(
                    r, w, h, ("restricted_boundary_alphabet", "alpha_0_3_equal_neighbors", (0, 3))
                )),
                (f"ring_N{w+2}_all", core.build_ring_env(
                    r, w, h, w + 2, pos=0, initial_mode="all",
                    family="periodic_homogeneous_ring", name=f"ring_homogeneous_N{w+2}_all",
                )),
                ("feedback_delay_right_to_left", core.build_feedback_env(
                    r, w, h, "delay_right_to_left", "all"
                )),
            ]
            for ename, env in envs:
                rec = detailed_open_record(env, "pair", "full")
                rec["rule_set"] = "curated"
                rec["catalog_name"] = ename
                detailed.append(rec)

    # Closed ring entries for the curated rule set across observation modes.
    closed_entries = []
    closed_plan = [
        (3, 1, list(RING_OBS_MODES)),
        (3, 2, ["full", "parity", "site0", "ends", "final_full", "final_parity", "empty"]),
        (4, 1, list(RING_OBS_MODES)),
        (4, 2, ["full", "parity", "site0", "final_full", "final_parity", "empty"]),
        (5, 1, ["parity", "site0", "final_full", "final_parity"]),
    ]
    for N, h, onames in closed_plan:
        for r in CURATED_RULES:
            for oname in onames:
                tm, fm = RING_OBS_MODES[oname]
                entry = compact_closed_entry(r, N, h, tm, fm, "all", verify=True)
                entry["rule_set"] = "curated"
                entry["observation_name"] = oname
                closed_entries.append(entry)

    g_table = {str(r): cached_g(r, 3) for r in CURATED_RULES}
    return {
        "curated_rules": list(CURATED_RULES),
        "heldout_rules": list(HELDOUT_RULES),
        "convention": "trace at t=0..h-1 before update; final x^h after h updates",
        "environment_family_entries": env_entries,
        "observation_restriction_entries": obs_entries,
        "closed_ring_entries": closed_entries,
        "detailed_records": detailed,
        "baselines": baselines,
        "g_table_N3_t1": g_table,
    }


def build_heldout_atlas() -> dict:
    entries = []
    # Selected held-out rules over several sizes/environments.
    for (w, h) in ((2, 1), (2, 2), (3, 1), (3, 2), (4, 1)):
        for r in HELDOUT_RULES:
            envs = [
                ("free_all", build_named_open_env(
                    r, w, h, ("all_free_boundary_streams", "free_all", ALPHABET_ALL)
                )),
                ("zero", build_named_open_env(
                    r, w, h, ("open_zero_boundary", "zero_boundary", (0,))
                )),
                ("alpha_0_3", build_named_open_env(
                    r, w, h, ("restricted_boundary_alphabet", "alpha_0_3", (0, 3))
                )),
                (f"ring_homogeneous_N{w+2}_all", core.build_ring_env(
                    r, w, h, w + 2, pos=0, initial_mode="all",
                    family="periodic_homogeneous_ring", name=f"ring_homogeneous_N{w+2}_all",
                )),
                ("feedback_delay_right_to_left", core.build_feedback_env(
                    r, w, h, "delay_right_to_left", "all"
                )),
            ]
            for ename, env in envs:
                entry = compact_open_entry(
                    env,
                    "pair",
                    "full",
                    verify=True,
                    include_free_baselines=False,
                    include_restricted_baselines=False,
                    include_linear=True,
                )
                entry["rule_set"] = "heldout"
                entry["catalog_name"] = ename
                entries.append(entry)
    # Held-out observation restrictions at w=2,h=1 and w=3,h=1.
    obs_entries = []
    for (w, h) in ((2, 1), (3, 1)):
        for r in HELDOUT_RULES:
            for ename, env in (
                ("free_all", build_named_open_env(
                    r, w, h, ("all_free_boundary_streams", "free_all", ALPHABET_ALL)
                )),
                ("zero", build_named_open_env(
                    r, w, h, ("open_zero_boundary", "zero_boundary", (0,))
                )),
            ):
                for oname, (tm, fm) in OBS_MODES.items():
                    entry = compact_open_entry(
                        env,
                        tm,
                        fm,
                        verify=True,
                        include_free_baselines=False,
                        include_restricted_baselines=False,
                        include_linear=True,
                    )
                    entry["rule_set"] = "heldout"
                    entry["catalog_name"] = ename
                    entry["observation_name"] = oname
                    obs_entries.append(entry)
    closed_entries = []
    for (N, h) in ((3, 1), (4, 1), (4, 2)):
        for r in HELDOUT_RULES:
            for oname in ("full", "parity", "site0", "final_full", "final_parity", "empty"):
                tm, fm = RING_OBS_MODES[oname]
                entry = compact_closed_entry(r, N, h, tm, fm, "all", verify=True)
                entry["rule_set"] = "heldout"
                entry["observation_name"] = oname
                closed_entries.append(entry)
    return {
        "heldout_rules": list(HELDOUT_RULES),
        "heldout_sizes": [[2, 1], [2, 2], [3, 1], [3, 2], [4, 1]],
        "entries": entries,
        "observation_restriction_entries": obs_entries,
        "closed_ring_entries": closed_entries,
    }


def build_memory_examples() -> dict:
    examples = []
    specs = [
        (90, "closed", 3, 1, "parity", "all"),
        (90, "closed", 3, 2, "parity", "all"),
        (90, "open", 3, 1, ("all_free_boundary_streams", "free_all", ALPHABET_ALL), "all"),
        (150, "open", 3, 1, ("open_zero_boundary", "zero_boundary", (0,)), "all"),
        (30, "open", 2, 2, ("all_free_boundary_streams", "free_all", ALPHABET_ALL), "all"),
        (102, "open", 2, 1, ("all_free_boundary_streams", "free_all", ALPHABET_ALL), "all"),
        (110, "open", 3, 2, ("open_zero_boundary", "zero_boundary", (0,)), "all"),
        (90, "open", 3, 2, ("periodic_homogeneous_ring", "ring_homogeneous_N4_all", ALPHABET_ALL), "all"),
    ]
    for r, kind, size, h, env_spec, init in specs:
        if kind == "closed":
            N = size
            trajs = core.build_closed_ring_trajectories(r, N, h, init)
            q = core.min_contextual_quotient(
                trajs, h, ["parity"] * h, "parity", N,
                trace_label_fn=lambda x, m: core.ring_observation(x, N, m),
                final_label_fn=lambda x, m: core.ring_observation(x, N, m),
            )
            mem = memory_metrics(
                q, model="closed_ring", w=N, h=h,
                trace_mode="parity", final_mode="parity", alphabet_size=1,
            )
            examples.append(
                {
                    "label": f"rule{r}_closed_N{N}_h{h}_parity",
                    "rule": r,
                    "model": "closed_ring",
                    "N": N,
                    "h": h,
                    "observation": {"trace": "parity", "final": "parity"},
                    "quotient": minimal_quotient_fields(q),
                    "memory": mem,
                }
            )
        else:
            if env_spec[0] == "periodic_homogeneous_ring":
                env = core.build_ring_env(
                    r, size, h, size + 1, pos=0, initial_mode=init,
                    family="periodic_homogeneous_ring", name=env_spec[1],
                )
            else:
                env = build_named_open_env(r, size, h, env_spec, initial_mode=init)
            q = core.min_contextual_quotient(
                env.trajectories, h, ["pair"] * h, "full", size
            )
            mem = memory_metrics(
                q, model="open_block", w=size, h=h,
                trace_mode="pair", final_mode="full", alphabet_size=4,
            )
            examples.append(
                {
                    "label": f"rule{r}_open_w{size}_h{h}_{env_spec[1]}",
                    "rule": r,
                    "model": "open_block",
                    "w": size,
                    "h": h,
                    "environment": env.description,
                    "observation": {"trace": "pair", "final": "full"},
                    "quotient": minimal_quotient_fields(q),
                    "memory": mem,
                }
            )
    return {
        "note": "Persistent bits are the online state width.  Description bits include quotient transition table on exercised (class,input) pairs, per-class trace/final output labels and encoder table bits on reachable states; full-state table bits are for a precomputed w-bit state x 4 input transition table on all 2^w states.  They are different cost units; do not conflate.",
        "examples": examples,
    }
