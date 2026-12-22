"""Adversarial replication of Rule-110 ether/background discovery and catalogue.

All checks are re-derived from the rule and the declared caps.  Target result
JSON is read as data only (no target code imported).
"""

from __future__ import annotations

import hashlib
import math
from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Tuple

from . import core


def signed_residue(x: int, p: int) -> int:
    r = x % p
    return r - p if r > p // 2 else r


def _recursive_dicts_with_word(obj, word: str) -> List[Dict]:
    found: List[Dict] = []
    if isinstance(obj, dict):
        if obj.get("word") == word:
            found.append(obj)
        for v in obj.values():
            found.extend(_recursive_dicts_with_word(v, word))
    elif isinstance(obj, list):
        for v in obj:
            found.extend(_recursive_dicts_with_word(v, word))
    return found


def verify_ether_background(catalog: Dict, all_data: Dict) -> Dict:
    bg = catalog["ether"]["background"]
    ver = catalog["ether"]["verification"]
    word = bg["word"]
    p = int(bg["p"])
    s = int(bg["s"])
    L = int(bg["temporal_period"])
    word_int = core.word_to_int_cell_order(word)

    min_period = core.minimal_spatial_period(word)
    f_word_ring = core.ring_step_int(word_int, p, 110)
    f_word_word = core.int_to_word_cell_order(f_word_ring, p)
    shift_word_ring = core.shift_cells_int(word_int, s, p)
    shift_words = {ss: core.int_to_word_cell_order(core.shift_cells_int(word_int, ss, p), p)
                   for ss in range(p)}
    valid_shifts = [ss for ss, w in shift_words.items() if w == f_word_word]
    unique_shift = valid_shifts == [s]

    # temporal period on the p-ring
    cur = word_int
    period = None
    for t in range(1, p * 4 + 1):
        cur = core.ring_step_int(cur, p, 110)
        if cur == word_int:
            period = t
            break
    formula_checks = 0
    formula_failures = 0
    cur_rows: Dict[int, int] = {0: word_int}
    c = word_int
    for t in range(1, L):
        c = core.ring_step_int(c, p, 110)
        cur_rows[t] = c
    for t in range(L):
        row = cur_rows[t]
        for i in range(p):
            formula_checks += 1
            if ((row >> i) & 1) != int(word[(i - s * t) % p]):
                formula_failures += 1

    # compare catalog verification fields
    catalog_fields_match = {
        "minimal_spatial_period": ver.get("minimal_spatial_period") == min_period,
        "F_word_equals_shift_s_word": ver.get("F_word_equals_shift_s_word") == (f_word_ring == shift_word_ring),
        "F_temporal_period_equals_word": ver.get("F_temporal_period_equals_word") == (period == L),
        "word_sha256": ver.get("word_sha256") == core.sha256_text(word),
        "phase_formula_checks": ver.get("phase_formula_checks") == formula_checks,
        "phase_formula_failures": ver.get("phase_formula_failures") == formula_failures,
        "s_signed": ver.get("s_signed") == signed_residue(s, p),
    }

    # cross-lane background equality from recursively collected dicts
    occurrences = []
    for lane, data in sorted(all_data.items()):
        if lane == "bench":
            continue
        for d in _recursive_dicts_with_word(data, word):
            wp = d.get("p")
            ws = d.get("s", d.get("s_raw", d.get("shift_s")))
            wL = d.get("L", d.get("temporal_period"))
            has_shift = ws is not None
            occurrences.append({
                "lane": lane,
                "p": wp,
                "s": ws,
                "L": wL,
                "pure_shift": d.get("pure_shift", d.get("kind")),
                "has_shift_field": has_shift,
                "matches_p14_s10": (wp == 14 and ws == 10),
            })

    # long-lane background words must be the exact 7-row orbit
    long_bg = all_data.get("rule110_long", {}).get("background", {})
    long_words = long_bg.get("words")
    orbit_words = [core.int_to_word_cell_order(cur_rows[t], p) for t in range(L)]
    long_words_match = long_words == orbit_words
    long_cycle_checks = long_bg.get("cycle_checks")
    long_phase_checks = long_bg.get("phase_formula_checks")

    return {
        "word": word,
        "p": p,
        "s_raw": s,
        "s_signed": signed_residue(s, p),
        "temporal_period_L": L,
        "formula_L": p // math.gcd(p, s),
        "minimal_spatial_period": min_period,
        "unique_shift_in_0_p_minus_1": unique_shift,
        "valid_shifts": valid_shifts,
        "F_word_equals_shift_s_word": f_word_ring == shift_word_ring,
        "temporal_period": period,
        "phase_formula_checks": formula_checks,
        "phase_formula_failures": formula_failures,
        "word_sha256": core.sha256_text(word),
        "word_sha256_matches_catalog": core.sha256_text(word) == ver.get("word_sha256"),
        "orbit_words": orbit_words,
        "long_lane_words_match": long_words_match,
        "long_lane_cycle_checks": long_cycle_checks,
        "long_lane_phase_formula_checks": long_phase_checks,
        "catalog_fields_match": catalog_fields_match,
        "catalog_fields_all_match": all(catalog_fields_match.values()),
        "cross_lane_occurrence_count": len(occurrences),
        "cross_lane_occurrences": occurrences,
        "cross_lane_occurrences_with_shift_field": sum(1 for o in occurrences if o["has_shift_field"]),
        "cross_lane_occurrences_without_shift_field": sum(1 for o in occurrences if not o["has_shift_field"]),
        "cross_lane_all_match": all(o["matches_p14_s10"] for o in occurrences if o["has_shift_field"]) if occurrences else False,
        "status": "replicated"
        if (min_period == 14 and unique_shift and f_word_ring == shift_word_ring
            and period == 7 and formula_failures == 0 and all(catalog_fields_match.values())
            and long_words_match)
        else "qualified",
    }


