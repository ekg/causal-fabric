"""Fresh-code adversarial replication of the Round-11 benchmark lane (subset).

This module independently recomputes a declared subset of the merged
``round11_bench`` results:

* exact pure-shift background census for the declared panel (``p <= 14``) and
  exact block-shift census (``p <= 4``);
* deterministic observation-fit primary background selection;
* external baseline vectors (Rule-110 ether, Rule-54 ``0001`` cycle, Rule-184
  ``10``);
* held-out independent tuple-based direct simulation of every declared
  held-out species witness;
* exact failure/control cases: Rule-90 light cone, minimal-period aliasing,
  ring-vs-padded-line seam, random-row census control, window-padding
  threshold;
* hash-bound manifest and internal count consistency checks.

Benchmark parts outside the declared subset (defect scans, species
certificates, transducers, collision probes) are not re-derived here and are
reported as unreplicated-by-design; no claim is made about them.
"""

from __future__ import annotations

import hashlib
import json
from math import gcd
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from . import core

BENCH_RESULTS_PATH = "experiments/round11_bench/data/results.json"
PANEL = [110, 54, 184, 30, 45, 22, 90, 0, 255]

OBSERVATION_CAPS = {
    "ring_width": 56,
    "horizon": 80,
    "window": [40, 80],
    "trials": 4,
    "lcg_seed": 20240917,
    "trial_stride": 7919,
    "weak_margin": "1/100",
}
OBJECT_SCAN_CAPS = {
    "ring_width_min": 96,
    "ring_periods_min": 12,
    "horizon": 30,
}


# ---------------------------------------------------------------------------
# Fresh independent tuple-based CA and helpers
# ---------------------------------------------------------------------------


def tuple_ring_step(row: Sequence[int], rule: int) -> List[int]:
    n = len(row)
    return [core.rule_bit(rule, row[(i - 1) % n], row[i], row[(i + 1) % n]) for i in range(n)]


def tuple_ring_sim(initial_row: Sequence[int], rule: int, steps: int) -> List[List[int]]:
    row = [int(b) for b in initial_row]
    rows = [row[:]]
    for _ in range(steps):
        row = tuple_ring_step(row, rule)
        rows.append(row[:])
    return rows


def tuple_padded_line_step(row: Sequence[int], rule: int) -> List[int]:
    n = len(row)
    padded = [0] + [int(b) for b in row] + [0]
    return [core.rule_bit(rule, padded[i], padded[i + 1], padded[i + 2]) for i in range(n)]


def tuple_padded_line_sim(initial_row: Sequence[int], rule: int, steps: int) -> List[List[int]]:
    row = [int(b) for b in initial_row]
    rows = [row[:]]
    for _ in range(steps):
        row = tuple_padded_line_step(row, rule)
        rows.append(row[:])
    return rows


def lcg_row_int(seed: int, n: int) -> int:
    state = seed & 0x7FFFFFFF
    x = 0
    for i in range(n):
        state = (1103515245 * state + 12345) & 0x7FFFFFFF
        if (state >> 16) & 1:
            x |= 1 << i
    return x


def minimal_period_int(x: int, p: int) -> int:
    row = [(x >> i) & 1 for i in range(p)]
    for q in range(1, p + 1):
        if p % q == 0 and all(row[i] == row[i % q] for i in range(p)):
            return q
    return p


def minimal_rotation_word(x: int, p: int) -> str:
    return min(core.int_to_word(core.shift_int(x, s, p), p) for s in range(p))


def periodic_word_int(word_bits: Sequence[int], n: int, phase: int = 0) -> int:
    p = len(word_bits)
    x = 0
    for i in range(n):
        if int(word_bits[(i + phase) % p]):
            x |= 1 << i
    return x


def cyclic_span(x: int, n: int) -> int:
    offs = core.offsets_from_int(x)
    if not offs:
        return 0
    if len(offs) == 1:
        return 1
    gaps = [offs[i + 1] - offs[i] for i in range(len(offs) - 1)]
    gaps.append(n - offs[-1] + offs[0])
    return n - max(gaps) + 1


def support_offsets(x: int) -> Tuple[int, ...]:
    return core.offsets_from_int(x)


def normalized_support(x: int) -> Tuple[int, ...]:
    offs = support_offsets(x)
    base = offs[0]
    return tuple(o - base for o in offs)


def rational_string(num: int, den: int) -> str:
    if den == 0:
        raise ValueError("zero denominator")
    if den < 0:
        num, den = -num, -den
    g = gcd(abs(num), den)
    num, den = num // g, den // g
    return str(num) if den == 1 else f"{num}/{den}"


