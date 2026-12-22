"""Rule-derived Rule-110 ether discovery and exact verification.

Nothing about the ether word is hardcoded.  ``pure_shift_census`` enumerates
the exact functional graph of the declared rule on rings of every spatial
period ``p <= p_max``, keeps minimal-period cycles satisfying
``F_R(w) = shift_s(w)`` with ``s != 0``, and records the canonical
lexicographically smallest cyclic rotation.  ``discover_ether`` then scores the
candidates against an exactly generated deterministic ensemble of bounded ring
spacetimes on a ring width divisible by every candidate period (so all
candidates are scoreable) and selects the maximum exact cell agreement.

All arithmetic is exact integer arithmetic; the observation ensemble is a
declared deterministic LCG with fixed seeds.
"""

from __future__ import annotations

from math import gcd
from typing import Dict, List, Optional, Sequence, Tuple

from .rules import (
    RULE110,
    int_to_word,
    lcg_row_int,
    rational_string,
    ring_step_int,
    sha256_text,
    shift_int,
    signed_residue,
    word_to_int,
)

ETHER_CAPS = {
    "rule": RULE110,
    "p_max": 16,
    "obs_ring_width": 504,
    "obs_horizon": 300,
    "obs_window": [200, 300],
    "obs_trials": 20,
    "obs_lcg_seed": 20240917,
    "obs_trial_stride": 7919,
}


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
        candidate = int_to_word(shift_int(x, s, p), p)
        if best is None or candidate < best:
            best = candidate
    assert best is not None
    return best


def _shift_amount(x: int, p: int, rule: int) -> Optional[int]:
    """Smallest ``s >= 0`` with ``shift_s(x) == F_R(x)`` on the ``p``-ring."""
    nxt = ring_step_int(x, rule, p, 1)
    for s in range(p):
        if shift_int(x, s, p) == nxt:
            return s
    return None


def pure_shift_census(rule: int, p_max: int) -> Dict:
    """Exact minimal-period pure-shift background census for ``p <= p_max``."""
    if p_max > 16:
        raise ValueError("p_max <= 16 keeps 2**p enumeration bounded")
    candidates: List[Dict] = []
    word_cycle_counts: Dict[str, int] = {}
    checks = 0
    failures = 0
    for p in range(1, p_max + 1):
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
        for cycle in cycles:
            rep = cycle[0]
            checks += 1
            if minimal_period_int(rep, p) != p:
                continue
            s = _shift_amount(rep, p, rule)
            checks += 1
            if s is None or s == 0:
                continue
            word = minimal_rotation_word(rep, p)
            w_int = word_to_int(word)
            checks += 2
            if minimal_period_int(w_int, p) != p:
                failures += 1
            if shift_int(w_int, s, p) != ring_step_int(w_int, rule, p, 1):
                failures += 1
            orbit_size = p // gcd(p, s)
            checks += 1
            if len(cycle) != orbit_size:
                failures += 1
            word_cycle_counts[word] = word_cycle_counts.get(word, 0) + 1
            if word_cycle_counts[word] > 1:
                continue
            candidates.append(
                {
                    "word": word,
                    "word_int": w_int,
                    "p": p,
                    "s": s,
                    "s_signed": signed_residue(s, p),
                    "spatial_orbit_size": orbit_size,
                    "temporal_cycle_length": len(cycle),
                    "temporal_cycles_in_shift_orbit": 1,
                }
            )
    for cand in candidates:
        cand["temporal_cycles_in_shift_orbit"] = word_cycle_counts[cand["word"]]
    return {
        "rule": rule,
        "p_max": p_max,
        "candidates": candidates,
        "checks": checks,
        "failures": failures,
    }


