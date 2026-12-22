"""Exact classification and transforms for the 256 elementary CA rules.

Convention (identical to ``context.md``)::

    f_r(l, c, h) = (r >> (4*l + 2*c + h)) & 1

The cell index is on a periodic ring of width N; time is T >= 0.  Every
classification predicate below is an exact finite computation over the eight
local triples (or, for bounded nilpotence, over all declared finite windows).
No statistical or heuristic labels are used.
"""

from __future__ import annotations

from itertools import product
from typing import Dict, List, Optional, Tuple


ALL_TRIPLES: Tuple[Tuple[int, int, int], ...] = tuple(product((0, 1), repeat=3))


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * left + 2 * center + right)) & 1


def rule_outputs(rule: int) -> Dict[Tuple[int, int, int], int]:
    return {
        (l, c, h): rule_bit(rule, l, c, h)
        for (l, c, h) in ALL_TRIPLES
    }


def rule_truth_sequence(rule: int) -> Tuple[int, ...]:
    """Truth table in lexicographic (l, c, h) order 000,001,...,111."""
    return tuple(rule_bit(rule, l, c, h) for (l, c, h) in ALL_TRIPLES)


def affine_coeffs(rule: int) -> Optional[Tuple[int, int, int, int]]:
    """Return (a0, a_l, a_c, a_h) if f = a0 ^ al*l ^ ac*c ^ ah*h, else None."""
    v = rule_outputs(rule)
    a0 = v[(0, 0, 0)]
    al = a0 ^ v[(1, 0, 0)]
    ac = a0 ^ v[(0, 1, 0)]
    ah = a0 ^ v[(0, 0, 1)]
    for (l, c, h), val in v.items():
        pred = a0 ^ (al & l) ^ (ac & c) ^ (ah & h)
        if pred != val:
            return None
    return (a0, al, ac, ah)


def is_affine(rule: int) -> bool:
    return affine_coeffs(rule) is not None


def affine_linear_taps(rule: int) -> Tuple[int, ...]:
    """Offsets d in {-1,0,+1} of the linear part of an affine rule."""
    coeffs = affine_coeffs(rule)
    if coeffs is None:
        raise ValueError("rule is not affine")
    _, al, ac, ah = coeffs
    taps = []
    if al:
        taps.append(-1)
    if ac:
        taps.append(0)
    if ah:
        taps.append(1)
    return tuple(taps)


def is_monotone(rule: int) -> bool:
    v = rule_outputs(rule)
    for l, c, h in ALL_TRIPLES:
        val = v[(l, c, h)]
        if l == 0 and val > v[(1, c, h)]:
            return False
        if c == 0 and val > v[(l, 1, h)]:
            return False
        if h == 0 and val > v[(l, c, 1)]:
            return False
    return True


def is_antitone(rule: int) -> bool:
    v = rule_outputs(rule)
    for l, c, h in ALL_TRIPLES:
        val = v[(l, c, h)]
        if l == 0 and val < v[(1, c, h)]:
            return False
        if c == 0 and val < v[(l, 1, h)]:
            return False
        if h == 0 and val < v[(l, c, 1)]:
            return False
    return True


def is_left_independent(rule: int) -> bool:
    return all(
        rule_bit(rule, 0, c, h) == rule_bit(rule, 1, c, h)
        for c in (0, 1)
        for h in (0, 1)
    )


def is_right_independent(rule: int) -> bool:
    return all(
        rule_bit(rule, l, c, 0) == rule_bit(rule, l, c, 1)
        for l in (0, 1)
        for c in (0, 1)
    )


def is_one_sided(rule: int) -> bool:
    return is_left_independent(rule) or is_right_independent(rule)


def is_left_permutive(rule: int) -> bool:
    return all(
        rule_bit(rule, 0, c, h) != rule_bit(rule, 1, c, h)
        for c in (0, 1)
        for h in (0, 1)
    )


def is_right_permutive(rule: int) -> bool:
    return all(
        rule_bit(rule, l, c, 0) != rule_bit(rule, l, c, 1)
        for l in (0, 1)
        for c in (0, 1)
    )


def is_middle_permutive(rule: int) -> bool:
    return all(
        rule_bit(rule, l, 0, h) != rule_bit(rule, l, 1, h)
        for l in (0, 1)
        for h in (0, 1)
    )


