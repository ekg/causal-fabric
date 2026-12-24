"""Independent baseline-repair core for the Round-20 lane ``round20_baseline_repair``.

This module re-implements finite deterministic message semantics directly from
functions ``m: X -> A`` and their collision sets, without importing or copying
``round19_gap``.  A message is represented by its value tuple on X = range(n).
Two messages are pairwise injective iff their collision sets (unordered pairs
identified by each message) are disjoint; equivalently the two messages together
separate every pair of inputs.  Every computation is exact integer / Fraction
arithmetic, with symbolic log-costs compared by integer exponentiation only.
"""

from __future__ import annotations

from fractions import Fraction
from collections import defaultdict
from itertools import combinations, combinations_with_replacement, product

BELL = {0: 1, 1: 1, 2: 2, 3: 5, 4: 15, 5: 52, 6: 203}


def canonical_rgs(values):
    """Canonical restricted-growth relabelling of a value tuple."""
    seen = {}
    out = []
    for v in values:
        if v not in seen:
            seen[v] = len(seen)
        out.append(seen[v])
    return tuple(out)


def all_messages(n):
    """All canonical partitions of range(n), represented as message value tuples."""
    out = []

    def rec(prefix):
        if len(prefix) == n:
            out.append(tuple(prefix))
            return
        mx = max(prefix) if prefix else -1
        for v in range(mx + 2):
            rec(prefix + [v])

    rec([])
    return tuple(out)


def image_size(values):
    return len(set(values))


def collapse_map(values):
    """Renumber the distinct values of a message by first occurrence (canonical)."""
    return canonical_rgs(values)


def collision_set(values):
    """Unordered input pairs (x<y) identified by the message."""
    n = len(values)
    return frozenset((x, y) for x in range(n) for y in range(x + 1, n)
                     if values[x] == values[y])


def pairwise_injective(m1, m2):
    """True iff (m1, m2) separates every pair of inputs, i.e. meet is discrete."""
    return collision_set(m1).isdisjoint(collision_set(m2))


def pairwise_injective_all(messages):
    return all(pairwise_injective(messages[i], messages[j])
               for i in range(len(messages)) for j in range(i + 1, len(messages)))


def meet_classes(m1, m2):
    """Class count of the common refinement of two message kernels."""
    return len(set(zip(m1, m2)))


def ceil_log2_int(q):
    """Exact ceiling of log2(q) for an integer q >= 1."""
    q = int(q)
    if q < 1:
        raise ValueError("q must be >= 1")
    b = 0
    p = 1
    while p < q:
        p <<= 1
        b += 1
    return b


def product_of(values):
    out = 1
    for v in values:
        out *= v
    return out


def class_profile(messages):
    return tuple(sorted(image_size(m) for m in messages))


def ceiling_bit_sum(messages):
    return sum(ceil_log2_int(image_size(m)) for m in messages)


def verify_witness(messages, n=4):
    """Independent check of a finite witness of the pairwise-injective gadget."""
    prof = class_profile(messages)
    return {
        "n": n,
        "message_count": len(messages),
        "messages": [list(m) for m in messages],
        "class_profile": list(prof),
        "product": product_of(prof),
        "ceiling_bit_sum": sum(ceil_log2_int(q) for q in prof),
        "all_pairwise_injective": pairwise_injective_all(messages),
        "pairwise_meet_class_counts": {
            "%d,%d" % (i, j): meet_classes(messages[i], messages[j])
            for i in range(len(messages)) for j in range(i + 1, len(messages))
        },
        "self_injective": [pairwise_injective(m, m) for m in messages],
        "collision_sets": [sorted(collision_set(m)) for m in messages],
    }


