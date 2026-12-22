"""Constructive Rule-110 rigid moving-species discovery and catalogue data.

Discovery (nothing about glider shapes or velocities is hardcoded):

* Declared ring width ``N = p * ring_periods`` tiled by the discovered ether.
* Every contiguous seed block of length ``L <= seed_len_max`` at every one of
  the ``p`` ether phases with every bit pattern differing from the background
  block is evolved for the declared horizon.
* A seed is accepted if for some ``(t0, q, d)`` the defect
  ``D_t = X_t XOR B_t`` is non-empty, strictly interior, has span
  ``<= span_max`` and satisfies ``D_{t+q} = shift_d(D_t)`` at every checked
  time, and the full ring trajectory satisfies ``X_{t+q} = shift_d(X_t)``.
* Species are deduplicated by the pair ``(q, d)`` and the cyclic phase
  canonicalisation of the per-phase normalised defect supports.  No shift,
  phase or velocity is assumed.

Catalogue records add canonical representatives, exact window widths under
declared schedule conventions, hashes, valid block pairs, narrow-window
leakage, alternative-frame widths, reflection keys and exact ether-phase
robustness.  All arithmetic is exact integer / rational arithmetic.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations
from typing import Dict, List, Optional, Sequence, Tuple

from .rules import (
    RULE110,
    first_bit,
    int_to_word,
    last_bit,
    normalized_support,
    periodic_word_int,
    rational_string,
    reflected_rule,
    ring_step_int,
    sha256_text,
    shift_int,
    signed_residue,
    span_of_offsets,
    step_bits,
    support_offsets,
)

SCAN_CAPS = {
    "rule": RULE110,
    "ring_periods": 80,
    "seed_len_max": 8,
    "horizon": 50,
    "span_max": 16,
    "q_max": 24,
    "min_rigid_checks": 12,
}

CATALOGUE_CAPS = {
    "trajectory_horizon": 96,
    "spacetime_hash_horizon": 60,
    "block_pair_q_max": 9,
    "block_pair_d_abs_max": 12,
    "block_pair_horizon": 60,
    "frame_velocities": [
        "-1", "-2/3", "-1/2", "-1/3", "0", "1/3", "1/2", "2/3", "1",
    ],
    "frame_horizons": [3, 6, 9, 12],
    "narrow_window_scan_max": 16,
    "ether_phase_rotations": 14,
}


def background_ring(background: Dict, n: int) -> int:
    word = [int(ch) for ch in background["word"]]
    return periodic_word_int(word, n, 0)


def discover_species(rule: int, background: Dict, params: Optional[Dict] = None) -> Dict:
    """Bounded exhaustive rigid moving-defect discovery on a background ring."""
    params = dict(SCAN_CAPS if params is None else params)
    p = background["p"]
    s = background["s"]
    ring_periods = params["ring_periods"]
    n = p * ring_periods
    center = n // 2
    if center % p != 0:
        raise ValueError("ring centre must be a multiple of the background period")
    seed_len_max = params["seed_len_max"]
    horizon = params["horizon"]
    span_max = params["span_max"]
    q_max = params["q_max"]
    min_rigid = params["min_rigid_checks"]

    base = background_ring(background, n)
    bases = [base]
    for _ in range(horizon):
        bases.append(ring_step_int(bases[-1], rule, n, 1))

    species: Dict[Tuple, Dict] = {}
    by_len: Dict[str, Dict[str, int]] = {}
    tested_total = 0
    accepted_total = 0
    empty_end_total = 0
    rigidity_checks = 0
    first_shift_checks = 0
    full_shift_checks = 0
    full_shift_failures = 0

    for length in range(1, seed_len_max + 1):
        tested_l = 0
        accepted_l = 0
        empty_l = 0
        for offset in range(p):
            pos = center + offset
            block_mask = ((1 << length) - 1) << pos
            clear_base = base & ~block_mask
            bg_block = (base >> pos) & ((1 << length) - 1)
            for bits in range(1 << length):
                if bits == bg_block:
                    continue
                init = clear_base | (bits << pos)
                tested_l += 1
                cur = init
                xs = [0] * (horizon + 1)
                defects = [0] * (horizon + 1)
                for t in range(horizon + 1):
                    xs[t] = cur
                    defects[t] = cur ^ bases[t]
                    if t < horizon:
                        cur = ring_step_int(cur, rule, n, 1)
                if defects[horizon] == 0:
                    empty_l += 1
                first = [first_bit(d) if d else -1 for d in defects]
                last = [last_bit(d) if d else -1 for d in defects]
                popc = [d.bit_count() for d in defects]
                hit: Optional[Tuple[int, int, int]] = None
                max_t0 = horizon - min_rigid - 1
                for t0 in range(max_t0 + 1):
                    d0 = defects[t0]
                    if not d0:
                        continue
                    if (
                        last[t0] - first[t0] + 1 > span_max
                        or first[t0] == 0
                        or last[t0] == n - 1
                    ):
                        continue
                    q_hi = min(q_max, horizon - t0 - min_rigid + 1)
                    for q in range(1, q_hi + 1):
                        d1 = defects[t0 + q]
                        if not d1 or popc[t0 + q] != popc[t0]:
                            continue
                        d = first[t0 + q] - first[t0]
                        first_shift_checks += 1
                        if shift_int(d0, d, n) != d1:
                            continue
                        ok = True
                        for t in range(t0, horizon - q + 1):
                            rigidity_checks += 1
                            dt = defects[t]
                            if (
                                not dt
                                or last[t] - first[t] + 1 > span_max
                                or first[t] == 0
                                or last[t] == n - 1
                                or shift_int(dt, d, n) != defects[t + q]
                            ):
                                ok = False
                                break
                        if ok:
                            hit = (t0, q, d)
                            break
                    if hit is not None:
                        break
                if hit is None:
                    continue
                accepted_l += 1
                t0, q, d = hit
                full_ok = True
                for t in range(t0, horizon - q + 1):
                    full_shift_checks += 1
                    if shift_int(xs[t], d, n) != xs[t + q]:
                        full_ok = False
                        break
                if not full_ok:
                    full_shift_failures += 1
                shapes = tuple(normalized_support(defects[t0 + r]) for r in range(q))
                rotations = [shapes[r:] + shapes[:r] for r in range(q)]
                canonical = min(rotations)
                key = (q, d, canonical)
                seed_word = "".join(
                    "1" if (bits >> k) & 1 else "0" for k in range(length)
                )
                if key not in species:
                    species[key] = {
                        "q": q,
                        "d": d,
                        "phase_locked": (d - s * q) % p == 0,
                        "canonical_shape_cycle": [list(sh) for sh in canonical],
                        "defect_sizes_by_phase": [popc[t0 + r] for r in range(q)],
                        "defect_spans_by_phase": [
                            last[t0 + r] - first[t0 + r] + 1 for r in range(q)
                        ],
                        "first_hit": {
                            "t0": t0,
                            "seed_len": length,
                            "seed_offset": offset,
                            "seed_pos": pos,
                            "seed_bits_int": bits,
                            "seed_word": seed_word,
                            "full_shift_ok": full_ok,
                        },
                        "occurrences": 0,
                    }
                species[key]["occurrences"] += 1
        by_len[str(length)] = {
            "tested": tested_l,
            "accepted": accepted_l,
            "empty_defect_at_horizon": empty_l,
            "rejected": tested_l - accepted_l,
        }
        tested_total += tested_l
        accepted_total += accepted_l
        empty_end_total += empty_l

    species_rows = []
    for (q, d, canonical), info in sorted(
        species.items(),
        key=lambda kv: (
            kv[0][0],
            kv[0][1],
            sum(kv[1]["defect_sizes_by_phase"]),
            sum(kv[1]["defect_spans_by_phase"]),
            kv[1]["canonical_shape_cycle"],
        ),
    ):
        row = {
            "q": q,
            "d": d,
            "phase_locked": info["phase_locked"],
            "canonical_shape_cycle": info["canonical_shape_cycle"],
            "defect_sizes_by_phase": info["defect_sizes_by_phase"],
            "defect_spans_by_phase": info["defect_spans_by_phase"],
            "first_hit": info["first_hit"],
            "occurrences": info["occurrences"],
        }
        species_rows.append(row)

    return {
        "rule": rule,
        "background": {"word": background["word"], "p": p, "s": s},
        "caps": {**params, "ring_width": n, "seed_center": center},
        "seeds_tested": tested_total,
        "seeds_accepted": accepted_total,
        "seeds_rejected": tested_total - accepted_total,
        "seeds_with_empty_defect_at_horizon": empty_end_total,
        "rigidity_checks": rigidity_checks,
        "first_shift_checks": first_shift_checks,
        "full_shift_checks": full_shift_checks,
        "full_shift_failures": full_shift_failures,
        "by_seed_len": by_len,
        "species_count": len(species_rows),
        "species": species_rows,
    }


# ---------------------------------------------------------------------------
# Window-width definitions and exact periodic-schedule theorem
# ---------------------------------------------------------------------------


def width_for_schedule(
    supports: Sequence[Tuple[int, ...]], increments: Sequence[int]
) -> int:
    """Window width needed to contain supports under a periodic schedule."""
    q = len(increments)
    c = 0
    lo: Optional[int] = None
    hi: Optional[int] = None
    for r in range(q):
        s = supports[r]
        mn, mx = s[0] - c, s[-1] - c
        lo = mn if lo is None else min(lo, mn)
        hi = mx if hi is None else max(hi, mx)
        c += increments[r]
    assert lo is not None and hi is not None
    return hi - lo + 1


def balanced_schedules(q: int, d: int) -> List[Tuple[int, ...]]:
    """All period-``q`` schedules with increments in {floor(d/q), ceil(d/q)}."""
    fl = d // q
    rem = d - fl * q
    return [
        tuple(fl + (1 if i in idxs else 0) for i in range(q))
        for idxs in combinations(range(q), rem)
    ]


def balanced_min_width(
    supports: Sequence[Tuple[int, ...]], q: int, d: int
) -> Tuple[int, Tuple[int, ...]]:
    """Minimal width among balanced schedules; lexicographic tie-break."""
    best: Optional[int] = None
    best_inc: Optional[Tuple[int, ...]] = None
    for inc in balanced_schedules(q, d):
        width = width_for_schedule(supports, inc)
        if best is None or width < best or (
            width == best and (best_inc is None or inc < best_inc)
        ):
            best = width
            best_inc = inc
    assert best is not None and best_inc is not None
    return best, best_inc


def periodic_schedule_width_theorem(supports: Sequence[Tuple[int, ...]]) -> Dict:
    """Exact minimal width over all integer period-q schedules with drift d.

    The offsets ``c_r`` of the q phases are independent integers (with
    ``c_0 = 0``), and the increments are ``e_r = c_{r+1} - c_r`` for
    ``r < q-1`` with ``e_{q-1} = d - c_{q-1}``.  Hence a width-``w`` tube
    exists iff every single-phase support span is ``<= w``.
    """
    spans = [s[-1] - s[0] + 1 for s in supports]
    return {
        "min_width": max(spans),
        "phase_spans": spans,
        "min_phase_span": min(spans),
    }


def min_exterior_defect_cells(
    supports: Sequence[Tuple[int, ...]], width: int
) -> int:
    """Optimistic exterior defect-cell count for a width-``width`` tube.

    Each phase is aligned independently (the periodic-schedule relaxation);
    the result is the sum over phases of the minimum number of support cells
    outside an interval of length ``width``.
    """
    if width < 1:
        raise ValueError("width must be positive")
    total = 0
    for s in supports:
        best_inside = 0
        for start in range(s[0] - width + 1, s[-1] + 1):
            inside = sum(1 for o in s if start <= o < start + width)
            if inside > best_inside:
                best_inside = inside
        total += len(s) - best_inside
    return total


# ---------------------------------------------------------------------------
# Catalogue helper computations
# ---------------------------------------------------------------------------


def valid_block_pairs(
    xs: Sequence[int],
    n: int,
    t_start: int,
    q_max: int,
    d_abs_max: int,
    horizon: int,
) -> Dict:
    """Exact grid scan of ``(q, d)`` with ``X_{t+q} = shift_d(X_t)``."""
    valid: List[Dict] = []
    checks = 0
    for q in range(1, q_max + 1):
        if horizon - q < 0:
            continue
        for d in range(-d_abs_max, d_abs_max + 1):
            ok = True
            for t in range(t_start, t_start + horizon - q + 1):
                checks += 1
                if shift_int(xs[t], d, n) != xs[t + q]:
                    ok = False
                    break
            if ok:
                valid.append({"q": q, "d": d})
    valid.sort(key=lambda row: (row["q"], abs(row["d"]), row["d"]))
    return {
        "q_max": q_max,
        "d_abs_max": d_abs_max,
        "horizon": horizon,
        "check_start_time": t_start,
        "ring_width": n,
        "checks": checks,
        "valid_pairs": valid,
        "minimal_pair": valid[0] if valid else None,
    }


def frame_width_table(
    supports_by_time: Sequence[Tuple[int, ...]],
    q: int,
    d: int,
    velocity_grid: Sequence[str],
    horizons: Sequence[int],
) -> Dict:
    """Required moving-window width on declared rational velocity frames."""
    table: Dict[str, Dict[str, int]] = {}
    witnesses: Dict[str, Dict[str, List[int]]] = {}
    for v_str in velocity_grid:
        frac = Fraction(v_str)
        if abs(frac) > 1:
            raise ValueError("frame grid must be causally admissible |v| <= 1")
        schedules = balanced_schedules(frac.denominator, frac.numerator)
        row: Dict[str, int] = {}
        witness_row: Dict[str, List[int]] = {}
        for T in horizons:
            best: Optional[int] = None
            chosen: Optional[List[int]] = None
            for sched in schedules:
                c = 0
                lo: Optional[int] = None
                hi: Optional[int] = None
                for t in range(T + 1):
                    s = supports_by_time[t]
                    mn, mx = s[0] - c, s[-1] - c
                    lo = mn if lo is None else min(lo, mn)
                    hi = mx if hi is None else max(hi, mx)
                    c += sched[t % len(sched)]
                assert lo is not None and hi is not None
                width = hi - lo + 1
                if best is None or width < best or (
                    width == best and (chosen is None or list(sched) < chosen)
                ):
                    best = width
                    chosen = list(sched)
            assert best is not None and chosen is not None
            row[str(T)] = best
            witness_row[str(T)] = chosen
        table[v_str] = row
        witnesses[v_str] = witness_row
    own_velocity = rational_string(d, q)
    return {
        "velocity_grid": list(velocity_grid),
        "horizons": list(horizons),
        "width_by_velocity_and_horizon": table,
        "balanced_schedule_witnesses": witnesses,
        "own_velocity_lab": own_velocity,
    }


def reflect_shape(shape: Sequence[int]) -> Tuple[int, ...]:
    m = shape[-1]
    return tuple(sorted(m - o for o in shape))


def canonical_shape_rotation(shapes: Sequence[Tuple[int, ...]]) -> Tuple[Tuple[int, ...], int]:
    q = len(shapes)
    rotations = [tuple(shapes[r:] + shapes[:r]) for r in range(q)]
    best = min(rotations)
    rot = rotations.index(best)
    return best, rot


def species_hash_serialisations(
    canonical_shapes: Sequence[Tuple[int, ...]],
    window_words: Sequence[int],
    w: int,
    relative_supports: Sequence[Tuple[int, ...]],
    natural_inputs: Sequence[int],
    xs: Sequence[int],
    n: int,
    spacetime_horizon: int,
) -> Dict:
    return {
        "canonical_shape_cycle_sha256": sha256_text(
            "|".join(",".join(str(o) for o in sh) for sh in canonical_shapes)
        ),
        "window_word_cycle_sha256": sha256_text(
            "|".join(int_to_word(x, w) for x in window_words)
        ),
        "defect_support_in_window_cycle_sha256": sha256_text(
            "|".join(",".join(str(o) for o in sh) for sh in relative_supports)
        ),
        "natural_boundary_cycle_sha256": sha256_text(
            "|".join(str(u) for u in natural_inputs)
        ),
        "spacetime_sha256": sha256_text(
            "\n".join(int_to_word(xs[t], n) for t in range(spacetime_horizon + 1))
        ),
        "initial_ring_row_sha256": sha256_text(int_to_word(xs[0], n)),
    }


def catalogue_entries(
    rule: int,
    background: Dict,
    scan_result: Dict,
    catalogue_caps: Dict,
) -> Tuple[List[Dict], Dict]:
    """Build canonical catalogue entries for all discovered species.

    Returns ``(entries, context)`` where ``context`` carries shared witness
    trajectories and summary check counts.
    """
    p = background["p"]
    s = background["s"]
    n = scan_result["caps"]["ring_width"]
    t_ext = catalogue_caps["trajectory_horizon"]
    frame_velocities = catalogue_caps["frame_velocities"]
    frame_horizons = catalogue_caps["frame_horizons"]
    block_q_max = catalogue_caps["block_pair_q_max"]
    block_d_abs = catalogue_caps["block_pair_d_abs_max"]
    block_horizon = catalogue_caps["block_pair_horizon"]
    t_hash = catalogue_caps["spacetime_hash_horizon"]
    narrow_max = catalogue_caps["narrow_window_scan_max"]

    entries: List[Dict] = []
    witness_cache: Dict[Tuple, Dict] = {}
    totals = {
        "witness_translation_checks": 0,
        "witness_translation_failures": 0,
        "window_containment_failures": 0,
        "natural_transition_checks": 0,
        "natural_transition_failures": 0,
        "valid_pair_checks": 0,
        "phase_robustness_checks": 0,
        "phase_robustness_failures": 0,
    }

    for record in scan_result["species"]:
        q = record["q"]
        d = record["d"]
        hit = record["first_hit"]
        t0 = hit["t0"]
        base = background_ring(background, n)
        pos = n // 2 + hit["seed_offset"]
        length = hit["seed_len"]
        bits = hit["seed_bits_int"]
        block_mask = ((1 << length) - 1) << pos
        init = (base & ~block_mask) | (bits << pos)
        xs: List[int] = [init]
        bases: List[int] = [base]
        for _ in range(t_ext):
            xs.append(ring_step_int(xs[-1], rule, n, 1))
            bases.append(ring_step_int(bases[-1], rule, n, 1))
        defects = [xs[t] ^ bases[t] for t in range(t_ext + 1)]

        # Canonical phase rotation from the per-phase normalised supports.
        raw_shapes = [normalized_support(defects[t0 + r]) for r in range(q)]
        canonical_shapes, rot = canonical_shape_rotation(raw_shapes)
        t_can = t0 + rot
        supports_can = [support_offsets(defects[t_can + r]) for r in range(q)]
        shapes_can = [normalized_support(defects[t_can + r]) for r in range(q)]
        if tuple(shapes_can) != canonical_shapes:
            raise RuntimeError("canonical phase rotation mismatch")

        # Witness translation check over the extended horizon.
        trans_checks = 0
        trans_failures = 0
        for t in range(t0, t_ext - q + 1):
            trans_checks += 1
            if shift_int(xs[t], d, n) != xs[t + q]:
                trans_failures += 1
        totals["witness_translation_checks"] += trans_checks
        totals["witness_translation_failures"] += trans_failures

        sizes = [len(sup) for sup in supports_can]
        spans = [span_of_offsets(sup) for sup in supports_can]
        w_periodic = max(spans)
        w_block_time = min(spans)
        w_balanced, inc = balanced_min_width(supports_can, q, d)
        offsets = [0]
        for r in range(q - 1):
            offsets.append(offsets[-1] + inc[r])
        if offsets[-1] + inc[q - 1] != d:
            raise RuntimeError("balanced schedule displacement mismatch")
        a0 = max(supports_can[r][-1] - offsets[r] - w_balanced + 1 for r in range(q))

        window_words: List[int] = []
        natural_inputs: List[int] = []
        relative_supports: List[Tuple[int, ...]] = []
        n_left_by_phase: List[int] = []
        n_right_by_phase: List[int] = []
        for r in range(q):
            a = a0 + offsets[r]
            x = 0
            for j in range(w_balanced):
                if (xs[t_can + r] >> ((a + j) % n)) & 1:
                    x |= 1 << j
            window_words.append(x)
            if (
                supports_can[r][0] < a
                or supports_can[r][-1] > a + w_balanced - 1
            ):
                totals["window_containment_failures"] += 1
            relative_supports.append(
                tuple(o - a for o in supports_can[r])
            )
            delta = inc[r]
            n_left = max(0, 1 - delta)
            n_right = max(0, 1 + delta)
            n_left_by_phase.append(n_left)
            n_right_by_phase.append(n_right)
            cells = [
                pos_i
                for pos_i in range(a + delta - 1, a + delta + w_balanced + 1)
                if not (a <= pos_i <= a + w_balanced - 1)
            ]
            if len(cells) != n_left + n_right:
                raise RuntimeError("interface width mismatch")
            u = 0
            for j, pos_i in enumerate(cells):
                if (xs[t_can + r] >> (pos_i % n)) & 1:
                    u |= 1 << j
            natural_inputs.append(u)

        # Natural-transition closure check of the object orbit.
        nat_checks = 0
        nat_failures = 0
        for r in range(q):
            nat_checks += 1
            nxt = step_bits(
                window_words[r],
                w_balanced,
                natural_inputs[r],
                n_left_by_phase[r],
                n_right_by_phase[r],
                rule,
            )
            if nxt != window_words[(r + 1) % q]:
                nat_failures += 1
        totals["natural_transition_checks"] += nat_checks
        totals["natural_transition_failures"] += nat_failures

        hashes = species_hash_serialisations(
            canonical_shapes,
            window_words,
            w_balanced,
            relative_supports,
            natural_inputs,
            xs,
            n,
            t_hash,
        )


        pairs = valid_block_pairs(
            xs, n, t_can, block_q_max, block_d_abs, block_horizon
        )
        totals["valid_pair_checks"] += pairs["checks"]

        leakage_table = []
        for w_test in range(1, narrow_max + 1):
            if w_test > w_periodic + 1:
                break
            leakage_table.append(
                {
                    "width": w_test,
                    "min_exterior_defect_cells": min_exterior_defect_cells(
                        supports_can, w_test
                    ),
                }
            )
        leakage_below_positive = all(
            row["min_exterior_defect_cells"] > 0
            for row in leakage_table
            if row["width"] < w_periodic
        )
        leakage_at_min_zero = any(
            row["width"] == w_periodic and row["min_exterior_defect_cells"] == 0
            for row in leakage_table
        )

        supports_by_time = [
            support_offsets(defects[t_can + t])
            for t in range(max(frame_horizons) + 1)
        ]
        frames = frame_width_table(
            supports_by_time, q, d, frame_velocities, frame_horizons
        )
        own_consistent = all(
            frames["width_by_velocity_and_horizon"][frames["own_velocity_lab"]][str(T)]
            == w_balanced
            for T in frame_horizons
            if T >= q
        )

        edges = [
            {
                "phase": r,
                "window_word": int_to_word(window_words[r], w_balanced),
                "window_word_int": window_words[r],
                "left_edge_bit": window_words[r] & 1,
                "right_edge_bit": (window_words[r] >> (w_balanced - 1)) & 1,
                "defect_offsets_in_window": list(relative_supports[r]),
                "natural_input_int": natural_inputs[r],
                "natural_input_bits": format(
                    natural_inputs[r], f"0{n_left_by_phase[r] + n_right_by_phase[r]}b"
                ),
                "n_left": n_left_by_phase[r],
                "n_right": n_right_by_phase[r],
            }
            for r in range(q)
        ]

        ether_raw = d - s * q
        entry = {
            "q": q,
            "d": d,
            "lab_velocity": {
                "exact": rational_string(d, q),
                "numerator": d,
                "denominator": q,
            },
            "ether_frame": {
                "raw_displacement_over_q_steps": ether_raw,
                "residue_mod_p": ether_raw % p,
                "signed_residue": signed_residue(ether_raw, p),
                "phase_locked": ether_raw % p == 0,
                "lifted_velocity_exact": rational_string(
                    signed_residue(ether_raw, p), q
                ),
            },
            "phase_locked": record["phase_locked"],
            "canonical_shape_cycle": [list(sh) for sh in canonical_shapes],
            "defect_sizes_by_phase": sizes,
            "defect_spans_by_phase": spans,
            "min_window_width_periodic": w_periodic,
            "min_window_width_balanced": w_balanced,
            "block_time_min_window_width": w_block_time,
            "periodic_width_theorem": periodic_schedule_width_theorem(supports_can),
            "balanced_schedule_increments": list(inc),
            "window_offsets_by_phase": offsets,
            "window_anchor_at_t0": a0,
            "window_words_cycle": [int_to_word(x, w_balanced) for x in window_words],
            "object_phase_states": edges,
            "canonical_phase_shift_rotations": rot,
            "discovery_t0": t0,
            "canonical_t": t_can,
            "first_hit": hit,
            "occurrences": record["occurrences"],
            "hashes": hashes,
            "valid_block_pairs": pairs,
            "narrow_window_leakage": {
                "width_convention": "optimistic per-phase aligned periodic tube",
                "table": leakage_table,
                "positive_below_periodic_min": leakage_below_positive,
                "zero_at_periodic_min": leakage_at_min_zero,
            },
            "frame_width_table": {
                **frames,
                "own_velocity_width_consistent_for_horizons_ge_q": own_consistent,
            },
            "witness_checks": {
                "trajectory_horizon": t_ext,
                "translation_checks": trans_checks,
                "translation_failures": trans_failures,
                "natural_transition_checks": nat_checks,
                "natural_transition_failures": nat_failures,
            },
            "ring_width": n,
            "ring_periods": scan_result["caps"]["ring_periods"],
            "background": {"word": background["word"], "p": p, "s": s},
        }
        entries.append(entry)
        witness_key = (
            q,
            d,
            tuple(tuple(sh) for sh in canonical_shapes),
        )
        witness_cache[witness_key] = {
            "xs": xs,
            "bases": bases,
            "defects": defects,
            "t_can": t_can,
            "window_words": window_words,
            "natural_inputs": natural_inputs,
            "n_left_by_phase": n_left_by_phase,
            "n_right_by_phase": n_right_by_phase,
            "inc": list(inc),
            "w_balanced": w_balanced,
            "offsets": offsets,
            "a0": a0,
            "supports_can": supports_can,
        }

    # Deterministic catalogue order and ids.
    entries.sort(
        key=lambda e: (
            e["min_window_width_periodic"],
            e["min_window_width_balanced"],
            e["q"],
            e["d"],
            sum(e["defect_sizes_by_phase"]),
            tuple(tuple(sh) for sh in e["canonical_shape_cycle"]),
        )
    )
    for idx, entry in enumerate(entries, start=1):
        entry["id"] = f"S{idx:02d}"

    # Reflection partners in the declared catalogue (reflection maps Rule 110
    # to Rule 124; no reflection quotient is assumed).
    key_map: Dict[Tuple, str] = {}
    for entry in entries:
        shapes = tuple(tuple(sh) for sh in entry["canonical_shape_cycle"])
        key_map[(entry["q"], entry["d"], shapes)] = entry["id"]
    for entry in entries:
        shapes = tuple(tuple(sh) for sh in entry["canonical_shape_cycle"])
        reflected = tuple(reflect_shape(sh) for sh in shapes)
        refl_canon, _ = canonical_shape_rotation(reflected)
        partner = key_map.get((entry["q"], -entry["d"], refl_canon))
        entry["reflection"] = {
            "reflected_rule": reflected_rule(rule),
            "reflected_shape_cycle": [list(sh) for sh in refl_canon],
            "self_reflection": tuple(refl_canon) == shapes,
            "partner_id": partner,
        }

    # Ether-phase robustness: rotate the witness ring row by every shift.
    for entry in entries:
        witness_key = (
            entry["q"],
            entry["d"],
            tuple(tuple(sh) for sh in entry["canonical_shape_cycle"]),
        )
        witness = witness_cache[witness_key]
        xs = witness["xs"]
        bases = witness["bases"]
        t_can = witness["t_can"]
        d = entry["d"]
        q = entry["q"]
        checks = 0
        failures = 0
        for r in range(catalogue_caps["ether_phase_rotations"]):
            init_rot = shift_int(xs[0], r, n)
            base_rot = shift_int(bases[0], r, n)
            cur = init_rot
            base_cur = base_rot
            xs_rot = [cur]
            bases_rot = [base_cur]
            for _ in range(t_can + q):
                cur = ring_step_int(cur, rule, n, 1)
                base_cur = ring_step_int(base_cur, rule, n, 1)
                xs_rot.append(cur)
                bases_rot.append(base_cur)
            d_a = xs_rot[t_can] ^ bases_rot[t_can]
            d_b = xs_rot[t_can + q] ^ bases_rot[t_can + q]
            checks += 1
            if shift_int(d_a, d, n) != d_b:
                failures += 1
            checks += 1
            if normalized_support(d_a) != tuple(entry["canonical_shape_cycle"][0]):
                failures += 1
        entry["ether_phase_robustness"] = {
            "rotations_checked": catalogue_caps["ether_phase_rotations"],
            "checks": checks,
            "failures": failures,
        }
        totals["phase_robustness_checks"] += checks
        totals["phase_robustness_failures"] += failures

    context = {
        "ring_width": n,
        "witness_cache": witness_cache,
        "totals": totals,
    }
    return entries, context
