"""Exact binary radius-one CA dynamics for Rule 110 and bounded gadget checks.

Conventions (shared with ``context.md`` and earlier rounds)::

    f_r(l, c, h) = (r >> (4*l + 2*c + h)) & 1

for ``l, c, h in {0, 1}`` and ``r in {0, ..., 255}``.  Rings update
synchronously with periodic boundaries:

    x^{t+1}[i] = f_r(x^t[(i-1) mod N], x^t[i], x^t[(i+1) mod N]).

This module provides:
* tuple and bit-integer simulators (bit-integer only for Rule 110);
* exact periodic-background cycle census for ring widths ``p <= p_max``;
* the Rule 110 ether and a bounded lab-frame glider census;
* window/ring prediction helpers and exact backward-cone counts.

All arithmetic is exact Python integer/boolean arithmetic.  There is no
floating point, sampling, or wall-clock-dependent result.
"""

from __future__ import annotations

from collections import Counter
from math import gcd
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

Row = Tuple[int, ...]

RULE110 = 110
ETHER_BLOCK: Row = (0, 0, 0, 1, 0, 0, 1, 1, 0, 1, 1, 1, 1, 1)
ETHER_STRING = "00010011011111"
ETHER_SPATIAL_PERIOD = 14
ETHER_TEMPORAL_PERIOD = 7
ETHER_STEP_SHIFT = 10  # F(ether) = shift_right(ether, 10)


# ---------------------------------------------------------------------------
# Basic radius-one dynamics
# ---------------------------------------------------------------------------


def rule_output(rule: int, left: int, center: int, right: int) -> int:
    """Elementary CA rule convention ``f_r(l,c,h) = (r >> (4l+2c+h)) & 1``."""
    if not 0 <= rule <= 255:
        raise ValueError(f"elementary rule must be in 0..255, got {rule}")
    if left not in (0, 1) or center not in (0, 1) or right not in (0, 1):
        raise ValueError("binary CA symbols must be 0 or 1")
    return (rule >> (4 * int(left) + 2 * int(center) + int(right))) & 1


def evolve_row(row: Sequence[int], rule: int, steps: int) -> Row:
    """Exact synchronous ring evolution of a binary row."""
    if steps < 0:
        raise ValueError("steps must be non-negative")
    n = len(row)
    if n == 0:
        raise ValueError("ring must be non-empty")
    current = tuple(int(bit) for bit in row)
    for bit in current:
        if bit not in (0, 1):
            raise ValueError("State bits must be 0 or 1")
    for _ in range(steps):
        current = tuple(
            rule_output(
                rule,
                current[(i - 1) % n],
                current[i],
                current[(i + 1) % n],
            )
            for i in range(n)
        )
    return current


def rule110_bitstep(x: int, n: int) -> int:
    """One Rule 110 ring step on an ``n``-bit integer (bit ``i`` = cell ``i``).

    Rule 110 simplifies to ``(~l & (c | h)) | (l & (c ^ h))``.
    """
    if n <= 0:
        raise ValueError("ring must be non-empty")
    if x < 0 or x >> n:
        raise ValueError("integer row has bits outside the ring")
    mask = (1 << n) - 1
    left = ((x << 1) & mask) | (x >> (n - 1))
    right = (x >> 1) | ((x & 1) << (n - 1))
    center = x
    return (((~left) & (center | right)) | (left & (center ^ right))) & mask


def row_to_int(row: Sequence[int]) -> int:
    x = 0
    for i, bit in enumerate(row):
        if bit not in (0, 1):
            raise ValueError("state bits must be 0 or 1")
        x |= int(bit) << i
    return x


def int_to_row(x: int, n: int) -> Row:
    return tuple((x >> i) & 1 for i in range(n))


def shift_row(row: Sequence[int], shift: int) -> Row:
    """Spatial shift: output cell ``i`` receives input cell ``i - shift``."""
    n = len(row)
    if n == 0:
        raise ValueError("row must be non-empty")
    return tuple(row[(i - shift) % n] for i in range(n))


def shift_int(x: int, shift: int, n: int) -> int:
    """Bit-integer form of :func:`shift_row` on an ``n``-bit ring."""
    shift %= n
    if shift == 0:
        return x
    mask = (1 << n) - 1
    return ((x << shift) | (x >> (n - shift))) & mask