def _scan_multisets(n, m, parts, distinct):
    """Exhaustive scan over multisets (or subsets) of m partitions of an n-set."""
    if distinct:
        total = _comb_count(len(parts), m)
        iterator = combinations(range(len(parts)), m)
    else:
        total = _comb_count(len(parts) + m - 1, m)
        iterator = combinations_with_replacement(range(len(parts)), m)
    if total > 300000:
        raise ValueError("multiset scan cap exceeded: %d" % total)
    best = None
    best_profile = None
    best_tuples = []
    feasible = 0
    checked = 0
    max_collision_sum = 0
    for tup in iterator:
        checked += 1
        msgs = [parts[i] for i in tup]
        if not pairwise_injective_all(msgs):
            continue
        feasible += 1
        prof = tuple(sorted(image_size(x) for x in msgs))
        p = product_of(prof)
        cs = sum(len(collision_set(x)) for x in msgs)
        if cs > max_collision_sum:
            max_collision_sum = cs
        if best is None or p < best:
            best = p
            best_profile = prof
            best_tuples = [tuple(tuple(x) for x in msgs)]
        elif p == best:
            best_tuples.append(tuple(tuple(x) for x in msgs))
    return {
        "n": n,
        "m": m,
        "distinct_only": bool(distinct),
        "partitions_total": len(parts),
        "combinations_total": total,
        "combinations_checked": checked,
        "feasible_multisets": feasible,
        "min_product": best,
        "min_class_profile": None if best_profile is None else list(best_profile),
        "optimal_multisets_count": len(best_tuples),
        "optimal_multisets": [[list(x) for x in t] for t in best_tuples[:5]],
        "max_collision_sum_over_feasible": max_collision_sum,
    }


def _comb_count(n, k):
    if k < 0 or k > n:
        return 0
    r = 1
    for i in range(k):
        r = r * (n - i) // (i + 1)
    return r


def multiset_scan(n=4, m=7, distinct=False):
    parts = all_messages(n)
    return _scan_multisets(n, m, parts, distinct)


def collision_min_table(n=4):
    """For each class count q, the minimum identified unordered pairs a(q)."""
    parts = all_messages(n)
    mins = {}
    attained_by = {}
    for q in range(1, n + 1):
        vals = [len(collision_set(p)) for p in parts if image_size(p) == q]
        mins[q] = min(vals)
        attained_by[q] = sorted(set(vals))
    return {"n": n, "min_collisions": mins, "collision_values_seen": attained_by}


def collision_bound(n=4, m=7):
    """Integer-profile lower bound sum_i a(q_i) <= C(n,2)."""
    table = collision_min_table(n)["min_collisions"]
    cap_pairs = n * (n - 1) // 2
    qs = range(1, n + 1)
    best = None
    best_profiles = []
    feasible_profiles = 0
    for prof in combinations_with_replacement(qs, m):
        if sum(table[q] for q in prof) <= cap_pairs:
            feasible_profiles += 1
            p = product_of(prof)
            if best is None or p < best:
                best = p
                best_profiles = [list(prof)]
            elif p == best:
                best_profiles.append(list(prof))
    # Exact inequality q^2 * 2^a(q) >= n^2 for each q, multiplied over m:
    # (prod q_i)^2 >= n^(2m) / 2^(sum a(q_i)) >= n^(2m) / 2^C(n,2).
    factors = {q: q * q * (1 << table[q]) for q in qs}
    numerator = n ** (2 * m)
    denominator = 1 << cap_pairs
    exact_bound_sq_fraction = Fraction(numerator, denominator)
    sq_int = (exact_bound_sq_fraction.numerator
              if exact_bound_sq_fraction.denominator == 1 else None)
    return {
        "n": n,
        "m": m,
        "min_collisions": {str(k): v for k, v in table.items()},
        "collision_pair_cap": cap_pairs,
        "profile_families_feasible": feasible_profiles,
        "min_product": best,
        "min_class_profiles": best_profiles,
        "q_sq_times_2pow_a": {str(q): factors[q] for q in qs},
        "n_squared": n * n,
        "prod_q_squared_lower_bound_exact": sq_int,
        "prod_q_squared_lower_bound_fraction": str(exact_bound_sq_fraction),
        "product_lower_bound": None if sq_int is None else _isqrt_exact(sq_int),
    }