def pure_shift_census(rule: int, p_max: int) -> Dict:
    """Own enumeration of minimal-period pure-shift backgrounds for p<=p_max."""
    candidates: List[Dict] = []
    checks = 0
    for p in range(1, p_max + 1):
        seen_orbits = set()
        for x in range(1 << p):
            word = core.int_to_word_cell_order(x, p)
            if core.minimal_spatial_period(word) != p:
                continue
            f_x = core.ring_step_int(x, p, rule)
            s_found = None
            for s in range(p):
                checks += 1
                if core.shift_cells_int(x, s, p) == f_x:
                    s_found = s
                    break
            if s_found is None or s_found == 0:
                continue
            canon = core.minimal_word_rotation(word)
            if canon in seen_orbits:
                continue
            seen_orbits.add(canon)
            L = p // math.gcd(p, s_found)
            candidates.append({
                "word": canon,
                "p": p,
                "s": s_found,
                "s_signed": signed_residue(s_found, p),
                "temporal_cycle_length": L,
                "spatial_orbit_size": p // math.gcd(p, s_found),
            })
    candidates.sort(key=lambda c: (c["p"], c["word"]))
    return {"rule": rule, "p_max": p_max, "candidates": candidates, "checks": checks}


def verify_ether_census(catalog: Dict) -> Dict:
    target = catalog["ether"]["census"]
    ours = pure_shift_census(110, int(target["p_max"]))
    t_by_word = {c["word"]: c for c in target["candidates"]}
    o_by_word = {c["word"]: c for c in ours["candidates"]}
    words_equal = sorted(t_by_word) == sorted(o_by_word)
    field_checks = 0
    field_mismatches = []
    for w in sorted(set(t_by_word) & set(o_by_word)):
        tc, oc = t_by_word[w], o_by_word[w]
        for key in ("p", "s", "s_signed", "temporal_cycle_length", "spatial_orbit_size"):
            field_checks += 1
            if tc.get(key) != oc.get(key):
                field_mismatches.append((w, key, tc.get(key), oc.get(key)))
    return {
        "target_candidates": len(target["candidates"]),
        "own_candidates": len(ours["candidates"]),
        "candidate_word_sets_equal": words_equal,
        "field_checks": field_checks,
        "field_mismatches": field_mismatches,
        "own_checks": ours["checks"],
        "target_checks": target.get("checks"),
        "status": "replicated" if words_equal and not field_mismatches else "qualified",
    }


def _lcg_row(seed: int, n: int) -> int:
    state = seed & 0x7FFFFFFF
    x = 0
    for i in range(n):
        state = (1103515245 * state + 12345) & 0x7FFFFFFF
        if (state >> 16) & 1:
            x |= 1 << i
    return x