def minimal_period(row: Sequence[int]) -> int:
    """Smallest spatial period dividing ``len(row)``."""
    n = len(row)
    if n == 0:
        raise ValueError("row must be non-empty")
    for period in range(1, n + 1):
        if n % period == 0 and all(row[i] == row[i % period] for i in range(n)):
            return period
    return n


def pattern_string(row: Sequence[int]) -> str:
    return "".join("1" if bit else "0" for bit in row)


# ---------------------------------------------------------------------------
# Periodic backgrounds
# ---------------------------------------------------------------------------


def periodic_ring_cycle_census(p_max: int = 14) -> Dict:
    """Exact cycle census of Rule 110 on rings of width ``p = 1..p_max``.

    For each minimal-spatial-period cycle of the functional graph on
    ``2^p`` states, records the temporal cycle length ``L``, the smallest
    ``q >= 1`` for which ``F^q(a)`` is a spatial shift of ``a``, the shift
    ``s``, and the resulting spatial-orbit size ``p / gcd(p, s)``.  The
    identity ``L == q * p/gcd(p, s)`` is checked for every cycle.
    """
    if p_max < 1:
        raise ValueError("p_max must be at least 1")
    rows: List[Dict] = []
    check_count = 0
    failure_count = 0

    for p in range(1, p_max + 1):
        nstates = 1 << p
        nxt = [rule110_bitstep(x, p) for x in range(nstates)]
        state = [0] * nstates  # 0 unvisited, 1 on current path, 2 finished
        all_cycles: List[List[int]] = []
        for start in range(nstates):
            if state[start] != 0:
                continue
            path: List[int] = []
            index: Dict[int, int] = {}
            cur = start
            while state[cur] == 0:
                state[cur] = 1
                index[cur] = len(path)
                path.append(cur)
                cur = nxt[cur]
            if state[cur] == 1 and cur in index:
                all_cycles.append(path[index[cur] :])
            for v in path:
                state[v] = 2

        minimal_cycles: List[Dict] = []
        shift_orbit_map: Dict[str, List[str]] = {}
        for cycle in all_cycles:
            rep_int = cycle[0]
            rep_row = int_to_row(rep_int, p)
            mp = minimal_period(rep_row)
            check_count += 1
            if mp != p:
                continue
            length = len(cycle)
            # Map each spatial shift of the representative to its shift amount.
            shift_map: Dict[int, int] = {}
            for s in range(p):
                shifted = shift_int(rep_int, s, p)
                # minimal period p means the p shifts are distinct; keep exact check
                if shifted in shift_map:
                    failure_count += 1
                shift_map[shifted] = s
            check_count += p
            cur = rep_int
            min_q: Optional[int] = None
            min_s = 0
            for q in range(1, length + 1):
                cur = rule110_bitstep(cur, p)
                if cur in shift_map:
                    min_q = q
                    min_s = shift_map[cur]
                    break
            if min_q is None:
                failure_count += 1
                min_q = length
                min_s = 0
            orbit_size = p // gcd(p, min_s)
            identity_ok = length == min_q * orbit_size
            if not identity_ok:
                failure_count += 1
            check_count += 2
            rep_str = pattern_string(rep_row)
            canonical = min(
                pattern_string(shift_row(rep_row, s)) for s in range(p)
            )
            minimal_cycles.append(
                {
                    "cycle_length": length,
                    "min_shift_q": min_q,
                    "shift_s": min_s,
                    "spatial_orbit_size": orbit_size,
                    "identity_ok": identity_ok,
                    "representative": rep_str,
                    "shift_orbit_canonical": canonical,
                    "is_ether": rep_str == ETHER_STRING,
                }
            )
            shift_orbit_map.setdefault(canonical, []).append(rep_str)

        orbit_reps = [
            {
                "canonical": canon,
                "cycle_count_in_shift_orbit": len(reps),
                "representatives": reps[:4],
            }
            for canon, reps in sorted(shift_orbit_map.items())
        ]
        # A shift orbit can split into several temporal cycles; all such
        # cycles are grouped under the same canonical string above.
        for item in orbit_reps:
            if item["cycle_count_in_shift_orbit"] < 1:
                failure_count += 1
            check_count += 1
        rows.append(
            {
                "p": p,
                "states": nstates,
                "cycle_count_total": len(all_cycles),
                "minimal_period_cycle_count": len(minimal_cycles),
                "shift_orbit_rep_count": len(orbit_reps),
                "minimal_period_cycles": minimal_cycles,
                "shift_orbit_reps": orbit_reps,
            }
        )

    return {
        "p_max": p_max,
        "rows": rows,
        "checks": check_count,
        "failures": failure_count,
    }


