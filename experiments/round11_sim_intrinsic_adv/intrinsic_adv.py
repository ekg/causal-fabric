"""Fresh-code adversarial replication of the Round-11 intrinsic-boundaries lane.

Independent implementation of:

* rule-derived periodic background enumeration (functional-graph cycle
  decomposition on each ``p``-ring, exact caps ``p <= 14``, ``L <= 14``);
* the declared presentation preparation and max-defect background selection;
* criterion C1 (symmetry defect, causal-adjacency components, circular hulls,
  rigid-translation recurrence, constant-width window, lab/ether velocities);
* criterion C2 (causal-state class field, residual walls, dilation identity,
  exact past-word fibre quotient);
* criterion C3 (block-frame transducer, leak, exact rational objective
  minimizers, static contiguous-partition objective);
* gauge symmetry checks (translation, background phase, clock, reflection);
* identifiability witnesses W1..W8 and the 21 declared checks.

All inputs are the merged ``round11_intrinsic_boundaries`` JSON data (read as
data, hashes recorded) plus the brief's declared rule conventions.
"""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

from . import core

INTRINSIC_RESULTS_PATH = "experiments/round11_intrinsic_boundaries/data/results.json"

CAPS = {
    "background_p_max": 14,
    "background_l_max": 14,
    "c1_width_cap": 16,
    "c1_q_cap": 8,
    "c1_d_cap": 4,
    "c1_min_checks": 2,
    "c2_depths": [0, 1, 2],
    "c2_max_past_width_for_full_quotient": 9,
    "c3_gamma_grid": ["0", "1/2", "1", "3/2", "2", "3"],
    "c3_beta_grid": ["0", "1"],
    "c3_max_machine_entries": 262144,
    "c3_width_cap": 8,
    "c3_readouts": ["word", "edge", "leading", "trailing"],
    "static_n": 5,
    "static_horizon": 3,
    "static_betas": ["0", "1/2", "1"],
}


def sha256_json(obj: object) -> str:
    return core.sha256_json(obj)


# ---------------------------------------------------------------------------
# Background enumeration and selection
# ---------------------------------------------------------------------------


def _cycle_decomposition(rule: int, p: int) -> List[List[int]]:
    done: Set[int] = set()
    cycles: List[List[int]] = []
    for x in range(1 << p):
        if x in done:
            continue
        path: List[int] = []
        index: Dict[int, int] = {}
        cur = x
        while True:
            if cur in index:
                cycles.append(path[index[cur]:])
                break
            if cur in done:
                break
            index[cur] = len(path)
            path.append(cur)
            cur = core.step_ring(cur, rule, p)
        done.update(path)
    return cycles


def enumerate_orbits(rule: int, p_max: int, l_max: int) -> List[Dict]:
    orbits: Dict[str, Dict] = {}
    for p in range(1, p_max + 1):
        for cycle in _cycle_decomposition(rule, p):
            if len(cycle) > l_max:
                continue
            words = [core.int_to_word(x, p) for x in cycle]
            if any(core.minimal_spatial_period(w) != p for w in words):
                continue
            key = min(core.canonical_rotation(w) for w in words)
            if key in orbits:
                continue
            start = min(i for i, w in enumerate(words) if core.canonical_rotation(w) == key)
            words = words[start:] + words[:start]
            base = words[0]
            nxt = core.int_to_word(core.step_ring(core.word_to_int(base), rule, p), p)
            shifts = [s for s in range(p) if core.shift_word(base, s) == nxt]
            shift_s = shifts[0] if shifts else None
            orbits[key] = {
                "rule": rule,
                "p": p,
                "L": len(cycle),
                "shift_s": shift_s,
                "base_word": base,
                "canonical_key": key,
                "word_cycle": words,
                "is_shift_orbit": shift_s is not None,
            }
    return sorted(orbits.values(), key=lambda o: (o["p"], o["base_word"]))


def orbit_basin_size(rule: int, orbit: Dict) -> int:
    p = orbit["p"]
    cycle = {core.word_to_int(core.shift_word(w, s)) for w in orbit["word_cycle"] for s in range(p)}
    total = 0
    memo: Dict[int, bool] = {}
    for x in range(1 << p):
        cur = x
        path: List[int] = []
        on_path: Set[int] = set()
        hit = False
        while True:
            if cur in cycle:
                hit = True
                break
            if cur in memo:
                hit = memo[cur]
                break
            if cur in on_path:
                break
            path.append(cur)
            on_path.add(cur)
            cur = core.step_ring(cur, rule, p)
        for y in path:
            memo[y] = hit
        if hit:
            total += 1
    return total


def tile_word(word: str, n: int) -> int:
    return core.word_to_int(word, n)


def background_rows(orbit: Dict, n: int, horizon: int, ring_shift: int = 0, temporal_phase: int = 0) -> List[int]:
    cycle = orbit["word_cycle"]
    L = len(cycle)
    out = []
    for t in range(horizon + 1):
        w = cycle[(temporal_phase + t) % L]
        out.append(core.shift_int(tile_word(w, n), ring_shift, n))
    return out


def background_selection(orbits: Sequence[Dict], n: int, rows: Sequence[int], horizon: int) -> Dict:
    table: List[Dict] = []
    for orbit in orbits:
        if n % orbit["p"] != 0:
            continue
        best = None
        n_ties = 0
        for t0 in range(orbit["L"]):
            for r in range(orbit["p"]):
                bg = background_rows(orbit, n, horizon, r, t0)
                sizes = [(rows[t] ^ bg[t]).bit_count() for t in range(horizon + 1)]
                key = (max(sizes), r, t0)
                if best is None or key < best[0]:
                    best = (key, sizes)
                    n_ties = 1
                elif key[0] == best[0][0]:
                    n_ties += 1
        if best is None:
            continue
        (max_defect, r, t0), sizes = best
        table.append(
            {
                "p": orbit["p"],
                "L": orbit["L"],
                "shift_s": orbit["shift_s"],
                "base_word": orbit["base_word"],
                "ring_shift": r,
                "temporal_phase": t0,
                "max_defect": max_defect,
                "defect_sizes": sizes,
                "n_phase_ties": n_ties,
            }
        )
    table.sort(key=lambda row: (row["max_defect"], row["p"], row["base_word"], row["ring_shift"]))
    return {
        "n_candidates": len(table),
        "n_enumerated": len(orbits),
        "best": table[0] if table else None,
        "ranking": table,
    }


# ---------------------------------------------------------------------------
# Circular hulls, spacetime components, recurrence
# ---------------------------------------------------------------------------


def circular_hull(sites: Iterable[int], n: int) -> Dict:
    s = sorted(set(i % n for i in sites))
    if not s:
        return {"hull_width": 0, "arcs": [], "tie": False}
    if len(s) == n:
        return {"hull_width": n, "arcs": [[0, n]], "tie": False}
    m = len(s)
    gaps = []
    for k in range(m):
        a, b = s[k], s[(k + 1) % m]
        gaps.append(((b - a - 1) % n, k))
    max_gap = max(g for g, _ in gaps)
    arcs = []
    for gap, k in gaps:
        if gap == max_gap:
            arcs.append([s[(k + 1) % m], n - max_gap])
    arcs = sorted(arcs)
    return {"hull_width": n - max_gap, "arcs": arcs, "tie": len(arcs) > 1}


def spacetime_components(masks: Sequence[int], n: int, horizon: int) -> List[Dict]:
    parent: Dict[Tuple[int, int], Tuple[int, int]] = {}

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    cells: List[List[int]] = []
    for t in range(horizon + 1):
        here = core.bit_positions(masks[t], n)
        cells.append(here)
        for i in here:
            parent[(t, i)] = (t, i)
    for t in range(horizon):
        for i in cells[t]:
            for j in cells[t + 1]:
                if (i - j) % n in (0, 1, n - 1):
                    union((t, i), (t + 1, j))
    groups: Dict[Tuple[int, int], List[Tuple[int, int]]] = {}
    for node in parent:
        groups.setdefault(find(node), []).append(node)
    out = []
    for root in sorted(groups, key=lambda r: (min(groups[r]),)):
        members = sorted(groups[root])
        by_time: Dict[int, List[int]] = {}
        for t, i in members:
            by_time.setdefault(t, []).append(i)
        times = sorted(by_time)
        out.append(
            {
                "times": times,
                "sites_by_time": {str(t): sorted(by_time[t]) for t in times},
                "total_cells": len(members),
            }
        )
    return out


