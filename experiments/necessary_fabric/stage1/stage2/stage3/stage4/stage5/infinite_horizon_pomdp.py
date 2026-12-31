"""Stage-5 infinite-horizon noisy-probe POMDP values and H2/H3 plateau analysis."""
from __future__ import annotations
from fractions import Fraction
from math import comb
from typing import Any, Dict, List


def majority_success(n: int, p: Fraction) -> Fraction:
    """Probability majority of n odd independent probes agrees with true class."""
    if n % 2 == 0 or n < 1:
        raise ValueError("n must be positive odd")
    if p == Fraction(1, 2):
        return Fraction(1, 2)
    if p > Fraction(1, 2):
        p = 1 - p  # invert observed bit; symmetric classification success
    # success if at most floor(n/2) flips
    m = n // 2
    return sum((Fraction(comb(n, k)) * (p ** k) * ((1 - p) ** (n - k)) for k in range(0, m + 1)), Fraction(0))


def two_probe_bayes_success(p: Fraction) -> Fraction:
    # agree correct -> choose correct; agree wrong -> choose wrong; mixed -> tie 1/2
    if p == Fraction(1, 2):
        return Fraction(1, 2)
    if p > Fraction(1, 2):
        p = 1 - p
    return (1 - p) ** 2 + p * (1 - p)  # = 1-p


def build_study() -> Dict[str, Any]:
    p = Fraction(1, 4)
    odds = [1, 3, 5, 7, 9, 11, 15]
    maj_rows = []
    for n in odds:
        s = majority_success(n, p)
        maj_rows.append({
            "probe_count": n,
            "success_probability": str(s),
            "failure_probability": str(1 - s),
        })
    return {
        "study": "infinite_horizon_noisy_probe_pomdp_and_h2_h3_plateau",
        "plateau_explanation": {
            "one_probe_then_repair_success": str(1 - p),
            "two_probe_bayes_then_repair_success": str(two_probe_bayes_success(p)),
            "two_probe_formula": "1 - p (agreement-correct (1-p)^2 plus mixed tie p(1-p))",
            "three_probe_majority_then_repair_success": str(majority_success(3, p)),
            "three_probe_formula": "1 - [C(3,2)p^2(1-p) + p^3]",
            "interpretation": "H2 one probe + repair = 3/4; H3 two probes + repair = 3/4 (both-wrong agreement causes error; mixed is a tie at 1/2); H4 three probes majority + repair = 27/32; plateau is exact Bayesian decision geometry, not a DP error.",
        },
        "majority_probe_values_p1_4": maj_rows,
        "majority_limit": {
            "p_lt_half": "binomial failure P[flips >= (n+1)/2] -> 0 as odd n -> infinity, so majority-probe success -> 1; a sequential confidence-threshold stopping policy attains almost-sure correct classification for p<1/2.",
            "p_eq_half": "probe observations are independent fair bits independent of class, so no policy gains information; max success = prior best = 1/2.",
            "p_gt_half": "invert observed bit and apply p'=1-p<1/2 analysis; success -> 1.",
            "infinite_horizon_supremum": {"p1_4": "1", "p1_2": "1/2", "p3_4": "1", "p0": "1"},
        },
        "pre_memory_infinite": {
            "with_pre_memory": {"p1_4": "1", "p1_2": "1"},
            "without_pre_memory_limit": {"p1_4": "1", "p1_2": "1/2"},
            "lesson": "Pre-damage memory gives immediate probability1 even at uninformative p=1/2; without memory, informative noise p=1/4 is overcome asymptotically (value1) but uninformative p=1/2 caps at 1/2.",
        },
        "continuous_observation_scope": "Exact infinite-horizon value shown for this finite noisy binary-probe POMDP; general continuous-observation or arbitrary infinite-horizon POMDP/controller synthesis remains open/scoped.",
    }
