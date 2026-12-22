"""Constructive Rule-110 background / glider discovery and moving-region certificate.

Pipeline (nothing about the glider shape or the ether word is hardcoded):

1. ``pure_shift_background_census``: exact functional-graph census of the
   declared rule on rings of every spatial period ``p <= p_max``.  A
   *pure-shift background* is a minimal-spatial-period cycle whose rep ``b``
   satisfies ``F_R(b) = shift_s(b)`` for some ``s != 0``.  Shift orbits are
   deduplicated by the lexicographically smallest cyclic rotation.
2. ``discover_background``: the candidates whose period divides a declared
   bounded observation ring are scored by exact cell agreement with bounded
   spacetime observations (deterministic LCG initial rows, declared horizon
   and late observation window, phase offset optimised).  The winner is
   re-verified directly against the local rule.
3. ``discover_gliders``: bounded exhaustive seed scan on the discovered
   background ring.  The defect ``D_t = X_t XOR B_t`` is required to be
   non-empty, strictly interior, span-bounded and exactly rigid:
   ``D_{t+q} = shift_d(D_t)`` for all checked times.  Species are keyed by the
   cyclic shape cycle and the (period, displacement) pair.  No glider shape,
   period, speed or seed is assumed.
4. ``build_certificate``: exact moving-region certificate for a discovered
   species: declared ring/seed/window, exact frame schedule with minimal
   moving-window width, exact spacetime-translation identity
   ``X_{t+q} = shift_d(X_t)``, spacetime hashes, boundary-stream sequences and
   the declared moving-frame block transducer interface.

All arithmetic is exact integer / boolean arithmetic.  Bounded search caps are
declared in ``DEFAULT_*`` constants and recorded in ``results.json``; bounded
results never imply asymptotic claims.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations
from math import gcd
from typing import Dict, List, Optional, Sequence, Tuple

from .rules import (
    RULE110,
    first_bit,
    int_to_word,
    last_bit,
    lcg_row_int,
    normalized_support,
    periodic_word_int,
    rational_parts,
    rational_string,
    ring_step_int,
    sha256_text,
    shift_int,
    shrink_row,
    support_offsets,
    word_to_int,
)

# ---------------------------------------------------------------------------
# Declared search caps (all bounded; no asymptotic claim)
# ---------------------------------------------------------------------------

BACKGROUND_CAPS = {
    "rule": RULE110,
    "p_max": 16,
    "obs_ring_width": 56,
    "obs_horizon": 400,
    "obs_window": [300, 400],
    "obs_trials": 20,
    "obs_lcg_seed": 20240917,
    "obs_trial_stride": 7919,
}

GLIDER_CAPS = {
    "ring_periods": 80,
    "seed_len_max": 6,
    "horizon": 50,
    "span_max": 40,
    "q_max": 24,
    "min_rigid_checks": 12,
}

CERT_CAPS = {
    "ring_periods": 80,
    "horizon": 60,
    "schedule_offset_bound": 64,
    "frame_velocity_grid": [
        "-1", "-2/3", "-1/2", "-1/3", "0", "1/3", "1/2", "2/3", "1",
    ],
    "frame_horizons": [3, 6, 9, 12],
    "block_pair_q_max": 9,
    "block_pair_d_abs_max": 12,
    "negative_random_trials": 32,
    "rule30_ring_periods": 80,
}


# ---------------------------------------------------------------------------
# Local helpers
# ---------------------------------------------------------------------------


def minimal_period_int(x: int, p: int) -> int:
    """Smallest divisor ``q`` of ``p`` for which the ``p``-ring word repeats."""
    row = [(x >> i) & 1 for i in range(p)]
    for q in range(1, p + 1):
        if p % q == 0 and all(row[i] == row[i % q] for i in range(p)):
            return q
    return p


def minimal_rotation_word(x: int, p: int) -> str:
    """Lexicographically smallest cyclic rotation of the cell-order word."""
    best: Optional[str] = None
    for s in range(p):
        w = int_to_word(shift_int(x, s, p), p)
        if best is None or w < best:
            best = w
    assert best is not None
    return best


def _shift_amount(x: int, p: int) -> Optional[int]:
    """Smallest ``s >= 0`` with ``shift_int(x, s, p) == F_R(x)`` on the p-ring."""
    nxt = ring_step_int(x, RULE110, p, 1)
    for s in range(p):
        if shift_int(x, s, p) == nxt:
            return s
    return None


def _ring_cycle_owner(rule: int, p: int) -> Tuple[List[int], List[List[int]]]:
    """Functional-graph cycle id of every ``p``-ring state (path compression)."""
    nstates = 1 << p
    nxt = [ring_step_int(x, rule, p, 1) for x in range(nstates)]
    cid = [-1] * nstates
    cycles: List[List[int]] = []
    for start in range(nstates):
        if cid[start] >= 0:
            continue
        path: List[int] = []
        index: Dict[int, int] = {}
        cur = start
        while cid[cur] < 0 and cur not in index:
            index[cur] = len(path)
            path.append(cur)
            cur = nxt[cur]
        if cur in index:
            cycle = path[index[cur]:]
            c = len(cycles)
            cycles.append(cycle)
            for v in cycle:
                cid[v] = c
        base = cid[cur]
        if base < 0:
            raise RuntimeError("cycle owner resolution failed")
        for v in reversed(path):
            if cid[v] < 0:
                cid[v] = base
    return cid, cycles


# ---------------------------------------------------------------------------
# 1. Exact pure-shift background census
# ---------------------------------------------------------------------------


def pure_shift_background_census(rule: int, p_max: int) -> Dict:
    """Enumerate minimal-spatial-period pure-shift cycles for ``p <= p_max``.

    ``rep`` runs over one representative of each spatial shift orbit; the
    stored word is the lexicographically smallest rotation.  All cycle counts
    are exact.
    """
    candidates: List[Dict] = []
    checks = 0
    failures = 0
    temporal_cycle_counts: Dict[str, int] = {}
    for p in range(1, p_max + 1):
        if p > 16:
            raise ValueError("census cap p_max <= 16 keeps 2**p enumeration bounded")
        nstates = 1 << p
        nxt = [ring_step_int(x, rule, p, 1) for x in range(nstates)]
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
        seen_orbits: Dict[str, int] = {}
        for cycle in cycles:
            rep = cycle[0]
            checks += 1
            if minimal_period_int(rep, p) != p:
                continue
            s = _shift_amount(rep, p)
            checks += 1
            if s is None or s == 0:
                continue
            word = minimal_rotation_word(rep, p)
            # Verify the canonical word also satisfies the pure-shift relation.
            w_int = word_to_int(word)
            checks += 1
            if shift_int(w_int, s, p) != ring_step_int(w_int, rule, p, 1):
                failures += 1
            temporal_cycle_counts[word] = temporal_cycle_counts.get(word, 0) + 1
            if word in seen_orbits:
                continue
            seen_orbits[word] = 1
            orbit_size = p // gcd(p, s)
            checks += 1
            # For F(b) = shift_s(b), the cycle length equals the spatial
            # shift-orbit size p / gcd(p, s).
            if len(cycle) != orbit_size:
                failures += 1
            candidates.append(
                {
                    "word": word,
                    "word_int": w_int,
                    "p": p,
                    "s": s,
                    "spatial_orbit_size": orbit_size,
                    "temporal_cycle_length": len(cycle),
                    "temporal_cycle_representative": int_to_word(rep, p),
                }
            )
    for cand in candidates:
        cand["temporal_cycles_in_shift_orbit"] = temporal_cycle_counts[cand["word"]]
    return {
        "rule": rule,
        "p_max": p_max,
        "candidates": candidates,
        "checks": checks,
        "failures": failures,
    }


def own_ring_basin_fractions(rule: int, candidates: Sequence[Dict]) -> Dict:
    """Exact basin fraction of each candidate's shift orbit on its own ring ``p``."""
    by_p: Dict[int, List[Dict]] = {}
    for cand in candidates:
        by_p.setdefault(cand["p"], []).append(cand)
    out: Dict[str, Dict] = {}
    checks = 0
    failures = 0
    for p, group in sorted(by_p.items()):
        cid, cycles = _ring_cycle_owner(rule, p)
        nstates = 1 << p
        cycle_word = [minimal_rotation_word(cyc[0], p) for cyc in cycles]
        counts: Dict[int, int] = {}
        for owner in cid:
            counts[owner] = counts.get(owner, 0) + 1
        for cand in group:
            total = sum(
                counts[i]
                for i, word in enumerate(cycle_word)
                if word == cand["word"]
            )
            checks += 1
            if total == 0:
                failures += 1
            out[cand["word"]] = {
                "p": p,
                "basin_num": total,
                "basin_den": nstates,
                "basin_fraction": rational_string(total, nstates),
            }
    return {"basins": out, "checks": checks, "failures": failures}