def _isqrt_exact(x):
    lo, hi = 0, x + 1
    while lo < hi:
        mid = (lo + hi) // 2
        if mid * mid < x:
            lo = mid + 1
        else:
            hi = mid
    return lo if lo * lo == x else None


def r4_star(n=4, m=7, qmin=1):
    """Sharp integer pair-agreement bound: averaging + pairwise capacity."""
    rhs = Fraction(n - 1, n) + Fraction(m, n)
    feasible_profiles = []
    best = None
    best_profiles = []
    min_ceiling_sum = None
    for prof in combinations_with_replacement(range(qmin, n + 1), m):
        if sum(Fraction(1, q) for q in prof) > rhs:
            continue
        if any(prof[i] * prof[j] < n
               for i in range(m) for j in range(i + 1, m)):
            continue
        feasible_profiles.append(prof)
        p = product_of(prof)
        cs = sum(ceil_log2_int(q) for q in prof)
        min_ceiling_sum = cs if min_ceiling_sum is None else min(min_ceiling_sum, cs)
        if best is None or p < best:
            best = p
            best_profiles = [list(prof)]
        elif p == best:
            best_profiles.append(list(prof))
    # Check every observed feasible multiset obeys averaging and capacity.
    averaging_failures = 0
    for prof in feasible_profiles:
        if sum(Fraction(1, q) for q in prof) > rhs:
            averaging_failures += 1
    return {
        "n": n,
        "m": m,
        "q_min": qmin,
        "agreement_rhs": str(rhs),
        "feasible_profile_count": len(feasible_profiles),
        "min_product": best,
        "min_class_profiles": best_profiles,
        "min_ceiling_bit_sum_among_feasible_profiles": min_ceiling_sum,
        "averaging_failures": averaging_failures,
    }


def check_pair_profile_validity(profiles, n=4, m=7):
    """Every feasible message multiset must satisfy the R4* and R4c inequalities."""
    rhs = Fraction(n - 1, n) + Fraction(m, n)
    table = collision_min_table(n)["min_collisions"]
    cap_pairs = n * (n - 1) // 2
    bad = []
    for prof in profiles:
        if sum(Fraction(1, q) for q in prof) > rhs:
            bad.append({"profile": list(prof), "reason": "averaging"})
        if any(prof[i] * prof[j] < n for i in range(m) for j in range(i + 1, m)):
            bad.append({"profile": list(prof), "reason": "pairwise_capacity"})
        if sum(table[q] for q in prof) > cap_pairs:
            bad.append({"profile": list(prof), "reason": "collision"})
    return {"profiles_checked": len(profiles), "violations": bad}


def exact_log2_gap_interval(numerator=1024, denominator=729, lo_num=49, lo_den=100):
    """Verify by exact integer powers that lo < log2(numerator/denominator) < hi.

    Uses (numerator/denominator)**lo_den > 2**lo_num and < 2**(lo_num+1).
    """
    base = Fraction(numerator, denominator)
    # Compare base**lo_den with 2**lo_num and 2**(lo_num+1) by exact integers.
    lhs_num = numerator ** lo_den
    lhs_den = denominator ** lo_den
    low = lhs_num > (1 << lo_num) * lhs_den
    high = lhs_num < (1 << (lo_num + 1)) * lhs_den
    return {
        "base_fraction": str(base),
        "log2_symbolic": "log2(%d/%d)" % (numerator, denominator),
        "exponent_denominator": lo_den,
        "lower_exact_integer": 1 << lo_num,
        "upper_exact_integer": 1 << (lo_num + 1),
        "base_pow_gt_lower": bool(low),
        "base_pow_lt_upper": bool(high),
        "interval_verified": bool(low and high),
        "interval": "%d/%d < log2(%d/%d) < %d/%d"
        % (lo_num, lo_den, numerator, denominator, lo_num + 1, lo_den),
    }
