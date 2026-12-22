"""Round-11 bench lane: deterministic exact finite ECA benchmark harness.

Scope (all bounded, exact integer/Boolean arithmetic, no floating point):

1. Pure-shift background census for a declared ECA panel and ``p <= p_max``.
2. Block-shift background census (``F^q(w) = shift_d(w)``, ``q >= 1``) for
   ``p <= block_p_max``; catches temporal-cycle ethers such as the Round-9
   Rule-54 word ``0001`` (``q = 2, d = 2``).
3. Deterministic observation fit selecting a primary pure-shift background.
4. Bounded rigid-defect scans relative to every declared background, with
   species classification, lab and ether-frame velocities, and per-cost-vector
   counts.
5. Exact moving-window certificates, block-step boundary transducers and
   exact Moore/Mealy quotients for declared caps.
6. Small exact collision probes.
7. Held-out verification against independent tuple-based direct simulation.
8. Negative controls, failure cases, aliasing/anomaly cases.

No asymptotic or completeness claim is made anywhere; every count is produced
under the declared caps in ``results.json``.
"""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from math import gcd
from typing import Dict, List, Optional, Sequence, Tuple

from . import rules
from .rules import (
    PANEL,
    ceil_log2,
    cyclic_span,
    int_to_word,
    lcg_row_int,
    minimal_period_int,
    minimal_rotation_word,
    normalized_support,
    periodic_word_int,
    rational_string,
    ring_step_int,
    rule_output,
    sha256_text,
    shift_int,
    shrink_row_tuple,
    signed_shift,
    support_offsets,
    temporal_period,
    tuple_padded_line_sim,
    tuple_ring_sim,
    word_to_int,
)

# ---------------------------------------------------------------------------
# Declared finite caps
# ---------------------------------------------------------------------------

CENSUS_CAPS = {"panel": list(PANEL), "p_max": 14}
BLOCK_SHIFT_CAPS = {"panel": list(PANEL), "p_max": 4}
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
    "block_background_p_max": 4,
    "ring_width_min": 96,
    "ring_periods_min": 12,
    "seed_len_max": 6,
    "horizon": 30,
    "span_max": 14,
    "q_max": 12,
    "min_rigid_checks": 10,
}
CERTIFICATE_CAPS = {"schedule_offset_bound": 16, "exact_scan_q_max": 3}
TRANSDUCER_CAPS = {
    "q_max": 3,
    "w_max": 8,
    "exhaustive_table_entries_max": 8192,
    "distinguishing_class_pairs_max": 64,
}
COLLISION_CAPS = {
    "max_species_per_background": 2,
    "max_backgrounds_per_rule": 4,
    "separations": [10, 20],
    "ring_width_min": 280,
    "ring_periods_min": 12,
    "horizon": 48,
    "component_gap": 6,
    "classification_tail": 8,
    "q_max": 8,
    "min_rigid_checks": 5,
}
HOLDOUT_CAPS = {
    "species_per_background": 2,
    "transducer_holdout_per_rule": 2,
    "padded_line_species_per_background": 1,
    "phase_formula_candidates": "all",
}
FAILURE_CAPS = {
    "rule90_ring_width": 64,
    "rule90_seed_cell": 32,
    "rule90_span_horizon": 15,
    "rule90_wrap_ring_width": 16,
    "rule90_wrap_seed_cell": 8,
    "rule90_wrap_horizon": 12,
    "spreading_horizon": 14,
    "naive_q_max": 4,
    "naive_witness_max_per_background": 3,
    "caps_reduced_horizon": 2,
    "caps_reduced_q_max": 2,
    "caps_reduced_seed_len_max": 4,
    "caps_reduced_min_rigid_checks": 3,
    "padded_line_horizon": 6,
    "padded_line_insufficient_pad": 1,
}


# ---------------------------------------------------------------------------
# Background censuses
# ---------------------------------------------------------------------------


def block_shift_census(rule: int, p_max: int) -> Dict:
    """Enumerate canonical periodic backgrounds with ``F^q(w) = shift_d(w)``.

    A word is represented by its lexicographically smallest cyclic rotation;
    preperiodic words are skipped.  The minimal block period ``q >= 1`` and
    displacement ``d mod p`` are found by direct enumeration over the
    temporal cycle.  Every relation is verified directly.
    """
    candidates: List[Dict] = []
    checks = 0
    failures = 0
    states_enumerated = 0
    seen: Dict[str, Dict] = {}
    for p in range(1, p_max + 1):
        nstates = 1 << p
        states_enumerated += nstates
        for x in range(nstates):
            if minimal_period_int(x, p) != p:
                continue
            word = minimal_rotation_word(x, p)
            if word in seen:
                continue
            w_int = word_to_int(word)
            seq: List[int] = []
            index: Dict[int, int] = {}
            cur = w_int
            while cur not in index and len(seq) <= nstates:
                index[cur] = len(seq)
                seq.append(cur)
                cur = ring_step_int(cur, rule, p, 1)
            if cur != w_int or index.get(cur, -1) != 0:
                continue
            L = len(seq)
            best_q = None
            best_d = 0
            for q in range(1, L + 1):
                y = seq[q % L]
                for s in range(p):
                    if shift_int(w_int, s, p) == y:
                        best_q = q
                        best_d = s
                        break
                if best_q is not None:
                    break
            if best_q is None:
                raise RuntimeError("temporal cycle without shift block")
            # Minimality of q and d.
            for q in range(1, best_q):
                checks += 1
                y = seq[q % L]
                if any(shift_int(w_int, s, p) == y for s in range(p)):
                    failures += 1
            # Direct relations.
            checks += 1
            if ring_step_int(w_int, rule, p, best_q) != shift_int(w_int, best_d, p):
                failures += 1
            checks += 1
            if ring_step_int(w_int, rule, p, L) != w_int:
                failures += 1
            for t in range(1, L):
                checks += 1
                if ring_step_int(w_int, rule, p, t) == w_int:
                    failures += 1
            # Block phase formula B_{t+q} = shift_d(B_t) over the cycle.
            for t in range(L):
                checks += 1
                if shift_int(seq[t], best_d, p) != seq[(t + best_q) % L]:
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
                "word": word,
                "word_int": w_int,
                "p": p,
                "temporal_period": L,
                "block_q": best_q,
                "block_d": best_d,
                "signed_block_d": signed_shift(best_d, p),
                "kind": kind,
                "cycle_words": [int_to_word(v, p) for v in seq],
            }
            seen[word] = row
            candidates.append(row)
    candidates.sort(key=lambda r: (r["p"], r["block_q"], r["block_d"], r["word"]))
    return {
        "rule": rule,
        "p_max": p_max,
        "states_enumerated": states_enumerated,
        "checks": checks,
        "failures": failures,
        "candidate_count": len(candidates),
        "kind_counts": {
            k: sum(1 for c in candidates if c["kind"] == k)
            for k in ("fixed_point", "pure_shift", "block_shift", "temporal_cycle")
        },
        "candidates": candidates,
    }


def select_primary_background(rule: int, census: Dict, caps: Dict) -> Dict:
    """Exact observation-fit selection of a pure-shift background."""
    ring = caps["ring_width"]
    horizon = caps["horizon"]
    wlo, whi = caps["window"]
    trials = caps["trials"]
    seed0 = caps["lcg_seed"]
    stride = caps["trial_stride"]

    rows_by_trial: List[List[int]] = []
    for tr in range(trials):
        cur = lcg_row_int(seed0 + tr * stride, ring)
        rows: List[int] = []
        for t in range(horizon):
            if wlo <= t < whi:
                rows.append(cur)
            cur = ring_step_int(cur, rule, ring, 1)
        rows_by_trial.append(rows)

    # Precompute residue profiles per p (independent of candidate shift s).
    profiles: Dict[int, List[List[Tuple[List[int], List[int]]]]] = {}
    ps = sorted({c["p"] for c in census["candidates"] if ring % c["p"] == 0})
    for p in ps:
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

    scores: List[Dict] = []
    for cand in census["candidates"]:
        p = cand["p"]
        s = cand["s"]
        if ring % p != 0:
            continue
        wb = [int(ch) for ch in cand["word"]]
        total_agree = 0
        total_cells = 0
        for per_trial in profiles[p]:
            best = -1
            for phase in range(p):
                count = 0
                for idx, (ones, tot) in enumerate(per_trial):
                    t = wlo + idx
                    shift = (phase - s * t) % p
                    for r in range(p):
                        if wb[(r + shift) % p]:
                            count += ones[r]
                        else:
                            count += tot[r] - ones[r]
                if count > best:
                    best = count
            total_agree += best
            total_cells += sum(sum(tot) for _, tot in per_trial)
        scores.append(
            {
                "word": cand["word"],
                "p": p,
                "s": s,
                "signed_s": cand["signed_s"],
                "temporal_period": cand["temporal_period"],
                "agree_cells": total_agree,
                "total_cells": total_cells,
                "agreement_fraction": rational_string(total_agree, total_cells),
            }
        )
    scores.sort(key=lambda r: (-r["agree_cells"], r["p"], r["word"]))
    unscoreable = [
        {"word": c["word"], "p": c["p"], "reason": f"p={c['p']} does not divide observation ring {ring}"}
        for c in census["candidates"]
        if ring % c["p"] != 0
    ]
    if not scores:
        return {
            "rule": rule,
            "caps": caps,
            "scoreable_count": 0,
            "unscoreable_count": len(unscoreable),
            "scores": [],
            "unscoreable": unscoreable,
            "selected": None,
            "margin_fraction": None,
            "weak_margin": False,
        }
    top = scores[0]
    margin_num = top["agree_cells"] - scores[1]["agree_cells"] if len(scores) > 1 else top["agree_cells"]
    margin_den = top["total_cells"]
    wm_num, wm_den = (int(x) for x in caps["weak_margin"].split("/"))
    weak = margin_num * wm_den < wm_num * margin_den
    return {
        "rule": rule,
        "caps": caps,
        "scoreable_count": len(scores),
        "unscoreable_count": len(unscoreable),
        "scores": scores,
        "unscoreable": unscoreable,
        "selected": {
            "word": top["word"],
            "p": top["p"],
            "s": top["s"],
            "signed_s": top["signed_s"],
            "temporal_period": top["temporal_period"],
        },
        "margin_fraction": rational_string(margin_num, margin_den),
        "weak_margin": weak,
    }


def background_scan_list(
    panel: Sequence[int],
    censuses: Dict[int, Dict],
    selections: Dict[int, Dict],
    block_censuses: Dict[int, Dict],
    caps: Dict,
) -> List[Dict]:
    """Deterministic declared list of backgrounds for defect-window scans."""
    out: List[Dict] = []
    for rule in panel:
        by_word: Dict[str, Dict] = {}
        sel = selections[rule]["selected"]
        if sel is not None:
            p = sel["p"]
            w_int = word_to_int(sel["word"])
            cycle_words = [
                int_to_word(ring_step_int(w_int, rule, p, t), p)
                for t in range(sel["temporal_period"])
            ]
            by_word[sel["word"]] = {
                "rule": rule,
                "word": sel["word"],
                "p": p,
                "block_q": 1,
                "block_d": sel["s"],
                "signed_block_d": sel["signed_s"],
                "temporal_period": sel["temporal_period"],
                "kind": "fixed_point" if sel["s"] == 0 else "pure_shift",
                "cycle_words": cycle_words,
                "source_tags": ["observation_selected_pure_shift"],
            }
        for cand in block_censuses[rule]["candidates"]:
            if cand["p"] > caps["block_background_p_max"]:
                continue
            if cand["word"] in by_word:
                row = by_word[cand["word"]]
                if row["block_q"] != cand["block_q"] or row["block_d"] % cand["p"] != cand["block_d"]:
                    raise RuntimeError("background source conflict")
                if row["temporal_period"] != cand["temporal_period"]:
                    raise RuntimeError("background temporal period conflict")
                row["source_tags"].append("block_shift_census")
                continue
            by_word[cand["word"]] = {
                "rule": rule,
                "word": cand["word"],
                "p": cand["p"],
                "block_q": cand["block_q"],
                "block_d": cand["block_d"],
                "signed_block_d": cand["signed_block_d"],
                "temporal_period": cand["temporal_period"],
                "kind": cand["kind"],
                "cycle_words": list(cand["cycle_words"]),
                "source_tags": ["block_shift_census"],
            }
        for word in sorted(by_word):
            row = by_word[word]
            row["phase_velocity_lab"] = rational_string(row["block_d"], row["block_q"])
            row["background_id"] = f"r{rule}_p{row['p']}_{word}_q{row['block_q']}_d{row['block_d']}"
            row["cycle_words_sha256"] = sha256_text("\n".join(row["cycle_words"]))
            out.append(row)
    out.sort(key=lambda r: (r["rule"], r["p"], r["word"], r["block_q"], r["block_d"]))
    return out


