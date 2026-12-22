"""Moving / persistent computational objects on elementary CA spacetime regions.

Model conventions (exact, deterministic, finite ring)
-----------------------------------------------------
- ECA local rule: ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`` with
  ``l,c,h`` in ``{0,1}``.
- Moving frame ``frame = (a, width, speed)`` on a ring of ``N`` cells selects
  at time ``t`` the contiguous core interval
  ``R_t = {(a + speed*t + i) mod N : i = 0..width-1}``.
- The moving-frame boundary transducer has state ``q`` = the bits of the row
  on ``R_t`` (bit i = cell ``a+speed*t+i``), declared initial set = all states,
  input ports = the external positions needed by the radius-1 rule to compute
  the next core row, i.e. relative positions
  ``[p in range(speed-1, width+speed+1) if p < 0 or p >= width]``
  (2 bits when speed == 0, abs(speed)+1 bits otherwise), ordered ascending;
  and state-only output readout = the core edge pair: one 1-bit port
  ``edge`` for width == 1, or two ports ``edge_L, edge_R`` = leftmost and
  rightmost core bits for width >= 2.
- The transition is induced by applying the CA rule to the next core interval
  ``R_{t+1}``; positions outside the current core are supplied by the input
  ports.  This is the exact open-boundary moving-frame transducer.

All quantities are exact integers; host/ring simulation uses bitmask rows.
"""
from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from . import transducers as tr


def eca(rule: int, l: int, c: int, h: int) -> int:
    return (rule >> (4 * l + 2 * c + h)) & 1


def external_relative_positions(width: int, speed: int) -> Tuple[int, ...]:
    """Old-frame relative positions outside the core needed for one step."""
    return tuple(
        p for p in range(speed - 1, width + speed + 1) if p < 0 or p >= width
    )


def output_ports_for_width(width: int) -> Tuple[str, ...]:
    return ("edge",) if width == 1 else ("edge_L", "edge_R")


def moving_region_transducer(rule: int, width: int, speed: int) -> tr.Mealy:
    """Exact open-boundary moving-frame boundary transducer (Mealy machine)."""
    if width < 1:
        raise ValueError("width >= 1 required")
    ext = external_relative_positions(width, speed)
    input_ports = tuple(f"ext_{p}" for p in ext)
    output_ports = output_ports_for_width(width)
    n_states = 1 << width
    n_inputs = 1 << len(ext)

    def old_bit(q: int, u: int, k: int) -> int:
        if 0 <= k < width:
            return (q >> k) & 1
        idx = ext.index(k)
        return (u >> idx) & 1

    delta: List[List[int]] = []
    lam: List[List[int]] = []
    for q in range(n_states):
        if width == 1:
            out = q & 1
        else:
            out = (q & 1) | (((q >> (width - 1)) & 1) << 1)
        drow = []
        for u in range(n_inputs):
            q2 = 0
            for i in range(width):
                j = speed + i
                l = old_bit(q, u, j - 1)
                c = old_bit(q, u, j)
                h = old_bit(q, u, j + 1)
                y = eca(rule, l, c, h)
                q2 |= y << i
            drow.append(q2)
        delta.append(drow)
        lam.append([out] * n_inputs)
    return tr.make_mealy(n_states, input_ports, output_ports, delta, lam)


def rule184_width2_closed_form_check() -> Dict[str, Any]:
    """Verify T(rule=184, width=2, speed=1) against its closed form.

    With ports ordered (ext_2, ext_3) = (u1, u2), state (s0, s1):
    next = (u1 if s1 else s0, u2 if u1 else s1).
    """
    T = moving_region_transducer(184, 2, 1)
    if T.input_ports != ("ext_2", "ext_3"):
        raise AssertionError(f"unexpected ports {T.input_ports}")
    mismatches = []
    checked = 0
    for q in range(4):
        s0, s1 = q & 1, (q >> 1) & 1
        for u in range(4):
            u1, u2 = u & 1, (u >> 1) & 1
            n0 = u1 if s1 else s0
            n1 = u2 if u1 else s1
            expected = n0 | (n1 << 1)
            checked += 1
            if T.delta[q][u] != expected:
                mismatches.append({"q": q, "u": u, "got": T.delta[q][u], "expected": expected})
            if T.lam[q][u] != q:
                mismatches.append({"q": q, "u": u, "out_got": T.lam[q][u], "out_expected": q})
    return {
        "rule": 184,
        "width": 2,
        "speed": 1,
        "input_ports": list(T.input_ports),
        "closed_form": "next = (u1 if s1 else s0, u2 if u1 else s1)",
        "pairs_checked": checked,
        "mismatches": mismatches,
    }


def ring_step(rule: int, N: int, row: int) -> int:
    out = 0
    for i in range(N):
        l = (row >> ((i - 1) % N)) & 1
        c = (row >> i) & 1
        h = (row >> ((i + 1) % N)) & 1
        out |= eca(rule, l, c, h) << i
    return out