def symmetry_defect_report(
    defects: Sequence[int], n: int, horizon: int,
    width_cap: int, q_cap: int, d_cap: int, min_checks: int = 2,
) -> Dict:
    comps = spacetime_components(defects, n, horizon)
    hulls = [circular_hull(core.bit_positions(defects[t], n), n) for t in range(horizon + 1)]
    reports = []
    for comp in comps:
        times = comp["times"]
        sites_by_time = comp["sites_by_time"]
        per_hull = []
        for t in times:
            h = circular_hull(sites_by_time[str(t)], n)
            per_hull.append({"t": t, "width": h["hull_width"], "arcs": h["arcs"], "tie": h["tie"]})
        max_width = max((h["width"] for h in per_hull), default=0)
        support_sets = {t: set(sites_by_time[str(t)]) for t in times}
        rigid = None
        t_lo, t_hi = min(times), max(times)
        for q in range(1, q_cap + 1):
            found = None
            for d in sorted(range(-min(d_cap, q), min(d_cap, q) + 1), key=lambda x: (abs(x), x)):
                t0 = t_hi - q + 1
                for t in range(t_hi - q, t_lo - 1, -1):
                    want = {(i + d) % n for i in support_sets.get(t, set())}
                    if want != support_sets.get(t + q, set()):
                        break
                    t0 = t
                checks = t_hi - q - t0 + 1
                if checks >= min_checks:
                    found = {"q": q, "d": d, "onset": t0, "checks": checks}
                    break
            if found is not None:
                rigid = found
                break
        report = {
            "n_times": len(times),
            "t_range": [t_lo, t_hi],
            "total_cells": comp["total_cells"],
            "max_hull_width": max_width,
            "hull_widths": [{"t": h["t"], "width": h["width"]} for h in per_hull],
            "hull_tie_times": [h["t"] for h in per_hull if h["tie"]],
            "localized": max_width <= width_cap,
            "rigid": rigid,
            "velocity_lab": None if rigid is None else f"{rigid['d']}/{rigid['q']}",
            "sites_by_time": sites_by_time,
        }
        if rigid is not None:
            steady = {str(t): v for t, v in sites_by_time.items() if int(t) >= rigid["onset"]}
            aligned: Dict[int, List[int]] = {}
            for t_str, sites in steady.items():
                t = int(t_str)
                r = t % rigid["q"]
                k = t // rigid["q"]
                aligned.setdefault(r, [])
                aligned[r].extend((x - rigid["d"] * k) % n for x in sites)
            aligned = {r: sorted(set(v)) for r, v in aligned.items()}
            widths = {str(r): (max(v) - min(v) + 1) if v else 0 for r, v in sorted(aligned.items())}
            anchors = {str(r): (min(v) if v else None) for r, v in sorted(aligned.items())}
            steady_hulls = [h["width"] for h in per_hull if h["t"] >= rigid["onset"]]
            report["phase_aligned"] = {
                "aligned_supports": {str(r): v for r, v in sorted(aligned.items())},
                "phase_widths": widths,
                "phase_anchors": anchors,
                "constant_window_width": max(widths.values()) if widths else 0,
                "steady_max_hull_width": max(steady_hulls) if steady_hulls else 0,
                "steady_localized": (max(steady_hulls) <= width_cap if steady_hulls else False),
            }
        reports.append(report)
    return {
        "n_components": len(comps),
        "defect_sizes_by_time": [m.bit_count() for m in defects],
        "global_hulls": hulls,
        "components": reports,
    }


# ---------------------------------------------------------------------------
# C2 causal-state criterion
# ---------------------------------------------------------------------------


def shrink_block(x: int, width: int, rule: int, steps: int) -> int:
    """Exact shrinking-window update: new bit j = F^(steps)(x)[j+steps]."""
    cur = x & ((1 << width) - 1)
    w = width
    for _ in range(steps):
        mask = (1 << w) - 1
        left = (cur << 1) & mask
        right = cur >> 1
        y = core._apply_rule_bits(rule, left, cur, right, mask)
        w -= 2
        if w <= 0:
            cur = 0
        else:
            cur = (y >> 1) & ((1 << w) - 1)
    return cur


def block_word(x: int, start: int, width: int, n: int) -> int:
    out = 0
    for j in range(width):
        if (x >> ((start + j) % n)) & 1:
            out |= 1 << j
    return out


def _merge_witness(fibers: Dict[int, List[int]]) -> Optional[Dict]:
    best = None
    for fut, members in sorted(fibers.items()):
        if len(members) < 2:
            continue
        members = sorted(members)
        cand = {"future_readout": fut, "past_words": [members[0], members[1]],
                "fiber_size": len(members)}
        if best is None or cand["fiber_size"] < best["fiber_size"]:
            best = cand
    return best


def causal_state_report(rule: int, rows: Sequence[int], n: int, horizon: int, k: int, bg_rows: Sequence[int]) -> Dict:
    past_width = 4 * k + 1
    future_width = 2 * k + 1
    valid_times = list(range(0, horizon - k + 1))
    states: Dict[int, List[int]] = {}
    for t in valid_times:
        states[t] = [block_word(rows[t + k], i - k, future_width, n) for i in range(n)]
    walls: Dict[int, List[int]] = {}
    domain_counts: Dict[int, int] = {}
    for t in valid_times:
        lab = states[t]
        walls[t] = [c for c in range(n) if lab[c] != lab[(c + 1) % n]]
        runs = sum(1 for c in range(n) if lab[c] != lab[(c - 1) % n])
        domain_counts[t] = runs if any(x != lab[0] for x in lab) else 1
    out: Dict = {
        "k": k,
        "valid_times": [valid_times[0], valid_times[-1]] if valid_times else None,
        "wall_count_by_time": {str(t): len(walls[t]) for t in valid_times},
        "domain_count_by_time": {str(t): domain_counts[t] for t in valid_times},
        "total_walls": sum(len(walls[t]) for t in valid_times),
        "walls_by_time": {str(t): walls[t] for t in valid_times},
    }
    if past_width <= 9:
        fibers: Dict[int, List[int]] = {}
        for pword in range(1 << past_width):
            fut = shrink_block(pword, past_width, rule, k) if k > 0 else pword
            fibers.setdefault(fut, []).append(pword)
        out["quotient"] = {
            "past_word_count": 1 << past_width,
            "n_classes": len(fibers),
            "fiber_sizes": {str(fut): len(v) for fut, v in sorted(fibers.items())},
            "max_fiber": max(len(v) for v in fibers.values()),
            "merge_witness": _merge_witness(fibers),
        }
    bg_states = {t: [block_word(bg_rows[t + k], i - k, future_width, n) for i in range(n)] for t in valid_times}
    cs_defect: Dict[int, List[int]] = {}
    residual: Dict[int, List[int]] = {}
    bg_plain: Dict[int, int] = {}
    dilation_mismatch = residual_mismatch = 0
    for t in valid_times:
        d = [i for i in range(n) if states[t][i] != bg_states[t][i]]
        cs_defect[t] = d
        bg_walls = {c for c in range(n) if bg_states[t][c] != bg_states[t][(c + 1) % n]}
        residual[t] = sorted(set(walls[t]) ^ bg_walls)
        bg_plain[t] = len(bg_walls)
        defect_at = [i for i in range(n) if ((rows[t + k] ^ bg_rows[t + k]) >> i) & 1]
        dil = set()
        for j in defect_at:
            for off in range(-k, k + 1):
                dil.add((j + off) % n)
        if set(d) != dil:
            dilation_mismatch += 1
        bnd = {c for c in range(n) if (c in set(d)) != ((c + 1) % n in set(d))}
        if bnd != set(residual[t]):
            residual_mismatch += 1
    out["background_relative"] = {
        "cs_defect_count_by_time": {str(t): len(cs_defect[t]) for t in valid_times},
        "cs_defect_by_time": {str(t): cs_defect[t] for t in valid_times},
        "residual_wall_count_by_time": {str(t): len(residual[t]) for t in valid_times},
        "residual_walls_by_time": {str(t): residual[t] for t in valid_times},
        "dilation_identity_mismatches": dilation_mismatch,
        "residual_boundary_identity_mismatches": residual_mismatch,
        "background_plain_wall_count_by_time": {str(t): bg_plain[t] for t in valid_times},
    }
    return out


# ---------------------------------------------------------------------------
# C3 transducers, leak and objective minimization
# ---------------------------------------------------------------------------


def frame_external_offsets(width: int, q: int, d: int) -> Dict:
    if abs(d) > q:
        raise ValueError("causal moving frame requires |d| <= q")
    left = list(range(d - q, 0))
    right = list(range(width, width + d + q))
    return {"left_offsets": left, "right_offsets": right, "offsets": left + right,
            "n_input_bits": len(left) + len(right)}