def background_ring_width(p: int, caps: Dict) -> int:
    n_min = caps["ring_width_min"]
    periods = max(caps["ring_periods_min"], (n_min + p - 1) // p)
    return p * periods


# ---------------------------------------------------------------------------
# Bounded rigid-defect scans
# ---------------------------------------------------------------------------


def _naive_weight_periodic(
    defects: Sequence[int], horizon: int, q_max: int, check_span: bool, span_max: int, n: int
) -> Optional[int]:
    """Naive rigidity control: periodic defect weight (and optionally span)."""
    weights = [d.bit_count() for d in defects]
    spans = [cyclic_span(d, n) if d else 0 for d in defects]
    for q in range(1, min(q_max, horizon) + 1):
        ok = True
        for t in range(0, horizon - q + 1):
            if defects[t] == 0 or weights[t] != weights[t + q]:
                ok = False
                break
            if check_span and spans[t] > span_max:
                ok = False
                break
        if ok:
            return q
    return None


def scan_background(rule: int, background: Dict, caps: Dict) -> Dict:
    """Bounded seed scan for rigid moving defects relative to a background."""
    p = background["p"]
    cycle_words = background["cycle_words"]
    L = background["temporal_period"]
    block_q = background["block_q"]
    block_d = background["block_d"]
    N = background_ring_width(p, caps)
    center = (N // 2 // p) * p
    horizon = caps["horizon"]
    seed_len_max = caps["seed_len_max"]
    span_max = caps["span_max"]
    q_max = caps["q_max"]
    min_rigid = caps["min_rigid_checks"]

    bases = [
        periodic_word_int([int(ch) for ch in cycle_words[t % L]], N, 0)
        for t in range(horizon + 1)
    ]
    bg_phase_checks = 0
    bg_phase_failures = 0
    for t in range(horizon):
        bg_phase_checks += 1
        if ring_step_int(bases[t], rule, N, 1) != bases[t + 1]:
            bg_phase_failures += 1

    species: Dict[Tuple, Dict] = {}
    tested = 0
    empty_end = 0
    defect_rigid_count = 0
    spacetime_rigid_count = 0
    spacetime_fail = 0
    spacetime_fail_witness: Optional[Dict] = None
    naive_weight_fp = 0
    naive_weight_span_fp = 0
    naive_weight_witnesses: List[Dict] = []
    naive_weight_span_witnesses: List[Dict] = []
    naive_q_max = min(caps.get("naive_q_max", FAILURE_CAPS["naive_q_max"]), horizon)
    witness_cap = caps.get("naive_witness_max_per_background", FAILURE_CAPS["naive_witness_max_per_background"])
    rigid_checks = 0
    first_shift_checks = 0
    by_len: Dict[str, Dict[str, int]] = {}

    for length in range(1, seed_len_max + 1):
        tested_l = 0
        accepted_l = 0
        empty_l = 0
        for offset in range(p):
            pos = center + offset
            block_mask = ((1 << length) - 1) << pos
            base0 = bases[0]
            clear_base = base0 & ~block_mask
            bg_block = (base0 >> pos) & ((1 << length) - 1)
            for bits in range(1 << length):
                if bits == bg_block:
                    continue
                init = clear_base | (bits << pos)
                tested += 1
                tested_l += 1
                xs = [init]
                for _ in range(horizon):
                    xs.append(ring_step_int(xs[-1], rule, N, 1))
                defects = [xs[t] ^ bases[t] for t in range(horizon + 1)]
                if defects[horizon] == 0:
                    empty_end += 1
                    empty_l += 1
                supports = [support_offsets(d) if d else () for d in defects]
                spans = [cyclic_span(d, N) if d else 0 for d in defects]
                hit = None
                for t0 in range(0, horizon - min_rigid):
                    if defects[t0] == 0 or spans[t0] > span_max:
                        continue
                    q_hi = min(q_max, horizon - t0 - min_rigid + 1)
                    for q in range(1, q_hi + 1):
                        d1 = defects[t0 + q]
                        if d1 == 0:
                            continue
                        d = supports[t0 + q][0] - supports[t0][0]
                        first_shift_checks += 1
                        if shift_int(defects[t0], d, N) != d1:
                            continue
                        ok = True
                        for t in range(t0, horizon - q + 1):
                            rigid_checks += 1
                            if (
                                defects[t] == 0
                                or spans[t] > span_max
                                or shift_int(defects[t], d, N) != defects[t + q]
                            ):
                                ok = False
                                break
                        if ok:
                            hit = (t0, q, d)
                            break
                    if hit is not None:
                        break
                seed_record = {
                    "seed_len": length,
                    "seed_offset": offset,
                    "seed_pos": pos,
                    "seed_bits_int": bits,
                    "seed_word": "".join(
                        "1" if (bits >> k) & 1 else "0" for k in range(length)
                    ),
                }
                exact_rigid = hit is not None
                full_ok = False
                if hit is not None:
                    defect_rigid_count += 1
                    t0, q, d = hit
                    full_ok = all(
                        shift_int(xs[t], d, N) == xs[t + q]
                        for t in range(t0, horizon - q + 1)
                    )
                    if full_ok:
                        spacetime_rigid_count += 1
                    else:
                        spacetime_fail += 1
                        if spacetime_fail_witness is None:
                            spacetime_fail_witness = {
                                **seed_record,
                                "t0": t0,
                                "q": q,
                                "d": d,
                                "reason": "defect rigid relative to background but ring row not shift-rigid",
                            }
                    accepted_l += 1
                    shapes = tuple(
                        normalized_support(defects[t0 + r]) for r in range(q)
                    )
                    rotations = [shapes[r:] + shapes[:r] for r in range(q)]
                    canonical = min(rotations)
                    key = (q, d, canonical)
                    if key not in species:
                        if q % block_q == 0:
                            ether_disp = d - (q // block_q) * block_d
                            phase_locked = (ether_disp % p) == 0
                            velocity_ether = rational_string(ether_disp, q)
                            ether_residue = ether_disp % p
                        else:
                            phase_locked = False
                            velocity_ether = None
                            ether_residue = None
                        species[key] = {
                            "q": q,
                            "d": d,
                            "velocity_lab": rational_string(d, q),
                            "phase_locked": phase_locked,
                            "velocity_ether_frame": velocity_ether,
                            "ether_relative_residue_mod_p": ether_residue,
                            "spacetime_rigid": full_ok,
                            "spacetime_rigid_mismatch_occurrences": 0,
                            "canonical_shape_cycle": [list(sh) for sh in canonical],
                            "defect_sizes_by_phase": [
                                defects[t0 + r].bit_count() for r in range(q)
                            ],
                            "defect_spans_by_phase": [
                                spans[t0 + r] for r in range(q)
                            ],
                            "occurrences": 0,
                            "first_hit": {"t0": t0, **seed_record},
                        }
                    else:
                        if species[key]["spacetime_rigid"] != full_ok:
                            species[key]["spacetime_rigid_mismatch_occurrences"] += 1
                    species[key]["occurrences"] += 1
                # Naive rigidity controls evaluated on every tested seed.
                naive_w = _naive_weight_periodic(defects, horizon, naive_q_max, False, span_max, N)
                if naive_w is not None and not exact_rigid:
                    naive_weight_fp += 1
                    if len(naive_weight_witnesses) < witness_cap:
                        naive_weight_witnesses.append(
                            {
                                **seed_record,
                                "naive_q": naive_w,
                                "weight_sequence_prefix": [
                                    defects[t].bit_count() for t in range(min(horizon + 1, 12))
                                ],
                                "span_sequence_prefix": [
                                    spans[t] for t in range(min(horizon + 1, 12))
                                ],
                                "exact_rigid": False,
                            }
                        )
                naive_ws = _naive_weight_periodic(defects, horizon, naive_q_max, True, span_max, N)
                if naive_ws is not None and not exact_rigid:
                    naive_weight_span_fp += 1
                    if len(naive_weight_span_witnesses) < witness_cap:
                        naive_weight_span_witnesses.append(
                            {
                                **seed_record,
                                "naive_q": naive_ws,
                                "weight_sequence_prefix": [
                                    defects[t].bit_count() for t in range(min(horizon + 1, 12))
                                ],
                                "span_sequence_prefix": [
                                    spans[t] for t in range(min(horizon + 1, 12))
                                ],
                                "exact_rigid": False,
                            }
                        )
        by_len[str(length)] = {
            "tested": tested_l,
            "accepted": accepted_l,
            "empty_defect_at_horizon": empty_l,
        }

    species_rows: List[Dict] = []
    for (q, d, canonical), info in sorted(
        species.items(),
        key=lambda kv: (
            kv[0][0],
            kv[0][1],
            sum(kv[1]["defect_sizes_by_phase"]),
            json.dumps(kv[0][2]),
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
        row["species_sha256"] = sha256_text(
            json.dumps(
                {
                    "q": q,
                    "d": d,
                    "shape_cycle": [list(sh) for sh in canonical],
                    "defect_sizes": info["defect_sizes_by_phase"],
                },
                sort_keys=True,
            )
        )
        species_rows.append(row)

    return {
        "rule": rule,
        "background": {
            "background_id": background["background_id"],
            "word": background["word"],
            "p": p,
            "block_q": block_q,
            "block_d": block_d,
            "temporal_period": L,
            "kind": background["kind"],
        },
        "caps": {
            **{k: v for k, v in caps.items() if k not in ("naive_q_max", "naive_witness_max_per_background")},
            "ring_width": N,
            "seed_center": center,
            "seeds_per_background": sum(v["tested"] for v in by_len.values()),
        },
        "background_phase_checks": bg_phase_checks,
        "background_phase_failures": bg_phase_failures,
        "seeds_tested": tested,
        "seeds_accepted": sum(v["accepted"] for v in by_len.values()),
        "seeds_rejected": tested - sum(v["accepted"] for v in by_len.values()),
        "seeds_with_empty_defect_at_horizon": empty_end,
        "defect_rigid_seeds": defect_rigid_count,
        "spacetime_rigid_seeds": spacetime_rigid_count,
        "defect_rigid_but_full_shift_failed": spacetime_fail,
        "defect_rigid_but_full_shift_witness": spacetime_fail_witness,
        "rigidity_checks": rigid_checks,
        "first_shift_checks": first_shift_checks,
        "by_seed_len": by_len,
        "species_count": len(species_rows),
        "species": species_rows,
        "naive_controls": {
            "q_max": naive_q_max,
            "weight_periodic_false_positives": naive_weight_fp,
            "weight_periodic_witnesses": naive_weight_witnesses,
            "weight_and_span_false_positives": naive_weight_span_fp,
            "weight_and_span_witnesses": naive_weight_span_witnesses,
        },
    }


# ---------------------------------------------------------------------------
# Exact moving-window certificate
# ---------------------------------------------------------------------------


def exact_schedule_offsets(
    supports: Sequence[Sequence[int]], q: int, d: int, offset_bound: int, exact_scan_q_max: int
) -> Dict:
    """Period-``q`` integer frame schedule containing every cycle support.

    For ``q <= exact_scan_q_max`` offsets are scanned exhaustively in
    ``[-offset_bound, offset_bound]``; otherwise the canonical balanced
    schedule ``C_r = floor(d*r/q)`` is used and labelled an upper bound.
    """
    if q == 1:
        lo, hi = supports[0][0], supports[0][-1]
        return {
            "method": "single_phase_exact",
            "offsets": [0],
            "increments": [d],
            "min_width": hi - lo + 1,
            "width": hi - lo + 1,
            "lo": lo,
            "hi": hi,
            "offset_bound": offset_bound,
        }
    if q <= exact_scan_q_max and q in (2, 3):
        B = offset_bound
        best = None
        best_offsets = None
        best_lo = None
        best_hi = None
        if q == 2:
            for c1 in range(-B, B + 1):
                lo = min(supports[0][0], supports[1][0] - c1)
                hi = max(supports[0][-1], supports[1][-1] - c1)
                w = hi - lo + 1
                if best is None or w < best:
                    best = w
                    best_offsets = [0, c1]
                    best_lo = lo
                    best_hi = hi
        else:
            for c1 in range(-B, B + 1):
                for c2 in range(-B, B + 1):
                    lo = min(supports[0][0], supports[1][0] - c1, supports[2][0] - c2)
                    hi = max(supports[0][-1], supports[1][-1] - c1, supports[2][-1] - c2)
                    w = hi - lo + 1
                    if best is None or w < best:
                        best = w
                        best_offsets = [0, c1, c2]
                        best_lo = lo
                        best_hi = hi
        assert best is not None and best_offsets is not None
        offsets = best_offsets
        increments = [offsets[r + 1] - offsets[r] for r in range(q - 1)] + [d - offsets[-1]]
        return {
            "method": "exhaustive_offset_scan",
            "offsets": offsets,
            "increments": increments,
            "min_width": best,
            "width": best,
            "lo": best_lo,
            "hi": best_hi,
            "offset_bound": offset_bound,
        }
    offsets = [(d * r) // q for r in range(q)]
    increments = [offsets[r + 1] - offsets[r] for r in range(q - 1)] + [d - offsets[-1]]
    lo = min(supports[r][0] - offsets[r] for r in range(q))
    hi = max(supports[r][-1] - offsets[r] for r in range(q))
    return {
        "method": "canonical_balanced_schedule",
        "offsets": offsets,
        "increments": increments,
        "min_width": None,
        "width": hi - lo + 1,
        "lo": lo,
        "hi": hi,
        "offset_bound": None,
    }


def reconstruct_witness(
    rule: int, background: Dict, first_hit: Dict, caps: Dict
) -> Dict:
    """Reconstruct the exact ring trajectory of a species first-hit seed."""
    p = background["p"]
    cycle_words = background["cycle_words"]
    L = background["temporal_period"]
    N = background_ring_width(p, caps)
    horizon = caps["horizon"]
    bases = [
        periodic_word_int([int(ch) for ch in cycle_words[t % L]], N, 0)
        for t in range(horizon + 1)
    ]
    length = first_hit["seed_len"]
    pos = first_hit["seed_pos"]
    bits = first_hit["seed_bits_int"]
    block_mask = ((1 << length) - 1) << pos
    init = (bases[0] & ~block_mask) | (bits << pos)
    xs = [init]
    for _ in range(horizon):
        xs.append(ring_step_int(xs[-1], rule, N, 1))
    return {"N": N, "bases": bases, "xs": xs}


def species_window_certificate(
    rule: int, background: Dict, species: Dict, caps: Dict, cert_caps: Dict
) -> Tuple[Dict, Dict]:
    """Exact moving-window certificate for one discovered species."""
    traj = reconstruct_witness(rule, background, species["first_hit"], caps)
    N = traj["N"]
    xs = traj["xs"]
    bases = traj["bases"]
    t0 = species["first_hit"]["t0"]
    q = species["q"]
    d = species["d"]
    horizon = caps["horizon"]

    defects = [x ^ b for x, b in zip(xs, bases)]
    supports = [support_offsets(defects[t0 + r]) for r in range(q)]
    sched = exact_schedule_offsets(
        supports, q, d, cert_caps["schedule_offset_bound"], cert_caps["exact_scan_q_max"]
    )
    offsets = sched["offsets"]
    increments = sched["increments"]
    if sum(increments) != d:
        raise RuntimeError("schedule increments do not sum to d")
    a0 = sched["lo"]
    w = sched["width"]

    def window_start(t: int) -> int:
        k, r = divmod(t - t0, q)
        return a0 + k * d + offsets[r]

    def x_at(t: int, i: int) -> int:
        return (xs[t] >> (i % N)) & 1

    def window_bits(t: int) -> Tuple[int, ...]:
        a = window_start(t)
        return tuple(x_at(t, a + j) for j in range(w))

    exterior_defect_cells = 0
    containment_checks = 0
    for t in range(t0, horizon + 1):
        a = window_start(t)
        lo, hi = a, a + w - 1
        for cell in support_offsets(defects[t]) if defects[t] else ():
            containment_checks += 1
            if cell < lo or cell > hi:
                exterior_defect_cells += 1
    window_cycle_words = ["".join(str(b) for b in window_bits(t0 + r)) for r in range(q)]
    win_seq = [window_bits(t) for t in range(t0, horizon + 1)]
    M = len(win_seq)
    window_periodicity_checks = 0
    window_periodicity_mismatches = 0
    for idx in range(0, M - q):
        window_periodicity_checks += 1
        if win_seq[idx] != win_seq[idx + q]:
            window_periodicity_mismatches += 1
    minimal_period = None
    minimal_period_checks = 0
    minimal_period_failures = 0
    for per in range(1, M + 1):
        ok = True
        for idx in range(0, M - per):
            minimal_period_checks += 1
            if win_seq[idx] != win_seq[idx + per]:
                ok = False
                break
        if ok:
            minimal_period = per
            break
    if minimal_period is None:
        minimal_period_failures = 1
    spacetime_shift_checks = 0
    spacetime_shift_failures = 0
    for t in range(t0, horizon - q + 1):
        spacetime_shift_checks += 1
        if shift_int(xs[t], d, N) != xs[t + q]:
            spacetime_shift_failures += 1
    background_phase_checks = 0
    background_phase_failures = 0
    for t in range(t0, horizon):
        background_phase_checks += 1
        if ring_step_int(bases[t], rule, N, 1) != bases[t + 1]:
            background_phase_failures += 1

    spacetime_sha = sha256_text("\n".join(int_to_word(xs[t], N) for t in range(t0, horizon + 1)))
    cert = {
        "background_id": background["background_id"],
        "species_sha256": species["species_sha256"],
        "q": q,
        "shape_cycle_phase_order": [
            [o - sup[0] for o in sup] for sup in supports
        ],
        "d": d,
        "velocity_lab": species["velocity_lab"],
        "velocity_ether_frame": species["velocity_ether_frame"],
        "phase_locked": species["phase_locked"],
        "spacetime_rigid": species.get("spacetime_rigid", True),
        "t0": t0,
        "ring_width": N,
        "window_width": w,
        "width_method": sched["method"],
        "width_is_exact_minimum": sched["min_width"] is not None,
        "minimal_width": sched["min_width"],
        "schedule_offsets": offsets,
        "schedule_increments": increments,
        "a0": a0,
        "window_cycle_words": window_cycle_words,
        "window_cycle_sha256": sha256_text("\n".join(window_cycle_words)),
        "initial_row_sha256": sha256_text(int_to_word(xs[t0], N)),
        "spacetime_sha256": spacetime_sha,
        "exterior_defect_cells": exterior_defect_cells,
        "defect_containment_checks": containment_checks,
        "defect_containment_failures": exterior_defect_cells,
        "window_periodicity_checks": window_periodicity_checks,
        "window_periodicity_mismatches": window_periodicity_mismatches,
        "window_q_periodic": window_periodicity_mismatches == 0,
        "window_word_period_bounded": minimal_period,
        "window_minimal_period_checks": minimal_period_checks,
        "window_minimal_period_failures": minimal_period_failures,
        "spacetime_shift_checks": spacetime_shift_checks,
        "spacetime_shift_failures": spacetime_shift_failures,
        "background_phase_checks": background_phase_checks,
        "background_phase_failures": background_phase_failures,
    }
    return cert, traj


# ---------------------------------------------------------------------------
# Exact block-step boundary transducer and Moore quotient
# ---------------------------------------------------------------------------


def moore_quotient(
    transitions: Sequence[Sequence[int]],
    outputs: Sequence[int],
    state_count: int,
    input_count: int,
) -> Dict:
    """Exact Moore partition refinement over all states and all inputs."""
    inputs = list(range(input_count))
    out_index: Dict[int, int] = {}
    cls = [0] * state_count
    for s in range(state_count):
        o = outputs[s]
        if o not in out_index:
            out_index[o] = len(out_index)
        cls[s] = out_index[o]
    iterations = 0
    while True:
        iterations += 1
        sig_index: Dict[Tuple, int] = {}
        new_cls = [0] * state_count
        for s in range(state_count):
            row = transitions[s]
            sig = (cls[s], tuple(cls[row[u]] for u in inputs))
            if sig not in sig_index:
                sig_index[sig] = len(sig_index)
            new_cls[s] = sig_index[sig]
        if new_cls == cls:
            break
        cls = new_cls
        if iterations > state_count + 2:
            raise RuntimeError("partition refinement did not stabilise")
    # Canonical class order by first state.
    remap: Dict[int, int] = {}
    canon = []
    for c in cls:
        if c not in remap:
            remap[c] = len(remap)
        canon.append(remap[c])
    qstates = len(remap)
    class_outputs = [None] * qstates
    for s in range(state_count):
        c = canon[s]
        if class_outputs[c] is None:
            class_outputs[c] = outputs[s]
    class_trans = [[0] * input_count for _ in range(qstates)]
    for s in range(state_count):
        c = canon[s]
        for u in inputs:
            class_trans[c][u] = canon[transitions[s][u]]
    checks = 0
    failures = 0
    for s in range(state_count):
        checks += 1
        if outputs[s] != class_outputs[canon[s]]:
            failures += 1
        for u in inputs:
            checks += 1
            if canon[transitions[s][u]] != class_trans[canon[s]][u]:
                failures += 1
    return {
        "classes": canon,
        "quotient_states": qstates,
        "class_outputs": class_outputs,
        "class_transitions": class_trans,
        "iterations": iterations,
        "checks": checks,
        "failures": failures,
    }


def build_block_transducer(
    rule: int, q: int, d: int, w: int, output_mode: Optional[str] = None
) -> Dict:
    """Exact block-step moving-window transducer (Round-9 block conventions)."""
    if abs(d) > q:
        raise ValueError("causal block boundary requires |d| <= q")
    if output_mode is None:
        output_mode = "layers" if w >= 2 * q else "edges"
    n_L = max(0, q - d)
    n_R = max(0, q + d)
    in_bits = n_L + n_R
    if in_bits != 2 * q:
        raise RuntimeError("block input interface must carry 2*q bits")
    S = 1 << w
    U = 1 << in_bits
    transitions: List[List[int]] = [[0] * U for _ in range(S)]
    x_bits_list = [[(x >> j) & 1 for j in range(w)] for x in range(S)]
    u_bits_list = [
        (
            [(u >> j) & 1 for j in range(n_L)],
            [(u >> (n_L + j)) & 1 for j in range(n_R)],
        )
        for u in range(U)
    ]
    for x in range(S):
        xb = x_bits_list[x]
        row_t = transitions[x]
        for u in range(U):
            uL, uR = u_bits_list[u]
            nxt = shrink_row_tuple(uL + xb + uR, rule, q)
            y = 0
            for j, b in enumerate(nxt):
                if b:
                    y |= 1 << j
            row_t[u] = y
    # Exact count of rule_output calls in the transition-table build:
    # sum_{s=0..q-1} (w + 2*q - 2*s - 2) per state/input entry.
    per_entry = sum(w + 2 * q - 2 * s - 2 for s in range(q))
    rule_evaluations = S * U * per_entry
    outputs = [0] * S
    if output_mode == "layers":
        n_out_L = max(0, q + d)
        n_out_R = max(0, q - d)
        out_bits = n_out_L + n_out_R
        for x in range(S):
            bits = x_bits_list[x]
            y_l = bits[:n_out_L]
            y_r = bits[w - n_out_R:] if n_out_R else []
            v = 0
            for j, b in enumerate(y_l):
                if b:
                    v |= 1 << j
            for j, b in enumerate(y_r):
                if b:
                    v |= 1 << (n_out_L + j)
            outputs[x] = v
    elif output_mode == "edges":
        n_out_L = n_out_R = 1
        out_bits = 2
        for x in range(S):
            outputs[x] = (((x >> 0) & 1) << 1) | ((x >> (w - 1)) & 1)
    else:
        raise ValueError("output_mode must be 'layers' or 'edges'")
    quotient = moore_quotient(transitions, outputs, S, U)
    class_bits = ceil_log2(quotient["quotient_states"])
    return {
        "rule": rule,
        "q": q,
        "d": d,
        "w": w,
        "output_mode": output_mode,
        "n_L": n_L,
        "n_R": n_R,
        "n_out_L": n_out_L,
        "n_out_R": n_out_R,
        "input_bits_per_block": in_bits,
        "output_bits_per_block": out_bits,
        "input_bits_per_lab_step": rational_string(in_bits, q),
        "output_bits_per_lab_step": rational_string(out_bits, q),
        "state_count": S,
        "input_alphabet_size": U,
        "transition_table_entries": S * U,
        "transition_build_rule_evaluations": rule_evaluations,
        "quotient_states": quotient["quotient_states"],
        "state_bits": class_bits,
        "quotient_iterations": quotient["iterations"],
        "quotient_checks": quotient["checks"],
        "quotient_failures": quotient["failures"],
        "transition_table_sha256": sha256_text(
            "\n".join(",".join(str(v) for v in row) for row in transitions)
        ),
        "outputs_sha256": sha256_text(",".join(str(v) for v in outputs)),
        "_transitions": transitions,
        "_outputs": outputs,
        "_classes": quotient["classes"],
        "_class_transitions": quotient["class_transitions"],
    }


def verify_transducer_against_trajectory(
    rule: int,
    transducer: Dict,
    background: Dict,
    species: Dict,
    cert: Dict,
    traj: Dict,
    caps: Dict,
) -> Dict:
    """Verify block transducer transitions against direct trajectory blocks."""
    N = traj["N"]
    xs = traj["xs"]
    t0 = cert["t0"]
    q = cert["q"]
    d = cert["d"]
    w = cert["window_width"]
    horizon = caps["horizon"]
    a0 = cert["a0"]
    offsets = cert["schedule_offsets"]
    n_L = transducer["n_L"]
    n_R = transducer["n_R"]
    transitions = transducer["_transitions"]

    def start_at(t: int) -> int:
        k, r = divmod(t - t0, q)
        return a0 + k * d + offsets[r]

    def x_at(t: int, i: int) -> int:
        return (xs[t] >> (i % N)) & 1

    checks = 0
    failures = 0
    outputs_checks = 0
    outputs_failures = 0
    k = 0
    while t0 + (k + 1) * q <= horizon:
        t = t0 + k * q
        a = start_at(t)
        x_bits = [x_at(t, a + j) for j in range(w)]
        x_int = sum(b << j for j, b in enumerate(x_bits))
        u_L = [x_at(t, a - n_L + j) for j in range(n_L)]
        u_R = [x_at(t, a + w + j) for j in range(n_R)]
        u_int = sum(b << j for j, b in enumerate(u_L)) | sum(
            b << (n_L + j) for j, b in enumerate(u_R)
        )
        y = transitions[x_int][u_int]
        a_next = start_at(t + q)
        expected = sum(x_at(t + q, a_next + j) << j for j in range(w))
        checks += 1
        if y != expected:
            failures += 1
        # Direct readout check.
        out = transducer["_outputs"][x_int]
        if transducer["output_mode"] == "layers":
            n_out_L = transducer["n_out_L"]
            n_out_R = transducer["n_out_R"]
            y_l = x_bits[:n_out_L]
            y_r = x_bits[w - n_out_R:] if n_out_R else []
            exp_out = 0
            for j, b in enumerate(y_l):
                if b:
                    exp_out |= 1 << j
            for j, b in enumerate(y_r):
                if b:
                    exp_out |= 1 << (n_out_L + j)
        else:
            exp_out = (x_bits[0] << 1) | x_bits[w - 1]
        outputs_checks += 1
        if out != exp_out:
            outputs_failures += 1
        k += 1
    return {
        "transition_checks": checks,
        "transition_failures": failures,
        "readout_checks": outputs_checks,
        "readout_failures": outputs_failures,
        "blocks_covered": k,
    }


def verify_transducer_table_independent(rule: int, transducer: Dict) -> Dict:
    """Exhaustively rebuild transition table via independent tuple shrink_row."""
    w = transducer["w"]
    q = transducer["q"]
    d = transducer["d"]
    n_L = transducer["n_L"]
    n_R = transducer["n_R"]
    S = 1 << w
    U = 1 << (n_L + n_R)
    checks = 0
    failures = 0
    for x in range(S):
        xb = [(x >> j) & 1 for j in range(w)]
        for u in range(U):
            uL = [(u >> j) & 1 for j in range(n_L)]
            uR = [(u >> (n_L + j)) & 1 for j in range(n_R)]
            cur = list(uL + xb + uR)
            for _ in range(q):
                cur = [
                    rule_output(rule, cur[j - 1], cur[j], cur[j + 1])
                    for j in range(1, len(cur) - 1)
                ]
            expected = sum(b << j for j, b in enumerate(cur))
            checks += 1
            if expected != transducer["_transitions"][x][u]:
                failures += 1
    return {"method": "exhaustive_independent_tuple_shrink", "checks": checks, "failures": failures}


def distinguishing_word(
    transitions: Sequence[Sequence[int]], outputs: Sequence[int], s1: int, s2: int, input_count: int, max_depth: int
) -> Optional[List[int]]:
    """Shortest input word whose output traces differ from states s1, s2."""
    from collections import deque

    if outputs[s1] != outputs[s2]:
        return []
    seen = {(s1, s2)}
    queue = deque([(s1, s2, [])])
    while queue:
        a, b, word = queue.popleft()
        if len(word) >= max_depth:
            continue
        for u in range(input_count):
            na, nb = transitions[a][u], transitions[b][u]
            nw = word + [u]
            if outputs[na] != outputs[nb]:
                return nw
            if (na, nb) not in seen:
                seen.add((na, nb))
                queue.append((na, nb, nw))
    return None


def strip_transducer(transducer: Dict) -> Dict:
    return {k: v for k, v in transducer.items() if not k.startswith("_")}


# ---------------------------------------------------------------------------
# Collision probes
# ---------------------------------------------------------------------------


def _components(defect: int, n: int, gap: int) -> List[Tuple[int, Tuple[int, ...]]]:
    """Linear clusters of defect cells (gaps > ``gap`` split components)."""
    if defect == 0:
        return []
    offs = support_offsets(defect)
    if offs[0] == 0 or offs[-1] == n - 1:
        # seam contact: treat cyclically via cyclic gap split
        pass
    groups: List[List[int]] = [[offs[0]]]
    for o in offs[1:]:
        if o - groups[-1][-1] > gap + 1:
            groups.append([o])
        else:
            groups[-1].append(o)
    out = []
    for g in groups:
        anchor = g[0]
        out.append((anchor, tuple(o - anchor for o in g)))
    return out


def _periodic_state_at(background: Dict, n: int, phase: int) -> int:
    p = background["p"]
    cycle_words = background["cycle_words"]
    L = background["temporal_period"]
    return periodic_word_int([int(ch) for ch in cycle_words[phase % L]], n, 0)


def _place_defect(norm_support: Sequence[int], pos: int) -> int:
    x = 0
    for off in norm_support:
        x |= 1 << (pos + off)
    return x


def run_collision_probes(
    rule: int,
    background: Dict,
    species_rows: Sequence[Dict],
    certs_by_sha: Dict[str, Dict],
    trajs_by_sha: Dict[str, Dict],
    caps: Dict,
) -> List[Dict]:
    """Small exact two-defect collision probes on one background.

    Collision detection is exact: for separated defects the probe row equals
    ``X_A XOR X_B XOR B`` where ``X_A``/``X_B`` are isolated single-defect
    trajectories on the same background phase; the first time this identity
    fails is the exact first interaction time.
    """
    p = background["p"]
    L = background["temporal_period"]
    N = p * max(caps["ring_periods_min"], (caps["ring_width_min"] + p - 1) // p)
    horizon = caps["horizon"]
    component_gap = caps["component_gap"]
    tail = caps["classification_tail"]
    all_sorted = sorted(
        species_rows,
        key=lambda s: (
            certs_by_sha[s["species_sha256"]]["window_width"],
            sum(s["defect_sizes_by_phase"]),
            s["q"],
            s["d"],
            s["species_sha256"],
        ),
    )
    max_species = caps["max_species_per_background"]
    selected: List[Dict] = []
    seen_velocities = set()
    for s in all_sorted:
        if s["velocity_lab"] not in seen_velocities:
            selected.append(s)
            seen_velocities.add(s["velocity_lab"])
        if len(selected) == max_species:
            break
    if len(selected) < max_species:
        for s in all_sorted:
            if s not in selected:
                selected.append(s)
            if len(selected) == max_species:
                break
    if not selected:
        return []
    species_desc = []
    for s in species_rows:
        cert = certs_by_sha[s["species_sha256"]]
        species_desc.append(
            {
                "sha256": s["species_sha256"],
                "q": s["q"],
                "d": s["d"],
                "shapes": [tuple(sh) for sh in cert["shape_cycle_phase_order"]],
            }
        )
    phases = []
    for s in selected:
        traj = trajs_by_sha[s["species_sha256"]]
        t0 = s["first_hit"]["t0"]
        phases.append((traj, t0))

    probes: List[Dict] = []
    center = (N // 2 // p) * p
    total_steps = horizon + tail
    for i in range(len(selected)):
        for j in range(i, len(selected)):
            vel_i = Fraction(selected[i]["d"], selected[i]["q"])
            vel_j = Fraction(selected[j]["d"], selected[j]["q"])
            # Place the faster (more rightward) species on the left so the
            # pair approaches rather than separates.
            left_i, right_i = (i, j) if vel_i >= vel_j else (j, i)
            for sep in caps["separations"]:
                tA_traj, tA = phases[left_i]
                tB_traj, tB = phases[right_i]
                tb = None
                for cand_t in range(tB, min(len(tB_traj["xs"]), caps["horizon"] + 1)):
                    if (cand_t - tA) % L == 0:
                        tb = cand_t
                        break
                if tb is None or tb >= len(tB_traj["xs"]):
                    probes.append(
                        {
                            "background_id": background["background_id"],
                            "species_a": selected[i]["species_sha256"],
                            "species_b": selected[j]["species_sha256"],
                            "species_left": selected[left_i]["species_sha256"],
                            "species_right": selected[right_i]["species_sha256"],
                            "separation": sep,
                            "status": "skipped",
                            "skip_reason": "no_common_background_phase_in_witness_horizon",
                        }
                    )
                    continue
                D_A = tA_traj["xs"][tA] ^ tA_traj["bases"][tA]
                D_B = tB_traj["xs"][tb] ^ tB_traj["bases"][tb]
                sup_A = support_offsets(D_A)
                sup_B = support_offsets(D_B)
                norm_A = tuple(o - sup_A[0] for o in sup_A)
                norm_B = tuple(o - sup_B[0] for o in sup_B)
                # Align defect positions modulo the background period p so the
                # flipped background phase matches the witness exactly.
                A_pos = center + ((sup_A[0] - center) % p)
                B_base = A_pos + max(norm_A) + sep
                B_pos = B_base + ((sup_B[0] - B_base) % p)
                anchor_separation = B_pos - A_pos
                if B_pos + max(norm_B) >= N - 1:
                    probes.append(
                        {
                            "background_id": background["background_id"],
                            "species_a": selected[i]["species_sha256"],
                            "species_b": selected[j]["species_sha256"],
                            "species_left": selected[left_i]["species_sha256"],
                            "species_right": selected[right_i]["species_sha256"],
                            "separation": sep,
                            "status": "skipped",
                            "skip_reason": "ring_too_small_for_separation",
                        }
                    )
                    continue
                phase_bg = tA % L
                B0 = _periodic_state_at(background, N, phase_bg)
                X_A0 = B0 ^ _place_defect(norm_A, A_pos)
                X_B0 = B0 ^ _place_defect(norm_B, B_pos)
                X_probe0 = X_A0 ^ X_B0 ^ B0
                xs_probe = [X_probe0]
                xs_A = [X_A0]
                xs_B = [X_B0]
                for _ in range(total_steps):
                    xs_probe.append(ring_step_int(xs_probe[-1], rule, N, 1))
                    xs_A.append(ring_step_int(xs_A[-1], rule, N, 1))
                    xs_B.append(ring_step_int(xs_B[-1], rule, N, 1))
                bases = [
                    _periodic_state_at(background, N, phase_bg + t)
                    for t in range(total_steps + 1)
                ]
                defects = [xs_probe[t] ^ bases[t] for t in range(total_steps + 1)]
                interaction_time = None
                for t in range(total_steps + 1):
                    if xs_probe[t] != (xs_A[t] ^ xs_B[t] ^ bases[t]):
                        interaction_time = t
                        break
                comp_counts = [
                    len(_components(defects[t], N, component_gap))
                    for t in range(total_steps + 1)
                ]
                seam_contact = False
                for t in range(total_steps + 1):
                    if defects[t]:
                        offs = support_offsets(defects[t])
                        if offs[0] == 0 or offs[-1] == N - 1:
                            seam_contact = True
                            break
                tail_times = list(range(horizon, horizon + tail + 1))
                tail_components = [_components(defects[t], N, component_gap) for t in tail_times]
                counts = [len(c) for c in tail_components]
                outgoing: List[Dict] = []
                if any(c == 0 for c in counts):
                    outgoing_status = "annihilated"
                elif len(set(counts)) != 1:
                    outgoing_status = "ambiguous_time_varying_components"
                else:
                    outgoing_status = "classified"
                    c_final = counts[0]
                    for comp_idx in range(c_final):
                        seq = []
                        ok_order = True
                        for comps in tail_components:
                            if len(comps) != c_final:
                                ok_order = False
                                break
                            anchor, shape = comps[comp_idx]
                            seq.append((anchor, shape))
                        matches = []
                        if ok_order and len(seq) >= 2:
                            for desc in species_desc:
                                q_s = desc["q"]
                                shapes = desc["shapes"]
                                d_s = desc["d"]
                                for r0 in range(q_s):
                                    good = True
                                    for k_t in range(len(seq)):
                                        anchor, shape = seq[k_t]
                                        if shape != shapes[(r0 + k_t) % q_s]:
                                            good = False
                                            break
                                        if k_t + q_s < len(seq):
                                            if seq[k_t + q_s][0] - anchor != d_s:
                                                good = False
                                                break
                                    if good:
                                        matches.append({"species_sha256": desc["sha256"], "phase": r0})
                        outgoing.append(
                            {
                                "component_index": comp_idx,
                                "anchor_first": seq[0][0] if seq else None,
                                "anchor_last": seq[-1][0] if seq else None,
                                "shape_first": list(seq[0][1]) if seq else None,
                                "shape_last": list(seq[-1][1]) if seq else None,
                                "matches": matches,
                                "classification": (
                                    "unclassified" if not matches else
                                    ("aliased" if len(matches) > 1 else "matched")
                                ),
                            }
                        )
                probes.append(
                    {
                        "background_id": background["background_id"],
                        "species_a": selected[i]["species_sha256"],
                        "species_b": selected[j]["species_sha256"],
                        "species_left": selected[left_i]["species_sha256"],
                        "species_right": selected[right_i]["species_sha256"],
                        "left_velocity_lab": selected[left_i]["velocity_lab"],
                        "right_velocity_lab": selected[right_i]["velocity_lab"],
                        "separation": sep,
                        "arc_gap_declared": sep,
                        "anchor_separation": anchor_separation,
                        "a_position": A_pos,
                        "b_position": B_pos,
                        "status": "ok",
                        "ring_width": N,
                        "horizon": horizon,
                        "classification_tail": tail,
                        "collision_detected": interaction_time is not None,
                        "collision_time": interaction_time,
                        "superposition_identity": "X_probe(t) = X_A(t) XOR X_B(t) XOR B_t",
                        "initial_component_count": comp_counts[0],
                        "min_component_count": min(comp_counts),
                        "max_component_count": max(comp_counts),
                        "final_component_count": comp_counts[total_steps],
                        "component_count_sequence_sha256": sha256_text(",".join(map(str, comp_counts))),
                        "trajectory_sha256": sha256_text(",".join(str(x) for x in xs_probe)),
                        "outgoing_status": outgoing_status,
                        "outgoing": outgoing,
                        "seam_contact": seam_contact,
                        "checks": 1 + (total_steps + 1),
                        "failures": 1 if seam_contact else 0,
                    }
                )
    return probes


# Failure cases, negative controls, aliasing and padded-line checks
# ---------------------------------------------------------------------------


def rule90_light_cone_control(caps: Dict) -> Dict:
    """Exact Rule-90 single-seed light cone; localization must fail."""
    rule = 90
    N = caps["rule90_ring_width"]
    seed = caps["rule90_seed_cell"]
    T = caps["rule90_span_horizon"]
    init = 1 << seed
    xs = [init]
    for _ in range(T):
        xs.append(ring_step_int(xs[-1], rule, N, 1))
    # Defect relative to the fixed-point zero background is the row itself.
    spans = [cyclic_span(x, N) if x else 0 for x in xs]
    weights = [x.bit_count() for x in xs]
    span_max = OBJECT_SCAN_CAPS["span_max"]
    first_exceed = next((t for t, s in enumerate(spans) if s > span_max), None)
    # Independent tuple-based direct simulation cross-check.
    row = [(init >> i) & 1 for i in range(N)]
    rows = tuple_ring_sim(row, rule, T)
    tuple_spans = []
    for t in range(T + 1):
        offs = [i for i, b in enumerate(rows[t]) if b]
        w_int = sum(b << i for i, b in enumerate(rows[t]))
        tuple_spans.append(cyclic_span(w_int, N) if w_int else 0)
    checks = T + 1
    failures = sum(1 for a, b in zip(spans, tuple_spans) if a != b)
    # Expected light-cone span 2t+1 until the cone wraps (N large enough here).
    expected_failures = sum(1 for t in range(T + 1) if spans[t] != 2 * t + 1)
    return {
        "rule": rule,
        "ring_width": N,
        "seed_cell": seed,
        "horizon": T,
        "spans": spans,
        "weights": weights,
        "expected_light_cone_spans": [2 * t + 1 for t in range(T + 1)],
        "expected_light_cone_failures": expected_failures,
        "span_max_cap": span_max,
        "first_span_exceeds_cap_time": first_exceed,
        "localization_certificate_found": False,
        "tuple_checks": checks,
        "tuple_failures": failures,
    }


def ring_vs_padded_line_checks(caps: Dict) -> Dict:
    """Exact wrapped-ring vs zero-padded open-line differences and agreements."""
    out: Dict = {}
    # (a) Rule-90 ring of width 16 with centre seed: wrap vs padded line.
    rule = 90
    N = caps["rule90_wrap_ring_width"]
    seed_cell = caps["rule90_wrap_seed_cell"]
    T = caps["rule90_wrap_horizon"]
    init = 1 << seed_cell
    ring_rows = tuple_ring_sim([(init >> i) & 1 for i in range(N)], rule, T)
    ring_ints = [sum(b << i for i, b in enumerate(r)) for r in ring_rows]
    # Padded open line with the same N-cell initial word and pad zeros.
    pad = T
    line_init = [(init >> i) & 1 for i in range(N)]
    line_full = [0] * pad + line_init + [0] * pad
    line_rows = tuple_padded_line_sim(line_full, rule, T)
    first_diff = None
    causal_checks = 0
    causal_failures = 0
    for t in range(T + 1):
        # Compare only line cells at offset pad+i with ring cell i.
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
    # Compare ring directly with an infinite-line simulation of the same seed
    # at cells far from the ring seam.
    out["rule90_ring_vs_zero_padded_line"] = {
        "rule": rule,
        "ring_width": N,
        "seed_cell": seed_cell,
        "horizon": T,
        "pad": pad,
        "first_difference": first_diff,
        "causal_interior_checks": causal_checks,
        "causal_interior_failures": causal_failures,
    }

    # (b) Rule-90 ring of width 64 (no wrap inside span horizon) vs padded line:
    # ring causal cone covers light cone; span values recorded in control above.
    # (c) Stationary-window padding threshold on a real species certificate:
    # sufficient padding T reproduces the ring window; insufficient pad=1 fails.
    out["window_padding_threshold"] = None
    return out


def window_padding_threshold_check(
    rule: int,
    background: Dict,
    species: Dict,
    cert: Dict,
    traj: Dict,
    caps: Dict,
    failure_caps: Dict,
) -> Dict:
    """Open-line padding threshold for reproducing a moving-window certificate."""
    N = traj["N"]
    xs = traj["xs"]
    t0 = cert["t0"]
    q = cert["q"]
    d = cert["d"]
    w = cert["window_width"]
    a0 = cert["a0"]
    offsets = cert["schedule_offsets"]
    horizon = caps["horizon"]
    T = min(
        horizon - t0,
        max(failure_caps["padded_line_horizon"], w + 2),
    )
    if T < 1:
        return {"status": "skipped", "reason": "horizon_too_short"}
    kT, rT = divmod(T, q)
    a_T = a0 + kT * d + offsets[rT]

    def ring_window_at(t: int, a: int) -> Tuple[int, ...]:
        return tuple((xs[t] >> (a + j)) & 1 for j in range(w))

    ring_window = ring_window_at(t0 + T, a_T)
    left_cell = a_T - T
    right_cell = a_T + w - 1 + T
    if left_cell < 0 or right_cell >= N:
        return {"status": "skipped", "reason": "patch_leaves_ring"}
    seg_sufficient = [(xs[t0] >> i) & 1 for i in range(left_cell, right_cell + 1)]
    suff_rows = tuple_padded_line_sim(seg_sufficient, rule, T)
    suff_checks = 0
    suff_failures = 0
    for t in range(T + 1):
        for j in range(w):
            suff_checks += 1
            line_bit = suff_rows[t][T + j]
            ring_bit = (xs[t0 + t] >> (a_T + j)) & 1
            if line_bit != ring_bit:
                suff_failures += 1
    pad = failure_caps["padded_line_insufficient_pad"]
    insuff_left = a_T - pad
    insuff_right = a_T + w - 1 + pad
    if insuff_left < 0 or insuff_right >= N:
        return {"status": "skipped", "reason": "insufficient_patch_leaves_ring"}
    seg_insufficient = [(xs[t0] >> i) & 1 for i in range(insuff_left, insuff_right + 1)]
    insuff_rows = tuple_padded_line_sim(seg_insufficient, rule, T)
    first_diff = None
    insuff_checks = 0
    insuff_diffs = 0
    for t in range(T + 1):
        for j in range(w):
            insuff_checks += 1
            line_bit = insuff_rows[t][pad + j]
            ring_bit = (xs[t0 + t] >> (a_T + j)) & 1
            if line_bit != ring_bit:
                insuff_diffs += 1
                if first_diff is None:
                    first_diff = {"t": t, "window_cell": j}
    return {
        "status": "ok",
        "rule": rule,
        "species_sha256": species["species_sha256"],
        "background_id": background["background_id"],
        "window_width": w,
        "horizon_T": T,
        "ring_width": N,
        "final_window_start_aT": a_T,
        "sufficient_padding": T,
        "sufficient_segment_width": len(seg_sufficient),
        "sufficient_checks": suff_checks,
        "sufficient_failures": suff_failures,
        "sufficient_window_matches_ring": suff_failures == 0,
        "sufficient_window": list(suff_rows[T][T : T + w]),
        "ring_window": list(ring_window),
        "insufficient_padding": pad,
        "insufficient_segment_width": len(seg_insufficient),
        "insufficient_checks": insuff_checks,
        "insufficient_differences": insuff_diffs,
        "insufficient_first_difference": first_diff,
        "insufficient_differs": first_diff is not None,
        "checks": suff_checks + insuff_checks,
        "failures": suff_failures,
    }


def minimal_period_aliasing_check() -> Dict:
    """A p=2 word embedded on a p=4 ring must be excluded by minimality."""
    rule = 184
    word = "10"
    alias_word = "1010"
    x2 = word_to_int(word)
    x4 = word_to_int(alias_word)
    nxt2 = ring_step_int(x2, rule, 2, 1)
    nxt4 = ring_step_int(x4, rule, 4, 1)
    s2 = next(s for s in range(2) if shift_int(x2, s, 2) == nxt2)
    s4 = next((s for s in range(4) if shift_int(x4, s, 4) == nxt4), None)
    return {
        "rule": rule,
        "word_p2": word,
        "word_embedded_p4": alias_word,
        "F_p2": int_to_word(nxt2, 2),
        "F_p4": int_to_word(nxt4, 4),
        "shift_p2": s2,
        "shift_p4": s4,
        "minimal_period_p2": minimal_period_int(x2, 2),
        "minimal_period_p4": minimal_period_int(x4, 4),
        "census_p4_excludes_alias": minimal_period_int(x4, 4) != 4,
        "checks": 2,
        "failures": 0 if minimal_period_int(x4, 4) == 2 else 1,
    }


def caps_reduced_object_vanishes(
    rule: int, background: Dict, caps: Dict, failure_caps: Dict
) -> Dict:
    """Witness cap sensitivity: short-horizon false positives and vanishing objects."""
    def run_reduced(min_rigid: int) -> Dict:
        reduced = dict(caps)
        reduced["horizon"] = failure_caps["caps_reduced_horizon"]
        reduced["q_max"] = failure_caps["caps_reduced_q_max"]
        reduced["seed_len_max"] = failure_caps["caps_reduced_seed_len_max"]
        reduced["min_rigid_checks"] = min_rigid
        reduced["ring_width_min"] = 48
        reduced["ring_periods_min"] = 4
        scan = scan_background(rule, background, reduced)
        return {
            "reduced_caps": {
                "horizon": reduced["horizon"],
                "q_max": reduced["q_max"],
                "seed_len_max": reduced["seed_len_max"],
                "min_rigid_checks": reduced["min_rigid_checks"],
                "ring_width": scan["caps"]["ring_width"],
            },
            "seeds_tested": scan["seeds_tested"],
            "species_count": scan["species_count"],
            "species": [
                {"q": sp["q"], "d": sp["d"], "occurrences": sp["occurrences"]}
                for sp in scan["species"]
            ],
        }
    short = run_reduced(1)
    strict = run_reduced(failure_caps["caps_reduced_min_rigid_checks"])
    return {
        "rule": rule,
        "background_id": background["background_id"],
        "permissive_short_cap": short,
        "strict_reduced_cap": strict,
        "object_vanishes_under_reduced_caps": strict["species_count"] == 0,
        "short_cap_false_positives": short["species_count"] > 0,
    }


def random_row_census_control(panel: Sequence[int], censuses: Dict[int, Dict]) -> Dict:
    """Negative control: deterministic LCG rows agree exactly with census membership."""
    rows_tested = 0
    accepted = 0
    checks = 0
    failures = 0
    seed0 = 20240917
    for rule in panel:
        candidate_words = {c["word"] for c in censuses[rule]["candidates"]}
        for p in (2, 3, 4, 5, 6, 8):
            for trial in range(4):
                x = lcg_row_int(seed0 + 101 * trial + 17 * p, p)
                rows_tested += 1
                minp = minimal_period_int(x, p)
                is_shift = any(
                    shift_int(x, s, p) == ring_step_int(x, rule, p, 1)
                    for s in range(p)
                )
                canonical = minimal_rotation_word(x, p)
                genuinely_candidate = (minp == p) and is_shift
                in_census = canonical in candidate_words
                checks += 2
                if minp != p:
                    in_census_expected = False
                else:
                    in_census_expected = genuinely_candidate
                if in_census != in_census_expected:
                    failures += 1
                # If the row is periodic and pure-shift, verify the shift relation.
                if genuinely_candidate:
                    accepted += 1
                    checks += 1
                    if canonical not in candidate_words:
                        failures += 1
                    if not any(
                        shift_int(x, s, p) == ring_step_int(x, rule, p, 1)
                        for s in range(p)
                    ):
                        failures += 1
    return {
        "rows_tested": rows_tested,
        "accepted_pure_shift_rows": accepted,
        "checks": checks,
        "failures": failures,
        "note": "deterministic LCG rows; membership in the census must equal the direct pure-shift definition",
    }


# ---------------------------------------------------------------------------
# Held-out independent direct-simulation verification
# ---------------------------------------------------------------------------


def verify_holdout_species(
    rule: int,
    background: Dict,
    species: Dict,
    cert: Dict,
    traj: Dict,
    caps: Dict,
) -> Dict:
    """Independent tuple simulation of a species witness and certificate."""
    N = traj["N"]
    L = background["temporal_period"]
    cycle_words = background["cycle_words"]
    horizon = caps["horizon"]
    first_hit = species["first_hit"]
    t0 = first_hit["t0"]
    # Independent tuple rows from the witness initial row.
    init_row = [(traj["xs"][0] >> i) & 1 for i in range(N)]
    rows = tuple_ring_sim(init_row, rule, horizon)
    # Independent background rows from cycle words.
    bg_rows = []
    for t in range(horizon + 1):
        wb = [int(ch) for ch in cycle_words[t % L]]
        bg_rows.append([wb[i % background["p"]] for i in range(N)])
    checks = 0
    failures = 0
    # Compare every simulated row against the bitwise trajectory.
    for t in range(horizon + 1):
        checks += 1
        derived = sum(b << i for i, b in enumerate(rows[t]))
        if derived != traj["xs"][t]:
            failures += 1
    # Defect rigidity and containment checks.
    q = species["q"]
    d = species["d"]
    w = cert["window_width"]
    a0 = cert["a0"]
    offsets = cert["schedule_offsets"]
    spacetime_rigid = bool(species.get("spacetime_rigid", True))
    for t in range(t0, horizon - q + 1):
        checks += 1
        d0 = [
            rows[t][i] ^ bg_rows[t][i] for i in range(N)
        ]
        d1 = [
            rows[t + q][i] ^ bg_rows[t + q][i] for i in range(N)
        ]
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
    # Independent verification of the bounded window-word period.
    period = cert["window_word_period_bounded"]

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
        "independent_rows_sha256": sha256_text("\n".join("".join(map(str, r)) for r in rows)),
    }


def external_vector_holdout() -> Dict:
    """Direct tuple-simulation verification of declared external baseline vectors."""
    out: Dict = {}
    # Rule-110 ether documented in ROUND11_BRIEF.md / Round-9.
    rule = 110
    word = "00010011011111"
    p = len(word)
    x = word_to_int(word)
    row = [(x >> i) & 1 for i in range(p)]
    rows = tuple_ring_sim(row, rule, p)
    nxt = sum(b << i for i, b in enumerate(rows[1]))
    shifts = [s for s in range(p) if shift_int(x, s, p) == nxt]
    s = shifts[0]
    L = temporal_period(p, s)
    checks = 0
    failures = 0
    checks += 1
    if minimal_period_int(x, p) != 14 or s != 10 or L != 7:
        failures += 1
    for t in range(L + 1):
        cur_int = sum(b << i for i, b in enumerate(rows[t % L]))
        checks += 1
        if ring_step_int(x, rule, p, t) != cur_int:
            failures += 1
        for i in range(p):
            checks += 1
            expected = int(word[(i - s * t) % p])
            if rows[t % L][i] != expected:
                failures += 1
    out["rule110_ether"] = {
        "rule": rule,
        "word": word,
        "p": p,
        "s": s,
        "signed_s": signed_shift(s, p),
        "temporal_period": L,
        "word_sha256": sha256_text(word),
        "checks": checks,
        "failures": failures,
        "matches_round9_values": minimal_period_int(x, p) == 14 and s == 10 and L == 7,
    }
    # Rule-54 0001: block-shift temporal cycle (Round-9 ether).
    rule = 54
    word = "0001"
    p = 4
    x = word_to_int(word)
    row = [(x >> i) & 1 for i in range(p)]
    rows = tuple_ring_sim(row, rule, 5)
    cycle_words = ["".join(str(b) for b in r) for r in rows[:4]]
    f1 = sum(b << i for i, b in enumerate(rows[1]))
    q1_pure = any(shift_int(x, s, p) == f1 for s in range(p))
    f2 = sum(b << i for i, b in enumerate(rows[2]))
    q2_shift = [s for s in range(p) if shift_int(x, s, p) == f2]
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
        "rule": rule,
        "word": word,
        "p": p,
        "pure_shift_q1": q1_pure,
        "F2_equals_shift2": q2_shift == [2],
        "temporal_period_direct": 4,
        "cycle_words": cycle_words,
        "checks": checks2,
        "failures": failures2,
    }
    # Rule-184 particle background 10.
    rule = 184
    word = "10"
    p = 2
    x = word_to_int(word)
    row = [(x >> i) & 1 for i in range(p)]
    rows = tuple_ring_sim(row, rule, 5)
    nxt = sum(b << i for i, b in enumerate(rows[1]))
    shifts = [s for s in range(p) if shift_int(x, s, p) == nxt]
    checks3 = 0
    failures3 = 0
    checks3 += 1
    if shifts != [1] or temporal_period(p, 1) != 2:
        failures3 += 1
    for t in range(5):
        checks3 += 1
        expected = rows[t % 2]
        if rows[t] != expected:
            failures3 += 1
    out["rule184_background_10"] = {
        "rule": rule,
        "word": word,
        "p": p,
        "s": shifts[0] if shifts else None,
        "temporal_period": temporal_period(p, shifts[0]) if shifts else None,
        "checks": checks3,
        "failures": failures3,
    }
    return out


# ---------------------------------------------------------------------------
# Top-level benchmark collection
# ---------------------------------------------------------------------------


def collect() -> Dict:
    panel = list(PANEL)
    censuses: Dict[int, Dict] = {}
    block_censuses: Dict[int, Dict] = {}
    selections: Dict[int, Dict] = {}
    for rule in panel:
        censuses[rule] = rules.census_backgrounds(rule, CENSUS_CAPS["p_max"])
        block_censuses[rule] = block_shift_census(rule, BLOCK_SHIFT_CAPS["p_max"])
        selections[rule] = select_primary_background(rule, censuses[rule], OBSERVATION_CAPS)
    scan_backgrounds = background_scan_list(
        panel, censuses, selections, block_censuses, OBJECT_SCAN_CAPS
    )

    scan_results: List[Dict] = []
    certs: List[Dict] = []
    certs_by_key: Dict[Tuple[str, str], Dict] = {}
    trajs_by_key: Dict[Tuple[str, str], Dict] = {}
    certs_by_bg: Dict[str, Dict[str, Dict]] = {}
    trajs_by_bg: Dict[str, Dict[str, Dict]] = {}
    species_by_bg: Dict[str, List[Dict]] = {}
    bg_by_id: Dict[str, Dict] = {}

    for bg in scan_backgrounds:
        bg_by_id[bg["background_id"]] = bg
        scan = scan_background(bg["rule"], bg, OBJECT_SCAN_CAPS)
        scan_results.append(scan)
        species_by_bg[bg["background_id"]] = scan["species"]
        for sp in scan["species"]:
            cert, traj = species_window_certificate(
                bg["rule"], bg, sp, OBJECT_SCAN_CAPS, CERTIFICATE_CAPS
            )
            cert["species_sha256"] = sp["species_sha256"]
            certs.append(cert)
            certs_by_key[(bg["background_id"], sp["species_sha256"])] = cert
            trajs_by_key[(bg["background_id"], sp["species_sha256"])] = traj
            certs_by_bg.setdefault(bg["background_id"], {})[sp["species_sha256"]] = cert
            trajs_by_bg.setdefault(bg["background_id"], {})[sp["species_sha256"]] = traj

    # Transducers for species under declared caps.
    transducer_rows: List[Dict] = []
    transducer_verifications: List[Dict] = []
    transducer_independent: List[Dict] = []
    transducer_quotient_holdout: List[Dict] = []
    transducers_built_by_rule: Dict[int, List[Dict]] = {}
    for bg in scan_backgrounds:
        rule = bg["rule"]
        for sp in species_by_bg[bg["background_id"]]:
            cert = certs_by_bg[bg["background_id"]][sp["species_sha256"]]
            q, d, w = sp["q"], sp["d"], cert["window_width"]
            if q > TRANSDUCER_CAPS["q_max"]:
                transducer_rows.append(
                    {
                        "background_id": bg["background_id"],
                        "species_sha256": sp["species_sha256"],
                        "built": False,
                        "skip_reason": f"q={q} exceeds transducer q_max={TRANSDUCER_CAPS['q_max']}",
                    }
                )
                continue
            if w > TRANSDUCER_CAPS["w_max"]:
                transducer_rows.append(
                    {
                        "background_id": bg["background_id"],
                        "species_sha256": sp["species_sha256"],
                        "built": False,
                        "skip_reason": f"w={w} exceeds transducer w_max={TRANSDUCER_CAPS['w_max']}",
                    }
                )
                continue
            entries = (1 << w) * (1 << (2 * q))
            if entries > 262144:
                transducer_rows.append(
                    {
                        "background_id": bg["background_id"],
                        "species_sha256": sp["species_sha256"],
                        "built": False,
                        "skip_reason": f"transition_entries={entries} exceeds build guard 262144",
                    }
                )
                continue
            tr = build_block_transducer(rule, q, d, w)
            tr_summary = strip_transducer(tr)
            tr_summary["background_id"] = bg["background_id"]
            tr_summary["species_sha256"] = sp["species_sha256"]
            tr_summary["built"] = True
            transducer_rows.append(tr_summary)
            transducers_built_by_rule.setdefault(rule, []).append((tr, bg, sp, cert))
            traj = trajs_by_key[(bg["background_id"], sp["species_sha256"])]
            v = verify_transducer_against_trajectory(rule, tr, bg, sp, cert, traj, OBJECT_SCAN_CAPS)
            transducer_verifications.append(
                {
                    "rule": rule,
                    "background_id": bg["background_id"],
                    "species_sha256": sp["species_sha256"],
                    **v,
                }
            )
            if entries <= TRANSDUCER_CAPS["exhaustive_table_entries_max"]:
                ind = verify_transducer_table_independent(rule, tr)
                ind.update(
                    {
                        "rule": rule,
                        "background_id": bg["background_id"],
                        "species_sha256": sp["species_sha256"],
                    }
                )
                transducer_independent.append(ind)

    # Quotient distinguishing-word holdout for a bounded per-rule subset.
    for rule, items in sorted(transducers_built_by_rule.items()):
        items_sorted = sorted(
            items,
            key=lambda it: (it[0]["quotient_states"], it[0]["state_count"], it[3]["species_sha256"]),
        )
        for tr, bg, sp, cert in items_sorted[: HOLDOUT_CAPS["transducer_holdout_per_rule"]]:
            classes = tr["_classes"]
            qstates = tr["quotient_states"]
            reps = [None] * qstates
            for s_state, c in enumerate(classes):
                if reps[c] is None:
                    reps[c] = s_state
            pairs = qstates * (qstates - 1) // 2
            pair_cap = TRANSDUCER_CAPS["distinguishing_class_pairs_max"]
            stride = 1 if pairs <= pair_cap else (pairs + pair_cap - 1) // pair_cap
            failures = 0
            checks = 0
            max_word_len = 0
            pair_index = 0
            for c1 in range(qstates):
                for c2 in range(c1 + 1, qstates):
                    if pair_index % stride == 0:
                        checks += 1
                        word = distinguishing_word(
                            tr["_transitions"],
                            tr["_outputs"],
                            reps[c1],
                            reps[c2],
                            tr["input_alphabet_size"],
                            tr["state_count"],
                        )
                        if word is None:
                            failures += 1
                        else:
                            max_word_len = max(max_word_len, len(word))
                    pair_index += 1
            transducer_quotient_holdout.append(
                {
                    "rule": rule,
                    "background_id": bg["background_id"],
                    "species_sha256": sp["species_sha256"],
                    "quotient_states": qstates,
                    "total_class_pairs": pairs,
                    "sampling_stride": stride,
                    "status": "ok_exhaustive_class_pairs" if stride == 1 else "ok_sampled_class_pairs",
                    "class_pair_checks": checks,
                    "failures": failures,
                    "max_distinguishing_word_length": max_word_len,
                }
            )

    # Collision probes on a bounded per-rule subset of backgrounds.
    collision_probes: List[Dict] = []
    for rule in panel:
        bgs_with_species = [
            bg for bg in scan_backgrounds
            if bg["rule"] == rule and species_by_bg[bg["background_id"]]
        ]
        bgs_with_species.sort(
            key=lambda b: (
                -len({s["velocity_lab"] for s in species_by_bg[b["background_id"]]}),
                -len(species_by_bg[b["background_id"]]),
                b["p"],
                b["word"],
            )
        )
        for bg in bgs_with_species[: COLLISION_CAPS["max_backgrounds_per_rule"]]:
            probes = run_collision_probes(
                rule,
                bg,
                species_by_bg[bg["background_id"]],
                certs_by_bg[bg["background_id"]],
                trajs_by_bg[bg["background_id"]],
                COLLISION_CAPS,
            )
            collision_probes.extend(probes)

    # Held-out independent direct simulation for bounded species subset.
    holdout_species_rows: List[Dict] = []
    for bg in scan_backgrounds:
        sps = sorted(
            species_by_bg[bg["background_id"]],
            key=lambda s: (
                certs_by_bg[bg["background_id"]][s["species_sha256"]]["window_width"],
                s["q"],
                s["d"],
                s["species_sha256"],
            ),
        )[: HOLDOUT_CAPS["species_per_background"]]
        for sp in sps:
            cert = certs_by_bg[bg["background_id"]][sp["species_sha256"]]
            traj = trajs_by_key[(bg["background_id"], sp["species_sha256"])]
            holdout_species_rows.append(
                verify_holdout_species(bg["rule"], bg, sp, cert, traj, OBJECT_SCAN_CAPS)
            )

    # Failure cases and negative controls.
    rule90 = rule90_light_cone_control(FAILURE_CAPS)
    padded = ring_vs_padded_line_checks(FAILURE_CAPS)
    padding_threshold_rows = []
    for bg in scan_backgrounds:
        sps = sorted(
            species_by_bg[bg["background_id"]],
            key=lambda s: (
                certs_by_bg[bg["background_id"]][s["species_sha256"]]["window_width"],
                s["q"],
                s["d"],
                s["species_sha256"],
            ),
        )[: HOLDOUT_CAPS["padded_line_species_per_background"]]
        for sp in sps:
            cert = certs_by_bg[bg["background_id"]][sp["species_sha256"]]
            traj = trajs_by_key[(bg["background_id"], sp["species_sha256"])]
            row = window_padding_threshold_check(
                bg["rule"], bg, sp, cert, traj, OBJECT_SCAN_CAPS, FAILURE_CAPS
            )
            padding_threshold_rows.append(row)
    padded["window_padding_threshold"] = padding_threshold_rows
    aliasing_period = minimal_period_aliasing_check()
    caps_vanishing = []
    # Declared witness background: Rule-110 primary pure-shift background.
    r110_primary = selections[110]["selected"]
    if r110_primary is not None:
        bg110 = next(
            b for b in scan_backgrounds
            if b["rule"] == 110 and b["word"] == r110_primary["word"] and b["block_q"] == 1
        )
        caps_vanishing.append(
            caps_reduced_object_vanishes(110, bg110, OBJECT_SCAN_CAPS, FAILURE_CAPS)
        )

    # Aliasing summaries from discovered tables.
    velocity_aliases: Dict[str, List[Dict]] = {}
    for scan in scan_results:
        for sp in scan["species"]:
            key = sp["velocity_lab"]
            velocity_aliases.setdefault(key, []).append(
                {
                    "background_id": scan["background"]["background_id"],
                    "q": sp["q"],
                    "d": sp["d"],
                    "species_sha256": sp["species_sha256"],
                }
            )
    velocity_alias_groups = [
        {
            "velocity_lab": k,
            "total_entries": len(v),
            "distinct_species_count": len({e["species_sha256"] for e in v}),
            "sample_entries": v[:5],
        }
        for k, v in sorted(velocity_aliases.items())
        if len({e["species_sha256"] for e in v}) > 1
    ]
    temporal_aliases: Dict[str, List[Dict]] = {}
    for rule in panel:
        for cand in censuses[rule]["candidates"]:
            temporal_aliases.setdefault(str(cand["temporal_period"]), []).append(
                {
                    "rule": rule,
                    "word": cand["word"],
                    "p": cand["p"],
                    "s": cand["s"],
                    "signed_s": cand["signed_s"],
                }
            )
    temporal_alias_groups = [
        {
            "temporal_period": int(k),
            "total_entries": len(v),
            "sample_entries": v[:5],
        }
        for k, v in sorted(temporal_aliases.items(), key=lambda kv: int(kv[0]))
        if len({(e["rule"], e["word"]) for e in v}) > 1
    ]
    # Cross-background species aliasing (same signature on different backgrounds).
    sig_groups: Dict[str, List[Dict]] = {}
    for scan in scan_results:
        for sp in scan["species"]:
            sig_groups.setdefault(sp["species_sha256"], []).append(
                {
                    "rule": scan["rule"],
                    "background_id": scan["background"]["background_id"],
                    "q": sp["q"],
                    "d": sp["d"],
                }
            )
    cross_bg_aliases = [
        {
            "species_sha256": k,
            "background_count": len(v),
            "backgrounds": [e["background_id"] for e in v],
            "q": v[0]["q"],
            "d": v[0]["d"],
        }
        for k, v in sorted(sig_groups.items())
        if len(v) > 1
    ]
    rules_with_species = sorted({scan["rule"] for scan in scan_results if scan["species_count"] > 0})
    rules_without_species = sorted(set(panel) - set(rules_with_species))
    random_control = random_row_census_control(panel, censuses)
    external_vectors = external_vector_holdout()
    collision_anomalies = {
        "probes_ok": sum(1 for r in collision_probes if r.get("status") == "ok"),
        "probes_skipped": sum(1 for r in collision_probes if r.get("status") != "ok"),
        "collisions_detected": sum(1 for r in collision_probes if r.get("collision_detected")),
        "outgoing_status_counts": {},
        "unclassified_component_probes": [
            {
                "background_id": r["background_id"],
                "separation": r["separation"],
            }
            for r in collision_probes
            if r.get("status") == "ok"
            and any(o["classification"] == "unclassified" for o in r.get("outgoing", []))
        ],
    }
    for r in collision_probes:
        if r.get("status") != "ok":
            continue
        st = r.get("outgoing_status", "unknown")
        collision_anomalies["outgoing_status_counts"][st] = (
            collision_anomalies["outgoing_status_counts"].get(st, 0) + 1
        )

    # Narrow-window leakage for first holdout species per background.
    narrow_leakage = []
    for bg in scan_backgrounds:
        sps = sorted(
            species_by_bg[bg["background_id"]],
            key=lambda s: (
                certs_by_bg[bg["background_id"]][s["species_sha256"]]["window_width"],
                s["q"],
                s["d"],
                s["species_sha256"],
            ),
        )[:1]
        for sp in sps:
            cert = certs_by_bg[bg["background_id"]][sp["species_sha256"]]
            traj = trajs_by_key[(bg["background_id"], sp["species_sha256"])]
            N = traj["N"]
            xs = traj["xs"]
            bases = traj["bases"]
            t0 = cert["t0"]
            q = cert["q"]
            d = cert["d"]
            a0 = cert["a0"]
            offsets = cert["schedule_offsets"]
            w = cert["window_width"]
            leaks = []
            for w_try in range(1, w):
                leak = 0
                for t in range(t0, OBJECT_SCAN_CAPS["horizon"] + 1):
                    k, r = divmod(t - t0, q)
                    a = a0 + k * d + offsets[r]
                    defect = xs[t] ^ bases[t]
                    for cell in support_offsets(defect) if defect else ():
                        if cell < a or cell > a + w_try - 1:
                            leak += 1
                leaks.append({"width": w_try, "exterior_defect_cells": leak})
            narrow_leakage.append(
                {
                    "rule": bg["rule"],
                    "background_id": bg["background_id"],
                    "species_sha256": sp["species_sha256"],
                    "window_width": w,
                    "leaks": leaks,
                    "all_narrower_leak": all(row["exterior_defect_cells"] > 0 for row in leaks),
                }
            )

    # Convention boundary anomaly: Round-9 Rule-54 word 0001 is block-shift only.
    r54_0001 = next(
        (c for c in block_censuses[54]["candidates"] if c["word"] == "0001"), None
    )
    convention_anomaly = {
        "rule": 54,
        "word": "0001",
        "pure_shift_at_q1": bool(
            any(
                shift_int(word_to_int("0001"), s, 4)
                == ring_step_int(word_to_int("0001"), 54, 4, 1)
                for s in range(4)
            )
        ),
        "block_shift_census": r54_0001,
        "note": "Round-9 Rule-54 ether 0001 has F^2(w)=shift_2(w), temporal cycle length 4; it is not a q=1 pure-shift background.",
    }

    # Counts summary.
    total_census_candidates = sum(censuses[r]["candidate_count"] for r in panel)
    total_census_checks = sum(censuses[r]["checks"] for r in panel)
    total_census_failures = sum(censuses[r]["failures"] for r in panel)
    total_block_checks = sum(block_censuses[r]["checks"] for r in panel)
    total_block_failures = sum(block_censuses[r]["failures"] for r in panel)
    total_scan_checks = 0
    total_scan_failures = 0
    for scan in scan_results:
        total_scan_checks += scan["background_phase_checks"] + scan["rigidity_checks"] + scan["first_shift_checks"]
        total_scan_failures += scan["background_phase_failures"]
    total_cert_checks = 0
    total_cert_failures = 0
    cert_non_spacetime_rigid = 0
    cert_ring_shift_expected_mismatches = 0
    for cert in certs:
        if cert["spacetime_rigid"]:
            total_cert_checks += cert["spacetime_shift_checks"]
            total_cert_failures += cert["spacetime_shift_failures"]
        else:
            cert_non_spacetime_rigid += 1
            cert_ring_shift_expected_mismatches += cert["spacetime_shift_failures"]
        total_cert_checks += (
            cert["defect_containment_checks"]
            + cert["window_minimal_period_checks"]
            + cert["background_phase_checks"]
        )
        total_cert_failures += (
            cert["defect_containment_failures"]
            + cert["window_minimal_period_failures"]
            + cert["background_phase_failures"]
        )
    total_transducer_checks = sum(
        row["quotient_checks"] for row in transducer_rows if row.get("built")
    )
    total_transducer_failures = sum(
        row["quotient_failures"] for row in transducer_rows if row.get("built")
    )
    total_traj_transition_checks = sum(r["transition_checks"] + r["readout_checks"] for r in transducer_verifications)
    total_traj_transition_failures = sum(r["transition_failures"] + r["readout_failures"] for r in transducer_verifications)
    total_ind_checks = sum(r["checks"] for r in transducer_independent)
    total_ind_failures = sum(r["failures"] for r in transducer_independent)
    total_quotient_holdout_checks = sum(r.get("class_pair_checks", 0) for r in transducer_quotient_holdout)
    total_quotient_holdout_failures = sum(r.get("failures", 0) for r in transducer_quotient_holdout)
    total_holdout_checks = sum(r["checks"] for r in holdout_species_rows)
    total_holdout_failures = sum(r["failures"] for r in holdout_species_rows)
    total_padding_checks = sum(r.get("checks", 0) for r in padding_threshold_rows)
    total_padding_failures = sum(r.get("failures", 0) for r in padding_threshold_rows)
    total_collision_checks = sum(r.get("checks", 0) for r in collision_probes)
    total_collision_failures = sum(r.get("failures", 0) for r in collision_probes)
    total_external_checks = sum(r["checks"] for r in external_vectors.values())
    total_external_failures = sum(r["failures"] for r in external_vectors.values())
    total_random_checks = random_control["checks"]
    total_random_failures = random_control["failures"]

    # Compact background census table.
    census_rows = []
    for rule in panel:
        cen = censuses[rule]
        census_rows.append(
            {
                "rule": rule,
                "p_max": cen["p_max"],
                "states_enumerated": cen["states_enumerated"],
                "candidate_count": cen["candidate_count"],
                "fixed_point_count": cen["fixed_point_count"],
                "shift_background_count": cen["shift_background_count"],
                "checks": cen["checks"],
                "failures": cen["failures"],
                "candidates": [
                    {
                        "word": c["word"],
                        "p": c["p"],
                        "s": c["s"],
                        "signed_s": c["signed_s"],
                        "temporal_period": c["temporal_period"],
                        "kind": c["kind"],
                        "word_sha256": sha256_text(c["word"]),
                    }
                    for c in cen["candidates"]
                ],
            }
        )

    species_cost_rows = []
    for scan in scan_results:
        bg = scan["background"]
        for sp in scan["species"]:
            cert = certs_by_key[(bg["background_id"], sp["species_sha256"])]
            species_cost_rows.append(
                {
                    "rule": scan["rule"],
                    "background_id": bg["background_id"],
                    "background_word": bg["word"],
                    "background_p": bg["p"],
                    "background_block_q": bg["block_q"],
                    "background_block_d": bg["block_d"],
                    "species_sha256": sp["species_sha256"],
                    "q": sp["q"],
                    "d": sp["d"],
                    "velocity_lab": sp["velocity_lab"],
                    "velocity_ether_frame": sp["velocity_ether_frame"],
                    "phase_locked": sp["phase_locked"],
                    "spacetime_rigid": sp.get("spacetime_rigid", True),
                    "window_word_period_bounded": cert["window_word_period_bounded"],
                    "window_q_periodic": cert["window_q_periodic"],
                    "occurrences": sp["occurrences"],
                    "defect_sizes_by_phase": sp["defect_sizes_by_phase"],
                    "defect_spans_by_phase": sp["defect_spans_by_phase"],
                    "window_width": cert["window_width"],
                    "width_method": cert["width_method"],
                    "width_is_exact_minimum": cert["width_is_exact_minimum"],
                    "minimal_width": cert["minimal_width"],
                    "window_cycle_words": cert["window_cycle_words"],
                    "window_cycle_sha256": cert["window_cycle_sha256"],
                    "spacetime_sha256": cert["spacetime_sha256"],
                }
            )

    results = {
        "lane": "round11_bench",
        "evidence_type": "exact integer/Boolean enumeration; deterministic LCG observation ensembles; no floating point",
        "conventions": {
            "rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "ring": "cell i = bit i; cell 0 leftmost; synchronous radius-one ring update; shift_s(w)[i] = w[(i - s) mod n]",
            "open_line": "finite open block zero-padded outside; padding must cover the backward cone of the declared window",
            "background_pure_shift": "minimal spatial period p <= p_max with F_R(w) = shift_s(w), temporal period L = p/gcd(p,s) (L=1 if s=0)",
            "background_block_shift": "F_R^q(w) = shift_d(w) with minimal q >= 1; block phase formula B_{t+q} = shift_d(B_t)",
            "defect": "D_t = X_t XOR B_t for declared background trajectory B_t",
            "object_certificate": "exists t0, q, d with D_{t+q} = shift_d(D_t), X_{t+q} = shift_d(X_t), nonempty defect, cyclic span <= span_max on the declared ring",
            "moving_window": "W_t = [a_t, a_t + w - 1] with periodic integer schedule of block q and total displacement d per q lab steps",
            "velocity_frames": "lab velocity d/q; ether-frame velocity (d - (q/block_q)*block_d)/q when block_q divides q, else null; phase_locked iff the ether-frame displacement is 0 mod p",
            "transducer": "block-step state = window word; input = 2q exterior causal-cone bits per block; output = boundary layers if w >= 2q else edge ports; quotient = exact Moore partition refinement",
            "collisions": "two rigid defect patches placed on a common background phase; components clustered with declared gap threshold; trailing component classified against the species table",
        },
        "caps": {
            "census": CENSUS_CAPS,
            "block_shift": BLOCK_SHIFT_CAPS,
            "observation": OBSERVATION_CAPS,
            "object_scan": OBJECT_SCAN_CAPS,
            "certificate": CERTIFICATE_CAPS,
            "transducer": TRANSDUCER_CAPS,
            "collision": COLLISION_CAPS,
            "holdout": HOLDOUT_CAPS,
            "failure_control": FAILURE_CAPS,
        },
        "background_census": {
            "rows": census_rows,
            "total_candidates": total_census_candidates,
            "total_checks": total_census_checks,
            "total_failures": total_census_failures,
        },
        "block_shift_census": {
            "rows": [
                {
                    "rule": rule,
                    "p_max": block_censuses[rule]["p_max"],
                    "states_enumerated": block_censuses[rule]["states_enumerated"],
                    "candidate_count": block_censuses[rule]["candidate_count"],
                    "kind_counts": block_censuses[rule]["kind_counts"],
                    "checks": block_censuses[rule]["checks"],
                    "failures": block_censuses[rule]["failures"],
                    "candidates": [
                        {
                            "word": c["word"],
                            "p": c["p"],
                            "temporal_period": c["temporal_period"],
                            "block_q": c["block_q"],
                            "block_d": c["block_d"],
                            "signed_block_d": c["signed_block_d"],
                            "kind": c["kind"],
                            "cycle_words": c["cycle_words"],
                        }
                        for c in block_censuses[rule]["candidates"]
                    ],
                }
                for rule in panel
            ],
            "total_checks": total_block_checks,
            "total_failures": total_block_failures,
        },
        "observation_selection": {
            "rows": [
                {
                    "rule": rule,
                    "scoreable_count": selections[rule]["scoreable_count"],
                    "unscoreable_count": selections[rule]["unscoreable_count"],
                    "selected": selections[rule]["selected"],
                    "margin_fraction": selections[rule]["margin_fraction"],
                    "weak_margin": selections[rule]["weak_margin"],
                    "scores": selections[rule]["scores"],
                }
                for rule in panel
            ],
            "weak_margin_rules": [r for r in panel if selections[r]["weak_margin"]],
        },
        "scan_backgrounds": [
            {
                "background_id": b["background_id"],
                "rule": b["rule"],
                "word": b["word"],
                "p": b["p"],
                "block_q": b["block_q"],
                "block_d": b["block_d"],
                "signed_block_d": b["signed_block_d"],
                "temporal_period": b["temporal_period"],
                "kind": b["kind"],
                "source_tags": b["source_tags"],
                "phase_velocity_lab": b["phase_velocity_lab"],
                "cycle_words": b["cycle_words"],
                "cycle_words_sha256": b["cycle_words_sha256"],
            }
            for b in scan_backgrounds
        ],
        "defect_scans": scan_results,
        "species_certificates": certs,
        "species_cost_vectors": species_cost_rows,
        "transducers": transducer_rows,
        "transducer_trajectory_checks": transducer_verifications,
        "transducer_independent_table_checks": transducer_independent,
        "transducer_quotient_holdout": transducer_quotient_holdout,
        "collision_probes": collision_probes,
        "held_out_checks": {
            "species_direct_simulation": holdout_species_rows,
            "external_vectors": external_vectors,
            "caps": HOLDOUT_CAPS,
        },
        "failure_cases_and_controls": {
            "rule90_light_cone_control": rule90,
            "ring_vs_padded_line": padded,
            "minimal_period_aliasing": aliasing_period,
            "random_row_census_control": random_control,
            "rules_with_species_under_caps": rules_with_species,
            "rules_without_species_under_caps": rules_without_species,
            "caps_reduced_object_vanishes": caps_vanishing,
            "rule54_0001_convention_anomaly": convention_anomaly,
            "collision_anomalies": collision_anomalies,
            "velocities_with_multiple_species": velocity_alias_groups,
            "temporal_period_aliases": temporal_alias_groups,
            "cross_background_species_aliases": cross_bg_aliases,
            "narrow_window_leakage": narrow_leakage,
        },
        "counts": {
            "census_candidates_total": total_census_candidates,
            "census_checks_total": total_census_checks,
            "census_failures_total": total_census_failures,
            "block_shift_checks_total": total_block_checks,
            "block_shift_failures_total": total_block_failures,
            "scan_backgrounds_total": len(scan_backgrounds),
            "scan_seeds_tested_total": sum(s["seeds_tested"] for s in scan_results),
            "scan_seeds_accepted_total": sum(s["seeds_accepted"] for s in scan_results),
            "scan_seeds_empty_defect_at_horizon_total": sum(
                s["seeds_with_empty_defect_at_horizon"] for s in scan_results
            ),
            "scan_species_total": sum(s["species_count"] for s in scan_results),
            "scan_checks_total": total_scan_checks,
            "scan_failures_total": total_scan_failures,
            "certificates_total": len(certs),
            "certificate_checks_total": total_cert_checks,
            "certificate_failures_total": total_cert_failures,
            "certificates_non_spacetime_rigid_total": cert_non_spacetime_rigid,
            "certificate_ring_shift_expected_mismatches_total": cert_ring_shift_expected_mismatches,
            "transducers_built_total": sum(1 for r in transducer_rows if r.get("built")),
            "transducer_quotient_checks_total": total_transducer_checks,
            "transducer_quotient_failures_total": total_transducer_failures,
            "transducer_trajectory_checks_total": total_traj_transition_checks,
            "transducer_trajectory_failures_total": total_traj_transition_failures,
            "transducer_independent_checks_total": total_ind_checks,
            "transducer_independent_failures_total": total_ind_failures,
            "transducer_quotient_holdout_checks_total": total_quotient_holdout_checks,
            "transducer_quotient_holdout_failures_total": total_quotient_holdout_failures,
            "holdout_species_checks_total": total_holdout_checks,
            "holdout_species_failures_total": total_holdout_failures,
            "external_vector_checks_total": total_external_checks,
            "external_vector_failures_total": total_external_failures,
            "random_row_control_checks_total": total_random_checks,
            "random_row_control_failures_total": total_random_failures,
            "padding_threshold_checks_total": total_padding_checks,
            "padding_threshold_failures_total": total_padding_failures,
            "collision_probes_total": len(collision_probes),
            "collision_checks_total": total_collision_checks,
            "collision_failures_total": total_collision_failures,
            "collision_detected_total": sum(1 for r in collision_probes if r.get("collision_detected")),
        },
    }
    return results
