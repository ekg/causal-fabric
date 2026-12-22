"""Independent moving-frame transducers, ring tasks and natural-boundary costs.

Fresh implementation for adversarial replication of the Round-9 object-theory
lane.  No target lane module is imported.

Declared conventions replicated:
* moving frame ``(a, width, speed)`` on a ring of ``N`` cells selects
  ``R_t = {(a + speed*t + i) mod N : i = 0..width-1}``;
* open-boundary moving-frame transducer state = the ``width`` row bits on
  ``R_t`` (state int bit ``i`` = cell ``a + speed*t + i``), declared initial
  set = all ``2**width`` states, input ports = external relative positions
  ``[p in range(speed-1, width+speed+1) if p < 0 or p >= width]`` ordered
  ascending and named ``ext_p``, state-only output readout = core edge pair
  (one 1-bit port ``edge`` for width 1, ``edge_L, edge_R`` for width >= 2);
* layered phase-indexed realization cost via ``mealy.layered_cost``;
* natural boundary combined objective
  ``sum_blocks state_bits + 2 * n_internal_cuts``.
"""
from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from . import mealy as ml


def eca(rule: int, l: int, c: int, h: int) -> int:
    return (rule >> (4 * l + 2 * c + h)) & 1


def external_relative_positions(width: int, speed: int) -> Tuple[int, ...]:
    return tuple(
        p for p in range(speed - 1, width + speed + 1) if p < 0 or p >= width
    )


def output_ports_for_width(width: int) -> Tuple[str, ...]:
    return ("edge",) if width == 1 else ("edge_L", "edge_R")


def moving_region_transducer(rule: int, width: int, speed: int) -> ml.Mealy:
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
        return (u >> ext.index(k)) & 1

    delta: List[List[int]] = []
    lam: List[List[int]] = []
    for q in range(n_states):
        if width == 1:
            out = q & 1
        else:
            out = (q & 1) | (((q >> (width - 1)) & 1) << 1)
        drow: List[int] = []
        for u in range(n_inputs):
            q2 = 0
            for i in range(width):
                j = speed + i
                l = old_bit(q, u, j - 1)
                c = old_bit(q, u, j)
                h = old_bit(q, u, j + 1)
                q2 |= eca(rule, l, c, h) << i
            drow.append(q2)
        delta.append(drow)
        lam.append([out] * n_inputs)
    return ml.Mealy(n_states, input_ports, output_ports, delta, lam)


def rule184_width2_closed_form_check() -> Dict[str, Any]:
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


# ---------------------------------------------------------------------------
# Ring model and moving-frame layered task
# ---------------------------------------------------------------------------

def ring_step(rule: int, N: int, row: int) -> int:
    out = 0
    for i in range(N):
        l = (row >> ((i - 1) % N)) & 1
        c = (row >> i) & 1
        h = (row >> ((i + 1) % N)) & 1
        out |= eca(rule, l, c, h) << i
    return out


def open_line_step(rule: int, N: int, row: int) -> int:
    out = 0
    for i in range(N):
        l = ((row >> (i - 1)) & 1) if i > 0 else 0
        c = (row >> i) & 1
        h = ((row >> (i + 1)) & 1) if i + 1 < N else 0
        out |= eca(rule, l, c, h) << i
    return out


def ring_rows_by_time(rule: int, N: int, horizon: int) -> List[List[int]]:
    steps = [ring_step(rule, N, r) for r in range(1 << N)]
    by_t = [list(range(1 << N))]
    for _ in range(1, horizon):
        by_t.append([steps[r] for r in by_t[-1]])
    return by_t


def frame_positions(a: int, width: int, speed: int, t: int, N: int) -> Tuple[int, ...]:
    return tuple((a + speed * t + i) % N for i in range(width))


def _bits_from_row(row: int, positions: Sequence[int]) -> int:
    val = 0
    for i, p in enumerate(positions):
        val |= ((row >> p) & 1) << i
    return val


def frame_is_admissible(
    frame: Dict[str, int], N: int, obs_positions_by_t: Sequence[Sequence[int]]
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
        obs_local = [core_pos.index(p) for p in obs]
        states = set()
        out: Dict[int, int] = {}
        for row in rows_by_t[t]:
            st = _bits_from_row(row, core_pos)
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
            st = _bits_from_row(row, core_pos)
            st2 = _bits_from_row(row2, next_pos)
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
        "output_bits_per_layer": [len(o) for o in obs_positions_by_t[:horizon]],
        "obs_stream_count": len(streams),
        "admissible": True,
    }


def microscopic_task_layers(
    rule: int,
    N: int,
    obs_positions_by_t: Sequence[Sequence[int]],
    horizon: int,
    rows_by_t: Optional[List[List[int]]] = None,
) -> Dict[str, Any]:
    if rows_by_t is None:
        rows_by_t = ring_rows_by_time(rule, N, horizon)
    layers: List[Dict[str, Any]] = []
    for t in range(horizon):
        obs = tuple(p % N for p in obs_positions_by_t[t])
        states = sorted(set(rows_by_t[t]))
        out = {row: _bits_from_row(row, obs) for row in states}
        trans: Dict[int, Dict[int, int]] = {}
        if t < horizon - 1:
            image_next = set(rows_by_t[t + 1])
            for row in states:
                nxt = ring_step(rule, N, row)
                if nxt not in image_next:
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
        "output_bits_per_layer": [len(o) for o in obs_positions_by_t[:horizon]],
        "obs_stream_count": len(streams),
    }


