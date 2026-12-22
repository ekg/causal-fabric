"""Declared concrete CA constructs for the Round-14 bench lane.

Fresh, stdlib-only exact computations.  Every construct is bounded by declared
caps; matching prior verified counts is labelled ``independently reproduced``.
"""

from __future__ import annotations

from typing import Dict, List

from . import eca

ETHER_WORD = "00010011011111"
ETHER_P = 14
ETHER_S = 10


def _span(x: int) -> int:
    if x == 0:
        return 0
    lo = (x & -x).bit_length() - 1
    return x.bit_length() - lo


def _support(x: int) -> List[int]:
    return [i for i in range(x.bit_length()) if (x >> i) & 1]


def rule110_glider(caps: Dict[str, int]) -> Dict[str, object]:
    rule = 110
    p, s, word = ETHER_P, ETHER_S, ETHER_WORD
    ring_width = caps["glider_ring_width"]  # multiple of p
    horizon = caps["glider_closed_form_horizon"]
    defect_support = [152, 154, 155]
    q, d = 3, 2

    def background(t: int) -> int:
        return eca.phase_row_int(word, (s * t) % p, ring_width)

    e0 = 0
    for pos in defect_support:
        e0 |= 1 << pos
    x0 = background(0) ^ e0
    rows = [x0]
    for _ in range(horizon):
        rows.append(eca.ring_step_int(rows[-1], rule, ring_width))

    # Closed form at block times t = q*n.
    comps = 0
    mismatches = 0
    block_times = []
    for n in range(horizon // q + 1):
        t = q * n
        block_times.append(t)
        expected = background(t)
        for pos in defect_support:
            expected ^= 1 << ((pos + d * n) % ring_width)
        mismatches += bin(rows[t] ^ expected).count("1")
        comps += ring_width

    spans_first_cycle = [
        _span(rows[t] ^ background(t)) for t in range(2 * q)
    ]

    # Single-cell perturbation scan on the declared cells and horizon.
    flip_cells = list(range(150, 158))
    pert_horizon = caps["glider_perturbation_horizon"]
    mode_width_cap = caps["glider_mode_width_cap"]
    outcome_counts: Dict[str, int] = {}
    details = []
    for cell in flip_cells:
        xp = x0 ^ (1 << cell)
        rr = [xp]
        for _ in range(pert_horizon):
            rr.append(eca.ring_step_int(rr[-1], rule, ring_width))
        spans = [_span(rr[t] ^ background(t)) for t in range(pert_horizon + 1)]
        max_span = max(spans)
        final_defect = rr[pert_horizon] ^ background(pert_horizon)
        if final_defect == 0:
            outcome = "annihilates"
        elif max_span > mode_width_cap:
            outcome = "spreading"
        else:
            outcome = "bounded_within_mode_width_cap"
        outcome_counts[outcome] = outcome_counts.get(outcome, 0) + 1
        details.append(
            {
                "flip_cell": cell,
                "final_defect_count": bin(final_defect).count("1"),
                "max_defect_span": max_span,
                "identical_to_unperturbed": rows[pert_horizon] == rr[pert_horizon],
                "outcome": outcome,
            }
        )
    return {
        "name": "rule110_glider",
        "kind": "declared_ca_construct",
        "rule": rule,
        "background_word": word,
        "p": p,
        "s": s,
        "ring_width": ring_width,
        "defect_support_t0": defect_support,
        "induction_certificate": {
            "q": q,
            "d": d,
            "closed_form": "X_{3n}[i] = B_{3n}[i] XOR 1[i - 2n in {152,154,155}]",
            "block_times": len(block_times),
            "cell_comparisons": comps,
            "mismatches": mismatches,
            "verified": mismatches == 0,
        },
        "spans_first_cycle": spans_first_cycle,
        "perturbation_scan": {
            "flip_cells": flip_cells,
            "horizon": pert_horizon,
            "mode_width_cap": mode_width_cap,
            "outcome_counts": outcome_counts,
            "restored_identical_count": sum(
                1 for x in details if x["identical_to_unperturbed"]
            ),
            "details": details,
        },
    }


def rule184_car(caps: Dict[str, int]) -> Dict[str, object]:
    rule = 184
    ring_width = caps["car_ring_width"]
    horizon = caps["car_horizon"]
    pos0 = 20
    x0 = 1 << pos0
    rows = [x0]
    for _ in range(horizon):
        rows.append(eca.ring_step_int(rows[-1], rule, ring_width))
    closed_mismatches = 0
    for t in range(horizon + 1):
        expected = 1 << ((pos0 + t) % ring_width)
        closed_mismatches += bin(rows[t] ^ expected).count("1")

    flip_cells = list(range(17, 24))
    pert_horizon = caps["car_horizon"]
    outcome_counts: Dict[str, int] = {}
    details = []
    for cell in flip_cells:
        xp = x0 ^ (1 << cell)
        rr = [xp]
        for _ in range(pert_horizon):
            rr.append(eca.ring_step_int(rr[-1], rule, ring_width))
        weights = [bin(r).count("1") for r in rr]
        spans = [_span(r) for r in rr]
        final_weight = weights[-1]
        if final_weight == 0:
            outcome = "annihilates"
        elif final_weight == 2 and max(spans) <= ring_width:
            outcome = "bounded_two_particle"
        else:
            outcome = "other"
        outcome_counts[outcome] = outcome_counts.get(outcome, 0) + 1
        details.append(
            {
                "flip_cell": cell,
                "final_particle_count": final_weight,
                "max_span": max(spans),
                "outcome": outcome,
            }
        )

    # Exact particle-number conservation obstruction.
    local_checks = 0
    local_failures = 0
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                f = eca.rule_output(rule, l, c, h)
                local_checks += 1
                if f - c != l - l * c + c * h - c:
                    local_failures += 1
    ring_checks = 0
    ring_failures = 0
    single_checks = 0
    single_failures = 0
    for n in range(1, 9):
        for x in range(1 << n):
            y = eca.ring_step_int(x, rule, n)
            ring_checks += 1
            if bin(y).count("1") != bin(x).count("1"):
                ring_failures += 1
            if bin(x).count("1") == 1:
                single_checks += 1
                if bin(y).count("1") != 1:
                    single_failures += 1
    return {
        "name": "rule184_car",
        "kind": "declared_ca_construct",
        "rule": rule,
        "background_word": "0",
        "p": 1,
        "s": 0,
        "ring_width": ring_width,
        "defect_support_t0": [pos0],
        "maintenance": {
            "q": 1,
            "d": 1,
            "steps_checked": horizon + 1,
            "cell_comparisons": (horizon + 1) * ring_width,
            "mismatches": closed_mismatches,
            "verified": closed_mismatches == 0,
        },
        "perturbation_scan": {
            "flip_cells": flip_cells,
            "horizon": pert_horizon,
            "outcome_counts": outcome_counts,
            "restored_single_particle_count": 0,
            "details": details,
        },
        "particle_number_conservation": {
            "local_identity_checks": local_checks,
            "local_identity_failures": local_failures,
            "ring_states_checked": ring_checks,
            "ring_identity_failures": ring_failures,
            "single_particle_states_checked": single_checks,
            "single_particle_preservation_failures": single_failures,
            "single_to_two_particle_possible": False,
        },
    }


def rule90_duplication(caps: Dict[str, int]) -> Dict[str, object]:
    width = 9
    center = 4
    x0 = 1 << center
    target = (1 << (center - 1)) | (1 << (center + 1))
    duplicating_rules = []
    for rule in range(256):
        nxt = eca.line_step_int(x0, rule, width, 0, 0)
        if nxt == target:
            duplicating_rules.append(rule)
    bit_conditions_ok = all(
        eca.rule_output(r, 0, 0, 0) == 0
        and eca.rule_output(r, 0, 0, 1) == 1
        and eca.rule_output(r, 1, 0, 0) == 1
        and eca.rule_output(r, 0, 1, 0) == 0
        for r in duplicating_rules
    )
    lucas_width = caps["rule90_lucas_width"]
    lucas_center = lucas_width // 2
    lucas_horizon = caps["rule90_lucas_horizon"]
    row = 1 << lucas_center
    rows = [row]
    for _ in range(lucas_horizon):
        rows.append(eca.line_step_int(rows[-1], 90, lucas_width, 0, 0))
    comps = 0
    mismatches = 0
    for t in range(lucas_horizon + 1):
        expected = 0
        for k in range(t + 1):
            if (k & ~t) == 0:
                pos = lucas_center + 2 * k - t
                if 0 <= pos < lucas_width:
                    expected |= 1 << pos
        mismatches += bin(rows[t] ^ expected).count("1")
        comps += lucas_width
    dup_next = eca.line_step_int(x0, 90, width, 0, 0)
    return {
        "name": "rule90_duplication",
        "kind": "declared_ca_construct",
        "rule": 90,
        "scan": {
            "line_width": width,
            "seed_cell": center,
            "rules_checked": 256,
            "duplicating_rules": duplicating_rules,
            "duplicating_count": len(duplicating_rules),
            "bit_conditions_verified": bit_conditions_ok,
            "example_rows": [
                eca.int_to_word(x0, width),
                eca.int_to_word(dup_next, width),
            ],
        },
        "construction": {
            "line_width": lucas_width,
            "center": lucas_center,
            "horizon": lucas_horizon,
            "first_two_rows": [
                eca.int_to_word(rows[0], lucas_width),
                eca.int_to_word(rows[1], lucas_width),
            ],
            "lucas_cell_comparisons": comps,
            "lucas_mismatches": mismatches,
            "lucas_verified": mismatches == 0,
            "heritable_copy_proxy": True,
            "operational_note": "one single-cell defect yields two single-cell "
            "defects of the same declared type in one exact step",
        },
    }


def rule30_spread(caps: Dict[str, int]) -> Dict[str, object]:
    rule = 30
    width = caps["rule30_width"]
    center = width // 2
    horizon = caps["rule30_horizon"]
    row = 1 << center
    rows = [row]
    for _ in range(horizon):
        rows.append(eca.line_step_int(rows[-1], rule, width, 0, 0))
    spans = [_span(r) for r in rows]
    spans_match = all(spans[t] == 2 * t + 1 for t in range(horizon + 1))
    q_max = caps["rule30_q_max"]
    d_max = caps["rule30_d_max"]
    t0_max = caps["rule30_t0_max"]
    min_checks = caps["rule30_min_checks"]
    checks = 0
    candidates = 0
    margin = 10
    for t0 in range(t0_max + 1):
        for q in range(1, q_max + 1):
            if t0 + q + min_checks - 1 > horizon:
                continue
            for d in range(-d_max, d_max + 1):
                checks += 1
                ok = True
                for k in range(min_checks):
                    a = rows[t0 + q + k]
                    b = rows[t0 + k]
                    for i in range(margin, width - margin):
                        src = i - d
                        if not (margin <= src < width - margin):
                            ok = False
                            break
                        if ((a >> i) & 1) != ((b >> src) & 1):
                            ok = False
                            break
                    if not ok:
                        break
                if ok:
                    candidates += 1
    return {
        "name": "rule30_spread",
        "kind": "declared_ca_construct",
        "rule": rule,
        "line_width": width,
        "seed_cell": center,
        "horizon": horizon,
        "spans_match_2t_plus_1": spans_match,
        "spans_first_six": spans[:6],
        "final_span": spans[-1],
        "rigid_scan": {
            "q_max": q_max,
            "d_max": d_max,
            "t0_max": t0_max,
            "min_checks": min_checks,
            "checks": checks,
            "candidates": candidates,
        },
        "localized_rigid_mode_found": candidates > 0,
        "negative_control": True,
    }


def rule110_shifted_ether_pair(caps: Dict[str, int]) -> Dict[str, object]:
    rule = 110
    p, s, word = ETHER_P, ETHER_S, ETHER_WORD
    ring_width = caps["witness_ring_width"]
    interval = list(caps["witness_interval"])
    phase_delta = caps["witness_phase_delta"]
    horizon = caps["witness_horizon"]
    sample_times = list(caps["witness_sample_times"])

    row = eca.phase_row_int(word, 0, ring_width)
    inner = eca.phase_row_int(word, phase_delta, ring_width)
    mask = ((1 << interval[1]) - 1) ^ ((1 << interval[0]) - 1)
    row = (row & ~mask) | (inner & mask)
    rows = [row]
    for _ in range(horizon):
        rows.append(eca.ring_step_int(rows[-1], rule, ring_width))

    diff_counts = []
    for t in sample_times:
        ref = eca.phase_row_int(word, (s * t) % p, ring_width)
        diff_counts.append(bin(rows[t] ^ ref).count("1"))

    # Exact two-domain cut interval under evolving phases 0 and phase_delta.
    left_seq = []
    right_seq = []
    cut_widths = []
    failures = 0
    piecewise_ok = 0
    for t in range(horizon + 1):
        ph0 = eca.phase_row_int(word, (s * t) % p, ring_width)
        phd = eca.phase_row_int(word, (phase_delta + s * t) % p, ring_width)
        m0 = rows[t] ^ ph0
        md = rows[t] ^ phd
        if m0 == 0 or md == 0:
            failures += 1
            left_seq.append(None)
            right_seq.append(None)
            continue
        lo0 = (m0 & -m0).bit_length() - 1
        hi0 = m0.bit_length() - 1
        mid_mask = ((1 << (hi0 + 1)) - 1) ^ ((1 << lo0) - 1)
        if md & mid_mask:
            failures += 1
            left_seq.append(None)
            right_seq.append(None)
            continue
        low = md & ((1 << lo0) - 1)
        max_low = low.bit_length() - 1 if low else -1
        high = md >> (hi0 + 1)
        min_high = (hi0 + 1) + ((high & -high).bit_length() - 1) if high else ring_width
        a_min = max_low + 1
        a_max = lo0
        b_min = hi0 + 1
        b_max = min_high
        if a_min > a_max or b_min > b_max:
            failures += 1
            left_seq.append(None)
            right_seq.append(None)
            continue
        piecewise_ok += 1
        left_seq.append(a_min)
        right_seq.append(b_max)
        cut_widths.append((a_max - a_min + 1, b_max - b_min + 1))

    left_recurrence = {"q": 4, "d": -2, "checks": 0, "failures": 0}
    right_recurrence = {"q": 3, "d": 2, "checks": 0, "failures": 0}
    if failures == 0:
        for t in range(0, horizon + 1 - left_recurrence["q"]):
            left_recurrence["checks"] += 1
            if left_seq[t + left_recurrence["q"]] - left_seq[t] != left_recurrence["d"]:
                left_recurrence["failures"] += 1
        for t in range(0, horizon + 1 - right_recurrence["q"]):
            right_recurrence["checks"] += 1
            if right_seq[t + right_recurrence["q"]] - right_seq[t] != right_recurrence["d"]:
                right_recurrence["failures"] += 1

    left_charge = phase_delta % p
    right_charge = (-phase_delta) % p
    return {
        "name": "rule110_shifted_ether_pair",
        "kind": "declared_ca_construct",
        "rule": rule,
        "background_word": word,
        "p": p,
        "s": s,
        "ring_width": ring_width,
        "interval": interval,
        "inserted_phase_delta": phase_delta,
        "horizon": horizon,
        "sample_times": sample_times,
        "diff_counts_at_sample_times": diff_counts,
        "piecewise_checks": piecewise_ok,
        "piecewise_failures": failures,
        "cut_interval_width_first": list(cut_widths[0]) if cut_widths else None,
        "cut_interval_width_max": max(max(a, b) for a, b in cut_widths) if cut_widths else 0,
        "left_boundary": {
            **left_recurrence,
            "velocity": "-1/2",
            "charge": left_charge,
        },
        "right_boundary": {
            **right_recurrence,
            "velocity": "2/3",
            "charge": right_charge,
        },
        "charge_sum_mod_p": (left_charge + right_charge) % p,
        "two_domain_persists_all_t": failures == 0,
    }


def rule184_alternating_domain_wall(caps: Dict[str, int]) -> Dict[str, object]:
    rule = 184
    n = caps["domain_wall_ring"]
    word = "01"
    p, s = 2, 1
    interval = [30, 40]
    horizon = caps["domain_wall_horizon"]
    row = eca.phase_row_int(word, 0, n)
    inner = eca.phase_row_int(word, 1, n)
    mask = ((1 << interval[1]) - 1) ^ ((1 << interval[0]) - 1)
    row = (row & ~mask) | (inner & mask)
    rows = [row]
    seen = {row: 0}
    eventual = None
    for t in range(1, caps["domain_wall_cycle_cap"] + 1):
        row = eca.ring_step_int(row, rule, n)
        rows.append(row)
        if row in seen and eventual is None:
            eventual = {
                "transient_length": seen[row],
                "cycle_length": t - seen[row],
                "first_repeat_time": t,
            }
        seen[row] = t
    piecewise_ok = 0
    for t in range(caps["domain_wall_piecewise_steps"]):
        ph_l = eca.phase_row_int(word, (s * t) % p, n)
        ph_r = eca.phase_row_int(word, (1 + s * t) % p, n)
        a = interval[0] - t
        b = interval[1] + t
        mm = ((1 << b) - 1) ^ ((1 << a) - 1)
        expected = (ph_l & ~mm) | (ph_r & mm)
        if rows[t] == expected:
            piecewise_ok += 1
    weights = [bin(r).count("1") for r in rows[: horizon + 1]]
    return {
        "name": "rule184_alternating_domain_wall",
        "kind": "declared_ca_construct",
        "rule": rule,
        "ring_n": n,
        "background_word": word,
        "p": p,
        "s": s,
        "interval_t0": interval,
        "horizon": horizon,
        "piecewise_checks": caps["domain_wall_piecewise_steps"],
        "piecewise_matches": piecewise_ok,
        "piecewise_verified": piecewise_ok == caps["domain_wall_piecewise_steps"],
        "particle_count_checks": len(weights),
        "particle_count_values": sorted(set(weights)),
        "eventual_cycle": eventual,
    }