def ether_checks() -> Dict:
    """Exact checks of the 14-cell Rule 110 ether and its phase dynamics."""
    e = ETHER_BLOCK
    n = ETHER_SPATIAL_PERIOD
    row_int = row_to_int(e)
    f_e = int_to_row(rule110_bitstep(row_int, n), n)
    shift_10 = shift_row(e, ETHER_STEP_SHIFT)
    f7 = e
    for _ in range(7):
        f7 = evolve_row(f7, RULE110, 1)

    phase_rows = []
    cur = e
    for t in range(8):
        phase_rows.append(pattern_string(cur))
        cur = evolve_row(cur, RULE110, 1)

    # F^t(e)[i] = e[(i - 10 t) mod 14]
    formula_checks = 0
    formula_failures = 0
    phase_orbit_checks = 0
    for t in range(14):
        cur = e
        for _ in range(t):
            cur = evolve_row(cur, RULE110, 1)
        for i in range(n):
            formula_checks += 1
            if cur[i] != e[(i - 10 * t) % n]:
                formula_failures += 1
        # phase-row commutes with shift: shift_s(F^t(e)) = F^t(shift_s(e))
        for s in range(n):
            phase_orbit_checks += 1
            if shift_row(cur, s) != evolve_row(shift_row(e, s), RULE110, t):
                formula_failures += 1

    # The 14 shifts split into two temporal cycles of length 7 (parity of
    # shift is conserved because the per-step shift 10 is even).
    shift_cycles: List[List[int]] = []
    seen_shift = set()
    for s in range(n):
        if s in seen_shift:
            continue
        orbit = []
        cur_s = s
        for _ in range(n):
            if cur_s in orbit:
                break
            orbit.append(cur_s)
            seen_shift.add(cur_s)
            cur_s = (cur_s + ETHER_STEP_SHIFT) % n
        shift_cycles.append(orbit)

    return {
        "word": ETHER_STRING,
        "minimal_spatial_period": minimal_period(e),
        "F_equals_shift_10": f_e == shift_10,
        "F7_equals_ether": f7 == e,
        "phase_rows_t0_to_t7": phase_rows,
        "phase_formula_checks": formula_checks,
        "phase_formula_failures": formula_failures,
        "shift_commutation_checks": phase_orbit_checks,
        "shift_phase_orbit_lengths": [len(c) for c in shift_cycles],
        "shift_phase_orbits": shift_cycles,
        "all_five_checks_ok": (
            minimal_period(e) == 14
            and f_e == shift_10
            and f7 == e
            and formula_failures == 0
            and len(shift_cycles) == 2
            and all(len(c) == 7 for c in shift_cycles)
        ),
    }


def ether_row(n: int, phase: int = 0) -> Row:
    """Length-``n`` slice of the infinite 14-periodic ether.

    Cell ``i`` receives ``ETHER_BLOCK[(i + phase) mod 14]``.
    """
    return tuple(ETHER_BLOCK[(i + phase) % ETHER_SPATIAL_PERIOD] for i in range(n))


def ether_int(n: int, phase: int = 0, spacing: int = 14) -> int:
    """Bit integer for a length-``n`` periodic sequence with block spacing."""
    block = ETHER_BLOCK
    if spacing != 14:
        raise ValueError("only the 14-cell ether is supported")
    return row_to_int(tuple(block[(i + phase) % 14] for i in range(n)))


# ---------------------------------------------------------------------------
# Bounded glider census on the ether
# ---------------------------------------------------------------------------


def _first_last_bits(x: int) -> Tuple[int, int]:
    first = (x & -x).bit_length() - 1
    last = x.bit_length() - 1
    return first, last


def _normalized_shape(x: int) -> Tuple[int, ...]:
    positions = []
    y = x
    while y:
        lsb = y & -y
        positions.append(lsb.bit_length() - 1)
        y ^= lsb
    if not positions:
        return ()
    first = positions[0]
    return tuple(p - first for p in positions)