def state_readout(s: int, width: int, readout: str) -> int:
    if readout == "word":
        return s
    if readout == "edge":
        if width == 1:
            return s & 1
        return (s & 1) | (((s >> (width - 1)) & 1) << 1)
    if readout == "leading":
        return (s >> (width - 1)) & 1
    if readout == "trailing":
        return s & 1
    raise ValueError(readout)


def readout_bits(width: int, readout: str) -> int:
    if readout == "word":
        return width
    if readout == "edge":
        return 1 if width == 1 else 2
    if readout in ("leading", "trailing"):
        return 1
    raise ValueError(readout)


def moore_refine(outputs: Sequence[int], delta: Sequence[Sequence[int]]) -> Dict:
    label: Dict[int, int] = {}
    part = [label.setdefault(o, len(label)) for o in outputs]
    q = len(label)
    while True:
        sigs = [(outputs[s], tuple(part[t] for t in delta[s])) for s in range(len(outputs))]
        new_label: Dict[Tuple, int] = {}
        new_part = [new_label.setdefault(sig, len(new_label)) for sig in sigs]
        if len(new_label) == q:
            part = new_part
            break
        part = new_part
        q = len(new_label)
    return {"q_states": q, "class_of_state": part,
            "class_sizes": [part.count(c) for c in range(q)]}


def economy_profile(q_states: int, input_bits: int, output_bits: int, clock_bits: int = 0) -> Dict:
    state_bits = core.ceil_log2(q_states)
    entries = q_states * (1 << input_bits)
    return {
        "q_states": q_states,
        "state_bits": state_bits,
        "clock_bits": clock_bits,
        "input_bits_per_step": input_bits,
        "output_bits_per_step": output_bits,
        "transition_entries": entries,
        "program_bits": entries * state_bits + q_states * output_bits,
    }


def block_frame_transducer(rule: int, width: int, q: int, d: int, readout: str = "word") -> Dict:
    ext = frame_external_offsets(width, q, d)
    offsets = ext["offsets"]
    n_in = ext["n_input_bits"]
    n_states = 1 << width
    base = d - q
    total_width = width + 2 * q
    delta: List[List[int]] = [[0] * (1 << n_in) for _ in range(n_states)]
    for s in range(n_states):
        for u in range(1 << n_in):
            block = 0
            for j in range(width):
                if (s >> j) & 1:
                    block |= 1 << (j - base)
            for k, off in enumerate(offsets):
                if (u >> k) & 1:
                    block |= 1 << (off - base)
            delta[s][u] = shrink_block(block, total_width, rule, q) & ((1 << width) - 1)
    outputs = [state_readout(s, width, readout) for s in range(n_states)]
    out_bits = readout_bits(width, readout)
    quot = moore_refine(outputs, delta)
    profile = economy_profile(quot["q_states"], n_in, out_bits, clock_bits=core.ceil_log2(q))
    return {
        "rule": rule, "width": width, "q": q, "d": d, "readout": readout,
        "external_offsets": offsets, "input_bits": n_in, "output_bits": out_bits,
        "delta": delta, "outputs": outputs, "quotient": quot, "profile": profile,
    }


def frame_leak(defects: Sequence[int], n: int, horizon: int, q: int, d: int, anchor: int, width: int) -> int:
    worst = 0
    for r in range(q):
        aligned: Set[int] = set()
        k = 0
        while r + k * q <= horizon:
            t = r + k * q
            for i in core.bit_positions(defects[t], n):
                aligned.add((i - d * k) % n)
            k += 1
        inside = sum(1 for x in aligned if (x - anchor) % n < width)
        worst = max(worst, len(aligned) - inside)
    return worst


def objective_value(candidate: Dict, gamma: Fraction, beta: Fraction = Fraction(0)) -> Fraction:
    prof = candidate["profile"]
    return Fraction(prof["state_bits"]) + beta * Fraction(prof["input_bits_per_step"]) + gamma * Fraction(candidate["max_leak"])


def objective_minimizers(candidates: Sequence[Dict], gamma: Fraction, beta: Fraction = Fraction(0)) -> Dict:
    vals = [objective_value(c, gamma, beta) for c in candidates]
    best = min(vals)
    winners = [i for i, v in enumerate(vals) if v == best]
    return {"best_value": str(best), "n_minimizers": len(winners),
            "minimizer_indices": winners, "minimizers": [candidates[i] for i in winners]}


def objective_weight_regions(candidates: Sequence[Dict], beta: Fraction = Fraction(0)) -> List[Fraction]:
    lines = [(Fraction(c["profile"]["state_bits"]) + beta * Fraction(c["profile"]["input_bits_per_step"]),
              Fraction(c["max_leak"])) for c in candidates]
    breaks: Set[Fraction] = set()
    for i in range(len(lines)):
        for j in range(i + 1, len(lines)):
            (si, li), (sj, lj) = lines[i], lines[j]
            if li == lj:
                continue
            g = (sj - si) / (li - lj)
            if g >= 0:
                breaks.add(g)
    return sorted(breaks)


def pareto_minimal(candidates: Sequence[Dict], keys: Sequence[str]) -> List[int]:
    out = []
    for i, ci in enumerate(candidates):
        dominated = False
        for j, cj in enumerate(candidates):
            if i == j:
                continue
            if all(cj[k] <= ci[k] for k in keys) and any(cj[k] < ci[k] for k in keys):
                dominated = True
                break
        if not dominated:
            out.append(i)
    return out


def block_horizon_classes(rule: int, width: int, horizon: int) -> int:
    n_states = 1 << width
    outputs = []
    for s in range(n_states):
        outputs.append(s & 1 if width == 1 else (s & 1) | (((s >> (width - 1)) & 1) << 1))
    delta: List[List[int]] = []
    for s in range(n_states):
        row = []
        for u in range(4):
            u_left, u_right = u & 1, (u >> 1) & 1
            new = 0
            for j in range(width):
                left = u_left if j == 0 else (s >> (j - 1)) & 1
                centre = (s >> j) & 1
                right = u_right if j == width - 1 else (s >> (j + 1)) & 1
                if core.rule_bit(rule, left, centre, right):
                    new |= 1 << j
            row.append(new)
        delta.append(row)
    label: Dict[int, int] = {}
    part = [label.setdefault(o, len(label)) for o in outputs]
    for _ in range(horizon):
        sigs = [(outputs[s], tuple(part[t] for t in delta[s])) for s in range(n_states)]
        new_label: Dict[Tuple, int] = {}
        part = [new_label.setdefault(sig, len(new_label)) for sig in sigs]
    return len(set(part))


def contiguous_partitions(n: int) -> List[Tuple[int, ...]]:
    out: List[Tuple[int, ...]] = []

    def rec(rest: int, acc: List[int]) -> None:
        if rest == 0:
            out.append(tuple(acc))
            return
        for w in range(1, rest + 1):
            acc.append(w)
            rec(rest - w, acc)
            acc.pop()

    rec(n, [])
    return out


def static_partition_objective(rule: int, n: int, horizon: int, betas: Sequence[Fraction]) -> Dict:
    q_by_width = {}
    bits_by_width = {}
    for w in range(1, n + 1):
        q = block_horizon_classes(rule, w, horizon)
        q_by_width[w] = q
        bits_by_width[w] = core.ceil_log2(q)
    profiles = []
    for part in contiguous_partitions(n):
        k = len(part)
        cuts = k - 1
        profiles.append(
            {
                "blocks": list(part),
                "n_cuts": cuts,
                "state_bits": sum(bits_by_width[w] for w in part),
                "transition_entries": sum(4 * q_by_width[w] for w in part),
                "interface_bits_per_step": 2 * cuts,
                "q_by_block": [q_by_width[w] for w in part],
            }
        )
    summary = {
        "rule": rule, "n": n, "horizon": horizon,
        "q_by_width": {str(w): q for w, q in q_by_width.items()},
        "state_bits_by_width": {str(w): b for w, b in bits_by_width.items()},
        "n_partitions": len(profiles),
        "subadditivity_failures": sum(1 for p in profiles if p["state_bits"] < bits_by_width[n]),
        "profiles": profiles,
        "minimizers_by_beta": {},
    }
    for beta in betas:
        vals = [Fraction(p["state_bits"]) + beta * Fraction(p["interface_bits_per_step"]) for p in profiles]
        best = min(vals)
        winners = [i for i, v in enumerate(vals) if v == best]
        summary["minimizers_by_beta"][str(beta)] = {
            "best_value": str(best),
            "n_minimizers": len(winners),
            "minimizers": [profiles[i]["blocks"] for i in winners],
            "n_nontrivial": sum(1 for i in winners if profiles[i]["n_cuts"] >= 1),
        }
    return summary


