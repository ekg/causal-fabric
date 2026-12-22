"""Adversarial controls and alternative-background checks for the catalogue.

Every check here is exact finite arithmetic with declared deterministic seeds.
Negative results are preserved verbatim (in particular, the non-selected
``0111`` period-4 background supports rigid defects within the same caps; it
is not reported as an empty control).
"""

from __future__ import annotations

from typing import Dict, List, Sequence

from .interfaces import PerStepGraph, edge_output_int, moore_refine
from .rules import (
    RULE30,
    lcg_row_int,
    reflected_rule,
    ring_step_int,
    shift_int,
    span_of_offsets,
    support_offsets,
)
from .species import background_ring, discover_species


def rule30_control(background: Dict, scan_caps: Dict) -> Dict:
    """Same seed-scan caps on Rule 30 on its all-zero fixed background."""
    caps = dict(scan_caps)
    caps["rule"] = RULE30
    result = discover_species(RULE30, background, caps)
    return {
        "rule": RULE30,
        "background": background,
        "caps": result["caps"],
        "seeds_tested": result["seeds_tested"],
        "seeds_accepted": result["seeds_accepted"],
        "seeds_rejected": result["seeds_rejected"],
        "species_count": result["species_count"],
        "full_shift_failures": result["full_shift_failures"],
        "by_seed_len": result["by_seed_len"],
    }


def nonselected_background_scans(
    rule: int, selected_word: str, candidates: Sequence[Dict], scan_caps: Dict
) -> Dict:
    """Run the same seed scan on every other discovered pure-shift background."""
    rows: List[Dict] = []
    for cand in candidates:
        if cand["word"] == selected_word:
            continue
        bg = {"word": cand["word"], "p": cand["p"], "s": cand["s"]}
        result = discover_species(rule, bg, dict(scan_caps))
        rows.append(
            {
                "word": cand["word"],
                "p": cand["p"],
                "s": cand["s"],
                "ring_width": result["caps"]["ring_width"],
                "seeds_tested": result["seeds_tested"],
                "seeds_accepted": result["seeds_accepted"],
                "seeds_rejected": result["seeds_rejected"],
                "species_count": result["species_count"],
                "full_shift_failures": result["full_shift_failures"],
                "species": [
                    {
                        "q": sp["q"],
                        "d": sp["d"],
                        "defect_sizes_by_phase": sp["defect_sizes_by_phase"],
                        "occurrences": sp["occurrences"],
                    }
                    for sp in result["species"]
                ],
            }
        )
    return {"rule": rule, "selected_word": selected_word, "scans": rows}


def random_rows_control(
    rule: int,
    background: Dict,
    ring_width: int,
    horizon: int,
    trials: int,
    seed: int,
    stride: int,
    q_max: int,
    d_abs_max: int,
    span_cap: int,
) -> Dict:
    """LCG random ring rows: no localized defect and no valid block pair."""
    base0 = background_ring(background, ring_width)
    rows_with_valid_pair = 0
    rows_with_localized_defect = 0
    rows_with_nonempty_defect = 0
    pair_checks = 0
    valid_pair_rows: List[int] = []
    for trial in range(trials):
        row = lcg_row_int(seed + trial * stride, ring_width)
        xs = [row]
        for _ in range(horizon):
            xs.append(ring_step_int(xs[-1], rule, ring_width, 1))
        d0 = row ^ base0
        if d0:
            rows_with_nonempty_defect += 1
            offs = support_offsets(d0)
            if span_of_offsets(offs) <= span_cap:
                rows_with_localized_defect += 1
        found_pair = False
        for q in range(1, q_max + 1):
            if horizon - q < 0:
                continue
            for d in range(-d_abs_max, d_abs_max + 1):
                ok = True
                for t in range(0, horizon - q + 1):
                    pair_checks += 1
                    if shift_int(xs[t], d, ring_width) != xs[t + q]:
                        ok = False
                        break
                if ok:
                    found_pair = True
                    break
            if found_pair:
                break
        if found_pair:
            rows_with_valid_pair += 1
            valid_pair_rows.append(trial)
    return {
        "rule": rule,
        "ring_width": ring_width,
        "horizon": horizon,
        "trials": trials,
        "seed": seed,
        "stride": stride,
        "q_max": q_max,
        "d_abs_max": d_abs_max,
        "span_cap": span_cap,
        "pair_checks": pair_checks,
        "rows_with_nonempty_defect_at_t0": rows_with_nonempty_defect,
        "rows_with_localized_defect_at_t0": rows_with_localized_defect,
        "rows_with_valid_block_pair": rows_with_valid_pair,
        "valid_pair_trial_indices": valid_pair_rows,
    }