def glider_census(
    seed_len_max: int = 8,
    horizon: int = 60,
    ring_periods: int = 16,
    seed_center: int = 112,
    span_max: int = 50,
    q_max: int = 20,
    t0_candidates: Sequence[int] = (0, 5, 10, 20),
    min_rigid_checks: int = 30,
) -> Dict:
    """Bounded exact census of rigid localized defects on the ether background.

    The ambient ring has ``N = 14 * ring_periods`` cells and is initialized to
    the periodic ether.  A seed block of length ``L <= seed_len_max`` is
    written at each of the 14 phases ``seed_center + offset``; ``seed_center``
    is a multiple of 14.  Relative to the unperturbed ether trajectory, the
    defect set ``D_t = x_t XOR ether_t`` is tracked for ``t = 0..horizon``.

    A seed is accepted as a bounded rigid glider seed if there exist
    ``t0 in t0_candidates``, ``1 <= q <= q_max`` and integer ``d`` with
    ``|d| <= q`` such that for every ``t0 <= t <= horizon - q``:

    * ``D_t`` is non-empty, lies strictly inside the ring and has linear span
      at most ``span_max``;
    * ``D_{t+q} = shift(D_t, d)`` exactly (bit-level equality).

    The canonical species key is ``(q, d, min cyclic rotation of the tuple of
    normalized defect shapes over one period)``.  No claim of asymptotic
    glider classification is made: the caps are finite and reported.
    """
    n = 14 * ring_periods
    if seed_center % 14 != 0:
        raise ValueError("seed_center must be a multiple of 14")
    if not (0 < seed_center < n):
        raise ValueError("seed_center must lie inside the ring")

    base = ether_int(n, phase=0)
    bases = [base]
    for _ in range(horizon):
        bases.append(rule110_bitstep(bases[-1], n))

    species: Dict[Tuple, Dict] = {}
    by_len: Dict[str, Dict[str, int]] = {}
    total_tested = 0
    total_glider = 0
    empty_at_end = 0

    for length in range(1, seed_len_max + 1):
        tested_l = 0
        glider_l = 0
        for offset in range(14):
            seed_pos = seed_center + offset
            block_mask = ((1 << length) - 1) << seed_pos
            clear_base = base & ~block_mask
            for bits in range(1 << length):
                initial = clear_base | (bits << seed_pos)
                if initial == base:
                    continue
                tested_l += 1
                cur = initial
                defects: List[int] = [0] * (horizon + 1)
                for t in range(horizon + 1):
                    defects[t] = cur ^ bases[t]
                    if t < horizon:
                        cur = rule110_bitstep(cur, n)
                if defects[horizon] == 0:
                    empty_at_end += 1
                hit: Optional[Tuple[int, int, int]] = None
                for t0 in t0_candidates:
                    if t0 < 0 or t0 > horizon:
                        continue
                    if hit is not None:
                        break
                    d0 = defects[t0]
                    if d0 == 0:
                        continue
                    f0, l0 = _first_last_bits(d0)
                    if l0 - f0 + 1 > span_max or f0 == 0 or l0 == n - 1:
                        continue
                    for q in range(1, q_max + 1):
                        if t0 + q > horizon:
                            break
                        if horizon - t0 - q + 1 < min_rigid_checks:
                            break
                        d1 = defects[t0 + q]
                        if d1 == 0 or d1.bit_count() != d0.bit_count():
                            continue
                        f1, _ = _first_last_bits(d1)
                        shift = f1 - f0
                        if abs(shift) > q:
                            continue
                        if shift_int(d0, shift, n) != d1:
                            continue
                        good = True
                        for tt in range(t0, horizon - q + 1):
                            dt = defects[tt]
                            ft, lt = _first_last_bits(dt)
                            if (
                                lt - ft + 1 > span_max
                                or ft == 0
                                or lt == n - 1
                                or shift_int(dt, shift, n) != defects[tt + q]
                            ):
                                good = False
                                break
                        if good:
                            hit = (t0, q, shift)
                            break
                if hit is not None:
                    glider_l += 1
                    t0, q, shift = hit
                    cycle_shapes = [
                        _normalized_shape(defects[t0 + r]) for r in range(q)
                    ]
                    rotations = [
                        tuple(cycle_shapes[r:] + cycle_shapes[:r])
                        for r in range(q)
                    ]
                    canonical_cycle = min(rotations)
                    key = (q, shift, canonical_cycle)
                    seed_word = "".join(
                        "1" if (bits >> k) & 1 else "0" for k in range(length)
                    )
                    if key not in species:
                        first, last = _first_last_bits(defects[t0])
                        species[key] = {
                            "q": q,
                            "shift_per_q": shift,
                            "phase_lock_ok": (shift - 10 * q) % 14 == 0,
                            "seed_len": length,
                            "offset": offset,
                            "seed_pos": seed_pos,
                            "seed_word": seed_word,
                            "seed_bits_int": bits,
                            "t0": t0,
                            "defect_size_at_t0": defects[t0].bit_count(),
                            "defect_span_at_t0": last - first + 1,
                            "phase_sizes": [len(s) for s in cycle_shapes],
                            "occurrences": 0,
                        }
                    species[key]["occurrences"] += 1
        by_len[str(length)] = {"tested": tested_l, "glider_seeds": glider_l}
        total_tested += tested_l
        total_glider += glider_l

    species_rows = []
    for (q, shift, canonical_cycle), info in sorted(
        species.items(),
        key=lambda item: (
            item[0][0],
            item[0][1],
            item[1]["defect_size_at_t0"],
            item[1]["seed_len"],
            item[1]["offset"],
            item[1]["seed_word"],
        ),
    ):
        row = dict(info)
        row["canonical_cycle"] = [list(shape) for shape in canonical_cycle]
        species_rows.append(row)

    return {
        "caps": {
            "seed_len_max": seed_len_max,
            "horizon": horizon,
            "ring_periods": ring_periods,
            "ring_width": n,
            "seed_center": seed_center,
            "span_max": span_max,
            "q_max": q_max,
            "t0_candidates": list(t0_candidates),
            "min_rigid_checks": min_rigid_checks,
        },
        "seeds_tested": total_tested,
        "glider_seeds": total_glider,
        "seeds_with_empty_defect_at_horizon": empty_at_end,
        "by_seed_len": by_len,
        "species_count": len(species_rows),
        "species": species_rows,
        "all_phase_lock_ok": all(r["phase_lock_ok"] for r in species_rows),
    }


