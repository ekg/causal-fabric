"""Three candidate intrinsic object / boundary criteria (Round-11 lane A5).

Everything is exact integer / Boolean / Fraction arithmetic over declared finite
presentations and caps.

C1  symmetry-defect criterion: defect support ``D_t = {i : X_t[i] != B_t[i]}``
    relative to a rule-derived periodic background trajectory;
    spacetime defect components under causal adjacency; minimal circular hulls;
    exact rigid-translation recurrence ``S_{t+q} = shift_d(S_t)``; minimal
    constant-width bounding window.  No window shape is assumed.
C2  causal-state / domain-partition criterion: depth-``k`` local causal state
    ``class_k(i,t) =`` the equivalence class of the declared sufficient past
    word under its depth-``k`` future readout; domain partition and domain walls
    at every time; background-relative causal-state defect and residual walls.
C3  declared objective minimization: combined state/interface/leak objective
    over candidate moving frames (object boundary) and over static contiguous
    partitions (subsystem boundary), with exact rational weight thresholds.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Set, Tuple

from . import core as C

# ---------------------------------------------------------------------------
# C1 - symmetry-defect criterion
# ---------------------------------------------------------------------------


def _support_offsets(
    sites_by_time: Dict[str, List[int]], q: int, d: int, n: int
) -> Dict[int, List[int]]:
    """Supports of a rigidly translating object aligned into one phase frame.

    For each phase ``r in 0..q-1``, the support at time ``r`` is translated by
    ``-d`` per block so that all block-time supports of that phase coincide.
    """
    out: Dict[int, List[int]] = {}
    for t_str, sites in sites_by_time.items():
        t = int(t_str)
        r = t % q
        k = t // q
        out.setdefault(r, [])
        out[r].extend((s - d * k) % n for s in sites)
    return {r: sorted(set(v)) for r, v in out.items()}


def symmetry_defect_report(
    defect_masks: Sequence[int],
    n: int,
    horizon: int,
    width_cap: int,
    q_cap: int,
    d_cap: int,
    min_checks: int = 2,
) -> Dict:
    """C1: intrinsic object boundaries from a defect trajectory alone.

    Declared caps: ``width_cap`` (localization cap on the minimal circular hull
    width), ``q_cap`` (temporal recurrence cap), ``d_cap`` (displacement cap;
    the causal bound ``|d| <= q`` is imposed separately) and ``min_checks``
    (minimum number of verified recurrence steps).  A component is *localized*
    iff every per-time hull width is at most ``width_cap``; it is *eventually
    rigid* iff there are ``q <= q_cap``, ``|d| <= min(d_cap, q)`` and an onset
    ``t0`` with ``S_{t+q} = shift_d(S_t)`` for all ``t in [t0, t_hi - q]`` and
    at least ``min_checks`` verified steps.  The search takes the smallest such
    ``q``, then the smallest ``|d|``, then the smallest onset.
    """
    comps = C.spacetime_components(defect_masks, n, horizon)
    hulls = [
        C.circular_hull(C.bit_positions(defect_masks[t], n), n)
        for t in range(horizon + 1)
    ]
    reports: List[Dict] = []
    for comp in comps:
        times = comp["times"]
        sites_by_time = comp["sites_by_time"]
        per_time_hull = []
        for t in times:
            h = C.circular_hull(sites_by_time[str(t)], n)
            per_time_hull.append(
                {
                    "t": t,
                    "width": h["hull_width"],
                    "arcs": h["arcs"],
                    "tie": h["tie"],
                }
            )
        max_width = max((h["width"] for h in per_time_hull), default=0)
        tie_times = [h["t"] for h in per_time_hull if h["tie"]]
        # rigid-translation recurrence on the exact support, with a declared onset
        support_sets = {
            t: set(sites_by_time[str(t)]) for t in times
        }
        rigid: Optional[Dict] = None
        t_lo, t_hi = min(times), max(times)
        for q in range(1, q_cap + 1):
            found = None
            for d in sorted(
                range(-min(d_cap, q), min(d_cap, q) + 1),
                key=lambda x: (abs(x), x),
            ):
                # scan backwards from the last checkable time to find the
                # smallest onset with the recurrence holding on the tail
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
        report: Dict = {
            "n_times": len(times),
            "t_range": [t_lo, t_hi],
            "total_cells": comp["total_cells"],
            "max_hull_width": max_width,
            "hull_widths": [
                {"t": h["t"], "width": h["width"]} for h in per_time_hull
            ],
            "hull_tie_times": tie_times,
            "localized": max_width <= width_cap,
            "rigid": rigid,
            "velocity_lab": (
                None if rigid is None else f"{rigid['d']}/{rigid['q']}"
            ),
            "sites_by_time": sites_by_time,
        }
        if rigid is not None and rigid["q"] > 0:
            steady = {
                str(t): v
                for t, v in sites_by_time.items()
                if int(t) >= rigid["onset"]
            }
            steady_hulls = [
                h["width"] for h in per_time_hull if h["t"] >= rigid["onset"]
            ]
            aligned = _support_offsets(steady, rigid["q"], rigid["d"], n)
            widths = {
                str(r): (max(v) - min(v) + 1) if v else 0
                for r, v in sorted(aligned.items())
            }
            anchors = {
                str(r): (min(v) if v else None) for r, v in sorted(aligned.items())
            }
            report["phase_aligned"] = {
                "aligned_supports": {
                    str(r): v for r, v in sorted(aligned.items())
                },
                "phase_widths": widths,
                "phase_anchors": anchors,
                "constant_window_width": max(widths.values()) if widths else 0,
                "steady_max_hull_width": max(steady_hulls) if steady_hulls else 0,
                "steady_localized": (
                    max(steady_hulls) <= width_cap if steady_hulls else False
                ),
            }
        reports.append(report)
    return {
        "n_components": len(comps),
        "defect_sizes_by_time": [m.bit_count() for m in defect_masks],
        "global_hulls": hulls,
        "components": reports,
    }


# ---------------------------------------------------------------------------
# C2 - causal-state / domain-partition criterion
# ---------------------------------------------------------------------------


def block_word(x: int, start: int, width: int, n: int) -> int:
    """``width``-bit word of the ring row ``x`` starting at cell ``start``."""
    out = 0
    for j in range(width):
        if (x >> ((start + j) % n)) & 1:
            out |= 1 << j
    return out


def causal_state_report(
    rule: int,
    rows: Sequence[int],
    n: int,
    horizon: int,
    k: int,
    bg_rows: Optional[Sequence[int]] = None,
) -> Dict:
    """C2: depth-``k`` local causal states, domain partitions and domain walls.

    Declared construction.  For depth ``k >= 0`` and site ``(i, t)`` with
    ``t + k <= horizon``:

    * the *declared sufficient past* is the ``(4k+1)``-bit row word
      ``X_t[i-2k .. i+2k]`` (the exact time-``t`` light-cone input needed to
      predict the ``(2k+1)``-bit future row segment centred on ``i``);
    * the *declared future readout* is the ``(2k+1)``-bit word
      ``X_{t+k}[i-k .. i+k]``, the exact ``k``-step image
      ``shrink(X_t[i-2k..i+2k], k)``;
    * the **local causal state** is the equivalence class of the past word
      under its future readout (class label = the future readout word; two
      pasts are identified iff they predict the same future readout);
    * the **domain partition** at time ``t`` is the partition of sites by
      causal state; a **domain wall** at cut ``c`` is a pair of adjacent sites
      with different causal states.

    With a declared background trajectory, the *causal-state defect* is
    ``{i : class(i,t) != class_bg(i,t)}`` and the *residual wall* set is the
    symmetric difference of the object and background wall sets.
    """
    past_width = 4 * k + 1
    future_width = 2 * k + 1
    valid_times = list(range(0, horizon - k + 1))
    states: Dict[int, List[int]] = {}
    for t in valid_times:
        labels = [
            block_word(rows[t + k], i - k, future_width, n) for i in range(n)
        ]
        states[t] = labels
    walls: Dict[int, List[int]] = {}
    domain_counts: Dict[int, int] = {}
    for t in valid_times:
        lab = states[t]
        w = [c for c in range(n) if lab[c] != lab[(c + 1) % n]]
        walls[t] = w
        # number of maximal cyclic runs of equal label
        runs = 0
        for c in range(n):
            if lab[c] != lab[(c - 1) % n]:
                runs += 1
        domain_counts[t] = runs if any(x != lab[0] for x in lab) else 1
    out: Dict = {
        "k": k,
        "past_width": past_width,
        "future_width": future_width,
        "valid_times": [valid_times[0], valid_times[-1]] if valid_times else None,
        "labels_by_time": {str(t): states[t] for t in valid_times},
        "wall_count_by_time": {str(t): len(walls[t]) for t in valid_times},
        "walls_by_time": {str(t): walls[t] for t in valid_times},
        "domain_count_by_time": {str(t): domain_counts[t] for t in valid_times},
        "total_walls": sum(len(w) for w in walls.values()),
    }
    # causal-state quotient structure over the whole past-word space when small
    if past_width <= 9:
        fibers: Dict[int, List[int]] = {}
        for pword in range(1 << past_width):
            fut = C.shrink_block(pword, past_width, rule, k) if k > 0 else pword
            fibers.setdefault(fut, []).append(pword)
        out["quotient"] = {
            "past_word_count": 1 << past_width,
            "n_classes": len(fibers),
            "fiber_sizes": {
                str(fut): len(v) for fut, v in sorted(fibers.items())
            },
            "max_fiber": max(len(v) for v in fibers.values()),
            "merge_witness": _merge_witness(fibers),
        }
    if bg_rows is not None:
        bg_states: Dict[int, List[int]] = {}
        for t in valid_times:
            bg_states[t] = [
                block_word(bg_rows[t + k], i - k, future_width, n)
                for i in range(n)
            ]
        cs_defect: Dict[int, List[int]] = {}
        residual: Dict[int, List[int]] = {}
        dilation_mismatch = 0
        direct_mismatch = 0
        for t in valid_times:
            d = [
                i
                for i in range(n)
                if states[t][i] != bg_states[t][i]
            ]
            cs_defect[t] = d
            bg_walls = {
                c
                for c in range(n)
                if bg_states[t][c] != bg_states[t][(c + 1) % n]
            }
            residual[t] = sorted(
                set(walls[t]) ^ bg_walls
            )
            # exact identity: causal-state defect == (k-dilation of D_{t+k})
            defect_at = [
                i
                for i in range(n)
                if ((rows[t + k] ^ bg_rows[t + k]) >> i) & 1
            ]
            dil = set()
            for j in defect_at:
                for off in range(-k, k + 1):
                    dil.add((j + off) % n)
            if set(d) != dil:
                dilation_mismatch += 1
            # residual walls == boundary cuts of the causal-state defect
            bnd = {
                c for c in range(n) if (c in set(d)) != ((c + 1) % n in set(d))
            }
            if bnd != set(residual[t]):
                direct_mismatch += 1
        out["background_relative"] = {
            "cs_defect_count_by_time": {
                str(t): len(cs_defect[t]) for t in valid_times
            },
            "cs_defect_by_time": {str(t): cs_defect[t] for t in valid_times},
            "residual_wall_count_by_time": {
                str(t): len(residual[t]) for t in valid_times
            },
            "residual_walls_by_time": {str(t): residual[t] for t in valid_times},
            "dilation_identity_mismatches": dilation_mismatch,
            "residual_boundary_identity_mismatches": direct_mismatch,
            "background_plain_wall_count_by_time": {
                str(t): sum(
                    1
                    for c in range(n)
                    if bg_states[t][c] != bg_states[t][(c + 1) % n]
                )
                for t in valid_times
            },
        }
    return out


def _merge_witness(fibers: Dict[int, List[int]]) -> Optional[Dict]:
    """Smallest pair of distinct past words identified by the causal state."""
    best = None
    for fut, members in sorted(fibers.items()):
        if len(members) < 2:
            continue
        members = sorted(members)
        cand = {
            "future_readout": fut,
            "past_words": [members[0], members[1]],
            "fiber_size": len(members),
        }
        if best is None or cand["fiber_size"] < best["fiber_size"]:
            best = cand
    return best


# ---------------------------------------------------------------------------
# C3 - declared objective minimization
# ---------------------------------------------------------------------------


def frame_leak(
    defect_masks: Sequence[int],
    n: int,
    horizon: int,
    q: int,
    d: int,
    anchor: int,
    width: int,
) -> int:
    """Declared leak of a moving window ``(q, d, anchor, width)``.

    For each block phase ``r in 0..q-1``, the defect cells at all lab times
    ``t = r + k*q`` are translated by ``-d*k`` into the window frame (in which
    the window at every block time is ``[anchor, anchor + width - 1]``); the
    leak of that phase is the number of distinct frame-aligned defect cells
    outside the window; ``frame_leak`` is the maximum over phases.
    """
    worst = 0
    for r in range(q):
        aligned: Set[int] = set()
        k = 0
        while r + k * q <= horizon:
            t = r + k * q
            for i in C.bit_positions(defect_masks[t], n):
                aligned.add((i - d * k) % n)
            k += 1
        inside = sum(1 for x in aligned if (x - anchor) % n < width)
        worst = max(worst, len(aligned) - inside)
    return worst


def objective_value(candidate: Dict, gamma: Fraction, beta: Fraction = Fraction(0)) -> Fraction:
    """Declared objective ``J = state_bits + beta*input_bits + gamma*max_leak``."""
    prof = candidate["profile"]
    return (
        Fraction(prof["state_bits"])
        + beta * Fraction(prof["input_bits_per_step"])
        + gamma * Fraction(candidate["max_leak"])
    )


def objective_minimizers(
    candidates: Sequence[Dict], gamma: Fraction, beta: Fraction = Fraction(0)
) -> Dict:
    """Exact minimizer set and per-candidate objective values at ``(beta, gamma)``."""
    vals = [objective_value(c, gamma, beta) for c in candidates]
    best = min(vals)
    winners = [i for i, v in enumerate(vals) if v == best]
    return {
        "beta": str(beta),
        "gamma": str(gamma),
        "best_value": str(best),
        "n_minimizers": len(winners),
        "minimizer_indices": winners,
        "minimizers": [candidates[i] for i in winners],
    }


def pareto_minimal(candidates: Sequence[Dict], keys: Sequence[str]) -> List[int]:
    """Indices of componentwise Pareto-minimal candidates on the listed keys."""
    out: List[int] = []
    for i, ci in enumerate(candidates):
        dominated = False
        for j, cj in enumerate(candidates):
            if i == j:
                continue
            if all(cj[k] <= ci[k] for k in keys) and any(
                cj[k] < ci[k] for k in keys
            ):
                dominated = True
                break
        if not dominated:
            out.append(i)
    return out


def objective_weight_regions(
    candidates: Sequence[Dict], beta: Fraction = Fraction(0)
) -> Dict:
    """Exact rational breakpoints where the leak weight ``gamma >= 0`` changes minimizers.

    Every candidate objective is affine in ``gamma``; the minimizer set changes
    only at pairwise intersection points ``(s_j - s_i) / (l_i - l_j)`` of the
    lines ``s_i + gamma * l_i`` with ``s_i = state_bits + beta * input_bits``
    and ``l_i = max_leak``.  All nonnegative breakpoints are returned sorted.
    """
    lines = [
        (
            Fraction(c["profile"]["state_bits"])
            + beta * Fraction(c["profile"]["input_bits_per_step"]),
            Fraction(c["max_leak"]),
        )
        for c in candidates
    ]
    breaks = set()
    for i in range(len(lines)):
        for j in range(i + 1, len(lines)):
            (si, li), (sj, lj) = lines[i], lines[j]
            if li == lj:
                continue
            g = (sj - si) / (li - lj)
            if g >= 0:
                breaks.add(g)
    return {
        "beta": str(beta),
        "breakpoints_gamma": [str(b) for b in sorted(breaks)],
    }


def static_partition_objective(
    rule: int, n: int, horizon: int, betas: Sequence[Fraction]
) -> Dict:
    """C3 (subsystem boundary): Round-9 combined boundary transducer cost scan.

    Open chain of ``n`` cells, zero padding, all ``2**n`` initial rows,
    contiguous partitions ``P`` of ``n`` into ``k`` blocks.  A block of width
    ``w`` has state ``x in {0,1}^w``, input ``u = (u_L, u_R)`` (2 bits),
    readout = block edge pair (1 port for ``w = 1``, 2 otherwise) and exact
    ``horizon``-step behavioral class count ``q_T(w)`` (iterated partition
    refinement).  Declared combined cost
    ``J(P; beta) = sum_blocks ceil(log2 q_T(w_i)) + beta * 2 * (k - 1)``.
    """
    q_by_width: Dict[int, int] = {}
    bits_by_width: Dict[int, int] = {}
    for w in range(1, n + 1):
        q = block_horizon_classes(rule, w, horizon)
        q_by_width[w] = q
        bits_by_width[w] = C.ceil_log2(q)
    partitions = _contiguous_partitions(n)
    profiles: List[Dict] = []
    for part in partitions:
        k = len(part)
        state_bits = sum(bits_by_width[w] for w in part)
        entries = sum(4 * q_by_width[w] for w in part)
        cuts = k - 1
        profiles.append(
            {
                "blocks": list(part),
                "n_cuts": cuts,
                "state_bits": state_bits,
                "transition_entries": entries,
                "interface_bits_per_step": 2 * cuts,
                "q_by_block": [q_by_width[w] for w in part],
            }
        )
    summary: Dict = {
        "rule": rule,
        "n": n,
        "horizon": horizon,
        "q_by_width": {str(w): q for w, q in q_by_width.items()},
        "state_bits_by_width": {str(w): b for w, b in bits_by_width.items()},
        "n_partitions": len(profiles),
        "subadditivity_failures": sum(
            1
            for p in profiles
            if p["state_bits"] < bits_by_width[n]
        ),
        "profiles": profiles,
        "minimizers_by_beta": {},
    }
    for beta in betas:
        vals = [
            Fraction(p["state_bits"])
            + beta * Fraction(p["interface_bits_per_step"])
            for p in profiles
        ]
        best = min(vals)
        winners = [i for i, v in enumerate(vals) if v == best]
        summary["minimizers_by_beta"][str(beta)] = {
            "best_value": str(best),
            "n_minimizers": len(winners),
            "minimizers": [profiles[i]["blocks"] for i in winners],
            "n_nontrivial": sum(1 for i in winners if profiles[i]["n_cuts"] >= 1),
        }
    return summary


def block_horizon_classes(rule: int, width: int, horizon: int) -> int:
    """Exact ``horizon``-step behavioral class count of a ``width``-cell block.

    State = block word (all ``2**width`` states), input ``u`` in ``0..3`` with
    bit 0 = left exterior neighbour, bit 1 = right exterior neighbour (zero
    padding is a constant, not a port).  Readout = block edge pair
    (``x_0`` for ``width = 1``, else ``(x_0, x_{w-1})``).
    """
    n_states = 1 << width
    outputs = []
    for s in range(n_states):
        if width == 1:
            outputs.append(s & 1)
        else:
            outputs.append((s & 1) | (((s >> (width - 1)) & 1) << 1))
    delta: List[List[int]] = []
    for s in range(n_states):
        row = []
        for u in range(4):
            u_left = u & 1
            u_right = (u >> 1) & 1
            # explicit update of the width cells
            new = 0
            for j in range(width):
                left = u_left if j == 0 else (s >> (j - 1)) & 1
                centre = (s >> j) & 1
                right = u_right if j == width - 1 else (s >> (j + 1)) & 1
                if (rule >> (4 * left + 2 * centre + right)) & 1:
                    new |= 1 << j
            row.append(new)
        delta.append(row)
    # iterated refinement up to the declared horizon
    label: Dict[int, int] = {}
    part = [label.setdefault(o, len(label)) for o in outputs]
    for _ in range(horizon):
        sigs = [(outputs[s], tuple(part[t] for t in delta[s])) for s in range(n_states)]
        new_label: Dict[Tuple, int] = {}
        part = [new_label.setdefault(sig, len(new_label)) for sig in sigs]
    return len(set(part))


def _contiguous_partitions(n: int) -> List[Tuple[int, ...]]:
    """All ordered contiguous compositions of ``n`` (``2**(n-1)`` entries)."""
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