def verify_observation_selection(catalog: Dict) -> Dict:
    sel = catalog["ether"]["observation_selection"]
    caps = sel["caps"]
    rule = int(caps["rule"])
    n = int(caps["obs_ring_width"])
    horizon = int(caps["obs_horizon"])
    win_lo, win_hi = caps["obs_window"]
    trials = int(caps["obs_trials"])
    seed0 = int(caps["obs_lcg_seed"])
    stride = int(caps["obs_trial_stride"])
    candidates = catalog["ether"]["census"]["candidates"]

    rows_by_trial: List[List[int]] = []
    for trial in range(trials):
        cur = _lcg_row(seed0 + trial * stride, n)
        rows: List[int] = []
        for t in range(horizon):
            if win_lo <= t < win_hi:
                rows.append(cur)
            cur = core.ring_step_int(cur, n, rule)
        rows_by_trial.append(rows)

    own_scores = []
    for cand in candidates:
        p = int(cand["p"])
        s = int(cand["s"])
        if n % p != 0:
            continue
        word = cand["word"]
        agree_cells = 0
        total_cells = 0
        phases: List[int] = []
        fractions: List[str] = []
        for rows in rows_by_trial:
            best_count = -1
            best_phase = 0
            for phase in range(p):
                # ether mask at time t: word[(i - s*t + phase) mod p]
                count = 0
                for idx, row in enumerate(rows):
                    t = win_lo + idx
                    mask = 0
                    for i in range(n):
                        if word[(i - s * t + phase) % p] == "1":
                            mask |= 1 << i
                    count += n - (row ^ mask).bit_count()
                if count > best_count:
                    best_count = count
                    best_phase = phase
            cells = len(rows) * n
            agree_cells += best_count
            total_cells += cells
            phases.append(best_phase)
            fr = Fraction(best_count, cells)
            fractions.append(f"{fr.numerator}/{fr.denominator}")
        own_scores.append({
            "word": word,
            "p": p,
            "s": s,
            "agree_cells": agree_cells,
            "total_cells": total_cells,
            "agreement_fraction": f"{Fraction(agree_cells, total_cells).numerator}/{Fraction(agree_cells, total_cells).denominator}",
            "phase_offset_by_trial": phases,
            "agreement_fraction_by_trial": fractions,
        })
    own_scores.sort(key=lambda r: (-r["agree_cells"], r["p"], r["word"]))
    t_scores = {r["word"]: r for r in sel["scores"]}
    o_scores = {r["word"]: r for r in own_scores}
    checks = 0
    mismatches = []
    for w in sorted(set(t_scores) | set(o_scores)):
        ts = t_scores.get(w)
        os_ = o_scores.get(w)
        if ts is None or os_ is None:
            mismatches.append((w, "missing"))
            continue
        for key in ("p", "s", "agree_cells", "total_cells", "agreement_fraction",
                    "phase_offset_by_trial", "agreement_fraction_by_trial"):
            checks += 1
            if ts.get(key) != os_.get(key):
                mismatches.append((w, key, ts.get(key), os_.get(key)))
    selected_word = own_scores[0]["word"] if own_scores else None
    return {
        "trials": trials,
        "ring_width": n,
        "horizon": horizon,
        "window": [win_lo, win_hi],
        "own_scores": own_scores,
        "target_selected_word": sel.get("selected_word"),
        "own_selected_word": selected_word,
        "selected_word_match": selected_word == sel.get("selected_word"),
        "field_checks": checks,
        "field_mismatches": mismatches,
        "score_exact_match": not mismatches and len(own_scores) == len(sel["scores"]),
        "status": "replicated" if (not mismatches and selected_word == sel.get("selected_word")) else "qualified",
    }