def extend_glider_representatives(
    species_rows: Sequence[Dict],
    extended_horizon: int = 120,
    ring_periods: int = 32,
    span_max: int = 50,
) -> Dict:
    """Continue each representative seed on a larger ring and horizon.

    Uses ``N = 14 * ring_periods``, seed center ``N/2`` (a multiple of 14),
    the same offset and seed word, and checks rigidity with the same
    ``(q, shift)`` through ``extended_horizon``.
    """
    n = 14 * ring_periods
    center = n // 2
    if center % 14 != 0:
        raise ValueError("extended ring center must be a multiple of 14")
    base = ether_int(n, phase=0)
    bases = [base]
    for _ in range(extended_horizon):
        bases.append(rule110_bitstep(bases[-1], n))

    rows = []
    all_ok = True
    for info in species_rows:
        q = info["q"]
        shift = info["shift_per_q"]
        length = info["seed_len"]
        offset = info["offset"]
        bits = info["seed_bits_int"]
        t0 = info["t0"]
        seed_pos = center + offset
        initial = (base & ~(((1 << length) - 1) << seed_pos)) | (bits << seed_pos)
        cur = initial
        defects = []
        for t in range(extended_horizon + 1):
            defects.append(cur ^ bases[t])
            if t < extended_horizon:
                cur = rule110_bitstep(cur, n)
        max_span = 0
        ok = True
        for tt in range(t0, extended_horizon - q + 1):
            dt = defects[tt]
            if dt == 0:
                ok = False
                break
            f, l = _first_last_bits(dt)
            span = l - f + 1
            max_span = max(max_span, span)
            if (
                span > span_max
                or f == 0
                or l == n - 1
                or shift_int(dt, shift, n) != defects[tt + q]
            ):
                ok = False
                break
        if not ok:
            all_ok = False
        rows.append(
            {
                "q": q,
                "shift_per_q": shift,
                "seed_len": length,
                "offset": offset,
                "seed_word": info["seed_word"],
                "t0": t0,
                "extended_ok": ok,
                "max_defect_span": max_span,
            }
        )
    return {
        "extended_horizon": extended_horizon,
        "ring_width": n,
        "span_max": span_max,
        "species_checked": len(rows),
        "species_extended_ok": sum(1 for r in rows if r["extended_ok"]),
        "all_ok": all_ok,
        "rows": rows,
    }