def is_self_dual(rule: int) -> bool:
    return all(
        rule_bit(rule, l, c, h)
        == 1 - rule_bit(rule, 1 - l, 1 - c, 1 - h)
        for (l, c, h) in ALL_TRIPLES
    )


# -- exact transforms -------------------------------------------------


def output_complement_rule(rule: int) -> int:
    """Rule with output flipped at every local triple."""
    return 255 - rule


def input_complement_rule(rule: int) -> int:
    """Rule M(l,c,h) = f_rule(1-l, 1-c, 1-h)."""
    out = 0
    for l, c, h in ALL_TRIPLES:
        val = rule_bit(rule, 1 - l, 1 - c, 1 - h)
        out |= val << (4 * l + 2 * c + h)
    return out


def complement_dual_rule(rule: int) -> int:
    """Rule D(l,c,h) = 1 - f_rule(1-l, 1-c, 1-h)."""
    out = 0
    for l, c, h in ALL_TRIPLES:
        val = 1 - rule_bit(rule, 1 - l, 1 - c, 1 - h)
        out |= val << (4 * l + 2 * c + h)
    return out


def reflect_rule(rule: int) -> int:
    """Spatial reflection: f_ref(l,c,h) = f_rule(h,c,l)."""
    out = 0
    for l, c, h in ALL_TRIPLES:
        val = rule_bit(rule, h, c, l)
        out |= val << (4 * l + 2 * c + h)
    return out


def left_independent_tt(rule: int) -> int:
    """4-bit truth table of g(c,h) for a left-independent rule.

    Bit index is ``(c << 1) | h``; bit 0 is g(0,0), bit 3 is g(1,1).
    """
    if not is_left_independent(rule):
        raise ValueError("rule is not left-independent")
    tt = 0
    for c in (0, 1):
        for h in (0, 1):
            tt |= rule_bit(rule, 0, c, h) << ((c << 1) | h)
    return tt


# -- local nilpotence witness ----------------------------------------


def nilpotence_order(rule: int, k_max: int) -> Optional[int]:
    """Smallest k <= k_max with F^k identically zero, else None.

    Exact: F^k(x)_0 depends on initial window [-k,k]; we check all 2^(2k+1)
    assignments, simulating on that window with zero outside boundary (which
    cannot influence the centre cone).  This is a local-window proof for the
    returned order, not a claim about larger orders.
    """
    if k_max < 1:
        return None
    f = rule_bit
    for k in range(1, k_max + 1):
        n = 2 * k + 1
        nonzero = False
        for state in range(1 << n):
            row = [(state >> j) & 1 for j in range(n)]
            for _ in range(k):
                new = [0] * n
                for i in range(1, n - 1):
                    new[i] = f(rule, row[i - 1], row[i], row[i + 1])
                row = new
            if row[k] != 0:
                nonzero = True
                break
        if not nonzero:
            return k
    return None


# -- exact local number-conservation flux test -----------------------


def is_number_conserving_local(rule: int) -> bool:
    """Exact existence of an integer flux J(l,c) with f(l,c,h)=c+J(l,c)-J(c,h).

    Setting J(0,0)=0 determines J(0,1) from triple (0,0,1); the remaining
    values are then determined/checked against the other triples.  A local
    flux certificate implies conservation of the number of 1s on every
    periodic ring; we test all 8 local triples exactly.
    """
    v = rule_outputs(rule)

    def f(l: int, c: int, h: int) -> int:
        return v[(l, c, h)]

    if f(0, 0, 0) != 0 or f(1, 1, 1) != 1:
        return False
    j00 = 0
    j01 = j00 - f(0, 0, 1)
    # (0,1,0): f = 1 + J(0,1) - J(1,0)
    j10 = 1 + j01 - f(0, 1, 0)
    # (0,1,1): f = 1 + J(0,1) - J(1,1)
    j11 = 1 + j01 - f(0, 1, 1)
    J = {(0, 0): j00, (0, 1): j01, (1, 0): j10, (1, 1): j11}
    for l, c, h in ALL_TRIPLES:
        expected = c + J[(l, c)] - J[(c, h)]
        if expected != f(l, c, h):
            return False
    return True


# -- canonical tables (computed once exactly) ------------------------