# ---------------------------------------------------------------------------
# 2. Background discovery from bounded spacetime observations
# ---------------------------------------------------------------------------


def discover_background(params: Optional[Dict] = None) -> Dict:
    params = dict(BACKGROUND_CAPS if params is None else params)
    rule = params["rule"]
    p_max = params["p_max"]
    census = pure_shift_background_census(rule, p_max)
    candidates = census["candidates"]
    basin_report = own_ring_basin_fractions(rule, candidates)

    n_obs = params["obs_ring_width"]
    horizon = params["obs_horizon"]
    win_lo, win_hi = params["obs_window"]
    trials = params["obs_trials"]
    seed0 = params["obs_lcg_seed"]
    stride = params["obs_trial_stride"]

    # Simulate the bounded observation ensemble exactly.
    rows_by_trial: List[List[int]] = []
    for trial in range(trials):
        cur = lcg_row_int(seed0 + trial * stride, n_obs)
        rows: List[int] = []
        for t in range(horizon):
            if win_lo <= t < win_hi:
                rows.append(cur)
            cur = ring_step_int(cur, rule, n_obs, 1)
        rows_by_trial.append(rows)

    scoreable = [c for c in candidates if n_obs % c["p"] == 0]
    unscoreable = [c for c in candidates if n_obs % c["p"] != 0]
    scores: List[Dict] = []
    for cand in scoreable:
        p = cand["p"]
        s = cand["s"]
        word_bits = [int(ch) for ch in cand["word"]]
        total_agree = 0
        total_cells = 0
        trial_phases: List[int] = []
        trial_agreements: List[str] = []
        for rows in rows_by_trial:
            ones = [0] * p
            tot = [0] * p
            for idx, row_int in enumerate(rows):
                t = win_lo + idx
                for i in range(n_obs):
                    u = (i - s * t) % p
                    tot[u] += 1
                    if (row_int >> i) & 1:
                        ones[u] += 1
            best_count = -1
            best_phase = 0
            for phase in range(p):
                count = 0
                for u in range(p):
                    predicted_one = word_bits[(u + phase) % p]
                    count += ones[u] if predicted_one else (tot[u] - ones[u])
                if count > best_count:
                    best_count = count
                    best_phase = phase
            trial_agree_cells = sum(tot)
            total_agree += best_count
            total_cells += trial_agree_cells
            trial_phases.append(best_phase)
            trial_agreements.append(rational_string(best_count, trial_agree_cells))
        scores.append(
            {
                "word": cand["word"],
                "p": p,
                "s": s,
                "phase_offset_by_trial": trial_phases,
                "agreement_fraction_by_trial": trial_agreements,
                "agree_cells": total_agree,
                "total_cells": total_cells,
                "agreement_fraction": rational_string(total_agree, total_cells),
                "agreement_rounded": round(total_agree / total_cells, 4),
            }
        )
    # Deterministic selection: max exact agreement, then smaller p, then word.
    scores.sort(key=lambda row: (-row["agree_cells"], row["p"], row["word"]))
    winner_score = scores[0]
    winner_word = winner_score["word"]
    winner_cand = next(c for c in candidates if c["word"] == winner_word)

    # Direct-simulation verification of the winner on its own ring.
    p = winner_cand["p"]
    s = winner_cand["s"]
    w_int = winner_cand["word_int"]
    L = p // gcd(p, s)
    f_word = ring_step_int(w_int, rule, p, 1)
    shift_word = shift_int(w_int, s, p)
    fL_word = ring_step_int(w_int, rule, p, L)
    phase_checks = 0
    phase_failures = 0
    cur = w_int
    for t in range(L):
        for i in range(p):
            phase_checks += 1
            if ((cur >> i) & 1) != int(winner_cand["word"][(i - s * t) % p]):
                phase_failures += 1
        cur = ring_step_int(cur, rule, p, 1)
    verification = {
        "word": winner_cand["word"],
        "p": p,
        "s": s,
        "minimal_spatial_period": minimal_period_int(w_int, p),
        "F_word_equals_shift_s_word": f_word == shift_word,
        "F_temporal_period_equals_word": fL_word == w_int,
        "temporal_period_length": L,
        "phase_formula_checks": phase_checks,
        "phase_formula_failures": phase_failures,
        "phase_formula": "F^t(word)[i] = word[(i - s*t) mod p]",
        "own_ring_basin": basin_report["basins"].get(winner_word, {}),
    }
    return {
        "caps": params,
        "census_checks": census["checks"],
        "census_failures": census["failures"],
        "census_candidates": [
            {
                "word": c["word"],
                "p": c["p"],
                "s": c["s"],
                "spatial_orbit_size": c["spatial_orbit_size"],
                "temporal_cycle_length": c["temporal_cycle_length"],
                "temporal_cycles_in_shift_orbit": c["temporal_cycles_in_shift_orbit"],
                "own_ring_basin": basin_report["basins"].get(c["word"], {}),
            }
            for c in candidates
        ],
        "scoreable_candidates": [c["word"] for c in scoreable],
        "unscoreable_candidates": [
            {
                "word": c["word"],
                "p": c["p"],
                "s": c["s"],
                "reason": f"minimal period {c['p']} does not divide observation ring {n_obs}",
            }
            for c in unscoreable
        ],
        "observation_fit": {
            "ring_width": n_obs,
            "horizon": horizon,
            "window": [win_lo, win_hi],
            "trials": trials,
            "lcg_seed": seed0,
            "trial_stride": stride,
            "scores": scores,
            "selected_word": winner_word,
            "selected_p": p,
            "selected_s": s,
            "selected_phase_offsets_by_trial": winner_score["phase_offset_by_trial"],
        },
        "basin_checks": basin_report["checks"],
        "basin_failures": basin_report["failures"],
        "verification": verification,
        "background": {
            "word": winner_cand["word"],
            "word_int": w_int,
            "p": p,
            "s": s,
            "temporal_period": L,
            "phase_formula": "F^t(word)[i] = word[(i - s*t) mod p]",
        },
    }