def own_ring_basins(rule: int, candidates: Sequence[Dict]) -> Dict:
    """Exact basin fraction of every candidate on its own minimal ring ``p``."""
    by_p: Dict[int, List[Dict]] = {}
    for cand in candidates:
        by_p.setdefault(cand["p"], []).append(cand)
    out: Dict[str, Dict] = {}
    checks = 0
    failures = 0
    for p, group in sorted(by_p.items()):
        nstates = 1 << p
        nxt = [ring_step_int(x, rule, p, 1) for x in range(nstates)]
        cid = [-1] * nstates
        cycle_words: List[str] = []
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
                c = len(cycle_words)
                cycle_words.append(minimal_rotation_word(cycle[0], p))
                for v in cycle:
                    cid[v] = c
            base = cid[cur]
            if base < 0:
                raise RuntimeError("cycle owner resolution failed")
            for v in reversed(path):
                if cid[v] < 0:
                    cid[v] = base
        counts: Dict[int, int] = {}
        for owner in cid:
            counts[owner] = counts.get(owner, 0) + 1
        for cand in group:
            total = sum(
                counts[i]
                for i, word in enumerate(cycle_words)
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


def observation_scores(candidates: Sequence[Dict], params: Dict) -> Dict:
    """Exact cell-agreement scores of every candidate on a bounded ensemble."""
    rule = params["rule"]
    n_obs = params["obs_ring_width"]
    horizon = params["obs_horizon"]
    win_lo, win_hi = params["obs_window"]
    trials = params["obs_trials"]
    seed0 = params["obs_lcg_seed"]
    stride = params["obs_trial_stride"]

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
    cached_residue_counts: List[Dict[Tuple[int, int], Tuple[List[int], List[int]]]] = []
    for rows in rows_by_trial:
        residue_counts: Dict[Tuple[int, int], Tuple[List[int], List[int]]] = {}
        for cand in scoreable:
            p, s = cand["p"], cand["s"]
            ones = [0] * p
            cnt = [0] * p
            for idx, row in enumerate(rows):
                t = win_lo + idx
                for i in range(n_obs):
                    u = (i - s * t) % p
                    cnt[u] += 1
                    if (row >> i) & 1:
                        ones[u] += 1
            residue_counts[(p, s)] = (ones, cnt)
        cached_residue_counts.append(residue_counts)

    scores: List[Dict] = []
    for cand in scoreable:
        p, s = cand["p"], cand["s"]
        word_bits = [int(ch) for ch in cand["word"]]
        agree_cells = 0
        total_cells = 0
        phases: List[int] = []
        fractions: List[str] = []
        for residue_counts in cached_residue_counts:
            ones, cnt = residue_counts[(p, s)]
            best_count = -1
            best_phase = 0
            for phase in range(p):
                count = 0
                for u in range(p):
                    if word_bits[(u + phase) % p]:
                        count += ones[u]
                    else:
                        count += cnt[u] - ones[u]
                if count > best_count:
                    best_count = count
                    best_phase = phase
            cells = sum(cnt)
            agree_cells += best_count
            total_cells += cells
            phases.append(best_phase)
            fractions.append(rational_string(best_count, cells))
        scores.append(
            {
                "word": cand["word"],
                "p": p,
                "s": s,
                "phase_offset_by_trial": phases,
                "agreement_fraction_by_trial": fractions,
                "agree_cells": agree_cells,
                "total_cells": total_cells,
                "agreement_fraction": rational_string(agree_cells, total_cells),
            }
        )
    scores.sort(key=lambda row: (-row["agree_cells"], row["p"], row["word"]))
    return {
        "caps": params,
        "all_candidates_tile_observation_ring": bool(not unscoreable),
        "scoreable_candidates": [c["word"] for c in scoreable],
        "unscoreable_candidates": [
            {"word": c["word"], "p": c["p"], "reason": "p does not divide observation ring"}
            for c in unscoreable
        ],
        "scores": scores,
        "selected_word": scores[0]["word"] if scores else None,
    }


def discover_ether(params: Optional[Dict] = None) -> Dict:
    """Discover and verify the ether from the rule and a bounded ensemble."""
    params = dict(ETHER_CAPS if params is None else params)
    rule = params["rule"]
    census = pure_shift_census(rule, params["p_max"])
    basins = own_ring_basins(rule, census["candidates"])
    obs = observation_scores(census["candidates"], params)
    if obs["selected_word"] is None:
        raise RuntimeError("no scoreable pure-shift background candidate")
    selected = next(
        c for c in census["candidates"] if c["word"] == obs["selected_word"]
    )
    p = selected["p"]
    s = selected["s"]
    w_int = selected["word_int"]
    temporal_period = p // gcd(p, s)

    phase_checks = 0
    phase_failures = 0
    cur = w_int
    for t in range(temporal_period):
        for i in range(p):
            phase_checks += 1
            want = int(selected["word"][(i - s * t) % p])
            if ((cur >> i) & 1) != want:
                phase_failures += 1
        cur = ring_step_int(cur, rule, p, 1)
    verification = {
        "word": selected["word"],
        "p": p,
        "s": s,
        "s_signed": signed_residue(s, p),
        "minimal_spatial_period": minimal_period_int(w_int, p),
        "F_word_equals_shift_s_word": (
            ring_step_int(w_int, rule, p, 1) == shift_int(w_int, s, p)
        ),
        "F_temporal_period_equals_word": (
            ring_step_int(w_int, rule, p, temporal_period) == w_int
        ),
        "temporal_period": temporal_period,
        "phase_formula": "F^t(word)[i] = word[(i - s*t) mod p]",
        "phase_formula_checks": phase_checks,
        "phase_formula_failures": phase_failures,
        "word_sha256": sha256_text(selected["word"]),
        "phase_cycle_sha256": sha256_text(
            "|".join(
                int_to_word(ring_step_int(w_int, rule, p, t), p)
                for t in range(temporal_period)
            )
        ),
        "own_ring_basin": basins["basins"].get(selected["word"], {}),
    }
    return {
        "caps": params,
        "census": {
            "p_max": params["p_max"],
            "checks": census["checks"],
            "failures": census["failures"],
            "candidates": [
                {
                    "word": c["word"],
                    "p": c["p"],
                    "s": c["s"],
                    "s_signed": c["s_signed"],
                    "spatial_orbit_size": c["spatial_orbit_size"],
                    "temporal_cycle_length": c["temporal_cycle_length"],
                    "temporal_cycles_in_shift_orbit": c["temporal_cycles_in_shift_orbit"],
                    "own_ring_basin": basins["basins"].get(c["word"], {}),
                }
                for c in census["candidates"]
            ],
            "basin_checks": basins["checks"],
            "basin_failures": basins["failures"],
        },
        "observation_selection": obs,
        "background": {
            "word": selected["word"],
            "word_int": w_int,
            "p": p,
            "s": s,
            "s_signed": signed_residue(s, p),
            "temporal_period": temporal_period,
        },
        "verification": verification,
    }