def frame_positions(a: int, width: int, speed: int, t: int, N: int) -> Tuple[int, ...]:
    return tuple((a + speed * t + i) % N for i in range(width))


def ring_rows_by_time(rule: int, N: int, horizon: int) -> List[List[int]]:
    rows = list(range(1 << N))
    by_t = [rows]
    for _ in range(1, horizon):
        by_t.append([ring_step(rule, N, r) for r in by_t[-1]])
    return by_t


def _bits_from_row(row: int, positions: Sequence[int]) -> int:
    val = 0
    for i, p in enumerate(positions):
        val |= ((row >> p) & 1) << i
    return val


def _block_state(row: int, positions: Sequence[int]) -> int:
    return _bits_from_row(row, positions)


def frame_is_admissible(
    frame: Dict[str, int],
    N: int,
    obs_positions_by_t: Sequence[Sequence[int]],
) -> Tuple[bool, str]:
    a, width, speed = frame["a"], frame["width"], frame["speed"]
    ext = external_relative_positions(width, speed)
    if width + len(ext) > N:
        return False, "interface positions wrap/overlap on ring"
    for t, obs in enumerate(obs_positions_by_t):
        positions = set(frame_positions(a, width, speed, t, N))
        for p in obs:
            if p % N not in positions:
                return False, f"observed site {p % N} outside frame at t={t}"
    return True, "ok"


def induced_task_layers(
    rule: int,
    N: int,
    frame: Dict[str, int],
    obs_positions_by_t: Sequence[Sequence[int]],
    horizon: int,
    rows_by_t: Optional[List[List[int]]] = None,
) -> Dict[str, Any]:
    """Exact ring-restricted layered transducer of a frame for a common task.

    The common task is to emit the bits at ``obs_positions_by_t[t]`` at each
    time t = 0..horizon-1 from all 2**N ring initial rows.  All admissible
    frames and the microscopic row model realize exactly the same output
    streams on this task; each frame's realization is minimized inside the
    declared phase-indexed layered replacement class.
    """
    a, width, speed = frame["a"], frame["width"], frame["speed"]
    ok, why = frame_is_admissible(frame, N, obs_positions_by_t)
    if not ok:
        raise ValueError(why)
    if rows_by_t is None:
        rows_by_t = ring_rows_by_time(rule, N, horizon)
    ext = external_relative_positions(width, speed)
    input_bits = len(ext)
    layers: List[Dict[str, Any]] = []
    for t in range(horizon):
        core_pos = frame_positions(a, width, speed, t, N)
        obs = tuple(p % N for p in obs_positions_by_t[t])
        obs_local = []
        for p in obs:
            obs_local.append(core_pos.index(p))
        states = set()
        out: Dict[int, int] = {}
        for row in rows_by_t[t]:
            st = _block_state(row, core_pos)
            o = 0
            for i, loc in enumerate(obs_local):
                o |= ((st >> loc) & 1) << i
            if st in out and out[st] != o:
                raise ValueError("output not a function of frame state")
            out[st] = o
            states.add(st)
        layers.append(
            {
                "states": sorted(states),
                "out": out,
                "trans": {},
                "input_bits": input_bits,
                "output_bits": len(obs),
            }
        )
    for t in range(horizon - 1):
        core_pos = frame_positions(a, width, speed, t, N)
        next_pos = frame_positions(a, width, speed, t + 1, N)
        ext_pos = tuple((a + speed * t + p) % N for p in ext)
        trans: Dict[int, Dict[int, int]] = {}
        for row, row2 in zip(rows_by_t[t], rows_by_t[t + 1]):
            st = _block_state(row, core_pos)
            st2 = _block_state(row2, next_pos)
            u = _bits_from_row(row, ext_pos)
            d = trans.setdefault(st, {})
            if u in d and d[u] != st2:
                raise ValueError("non-deterministic induced frame transition")
            d[u] = st2
        layers[t]["trans"] = trans
    streams = sorted(
        {
            tuple(
                _bits_from_row(rows_by_t[t][r], tuple(p % N for p in obs_positions_by_t[t]))
                for t in range(horizon)
            )
            for r in range(len(rows_by_t[0]))
        }
    )
    return {
        "layers": layers,
        "input_bits": input_bits,
        "output_bits_per_layer": [len(obs_positions_by_t[t]) for t in range(horizon)],
        "obs_stream_count": len(streams),
        "obs_streams_sample": [list(s) for s in streams[:8]],
        "admissible": True,
    }