def reflection_rule_control(rule: int) -> Dict:
    """Exact reflection table check: left/right reflection sends 110 to 124."""
    return {
        "rule": rule,
        "reflected_rule": reflected_rule(rule),
        "is_reflection_symmetric": reflected_rule(rule) == rule,
        "neighbourhood_table": [
            {
                "left": l,
                "center": c,
                "right": h,
                "f_original": (rule >> (4 * l + 2 * c + h)) & 1,
                "f_reflected": (reflected_rule(rule) >> (4 * h + 2 * c + l)) & 1,
            }
            for l in (0, 1)
            for c in (0, 1)
            for h in (0, 1)
        ],
    }


def window_growth_scan(
    rule: int,
    entry: Dict,
    witness: Dict,
    widths: Sequence[int],
) -> Dict:
    """Exact per-step reachable/quotient growth for wider windows in the same frame."""
    q = entry["q"]
    d = entry["d"]
    increments = tuple(entry["balanced_schedule_increments"])
    offsets = list(witness["offsets"])
    supports = witness["supports_can"]
    xs = witness["xs"]
    t_can = witness["t_can"]
    n_ring = entry["ring_width"]
    rows: List[Dict] = []
    for w in widths:
        a0 = max(
            supports[r][-1] - offsets[r] - w + 1 for r in range(q)
        )
        window_words = []
        for r in range(q):
            a = a0 + offsets[r]
            x = 0
            for j in range(w):
                if (xs[t_can + r] >> ((a + j) % n_ring)) & 1:
                    x |= 1 << j
            window_words.append(x)
        graph = PerStepGraph(rule, q, d, w, increments)
        size = graph.size
        starts = [r * size + window_words[r] for r in range(q)]
        reachable = graph.reachable(starts, 250000)
        q_word = moore_refine(
            reachable, graph.row, lambda sid: sid % size, "window_word"
        )
        q_edges = moore_refine(
            reachable,
            graph.row,
            lambda sid: edge_output_int(sid % size, w),
            "edge_ports",
        )
        rows.append(
            {
                "window_width": w,
                "reachable_states": len(reachable),
                "quotient_states_window_readout": q_word["quotient_states"],
                "quotient_states_edge_readout": q_edges["quotient_states"],
                "iterations_window_readout": q_word["iterations"],
                "iterations_edge_readout": q_edges["iterations"],
            }
        )
    return {
        "species_id": entry.get("id"),
        "q": q,
        "d": d,
        "increments": list(increments),
        "widths": list(widths),
        "rows": rows,
    }


def fixed_point_window_control(
    fixed_points: Sequence[int],
    width: int,
    trials: int,
    seed: int,
    stride: int,
) -> Dict:
    """Deterministic LCG window sample checked against the natural fixed points."""
    fixed_set = set(int(v) for v in fixed_points)
    hits: List[int] = []
    for trial in range(trials):
        row = lcg_row_int(seed + trial * stride, width)
        if row in fixed_set:
            hits.append(trial)
    return {
        "width": width,
        "fixed_points_count": len(fixed_set),
        "trials": trials,
        "hits": len(hits),
        "trial_indices": hits,
    }