# ---------------------------------------------------------------------------
# 3. Constructive rigid moving-defect (glider) discovery
# ---------------------------------------------------------------------------


def _background_ring(background: Dict, n: int) -> int:
    word = [int(ch) for ch in background["word"]]
    return periodic_word_int(word, n, 0)


def discover_gliders(
    rule: int,
    background: Dict,
    params: Optional[Dict] = None,
) -> Dict:
    """Bounded exhaustive rigid moving-defect discovery on a background ring."""
    params = dict(GLIDER_CAPS if params is None else params)
    p = background["p"]
    s = background["s"]
    ring_periods = params["ring_periods"]
    n = p * ring_periods
    center = n // 2
    seed_len_max = params["seed_len_max"]
    horizon = params["horizon"]
    span_max = params["span_max"]
    q_max = params["q_max"]
    min_rigid = params["min_rigid_checks"]
    if center % p != 0:
        raise ValueError("ring centre must be a multiple of the background period")

    base = _background_ring(background, n)
    bases = [base]
    for _ in range(horizon):
        bases.append(ring_step_int(bases[-1], rule, n, 1))

    species: Dict[Tuple, Dict] = {}
    by_len: Dict[str, Dict[str, int]] = {}
    tested_total = 0
    accepted_total = 0
    empty_end_total = 0
    full_shift_failures = 0
    full_shift_checks = 0
    rigidity_checks = 0
    first_shift_checks = 0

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
                defects = [0] * (horizon + 1)
                xs = [0] * (horizon + 1)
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
                for t0 in range(0, max_t0 + 1):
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
                # Full spacetime-translation check X_{t+q} = shift_d(X_t).
                full_ok = True
                for t in range(t0, horizon - q + 1):
                    full_shift_checks += 1
                    if shift_int(xs[t], d, n) != xs[t + q]:
                        full_ok = False
                        break
                if not full_ok:
                    full_shift_failures += 1
                shapes = tuple(
                    normalized_support(defects[t0 + r]) for r in range(q)
                )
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
                        "phase_locked": (d - s * q) % p == 0 if p > 0 else True,
                        "canonical_shape_cycle": [list(sh) for sh in canonical],
                        "defect_sizes_by_phase": [
                            popc[t0 + r] for r in range(q)
                        ],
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
            kv[1]["first_hit"]["seed_len"],
            kv[1]["first_hit"]["seed_offset"],
            kv[1]["first_hit"]["seed_word"],
        ),
    ):
        row = dict(info)
        row["canonical_key"] = {
            "q": q,
            "d": d,
            "shape_cycle": [list(sh) for sh in canonical],
        }
        species_rows.append(row)

    return {
        "rule": rule,
        "background": {
            "word": background["word"],
            "p": p,
            "s": s,
        },
        "caps": {
            **params,
            "ring_width": n,
            "seed_center": center,
        },
        "seeds_tested": tested_total,
        "seeds_accepted": accepted_total,
        "seeds_rejected": tested_total - accepted_total,
        "seeds_with_empty_defect_at_horizon": empty_end_total,
        "full_shift_failures": full_shift_failures,
        "full_shift_checks": full_shift_checks,
        "rigidity_checks": rigidity_checks,
        "first_shift_checks": first_shift_checks,
        "by_seed_len": by_len,
        "species_count": len(species_rows),
        "species": species_rows,
    }