def microscopic_task_layers(
    rule: int,
    N: int,
    obs_positions_by_t: Sequence[Sequence[int]],
    horizon: int,
    rows_by_t: Optional[List[List[int]]] = None,
) -> Dict[str, Any]:
    """Closed microscopic full-row layered realization of the same task."""
    if rows_by_t is None:
        rows_by_t = ring_rows_by_time(rule, N, horizon)
    layers: List[Dict[str, Any]] = []
    for t in range(horizon):
        obs = tuple(p % N for p in obs_positions_by_t[t])
        states = sorted(set(rows_by_t[t]))
        out = {row: _bits_from_row(row, obs) for row in states}
        trans = {}
        if t < horizon - 1:
            for row in states:
                nxt = ring_step(rule, N, row)
                if nxt not in set(rows_by_t[t + 1]):
                    raise ValueError("ring successor missing from trajectory image")
                trans[row] = {0: nxt}
        layers.append(
            {
                "states": states,
                "out": out,
                "trans": trans,
                "input_bits": 0,
                "output_bits": len(obs),
            }
        )
    streams = sorted(
        {
            tuple(
                _bits_from_row(rows_by_t[t][r], tuple(p % N for p in obs_positions_by_t[t]))
                for t in range(horizon)
            )
            for r in range(len(rows_by_t[0]))
        }
    )
    return {
        "layers": layers,
        "input_bits": 0,
        "output_bits_per_layer": [len(obs_positions_by_t[t]) for t in range(horizon)],
        "obs_stream_count": len(streams),
        "obs_streams_sample": [list(s) for s in streams[:8]],
    }


def frame_family(
    N: int,
    max_width: int,
    speeds: Sequence[int],
) -> List[Dict[str, int]]:
    frames = []
    for speed in speeds:
        for width in range(1, max_width + 1):
            for a in range(N):
                frames.append({"a": a, "width": width, "speed": speed})
    return frames


def economy_comparison(
    rule: int,
    N: int,
    horizon: int,
    obs_positions_by_t: Sequence[Sequence[int]],
    frames: Sequence[Dict[str, int]],
) -> Dict[str, Any]:
    """Exact minimal-economy comparison of candidate frames vs microscopic row.

    All models realize the same output-stream task (the declared observation
    worldline on all 2**N ring rows) and are minimized inside the declared
    phase-indexed layered replacement class with a global phase clock.
    """
    rows_by_t = ring_rows_by_time(rule, N, horizon)
    micro = microscopic_task_layers(rule, N, obs_positions_by_t, horizon, rows_by_t)
    micro_cost = tr.layered_cost(micro["layers"])
    micro_profile = tr.layered_profile_fields(micro_cost)
    candidates: List[Dict[str, Any]] = []
    rejected: List[Dict[str, Any]] = []
    for frame in frames:
        ok, why = frame_is_admissible(frame, N, obs_positions_by_t)
        if not ok:
            rejected.append({"frame": dict(frame), "reason": why})
            continue
        induced = induced_task_layers(
            rule, N, frame, obs_positions_by_t, horizon, rows_by_t
        )
        cost = tr.layered_cost(induced["layers"])
        profile = tr.layered_profile_fields(cost)
        candidates.append(
            {
                "frame": dict(frame),
                "profile": profile,
                "q_by_layer": cost["q_by_layer"],
                "observable_streams_match_microscopic": (
                    induced["obs_stream_count"] == micro["obs_stream_count"]
                ),
                "cost_detail": {
                    "transition_entries_by_layer": cost["transition_entries_by_layer"],
                    "output_bits_by_layer": cost["output_bits_by_layer"],
                    "input_bits_by_layer": cost["input_bits_by_layer"],
                },
            }
        )
    all_profiles = [micro_profile] + [c["profile"] for c in candidates]
    pareto = tr.pareto_minimal_indices(all_profiles)
    labels = ["microscopic_row"] + [
        f"a={c['frame']['a']},w={c['frame']['width']},v={c['frame']['speed']}"
        for c in candidates
    ]
    pareto_labels = [labels[i] for i in pareto]
    dominance: List[Dict[str, Any]] = []
    for i, p in enumerate(all_profiles):
        for j, q in enumerate(all_profiles):
            if i == j:
                continue
            rel = tr.compare_profiles(p, q)
            if rel == "p1_dominates":
                dominance.append({"dominates": labels[i], "dominated": labels[j]})
    return {
        "rule": rule,
        "N": N,
        "horizon": horizon,
        "obs_positions_by_t": [list(o) for o in obs_positions_by_t],
        "obs_stream_count": micro["obs_stream_count"],
        "task_clock_bits": tr.ceil_log2(horizon) if horizon > 1 else 0,
        "microscopic_row": {
            "profile": micro_profile,
            "q_by_layer": micro_cost["q_by_layer"],
            "cost_detail": {
                "transition_entries_by_layer": micro_cost["transition_entries_by_layer"],
                "output_bits_by_layer": micro_cost["output_bits_by_layer"],
                "input_bits_by_layer": micro_cost["input_bits_by_layer"],
            },
        },
        "candidates": candidates,
        "rejected_count": len(rejected),
        "rejected_sample": rejected[:8],
        "pareto_labels": pareto_labels,
        "dominance": dominance,
        "all_observable_streams_match": all(
            c["observable_streams_match_microscopic"] for c in candidates
        ),
    }
