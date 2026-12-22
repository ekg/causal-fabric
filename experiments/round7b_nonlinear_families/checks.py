"""Bounded exact verification batteries for Round-7B lane 6.

Every check here is an exact finite computation with explicit guards:
rings have small declared width or a declared periodic SLP repetition count;
nilpotence search is capped at k_max; affine enumeration is capped; block CA
tests cap submask counts.  The checks validate implemented fixtures and the
finite instances they cover; they are not proofs beyond those caps and are
never used to infer an asymptotic exponent.
"""

from __future__ import annotations

from itertools import product
from typing import Dict, List, Sequence, Tuple

from . import block_ca as bc
from . import monoids as mo
from . import queries as q
from . import rules as rl
from .slp import SLP, periodic_slp


# ---------------------------------------------------------------------------
# Ring CA helpers (exact brute force)
# ---------------------------------------------------------------------------


def ring_step(rule: int, row: Sequence[int]) -> Tuple[int, ...]:
    n = len(row)
    return tuple(
        rl.rule_bit(
            rule,
            row[(i - 1) % n],
            row[i],
            row[(i + 1) % n],
        )
        for i in range(n)
    )


def ring_state_at_time(rule: int, row: Sequence[int], time: int) -> Tuple[int, ...]:
    """Exact brute state at arbitrary integer time via functional-graph cycle."""
    cur = tuple(row)
    if time == 0:
        return cur
    seen: Dict[Tuple[int, ...], int] = {}
    order: List[Tuple[int, ...]] = []
    t = 0
    while cur not in seen:
        seen[cur] = t
        order.append(cur)
        cur = ring_step(rule, cur)
        t += 1
    cycle_start = seen[cur]
    cycle_len = t - cycle_start
    if time < cycle_start:
        return order[time]
    idx = cycle_start + (time - cycle_start) % cycle_len
    return order[idx]


def ring_state_at_time_with_map(
    mapping: Dict[int, int], start: int, time: int
) -> int:
    """Evaluate a precomputed small-ring transition map at arbitrary integer time."""
    if time == 0:
        return start
    seen: Dict[int, int] = {}
    order: List[int] = []
    cur = start
    t = 0
    while cur not in seen:
        seen[cur] = t
        order.append(cur)
        cur = mapping[cur]
        t += 1
    cycle_start = seen[cur]
    cycle_len = t - cycle_start
    if time < cycle_start:
        return order[time]
    idx = cycle_start + (time - cycle_start) % cycle_len
    return order[idx]


def ring_transition_map(rule: int, width: int) -> Dict[int, int]:
    out: Dict[int, int] = {}
    for state in range(1 << width):
        row = [(state >> j) & 1 for j in range(width)]
        new = ring_step(rule, row)
        mask = 0
        for j, bit in enumerate(new):
            mask |= bit << j
        out[state] = mask
    return out


def row_to_mask(row: Sequence[int]) -> int:
    mask = 0
    for j, bit in enumerate(row):
        mask |= (int(bit) & 1) << j
    return mask


def mask_to_row(mask: int, width: int) -> Tuple[int, ...]:
    return tuple((mask >> j) & 1 for j in range(width))


# ---------------------------------------------------------------------------
# 1. SLP and monoid exactness
# ---------------------------------------------------------------------------