def discover_species_scan(catalog: Dict) -> Dict:
    """Own bounded seed scan replicating the declared A3 scan caps."""
    scan_target = catalog["scan"]
    caps = scan_target["caps"]
    rule = int(caps["rule"])
    p = int(scan_target["background"]["p"])
    s = int(scan_target["background"]["s"])
    word = scan_target["background"]["word"]
    n = p * int(caps["ring_periods"])
    center = n // 2
    horizon = int(caps["horizon"])
    span_max = int(caps["span_max"])
    q_max = int(caps["q_max"])
    min_rigid = int(caps["min_rigid_checks"])
    seed_len_max = int(caps["seed_len_max"])

    base = core.tile_word_int(word, n)
    bases = [base]
    for _ in range(horizon):
        bases.append(core.ring_step_int(bases[-1], n, rule))
    mask = (1 << n) - 1

    def shift_int(x: int, d: int) -> int:
        return core.shift_cells_int(x, d, n)

    def first_last(d: int) -> Tuple[int, int]:
        if not d:
            return -1, -1
        return (d & -d).bit_length() - 1, d.bit_length() - 1

    tested = accepted = empty = 0
    rigidity_checks = 0
    first_shift_checks = 0
    full_shift_checks = 0
    full_shift_failures = 0
    by_len: Dict[str, Dict[str, int]] = {}
    species = {}
    for length in range(1, seed_len_max + 1):
        tl = al = el = 0
        for offset in range(p):
            pos = center + offset
            block_mask = ((1 << length) - 1) << pos
            clear_base = base & ~block_mask
            bg_block = (base >> pos) & ((1 << length) - 1)
            for bits in range(1 << length):
                if bits == bg_block:
                    continue
                init = clear_base | (bits << pos)
                tl += 1
                cur = init
                xs = [0] * (horizon + 1)
                defects = [0] * (horizon + 1)
                for t in range(horizon + 1):
                    xs[t] = cur
                    defects[t] = cur ^ bases[t]
                    if t < horizon:
                        cur = core.ring_step_int(cur, n, rule)
                if defects[horizon] == 0:
                    el += 1
                fl = [first_last(d) for d in defects]
                popc = [d.bit_count() for d in defects]
                hit = None
                max_t0 = horizon - min_rigid - 1
                for t0 in range(max_t0 + 1):
                    d0 = defects[t0]
                    if not d0:
                        continue
                    f0, l0 = fl[t0]
                    if l0 - f0 + 1 > span_max or f0 == 0 or l0 == n - 1:
                        continue
                    q_hi = min(q_max, horizon - t0 - min_rigid + 1)
                    for q in range(1, q_hi + 1):
                        d1 = defects[t0 + q]
                        if not d1 or popc[t0 + q] != popc[t0]:
                            continue
                        f1, _ = fl[t0 + q]
                        d = f1 - f0
                        first_shift_checks += 1
                        if shift_int(d0, d) != d1:
                            continue
                        ok = True
                        for t in range(t0, horizon - q + 1):
                            rigidity_checks += 1
                            dt = defects[t]
                            ft, lt = fl[t]
                            if (not dt or lt - ft + 1 > span_max or ft == 0 or lt == n - 1
                                    or shift_int(dt, d) != defects[t + q]):
                                ok = False
                                break
                        if ok:
                            hit = (t0, q, d)
                            break
                    if hit is not None:
                        break
                if hit is None:
                    continue
                al += 1
                t0, q, d = hit
                full_ok = True
                for t in range(t0, horizon - q + 1):
                    full_shift_checks += 1
                    if shift_int(xs[t], d) != xs[t + q]:
                        full_ok = False
                        break
                if not full_ok:
                    full_shift_failures += 1
                raw_shapes = [core.normalized_support(defects[t0 + r]) for r in range(q)]
                canonical, rot = core.canonical_shape_rotation(raw_shapes)
                key = (q, d, canonical)
                species.setdefault(key, 0)
                species[key] += 1
        by_len[str(length)] = {
            "tested": tl,
            "accepted": al,
            "empty_defect_at_horizon": el,
            "rejected": tl - al,
        }
        tested += tl
        accepted += al
        empty += el
    target_by_len = {k: {kk: vv for kk, vv in v.items()} for k, v in scan_target["by_seed_len"].items()}
    own_by_len = {k: {kk: vv for kk, vv in v.items()} for k, v in by_len.items()}
    scalar_checks = [
        ("seeds_tested", tested, scan_target["seeds_tested"]),
        ("seeds_accepted", accepted, scan_target["seeds_accepted"]),
        ("seeds_rejected", tested - accepted, scan_target["seeds_rejected"]),
        ("seeds_with_empty_defect_at_horizon", empty, scan_target["seeds_with_empty_defect_at_horizon"]),
        ("species_count", len(species), scan_target["species_count"]),
        ("rigidity_checks", rigidity_checks, scan_target["rigidity_checks"]),
        ("first_shift_checks", first_shift_checks, scan_target["first_shift_checks"]),
        ("full_shift_checks", full_shift_checks, scan_target["full_shift_checks"]),
        ("full_shift_failures", full_shift_failures, scan_target["full_shift_failures"]),
    ]
    mismatches = [{"field": a, "own": b, "target": c} for a, b, c in scalar_checks if b != c]
    if own_by_len != target_by_len:
        mismatches.append({"field": "by_seed_len", "own": own_by_len, "target": target_by_len})
    return {
        "caps": {k: caps[k] for k in sorted(caps)},
        "own_scalars": {a: b for a, b, _ in scalar_checks},
        "by_seed_len": by_len,
        "mismatches": mismatches,
        "status": "replicated" if not mismatches else "qualified",
    }


def _witness_row(species: Dict) -> int:
    p = int(species["background"]["p"])
    word = species["background"]["word"]
    n = int(species["ring_width"])
    fh = species["first_hit"]
    row = core.tile_word_int(word, n)
    pos = int(fh["seed_pos"])
    sw = fh["seed_word"]
    for j, ch in enumerate(sw):
        bit = 1 << ((pos + j) % n)
        if ch == "1":
            row |= bit
        else:
            row &= ~bit
    return row