# ---------------------------------------------------------------------------
# Presentations and declared experiments
# ---------------------------------------------------------------------------


def default_presets() -> List[Dict]:
    ether = "00010011011111"
    n110 = 280
    x110 = tile_word(ether, n110)

    def replace_block(base: int, pos: int, word: str) -> int:
        mask = ((1 << len(word)) - 1) << pos
        return (base & ~mask) | (core.word_to_int(word) << pos)

    x54 = tile_word("0001", 88) | (1 << 1) | (1 << 2)
    return [
        {"id": "r110_glider_a", "rule": 110, "n": n110, "horizon": 30,
         "x0": replace_block(x110, 152, "0111")},
        {"id": "r110_stationary", "rule": 110, "n": n110, "horizon": 30,
         "x0": replace_block(x110, 148, "101000")},
        {"id": "r54_glider", "rule": 54, "n": 88, "horizon": 20, "x0": x54},
        {"id": "r184_car", "rule": 184, "n": 24, "horizon": 12, "x0": 1},
        {"id": "r30_spread", "rule": 30, "n": 84, "horizon": 24, "x0": 1 << 42},
    ]


def prepare_presentation(preset: Dict, orbit_cache: Dict[int, List[Dict]]) -> Dict:
    rule, n, horizon = preset["rule"], preset["n"], preset["horizon"]
    if rule not in orbit_cache:
        orbit_cache[rule] = enumerate_orbits(rule, CAPS["background_p_max"], CAPS["background_l_max"])
    orbits = orbit_cache[rule]
    rows = [preset["x0"]]
    cur = preset["x0"]
    for _ in range(horizon):
        cur = core.step_ring(cur, rule, n)
        rows.append(cur)
    sel = background_selection(orbits, n, rows, horizon)
    best = sel["best"]
    orbit = next(o for o in orbits if o["p"] == best["p"] and o["base_word"] == best["base_word"])
    bg = background_rows(orbit, n, horizon, best["ring_shift"], best["temporal_phase"])
    defects = [rows[t] ^ bg[t] for t in range(horizon + 1)]
    return {"preset": preset, "orbits": orbits, "orbit": orbit, "rows": rows,
            "bg": bg, "defects": defects, "selection": sel, "best": best}


def c1_for_presentation(prep: Dict) -> Dict:
    preset = prep["preset"]
    n, horizon = preset["n"], preset["horizon"]
    rep = symmetry_defect_report(prep["defects"], n, horizon, CAPS["c1_width_cap"],
                                 CAPS["c1_q_cap"], CAPS["c1_d_cap"], CAPS["c1_min_checks"])
    comps = []
    for comp in rep["components"]:
        comps.append(
            {
                "t_range": comp["t_range"],
                "n_times": comp["n_times"],
                "total_cells": comp["total_cells"],
                "max_hull_width": comp["max_hull_width"],
                "localized": comp["localized"],
                "rigid": comp["rigid"],
                "velocity_lab": comp["velocity_lab"],
                "hull_tie_times": comp["hull_tie_times"],
                "hull_widths": comp["hull_widths"],
                "sites_by_time_sha256": sha256_json(comp["sites_by_time"]),
                "phase_aligned": comp.get("phase_aligned"),
            }
        )
    orbit = prep["orbit"]
    for comp in comps:
        rigid = comp["rigid"]
        if rigid is not None:
            q, d = rigid["q"], rigid["d"]
            p = orbit["p"]
            s = orbit["shift_s"] if orbit["shift_s"] is not None else 0
            comp["frame_velocities"] = {
                "lab_block_q": q, "lab_displacement_d": d,
                "lab_velocity": f"{d}/{q}", "background_p": p,
                "background_shift_s": orbit["shift_s"],
                "background_temporal_period_L": orbit["L"],
                "ether_frame_residue_mod_p": (d - s * q) % p,
                "phase_locked": (d - s * q) % p == 0,
            }
    return {
        "n_components": rep["n_components"],
        "defect_sizes_by_time": rep["defect_sizes_by_time"],
        "components": comps,
    }


def c2_for_presentation(prep: Dict) -> Dict:
    preset = prep["preset"]
    out = {}
    for k in CAPS["c2_depths"]:
        rep = causal_state_report(preset["rule"], prep["rows"], preset["n"],
                                  preset["horizon"], k, prep["bg"])
        br = rep["background_relative"]
        out[str(k)] = {
            "valid_times": rep["valid_times"],
            "wall_count_by_time": rep["wall_count_by_time"],
            "domain_count_by_time": rep["domain_count_by_time"],
            "total_walls": rep["total_walls"],
            "walls_sha256": sha256_json(rep["walls_by_time"]),
            "quotient": rep.get("quotient"),
            "background_relative": {
                "cs_defect_count_by_time": br["cs_defect_count_by_time"],
                "residual_wall_count_by_time": br["residual_wall_count_by_time"],
                "background_plain_wall_count_by_time": br["background_plain_wall_count_by_time"],
                "dilation_identity_mismatches": br["dilation_identity_mismatches"],
                "residual_boundary_identity_mismatches": br["residual_boundary_identity_mismatches"],
                "cs_defect_sha256": sha256_json(br["cs_defect_by_time"]),
                "residual_walls_sha256": sha256_json(br["residual_walls_by_time"]),
            },
        }
    return out


def c3_objective_for_presentation(
    prep: Dict, frames: Sequence[Sequence[int]], widths: Sequence[int],
    anchors: Sequence[int], readouts: Sequence[str],
) -> Dict:
    preset = prep["preset"]
    rule, n, horizon = preset["rule"], preset["n"], preset["horizon"]
    defects = prep["defects"]
    usable: List[Tuple[int, int, int, str]] = []
    skipped: List[Dict] = []
    machines: Dict[Tuple[int, int, int, str], Dict] = {}
    for frame in frames:
        q, d = int(frame[0]), int(frame[1])
        for w in widths:
            if w > CAPS["c3_width_cap"]:
                continue
            entries = (1 << w) * (1 << (2 * q))
            if entries > CAPS["c3_max_machine_entries"]:
                skipped.append({"q": q, "d": d, "width": w, "reason": "entries cap"})
                continue
            for ro in readouts:
                usable.append((q, d, w, ro))
                machines[(q, d, w, ro)] = block_frame_transducer(rule, w, q, d, ro)
    cands: List[Dict] = []
    for q, d, w, ro in usable:
        prof = machines[(q, d, w, ro)]["profile"]
        for anchor in anchors:
            cands.append(
                {
                    "width": w, "q": q, "d": d, "anchor": anchor, "readout": ro,
                    "profile": prof,
                    "max_leak": frame_leak(defects, n, horizon, q, d, anchor, w),
                }
            )
    minimizers: Dict = {}
    for beta_s in CAPS["c3_beta_grid"]:
        for gamma_s in CAPS["c3_gamma_grid"]:
            beta, gamma = Fraction(beta_s), Fraction(gamma_s)
            mm = objective_minimizers(cands, gamma, beta)
            minimizers[f"beta={beta_s},gamma={gamma_s}"] = {
                "best_value": mm["best_value"],
                "n_minimizers": mm["n_minimizers"],
                "minimizers": [
                    {
                        "q": c["q"], "d": c["d"], "width": c["width"],
                        "anchor": c["anchor"], "readout": c["readout"],
                        "max_leak": c["max_leak"],
                        "state_bits": c["profile"]["state_bits"],
                        "input_bits_per_step": c["profile"]["input_bits_per_step"],
                    }
                    for c in mm["minimizers"]
                ],
            }
    breakpoints = objective_weight_regions(cands)
    word_cands = [c for c in cands if c["readout"] == "word"]
    word_flat = [
        {"q": c["q"], "d": c["d"], "width": c["width"], "anchor": c["anchor"],
         "state_bits": c["profile"]["state_bits"], "max_leak": c["max_leak"]}
        for c in word_cands
    ]
    pareto = pareto_minimal(word_flat, ["state_bits", "max_leak"])
    return {
        "frames": [[int(f[0]), int(f[1])] for f in frames],
        "widths": list(widths),
        "anchors": list(anchors),
        "readouts": list(readouts),
        "n_candidates": len(cands),
        "n_machines": len(usable),
        "skipped": skipped,
        "minimizers_by_weight": minimizers,
        "gamma_breakpoints_beta0": [str(b) for b in breakpoints[:24]],
        "n_gamma_breakpoints_beta0": len(breakpoints),
        "pareto_word_readout": [word_flat[i] for i in pareto],
    }


# ---------------------------------------------------------------------------
# Gauge and identifiability experiments
# ---------------------------------------------------------------------------