def check_slp_monoid_battery() -> Dict[str, object]:
    checks = 0
    failures = 0
    words = [
        (1,), (0,), (1, 0), (0, 1, 1), (1, 0, 1, 0, 0),
        (1, 1, 0, 1, 0, 1, 1, 0), (0, 0, 0, 1, 0, 1, 0, 0, 1),
    ]
    # deterministic LCG words for a few lengths
    x = 12345
    for n in (6, 9, 12):
        x = 12345
        w = []
        for _ in range(n):
            x = (1103515245 * x + 12345) & 0x7FFFFFFF
            w.append((x >> 5) & 1)
        words.append(tuple(w))

    for word in words:
        s = SLP.from_word(word)
        checks += 1
        if s.expand() != word:
            failures += 1
        # point queries
        for pos, bit in enumerate(word):
            b, visits = s.point(pos)
            checks += 1
            if b != bit or visits < 1:
                failures += 1
        # reverse / complement
        if s.reverse().expand() != tuple(reversed(word)):
            failures += 1
        checks += 1
        if s.complement().expand() != tuple(1 - b for b in word):
            failures += 1
        checks += 1
        # summaries
        pre_b = mo.bits_summary_precomputed(s)
        pre_a = mo.anchors_summary_precomputed(s)
        assert pre_b is not None and pre_a is not None
        n = len(word)
        for left in range(n):
            for right in range(left + 1, n + 1):
                sub = word[left:right]
                bs, _ = mo.bit_summary_range(s, pre_b, left, right)
                checks += 1
                if bs != mo.bit_summary_of_word(sub):
                    failures += 1
                asum, _ = mo.finite_range_summary(
                    s, pre_a, left, right,
                    mo.combine_anchor_summary, mo.EMPTY_ANCHOR_SUMMARY,
                )
                checks += 1
                if asum != mo.anchor_summary_of_word(sub):
                    failures += 1
        # periodic summaries vs literal repetition
        for start in range(-2 * n, 2 * n + 1):
            for length in range(0, 2 * n + 3):
                ext = [word[(start + j) % n] for j in range(length)]
                got, _ = mo.bit_summary_periodic(s, pre_b, start, length)
                checks += 1
                if got != mo.bit_summary_of_word(ext):
                    failures += 1
                got_a, _ = mo.periodic_summary(
                    s, pre_a, start, length,
                    mo.combine_anchor_summary, mo.EMPTY_ANCHOR_SUMMARY,
                )
                checks += 1
                if got_a != mo.anchor_summary_of_word(ext):
                    failures += 1
        # chain matrix vs direct recurrence for selected 0/1
        for selected in (0, 1):
            pre_c = mo.chain_summary_precomputed(s, selected)
            for left in range(n):
                for right in range(left + 1, n + 1):
                    sub = word[left:right]
                    mat, _ = mo.finite_range_summary(
                        s, pre_c, left, right,
                        mo.combine_chain_summary, mo.IDENTITY_MAXPLUS,
                    )
                    dp_direct = None
                    prev2 = None
                    prev1 = None
                    for bit in sub:
                        if bit == selected:
                            base = 0
                            if prev2 is not None and prev2 > base:
                                base = prev2
                            if prev1 is not None and prev1 > base:
                                base = prev1
                            cur = base + 1
                        else:
                            cur = None
                        prev2, prev1 = prev1, cur
                    dp_direct = prev1
                    checks += 1
                    if mo.chain_dp_end(mat) != dp_direct:
                        failures += 1
        # program bits sanity
        pb = s.program_bits()
        checks += 1
        if pb["expanded_length"] != n or pb["program_bits"] <= 0:
            failures += 1

    return {
        "words_checked": len(words),
        "checks": checks,
        "failures": failures,
    }


# ---------------------------------------------------------------------------
# 2. Rule classification and identity certificates
# ---------------------------------------------------------------------------


def _center_output_window(
    rule: int, time: int, radius: int, state: int
) -> int:
    n = 2 * radius + 1
    row = [(state >> j) & 1 for j in range(n)]
    for _ in range(time):
        new = [0] * n
        for i in range(1, n - 1):
            new[i] = rl.rule_bit(rule, row[i - 1], row[i], row[i + 1])
        row = new
    return row[radius]