def _balanced_schedules(q: int, d: int) -> List[Tuple[int, ...]]:
    lo = d // q
    hi = lo if d % q == 0 else lo + 1
    count_hi = d - lo * q
    schedules: List[Tuple[int, ...]] = []

    def rec(pos: int, ones_left: int, prefix: List[int]) -> None:
        if pos == q:
            if ones_left == 0:
                schedules.append(tuple(prefix))
            return
        remaining = q - pos
        if remaining == 1:
            if ones_left in (0, 1):
                rec(pos + 1, 0, prefix + [hi if ones_left else lo])
            return
        # place lo
        if ones_left <= remaining - 1:
            rec(pos + 1, ones_left, prefix + [lo])
        # place hi
        if ones_left > 0:
            rec(pos + 1, ones_left - 1, prefix + [hi])

    rec(0, count_hi, [])
    return schedules


def _window_width_for_schedule(supports_can: Sequence[Sequence[int]], offsets: Sequence[int]) -> int:
    lows = []
    highs = []
    for r, sup in enumerate(supports_can):
        lows.append(min(sup) - offsets[r])
        highs.append(max(sup) - offsets[r])
    return max(highs) - min(lows) + 1


def verify_species_catalog(catalog: Dict) -> Dict:
    caps = catalog["caps"]["catalogue"]
    trajectory_horizon = int(caps["trajectory_horizon"])
    spacetime_h = int(caps["spacetime_hash_horizon"])
    field_checks = 0
    field_mismatches: List[Dict] = []
    species_summary: List[Dict] = []

    def check(condition: bool, sid: str, field: str, own, target) -> None:
        nonlocal field_checks
        field_checks += 1
        if not condition:
            field_mismatches.append({"species": sid, "field": field, "own": own, "target": target})

    for sp in catalog["catalogue"]:
        sid = sp["id"]
        n = int(sp["ring_width"])
        bg = sp["background"]
        p = int(bg["p"])
        s = int(bg["s"])
        word = bg["word"]
        q = int(sp["q"])
        d = int(sp["d"])
        t0 = int(sp["first_hit"]["t0"])
        row0 = _witness_row(sp)
        rows = [row0]
        for _ in range(max(trajectory_horizon, spacetime_h)):
            rows.append(core.ring_step_int(rows[-1], n, 110))

        # rule-derived background rows
        bg_rows = [core.background_from_pure_shift(word, p, s, t, n) for t in range(trajectory_horizon + 1)]
        defects = [rows[t] ^ bg_rows[t] for t in range(trajectory_horizon + 1)]
        # verify seed differs from background block and hash fields
        init_word = core.int_to_word_cell_order(row0, n)
        check(core.sha256_text(init_word) == sp["hashes"]["initial_ring_row_sha256"], sid,
              "initial_ring_row_sha256", core.sha256_text(init_word), sp["hashes"]["initial_ring_row_sha256"])
        st_hash = core.sha256_text("\n".join(core.int_to_word_cell_order(rows[t], n)
                                              for t in range(spacetime_h + 1)))
        check(st_hash == sp["hashes"]["spacetime_sha256"], sid, "spacetime_sha256",
              st_hash, sp["hashes"]["spacetime_sha256"])

        raw_shapes = [core.normalized_support(defects[t0 + r]) for r in range(q)]
        canonical, rot = core.canonical_shape_rotation(raw_shapes)
        stored_shapes = tuple(tuple(int(v) for v in sh) for sh in sp["canonical_shape_cycle"])
        check(canonical == stored_shapes, sid, "canonical_shape_cycle", canonical, stored_shapes)
        check(rot == int(sp["canonical_phase_shift_rotations"]), sid, "canonical_phase_shift_rotations",
              rot, sp["canonical_phase_shift_rotations"])
        t_can = int(sp["canonical_t"])
        check(t_can == t0 + rot, sid, "canonical_t", t_can, t0 + rot)
        supports_can = [core.offsets_from_bits(defects[t_can + r]) for r in range(q)]
        sizes = [len(sup) for sup in supports_can]
        spans = [core.span_of_offsets(sup) for sup in supports_can]
        check(sizes == sp["defect_sizes_by_phase"], sid, "defect_sizes_by_phase", sizes, sp["defect_sizes_by_phase"])
        check(spans == sp["defect_spans_by_phase"], sid, "defect_spans_by_phase", spans, sp["defect_spans_by_phase"])
        w_periodic = max(spans)
        check(w_periodic == int(sp["min_window_width_periodic"]), sid, "min_window_width_periodic",
              w_periodic, sp["min_window_width_periodic"])

        # balanced schedule independent minimum search
        stored_inc = tuple(int(v) for v in sp["balanced_schedule_increments"])
        schedules = _balanced_schedules(q, d)
        scored = []
        for inc in schedules:
            offsets = [0]
            for r in range(q - 1):
                offsets.append(offsets[-1] + inc[r])
            if offsets[-1] + inc[q - 1] != d:
                continue
            scored.append((_window_width_for_schedule(supports_can, offsets), inc, offsets))
        best_width, best_inc, best_offsets = min(scored, key=lambda x: (x[0], x[1]))
        check(tuple(stored_inc) == best_inc, sid, "balanced_schedule_increments", stored_inc, best_inc)
        check(best_width == int(sp["min_window_width_balanced"]), sid, "min_window_width_balanced",
              best_width, sp["min_window_width_balanced"])
        offsets = best_offsets
        w = best_width
        a0 = max(max(supports_can[r]) - offsets[r] - w + 1 for r in range(q))
        check(a0 == int(sp["window_anchor_at_t0"]), sid, "window_anchor_at_t0", a0, sp["window_anchor_at_t0"])
        check([int(v) for v in sp["window_offsets_by_phase"]] == offsets, sid, "window_offsets_by_phase",
              offsets, sp["window_offsets_by_phase"])

        window_words: List[int] = []
        natural_inputs: List[int] = []
        relative_supports: List[Tuple[int, ...]] = []
        object_states = []
        for r in range(q):
            a = a0 + offsets[r]
            delta = int(stored_inc[r])
            n_left = max(0, 1 - delta)
            n_right = max(0, 1 + delta)
            x = 0
            for j in range(w):
                if (rows[t_can + r] >> ((a + j) % n)) & 1:
                    x |= 1 << j
            window_words.append(x)
            rel = tuple(o - a for o in supports_can[r])
            relative_supports.append(rel)
            cells = [pos for pos in range(a + delta - 1, a + delta + w + 1)
                     if not (a <= pos <= a + w - 1)]
            u = 0
            for j, pos in enumerate(cells):
                if (rows[t_can + r] >> (pos % n)) & 1:
                    u |= 1 << j
            natural_inputs.append(u)
            object_states.append({
                "phase": r,
                "window_word": core.int_to_word_cell_order(x, w),
                "window_word_int": x,
                "left_edge_bit": x & 1,
                "right_edge_bit": (x >> (w - 1)) & 1,
                "defect_offsets_in_window": list(rel),
                "n_left": n_left,
                "n_right": n_right,
                "natural_input_int": u,
                "natural_input_bits": format(u, f"0{n_left + n_right}b"),
            })

        # window cycle fields
        stored_ww = [int(core.word_to_int_cell_order(ww)) for ww in sp["window_words_cycle"]]
        check(window_words == stored_ww, sid, "window_words_cycle", window_words, stored_ww)
        stored_obj = sp["object_phase_states"]
        check(len(stored_obj) == q, sid, "object_phase_states_len", len(stored_obj), q)
        for r in range(min(q, len(stored_obj))):
            for key, val in object_states[r].items():
                check(stored_obj[r].get(key) == val, sid, f"object_phase_states[{r}].{key}",
                      val, stored_obj[r].get(key))
        # hash serialisations (catalog conventions)
        h_canon = core.sha256_text("|".join(",".join(str(o) for o in sh) for sh in stored_shapes))
        check(h_canon == sp["hashes"]["canonical_shape_cycle_sha256"], sid,
              "canonical_shape_cycle_sha256", h_canon, sp["hashes"]["canonical_shape_cycle_sha256"])
        h_ww = core.sha256_text("|".join(core.int_to_word_cell_order(x, w) for x in window_words))
        check(h_ww == sp["hashes"]["window_word_cycle_sha256"], sid,
              "window_word_cycle_sha256", h_ww, sp["hashes"]["window_word_cycle_sha256"])
        h_rel = core.sha256_text("|".join(",".join(str(o) for o in rel) for rel in relative_supports))
        check(h_rel == sp["hashes"]["defect_support_in_window_cycle_sha256"], sid,
              "defect_support_in_window_cycle_sha256", h_rel, sp["hashes"]["defect_support_in_window_cycle_sha256"])
        h_nat = core.sha256_text("|".join(str(u) for u in natural_inputs))
        check(h_nat == sp["hashes"]["natural_boundary_cycle_sha256"], sid,
              "natural_boundary_cycle_sha256", h_nat, sp["hashes"]["natural_boundary_cycle_sha256"])

        # displacement/velocity and witness translations
        full_shift_checks = 0
        full_shift_failures = 0
        for t in range(t0, trajectory_horizon - q + 1):
            full_shift_checks += 1
            if core.shift_cells_int(rows[t], d, n) != rows[t + q]:
                full_shift_failures += 1
        check(full_shift_failures == 0, sid, "witness_full_shift_failures", full_shift_failures, 0)
        lab_velocity = Fraction(d, q)
        lab_str = str(lab_velocity)
        check(sp["lab_velocity"]["exact"] == lab_str, sid,
              "lab_velocity", lab_str, sp["lab_velocity"]["exact"])
        # target stores raw (d, q) in numerator/denominator while exact is reduced
        check(sp["lab_velocity"]["numerator"] == d and sp["lab_velocity"]["denominator"] == q, sid,
              "lab_velocity.raw_parts", [d, q],
              [sp["lab_velocity"]["numerator"], sp["lab_velocity"]["denominator"]])
        ether_raw = d - s * q
        check(sp["ether_frame"]["raw_displacement_over_q_steps"] == ether_raw, sid,
              "raw_displacement_over_q_steps", ether_raw, sp["ether_frame"]["raw_displacement_over_q_steps"])
        check(sp["ether_frame"]["residue_mod_p"] == ether_raw % p, sid,
              "residue_mod_p", ether_raw % p, sp["ether_frame"]["residue_mod_p"])
        check(sp["ether_frame"]["phase_locked"] == (ether_raw % p == 0), sid,
              "phase_locked", ether_raw % p == 0, sp["ether_frame"]["phase_locked"])

        species_summary.append({
            "id": sid,
            "q": q,
            "d": d,
            "w_periodic": w_periodic,
            "w_balanced": w,
            "lab_velocity": str(lab_velocity),
            "lab_velocity_raw_parts": [d, q],
            "ether_raw": ether_raw,
            "ether_residue": ether_raw % p,
            "witness_shift_checks": full_shift_checks,
            "witness_shift_failures": full_shift_failures,
        })

    # reflection: rule 110 reflected is rule 124; no partner in catalogue
    reflected_rule = sum(core.eca_rule_output(110, h, c, l) << (4 * l + 2 * c + h)
                         for l in range(2) for c in range(2) for h in range(2))
    check(reflected_rule == 124, "-", "reflected_rule", reflected_rule, 124)
    # self-reflection partner search on stored reflected shape cycles
    partners = 0
    for sp in catalog["catalogue"]:
        refl = tuple(tuple(int(v) for v in sh) for sh in sp["reflection"]["reflected_shape_cycle"])
        # compare canonical reflected cycle against every catalogued species (up to rotation)
        for other in catalog["catalogue"]:
            osh = tuple(tuple(int(v) for v in sh) for sh in other["canonical_shape_cycle"])
            if other["q"] == sp["q"] and other["d"] == sp["d"]:
                rots = [osh[r:] + osh[:r] for r in range(len(osh))]
                if refl in rots:
                    partners += 1
    check(partners == 0, "-", "reflection_partner_count", partners, 0)

    return {
        "species_checked": len(catalog["catalogue"]),
        "field_checks": field_checks,
        "field_mismatches": field_mismatches,
        "species_summary": species_summary,
        "reflected_rule": reflected_rule,
        "reflection_partners": partners,
        "status": "replicated" if not field_mismatches else "qualified",
    }