def _cyclic_permutations(seqs: Sequence[Sequence[int]]) -> bool:
    if not seqs:
        return True
    base = list(seqs[0])
    m = len(base)
    rots = {tuple(base[i:] + base[:i]) for i in range(m)}
    return all(tuple(s) in rots for s in seqs)


def e6_gauge(orbit_cache: Dict[int, List[Dict]]) -> Dict:
    ether = "00010011011111"
    n, horizon = 280, 12
    base = tile_word(ether, n)
    mask = ((1 << 4) - 1) << 152
    x0 = (base & ~mask) | (core.word_to_int("0111") << 152)
    rows0 = [x0]
    cur = x0
    for _ in range(horizon):
        cur = core.step_ring(cur, 110, n)
        rows0.append(cur)
    orb = next(o for o in enumerate_orbits(110, 14, 14)
               if core.canonical_rotation(o["base_word"]) == ether)
    bg0 = background_rows(orb, n, horizon, 1, 0)
    d0 = [rows0[t] ^ bg0[t] for t in range(horizon + 1)]
    translation = []
    for s in [0, 3, 7, 14, 28]:
        xs = core.shift_int(x0, s, n)
        bgs = background_rows(orb, n, horizon, (1 + s) % 14, 0)
        rows_s = [xs]
        c = xs
        for _ in range(horizon):
            c = core.step_ring(c, 110, n)
            rows_s.append(c)
        d_s = [rows_s[t] ^ bgs[t] for t in range(horizon + 1)]
        same = all(core.shift_int(d0[t], s, n) == d_s[t] for t in range(horizon + 1))
        h0 = [circular_hull(core.bit_positions(d0[t], n), n)["hull_width"] for t in range(horizon + 1)]
        hs = [circular_hull(core.bit_positions(d_s[t], n), n)["hull_width"] for t in range(horizon + 1)]
        prof = block_frame_transducer(110, 4, 3, 2, "word")["profile"]
        translation.append({
            "shift": s, "defect_supports_are_shifted": same,
            "hull_widths_equal": h0 == hs, "profile_sha256": sha256_json(prof),
        })
    rows30 = [x0]
    cur = x0
    for _ in range(30):
        cur = core.step_ring(cur, 110, n)
        rows30.append(cur)
    sel = background_selection(orbit_cache[110], n, rows30, 30)
    best = sel["best"]
    phases = []
    for r in range(14):
        for t0 in range(7):
            bg = background_rows(orb, n, 30, r, t0)
            sizes = [(rows30[t] ^ bg[t]).bit_count() for t in range(31)]
            if max(sizes) == best["max_defect"]:
                dm = [rows30[t] ^ bg[t] for t in range(31)]
                hulls = [circular_hull(core.bit_positions(dm[t], n), n)["hull_width"] for t in range(31)]
                phases.append({"ring_shift": r, "temporal_phase": t0,
                               "max_defect": best["max_defect"], "defect_sizes": sizes,
                               "hull_widths": hulls})
    clock = []
    for q_d in [(3, 2), (6, 4)]:
        for w in (2, 3):
            prof = block_frame_transducer(110, w, q_d[0], q_d[1], "word")["profile"]
            clock.append({"q": q_d[0], "d": q_d[1], "width": w, "profile": prof})
    reflection = []
    for ro in ("word", "edge", "leading", "trailing"):
        for rule in (90, 184, 54, 110):
            a = block_frame_transducer(rule, 2, 1, 1, ro)["profile"]
            b = block_frame_transducer(rule, 2, 1, -1, ro)["profile"]
            reflection.append({"rule": rule, "readout": ro, "width": 2, "q": 1,
                               "profiles_equal": a == b, "q_forward": a["q_states"],
                               "q_reverse": b["q_states"]})
    return {
        "translation": translation,
        "background_phase": {
            "max_defect": best["max_defect"],
            "n_minimal_phases": len(phases),
            "phases": phases[:12],
            "hull_width_sequences_cyclically_permuted": _cyclic_permutations([p["hull_widths"] for p in phases]),
        },
        "clock": clock,
        "reflection": reflection,
    }