def frame_family(N: int, max_width: int, speeds: Sequence[int]) -> List[Dict[str, int]]:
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
    rows_by_t = ring_rows_by_time(rule, N, horizon)
    micro = microscopic_task_layers(rule, N, obs_positions_by_t, horizon, rows_by_t)
    micro_cost = ml.layered_cost(micro["layers"])
    micro_profile = ml.layered_profile_fields(micro_cost)
    candidates: List[Dict[str, Any]] = []
    rejected: List[Dict[str, Any]] = []
    for frame in frames:
        ok, why = frame_is_admissible(frame, N, obs_positions_by_t)
        if not ok:
            rejected.append({"frame": dict(frame), "reason": why})
            continue
        induced = induced_task_layers(rule, N, frame, obs_positions_by_t, horizon, rows_by_t)
        cost = ml.layered_cost(induced["layers"])
        candidates.append(
            {
                "frame": dict(frame),
                "profile": ml.layered_profile_fields(cost),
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
    pareto = ml.pareto_minimal_indices(all_profiles)
    labels = ["microscopic_row"] + [
        f"a={c['frame']['a']},w={c['frame']['width']},v={c['frame']['speed']}"
        for c in candidates
    ]
    dominance = []
    for i, p in enumerate(all_profiles):
        for j, q in enumerate(all_profiles):
            if i == j:
                continue
            if ml.compare_profiles(p, q) == "p1_dominates":
                dominance.append({"dominates": labels[i], "dominated": labels[j]})
    return {
        "rule": rule,
        "N": N,
        "horizon": horizon,
        "obs_positions_by_t": [list(o) for o in obs_positions_by_t],
        "obs_stream_count": micro["obs_stream_count"],
        "task_clock_bits": ml.ceil_log2(horizon) if horizon > 1 else 0,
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
        "pareto_labels": [labels[i] for i in pareto],
        "dominance": dominance,
        "all_observable_streams_match": all(
            c["observable_streams_match_microscopic"] for c in candidates
        ),
    }


def translation_gauge_check(
    rule: int = 184, N: int = 6, horizon: int = 3, width: int = 2, speed: int = 1
) -> Dict[str, Any]:
    base_obs = [[t % N] for t in range(horizon)]
    base = economy_comparison(
        rule, N, horizon, base_obs, [{"a": 0, "width": width, "speed": speed}]
    )
    base_profile = base["candidates"][0]["profile"]
    checks = []
    all_equal = True
    for shift in range(1, N):
        shifted_obs = [[(t + shift) % N] for t in range(horizon)]
        res = economy_comparison(
            rule, N, horizon, shifted_obs, [{"a": shift, "width": width, "speed": speed}]
        )
        prof = res["candidates"][0]["profile"]
        same = ml.compare_profiles(base_profile, prof) == "equal"
        all_equal = all_equal and same
        checks.append(
            {
                "shift": shift,
                "profile": prof,
                "profile_equal_to_base": same,
                "obs_stream_count": res["obs_stream_count"],
            }
        )
    return {
        "rule": rule,
        "N": N,
        "horizon": horizon,
        "base_frame": {"a": 0, "width": width, "speed": speed},
        "base_obs_positions_by_t": base_obs,
        "base_profile": base_profile,
        "shift_checks": checks,
        "all_shifted_profiles_equal": all_equal,
    }


def frame_persistence_summary() -> Dict[str, Any]:
    """Exact persistence status across rules 0..255, widths 1..3, speeds -1/0/+1."""
    by_frame: Dict[str, int] = {}
    triples: List[Dict[str, Any]] = []
    for width in (1, 2, 3):
        for speed in (-1, 0, 1):
            count = 0
            for rule in range(256):
                T = moving_region_transducer(rule, width, speed)
                per = ml.persistent_report(T, background_input=0, zero_output=0)
                triples.append(
                    {
                        "rule": rule,
                        "width": width,
                        "speed": speed,
                        "nontrivial_persistent": per["nontrivial_persistent_mode"],
                    }
                )
                if per["nontrivial_persistent_mode"]:
                    count += 1
            by_frame[f"width={width},speed={speed}"] = count
    grid: Dict[Tuple[int, int], Dict[int, bool]] = {}
    for row in triples:
        grid.setdefault((row["rule"], row["width"]), {})[row["speed"]] = row[
            "nontrivial_persistent"
        ]
    moving_only = fixed_only = both = neither = 0
    for speeds in grid.values():
        p0 = speeds[0]
        moving = speeds[1] or speeds[-1]
        if moving and not p0:
            moving_only += 1
        elif p0 and not moving:
            fixed_only += 1
        elif p0 and moving:
            both += 1
        else:
            neither += 1
    rule184_w1 = {}
    for s in (-1, 0, 1):
        T = moving_region_transducer(184, 1, s)
        rule184_w1[str(s)] = ml.persistent_report(T)["nontrivial_persistent_mode"]
    return {
        "family": {"rules": "0..255", "widths": [1, 2, 3], "speeds": [-1, 0, 1]},
        "triples_scanned": len(triples),
        "nontrivial_persistent_counts_by_frame": by_frame,
        "rules_x_widths": {
            "moving_only": moving_only,
            "fixed_only": fixed_only,
            "both_moving_and_fixed": both,
            "neither": neither,
        },
        "rule184_width1_speeds": rule184_w1,
    }