def verify_alternative_conventions(catalog: Dict) -> Dict:
    """Explicit tests under reversed bit order, ether-phase shift, sign flip."""
    bg = catalog["ether"]["background"]
    word = bg["word"]
    p = int(bg["p"])
    s = int(bg["s"])
    x = core.word_to_int_cell_order(word)

    # 1. Reversed cell-order bit convention
    rev_word = word[::-1]
    rev_x = core.word_to_int_cell_order(rev_word)
    f_rev_110 = core.ring_step_int(rev_x, p, 110)
    rev_shifts_110 = [ss for ss in range(p)
                      if core.shift_cells_int(rev_x, ss, p) == f_rev_110]
    f_rev_124 = core.ring_step_int(rev_x, p, 124)
    rev_shifts_124 = [ss for ss in range(p)
                      if core.shift_cells_int(rev_x, ss, p) == f_rev_124]
    # 2. Spatial ether phase rotation of base word
    phase_checks = 0
    phase_failures = 0
    for r in range(p):
        rotated = word[r:] + word[:r]
        # rotated word corresponds to shift_{s}(rotated) because F is translation equivariant
        rot_x = core.word_to_int_cell_order(rotated)
        phase_checks += 1
        if core.ring_step_int(rot_x, p, 110) != core.shift_cells_int(rot_x, s, p):
            phase_failures += 1
    # witness rotation robustness on all 12 species
    rotation_checks = 0
    rotation_failures = 0
    for sp in catalog["catalogue"]:
        n = int(sp["ring_width"])
        q = int(sp["q"])
        d = int(sp["d"])
        t0 = int(sp["first_hit"]["t0"])
        t_can = int(sp["canonical_t"])
        row0 = _witness_row(sp)
        rows = [row0]
        for _ in range(96):
            rows.append(core.ring_step_int(rows[-1], n, 110))
        bg_rows = [core.background_from_pure_shift(word, p, s, t, n) for t in range(97)]
        stored_shapes = tuple(tuple(int(v) for v in sh) for sh in sp["canonical_shape_cycle"])
        for rot in range(p):
            rot_rows = [core.shift_cells_int(rw, rot, n) for rw in rows]
            rot_bg = [core.shift_cells_int(bg_rows[t], rot, n) for t in range(97)]
            rot_def = [rot_rows[t] ^ rot_bg[t] for t in range(97)]
            raw_shapes = [core.normalized_support(rot_def[t0 + r]) for r in range(q)]
            canonical, rrot = core.canonical_shape_rotation(raw_shapes)
            rotation_checks += 1
            if canonical != stored_shapes:
                rotation_failures += 1
            if core.shift_cells_int(rot_rows[t_can], d, n) != rot_rows[t_can + q]:
                rotation_failures += 1
    # 3. Alternative shift-sign convention S_alt_v[i] = x[(i + v) mod p]
    alt_s = (-s) % p  # 4
    alt_shift_x = 0
    for i in range(p):
        if word[(i + alt_s) % p] == "1":
            alt_shift_x |= 1 << i
    alt_holds = alt_shift_x == core.ring_step_int(x, p, 110)
    # phase-lock congruence under sign-flipped shift convention: e + alt_s*q == 0 mod p
    alt_congruence_checks = []
    for sp in catalog["catalogue"]:
        q = int(sp["q"])
        d = int(sp["d"])
        alt_congruence_checks.append({
            "id": sp["id"],
            "alt_s": alt_s,
            "e_plus_alt_s_q_mod_p": (d + alt_s * q) % p,
            "phase_locked": (d + alt_s * q) % p == 0,
        })
    # 4. lab vs ether velocity reference table
    velocity_reference = []
    for sp in catalog["catalogue"]:
        q = int(sp["q"])
        d = int(sp["d"])
        raw = d - s * q
        velocity_reference.append({
            "id": sp["id"],
            "lab_velocity": f"{Fraction(d, q).numerator}/{Fraction(d, q).denominator}",
            "raw_ether_displacement_over_q": raw,
            "raw_ether_velocity": f"{Fraction(raw, q).numerator}/{Fraction(raw, q).denominator}",
            "ether_residue_mod_p": raw % p,
            "catalog_lifted_velocity_exact": sp["ether_frame"]["lifted_velocity_exact"],
        })
    return {
        "reversed_bit_order": {
            "reversed_word": rev_word,
            "rule110_pure_shift_shifts": rev_shifts_110,
            "rule124_pure_shift_shifts": rev_shifts_124,
            "rule110_still_pure_shift": bool(rev_shifts_110),
            "conclusion": "cell-order reversal is not a symmetry of rule 110; it maps to rule 124",
            "original_word_sha256": core.sha256_text(word),
            "reversed_word_sha256": core.sha256_text(rev_word),
        },
        "ether_phase_rotation": {
            "base_word_rotation_checks": phase_checks,
            "base_word_rotation_failures": phase_failures,
            "witness_rotation_checks": rotation_checks,
            "witness_rotation_failures": rotation_failures,
        },
        "shift_sign_convention": {
            "original_raw_s": s,
            "signed_s": signed_residue(s, p),
            "alt_shift_sign_raw_s": alt_s,
            "alt_shift_holds": alt_holds,
            "phase_lock_congruence_under_alt": alt_congruence_checks,
            "all_alt_congruences_hold": all(c["phase_locked"] for c in alt_congruence_checks),
        },
        "velocity_reference": velocity_reference,
        "velocity_reference_note": (
            "lab velocity d/q is convention-free; raw ether-frame drift is (d - s*q)/q = -28/3 for q=3 "
            "species (and -10 for the q=7 species), while the catalog field lifted_velocity_exact=0 is "
            "(signed residue mod p)/q, i.e. the phase-lock residue lift, not the raw ether-frame drift on the full ring"
        ),
        "status": "replicated" if (phase_failures == 0 and rotation_failures == 0 and alt_holds
                                   and all(c["phase_locked"] for c in alt_congruence_checks)) else "qualified",
    }