def check_classification_and_properties() -> Dict[str, object]:
    checks = 0
    failures = 0
    self_dual_monotone = tuple(r for r in rl.MONOTONE_RULES if rl.is_self_dual(r))
    antitone_input_complement_monotone = all(
        rl.is_monotone(rl.input_complement_rule(r)) for r in rl.ANTITONE_RULES
    )
    antitone_output_complement_monotone = all(
        rl.is_monotone(rl.output_complement_rule(r)) for r in rl.ANTITONE_RULES
    )
    checks += 2
    if not antitone_input_complement_monotone:
        failures += 1
    if not antitone_output_complement_monotone:
        failures += 1
    # reflection / complement duality exact involutions on all 256 rules
    for r in rl.RULES:
        if rl.reflect_rule(rl.reflect_rule(r)) != r:
            failures += 1
        if rl.complement_dual_rule(rl.complement_dual_rule(r)) != r:
            failures += 1
        if rl.input_complement_rule(rl.input_complement_rule(r)) != r:
            failures += 1
        checks += 3
    # nilpotence order bounded search <= 4 over all 256 rules
    nil_orders = {}
    for r in rl.RULES:
        order = rl.nilpotence_order(r, 4)
        if order is not None:
            nil_orders[r] = order
    checks += 256
    # expected exactly the three rules found in the bounded window search
    if nil_orders != {0: 1, 8: 2, 64: 2}:
        failures += 1
    coverage = rl.coverage_summary()
    return {
        "checks": checks,
        "failures": failures,
        "counts": {
            "affine": len(rl.AFFINE_RULES),
            "monotone": len(rl.MONOTONE_RULES),
            "antitone": len(rl.ANTITONE_RULES),
            "one_sided_left": len(rl.ONE_SIDED_LEFT_RULES),
            "one_sided_right": len(rl.ONE_SIDED_RIGHT_RULES),
            "one_sided_union": len(rl.ONE_SIDED_RULES),
            "left_permutive": len(rl.LEFT_PERMUTIVE_RULES),
            "right_permutive": len(rl.RIGHT_PERMUTIVE_RULES),
            "middle_permutive": len(rl.MIDDLE_PERMUTIVE_RULES),
            "number_conserving": len(rl.NUMBER_CONSERVING_RULES),
            "nilpotent_order_le_4": len(nil_orders),
        },
        "lists": {
            "affine_rules": rl.AFFINE_RULES,
            "monotone_rules": rl.MONOTONE_RULES,
            "antitone_rules": rl.ANTITONE_RULES,
            "one_sided_rules": rl.ONE_SIDED_RULES,
            "number_conserving_rules": rl.NUMBER_CONSERVING_RULES,
            "left_permutive_rules": rl.LEFT_PERMUTIVE_RULES,
            "right_permutive_rules": rl.RIGHT_PERMUTIVE_RULES,
            "middle_permutive_rules": rl.MIDDLE_PERMUTIVE_RULES,
            "self_dual_monotone": self_dual_monotone,
        },
        "nilpotence_order_le_4": nil_orders,
        "antitone_input_complement_is_monotone": antitone_input_complement_monotone,
        "antitone_output_complement_is_monotone": antitone_output_complement_monotone,
        "coverage": coverage,
    }


def check_eventual_period_and_nilpotence_witnesses() -> Dict[str, object]:
    checks = 0
    failures = 0
    window_rows = []
    for rule, (qtrans, period) in sorted(rl.ANTITONE_PERIODIC_LOCAL.items()):
        max_t = qtrans + period + 1
        radius = max_t
        nstates = 1 << (2 * radius + 1)
        ok = True
        for state in range(nstates):
            a = _center_output_window(rule, qtrans, radius, state)
            b = _center_output_window(rule, qtrans + period, radius, state)
            c = _center_output_window(rule, qtrans + 1, radius, state)
            d = _center_output_window(rule, qtrans + period + 1, radius, state)
            checks += 1
            if a != b or c != d:
                ok = False
                failures += 1
                break
        window_rows.append(
            {
                "rule": rule,
                "transient_q": qtrans,
                "period_p": period,
                "radius_checked": radius,
                "window_assignments_checked": nstates,
                "identity_Fq_eq_Fqp_and_Fq1_eq_Fqp1": ok,
            }
        )
    # Rule 23 = complement of self-dual majority reduction on small rings
    rule23_checks = 0
    rule23_ok = True
    for width in (1, 2, 3, 4, 5):
        for state in range(1 << width):
            row = mask_to_row(state, width)
            for time in range(0, 6):
                truth23 = ring_state_at_time(23, row, time)
                truth232 = ring_state_at_time(232, row, time)
                if time & 1:
                    comp = tuple(1 - b for b in row)
                    ref = ring_state_at_time(232, comp, time)
                else:
                    ref = truth232
                rule23_checks += 1
                if truth23 != ref:
                    rule23_ok = False
                    failures += 1
    checks += rule23_checks
    return {
        "checks": checks,
        "failures": failures,
        "eventual_period_rows": window_rows,
        "rule23_reduction_checks": rule23_checks,
        "rule23_reduction_ok": rule23_ok,
        "self_dual_majority_232": rl.is_self_dual(232),
    }