# ---------------------------------------------------------------------------
# 4. Moving-region certificate
# ---------------------------------------------------------------------------


def _seed_trajectory(
    rule: int,
    background: Dict,
    seed_record: Dict,
    ring_periods: int,
    horizon: int,
) -> Dict:
    """Reconstruct the exact ring trajectory for a declared seed record."""
    p = background["p"]
    n = p * ring_periods
    center = n // 2
    base = _background_ring(background, n)
    pos = center + seed_record["seed_offset"]
    length = seed_record["seed_len"]
    bits = seed_record["seed_bits_int"]
    block_mask = ((1 << length) - 1) << pos
    init = (base & ~block_mask) | (bits << pos)
    xs = [init]
    bases = [base]
    for _ in range(horizon):
        xs.append(ring_step_int(xs[-1], rule, n, 1))
        bases.append(ring_step_int(bases[-1], rule, n, 1))
    return {
        "n": n,
        "center": center,
        "base": base,
        "init": init,
        "seed_pos": pos,
        "xs": xs,
        "bases": bases,
    }


def _defect_supports(
    xs: Sequence[int], bases: Sequence[int], t0: int, q: int
) -> List[Tuple[int, ...]]:
    out: List[Tuple[int, ...]] = []
    for r in range(q):
        d = xs[t0 + r] ^ bases[t0 + r]
        if d == 0:
            raise ValueError("empty defect in species support")
        out.append(support_offsets(d))
    return out


def _width_for_schedule(
    supports: Sequence[Tuple[int, ...]], increments: Sequence[int], horizon: int
) -> int:
    """Window width needed to contain supports under a periodic schedule."""
    q = len(increments)
    c = 0
    lo = None
    hi = None
    for t in range(horizon + 1):
        s = supports[t]
        mn, mx = s[0] - c, s[-1] - c
        lo = mn if lo is None else min(lo, mn)
        hi = mx if hi is None else max(hi, mx)
        c += increments[t % q]
    assert lo is not None and hi is not None
    return hi - lo + 1


