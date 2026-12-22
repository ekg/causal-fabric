"""General bounded constructive discovery of backgrounds and localized objects.

Nothing about a rule's ether word, glider shape, velocity, period or anchor is
hardcoded.  Every procedure takes only the local rule, a declared bounded
observation ensemble / perturbation protocol, and explicit finite caps.

Pipeline
--------
1. ``enumerate_background_cycles`` -- exact functional-graph cycle census on
   rings of every spatial period ``p <= p_max``.  A background is a periodic
   spatial word of minimal period ``p`` whose temporal cycle has length
   ``L <= L_max``.  Cycles are canonicalised up to common spatial shift and
   temporal rotation.  Pure-shift backgrounds (``F(w) = shift_s(w)``) carry
   raw and signed shift representatives.
2. ``fit_background_from_observations`` -- scores every scoreable candidate
   (``p | N_obs``) by exact cell agreement on a deterministic LCG observation
   ensemble, optimising declared spatial and temporal phases exactly.
3. ``discover_objects`` -- exhaustive bounded perturbation scan of a declared
   background trajectory on a ring.  Defect supports ``D_t = X_t XOR B_t`` are
   accepted only when (a) non-empty and span/boundary bounded for all times
   after the declared onset, (b) exactly rigid ``D_{t+q} = shift_d(D_t)`` with
   minimal ``q`` and displacement ``d``, and (c) fully contained in the
   comoving balanced window for every observed phase (localization
   certificate).  Rigidity of a moving window word without (c) is reported
   separately as ``naive_rigid_window_scan`` and fails on Rule-90 light cones.

All arithmetic is exact integer/boolean arithmetic; no floating point enters
any search, fit, certificate or hash.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from math import gcd
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import ca


# ---------------------------------------------------------------------------
# Declared deterministic caps
# ---------------------------------------------------------------------------

OBSERVATION_CAPS: Dict[str, Any] = {
    "ring_width": 168,
    "horizon": 240,
    "window": [200, 240],
    "trials": 10,
    "lcg_seed": 20240917,
    "trial_stride": 7919,
    "p_max": 14,
    "L_max": 10,
}

OBJECT_CAPS: Dict[str, Any] = {
    "target_ring_width": 168,
    "seed_len_max": 4,
    "horizon": 30,
    "span_max": 24,
    "q_max": 4,
    "max_onset": 2,
    "min_rigidity_checks": 12,
    "window_period_max": 16,
    "schedule_offset_bound": 16,
}

CERT_CAPS: Dict[str, Any] = {
    "horizon": 30,
    "frame_velocity_grid": ["-1", "-1/2", "0", "1/2", "1"],
    "frame_horizons": [15, 30],
    "full_state_q_max": 8,
    "full_state_d_abs_max": 8,
    "window_extension_max": 2,
    "alternative_widths_max": 9,
    "max_transition_entries_inline": 1024,
}

NEGATIVE_RULES = [30, 45, 22, 90]


# ---------------------------------------------------------------------------
# 1. Exact background cycle census
# ---------------------------------------------------------------------------


def canonical_cycle(cycle: Sequence[int], p: int) -> Tuple[Tuple[int, ...], Tuple[str, ...]]:
    """Canonical representative up to common spatial shift and temporal rotation.

    Ordering is lexicographic on the tuple of cell-order bit strings, so for
    example the Rule-110 word ``00010011011111`` is preferred over its cyclic
    rotations, and the Rule-54 word ``0001`` over its spatial translates.
    """
    L = len(cycle)
    best_key: Optional[Tuple[str, ...]] = None
    best_seq: Optional[Tuple[int, ...]] = None
    for r in range(L):
        for sigma in range(p):
            seq = tuple(ca.shift_int(cycle[(i + r) % L], sigma, p) for i in range(L))
            key = tuple(ca.int_to_word(x, p) for x in seq)
            if best_key is None or key < best_key:
                best_key = key
                best_seq = seq
    assert best_seq is not None and best_key is not None
    return best_seq, best_key


def enumerate_background_cycles(rule: int, p_max: int, L_max: int) -> Dict[str, Any]:
    """Enumerate minimal-spatial-period periodic background cycles on rings."""
    candidates: List[Dict[str, Any]] = []
    seen_keys: set = set()
    states_enumerated = 0
    cycles_seen = 0
    checks = 0
    failures = 0
    for p in range(1, p_max + 1):
        nstates = 1 << p
        states_enumerated += nstates
        nxt = [ca.ring_step_int(rule, p, x) for x in range(nstates)]
        color = [0] * nstates
        cycles: List[List[int]] = []
        for start in range(nstates):
            if color[start]:
                continue
            path: List[int] = []
            index: Dict[int, int] = {}
            cur = start
            while color[cur] == 0:
                color[cur] = 1
                index[cur] = len(path)
                path.append(cur)
                cur = nxt[cur]
            if color[cur] == 1 and cur in index:
                cycles.append(path[index[cur]:])
            for v in path:
                color[v] = 2
        for cycle in cycles:
            cycles_seen += 1
            L = len(cycle)
            if L > L_max:
                continue
            if ca.minimal_spatial_period_int(cycle[0], p) != p:
                continue
            # Verify it is a genuine temporal cycle of the local rule.
            cycle_ok = True
            for i, x in enumerate(cycle):
                checks += 1
                if ca.ring_step_int(rule, p, x) != cycle[(i + 1) % L]:
                    cycle_ok = False
                    failures += 1
            if not cycle_ok:
                continue
            seq, key = canonical_cycle(cycle, p)
            if key in seen_keys:
                continue
            seen_keys.add(key)
            # Pure-shift property F(w) = shift_s(w) for the canonical phase.
            w = seq[0]
            fw = ca.ring_step_int(rule, p, w)
            s_raw: Optional[int] = None
            for s in range(p):
                if ca.shift_int(w, s, p) == fw:
                    s_raw = s
                    break
            pure_shift = s_raw is not None
            if pure_shift:
                assert s_raw is not None
                s_signed = ca.signed_representative_one_sided(s_raw, p)
                expected_L = 1 if s_raw == 0 else p // gcd(p, s_raw)
                checks += 1
                if expected_L != L:
                    failures += 1
                temporal_period = L
            else:
                s_signed = None
                temporal_period = L
            # Verify full phase formula on the canonical cycle.
            phase_checks = 0
            phase_failures = 0
            cur = seq[0]
            for t in range(L):
                expected_word = seq[t]
                for i in range(p):
                    phase_checks += 1
                    if ((cur >> i) & 1) != ((expected_word >> i) & 1):
                        phase_failures += 1
                cur = ca.ring_step_int(rule, p, cur)
            failures += phase_failures
            checks += phase_checks
            label_words = [ca.int_to_word(x, p) for x in seq]
            candidate = {
                "candidate_id": f"p{p}L{L}_{ca.sha256_json(label_words)[:12]}",
                "p": p,
                "L": temporal_period,
                "minimal_spatial_period": p,
                "pure_shift": pure_shift,
                "s_raw": s_raw,
                "s_signed": s_signed,
                "sequence_ints": list(seq),
                "sequence_words": label_words,
                "cycle_key_sha256": ca.sha256_json(label_words),
                "cycle_order_checks": phase_checks,
                "cycle_order_failures": phase_failures,
            }
            candidates.append(candidate)
    candidates.sort(key=lambda c: (c["p"], c["L"], c["sequence_words"]))
    return {
        "rule": rule,
        "p_max": p_max,
        "L_max": L_max,
        "states_enumerated": states_enumerated,
        "cycles_seen": cycles_seen,
        "canonical_candidates": len(candidates),
        "pure_shift_candidates": sum(1 for c in candidates if c["pure_shift"]),
        "checks": checks,
        "failures": failures,
        "candidates": candidates,
    }


# ---------------------------------------------------------------------------
# 2. Background selection from bounded observations
# ---------------------------------------------------------------------------


def make_observation_ensemble(rule: int, caps: Dict[str, Any]) -> List[List[Tuple[int, int]]]:
    """Deterministic bounded spacetime observations on a declared ring."""
    n = caps["ring_width"]
    horizon = caps["horizon"]
    lo, hi = caps["window"]
    trials = caps["trials"]
    seed0 = caps["lcg_seed"]
    stride = caps["trial_stride"]
    if not (0 <= lo < hi <= horizon):
        raise ValueError("observation window must lie inside horizon")
    out: List[List[Tuple[int, int]]] = []
    for trial in range(trials):
        cur = ca.lcg_row_int(seed0 + trial * stride, n)
        rows: List[Tuple[int, int]] = []
        for t in range(horizon):
            if lo <= t < hi:
                rows.append((t, cur))
            cur = ca.ring_step_int(rule, n, cur)
        out.append(rows)
    return out


def fit_background_from_observations(
    rule: int,
    census: Dict[str, Any],
    caps: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Exact cell-agreement fit of every scoreable census candidate."""
    caps = dict(OBSERVATION_CAPS if caps is None else caps)
    n_obs = caps["ring_width"]
    horizon = caps["horizon"]
    lo, hi = caps["window"]
    trials = caps["trials"]
    rows_by_trial = make_observation_ensemble(rule, caps)
    cells_per_trial = n_obs * (hi - lo)
    total_cells = cells_per_trial * trials
    scores: List[Dict[str, Any]] = []
    unscoreable: List[Dict[str, Any]] = []
    checks = 0
    for cand in census["candidates"]:
        p = cand["p"]
        L = cand["L"]
        seq = cand["sequence_ints"]
        if n_obs % p != 0:
            unscoreable.append(
                {
                    "candidate_id": cand["candidate_id"],
                    "p": p,
                    "L": L,
                    "reason": f"minimal period {p} does not divide observation ring {n_obs}",
                }
            )
            continue
        agree_total = 0
        best_phases: List[Dict[str, int]] = []
        trial_fractions: List[str] = []
        for rows in rows_by_trial:
            ones = [[0] * L for _ in range(p)]
            tot = [[0] * L for _ in range(p)]
            for t, row in rows:
                r = t % L
                for i in range(n_obs):
                    u = i % p
                    tot[u][r] += 1
                    if (row >> i) & 1:
                        ones[u][r] += 1
            best = -1
            best_phi = 0
            best_sigma = 0
            for phi in range(L):
                for sigma in range(p):
                    cnt = 0
                    for u in range(p):
                        for r in range(L):
                            bit = (seq[(r + phi) % L] >> ((u - sigma) % p)) & 1
                            cnt += ones[u][r] if bit else (tot[u][r] - ones[u][r])
                    checks += 1
                    if cnt > best:
                        best = cnt
                        best_phi = phi
                        best_sigma = sigma
            agree_total += best
            best_phases.append({"phi": best_phi, "sigma": best_sigma, "agree_cells": best})
            trial_fractions.append(ca.rational_string(best, cells_per_trial))
        scores.append(
            {
                "candidate_id": cand["candidate_id"],
                "p": p,
                "L": L,
                "pure_shift": cand["pure_shift"],
                "s_raw": cand["s_raw"],
                "s_signed": cand["s_signed"],
                "sequence_words": cand["sequence_words"],
                "agree_cells": agree_total,
                "total_cells": total_cells,
                "agreement_fraction": ca.rational_string(agree_total, total_cells),
                "best_phases_by_trial": best_phases,
                "trial_agreement_fractions": trial_fractions,
            }
        )
    scores.sort(
        key=lambda s: (-s["agree_cells"], s["p"], s["L"], s["sequence_words"])
    )
    if not scores:
        raise RuntimeError("no scoreable background candidate on declared observation ring")
    selected_score = scores[0]
    selected_cand = next(
        c for c in census["candidates"] if c["candidate_id"] == selected_score["candidate_id"]
    )
    runner_up = scores[1] if len(scores) > 1 else None
    margin_cells = selected_score["agree_cells"] - (runner_up["agree_cells"] if runner_up else 0)
    return {
        "caps": caps,
        "observation_cells_per_trial": cells_per_trial,
        "observation_total_cells": total_cells,
        "scoreable_candidates": len(scores),
        "unscoreable_candidates": unscoreable,
        "score_checks": checks,
        "scores": scores,
        "selected_candidate_id": selected_score["candidate_id"],
        "selected_score": selected_score,
        "runner_up": runner_up,
        "dominance_margin_cells": margin_cells,
        "selected_background": selected_cand,
    }