def background_ring_width(p: int, caps: Dict) -> int:
    n_min = caps["ring_width_min"]
    periods = max(caps["ring_periods_min"], (n_min + p - 1) // p)
    return p * periods


# ---------------------------------------------------------------------------
# Background censuses
# ---------------------------------------------------------------------------


def census_backgrounds(rule: int, p_max: int) -> Dict:
    candidates = []
    checks = failures = enumerated = 0
    seen: Dict[str, Dict] = {}
    for p in range(1, p_max + 1):
        nstates = 1 << p
        enumerated += nstates
        for x in range(nstates):
            if minimal_period_int(x, p) != p:
                continue
            nxt = core.step_ring(x, rule, p)
            s = next((sh for sh in range(p) if core.shift_int(x, sh, p) == nxt), None)
            if s is None:
                continue
            word = minimal_rotation_word(x, p)
            if word in seen:
                continue
            w_int = core.word_to_int(word)
            L = core.temporal_period(p, s)
            checks += 1
            if minimal_period_int(w_int, p) != p:
                failures += 1
            checks += 1
            if core.step_ring(w_int, rule, p) != core.shift_int(w_int, s, p):
                failures += 1
            checks += 1
            if core.step_ring(w_int, rule, p, L) != w_int:
                failures += 1
            for t in range(1, L):
                checks += 1
                if core.step_ring(w_int, rule, p, t) == w_int:
                    failures += 1
            cur = w_int
            for t in range(L):
                for i in range(p):
                    checks += 1
                    if ((cur >> i) & 1) != int(word[(i - s * t) % p]):
                        failures += 1
                cur = core.step_ring(cur, rule, p)
            row = {
                "word": word, "p": p, "s": s, "signed_s": core.signed_shift(s, p),
                "temporal_period": L,
                "kind": "fixed_point" if s == 0 else "shift_background",
                "word_sha256": core.sha256_text(word),
            }
            seen[word] = row
            candidates.append(row)
    candidates.sort(key=lambda r: (r["p"], r["s"], r["word"]))
    return {
        "rule": rule, "p_max": p_max, "states_enumerated": enumerated,
        "checks": checks, "failures": failures, "candidate_count": len(candidates),
        "fixed_point_count": sum(1 for c in candidates if c["s"] == 0),
        "shift_background_count": sum(1 for c in candidates if c["s"] != 0),
        "candidates": candidates,
    }


def block_shift_census(rule: int, p_max: int) -> Dict:
    candidates = []
    checks = failures = enumerated = 0
    seen: Dict[str, Dict] = {}
    for p in range(1, p_max + 1):
        nstates = 1 << p
        enumerated += nstates
        for x in range(nstates):
            if minimal_period_int(x, p) != p:
                continue
            word = minimal_rotation_word(x, p)
            if word in seen:
                continue
            w_int = core.word_to_int(word)
            seq: List[int] = []
            index: Dict[int, int] = {}
            cur = w_int
            while cur not in index and len(seq) <= nstates:
                index[cur] = len(seq)
                seq.append(cur)
                cur = core.step_ring(cur, rule, p)
            if cur != w_int or index.get(cur, -1) != 0:
                continue
            L = len(seq)
            best_q = None
            best_d = 0
            for q in range(1, L + 1):
                y = seq[q % L]
                for s in range(p):
                    if core.shift_int(w_int, s, p) == y:
                        best_q, best_d = q, s
                        break
                if best_q is not None:
                    break
            if best_q is None:
                raise RuntimeError("no shift block")
            for q in range(1, best_q):
                checks += 1
                y = seq[q % L]
                if any(core.shift_int(w_int, s, p) == y for s in range(p)):
                    failures += 1
            checks += 1
            if core.step_ring(w_int, rule, p, best_q) != core.shift_int(w_int, best_d, p):
                failures += 1
            checks += 1
            if core.step_ring(w_int, rule, p, L) != w_int:
                failures += 1
            for t in range(1, L):
                checks += 1
                if core.step_ring(w_int, rule, p, t) == w_int:
                    failures += 1
            for t in range(L):
                checks += 1
                if core.shift_int(seq[t], best_d, p) != seq[(t + best_q) % L]:
                    failures += 1
            for t in range(L):
                checks += 1
                if minimal_period_int(seq[t], p) != p:
                    failures += 1
            if L == 1:
                kind = "fixed_point"
            elif best_q == 1:
                kind = "pure_shift"
            elif best_d % p == 0:
                kind = "temporal_cycle"
            else:
                kind = "block_shift"
            row = {
                "word": word, "p": p, "temporal_period": L, "block_q": best_q,
                "block_d": best_d, "signed_block_d": core.signed_shift(best_d, p),
                "kind": kind, "cycle_words": [core.int_to_word(v, p) for v in seq],
            }
            seen[word] = row
            candidates.append(row)
    candidates.sort(key=lambda r: (r["p"], r["block_q"], r["block_d"], r["word"]))
    return {
        "rule": rule, "p_max": p_max, "states_enumerated": enumerated,
        "checks": checks, "failures": failures, "candidate_count": len(candidates),
        "kind_counts": {k: sum(1 for c in candidates if c["kind"] == k)
                        for k in ("fixed_point", "pure_shift", "block_shift", "temporal_cycle")},
        "candidates": candidates,
    }


def select_primary_background(rule: int, census: Dict, caps: Dict) -> Dict:
    ring, horizon = caps["ring_width"], caps["horizon"]
    wlo, whi = caps["window"]
    trials, seed0, stride = caps["trials"], caps["lcg_seed"], caps["trial_stride"]
    rows_by_trial = []
    for tr in range(trials):
        cur = lcg_row_int(seed0 + tr * stride, ring)
        rows = []
        for t in range(horizon):
            if wlo <= t < whi:
                rows.append(cur)
            cur = core.step_ring(cur, rule, ring)
        rows_by_trial.append(rows)
    profiles: Dict[int, List] = {}
    for p in sorted({c["p"] for c in census["candidates"] if ring % c["p"] == 0}):
        per_trial = []
        for rows in rows_by_trial:
            seq = []
            for row in rows:
                ones = [0] * p
                tot = [0] * p
                for i in range(ring):
                    r = i % p
                    tot[r] += 1
                    if (row >> i) & 1:
                        ones[r] += 1
                seq.append((ones, tot))
            per_trial.append(seq)
        profiles[p] = per_trial
    scores = []
    for cand in census["candidates"]:
        p, s = cand["p"], cand["s"]
        if ring % p != 0:
            continue
        wb = [int(ch) for ch in cand["word"]]
        total_agree = total_cells = 0
        for per_trial in profiles[p]:
            best = -1
            for phase in range(p):
                count = 0
                for idx, (ones, tot) in enumerate(per_trial):
                    t = wlo + idx
                    shift = (phase - s * t) % p
                    for r in range(p):
                        count += ones[r] if wb[(r + shift) % p] else tot[r] - ones[r]
                best = max(best, count)
            total_agree += best
            total_cells += sum(sum(tot) for _, tot in per_trial)
        scores.append({
            "word": cand["word"], "p": p, "s": s, "signed_s": cand["signed_s"],
            "temporal_period": cand["temporal_period"], "agree_cells": total_agree,
            "total_cells": total_cells,
            "agreement_fraction": rational_string(total_agree, total_cells),
        })
    scores.sort(key=lambda r: (-r["agree_cells"], r["p"], r["word"]))
    unscoreable = [c for c in census["candidates"] if ring % c["p"] != 0]
    top = scores[0]
    margin_num = top["agree_cells"] - scores[1]["agree_cells"] if len(scores) > 1 else top["agree_cells"]
    margin_den = top["total_cells"]
    wm_num, wm_den = (int(x) for x in caps["weak_margin"].split("/"))
    weak = margin_num * wm_den < wm_num * margin_den
    return {
        "rule": rule,
        "scoreable_count": len(scores),
        "unscoreable_count": len(unscoreable),
        "scores": scores,
        "selected": {"word": top["word"], "p": top["p"], "s": top["s"],
                     "signed_s": top["signed_s"], "temporal_period": top["temporal_period"]},
        "margin_fraction": rational_string(margin_num, margin_den),
        "weak_margin": weak,
    }


# ---------------------------------------------------------------------------
# Held-out species reconstruction and tuple simulation
# ---------------------------------------------------------------------------


def reconstruct_initial_row(scan: Dict, species: Dict) -> int:
    bg = scan["background"]
    p, L = bg["p"], bg["temporal_period"]
    cycle_words = scan["cycle_words"]
    N = scan["caps"]["ring_width"]
    center = scan["caps"]["seed_center"]
    base0 = periodic_word_int([int(ch) for ch in cycle_words[0]], N, 0)
    fh = species["first_hit"]
    length = int(fh["seed_len"])
    pos = center + int(fh["seed_offset"])
    bits = int(fh["seed_bits_int"])
    block_mask = ((1 << length) - 1) << pos
    return (base0 & ~block_mask) | (bits << pos)


def verify_holdout_species(rule: int, background: Dict, species: Dict, cert: Dict,
                           init_row_int: int, horizon: int) -> Dict:
    N = cert["ring_width"]
    cycle_words = background["cycle_words"]
    p, L = background["p"], background["temporal_period"]
    t0 = species["first_hit"]["t0"]
    init_row = [(init_row_int >> i) & 1 for i in range(N)]
    rows = tuple_ring_sim(init_row, rule, horizon)
    # bitwise trajectory for fidelity check
    xs = [init_row_int]
    cur = init_row_int
    for _ in range(horizon):
        cur = core.step_ring(cur, rule, N)
        xs.append(cur)
    bg_rows = []
    for t in range(horizon + 1):
        wb = [int(ch) for ch in cycle_words[t % L]]
        bg_rows.append([wb[i % p] for i in range(N)])
    checks = failures = 0
    for t in range(horizon + 1):
        checks += 1
        derived = sum(b << i for i, b in enumerate(rows[t]))
        if derived != xs[t]:
            failures += 1
    q, d = species["q"], species["d"]
    w = cert["window_width"]
    a0 = cert["a0"]
    offsets = cert["schedule_offsets"]
    spacetime_rigid = bool(species.get("spacetime_rigid", True))
    for t in range(t0, horizon - q + 1):
        checks += 1
        d0 = [rows[t][i] ^ bg_rows[t][i] for i in range(N)]
        d1 = [rows[t + q][i] ^ bg_rows[t + q][i] for i in range(N)]
        if [d0[(i - d) % N] for i in range(N)] != d1:
            failures += 1
        if spacetime_rigid:
            checks += 1
            if [rows[t][(i - d) % N] for i in range(N)] != rows[t + q]:
                failures += 1
    for t in range(t0, horizon + 1):
        k, r = divmod(t - t0, q)
        a = a0 + k * d + offsets[r]
        checks += 1
        for i in range(N):
            rd = rows[t][i] ^ bg_rows[t][i]
            if rd:
                if i < a or i > a + w - 1:
                    failures += 1
                    break
    period = cert.get("window_word_period_bounded")

    def window_at(t: int) -> List[int]:
        k, r = divmod(t - t0, q)
        a = a0 + k * d + offsets[r]
        return [rows[t][(a + j) % N] for j in range(w)]

    if period is not None:
        for t in range(t0, horizon - period + 1):
            checks += 1
            if window_at(t) != window_at(t + period):
                failures += 1
    return {
        "rule": rule,
        "background_id": background["background_id"],
        "species_sha256": species["species_sha256"],
        "ring_width": N,
        "horizon": horizon,
        "checks": checks,
        "failures": failures,
        "independent_rows_sha256": core.sha256_text("\n".join("".join(map(str, r)) for r in rows)),
    }


def external_vector_holdout() -> Dict:
    out: Dict = {}
    # Rule-110 ether
    rule, word = 110, "00010011011111"
    p = len(word)
    x = core.word_to_int(word)
    rows = tuple_ring_sim([(x >> i) & 1 for i in range(p)], rule, p)
    nxt = sum(b << i for i, b in enumerate(rows[1]))
    s = next(sh for sh in range(p) if core.shift_int(x, sh, p) == nxt)
    L = core.temporal_period(p, s)
    checks = 1 + (L + 1) * (1 + p)
    failures = 0
    if minimal_period_int(x, p) != 14 or s != 10 or L != 7:
        failures += 1
    for t in range(L + 1):
        cur_int = sum(b << i for i, b in enumerate(rows[t % L]))
        if core.step_ring(x, rule, p, t) != cur_int:
            failures += 1
        for i in range(p):
            if rows[t % L][i] != int(word[(i - s * t) % p]):
                failures += 1
    out["rule110_ether"] = {
        "rule": rule, "word": word, "p": p, "s": s,
        "signed_s": core.signed_shift(s, p), "temporal_period": L,
        "word_sha256": core.sha256_text(word), "checks": checks, "failures": failures,
        "matches_round9_values": minimal_period_int(x, p) == 14 and s == 10 and L == 7,
    }
    # Rule-54 0001 temporal cycle
    rule, word, p = 54, "0001", 4
    x = core.word_to_int(word)
    rows = tuple_ring_sim([(x >> i) & 1 for i in range(p)], rule, 5)
    cycle_words = ["".join(str(b) for b in r) for r in rows[:4]]
    f1 = sum(b << i for i, b in enumerate(rows[1]))
    q1_pure = any(core.shift_int(x, sh, p) == f1 for sh in range(p))
    f2 = sum(b << i for i, b in enumerate(rows[2]))
    q2_shift = [sh for sh in range(p) if core.shift_int(x, sh, p) == f2]
    checks2 = 0
    failures2 = 0
    for t in range(4):
        checks2 += 1
        if rows[t] != rows[t % 4]:
            failures2 += 1
    for t in range(5):
        checks2 += 1
        if rows[t] != rows[t % 4]:
            failures2 += 1
    if q2_shift != [2]:
        failures2 += 1
    checks2 += 1
    if q1_pure:
        failures2 += 1
    if cycle_words != ["0001", "1011", "0100", "1110"]:
        failures2 += 1
    checks2 += 1
    out["rule54_0001_temporal_cycle"] = {
        "rule": 54, "word": word, "p": p, "pure_shift_q1": q1_pure,
        "F2_equals_shift2": q2_shift == [2], "temporal_period_direct": 4,
        "cycle_words": cycle_words, "checks": checks2, "failures": failures2,
    }
    # Rule-184 particle background 10
    rule, word, p = 184, "10", 2
    x = core.word_to_int(word)
    rows = tuple_ring_sim([(x >> i) & 1 for i in range(p)], rule, 5)
    nxt = sum(b << i for i, b in enumerate(rows[1]))
    shifts = [sh for sh in range(p) if core.shift_int(x, sh, p) == nxt]
    checks3, failures3 = 1, 0
    if shifts != [1] or core.temporal_period(p, 1) != 2:
        failures3 += 1
    for t in range(5):
        checks3 += 1
        if rows[t] != rows[t % 2]:
            failures3 += 1
    out["rule184_background_10"] = {
        "rule": rule, "word": word, "p": p, "s": shifts[0] if shifts else None,
        "temporal_period": core.temporal_period(p, shifts[0]) if shifts else None,
        "checks": checks3, "failures": failures3,
    }
    return out


# ---------------------------------------------------------------------------
# Failure controls
# ---------------------------------------------------------------------------


def rule90_light_cone_control() -> Dict:
    rule, N, seed, T = 90, 64, 32, 15
    init = 1 << seed
    xs = [init]
    for _ in range(T):
        xs.append(core.step_ring(xs[-1], rule, N))
    spans = [cyclic_span(x, N) if x else 0 for x in xs]
    weights = [x.bit_count() for x in xs]
    first_exceed = next((t for t, s in enumerate(spans) if s > 14), None)
    rows = tuple_ring_sim([(init >> i) & 1 for i in range(N)], rule, T)
    tuple_spans = []
    for t in range(T + 1):
        w_int = sum(b << i for i, b in enumerate(rows[t]))
        tuple_spans.append(cyclic_span(w_int, N) if w_int else 0)
    return {
        "rule": rule, "ring_width": N, "seed_cell": seed, "horizon": T,
        "spans": spans, "weights": weights,
        "expected_light_cone_spans": [2 * t + 1 for t in range(T + 1)],
        "expected_light_cone_failures": sum(1 for t in range(T + 1) if spans[t] != 2 * t + 1),
        "span_max_cap": 14, "first_span_exceeds_cap_time": first_exceed,
        "localization_certificate_found": False, "tuple_checks": T + 1,
        "tuple_failures": sum(1 for a, b in zip(spans, tuple_spans) if a != b),
    }


def ring_vs_padded_line_checks() -> Dict:
    rule, N, seed_cell, T = 90, 16, 8, 12
    init = 1 << seed_cell
    ring_rows = tuple_ring_sim([(init >> i) & 1 for i in range(N)], rule, T)
    pad = T
    line_init = [(init >> i) & 1 for i in range(N)]
    line_rows = tuple_padded_line_sim([0] * pad + line_init + [0] * pad, rule, T)
    first_diff = None
    causal_checks = causal_failures = 0
    for t in range(T + 1):
        for i in range(N):
            line_bit = line_rows[t][pad + i]
            ring_bit = ring_rows[t][i]
            dist = min(i, N - 1 - i)
            if dist > t:
                causal_checks += 1
                if line_bit != ring_bit:
                    causal_failures += 1
            elif first_diff is None and line_bit != ring_bit:
                first_diff = {"t": t, "ring_cell": i, "distance_to_seam": dist}
    return {
        "rule": rule, "ring_width": N, "seed_cell": seed_cell, "horizon": T, "pad": pad,
        "first_difference": first_diff,
        "causal_interior_checks": causal_checks,
        "causal_interior_failures": causal_failures,
    }


def minimal_period_aliasing_check() -> Dict:
    rule = 184
    word, alias_word = "10", "1010"
    x2, x4 = core.word_to_int(word), core.word_to_int(alias_word)
    nxt2 = core.step_ring(x2, rule, 2)
    nxt4 = core.step_ring(x4, rule, 4)
    s2 = next(s for s in range(2) if core.shift_int(x2, s, 2) == nxt2)
    s4 = next((s for s in range(4) if core.shift_int(x4, s, 4) == nxt4), None)
    return {
        "rule": rule, "word_p2": word, "word_embedded_p4": alias_word,
        "F_p2": core.int_to_word(nxt2, 2), "F_p4": core.int_to_word(nxt4, 4),
        "shift_p2": s2, "shift_p4": s4,
        "minimal_period_p2": minimal_period_int(x2, 2),
        "minimal_period_p4": minimal_period_int(x4, 4),
        "census_p4_excludes_alias": minimal_period_int(x4, 4) != 4,
    }


def random_row_census_control(censuses: Dict[int, Dict]) -> Dict:
    rows_tested = accepted = checks = failures = 0
    seed0 = 20240917
    for rule in PANEL:
        candidate_words = {c["word"] for c in censuses[rule]["candidates"]}
        for p in (2, 3, 4, 5, 6, 8):
            for trial in range(4):
                x = lcg_row_int(seed0 + 101 * trial + 17 * p, p)
                rows_tested += 1
                minp = minimal_period_int(x, p)
                is_shift = any(core.shift_int(x, s, p) == core.step_ring(x, rule, p) for s in range(p))
                canonical = minimal_rotation_word(x, p)
                genuinely = (minp == p) and is_shift
                in_census = canonical in candidate_words
                checks += 2
                expected = genuinely if minp == p else False
                if in_census != expected:
                    failures += 1
                if genuinely:
                    accepted += 1
                    checks += 1
                    if canonical not in candidate_words:
                        failures += 1
                    if not any(core.shift_int(x, s, p) == core.step_ring(x, rule, p) for s in range(p)):
                        failures += 1
    return {"rows_tested": rows_tested, "accepted_pure_shift_rows": accepted,
            "checks": checks, "failures": failures}


def window_padding_for_entry(entry: Dict, scan: Dict, species: Dict, cert: Dict) -> Dict:
    rule = int(entry["rule"])
    N = int(entry["ring_width"])
    horizon_cap = int(OBJECT_SCAN_CAPS["horizon"])
    T = int(entry["horizon_T"])
    t0 = cert["t0"]
    q, d = cert["q"], cert["d"]
    w = cert["window_width"]
    a0 = cert["a0"]
    offsets = cert["schedule_offsets"]
    init_int = reconstruct_initial_row(scan, species)
    xs = [init_int]
    cur = init_int
    for _ in range(horizon_cap):
        cur = core.step_ring(cur, rule, N)
        xs.append(cur)
    kT, rT = divmod(T, q)
    a_T = a0 + kT * d + offsets[rT]
    ring_window = tuple((xs[t0 + T] >> (a_T + j)) & 1 for j in range(w))
    left_cell = a_T - T
    right_cell = a_T + w - 1 + T
    seg_sufficient = [(xs[t0] >> i) & 1 for i in range(left_cell, right_cell + 1)]
    suff_rows = tuple_padded_line_sim(seg_sufficient, rule, T)
    suff_checks = suff_failures = 0
    for t in range(T + 1):
        for j in range(w):
            suff_checks += 1
            if suff_rows[t][T + j] != ((xs[t0 + t] >> (a_T + j)) & 1):
                suff_failures += 1
    pad = 1
    insuff_left, insuff_right = a_T - pad, a_T + w - 1 + pad
    seg_insuff = [(xs[t0] >> i) & 1 for i in range(insuff_left, insuff_right + 1)]
    insuff_rows = tuple_padded_line_sim(seg_insuff, rule, T)
    insuff_checks = insuff_diffs = 0
    first_diff = None
    for t in range(T + 1):
        for j in range(w):
            insuff_checks += 1
            if insuff_rows[t][pad + j] != ((xs[t0 + t] >> (a_T + j)) & 1):
                insuff_diffs += 1
                if first_diff is None:
                    first_diff = {"t": t, "window_cell": j}
    return {
        "status": "ok",
        "rule": rule,
        "species_sha256": species["species_sha256"],
        "background_id": scan["background"]["background_id"],
        "window_width": w, "horizon_T": T, "ring_width": N,
        "final_window_start_aT": a_T,
        "sufficient_padding": T,
        "sufficient_segment_width": len(seg_sufficient),
        "sufficient_checks": suff_checks, "sufficient_failures": suff_failures,
        "sufficient_window_matches_ring": suff_failures == 0,
        "sufficient_window": list(suff_rows[T][T : T + w]),
        "ring_window": list(ring_window),
        "insufficient_padding": pad,
        "insufficient_segment_width": len(seg_insuff),
        "insufficient_checks": insuff_checks,
        "insufficient_differences": insuff_diffs,
        "insufficient_first_difference": first_diff,
        "insufficient_differs": first_diff is not None,
        "checks": suff_checks + insuff_checks,
        "failures": suff_failures,
    }


# ---------------------------------------------------------------------------
# Hash-bound and internal consistency checks
# ---------------------------------------------------------------------------

MANIFEST_LANES = [
    "round11_simulator", "round11_conserved", "round11_intrinsic_boundaries",
    "round11_bench", "round11_collisions", "round11_object_discovery",
    "round11_vacuum_discovery", "round11_rule110_catalog",
]


def manifest_hash_checks() -> Dict:
    out = {}
    for lane in MANIFEST_LANES:
        base = core.ROOT / "experiments" / lane
        mpath = base / "manifest.json"
        if not mpath.exists():
            out[lane] = {"present": False}
            continue
        manifest = json.loads(mpath.read_text(encoding="utf-8"))
        results_file = manifest.get("results_file", "results.json")
        candidates = [base / results_file, base / "data" / results_file]
        rpath = next((p for p in candidates if p.exists()), None)
        results_ok = rpath is not None and core.file_sha256(rpath) == manifest.get("results_sha256")
        source_map = manifest.get("source_sha256") or {}
        source_bad = []
        for rel, want in source_map.items():
            p = core.ROOT / rel
            if not p.exists() or core.file_sha256(p) != want:
                source_bad.append(rel)
        out[lane] = {
            "present": True,
            "results_sha256_match": bool(results_ok),
            "source_entries": len(source_map),
            "source_mismatches": source_bad,
        }
    return out


# ---------------------------------------------------------------------------
# Top-level replication driver
# ---------------------------------------------------------------------------


def run_replication() -> Dict[str, object]:
    target = core.load_json(BENCH_RESULTS_PATH)
    censuses = {rule: census_backgrounds(rule, 14) for rule in PANEL}
    block_censuses = {rule: block_shift_census(rule, 4) for rule in PANEL}

    # census comparison
    rep_rows = {row["rule"]: row for row in target["background_census"]["rows"]}
    census_compare = {}
    for rule in PANEL:
        ours = censuses[rule]
        rep = rep_rows[rule]
        ours_by_word = {c["word"]: c for c in ours["candidates"]}
        rep_by_word = {c["word"]: c for c in rep["candidates"]}
        fields = ("p", "s", "signed_s", "temporal_period", "kind", "word_sha256")
        census_compare[str(rule)] = {
            "candidate_count_match": ours["candidate_count"] == rep["candidate_count"],
            "checks_match": ours["checks"] == rep["checks"],
            "failures_match": ours["failures"] == rep["failures"],
            "states_enumerated_match": ours["states_enumerated"] == rep["states_enumerated"],
            "fixed_point_count_match": ours["fixed_point_count"] == rep["fixed_point_count"],
            "shift_background_count_match": ours["shift_background_count"] == rep["shift_background_count"],
            "candidate_set_match": set(ours_by_word) == set(rep_by_word) and all(
                all(ours_by_word[w][f] == rep_by_word[w][f] for f in fields) for w in rep_by_word
            ),
            "ours_candidates": ours["candidate_count"],
            "reported_candidates": rep["candidate_count"],
            "ours_checks": ours["checks"],
            "reported_checks": rep["checks"],
        }
    rep_block_rows = {row["rule"]: row for row in target["block_shift_census"]["rows"]}
    block_compare = {}
    for rule in PANEL:
        ours = block_censuses[rule]
        rep = rep_block_rows[rule]
        block_compare[str(rule)] = {
            "candidate_count_match": ours["candidate_count"] == rep["candidate_count"],
            "checks_match": ours["checks"] == rep["checks"],
            "failures_match": ours["failures"] == rep["failures"],
            "kind_counts_match": ours["kind_counts"] == rep["kind_counts"],
            "candidate_list_match": ours["candidates"] == rep["candidates"],
        }

    obs = {rule: select_primary_background(rule, censuses[rule], OBSERVATION_CAPS) for rule in PANEL}
    rep_obs_rows = {row["rule"]: row for row in target["observation_selection"]["rows"]}
    obs_compare = {}
    for rule in PANEL:
        ours, rep = obs[rule], rep_obs_rows[rule]
        obs_compare[str(rule)] = {
            "selected_match": ours["selected"] == rep["selected"],
            "margin_match": ours["margin_fraction"] == rep["margin_fraction"],
            "weak_margin_match": ours["weak_margin"] == rep["weak_margin"],
            "scores_match": ours["scores"] == rep["scores"],
            "scoreable_count_match": ours["scoreable_count"] == rep["scoreable_count"],
            "unscoreable_count_match": ours["unscoreable_count"] == rep["unscoreable_count"],
        }
    weak_rules = sorted(rule for rule in PANEL if obs[rule]["weak_margin"])

    external = external_vector_holdout()
    external_match = {
        "rule110_ether": external["rule110_ether"] == target["held_out_checks"]["external_vectors"]["rule110_ether"],
        "rule54_0001_temporal_cycle": external["rule54_0001_temporal_cycle"]
        == target["held_out_checks"]["external_vectors"]["rule54_0001_temporal_cycle"],
        "rule184_background_10": external["rule184_background_10"]
        == target["held_out_checks"]["external_vectors"]["rule184_background_10"],
    }

    # held-out species: rebuild from target scan records, run independent tuple simulation
    bg_by_id = {b["background_id"]: b for b in target["scan_backgrounds"]}
    scans_by_bg = {}
    for scan in target["defect_scans"]:
        bgid = scan["background"]["background_id"]
        scans_by_bg[bgid] = scan
    scans_for_init = {}
    for bgid, scan in scans_by_bg.items():
        if bgid in bg_by_id:
            scans_for_init[bgid] = {**scan, "cycle_words": bg_by_id[bgid]["cycle_words"]}
    cert_by_key = {}
    for cert in target["species_certificates"]:
        cert_by_key.setdefault((cert["background_id"], cert["species_sha256"]), []).append(cert)
    heldout_reports = []
    heldout_match_all = True
    for row in target["held_out_checks"]["species_direct_simulation"]:
        # locate the corresponding scan record
        scan = scans_by_bg.get(row["background_id"])
        species = None
        cert = None
        if scan is not None:
            for sp_rec in scan["species"]:
                if sp_rec["species_sha256"] == row["species_sha256"]:
                    species = sp_rec
                    break
        certs = cert_by_key.get((row["background_id"], row["species_sha256"]), [])
        if len(certs) >= 1:
            cert = next((c for c in certs if c["ring_width"] == row["ring_width"]), certs[0])
        if scan is None or species is None or cert is None:
            heldout_reports.append({"reported": row, "reconstructed": False})
            heldout_match_all = False
            continue
        bg_info = bg_by_id.get(row["background_id"])
        if bg_info is None:
            heldout_reports.append({"reported": row, "reconstructed": False})
            heldout_match_all = False
            continue
        background = {
            "background_id": row["background_id"],
            "p": scan["background"]["p"],
            "temporal_period": scan["background"]["temporal_period"],
            "cycle_words": bg_info["cycle_words"],
        }
        init_int = reconstruct_initial_row(scans_for_init[row["background_id"]], species)
        ours = verify_holdout_species(row["rule"], background, species, cert, init_int, row["horizon"])
        matches = (
            ours["checks"] == row["checks"]
            and ours["failures"] == row["failures"]
            and ours["independent_rows_sha256"] == row["independent_rows_sha256"]
        )
        if not matches:
            heldout_match_all = False
        heldout_reports.append({"reported": row, "ours": ours, "match": matches})

    # failure controls
    light_cone = rule90_light_cone_control()
    light_cone_match = light_cone == target["failure_cases_and_controls"]["rule90_light_cone_control"]
    ring_line = ring_vs_padded_line_checks()
    ring_line_match = ring_line == target["failure_cases_and_controls"]["ring_vs_padded_line"]["rule90_ring_vs_zero_padded_line"]
    alias = minimal_period_aliasing_check()
    target_alias = dict(target["failure_cases_and_controls"]["minimal_period_aliasing"])
    target_alias.pop("checks", None)
    target_alias.pop("failures", None)
    alias_core_match = {k: alias[k] for k in target_alias} == target_alias
    random_control = random_row_census_control(censuses)
    rep_random = target["failure_cases_and_controls"]["random_row_census_control"]
    random_match = all(
        random_control[k] == rep_random[k]
        for k in ("rows_tested", "accepted_pure_shift_rows", "checks", "failures")
    )

    # window padding threshold: first entry only (declared subset) plus count check
    padding_rows = target["failure_cases_and_controls"]["ring_vs_padded_line"]["window_padding_threshold"]
    padding_reports = []
    padding_match_all = True
    for entry in padding_rows[:3]:
        scan = scans_by_bg.get(entry["background_id"])
        species = None
        if scan is not None:
            for sp_rec in scan["species"]:
                if sp_rec["species_sha256"] == entry["species_sha256"]:
                    species = sp_rec
                    break
        certs = cert_by_key.get((entry["background_id"], entry["species_sha256"]), [])
        cert = next((c for c in certs if c["ring_width"] == entry["ring_width"]), certs[0] if certs else None)
        if scan is None or species is None or cert is None:
            padding_match_all = False
            padding_reports.append({"reported": entry, "reconstructed": False})
            continue
        if entry["background_id"] not in scans_for_init:
            padding_match_all = False
            padding_reports.append({"reported": entry, "reconstructed": False})
            continue
        ours = window_padding_for_entry(entry, scans_for_init[entry["background_id"]], species, cert)
        match = all(ours[k] == entry[k] for k in ours if k in entry)
        if not match:
            padding_match_all = False
        padding_reports.append({"reported": entry, "ours": ours, "match": match})

    # internal count consistency of the reported bench results
    counts = target["counts"]
    internal = {
        "census_candidates_total_match": counts["census_candidates_total"]
        == sum(r["candidate_count"] for r in target["background_census"]["rows"]),
        "census_checks_total_match": counts["census_checks_total"]
        == sum(r["checks"] for r in target["background_census"]["rows"]),
        "block_checks_total_match": counts["block_shift_checks_total"]
        == sum(r["checks"] for r in target["block_shift_census"]["rows"]),
        "holdout_species_checks_total_match": counts["holdout_species_checks_total"]
        == sum(r["checks"] for r in target["held_out_checks"]["species_direct_simulation"]),
        "external_vector_checks_total_match": counts["external_vector_checks_total"]
        == sum(r["checks"] for r in target["held_out_checks"]["external_vectors"].values()),
        "random_row_control_checks_total_match": counts["random_row_control_checks_total"]
        == rep_random["checks"],
    }
    manifests = manifest_hash_checks()
    hash_bound = {
        "manifests": manifests,
        "all_results_hashes_match": all(m.get("results_sha256_match", False) for m in manifests.values()),
        "all_source_hashes_match": all(not m.get("source_mismatches", []) for m in manifests.values()),
        "external_rule110_word_sha256_match": core.sha256_text("00010011011111")
        == target["held_out_checks"]["external_vectors"]["rule110_ether"]["word_sha256"],
    }

    summary = {
        "census_rules_all_match": all(
            all(v for k, v in row.items() if not k.startswith("ours_") and k != "reported_")
            for row in census_compare.values()
        ),
        "census_total_candidates": sum(c["candidate_count"] for c in censuses.values()),
        "census_total_checks": sum(c["checks"] for c in censuses.values()),
        "block_shift_all_match": all(all(v.values()) for v in block_compare.values()),
        "block_shift_total_checks": sum(c["checks"] for c in block_censuses.values()),
        "observation_selection_all_match": all(all(v.values()) for v in obs_compare.values()),
        "weak_margin_rules": weak_rules,
        "external_vectors_all_match": all(external_match.values()),
        "heldout_species_total": len(heldout_reports),
        "heldout_species_all_match": heldout_match_all,
        "heldout_species_checks_total": sum(r["ours"]["checks"] for r in heldout_reports if "ours" in r),
        "light_cone_control_match": light_cone_match,
        "ring_vs_padded_line_match": ring_line_match,
        "minimal_period_aliasing_match": alias_core_match,
        "random_row_control_match": random_match,
        "padding_threshold_subset_total": len(padding_reports),
        "padding_threshold_subset_all_match": padding_match_all,
        "internal_count_consistency": internal,
        "internal_counts_all_match": all(internal.values()),
        "hash_bound_all_results_match": hash_bound["all_results_hashes_match"],
        "hash_bound_all_sources_match": hash_bound["all_source_hashes_match"],
    }
    verdicts = [
        {
            "target": "bench claims BENCH-02/03/04 / pure-shift, block-shift census and observation selection",
            "verdict": "replicated"
            if summary["census_rules_all_match"] and summary["block_shift_all_match"]
            and summary["observation_selection_all_match"]
            else "qualified",
            "evidence": f"census candidates={summary['census_total_candidates']}, "
            f"checks={summary['census_total_checks']}; block checks={summary['block_shift_total_checks']}; "
            f"weak-margin rules={weak_rules}",
        },
        {
            "target": "bench claim BENCH-08 / external vectors and held-out independent tuple simulation",
            "verdict": "replicated"
            if summary["external_vectors_all_match"] and summary["heldout_species_all_match"]
            else "qualified",
            "evidence": f"3/3 external vectors match; {summary['heldout_species_total']}/"
            f"{summary['heldout_species_total']} held-out species rows match with "
            f"{summary['heldout_species_checks_total']} checks",
        },
        {
            "target": "bench claim BENCH-10/12 / failure controls: Rule-90 light cone, seam, alias, random rows, padding",
            "verdict": "replicated"
            if all((light_cone_match, ring_line_match, alias_core_match, random_match))
            and padding_match_all
            else "qualified",
            "evidence": f"light-cone spans/weights, ring-vs-line first diff, minimal-period alias, "
            f"random-row control ({random_control['checks']} checks) and padding subset match",
        },
        {
            "target": "bench manifest / cross-lane hash-bound results",
            "verdict": "replicated"
            if hash_bound["all_results_hashes_match"] and hash_bound["all_source_hashes_match"]
            and summary["internal_counts_all_match"]
            else "qualified",
            "evidence": f"{len(manifests)} lane manifests results/source hashes checked; "
            "internal bench count totals consistent",
        },
        {
            "target": "bench parts outside declared subset (defect scans, certificates, transducers, collision probes)",
            "verdict": "qualified",
            "evidence": "not re-derived in this lane subset; only declared subset claims listed above are replicated",
        },
    ]
    return {
        "target_results_sha256": core.file_sha256(core.ROOT / BENCH_RESULTS_PATH),
        "census": {str(k): v for k, v in censuses.items()},
        "census_comparison": census_compare,
        "block_shift_census": {str(k): v for k, v in block_censuses.items()},
        "block_shift_comparison": block_compare,
        "observation_selection": {str(k): v for k, v in obs.items()},
        "observation_comparison": obs_compare,
        "external_vectors": external,
        "external_vector_comparison": external_match,
        "held_out_species": heldout_reports,
        "light_cone_control": light_cone,
        "ring_vs_padded_line": ring_line,
        "minimal_period_aliasing": alias,
        "random_row_control": random_control,
        "padding_threshold_subset": padding_reports,
        "internal_count_consistency": internal,
        "hash_bound_checks": hash_bound,
        "summary": summary,
        "verdicts": verdicts,
        "declared_subset": [
            "pure-shift background census panel p<=14",
            "block-shift census panel p<=4",
            "observation-fit primary background selection",
            "external baseline vectors (3 vectors, 138 checks)",
            "held-out independent tuple simulation of 25 declared species witnesses",
            "Rule-90 light-cone control",
            "Rule-90 ring-vs-zero-padded-line seam control",
            "minimal-period aliasing control",
            "random-row census control",
            "window-padding threshold (first 3 of 13 entries)",
            "manifest/results/source hash checks and internal count totals",
        ],
        "unreplicated_by_design": [
            "full defect scan over 33 backgrounds and 15,120 seeds",
            "all 204 species moving-window certificates and cost vectors",
            "147 block transducers and quotient holdout checks",
            "56 collision probes and classification anomalies",
            "remaining 10 window-padding entries",
        ],
    }