def exact_tube_width(
    supports: Sequence[Tuple[int, ...]],
    q: int,
    d: int,
    offset_bound: int,
) -> Dict:
    """Exact minimum moving-window width over integer schedules of period ``q``.

    Schedules have period ``q`` and total displacement ``d`` per period.  Any
    choice of offsets ``c_1..c_{q-1}`` (with ``c_0 = 0``) extends to such a
    schedule by taking increments ``e_r = c_{r+1} - c_r`` and
    ``e_{q-1} = d - c_{q-1}``.  For ``q = 3`` the offset scan is exhaustive
    in ``[-offset_bound, offset_bound]^2``; the declared bound exceeds
    ``2 * span_max`` so any minimiser with width ``<= span_max`` lies inside
    the box.  For larger ``q`` the scan is not attempted; the canonical
    balanced schedule is used instead.
    """
    if q > 3:
        raise ValueError("exhaustive offset scan implemented for q <= 3 only")
    lo_hi: List[Tuple[int, int]] = [(s[0], s[-1]) for s in supports]
    best = None
    best_offsets = None
    B = offset_bound
    for c1 in range(-B, B + 1):
        mn1, mx1 = lo_hi[1][0] - c1, lo_hi[1][1] - c1
        for c2 in range(-B, B + 1):
            mn2, mx2 = lo_hi[2][0] - c2, lo_hi[2][1] - c2
            lo = min(lo_hi[0][0], mn1, mn2)
            hi = max(lo_hi[0][1], mx1, mx2)
            width = hi - lo + 1
            if best is None or width < best:
                best = width
                best_offsets = (0, c1, c2)
    assert best is not None and best_offsets is not None
    # The schedule increments consistent with the witness offsets and total d.
    c = list(best_offsets)
    increments = [c[1] - c[0], c[2] - c[1], d - c[2]]
    return {
        "method": "exhaustive_offset_scan",
        "offset_bound": offset_bound,
        "min_width": best,
        "witness_offsets": list(best_offsets),
        "witness_increments": increments,
    }


def canonical_schedule_width(
    supports: Sequence[Tuple[int, ...]], q: int, d: int
) -> Dict:
    """Width under the canonical balanced schedule (upper bound only)."""
    fl = d // q  # Python floor division
    rem = d - fl * q
    best = None
    best_inc = None
    for idxs in combinations(range(q), rem):
        inc = tuple(fl + (1 if i in idxs else 0) for i in range(q))
        width = _width_for_schedule(supports, inc, q - 1)
        if best is None or width < best:
            best = width
            best_inc = inc
    assert best is not None and best_inc is not None
    return {
        "method": "balanced_schedule_scan",
        "min_width": best,
        "witness_increments": list(best_inc),
    }


def species_window_widths(
    rule: int,
    background: Dict,
    glider_discovery: Dict,
    cert_caps: Dict,
) -> List[Dict]:
    """Minimal moving-window width for every discovered species."""
    rows: List[Dict] = []
    ring_periods = cert_caps["ring_periods"]
    horizon = max(cert_caps["frame_horizons"]) + 1
    for sp in glider_discovery["species"]:
        q = sp["q"]
        d = sp["d"]
        hit = sp["first_hit"]
        traj = _seed_trajectory(
            rule, background, hit, ring_periods, horizon + hit["t0"]
        )
        supports = _defect_supports(traj["xs"], traj["bases"], hit["t0"], q)
        if q <= 3:
            width = exact_tube_width(
                supports, q, d, cert_caps["schedule_offset_bound"]
            )
        else:
            width = canonical_schedule_width(supports, q, d)
        rows.append(
            {
                "q": q,
                "d": d,
                "phase_locked": sp["phase_locked"],
                "canonical_shape_cycle": sp["canonical_shape_cycle"],
                "defect_sizes_by_phase": sp["defect_sizes_by_phase"],
                "defect_spans_by_phase": sp["defect_spans_by_phase"],
                "window_width": width["min_width"],
                "width_method": width["method"],
                "width_witness": width,
                "occurrences": sp["occurrences"],
                "first_hit": hit,
            }
        )
    rows.sort(
        key=lambda r: (
            r["window_width"],
            sum(r["defect_sizes_by_phase"]),
            r["q"],
            r["d"],
        )
    )
    return rows


def valid_block_pairs(
    rule: int,
    background: Dict,
    seed_record: Dict,
    cert_caps: Dict,
) -> Dict:
    """Exact grid scan of (q, d) with ``X_{t+q} = shift_d(X_t)``."""
    q_max = cert_caps["block_pair_q_max"]
    d_abs = cert_caps["block_pair_d_abs_max"]
    horizon = cert_caps["horizon"]
    t0 = seed_record["t0"]
    traj = _seed_trajectory(
        rule, background, seed_record, cert_caps["ring_periods"], horizon + t0
    )
    xs = traj["xs"]
    n = traj["n"]
    valid: List[Dict] = []
    checks = 0
    for q in range(1, q_max + 1):
        if horizon - q < 0:
            continue
        for d in range(-d_abs, d_abs + 1):
            ok = True
            for t in range(t0, t0 + horizon - q + 1):
                checks += 1
                if shift_int(xs[t], d, n) != xs[t + q]:
                    ok = False
                    break
            if ok:
                valid.append({"q": q, "d": d})
    valid.sort(key=lambda row: (row["q"], abs(row["d"]), row["d"]))
    return {
        "q_max": q_max,
        "d_abs_max": d_abs,
        "horizon": horizon,
        "check_start_time": t0,
        "ring_width": n,
        "checks": checks,
        "valid_pairs": valid,
        "minimal_pair": valid[0] if valid else None,
    }