# ---------------------------------------------------------------------------
# 3. Background trajectories and localized object discovery
# ---------------------------------------------------------------------------


def ring_width_for_background(background: Dict[str, Any], target: int) -> int:
    p = background["p"]
    periods = (target + p - 1) // p
    if periods < 2:
        periods = 2
    return p * periods


def background_ring_trajectory(
    background: Dict[str, Any], n: int, horizon: int, phase: int = 0
) -> List[int]:
    """Exact ``B_t = shift_{s t}(w)`` / temporal-cycle background on a ring."""
    p = background["p"]
    seq = background["sequence_ints"]
    L = background["L"]
    if n % p != 0:
        raise ValueError("ring width must be a multiple of background period")
    return [ca.periodic_ring_int(seq[(phase + t) % L], p, n) for t in range(horizon + 1)]


def background_bit_at(
    background: Dict[str, Any], t: int, absolute_cell: int, phase: int = 0
) -> int:
    p = background["p"]
    L = background["L"]
    seq = background["sequence_ints"]
    return (seq[(phase + t) % L] >> (absolute_cell % p)) & 1


def balanced_offsets(q: int, d: int) -> Tuple[int, ...]:
    """Canonical balanced schedule offsets ``c_r = floor(d*r/q)``."""
    return tuple((d * r) // q for r in range(q))


def balanced_window_for_supports(
    supports_abs: Sequence[Sequence[int]], q: int, d: int
) -> Dict[str, Any]:
    """Comoving balanced window containing supports at all ``q`` phases.

    ``supports_abs[r]`` are absolute ring positions of ``D_{t0+r}``.
    Returns offsets, increments, anchor, width and containment counts.
    """
    offsets = balanced_offsets(q, d)
    increments = tuple(offsets[r + 1] - offsets[r] for r in range(q - 1)) + (
        d - offsets[q - 1],
    )
    if sum(increments) != d:
        raise RuntimeError("balanced schedule does not sum to d")
    if any(not sup for sup in supports_abs):
        raise ValueError("empty support in species cycle")
    anchor = min(supports_abs[r][0] - offsets[r] for r in range(q))
    width = max(supports_abs[r][-1] - offsets[r] for r in range(q)) - anchor + 1
    exterior = 0
    for r in range(q):
        left = anchor + offsets[r]
        right = left + width - 1
        for cell in supports_abs[r]:
            if cell < left or cell > right:
                exterior += 1
    return {
        "schedule": "a_t = a_0 + floor(d*(t-t0)/q)",
        "offsets": list(offsets),
        "increments": list(increments),
        "anchor": int(anchor),
        "width": int(width),
        "exterior_defect_cells": exterior,
    }


def exact_min_window_width(
    supports_abs: Sequence[Sequence[int]],
    q: int,
    d: int,
    offset_bound: int,
) -> Dict[str, Any]:
    """Exact minimum moving-window width for schedules of period ``q``.

    For ``q <= 3`` the integer offset scan ``c_1..c_{q-1} in
    [-offset_bound, offset_bound]`` is exhaustive for every minimiser whose
    width is at most ``2*offset_bound`` (our declared span cap).  For ``q > 3``
    the canonical balanced schedule is scored and marked as an upper bound.
    """
    lo_hi = [(min(sup), max(sup)) for sup in supports_abs]
    if q == 1:
        width = lo_hi[0][1] - lo_hi[0][0] + 1
        return {
            "method": "exhaustive_q1_span",
            "min_width": width,
            "witness_offsets": [0],
            "witness_increments": [d],
            "bound": None,
        }
    if q == 2:
        B = offset_bound
        best = None
        best_c1 = None
        for c1 in range(-B, B + 1):
            lo = min(lo_hi[0][0], lo_hi[1][0] - c1)
            hi = max(lo_hi[0][1], lo_hi[1][1] - c1)
            w = hi - lo + 1
            if best is None or w < best:
                best = w
                best_c1 = c1
        assert best is not None and best_c1 is not None
        return {
            "method": "exhaustive_offset_scan",
            "min_width": best,
            "witness_offsets": [0, best_c1],
            "witness_increments": [best_c1, d - best_c1],
            "bound": B,
        }
    if q == 3:
        B = offset_bound
        best = None
        best_c = None
        for c1 in range(-B, B + 1):
            lo1 = lo_hi[1][0] - c1
            hi1 = lo_hi[1][1] - c1
            for c2 in range(-B, B + 1):
                lo = min(lo_hi[0][0], lo1, lo_hi[2][0] - c2)
                hi = max(lo_hi[0][1], hi1, lo_hi[2][1] - c2)
                w = hi - lo + 1
                if best is None or w < best:
                    best = w
                    best_c = (0, c1, c2)
        assert best is not None and best_c is not None
        c1, c2 = best_c[1], best_c[2]
        return {
            "method": "exhaustive_offset_scan",
            "min_width": best,
            "witness_offsets": list(best_c),
            "witness_increments": [c1, c2 - c1, d - c2],
            "bound": B,
        }
    # q > 3: canonical balanced schedule upper bound (not exhaustive).
    info = balanced_window_for_supports(supports_abs, q, d)
    return {
        "method": "balanced_schedule_upper_bound",
        "min_width": info["width"],
        "witness_offsets": info["offsets"],
        "witness_increments": info["increments"],
        "bound": None,
    }


def _minimal_window_period(
    stream: Sequence[str], max_period: int
) -> Optional[int]:
    """Smallest bounded period ``p`` of a word stream (deterministic check)."""
    n = len(stream)
    for p in range(1, min(max_period, n - 1) + 1):
        if all(stream[i] == stream[i % p] for i in range(p, n)):
            return p
    return None


def _canonical_cycle_rotation(cycle_words: Sequence[str]) -> Tuple[str, ...]:
    if not cycle_words:
        return ()
    L = len(cycle_words)
    return min(tuple(cycle_words[r:] + cycle_words[:r]) for r in range(L))


def discover_objects(
    rule: int,
    background: Dict[str, Any],
    caps: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Bounded exhaustive localized moving-defect discovery on a ring."""
    caps = dict(OBJECT_CAPS if caps is None else caps)
    p = background["p"]
    L = background["L"]
    seq = background["sequence_ints"]
    n = ring_width_for_background(background, caps["target_ring_width"])
    center = (n // 2 // p) * p
    seed_len_max = caps["seed_len_max"]
    horizon = caps["horizon"]
    span_max = caps["span_max"]
    q_max = caps["q_max"]
    max_onset = caps["max_onset"]
    min_checks = caps["min_rigidity_checks"]
    win_period_max = caps["window_period_max"]

    bases = [ca.periodic_ring_int(seq[t % L], p, n) for t in range(horizon + 1)]
    base0 = bases[0]

    species: Dict[Tuple, Dict[str, Any]] = {}
    tested = 0
    accepted = 0
    reason_counts: Counter = Counter()
    rigidity_comparisons = 0
    rigidity_mismatches = 0
    accepted_translation_checks = 0
    accepted_translation_failures = 0
    localization_checks = 0
    localization_failures = 0
    empty_defect_hits = 0
    span_violations = 0

    for length in range(1, seed_len_max + 1):
        for offset in range(p):
            pos = center + offset
            mask = ((1 << length) - 1) << pos
            bg_block = (base0 >> pos) & ((1 << length) - 1)
            for bits in range(1 << length):
                if bits == bg_block:
                    continue
                tested += 1
                init = (base0 & ~mask) | (bits << pos)
                xs = [init]
                for _ in range(horizon):
                    xs.append(ca.ring_step_int(rule, n, xs[-1]))
                defects = [xs[t] ^ bases[t] for t in range(horizon + 1)]
                first = [
                    (d & -d).bit_length() - 1 if d else -1 for d in defects
                ]
                last = [d.bit_length() - 1 if d else -1 for d in defects]
                pop = [d.bit_count() for d in defects]

                hit: Optional[Tuple[int, int, int]] = None
                seen_empty = any(d == 0 for d in defects)
                seen_span = False
                for t in range(horizon + 1):
                    if defects[t] == 0:
                        continue
                    if (
                        last[t] - first[t] + 1 > span_max
                        or first[t] == 0
                        or last[t] == n - 1
                    ):
                        seen_span = True
                if seen_empty:
                    empty_defect_hits += 1
                if seen_span:
                    span_violations += 1

                t0_hi = min(max_onset, horizon - min_checks)
                for t0 in range(0, t0_hi + 1):
                    local_ok = True
                    for t in range(t0, horizon + 1):
                        if defects[t] == 0:
                            local_ok = False
                            break
                        if (
                            last[t] - first[t] + 1 > span_max
                            or first[t] == 0
                            or last[t] == n - 1
                        ):
                            local_ok = False
                            break
                    if not local_ok:
                        continue
                    q_hi = min(q_max, horizon - t0 - min_checks + 1)
                    for q in range(1, q_hi + 1):
                        if defects[t0 + q] == 0:
                            continue
                        if pop[t0 + q] != pop[t0]:
                            continue
                        d = first[t0 + q] - first[t0]
                        if abs(d) > q:
                            continue
                        ok = True
                        for t in range(t0, horizon - q + 1):
                            rigidity_comparisons += 1
                            if ca.shift_int(defects[t], d, n) != defects[t + q]:
                                rigidity_mismatches += 1
                                ok = False
                                break
                        if ok:
                            hit = (t0, q, d)
                            break
                    if hit is not None:
                        break

                if hit is None:
                    if seen_empty:
                        reason_counts["defect_empty_or_annihilated"] += 1
                    elif seen_span:
                        reason_counts["localization_violation_span_or_boundary"] += 1
                    else:
                        reason_counts["no_rigid_translation_within_caps"] += 1
                    continue

                accepted += 1
                t0, q, d = hit
                # Accepted rigidity verification over the full remaining horizon.
                for t in range(t0, horizon - q + 1):
                    accepted_translation_checks += 1
                    if ca.shift_int(defects[t], d, n) != defects[t + q]:
                        accepted_translation_failures += 1
                supports_abs = [
                    ca.support_offsets(defects[t0 + r]) for r in range(q)
                ]
                win = balanced_window_for_supports(supports_abs, q, d)
                # Localization certificate over the full remaining horizon using
                # the periodic balanced schedule anchored at phase 0.
                a0 = win["anchor"]
                w_bal = win["width"]
                exterior_total = 0
                loc_fail = 0
                for t in range(t0, horizon + 1):
                    tau = t - t0
                    a_t = a0 + (d * tau) // q
                    localization_checks += 1
                    for cell in ca.support_offsets(defects[t]):
                        if not (a_t <= cell <= a_t + w_bal - 1):
                            exterior_total += 1
                            loc_fail = 1
                localization_failures += loc_fail
                # Comoving balanced window stream and minimal bounded period.
                words: List[str] = []
                for t in range(t0, horizon + 1):
                    tau = t - t0
                    a_t = a0 + (d * tau) // q
                    words.append(
                        "".join(
                            str((xs[t] >> ((a_t + j) % n)) & 1)
                            for j in range(w_bal)
                        )
                    )
                q_win = _minimal_window_period(words, win_period_max)
                if q_win is not None:
                    cycle_win = _canonical_cycle_rotation(words[:q_win])
                else:
                    cycle_win = None
                norm_shapes = []
                for r in range(q):
                    sup = supports_abs[r]
                    lo = sup[0]
                    norm_shapes.append(tuple(x - lo for x in sup))
                norm_tuple = tuple(norm_shapes)
                rotations = [norm_tuple[r:] + norm_tuple[:r] for r in range(q)]
                canon_shape = min(rotations)
                if cycle_win is not None:
                    key = (q, d, canon_shape, w_bal, q_win, cycle_win)
                else:
                    key = (q, d, canon_shape, w_bal, None, None)
                if key not in species:
                    species[key] = {
                        "key": {
                            "q": q,
                            "d": d,
                            "canonical_shape_cycle": [list(sh) for sh in canon_shape],
                            "balanced_window_width": w_bal,
                            "window_word_minimal_period": q_win,
                            "canonical_window_word_cycle": list(cycle_win)
                            if cycle_win is not None
                            else None,
                        },
                        "occurrence_count": 0,
                        "occurrences": [],
                        "first_hit": {
                            "seed_len": length,
                            "seed_offset": offset,
                            "seed_pos_absolute": pos,
                            "seed_word": ca.int_to_word(bits, length),
                            "seed_bits_int": bits,
                            "t0": t0,
                            "q": q,
                            "d": d,
                        },
                        "defect_sizes_by_phase": [pop[t0 + r] for r in range(q)],
                        "defect_spans_by_phase": [
                            last[t0 + r] - first[t0 + r] + 1 for r in range(q)
                        ],
                        "exterior_defect_cells_over_horizon": exterior_total,
                    }
                species[key]["occurrence_count"] += 1
                species[key]["occurrences"].append(
                    {
                        "seed_len": length,
                        "seed_offset": offset,
                        "seed_bits_int": bits,
                        "t0": t0,
                    }
                )

    species_rows: List[Dict[str, Any]] = []
    for key, info in species.items():
        q, d, canon_shape, w_bal, q_win, cycle_win = key
        row = {
            "q": q,
            "d": d,
            "lab_velocity": ca.rational_string(d, q),
            "lab_velocity_parts": ca.rational_parts(d, q),
            "canonical_shape_cycle": [list(sh) for sh in canon_shape],
            "balanced_window_width": w_bal,
            "window_word_minimal_period": q_win,
            "canonical_window_word_cycle": list(cycle_win)
            if cycle_win is not None
            else None,
            "defect_sizes_by_phase": info["defect_sizes_by_phase"],
            "defect_spans_by_phase": info["defect_spans_by_phase"],
            "occurrence_count": info["occurrence_count"],
            "occurrences": info["occurrences"],
            "first_hit": info["first_hit"],
            "exterior_defect_cells_over_horizon": info[
                "exterior_defect_cells_over_horizon"
            ],
            "phase_locked": (
                ((d - background["s_raw"] * q) % p == 0)
                if background["pure_shift"]
                else None
            ),
        }
        species_rows.append(row)
    # Deterministic ranking used for canonical selection:
    # smallest balanced window width, total defect cells, q, |d|, most
    # occurrences, preferred positive displacement, canonical shape, window cycle.
    species_rows.sort(
        key=lambda r: (
            r["balanced_window_width"],
            sum(r["defect_sizes_by_phase"]),
            r["q"],
            abs(r["d"]),
            -r["occurrence_count"],
            -r["d"],
            str(r["canonical_shape_cycle"]),
            str(r["canonical_window_word_cycle"]),
        )
    )
    for idx, row in enumerate(species_rows):
        row["species_rank"] = idx
    return {
        "rule": rule,
        "background": {
            "candidate_id": background.get("candidate_id"),
            "p": p,
            "L": L,
            "pure_shift": background["pure_shift"],
            "s_raw": background["s_raw"],
            "s_signed": background["s_signed"],
            "sequence_words": background["sequence_words"],
        },
        "caps": {
            **caps,
            "ring_width": n,
            "seed_center": center,
        },
        "seeds_tested": tested,
        "seeds_accepted": accepted,
        "seeds_rejected": tested - accepted,
        "rejection_reasons": dict(reason_counts),
        "seeds_with_empty_defect_somewhere": empty_defect_hits,
        "seeds_with_span_or_boundary_violation": span_violations,
        "rigidity_search_comparisons": rigidity_comparisons,
        "rigidity_search_mismatches": rigidity_mismatches,
        "accepted_translation_checks": accepted_translation_checks,
        "accepted_translation_failures": accepted_translation_failures,
        "localization_certificate_checks": localization_checks,
        "localization_certificate_failures": localization_failures,
        "species_count": len(species_rows),
        "species": species_rows,
    }


# ---------------------------------------------------------------------------
# 4. Naive window-rigidity control (rigidity without localization)
# ---------------------------------------------------------------------------


def naive_rigid_window_scan(
    rule: int,
    background: Dict[str, Any],
    seed: Dict[str, int],
    caps: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Scan moving windows for periodic window words only (no containment).

    This is the deliberately naive detector used to expose light-cone false
    positives (e.g. Rule 90 edge rays).  It declares an exact window schedule
    ``W_t = [a + v t, a + v t + w - 1]`` and accepts when the window word
    stream has a bounded period ``<= max_window_period`` and contains at least
    one defect cell at some time.
    """
    caps = dict(
        {
            "target_ring_width": 168,
            "seed_len_max": 1,
            "horizon": 20,
            "widths": [1, 2, 3, 4],
            "velocities": [-1, 0, 1],
            "anchor_offsets": list(range(-6, 7)),
            "max_window_period": 4,
            "span_max": 24,
        }
        if caps is None
        else caps
    )
    p = background["p"]
    L = background["L"]
    seq = background["sequence_ints"]
    n = ring_width_for_background(background, caps["target_ring_width"])
    center = (n // 2 // p) * p
    horizon = caps["horizon"]
    bases = [ca.periodic_ring_int(seq[t % L], p, n) for t in range(horizon + 1)]
    base0 = bases[0]
    length = seed["seed_len"]
    pos = center + seed["seed_offset"]
    mask = ((1 << length) - 1) << pos
    init = (base0 & ~mask) | (seed["seed_bits_int"] << pos)
    xs = [init]
    for _ in range(horizon):
        xs.append(ca.ring_step_int(rule, n, xs[-1]))
    defects = [xs[t] ^ bases[t] for t in range(horizon + 1)]
    accepted: List[Dict[str, Any]] = []
    tested = 0
    for w in caps["widths"]:
        for v in caps["velocities"]:
            for a_rel in caps["anchor_offsets"]:
                a0 = center + a_rel
                tested += 1
                words: List[str] = []
                max_span = 0
                exterior_total = 0
                for t in range(horizon + 1):
                    a_t = a0 + v * t
                    word = "".join(
                        str((xs[t] >> ((a_t + j) % n)) & 1) for j in range(w)
                    )
                    words.append(word)
                    defect_cells = ca.support_offsets(defects[t]) if defects[t] else ()
                    if defect_cells:
                        max_span = max(max_span, defect_cells[-1] - defect_cells[0] + 1)
                        for c in defect_cells:
                            if not (a_t <= c <= a_t + w - 1):
                                exterior_total += 1
                period = _minimal_window_period(words, caps["max_window_period"])
                if period is None:
                    continue
                # Require the window to see at least one defect cell at some time.
                contains_defect = False
                for t in range(horizon + 1):
                    a_t = a0 + v * t
                    defect_cells = ca.support_offsets(defects[t]) if defects[t] else ()
                    if any(a_t <= c <= a_t + w - 1 for c in defect_cells):
                        contains_defect = True
                        break
                if not contains_defect:
                    continue
                accepted.append(
                    {
                        "width": w,
                        "velocity": v,
                        "anchor_offset_from_center": a_rel,
                        "window_word_period": period,
                        "window_word_cycle": list(_canonical_cycle_rotation(words[:period])),
                        "exterior_defect_cells_total": exterior_total,
                        "max_defect_span": max_span,
                        "localized_support_containment_holds": (
                            exterior_total == 0 and max_span <= caps["span_max"]
                        ),
                    }
                )
    localized_ok = [
        a for a in accepted if a["localized_support_containment_holds"]
    ]
    return {
        "rule": rule,
        "background": {"p": p, "L": L, "sequence_words": background["sequence_words"]},
        "seed": dict(seed),
        "caps": caps,
        "windows_tested": tested,
        "naive_accepted_count": len(accepted),
        "accepted": accepted,
        "naive_accepted_with_localization": len(localized_ok),
    }
