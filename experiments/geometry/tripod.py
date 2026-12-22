"""Exact rational checks for the reported unit-arm tripod functional.

Reported inputs (from the report/brief; direct paper audit is lane 4):
- pair shared bit price on the unit-arm tripod: 2 (distance through two unit arms)
- triple shared bit (GHZ) price on the unit-arm tripod: 8/3
For comparison, the Euclidean normalized-mean-width price on the equilateral
leaf triangle of side 2 is half its perimeter = 3.

The algebraic consequences are exact rational identities and are parameterised
so a changed reported triple price can be audited without editing the algebra.
"""

from fractions import Fraction
from math import ceil
from typing import Dict

from .normal_forms import (
    Counts,
    calibration_counts,
    euclidean_price_from_s,
    price_from_counts_in_s_form,
)

PAIR_PRICE_UNIT_ARM = Fraction(2)
TRIPLE_PRICE_UNIT_ARM = Fraction(8, 3)
EUCLIDEAN_TRIPLE_PRICE_EQUILATERAL_SIDE2 = Fraction(3)
UNIT_ARM_DISTANCES = (Fraction(2), Fraction(2), Fraction(2))


def tripod_price(counts: Counts, pair_price=PAIR_PRICE_UNIT_ARM,
                 triple_price=TRIPLE_PRICE_UNIT_ARM) -> Fraction:
    return counts.price(pair_price, triple_price)


def tripod_price_s_form(counts: Counts) -> Fraction:
    return price_from_counts_in_s_form(
        counts, PAIR_PRICE_UNIT_ARM, TRIPLE_PRICE_UNIT_ARM
    )


def normalized_shared_bit_bound(price, ghz_price=TRIPLE_PRICE_UNIT_ARM) -> Fraction:
    """Lower bound on log2 d for a diagonal tensor with d shared values.

    If U is a restriction of diag_d (or k GHZ bits with d=2^k) and the price is
    additive/monotone with P(diag_2)=ghz_price, then P(U) <= ghz_price*log2(d)
    (for powers of two exactly; in the many-copy limit for general d).
    """
    return Fraction(price) / Fraction(ghz_price)


def ceil_fraction(x) -> int:
    x = Fraction(x)
    return -((-x.numerator) // x.denominator)


def min_shared_bits_power_of_two(log2_lower_bound) -> int:
    """Smallest integer k with k >= log2_lower_bound (d = 2^k)."""
    return ceil_fraction(log2_lower_bound)


def min_diagonal_values(log2_lower_bound) -> int:
    """Smallest integer d >= 1 with log2(d) >= lower bound (exact).

    If lower = a/b in lowest terms, d >= 2^(a/b) iff d^b >= 2^a.
    """
    lb = Fraction(log2_lower_bound)
    if lb <= 0:
        return 1
    a, b = lb.numerator, lb.denominator
    target = 1 << a
    lo, hi = 1, 1
    while hi ** b < target:
        hi *= 2
    while lo < hi:
        mid = (lo + hi) // 2
        if mid ** b >= target:
            hi = mid
        else:
            lo = mid + 1
    return lo


def predictions(t=1) -> Dict[str, object]:
    """Exact tripod prices and normalized shared-bit bounds at scale t.

    Rule 90 counts:  e=(0,0,0), g=2t  -> P = 16t/3, normalized = 2t
    Rule 102 counts: e=(t,t,t), g=0   -> P = 6t,    normalized = 9t/4
    Euclidean unit-arm price: both    -> P_euclid = 6t, normalized (by 3) = 2t
    """
    t = Fraction(t)
    rule90, rule102 = calibration_counts(t)
    p90 = tripod_price(rule90)
    p102 = tripod_price(rule102)
    eu90 = rule90.euclidean_price(*UNIT_ARM_DISTANCES)
    eu102 = rule102.euclidean_price(*UNIT_ARM_DISTANCES)
    n90 = normalized_shared_bit_bound(p90)
    n102 = normalized_shared_bit_bound(p102)
    return {
        "t": t,
        "rule90_counts": rule90,
        "rule102_counts": rule102,
        "tripod_price_rule90": p90,
        "tripod_price_rule102": p102,
        "tripod_price_s_rule90": tripod_price_s_form(rule90),
        "tripod_price_s_rule102": tripod_price_s_form(rule102),
        "euclidean_unit_arm_rule90": eu90,
        "euclidean_unit_arm_rule102": eu102,
        "euclidean_normalized_rule90": eu90 / EUCLIDEAN_TRIPLE_PRICE_EQUILATERAL_SIDE2,
        "euclidean_normalized_rule102": eu102 / EUCLIDEAN_TRIPLE_PRICE_EQUILATERAL_SIDE2,
        "tripod_normalized_rule90": n90,
        "tripod_normalized_rule102": n102,
        "raw_gap_102_minus_90": p102 - p90,
        "normalized_gap_102_minus_90": n102 - n90,
        "expected_raw_rule90": Fraction(16, 3) * t,
        "expected_raw_rule102": Fraction(6) * t,
        "expected_normalized_rule90": Fraction(2) * t,
        "expected_normalized_rule102": Fraction(9, 4) * t,
        "expected_raw_gap": Fraction(2, 3) * t,
        "expected_normalized_gap": Fraction(1, 4) * t,
        "min_power_two_bits_rule102": min_shared_bits_power_of_two(Fraction(9, 4) * t),
        "min_diagonal_values_rule102": min_diagonal_values(Fraction(9, 4) * t),
        "rule90_exact_diagonal_values": 4 ** int(t) if t.denominator == 1 else None,
    }


def check_tripod_s_relation(counts: Counts) -> bool:
    """Check 2 sum e + (8/3)g = s_A+s_B+s_C - g/3 exactly."""
    lhs = tripod_price(counts)
    rhs = sum(counts.s) - counts.g / 3
    return lhs == rhs


def check_relation_all_small(limit: int = 4) -> bool:
    from .normal_forms import all_small_counts

    return all(check_tripod_s_relation(c) for c in all_small_counts(limit))


def omega_parameterized_summary() -> Dict[str, object]:
    """Summary kept explicitly parameterized by the matrix multiplication exponent.

    Rule 90 has exact shared-diagonal cost log2(4)=2 bits per triple at all scales.
    Rule 102 has exact cost log2 R(<2^t,2^t,2^t>) and asymptotic cost omega per
    triple, where omega = log2 R_asy(<2,2,2>).

    Conditional on the reported tripod functional being a valid monotone additive
    price with P(GHZ)=8/3, the normalized lower bound for Rule 102 is 9/4 per
    triple, i.e. omega >= 9/4.  This is a lower bound, not an algorithm and not
    an upper bound; no matching algorithm is supplied by the functional.
    """
    return {
        "rule90_shared_bits_per_triple": Fraction(2),
        "rule102_shared_bits_per_triple": "omega",
        "trivial_asymptotic_rank_lower_bound_on_omega": Fraction(2),
        "tripod_conditional_lower_bound_on_omega": Fraction(9, 4),
        "t1_exact_rank_rule90": 4,
        "t1_exact_rank_rule102": 7,
        "t1_exact_shared_bits_rule102": "log2(7)",
        "comparison": "2 versus omega per triple; conditional gap omega >= 9/4 > 2",
        "obstruction_not_protocol": (
            "The price inequality gives an obstruction/lower bound only; it is "
            "not an algorithm. A matching protocol or upper bound on omega requires explicit "
            "decompositions/local maps; none follows from the tripod price."
        ),
    }