RULES = tuple(range(256))
AFFINE_RULES: Tuple[int, ...] = tuple(r for r in RULES if is_affine(r))
MONOTONE_RULES: Tuple[int, ...] = tuple(r for r in RULES if is_monotone(r))
ANTITONE_RULES: Tuple[int, ...] = tuple(r for r in RULES if is_antitone(r))
ONE_SIDED_LEFT_RULES: Tuple[int, ...] = tuple(
    r for r in RULES if is_left_independent(r)
)
ONE_SIDED_RIGHT_RULES: Tuple[int, ...] = tuple(
    r for r in RULES if is_right_independent(r)
)
ONE_SIDED_RULES: Tuple[int, ...] = tuple(
    sorted(set(ONE_SIDED_LEFT_RULES) | set(ONE_SIDED_RIGHT_RULES))
)
LEFT_PERMUTIVE_RULES: Tuple[int, ...] = tuple(
    r for r in RULES if is_left_permutive(r)
)
RIGHT_PERMUTIVE_RULES: Tuple[int, ...] = tuple(
    r for r in RULES if is_right_permutive(r)
)
MIDDLE_PERMUTIVE_RULES: Tuple[int, ...] = tuple(
    r for r in RULES if is_middle_permutive(r)
)
NUMBER_CONSERVING_RULES: Tuple[int, ...] = tuple(
    r for r in RULES if is_number_conserving_local(r)
)

# Antitone rules whose odd/even powers are local-periodic; each entry maps
# rule -> (transient q, period p), certified by exact finite-window identity
# checks in checks.py.
ANTITONE_PERIODIC_LOCAL: Dict[int, Tuple[int, int]] = {
    1: (1, 2),
    5: (1, 2),
    19: (2, 2),
    51: (0, 2),
    55: (2, 2),
    95: (1, 2),
    127: (1, 2),
}

# Monotone rules with exact stabilisation after one step (checked separately).
MONOTONE_LOCAL_ONE_STEP: Tuple[int, ...] = (200, 236)
# Monotone chain max-plus rules.
CHAIN_RULES: Tuple[int, ...] = (168, 224, 234, 248)
# Monotone majority rule.
MAJORITY_RULE = 232
# Number-conserving nonlinear traffic pair.
TRAFFIC_RULES: Tuple[int, ...] = (184, 226)
# Nilpotent orders proved by local finite-window enumeration (k <= 6 search
# in checks; these three are the full bounded answer).
NILPOTENT_RULES: Dict[int, int] = {0: 1, 8: 2, 64: 2}


def method_for_rule(rule: int) -> str:
    """Primary exact-query algorithm label for a rule (coverage accounting)."""
    if rule in NILPOTENT_RULES:
        return "nilpotent"
    if is_affine(rule):
        return "affine"
    if is_monotone(rule):
        if rule in (0, 255, 170, 204, 240):
            return "monotone_constant_or_shift"
        if rule in (128, 136, 160, 192, 238, 250, 252, 254):
            return "monotone_range_monoid"
        if rule in MONOTONE_LOCAL_ONE_STEP:
            return "monotone_local_one_step"
        if rule == MAJORITY_RULE:
            return "monotone_majority_anchor"
        if rule in CHAIN_RULES:
            return "monotone_chain_maxplus"
        raise AssertionError(f"unclassified monotone rule {rule}")
    if rule == 23:
        return "antitone_majority_reduction"
    if rule in ANTITONE_PERIODIC_LOCAL and rule not in (15, 51, 85):
        return "antitone_periodic_local"
    if is_one_sided(rule):
        return "one_sided_local_or_reflected"
    if rule in TRAFFIC_RULES:
        return "traffic_prefix_max"
    return "uncovered_generic_cone"


def coverage_summary() -> Dict[str, object]:
    methods: Dict[str, List[int]] = {}
    for r in RULES:
        methods.setdefault(method_for_rule(r), []).append(r)
    covered = sum(
        len(v) for k, v in methods.items() if k != "uncovered_generic_cone"
    )
    return {
        "methods": {k: tuple(v) for k, v in sorted(methods.items())},
        "counts": {k: len(v) for k, v in sorted(methods.items())},
        "covered_count": covered,
        "uncovered_count": 256 - covered,
    }
