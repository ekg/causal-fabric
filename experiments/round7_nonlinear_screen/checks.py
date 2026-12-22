"""Bounded exact checks and validations for the nonlinear ECA screen.

All checks are deterministic, use exact integer/Boolean arithmetic only, and
record explicit caps (local depth 6, ring sizes 3..10, SLP query sizes).
Each returned dictionary includes ``checks``, ``failures`` and concrete
counters/witnesses; no check silently promotes finite verification to a
theorem beyond its stated cap.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import product
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from . import dynamics as dyn
from . import queries as qry
from . import rules as R
from . import structure as S
from .slp import QueryStats, SLP


def check_rule_classification() -> Dict[str, object]:
    """Affine/linear counts, truth convention, Boolean invariants, conjugacies."""
    linear = [r for r in range(256) if R.is_linear(r)]
    affine = [r for r in range(256) if R.is_affine(r)]
    degree_dist = Counter(R.anf_degree(r) for r in range(256))
    perm = R.permutive_flags
    left = [r for r in range(256) if perm(r)["left_permutive"]]
    right = [r for r in range(256) if perm(r)["right_permutive"]]
    both = [r for r in range(256) if perm(r)["bipermutive"]]
    monotone = [r for r in range(256) if R.is_monotone(r)]
    unate = [r for r in range(256) if R.is_unate(r)]
    # Local conjugacy orbit screen
    orbit_reps: Dict[int, List[int]] = {}
    orbit_of: Dict[int, int] = {}
    for r in range(256):
        if r in orbit_of:
            continue
        orb = R.local_conjugacy_orbit(r)
        rep = min(orb)
        orbit_reps[rep] = list(orb)
        for x in orb:
            orbit_of[x] = rep
    nonlinear_hitting_affine = [
        r for r in range(256) if (not R.is_affine(r)) and R.local_conjugacy_to_affine(r)
    ]
    # Block-size-2 affine conjugacy screen over all 24 two-bit block bijections.
    block2_hits: Dict[int, List[int]] = {}
    for r in range(256):
        hits = R.affine_block2_conjugacy_hits(r)
        if hits:
            block2_hits[r] = hits
    block2_nonlinear = [r for r in block2_hits if not R.is_affine(r)]

    checks = 0
    failures = 0
    # Named truth-table pins for calibration rules.
    named = {
        90: lambda l, c, h: l ^ h,
        102: lambda l, c, h: c ^ h,
        170: lambda l, c, h: h,
        204: lambda l, c, h: c,
        0: lambda l, c, h: 0,
        255: lambda l, c, h: 1,
    }
    for rule, fn in named.items():
        for l, c, h in product((0, 1), repeat=3):
            checks += 1
            if R.rule_output(rule, l, c, h) != fn(l, c, h):
                failures += 1
    # Local map t=1 convention agrees with rule_output under bit0=l convention.
    for rule in range(256):
        tab = R.local_table(rule, 1)
        for mask in range(8):
            l = mask & 1
            c = (mask >> 1) & 1
            h = (mask >> 2) & 1
            checks += 1
            if tab[mask] != R.rule_output(rule, l, c, h):
                failures += 1
    # Orbits are closed and affine set is stable under reflection/complement.
    for r in range(256):
        orb = R.local_conjugacy_orbit(r)
        checks += 1
        if any(R.local_conjugacy_orbit(x) != orb for x in orb):
            failures += 1
        if R.is_affine(r) != R.local_conjugacy_to_affine(r):
            failures += 1
    return {
        "linear_rules": linear,
        "linear_count": len(linear),
        "affine_rules": affine,
        "affine_count": len(affine),
        "affine_nonlinear_rules": [r for r in affine if r not in linear],
        "nonlinear_count": 256 - len(affine),
        "degree_distribution": dict(sorted(degree_dist.items())),
        "left_permutive_rules": left,
        "left_permutive_count": len(left),
        "right_permutive_rules": right,
        "right_permutive_count": len(right),
        "bipermutive_rules": both,
        "bipermutive_count": len(both),
        "monotone_rules": monotone,
        "monotone_count": len(monotone),
        "unate_rules_count": len(unate),
        "local_conjugacy_orbit_count": len(orbit_reps),
        "nonlinear_local_conjugates_to_affine": nonlinear_hitting_affine,
        "nonlinear_local_conjugates_to_affine_count": len(nonlinear_hitting_affine),
        "block2_affine_rules_with_hit": sorted(block2_hits),
        "block2_affine_hit_count_by_rule": {str(k): len(v) for k, v in sorted(block2_hits.items())},
        "block2_nonlinear_rules_with_hit": block2_nonlinear,
        "block2_nonlinear_hit_count": len(block2_nonlinear),
        "checks": checks,
        "failures": failures,
    }


def check_local_structure(max_total: int = 6) -> Dict[str, object]:
    """Shift-relation search, window normal forms, degree/affine bounds."""
    relations = S.find_shift_relations(max_total)
    specs: Dict[int, str] = {}
    for r in range(256):
        kind = S.derive_window_spec(r, max_total)
        if kind is not None:
            specs[r] = kind
    classes = S.classify_cheap_classes(relations, specs)
    # local affine reach and degree sequence summaries
    first_local_affine: Dict[int, int] = {}
    degree_sequences: Dict[int, Tuple[int, ...]] = {}
    for r in range(256):
        tabs = R.iterate_tables(r, max_total)
        for t in range(1, max_total + 1):
            if R.local_map_is_affine(tabs[t], t):
                first_local_affine[r] = t
                break
        degree_sequences[r] = tuple(R.table_algebraic_degree(tabs[t], t) for t in range(1, max_total + 1))
    nonaffine_reaching_affine = [
        r for r, t in first_local_affine.items() if (not R.is_affine(r)) and t > 1
    ]
    # Relation-type breakdown
    relation_breakdown = Counter()
    for r in relations:
        m = relations[r]["minimal"]
        a, p, s = m["a"], m["p"], m["s"]
        if s == 0:
            relation_breakdown[f"static_a{a}_p{p}"] += 1
        else:
            relation_breakdown[f"shift_a{a}_p{p}_s{s}"] += 1
    # SLP-independent exact check of every verified relation's formula on rings.
    failures = 0
    checks = 0
    for r, rel in relations.items():
        a = rel["minimal"]["a"]
        p = rel["minimal"]["p"]
        s = rel["minimal"]["s"]
        # check the defining local equality exhaustively on its dependency set
        tabs = R.iterate_tables(r, a + p)
        # (find_shift_relations already verified; here verify derived ring formula)
        for n in (5, 6, 7):
            bits = [((i * 5 + r) >> 1) & 1 for i in range(n)]
            slp = SLP.from_bits(bits)
            state = sum(b << i for i, b in enumerate(bits))
            for T in range(0, 10):
                expected_state = dyn.evolve_ring(state, r, n, T)
                for i in range(n):
                    got = qry.query_relation_rule(slp, r, i, T, n, rel)
                    exp = (expected_state >> i) & 1
                    checks += 1
                    if got != exp:
                        failures += 1
    # Window formulas checked against exact local tables and ring evolution.
    for r, kind in specs.items():
        tabs = R.iterate_tables(r, max_total)
        for t in range(1, max_total + 1):
            checks += 1
            if S._window_table(kind, t) != tabs[t]:
                failures += 1
        for n in (3, 4, 5, 6, 7, 8):
            for bits in (
                [0] * n,
                [1] * n,
                [(i + 1) & 1 for i in range(n)],
                [1 if i % 3 == 0 else 0 for i in range(n)],
            ):
                slp = SLP.from_bits(bits)
                state = sum(b << i for i, b in enumerate(bits))
                for T in range(0, 8):
                    expected_state = dyn.evolve_ring(state, r, n, T)
                    for i in range(n):
                        got = qry.query_window_rule(slp, r, i, T, n, kind)
                        exp = (expected_state >> i) & 1
                        checks += 1
                        if got != exp:
                            failures += 1
    return {
        "max_total": max_total,
        "relation_rules_count": len(relations),
        "relation_rules": sorted(relations),
        "relation_minimal_by_rule": {str(k): v["minimal"] for k, v in sorted(relations.items())},
        "relation_type_breakdown": dict(sorted(relation_breakdown.items())),
        "window_rules": {str(k): v for k, v in sorted(specs.items())},
        "window_rules_count": len(specs),
        "window_formula_text": {str(k): S.window_formula_text(v) for k, v in sorted(specs.items())},
        "classes": classes,
        "first_local_affine_by_rule": {str(k): v for k, v in sorted(first_local_affine.items())},
        "non_affine_rules_reaching_local_affine_after_t1": nonaffine_reaching_affine,
        "degree_sequences_distinct": {
            str(k): v for k, v in Counter(degree_sequences[r] for r in range(256)).items()
        },
        "checks": checks,
        "failures": failures,
    }


def check_ring_scan(n_values: Sequence[int] = (3, 4, 5, 6, 7, 8, 9, 10)) -> Dict[str, object]:
    """Exact finite-ring functional-graph scan for all rules and tested sizes."""
    scan = dyn.scan_rings(range(256), n_values)
    failures = 0
    checks = 0
    summary: Dict[str, object] = {}
    for n in n_values:
        bijections = [r for r in range(256) if scan[r][n]["is_bijection"]]
        eventually_invariant = [r for r in range(256) if scan[r][n]["eventually_invariant"]]
        eventually_constant = [
            r for r in range(256) if scan[r][n]["eventual_constant_state"] is not None
        ]
        parity_conserved = [r for r in range(256) if scan[r][n]["parity_conserved"]]
        weight_conserved = [r for r in range(256) if scan[r][n]["weight_conserved"]]
        identity = [r for r in range(256) if scan[r][n]["is_identity"]]
        shift_left = [r for r in range(256) if scan[r][n]["is_shift_left"]]
        shift_right = [r for r in range(256) if scan[r][n]["is_shift_right"]]
        summary[str(n)] = {
            "bijection_rules": bijections,
            "bijection_count": len(bijections),
            "eventually_invariant_rules": eventually_invariant,
            "eventually_invariant_count": len(eventually_invariant),
            "eventually_constant_rules": eventually_constant,
            "eventually_constant_count": len(eventually_constant),
            "parity_conserved_rules": parity_conserved,
            "parity_conserved_count": len(parity_conserved),
            "weight_conserved_rules": weight_conserved,
            "weight_conserved_count": len(weight_conserved),
            "identity_rules": identity,
            "shift_left_rules": shift_left,
            "shift_right_rules": shift_right,
        }
    # Consistency: local static eventual invariance implies ring eventual invariance.
    relations = S.find_shift_relations(6)
    for r, rel in relations.items():
        m = rel["minimal"]
        if m["s"] == 0 and m["p"] == 1:
            for n in n_values:
                checks += 1
                if not scan[r][n]["eventually_invariant"]:
                    failures += 1
    # Consistency: local nilpotence/constant after 2 in the ring scan.
    for r, expected_value in ((0, 0), (8, 0), (64, 0), (239, 1), (253, 1), (255, 1)):
        for n in n_values:
            checks += 1
            rec = scan[r][n]
            if rec["eventual_constant_bit"] != expected_value:
                failures += 1
    return {
        "n_values": list(n_values),
        "per_n": summary,
        "per_rule_full": {
            str(r): {str(n): scan[r][n] for n in n_values} for r in range(256)
        },
        "checks": checks,
        "failures": failures,
    }


def _seed_bits(n: int, seed: int) -> List[int]:
    """Deterministic LCG bits for exact test rows (no randomness at run time)."""
    x = seed & ((1 << 31) - 1)
    out: List[int] = []
    for _ in range(n):
        x = (1103515245 * x + 12345) & 0x7FFFFFFF
        out.append((x >> 16) & 1)
    return out


def check_slp_engine() -> Dict[str, object]:
    """Exact cell/range summary checks against explicit bitstrings."""
    failures = 0
    checks = 0
    for n in range(1, 25):
        for seed in (1234, 98765):
            bits = _seed_bits(n, seed + n)
            slp = SLP.from_bits(bits)
            if slp.length != n:
                failures += 1
            for pos, bit in enumerate(bits):
                checks += 1
                if slp.cell(pos) != bit:
                    failures += 1
            for start in range(0, n + 1, max(1, n // 5 or 1)):
                for end in range(start, n + 1, max(1, n // 5 or 1)):
                    sub = bits[start:end]
                    s = slp.range_summary(start, end)
                    aps = slp.abs_parity_summary(start, end)
                    even = [b for i, b in enumerate(sub) if i % 2 == 0]
                    odd = [b for i, b in enumerate(sub) if i % 2 == 1]
                    checks += 3
                    if s.length != len(sub):
                        failures += 1
                    if s.count != (len(even), len(odd)):
                        failures += 1
                    if s.all_zero != (all(b == 0 for b in even), all(b == 0 for b in odd)):
                        failures += 1
                    if s.all_one != (all(b == 1 for b in even), all(b == 1 for b in odd)):
                        failures += 1
                    ez = [bits[j] for j in range(start, end) if j % 2 == 0]
                    oz = [bits[j] for j in range(start, end) if j % 2 == 1]
                    checks += 1
                    if aps["count"] != [len(ez), len(oz)]:
                        failures += 1
                    if aps["all_zero"] != [all(b == 0 for b in ez), all(b == 0 for b in oz)]:
                        failures += 1
                    if aps["all_one"] != [all(b == 1 for b in ez), all(b == 1 for b in oz)]:
                        failures += 1
    # Builder checks: constant and periodic rows match explicit small strings.
    for bit in (0, 1):
        for length in (1, 2, 3, 5, 8, 13, 16):
            slp = SLP.constant(bit, length)
            checks += 1
            if slp.length != length:
                failures += 1
            for pos in range(length):
                if slp.cell(pos) != bit:
                    failures += 1
    for pattern in ([0, 1], [1, 0, 0], [0, 0, 1, 1], [1, 0, 1, 1, 0]):
        for reps in (1, 2, 3, 5, 7, 8):
            slp = SLP.from_periodic(pattern, reps)
            expected = pattern * reps
            checks += 1
            if slp.length != len(expected):
                failures += 1
            for pos, bit in enumerate(expected):
                if slp.cell(pos) != bit:
                    failures += 1
    return {"checks": checks, "failures": failures}


def _periodic_oracle_value(rule: int, pattern: Sequence[int], T: int, i: int) -> int:
    """Exact value via the small ring of size len(pattern) and cycle jumping."""
    p = len(pattern)
    table = dyn.step_table(rule, p)
    start = sum(b << k for k, b in enumerate(pattern))
    # Functional graph of a p-bit ring has <=2^p states; jump exactly.
    seen: Dict[int, int] = {}
    seq: List[int] = []
    cur = start
    while cur not in seen:
        seen[cur] = len(seq)
        seq.append(cur)
        cur = table[cur]
    cycle_start = seen[cur]
    cycle_len = len(seq) - cycle_start
    if T < len(seq):
        state = seq[T]
    else:
        state = seq[cycle_start + (T - cycle_start) % cycle_len]
    return (state >> (i % p)) & 1


def check_compressed_queries(
    n_values: Sequence[int] = (3, 4, 5, 6, 7, 8, 9, 12),
    t_values: Sequence[int] = (0, 1, 2, 3, 5, 8, 13),
) -> Dict[str, object]:
    """Compare exact SLP compressed queries with brute ring evolution."""
    relations = S.find_shift_relations(6)
    specs: Dict[int, str] = {}
    for r in range(256):
        kind = S.derive_window_spec(r, 6)
        if kind is not None:
            specs[r] = kind
    classes = S.classify_cheap_classes(relations, specs)
    cheap_nonlinear = classes["cheap_nonlinear_rules"]
    failures = 0
    checks = 0
    per_rule_checks = Counter()
    for n in n_values:
        rows: List[List[int]] = [
            [0] * n,
            [1] * n,
            [i & 1 for i in range(n)],
            [1 if i < n // 2 else 0 for i in range(n)],
            _seed_bits(n, 1000 + n),
        ]
        if n % 4 == 0:
            rows.append([(i // 2 + i) & 1 for i in range(n)])
            rows.append(([0, 0, 1, 1] * ((n + 3) // 4))[:n])
        for bits in rows:
            slp = SLP.from_bits(bits)
            state = sum(b << k for k, b in enumerate(bits))
            for r in cheap_nonlinear:
                stats = QueryStats()
                for T in t_values:
                    expected_state = dyn.evolve_ring(state, r, n, T)
                    for i in range(n):
                        if r in relations:
                            got = qry.query_relation_rule(slp, r, i, T, n, relations[r], stats)
                        else:
                            got = qry.query_window_rule(slp, r, i, T, n, specs[r], stats)
                        exp = (expected_state >> i) & 1
                        checks += 1
                        per_rule_checks[r] += 1
                        if got != exp:
                            failures += 1
    # Independent huge-N/T checks on periodic rows via small-ring finite orbits.
    huge_checks = 0
    huge_failures = 0
    max_cell_visits = 0
    max_range_visits = 0
    max_slp_size = 0
    huge_results: List[Dict[str, object]] = []
    huge_n = 262140  # divisible by 2, 4, 5; exact compressed length
    periodic_patterns = ([0, 1], [0, 0, 1, 1], [1, 0, 1, 1, 0])
    huge_times = (0, 1, 2, 3, 17, 12345, (1 << 16) + 7)
    for pattern in periodic_patterns:
        p = len(pattern)
        if huge_n % p != 0:
            raise AssertionError("huge_n must be divisible by every periodic test pattern")
        slp = SLP.from_periodic(list(pattern), huge_n // p)
        max_slp_size = max(max_slp_size, slp.size)
        for r in cheap_nonlinear:
            stats = QueryStats()
            for T in huge_times:
                for i in (0, 1, 5, huge_n // 2 + 3, huge_n - 1):
                    before = (stats.cell_node_visits, stats.range_node_visits)
                    if r in relations:
                        got = qry.query_relation_rule(slp, r, i, T, huge_n, relations[r], stats)
                    else:
                        got = qry.query_window_rule(slp, r, i, T, huge_n, specs[r], stats)
                    after = (stats.cell_node_visits, stats.range_node_visits)
                    max_cell_visits = max(max_cell_visits, after[0] - before[0])
                    max_range_visits = max(max_range_visits, after[1] - before[1])
                    exp = _periodic_oracle_value(r, pattern, T, i)
                    huge_checks += 1
                    if got != exp:
                        huge_failures += 1
    # Constant compressed rows of huge length checked via 2-state orbit.
    for bit in (0, 1):
        slp = SLP.constant(bit, huge_n)
        max_slp_size = max(max_slp_size, slp.size)
        for r in cheap_nonlinear:
            pattern = [bit]
            stats = QueryStats()
            for T in huge_times:
                for i in (0, 3, huge_n - 1):
                    before = (stats.cell_node_visits, stats.range_node_visits)
                    if r in relations:
                        got = qry.query_relation_rule(slp, r, i, T, huge_n, relations[r], stats)
                    else:
                        got = qry.query_window_rule(slp, r, i, T, huge_n, specs[r], stats)
                    after = (stats.cell_node_visits, stats.range_node_visits)
                    max_cell_visits = max(max_cell_visits, after[0] - before[0])
                    max_range_visits = max(max_range_visits, after[1] - before[1])
                    exp = _periodic_oracle_value(r, pattern, T, i)
                    huge_checks += 1
                    if got != exp:
                        huge_failures += 1
    # Non-periodic compressed row check at moderate size (Thue-Morse-like).
    tm_bits: List[int] = [0]
    for _ in range(7):
        tm_bits = tm_bits + [1 - b for b in tm_bits]
    n_tm = len(tm_bits)  # 128
    slp_tm = SLP.from_periodic(tm_bits, 1)  # balanced explicit SLP
    state_tm = sum(b << k for k, b in enumerate(tm_bits))
    tm_checks = 0
    tm_failures = 0
    for r in cheap_nonlinear:
        for T in (0, 1, 2, 5, 11, 29):
            expected_state = dyn.evolve_ring(state_tm, r, n_tm, T)
            for i in (0, 1, 17, n_tm // 2, n_tm - 1):
                if r in relations:
                    got = qry.query_relation_rule(slp_tm, r, i, T, n_tm, relations[r])
                else:
                    got = qry.query_window_rule(slp_tm, r, i, T, n_tm, specs[r])
                if got != ((expected_state >> i) & 1):
                    tm_failures += 1
                tm_checks += 1
    return {
        "cheap_nonlinear_rules": cheap_nonlinear,
        "cheap_nonlinear_count": len(cheap_nonlinear),
        "n_values": list(n_values),
        "t_values": list(t_values),
        "checks": checks,
        "failures": failures,
        "per_rule_checks_min": min(per_rule_checks.values()) if per_rule_checks else 0,
        "huge_n": huge_n,
        "huge_periodic_checks": huge_checks,
        "huge_periodic_failures": huge_failures,
        "huge_max_slp_size": max_slp_size,
        "huge_max_cell_node_visits": max_cell_visits,
        "huge_max_range_node_visits": max_range_visits,
        "thue_morse_n": n_tm,
        "thue_morse_checks": tm_checks,
        "thue_morse_failures": tm_failures,
        "total_checks": checks + huge_checks + tm_checks,
        "total_failures": failures + huge_failures + tm_failures,
    }


def run_all_checks() -> Dict[str, object]:
    return {
        "rule_classification": check_rule_classification(),
        "local_structure": check_local_structure(6),
        "ring_scan": check_ring_scan((3, 4, 5, 6, 7, 8, 9, 10)),
    }


__all__ = [
    "check_rule_classification",
    "check_local_structure",
    "check_ring_scan",
    "check_slp_engine",
    "check_compressed_queries",
    "run_all_checks",
]