# ---------------------------------------------------------------------------
# 3. Exhaustive small-ring formula battery over families
# ---------------------------------------------------------------------------


def covered_family_rules() -> Tuple[int, ...]:
    return tuple(
        sorted(
            set(rl.MONOTONE_RULES)
            | set(rl.ANTITONE_RULES)
            | set(rl.ONE_SIDED_RULES)
            | set(rl.TRAFFIC_RULES)
            | set(rl.NILPOTENT_RULES)
            | set(rl.AFFINE_RULES)
        )
    )


def check_family_battery(
    widths: Sequence[int] = (1, 2, 3, 4, 5),
    time_max: int = 5,
    rules_subset: Sequence[int] | None = None,
) -> Dict[str, object]:
    rules = tuple(rules_subset) if rules_subset is not None else covered_family_rules()
    checks = 0
    failures = 0
    instance_count = 0
    for rule in rules:
        for width in widths:
            for state in range(1 << width):
                word = mask_to_row(state, width)
                slp = SLP.from_word(word)
                engine = q.RulePredictionEngine(slp)
                row = list(word)
                instance_count += 1
                for time in range(0, time_max + 1):
                    for i in range(width):
                        pred = engine.predict(rule, i, time)
                        checks += 1
                        if pred != row[i]:
                            failures += 1
                    row = list(ring_step(rule, row))
    return {
        "rules_count": len(rules),
        "widths": tuple(widths),
        "time_max": time_max,
        "instances": instance_count,
        "checks": checks,
        "failures": failures,
    }


def check_larger_width_selected() -> Dict[str, object]:
    # N=6 all configurations for one representative per algorithm category.
    selected = (
        (0, 8, 17, 119, 63, 3, 187, 221, 1, 5, 19, 23, 55, 95, 127,
         60, 90, 102, 150, 153, 105, 128, 136, 160, 168, 184, 200, 224,
         226, 232, 234, 236, 238, 248, 250, 252, 254, 170, 204, 240, 255,
         7, 21, 31, 87, 30)
    )
    small = check_family_battery(
        widths=(6,), time_max=5, rules_subset=selected
    )
    return {"selected_rules": selected, "result": small}


# ---------------------------------------------------------------------------
# 4. Large/binary time and large compressed periodic rows
# ---------------------------------------------------------------------------


def _brute_map_for_period(rule: int, period_word: Sequence[int]):
    width = len(period_word)
    mapping = ring_transition_map(rule, width)
    return mapping, row_to_mask(period_word), width


def check_large_time_small_rings() -> Dict[str, object]:
    rules = (
        0, 8, 64, 17, 63, 119, 187, 3, 1, 5, 19, 23, 55, 95, 127,
        60, 90, 102, 150, 153, 105, 15, 51, 85, 128, 136, 160, 168,
        170, 184, 200, 204, 224, 226, 232, 234, 236, 238, 240, 248,
        250, 252, 254, 255,
    )
    times = (10**18 + 12345, 2**40 - 1, 2**61 + 7)
    checks = 0
    failures = 0
    capped_skips = 0
    rows = []
    for rule in rules:
        for width, word in (
            (3, (1, 0, 1)),
            (4, (1, 0, 0, 1)),
            (5, (0, 1, 0, 0, 1)),
            (6, (1, 1, 0, 1, 0, 0)),
        ):
            mapping = ring_transition_map(rule, width)
            slp = SLP.from_word(word)
            engine = q.RulePredictionEngine(slp)
            start = row_to_mask(word)
            for time in times:
                mask_t = ring_state_at_time_with_map(mapping, start, time)
                truth = mask_to_row(mask_t, width)
                for i in range(width):
                    try:
                        pred = engine.predict(rule, i, time)
                    except q.AffineEnumerationCapExceeded:
                        capped_skips += 1
                        continue
                    checks += 1
                    if pred != truth[i]:
                        failures += 1
                        rows.append(
                            {
                                "rule": rule,
                                "width": width,
                                "time": time,
                                "i": i,
                                "pred": pred,
                                "truth": truth[i],
                            }
                        )
    return {
        "rules_count": len(rules),
        "times": times,
        "checks": checks,
        "capped_skips": capped_skips,
        "failures": failures,
        "failure_rows": rows,
    }