# ---------------------------------------------------------------------------
# Target/window prediction and exact cone accounting
# ---------------------------------------------------------------------------


def predict_open_window(window: Sequence[int], rule: int, steps: int) -> int:
    """Predict the center of a length-``2*steps+1`` window.

    The shrinking-window recursion evaluates only cells whose remaining time
    to the center is non-negative; no outside cells are consulted.
    """
    n = len(window)
    if n != 2 * steps + 1:
        raise ValueError("window length must be exactly 2*steps+1")
    values = [int(bit) for bit in window]
    for bit in values:
        if bit not in (0, 1):
            raise ValueError("state bits must be 0 or 1")
    for _ in range(steps):
        values = [
            rule_output(rule, values[j - 1], values[j], values[j + 1])
            for j in range(1, len(values) - 1)
        ]
    return values[0]


def predict_ring(row: Sequence[int], rule: int, target: int, steps: int) -> int:
    """Predict ``x_steps[target]`` by full ring evolution."""
    n = len(row)
    if not 0 <= target < n:
        raise IndexError(target)
    return evolve_row(row, rule, steps)[target]


def predict_ring_window(row: Sequence[int], rule: int, target: int, steps: int) -> int:
    """Predict by extracting the (non-wrapping) cone window and shrinking."""
    n = len(row)
    if not 0 <= target < n:
        raise IndexError(target)
    window = [row[(target - steps + k) % n] for k in range(2 * steps + 1)]
    return predict_open_window(window, rule, steps)


def cone_work_exact(n: int, target: int, steps: int) -> Dict:
    """Exact memoized backward-cone cell sets and counts on an ``n``-ring."""
    if n <= 0:
        raise ValueError("ring must be non-empty")
    if steps < 0:
        raise ValueError("steps must be non-negative")
    if not 0 <= target < n:
        raise IndexError(target)
    level = {target}
    level_sizes = [len(level)]
    for _ in range(steps):
        nxt = set()
        for pos in level:
            nxt.add((pos - 1) % n)
            nxt.add(pos)
            nxt.add((pos + 1) % n)
        level = nxt
        level_sizes.append(len(level))
    # level_sizes[0] is time = steps (target only); last is time 0.
    evaluations = sum(level_sizes[:-1])
    return {
        "n": n,
        "target": target,
        "steps": steps,
        "level_sizes_from_target_time": level_sizes,
        "initial_cell_count": len(level),
        "initial_cells": sorted(level),
        "evaluations": evaluations,
    }


def cone_count_formula(n: int, steps: int) -> Dict:
    """Closed-form cone counts: E=sum_{j=0}^{T-1} min(n,2j+1), I=min(n,2T+1)."""
    evaluations = sum(min(n, 2 * j + 1) for j in range(steps))
    initial = min(n, 2 * steps + 1)
    return {"evaluations": evaluations, "initial_cells": initial}


def window_cone_geometry(steps: int) -> Dict:
    """Check the canonical H1 window ``N=2T+1, target=T`` has no cone wrap.

    At time ``s = T - j`` the needed cell interval is ``[j, 2T-j]``, which
    lies inside ``[0, 2T]``; the ring is only wrapped by cells that are never
    queried.  Returns the per-time interval table and exact counts.
    """
    n = 2 * steps + 1
    intervals = []
    wraps = []
    for j in range(steps + 1):
        lo = j
        hi = 2 * steps - j
        wraps.append(lo < 0 or hi >= n or lo > hi)
        intervals.append([lo, hi, hi - lo + 1])
    formulas = cone_count_formula(n, steps)
    return {
        "steps": steps,
        "ring_width": n,
        "target": steps,
        "intervals_from_initial_time": intervals,
        "any_wrap": any(wraps),
        "evaluations_formula": formulas["evaluations"],
        "initial_formula": formulas["initial_cells"],
        "evaluations_is_T_squared": formulas["evaluations"] == steps * steps,
        "initial_is_ring_width": formulas["initial_cells"] == n,
    }