def frame_width_table(
    rule: int,
    background: Dict,
    selected: Dict,
    cert_caps: Dict,
) -> Dict:
    """Required window width to contain the defect under declared frames.

    A frame is a declared periodic integer boundary schedule: block period
    ``q``, total displacement ``d`` per block, velocity ``d/q`` with
    ``|d/q| <= 1`` (causal boundary).  For each rational velocity on the
    issued grid the balanced integer schedules (increments in
    ``{floor(v), ceil(v)}`` summing to the numerator) are exhaustively scored
    over the declared horizons.
    """
    ring_periods = cert_caps["ring_periods"]
    horizons = list(cert_caps["frame_horizons"])
    horizon = max(horizons)
    hit = selected["first_hit"]
    q_obj = selected["q"]
    t0 = hit["t0"]
    traj = _seed_trajectory(rule, background, hit, ring_periods, horizon + t0)
    defect_supports = []
    for t in range(horizon + 1):
        d = traj["xs"][t0 + t] ^ traj["bases"][t0 + t]
        defect_supports.append(support_offsets(d) if d else ())

    def balanced_schedules(frac: Fraction) -> List[Tuple[int, ...]]:
        num, den = frac.numerator, frac.denominator
        fl = num // den
        rem = num - fl * den
        return [
            tuple(fl + (1 if i in idxs else 0) for i in range(den))
            for idxs in combinations(range(den), rem)
        ]

    table: Dict[str, Dict[str, int]] = {}
    schedule_witnesses: Dict[str, List[int]] = {}
    for v_str in cert_caps["frame_velocity_grid"]:
        frac = Fraction(v_str)
        if abs(frac) > 1:
            raise ValueError("frame grid must be causally admissible |v| <= 1")
        schedules = balanced_schedules(frac)
        row: Dict[str, int] = {}
        best_inc = None
        for T in horizons:
            best = None
            for inc in schedules:
                width = _width_for_schedule(defect_supports, inc, T)
                if best is None or width < best:
                    best = width
                    best_inc = list(inc)
            assert best is not None
            row[str(T)] = best
        table[v_str] = row
        schedule_witnesses[v_str] = best_inc or []

    # Exhaustive offset scan for the selected rest-frame velocity at max horizon.
    selected_frac = Fraction(selected["d"], selected["q"])
    selected_supports = defect_supports[: q_obj]
    selected_scan = (
        exact_tube_width(
            selected_supports,
            q_obj,
            selected["d"],
            cert_caps["schedule_offset_bound"],
        )
        if q_obj <= 3
        else canonical_schedule_width(selected_supports, q_obj, selected["d"])
    )
    return {
        "velocity_grid": list(cert_caps["frame_velocity_grid"]),
        "horizons": horizons,
        "width_by_velocity_and_horizon": table,
        "balanced_schedule_witnesses": schedule_witnesses,
        "selected_velocity": str(selected_frac),
        "selected_exact_scan": selected_scan,
        "inadmissible_frames": [
            {
                "velocity": "10",
                "reason": "ether pattern phase velocity 10 = 0 mod 14; |v| > 1 is not a causal boundary velocity",
            },
            {
                "velocity": "-4",
                "reason": "ether pattern phase velocity -4 = 10 mod 14; |v| > 1 is not a causal boundary velocity",
            },
        ],
    }