def check_large_compressed_periodic_rows() -> Dict[str, object]:
    patterns = (
        (1, 0, 1),
        (1, 1, 0, 1, 0),
        (1, 0, 1, 0, 0, 1, 1),
    )
    repeats = 1 << 30
    times = (2**40 + 12345, 2**60 - 1, 2**80 + 9)
    rules = (
        0, 8, 64, 17, 63, 119, 187, 3, 1, 5, 19, 23, 55, 95, 127,
        60, 90, 102, 150, 153, 105, 15, 51, 85, 128, 136, 160, 168,
        170, 184, 200, 204, 224, 226, 232, 234, 236, 238, 240, 248,
        250, 252, 254, 255,
    )
    checks = 0
    failures = 0
    capped_skips = 0
    pattern_rows = []
    for pattern in patterns:
        slp = periodic_slp(pattern, repeats)
        n = slp.length
        engine = q.RulePredictionEngine(slp)
        p = len(pattern)
        targets = tuple(sorted({0, 1, 2, n // 2, n - 1, 1234567 % n}))
        pattern_rows.append(
            {
                "pattern": pattern,
                "repeats": repeats,
                "N": n,
                "g_nodes": slp.node_count,
                "depth": slp.depth(),
                "targets": targets,
            }
        )
        for rule in rules:
            mapping, start, width = _brute_map_for_period(rule, pattern)
            for time in times:
                mask_t = ring_state_at_time_with_map(mapping, start, time)
                row_t = mask_to_row(mask_t, width)
                for target in targets:
                    try:
                        pred = engine.predict(rule, target, time)
                    except q.AffineEnumerationCapExceeded:
                        capped_skips += 1
                        continue
                    checks += 1
                    if pred != row_t[target % p]:
                        failures += 1
    return {
        "patterns": pattern_rows,
        "times": times,
        "rules_count": len(rules),
        "checks": checks,
        "capped_skips": capped_skips,
        "failures": failures,
    }


# ---------------------------------------------------------------------------
# 5. Affine support and cap analysis
# ---------------------------------------------------------------------------


def check_affine_support_and_shortcuts() -> Dict[str, object]:
    checks = 0
    failures = 0
    support_table: Dict[int, List[Dict[str, object]]] = {}
    for rule in (60, 90, 102, 150):
        rows = []
        for time in range(0, 16):
            offsets, raw, capped = q.affine_linear_offsets(
                rule, time, max_terms=100000
            )
            assert offsets is not None and not capped
            rows.append(
                {
                    "T": time,
                    "popcount": time.bit_count(),
                    "support_size": len(offsets),
                    "raw_terms": raw,
                    "capped": capped,
                }
            )
            checks += 1
            if rule in (60, 90, 102):
                expected = 1 if time == 0 else 1 << time.bit_count()
                if len(offsets) != expected:
                    failures += 1
        support_table[rule] = rows

    # Cap enforcement: no unbounded enumeration; cap returns capped=True.
    capped_result = q.affine_linear_offsets(150, (1 << 14) - 1, max_terms=1000)
    checks += 1
    if not capped_result[2]:
        failures += 1

    # Shortcut exactness on rings for T = 2^k - 1 and T = 2^k.
    shortcut_checks = 0
    shortcut_failures = 0
    for rule in (60, 90, 102, 150, 153, 105, 195, 165):
        for width in (3, 4, 5):
            for state in range(1 << width):
                word = mask_to_row(state, width)
                slp = SLP.from_word(word)
                engine = q.RulePredictionEngine(slp)
                for k in (1, 2, 3, 4):
                    for time in ((1 << k) - 1, 1 << k):
                        row_t = ring_state_at_time(rule, word, time)
                        for i in range(width):
                            try:
                                pred = engine.predict(rule, i, time)
                            except q.AffineEnumerationCapExceeded:
                                continue
                            shortcut_checks += 1
                            if pred != row_t[i]:
                                shortcut_failures += 1
    checks += shortcut_checks
    failures += shortcut_failures
    return {
        "checks": checks,
        "failures": failures,
        "support_table": support_table,
        "rule150_T15_support": support_table[150][15]["support_size"],
        "rule150_T15_raw_terms": support_table[150][15]["raw_terms"],
        "cap_enforced_T16383_max1000": cached_dict(capped_result),
        "shortcut_checks": shortcut_checks,
        "shortcut_failures": shortcut_failures,
    }


def cached_dict(capped_result) -> Dict[str, object]:
    offsets, raw, capped = capped_result
    return {
        "offsets_is_none": offsets is None,
        "raw_terms": raw,
        "capped": capped,
    }


# ---------------------------------------------------------------------------
# 6. Block CA and Margolus finite checks
# ---------------------------------------------------------------------------


def check_block_ca_battery() -> Dict[str, object]:
    checks = 0
    failures = 0
    b = 3
    phi = (0, 1, 2, 4, 3, 5, 6, 7)  # nonlinear permutation on 3-bit blocks
    phi_inv = bc.perm_inverse(phi)
    phi_affine = bc.perm_affine_status(phi, b)["affine"]
    if phi_affine:
        failures += 1
    checks += 1

    pair_affine = bc.all_pair_bijections_affine_check()
    if not pair_affine["all_affine"]:
        failures += 1
    checks += 1

    margolus = bc.margolus_pair_search(8)

    def center_rule(L: int, C: int, R: int) -> int:
        return phi[C]

    def add_rule(L: int, C: int, R: int) -> int:
        return phi_inv[phi[L] ^ phi[R]]

    anf_center = bc.block_rule_anf_summary(b, center_rule)
    anf_add = bc.block_rule_anf_summary(b, add_rule)
    if not anf_center["nonlinear"] or not anf_add["nonlinear"]:
        failures += 1
    checks += 2

    block_rows = []
    for width, time_max in ((6, 6), (9, 3)):
        m = width // b
        center_ca = bc.BlockCA(b, m, center_rule)
        add_ca = bc.BlockCA(b, m, add_rule)
        sub_checks = 0
        sub_failures = 0
        for state in range(1 << width):
            word = mask_to_row(state, width)
            slp = SLP.from_word(word)
            blocks = bc.row_to_blocks(word, b)
            for time in range(0, time_max + 1):
                row_center = bc.blocks_to_row(
                    center_ca.evolve_blocks(blocks, time), b
                )
                row_add = bc.blocks_to_row(
                    add_ca.evolve_blocks(blocks, time), b
                )
                for i in range(width):
                    qc = bc.center_bijection_block_query(
                        slp, b, phi, i, time
                    )
                    qa = bc.additive_equiv_block_query(
                        slp, b, phi, phi_inv, i, time, max_submasks=4096
                    )
                    sub_checks += 2
                    if qc["bit"] != row_center[i]:
                        sub_failures += 1
                    if qa["bit"] != row_add[i]:
                        sub_failures += 1
        checks += sub_checks
        failures += sub_failures
        block_rows.append(
            {
                "bit_width": width,
                "blocks": m,
                "time_max": time_max,
                "checks": sub_checks,
                "failures": sub_failures,
            }
        )

    # Large compressed periodic block row, huge T (centre bijection) and
    # small-popcount binary T (additive-equivalent).
    pat_blocks = (2, 5, 7)
    pat_row = bc.blocks_to_row(pat_blocks, b)
    repeats = 1 << 18
    slp = periodic_slp(pat_row, repeats)
    n = slp.length
    m = 3
    center_ca = bc.BlockCA(b, m, center_rule)
    add_ca = bc.BlockCA(b, m, add_rule)
    huge_checks = 0
    huge_failures = 0
    huge_times_center = (0, 1, 2, 3, 2**40 + 7, 2**60 - 1)
    huge_times_add = (0, 1, 2, 2**20, 2**20 + 1, 2**40)
    targets = tuple(sorted({0, 1, 2, 5, 7, 8, n // 2, n - 1}))

    def period_cycle_state(ca: bc.BlockCA, start_blocks, time):
        mapping = {}
        for state in range(1 << (b * m)):
            row = bc.blocks_to_row(
                [(state >> (b * k)) & ((1 << b) - 1) for k in range(m)], b
            )
            blocks = bc.row_to_blocks(row, b)
            nxt = ca.step_blocks(blocks)
            code = 0
            for k, val in enumerate(nxt):
                code |= val << (b * k)
            mapping[state] = code
        start_code = 0
        for k, val in enumerate(start_blocks):
            start_code |= val << (b * k)
        out_code = ring_state_at_time_with_map(mapping, start_code, time)
        return tuple((out_code >> (b * k)) & ((1 << b) - 1) for k in range(m))

    for time in huge_times_center:
        truth_blocks = period_cycle_state(center_ca, pat_blocks, time)
        for target in targets:
            qc = bc.center_bijection_block_query(slp, b, phi, target, time)
            huge_checks += 1
            if qc["bit"] != ((truth_blocks[(target // b) % m] >> (target % b)) & 1):
                huge_failures += 1
    for time in huge_times_add:
        truth_blocks = period_cycle_state(add_ca, pat_blocks, time)
        for target in targets:
            qa = bc.additive_equiv_block_query(
                slp, b, phi, phi_inv, target, time, max_submasks=4096
            )
            huge_checks += 1
            if qa["bit"] != ((truth_blocks[(target // b) % m] >> (target % b)) & 1):
                huge_failures += 1
    checks += huge_checks
    failures += huge_failures

    return {
        "checks": checks,
        "failures": failures,
        "block_bits": b,
        "phi": phi,
        "phi_affine": phi_affine,
        "pair_bijections_affine": pair_affine,
        "margolus_pair_check": margolus,
        "center_bijection_anf": anf_center,
        "additive_equiv_anf": anf_add,
        "small_block_rows": block_rows,
        "huge_periodic": {
            "bit_width": n,
            "blocks_per_period": m,
            "repeats": repeats,
            "targets": targets,
            "checks": huge_checks,
            "failures": huge_failures,
        },
    }


# ---------------------------------------------------------------------------
# 7. Uncovered / permutive baseline and generic cone
# ---------------------------------------------------------------------------


def check_uncovered_and_permutivity() -> Dict[str, object]:
    checks = 0
    failures = 0
    rule30_left_perm = rl.is_left_permutive(30)
    rule30_affine = rl.is_affine(30)
    rule30_method = rl.method_for_rule(30)
    if not rule30_left_perm or rule30_affine or rule30_method != "uncovered_generic_cone":
        failures += 1
    checks += 1

    # Exact dependency widths on infinite-line windows for Rule 30 (bounded T).
    dep_rows = []
    for time in range(1, 5):
        radius = time
        n = 2 * radius + 1
        outs = [
            _center_output_window(30, time, radius, state)
            for state in range(1 << n)
        ]
        deps = [
            j - radius
            for j in range(n)
            if any(
                outs[s] != outs[s ^ (1 << j)] for s in range(1 << n)
            )
        ]
        dep_rows.append(
            {
                "T": time,
                "dependency_offsets": deps,
                "full_window": len(deps) == 2 * time + 1,
            }
        )

    # Generic cone baseline check on selected uncovered and chaotic rules.
    generic_rules = (7, 21, 31, 87, 30, 110, 54)
    generic_checks = 0
    generic_failures = 0
    sample_stats = {}
    for rule in generic_rules:
        for width in (2, 3, 4):
            for state in range(1 << width):
                word = mask_to_row(state, width)
                slp = SLP.from_word(word)
                row = list(word)
                for time in range(0, 5):
                    for i in range(width):
                        pred, stats = q.generic_cone_query(
                            rule, i, time, slp, max_time=8
                        )
                        generic_checks += 1
                        if pred != row[i]:
                            generic_failures += 1
                        if rule == 30 and width == 4 and time == 3 and i == 0:
                            sample_stats = stats
                    row = list(ring_step(rule, row))
    checks += generic_checks
    failures += generic_failures
    return {
        "checks": checks,
        "failures": failures,
        "rule30_left_permutive": rule30_left_perm,
        "rule30_affine": rule30_affine,
        "rule30_method": rule30_method,
        "rule30_dependency_rows_T_le_4": dep_rows,
        "generic_cone_checks": generic_checks,
        "generic_cone_failures": generic_failures,
        "generic_cone_rule30_w4_T3_i0_stats": sample_stats,
        "uncovered_rules": rl.coverage_summary()["methods"][
            "uncovered_generic_cone"
        ],
    }