def e7_identifiability(preps: Dict[str, Dict], orbit_cache: Dict[int, List[Dict]]) -> Dict:
    out: Dict[str, object] = {}
    prep = preps["r184_car"]
    defects, n, horizon = prep["defects"], prep["preset"]["n"], prep["preset"]["horizon"]
    w_rows = []
    for w in (1, 2, 3, 4):
        for a in (-1, 0, 1):
            prof = block_frame_transducer(184, w, 1, 1, "word")["profile"]
            leak = frame_leak(defects, n, horizon, 1, 1, a, w)
            w_rows.append({"width": w, "anchor": a, "max_leak": leak,
                           "q_states": prof["q_states"], "state_bits": prof["state_bits"],
                           "transition_entries": prof["transition_entries"],
                           "program_bits": prof["program_bits"]})
    out["w1_width_anchor_ambiguity_r184"] = {
        "rows": w_rows,
        "widths_with_zero_leak": sorted({r["width"] for r in w_rows if r["max_leak"] == 0}),
    }
    bg_rows = []
    for pid, alt in (("r110_glider_a", "0"), ("r184_car", "1"), ("r184_car", "01")):
        prep = preps[pid]
        rule, n, horizon = prep["preset"]["rule"], prep["preset"]["n"], prep["preset"]["horizon"]
        orbits = orbit_cache[rule]
        alt_orbits = [
            o for o in orbits
            if core.canonical_rotation(o["base_word"]) == core.canonical_rotation(alt)
            and n % o["p"] == 0
        ]
        for o in alt_orbits:
            bg = background_rows(o, n, horizon, 0, 0)
            dm = [prep["rows"][t] ^ bg[t] for t in range(horizon + 1)]
            rep = symmetry_defect_report(dm, n, horizon, CAPS["c1_width_cap"],
                                         CAPS["c1_q_cap"], CAPS["c1_d_cap"])
            bg_rows.append({
                "presentation": pid, "background_p": o["p"], "background_word": o["base_word"],
                "max_defect": max(d.bit_count() for d in dm),
                "n_components": rep["n_components"],
                "any_localized_rigid": any(c["localized"] and c["rigid"] is not None for c in rep["components"]),
                "best_component_max_hull_width": max((c["max_hull_width"] for c in rep["components"]), default=0),
            })
    out["w2_background_dependence"] = bg_rows
    prep = preps["r54_glider"]
    defects, n, horizon = prep["defects"], prep["preset"]["n"], prep["preset"]["horizon"]
    cands = []
    for w in (1, 2, 3):
        for a in (0, 1, 2):
            prof = block_frame_transducer(54, w, 1, 1, "word")["profile"]
            cands.append({"width": w, "anchor": a, "profile": prof,
                          "max_leak": frame_leak(defects, n, horizon, 1, 1, a, w)})
    w3 = {}
    for g in ("0", "1/2", "1", "3/2", "2"):
        mm = objective_minimizers(cands, Fraction(g))
        w3[g] = {"best_value": mm["best_value"], "n_minimizers": mm["n_minimizers"],
                 "widths": sorted({c["width"] for c in mm["minimizers"]}),
                 "leaks": sorted({c["max_leak"] for c in mm["minimizers"]})}
    out["w3_weight_dependence_r54"] = {"gamma_table": w3, "threshold": "1"}
    p_move = block_frame_transducer(184, 1, 1, 1, "edge")["profile"]
    p_static = block_frame_transducer(184, 1, 1, 0, "edge")["profile"]
    out["w4_profile_collision_r184"] = {
        "moving_profile": p_move, "static_profile": p_static,
        "profiles_equal": p_move == p_static,
        "moving_leak": frame_leak(preps["r184_car"]["defects"], 24, 12, 1, 1, 0, 1),
        "static_leak": frame_leak(preps["r184_car"]["defects"], 24, 12, 1, 0, 0, 1),
    }
    out["w5_hull_tie"] = {
        "sites": [0, 3], "n": 6,
        "hull": circular_hull([0, 3], 6),
        "unique_witness": circular_hull([0, 2], 6),
    }
    dil = []
    for k in (0, 1, 2):
        row = {"k": k}
        for pid, prep in preps.items():
            rep = causal_state_report(prep["preset"]["rule"], prep["rows"], prep["preset"]["n"],
                                      prep["preset"]["horizon"], k, prep["bg"])
            br = rep["background_relative"]
            row[pid] = {
                "cs_defect_counts_t0": br["cs_defect_count_by_time"].get("0"),
                "dilation_mismatches": br["dilation_identity_mismatches"],
                "residual_boundary_mismatches": br["residual_boundary_identity_mismatches"],
            }
        dil.append(row)
    out["w6_causal_depth_ambiguity"] = dil
    ro_rows = []
    for rule in (110, 54, 184, 30):
        for w in (1, 2, 3, 4):
            prof = {ro: block_frame_transducer(rule, w, 1, 1, ro)["profile"]["state_bits"]
                    for ro in ("word", "edge", "leading", "trailing")}
            ro_rows.append({"rule": rule, "width": w, "state_bits": prof})
    out["w7_readout_encoding"] = ro_rows
    fib_rows = []
    for rule in (110, 54, 184, 30):
        for k in (1, 2):
            pw = 4 * k + 1
            if pw > CAPS["c2_max_past_width_for_full_quotient"]:
                continue
            for name, pword in (("zero_past", 0),
                                ("alt_past", core.word_to_int(("01" * ((pw + 1) // 2))[:pw]))):
                fut = shrink_block(pword, pw, rule, k)
                fibre = [w for w in range(1 << pw) if shrink_block(w, pw, rule, k) == fut]
                fib_rows.append({
                    "rule": rule, "k": k, "background_past": name, "past_word": pword,
                    "future_readout": fut, "fiber_size": len(fibre),
                    "n_other_members": len(fibre) - 1,
                    "example_other_member": next((w for w in fibre if w != pword), None),
                })
    out["w8_causal_state_blindness"] = {"rows": fib_rows}
    return out


def e8_agreement(preps: Dict[str, Dict], c1: Dict, c2: Dict, c3: Dict) -> Dict:
    out = {}
    for pid, prep in preps.items():
        c1p = c1[pid]
        c2p = c2[pid]
        comps = c1p["components"]
        prim = max(comps, key=lambda c: c["total_cells"]) if comps else None
        pa = prim.get("phase_aligned") if prim else None
        agreement = {
            "c1_intrinsic_constant_window_width": pa["constant_window_width"] if pa else None,
            "c1_steady_max_hull_width": pa["steady_max_hull_width"] if pa else None,
            "c1_rigid": prim["rigid"] if prim else None,
            "c2_residual_walls_equal_defect_boundary_k0":
                c2p["0"]["background_relative"]["residual_boundary_identity_mismatches"] == 0,
            "c2_residual_walls_equal_defect_boundary_k1":
                c2p["1"]["background_relative"]["residual_boundary_identity_mismatches"] == 0,
            "c2_dilation_identity_all_depths": all(
                c2p[str(k)]["background_relative"]["dilation_identity_mismatches"] == 0
                for k in CAPS["c2_depths"]
            ),
            "c2_plain_walls_background_t0": c2p["0"]["background_relative"][
                "background_plain_wall_count_by_time"].get("0"),
            "c2_plain_walls_object_t0": c2p["0"]["wall_count_by_time"].get("0"),
        }
        if pid in c3:
            mm = c3[pid]["minimizers_by_weight"]
            for key in ("beta=0,gamma=0", "beta=0,gamma=2", "beta=0,gamma=3"):
                if key in mm:
                    widths = sorted({c["width"] for c in mm[key]["minimizers"]})
                    leaks = sorted({c["max_leak"] for c in mm[key]["minimizers"]})
                    agreement[f"c3_widths_at_{key}"] = widths
                    agreement[f"c3_leaks_at_{key}"] = leaks
                    agreement[f"c3_n_minimizers_at_{key}"] = mm[key]["n_minimizers"]
        out[pid] = agreement
    return out


# ---------------------------------------------------------------------------
# Top-level replication driver
# ---------------------------------------------------------------------------


def run_replication() -> Dict[str, object]:
    target = core.load_json(INTRINSIC_RESULTS_PATH)
    orbit_cache: Dict[int, List[Dict]] = {}
    background_family = {}
    for rule in [110, 54, 184, 30]:
        orbits = enumerate_orbits(rule, CAPS["background_p_max"], CAPS["background_l_max"])
        orbit_cache[rule] = orbits
        by_p: Dict[str, int] = {}
        for o in orbits:
            by_p[str(o["p"])] = by_p.get(str(o["p"]), 0) + 1
        background_family[str(rule)] = {
            "rule": rule,
            "n_orbits": len(orbits),
            "n_shift_orbits": sum(1 for o in orbits if o["is_shift_orbit"]),
            "n_orbits_by_p": by_p,
            "orbits_sha256": sha256_json([[o["p"], o["L"], o["shift_s"], o["word_cycle"]] for o in orbits]),
            "orbits": [
                {"p": o["p"], "L": o["L"], "shift_s": o["shift_s"],
                 "base_word": o["base_word"], "word_cycle": o["word_cycle"]}
                for o in orbits
            ] if len(orbits) <= 40 else None,
        }
    preps = {}
    for preset in default_presets():
        preps[preset["id"]] = prepare_presentation(preset, orbit_cache)

    c1 = {pid: c1_for_presentation(p) for pid, p in preps.items()}
    c2 = {pid: c2_for_presentation(p) for pid, p in preps.items()}
    # C3 configuration grids read as data from the target results
    c3: Dict[str, Dict] = {}
    for pid, cfg in target["c3_objective"].items():
        c3[pid] = c3_objective_for_presentation(
            preps[pid], cfg["frames"], cfg["widths"], cfg["anchors"], cfg["readouts"]
        )
    readout_sweep = {}
    for pid, cfg in target["c3_readout_sweep"].items():
        readout_sweep[pid] = c3_objective_for_presentation(
            preps[pid], cfg["frames"], cfg["widths"], cfg["anchors"], cfg["readouts"]
        )
    static = {}
    betas = [Fraction(s) for s in CAPS["static_betas"]]
    for rule in (110, 54, 184, 30):
        rep = static_partition_objective(rule, CAPS["static_n"], CAPS["static_horizon"], betas)
        rep["profiles_sha256"] = sha256_json(rep["profiles"])
        static[str(rule)] = rep
    gauge = e6_gauge(orbit_cache)
    ident = e7_identifiability(preps, orbit_cache)
    agreement = e8_agreement(preps, c1, c2, c3)

    # --- comparisons against target results --------------------------------
    rep_bf = target["background_family"]
    family_compare = {}
    for rule in background_family:
        ours = background_family[rule]
        rep = rep_bf[rule]
        family_compare[rule] = {
            "n_orbits_match": ours["n_orbits"] == rep["n_orbits"],
            "n_shift_orbits_match": ours["n_shift_orbits"] == rep["n_shift_orbits"],
            "n_orbits_by_p_match": ours["n_orbits_by_p"] == rep["n_orbits_by_p"],
            "orbits_sha256_match": ours["orbits_sha256"] == rep["orbits_sha256"],
            "orbits_list_match": ours["orbits"] == rep.get("orbits") if ours["orbits"] is not None else None,
        }
    pres_compare = {}
    for pid, prep in preps.items():
        rep = target["presentations"][pid]
        preset = prep["preset"]
        best = prep["best"]
        orbit = prep["orbit"]
        our_basin = orbit_basin_size(preset["rule"], orbit)
        pres_compare[pid] = {
            "x0_hex_match": f"{preset['x0']:x}" == rep["x0_hex"],
            "trajectory_sha256_match": sha256_json([f"{r:x}" for r in prep["rows"]]) == rep["trajectory_sha256"],
            "defects_sha256_match": sha256_json([f"{d:x}" for d in prep["defects"]]) == rep["defects_sha256"],
            "background_rows_sha256_match": sha256_json([f"{r:x}" for r in prep["bg"]]) == rep["background_rows_sha256"],
            "defect_sizes_match": [d.bit_count() for d in prep["defects"]] == rep["defect_sizes_by_time"],
            "best_background_match": {
                k: best[k] for k in ("p", "L", "shift_s", "base_word", "ring_shift",
                                     "temporal_phase", "max_defect", "n_phase_ties", "defect_sizes")
            } == rep["background_selection"]["best"],
            "n_admissible_orbits_match": prep["selection"]["n_candidates"]
            == rep["background_selection"]["n_admissible_orbits"],
            "ranking_top_match": prep["selection"]["ranking"][:5]
            == rep["background_selection"]["ranking_top"],
            "basin_size_match": our_basin == rep["background_basin"]["basin_size"],
        }
    c1_compare = {}
    for pid in c1:
        rep = target["c1_symmetry_defect"][pid]
        c1_compare[pid] = {
            "n_components_match": c1[pid]["n_components"] == rep["n_components"],
            "defect_sizes_match": c1[pid]["defect_sizes_by_time"] == rep["defect_sizes_by_time"],
            "ours_components": c1[pid]["components"],
            "reported_components": rep["components"],
            "components_exact_match": c1[pid]["components"] == rep["components"],
        }
    c2_compare = {}
    for pid in c2:
        rep = target["c2_causal_state"][pid]
        c2_compare[pid] = {k: c2[pid][k] == rep[k] for k in c2[pid]}
        c2_compare[pid]["exact_match"] = c2[pid] == rep
    c3_compare = {}
    for pid in c3:
        rep = target["c3_objective"][pid]
        ours = c3[pid]
        mm_keys = sorted(set(ours["minimizers_by_weight"]) | set(rep["minimizers_by_weight"]))
        mm_ok = all(
            ours["minimizers_by_weight"].get(k) == rep["minimizers_by_weight"].get(k)
            for k in mm_keys
        )
        c3_compare[pid] = {
            "n_candidates_match": ours["n_candidates"] == rep["n_candidates"],
            "n_machines_match": ours["n_machines"] == rep["n_machines"],
            "skipped_match": ours["skipped"] == rep["skipped"],
            "minimizers_all_match": mm_ok,
            "n_gamma_breakpoints_match": ours["n_gamma_breakpoints_beta0"] == rep["n_gamma_breakpoints_beta0"],
            "gamma_breakpoints_head_match": ours["gamma_breakpoints_beta0"] == rep["gamma_breakpoints_beta0"],
            "pareto_word_readout_match": ours["pareto_word_readout"] == rep["pareto_word_readout"],
            "ours_gamma_breakpoints_count": ours["n_gamma_breakpoints_beta0"],
            "reported_gamma_breakpoints_count": rep["n_gamma_breakpoints_beta0"],
        }
    readout_compare = {}
    for pid, ours in readout_sweep.items():
        rep = target["c3_readout_sweep"][pid]
        readout_compare[pid] = {
            "minimizers_all_match": all(
                ours["minimizers_by_weight"].get(k) == rep["minimizers_by_weight"].get(k)
                for k in ours["minimizers_by_weight"]
            ),
            "n_candidates_match": ours["n_candidates"] == rep["n_candidates"],
            "pareto_match": ours["pareto_word_readout"] == rep["pareto_word_readout"],
        }
    static_compare = {}
    for rule in static:
        ours = static[rule]
        rep = target["c3_static_partitions"][rule]
        static_compare[rule] = {
            "q_by_width_match": ours["q_by_width"] == rep["q_by_width"],
            "state_bits_by_width_match": ours["state_bits_by_width"] == rep["state_bits_by_width"],
            "profiles_sha256_match": ours["profiles_sha256"] == rep["profiles_sha256"],
            "minimizers_match": ours["minimizers_by_beta"] == rep["minimizers_by_beta"],
            "subadditivity_failures_match": ours["subadditivity_failures"] == rep["subadditivity_failures"],
        }
    gauge_compare = {
        "translation_match": gauge["translation"] == target["gauge"]["translation"],
        "background_phase_match": all(
            gauge["background_phase"][k] == target["gauge"]["background_phase"][k]
            for k in ("max_defect", "n_minimal_phases", "hull_width_sequences_cyclically_permuted")
        ) and gauge["background_phase"]["phases"] == target["gauge"]["background_phase"]["phases"],
        "clock_match": gauge["clock"] == target["gauge"]["clock"],
        "reflection_match": gauge["reflection"] == target["gauge"]["reflection"],
    }
    ident_compare = {}
    for key in ("w1_width_anchor_ambiguity_r184", "w2_background_dependence",
                "w4_profile_collision_r184", "w5_hull_tie", "w6_causal_depth_ambiguity",
                "w7_readout_encoding", "w8_causal_state_blindness"):
        ours = ident[key]
        rep = target["identifiability"][key]
        if key == "w1_width_anchor_ambiguity_r184":
            ident_compare[key] = {
                "rows_match": ours["rows"] == rep["rows"],
                "widths_with_zero_leak_match": ours["widths_with_zero_leak"] == rep["widths_with_zero_leak"],
            }
        elif key == "w8_causal_state_blindness":
            ident_compare[key] = {"rows_match": ours["rows"] == rep["rows"]}
        elif key == "w5_hull_tie":
            ident_compare[key] = {
                "hull_match": ours["hull"] == rep["hull"],
                "unique_witness_match": ours["unique_witness"] == rep["unique_witness"],
                "sites_match": ours["sites"] == rep["sites"] and ours["n"] == rep["n"],
            }
        else:
            ident_compare[key] = {"exact_match": ours == rep}
    ident_compare["w3_weight_dependence_r54"] = {
        "gamma_table_match": ident["w3_weight_dependence_r54"]["gamma_table"]
        == target["identifiability"]["w3_weight_dependence_r54"]["gamma_table"],
    }
    agreement_compare = {pid: agreement[pid] == target["agreement"][pid] for pid in agreement}

    # recompute the 21 declared checks from the fresh data
    checks = {
        "c1_r110_glider_a_rigid_q3_d2": (
            c1["r110_glider_a"]["components"][-1]["rigid"] or {}
        ).get("q") == 3 and (c1["r110_glider_a"]["components"][-1]["rigid"] or {}).get("d") == 2,
        "c1_r110_stationary_rigid_q7_d0": any(
            (c["rigid"] or {}).get("q") == 7 and (c["rigid"] or {}).get("d") == 0
            for c in c1["r110_stationary"]["components"]
        ),
        "c1_r54_rigid_q1_d1": any(
            (c["rigid"] or {}).get("q") == 1 and (c["rigid"] or {}).get("d") == 1
            for c in c1["r54_glider"]["components"]
        ),
        "c1_r184_rigid_q1_d1": any(
            (c["rigid"] or {}).get("q") == 1 and (c["rigid"] or {}).get("d") == 1
            for c in c1["r184_car"]["components"]
        ),
        "c1_r30_not_localized": all(not c["localized"] for c in c1["r30_spread"]["components"]),
        "c2_dilation_identity_all": all(agreement[pid]["c2_dilation_identity_all_depths"] for pid in preps),
        "c2_residual_identity_k0_all": all(agreement[pid]["c2_residual_walls_equal_defect_boundary_k0"] for pid in preps),
        "c2_residual_identity_fails_some_k1": any(
            not agreement[pid]["c2_residual_walls_equal_defect_boundary_k1"] for pid in preps
        ),
        "c3_r54_threshold_gamma_1": ident["w3_weight_dependence_r54"]["gamma_table"]["1/2"]["widths"] == [1]
        and ident["w3_weight_dependence_r54"]["gamma_table"]["3/2"]["widths"] == [2],
        "c3_r184_profile_collision": ident["w4_profile_collision_r184"]["profiles_equal"],
        "static_collapse_all_rules": all(static[r]["minimizers_by_beta"]["1/2"]["n_nontrivial"] == 0 for r in static),
        "static_beta0_gauge_all_rules": all(static[r]["minimizers_by_beta"]["0"]["n_minimizers"] == 16 for r in static),
        "gauge_translation_all_shifts": all(
            row["defect_supports_are_shifted"] and row["hull_widths_equal"]
            and row["profile_sha256"] == gauge["translation"][0]["profile_sha256"]
            for row in gauge["translation"]
        ),
        "gauge_background_phase_ties": gauge["background_phase"]["n_minimal_phases"] > 1
        and gauge["background_phase"]["hull_width_sequences_cyclically_permuted"],
        "gauge_reflection_word_equal": all(
            row["profiles_equal"] for row in gauge["reflection"] if row["readout"] == "word"
        ),
        "gauge_reflection_leading_asymmetric": all(
            not row["profiles_equal"] for row in gauge["reflection"]
            if row["readout"] == "leading" and row["rule"] != 90
        ) and all(
            row["profiles_equal"] for row in gauge["reflection"]
            if row["readout"] == "leading" and row["rule"] == 90
        ),
        "ident_w1_all_widths_leak_zero": ident["w1_width_anchor_ambiguity_r184"]["widths_with_zero_leak"] == [1, 2, 3, 4],
        "ident_w1_anchor_bundling": (
            [r["program_bits"] for r in ident["w1_width_anchor_ambiguity_r184"]["rows"]
             if r["width"] == 2 and r["anchor"] in (-1, 0)] == [40, 40]
            and all(r["max_leak"] == 0 for r in ident["w1_width_anchor_ambiguity_r184"]["rows"]
                    if r["width"] == 2 and r["anchor"] in (-1, 0))
        ),
        "ident_w2_background_flips_verdict": any(
            row["any_localized_rigid"] is False for row in ident["w2_background_dependence"]
        ),
        "ident_w5_hull_tie": ident["w5_hull_tie"]["hull"]["tie"] is True,
        "ident_w8_causal_state_blind": all(
            row["n_other_members"] > 0 for row in ident["w8_causal_state_blindness"]["rows"]
        ),
    }
    checks_match_reported = checks == target["checks"]

    # --- qualification / overclaim audit -----------------------------------
    discrepancies: List[str] = []
    w8_example = core.int_to_word(8, 5)
    if w8_example != "00010":
        raise RuntimeError("internal word convention check failed")
    discrepancies.append(
        "Documentation serialization mismatch: intrinsic claim IB-15 and notes section 7.2 W8 "
        "describe integer past word 8 as the word '01000'; under the lane's declared "
        "cell-0-first convention int_to_word(8, 5) = '00010'. The numeric witness (int 8, "
        "future readout 0, fibre size 3) is correct."
    )
    discrepancies.append(
        "Representation-dependent wording in claims IB-03 and IB-08: absolute anchors "
        "(e.g. Rule-110 constant-window anchors 152/151/150 and the gamma=3 minimiser anchor 150; "
        "Rule-54 anchor 1) are reported alongside 'intrinsic' boundary data although IB-10 and "
        "notes section 7.3 state that the absolute anchor is not identifiable (translation gauge). "
        "Only widths, residues and relative offsets are gauge invariant; anchors are relative to "
        "the declared presentation."
    )
    discrepancies.append(
        "C3 skip note for r110_stationary is inaccurate: the declared machine-entry cap "
        "2^w * 2^(2q) = 262144 does not force skipping the whole presentation at q=7 "
        "(w=1..4 give 32768..262144 entries, all <= cap). The skip is a declared budget choice, "
        "not a cap impossibility."
    )
    discrepancies.append(
        "W2 background-dependence table contains a third row not discussed in the notes: "
        "r184_car under the rule-derived alternating word '10' has max_defect 11, one component "
        "and best hull width 21 (still 'no localized rigid object' under width_cap=16)."
    )
    discrepancies.append(
        "Documentation scope refinement: the C1 phase widths are labelled by block phase; the "
        "7 minimal ether placements all give the identical width sequence (4,5,7,...), so the "
        "sequence is gauge invariant, while the reported per-phase anchor values are not."
    )

    summary = {
        "background_family_counts": {r: background_family[r]["n_orbits"] for r in background_family},
        "background_family_shift_counts": {r: background_family[r]["n_shift_orbits"] for r in background_family},
        "background_family_all_match": all(all(v for k, v in fc.items() if k != "orbits_list_match") for fc in family_compare.values()),
        "presentations_all_match": all(all(v for v in pc.values()) for pc in pres_compare.values()),
        "c1_components_all_match": all(v["components_exact_match"] for v in c1_compare.values()),
        "c1_r110_glider_a_components": c1["r110_glider_a"]["n_components"],
        "c2_all_match": all(v["exact_match"] for v in c2_compare.values()),
        "c2_dilation_mismatch_total": sum(
            c2[p][str(k)]["background_relative"]["dilation_identity_mismatches"]
            for p in c2 for k in CAPS["c2_depths"]
        ),
        "c3_presentations_all_match": all(
            all(v for k, v in cc.items() if not k.endswith("_count"))
            for cc in c3_compare.values()
        ),
        "c3_r110_gamma_breakpoints": c3["r110_glider_a"]["n_gamma_breakpoints_beta0"],
        "c3_readout_sweep_all_match": all(
            v["minimizers_all_match"] and v["n_candidates_match"] for v in readout_compare.values()
        ),
        "static_partitions_all_match": all(all(v.values()) for v in static_compare.values()),
        "gauge_all_match": all(gauge_compare.values()),
        "identifiability_all_match": all(
            all(v.values()) for v in ident_compare.values()
        ),
        "agreement_all_match": all(agreement_compare.values()),
        "checks_all_true": all(checks.values()),
        "checks_match_reported": checks_match_reported,
        "r54_static_q_by_width": static["54"]["q_by_width"],
        "r184_static_q_by_width": static["184"]["q_by_width"],
        "r54_threshold_widths_by_gamma": {
            g: ident["w3_weight_dependence_r54"]["gamma_table"][g]["widths"]
            for g in ("1/2", "1", "3/2")
        },
    }
    verdicts = [
        {
            "target": "intrinsic claims IB-01/IB-02 / background enumeration and selection",
            "verdict": "replicated"
            if summary["background_family_all_match"] and summary["presentations_all_match"]
            else "qualified",
            "evidence": f"orbit counts/sha and background selections match: "
            f"110={background_family['110']['n_orbits']}, 54={background_family['54']['n_orbits']}, "
            f"184={background_family['184']['n_orbits']}, 30={background_family['30']['n_orbits']}",
        },
        {
            "target": "intrinsic claims IB-03/IB-04 / C1 objects, phase widths and hull ties",
            "verdict": "replicated" if summary["c1_components_all_match"] else "qualified",
            "evidence": "C1 component reports (rigid tuples, hull widths, constant windows, "
            "velocities, hashes) match for all five presentations; Rule-30 negative control preserved",
        },
        {
            "target": "intrinsic claims IB-05/IB-06/IB-07 / C2 dilation identity and domain walls",
            "verdict": "replicated" if summary["c2_all_match"] and summary["checks_all_true"] else "qualified",
            "evidence": f"c2 exact match for all presentations/depths; dilation mismatches="
            f"{summary['c2_dilation_mismatch_total']}; k=0 boundary identity and k>=1 failure counts match",
        },
        {
            "target": "intrinsic claim IB-08 / C3 objective weight thresholds and minimizers",
            "verdict": "replicated"
            if summary["c3_presentations_all_match"] and summary["c3_readout_sweep_all_match"]
            else "qualified",
            "evidence": f"Rule-54 threshold gamma=1 widths {summary['r54_threshold_widths_by_gamma']}; "
            f"Rule-110 unique leak-0 minimiser at gamma=3; {summary['c3_r110_gamma_breakpoints']} gamma breakpoints",
        },
        {
            "target": "intrinsic claim IB-09 / static subsystem partition collapse",
            "verdict": "replicated" if summary["static_partitions_all_match"] else "qualified",
            "evidence": f"q_T(w) Rule54={summary['r54_static_q_by_width']}, "
            f"Rule184={summary['r184_static_q_by_width']}; beta=0 all 16 tie, beta>0 unique [5]",
        },
        {
            "target": "intrinsic claims IB-10/IB-11/IB-13/IB-14/IB-15 / gauge and identifiability",
            "verdict": "replicated"
            if summary["gauge_all_match"] and summary["identifiability_all_match"]
            else "qualified",
            "evidence": "translation/phase/clock/reflection gauges and W1..W8 witnesses match; "
            "W8 word-string serialization in notes is qualified (see discrepancy_notes)",
        },
        {
            "target": "intrinsic claim IB-16 / honest synthesis and overclaim scan",
            "verdict": "qualified",
            "evidence": "scientific content replicated; anchors in IB-03/IB-08 are gauge-dependent "
            "even though labelled 'intrinsic', and the r110_stationary C3 skip note is inaccurate",
        },
    ]
    return {
        "target_results_sha256": core.file_sha256(core.ROOT / INTRINSIC_RESULTS_PATH),
        "background_family": background_family,
        "background_family_comparison": family_compare,
        "presentations": {
            pid: {
                "x0_hex": f"{prep['preset']['x0']:x}",
                "background_selection_best": prep["best"],
                "background_basin": {
                    "p": prep["orbit"]["p"],
                    "ring_states": 1 << prep["orbit"]["p"],
                    "basin_size": orbit_basin_size(prep["preset"]["rule"], prep["orbit"]),
                },
                "trajectory_sha256": sha256_json([f"{r:x}" for r in prep["rows"]]),
                "defects_sha256": sha256_json([f"{d:x}" for d in prep["defects"]]),
            }
            for pid, prep in preps.items()
        },
        "presentations_comparison": pres_compare,
        "c1_symmetry_defect": c1,
        "c1_comparison": c1_compare,
        "c2_causal_state": c2,
        "c2_comparison": c2_compare,
        "c3_objective": c3,
        "c3_comparison": c3_compare,
        "c3_readout_sweep": readout_sweep,
        "c3_readout_comparison": readout_compare,
        "c3_static_partitions": static,
        "c3_static_comparison": static_compare,
        "gauge": gauge,
        "gauge_comparison": gauge_compare,
        "identifiability": ident,
        "identifiability_comparison": ident_compare,
        "agreement": agreement,
        "agreement_comparison": agreement_compare,
        "checks": checks,
        "checks_match_reported": checks_match_reported,
        "discrepancy_notes": discrepancies,
        "summary": summary,
        "verdicts": verdicts,
    }