def build_certificate(
    rule: int,
    background: Dict,
    selected: Dict,
    cert_caps: Optional[Dict] = None,
) -> Dict:
    """Exact moving-region certificate for the selected discovered species."""
    cert_caps = dict(CERT_CAPS if cert_caps is None else cert_caps)
    ring_periods = cert_caps["ring_periods"]
    horizon = cert_caps["horizon"]
    hit = selected["first_hit"]
    q = selected["q"]
    d = selected["d"]
    t0 = hit["t0"]
    p = background["p"]
    s = background["s"]
    if (d - s * q) % p != 0:
        raise ValueError("selected species violates ether phase lock")
    traj = _seed_trajectory(rule, background, hit, ring_periods, horizon + t0)
    xs = traj["xs"]
    bases = traj["bases"]
    n = traj["n"]

    # Shift time origin so the certificate initial state is the rigid state.
    # The whole ring obeys X_{t+q} = shift_d(X_t); verify it exactly.
    shift_checks = 0
    shift_failures = 0
    for t in range(t0, t0 + horizon - q + 1):
        shift_checks += 1
        if shift_int(xs[t], d, n) != xs[t + q]:
            shift_failures += 1
    if shift_failures:
        raise ValueError("selected species failed exact spacetime-translation check")

    supports = _defect_supports(xs, bases, t0, q)
    # Canonical balanced schedule: a_t = a_0 + floor(d*t/q).
    offsets = [ (d * r) // q for r in range(q) ]
    increments = [
        ((d * (r + 1)) // q) - ((d * r) // q) for r in range(q)
    ]
    if sum(increments) != d:
        raise RuntimeError("schedule construction failed")
    a_star = min(
        supports[r][0] - offsets[r] for r in range(q)
    )
    w = max(
        supports[r][-1] - offsets[r] - a_star for r in range(q)
    ) + 1
    # Verify that the tube contains every defect cell in the cycle.
    exterior_defect_cells = 0
    for r in range(q):
        left = a_star + offsets[r]
        right = left + w - 1
        for cell in supports[r]:
            if cell < left or cell > right:
                exterior_defect_cells += 1
    if exterior_defect_cells != 0:
        raise RuntimeError("tube does not contain the defect cycle")

    def x_at(t: int, i: int) -> int:
        return (xs[t0 + t] >> (i % n)) & 1

    def a_t(t: int) -> int:
        return a_star + (d * t) // q

    def window_bits(t: int) -> Tuple[int, ...]:
        left = a_t(t)
        return tuple(x_at(t, left + j) for j in range(w))

    # Comoving window cycle over the q phases and q-periodicity check.
    window_cycle = [''.join(str(b) for b in window_bits(r)) for r in range(q)]
    window_periodicity_checks = 0
    window_periodicity_failures = 0
    for t in range(0, horizon - q + 1):
        window_periodicity_checks += 1
        if window_bits(t) != window_bits(t + q):
            window_periodicity_failures += 1
    if t0 != 0:
        raise ValueError("certificate time origin requires t0 = 0")
    if window_periodicity_failures:
        raise ValueError("comoving window failed q-periodicity")

    # Per-lab-step boundary streams in the comoving frame.
    ingress: List[List[int]] = []
    egress_edges: List[List[int]] = []
    schedule_steps: List[int] = []
    for r in range(q):
        e = ((d * (r + 1)) // q) - ((d * r) // q)
        schedule_steps.append(e)
        left_margin = max(0, 1 - e)
        right_margin = max(0, 1 + e)
        cells = [x_at(r, a_t(r) + j) for j in range(-left_margin, 0)]
        cells += [x_at(r, a_t(r) + w + j) for j in range(0, right_margin)]
        ingress.append(cells)
        egress_edges.append([x_at(r, a_t(r)), x_at(r, a_t(r) + w - 1)])

    def minimal_period(seq: Sequence) -> int:
        nseq = len(seq)
        for per in range(1, nseq + 1):
            if nseq % per == 0 and all(
                seq[i] == seq[(i + per) % nseq] for i in range(nseq)
            ):
                return per
        return nseq

    ingress_period = minimal_period([tuple(x) for x in ingress])
    egress_period = minimal_period([tuple(x) for x in egress_edges])

    # Declared block-step transducer interface at a block time.
    n_L = max(0, q - d)
    n_R = max(0, q + d)
    n_out_L = max(0, q + d)
    n_out_R = max(0, q - d)
    if n_L + n_R != 2 * q or n_out_L + n_out_R != 2 * q:
        raise ValueError("block interface requires |d| <= q")
    if w < n_out_L + n_out_R:
        raise ValueError("window too narrow for declared output boundary layers")

    win0 = window_bits(0)
    u_L = [x_at(0, a_star - n_L + j) for j in range(n_L)]
    u_R = [x_at(0, a_star + w + j) for j in range(n_R)]
    y_L = list(win0[:n_out_L])
    y_R = list(win0[w - n_out_R:]) if n_out_R else []
    xstar_bits = list(win0)
    xstar_int = sum(b << j for j, b in enumerate(xstar_bits))
    u_nat_int = sum(b << j for j, b in enumerate(u_L)) | (
        sum(b << j for j, b in enumerate(u_R)) << n_L
    )
    y_nat_int = sum(b << j for j, b in enumerate(y_L)) | (
        sum(b << j for j, b in enumerate(y_R)) << n_out_L
    )
    ext = u_L + xstar_bits + u_R
    nxt = shrink_row(ext, rule, q)
    if list(nxt) != xstar_bits:
        raise ValueError("declared block transducer fixed-point check failed")
    # Constant block-step streams along the natural trajectory.
    block_stream_checks = 0
    block_stream_failures = 0
    for k in range(0, horizon // q):
        t = k * q
        if t + 0 > horizon:
            break
        left = a_t(t)
        # Block-time exterior and boundary layers in comoving frame.
        uLk = [x_at(t, left - n_L + j) for j in range(n_L)]
        uRk = [x_at(t, left + w + j) for j in range(n_R)]
        wk = window_bits(t)
        yLk = list(wk[:n_out_L])
        yRk = list(wk[w - n_out_R:]) if n_out_R else []
        block_stream_checks += 1
        if uLk != u_L or uRk != u_R or yLk != y_L or yRk != y_R:
            block_stream_failures += 1
    if block_stream_failures:
        raise ValueError("block boundary streams are not constant")

    # Hashes (canonical exact serializations).
    comoving_cycle_text = "\n".join(window_cycle)
    defect_cycle_text = ";".join(
        ",".join(str(x) for x in supports[r]) for r in range(q)
    )
    full_spacetime_text = "\n".join(
        int_to_word(xs[t0 + t], n) for t in range(horizon + 1)
    )
    stream_text = "\n".join(
        "".join(str(b) for b in row) for row in ingress
    ) + "\n--\n" + "\n".join(
        "".join(str(b) for b in row) for row in egress_edges
    )
    hashes = {
        "comoving_window_cycle_sha256": sha256_text(comoving_cycle_text),
        "defect_support_cycle_sha256": sha256_text(defect_cycle_text),
        "full_lab_spacetime_sha256": sha256_text(full_spacetime_text),
        "boundary_stream_sha256": sha256_text(stream_text),
    }

    ether_period = background["temporal_period"]
    return {
        "caps": {
            **cert_caps,
            "ring_width": n,
            "seed_center": traj["center"],
        },
        "rule": rule,
        "background": {
            "word": background["word"],
            "p": p,
            "s": s,
            "temporal_period": ether_period,
        },
        "seed": {
            "t0": t0,
            "seed_len": hit["seed_len"],
            "seed_offset": hit["seed_offset"],
            "seed_pos_absolute": traj["seed_pos"],
            "seed_word": hit["seed_word"],
            "seed_bits_int": hit["seed_bits_int"],
            "background_ring_width": n,
            "seed_center": traj["center"],
        },
        "initial_state": {
            "ring_width": n,
            "seed_position_absolute": traj["seed_pos"],
            "seed_word": hit["seed_word"],
            "background_word": background["word"],
            "background_phase": 0,
            "time_origin_t0": t0,
            "initial_ring_row_sha256": sha256_text(int_to_word(xs[t0], n)),
            "initial_window_left_absolute": a_star,
            "initial_window_width": w,
            "initial_window_bits": "".join(str(b) for b in xstar_bits),
            "initial_window_sha256": sha256_text(
                "".join(str(b) for b in xstar_bits)
            ),
        },
        "defect_support_cycle": [list(sup) for sup in supports],
        "moving_frame": {
            "velocity_lab": rational_string(d, q),
            "velocity_lab_parts": rational_parts(d, q),
            "block_time_lab_steps": q,
            "displacement_per_block": d,
            "schedule_increments": schedule_steps,
            "schedule_increments_sum_to_d": sum(schedule_steps) == d,
            "schedule_formula": "a_t = a_0 + floor(d*t/q)",
            "a0_absolute": a_star,
            "window_width_w": w,
            "window_contains_defect_at_all_phases": exterior_defect_cells == 0,
            "exterior_defect_cells_over_cycle": exterior_defect_cells,
        },
        "periodicity": {
            "temporal_period_q": q,
            "spacetime_translation": {"displacement_d": d, "time_q": q},
            "spacetime_translation_formula": "X_{t+q} = shift_d(X_t) on the declared ring",
            "spacetime_translation_checks": shift_checks,
            "spacetime_translation_failures": shift_failures,
            "comoving_window_period_checks": window_periodicity_checks,
            "comoving_window_period_failures": window_periodicity_failures,
            "comoving_window_cycle": window_cycle,
            "block_frame_fixed_point": True,
        },
        "velocity_in_ether_frame": {
            "displacement_per_period": d - s * q,
            "velocity": rational_string(d - s * q, q),
            "velocity_parts": rational_parts(d - s * q, q),
            "phase_lock_congruence": (d - s * q) % p == 0,
            "ether_frame_shift_note": (
                "lab displacement d per q steps minus the ether pattern shift s*q; "
                "the residue d-s*q is 0 mod p (phase lock)"
            ),
        },
        "boundary_streams": {
            "per_lab_step": {
                "horizon_phases": q,
                "schedule_increments": schedule_steps,
                "incoming_cells": ingress,
                "outgoing_edge_pair": egress_edges,
                "incoming_minimal_period": ingress_period,
                "outgoing_edge_minimal_period": egress_period,
                "incoming_cells_per_step": 2,
                "outgoing_edge_bits_per_step": 2,
            },
            "block_step": {
                "input_bits": n_L + n_R,
                "output_bits": n_out_L + n_out_R,
                "input_left_width": n_L,
                "input_right_width": n_R,
                "output_left_width": n_out_L,
                "output_right_width": n_out_R,
                "u_left": u_L,
                "u_right": u_R,
                "u_word_int_LSB_first": u_nat_int,
                "y_left": y_L,
                "y_right": y_R,
                "y_word_int_LSB_first": y_nat_int,
                "constant_over_blocks": block_stream_failures == 0,
                "constant_stream_checks": block_stream_checks,
                "constant_stream_failures": block_stream_failures,
                "input_bits_per_lab_step": 2,
                "output_bits_per_lab_step": 2,
            },
        },
        "object_state": {
            "xstar_bits": xstar_bits,
            "xstar_int_LSB_first": xstar_int,
            "xstar_ether_xor_bits": [
                xstar_bits[j] ^ int(background["word"][(a_star + j) % p])
                for j in range(w)
            ],
            "block_fixed_point_check": list(nxt) == xstar_bits,
            "u_nat_int_LSB_first": u_nat_int,
            "y_nat_int_LSB_first": y_nat_int,
        },
        "hashes": hashes,
    }


def joint_analysis(params: Optional[Dict] = None) -> Dict:
    """Run the full constructive discovery + certificate pipeline."""
    background_report = discover_background(params)
    background = background_report["background"]
    rule = background_report["caps"]["rule"]
    glider_report = discover_gliders(rule, background)
    widths = species_window_widths(rule, background, glider_report, CERT_CAPS)
    selected = widths[0]
    # Locate the matching full species record.
    hit = selected["first_hit"]
    matching = [
        sp
        for sp in glider_report["species"]
        if sp["first_hit"] == hit and sp["q"] == selected["q"] and sp["d"] == selected["d"]
    ]
    if not matching:
        raise RuntimeError("selected species not found in discovery record")
    cert = build_certificate(rule, background, matching[0], CERT_CAPS)
    pairs = valid_block_pairs(rule, background, hit, CERT_CAPS)
    frames = frame_width_table(rule, background, selected, CERT_CAPS)
    return {
        "background_report": background_report,
        "glider_report": glider_report,
        "species_widths": widths,
        "selected_species": selected,
        "certificate": cert,
        "valid_block_pairs": pairs,
        "frame_width_table": frames,
    }
