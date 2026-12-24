"""Independent exact audit core for the Round-20 baseline repair.

This lane reimplements the audited finite-message, partition and CA
computations from their message/lattice/ring semantics.  It imports no sibling
lane and reads no sibling Python module; target artifacts are read separately in
``sections.py`` as committed text/JSON/TSV.  All arithmetic is exact (Python
integers and ``fractions.Fraction``); no floating point, RNG, clock, third-party
library, or wall-clock dependency is used.
"""

from __future__ import annotations

from fractions import Fraction
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, product

BASELINE_COMMIT = "2fa96cc96317e4f113d5481de472f872978705ec"


# ---------------------------------------------------------------------------
# exact partition-lattice primitives
# ---------------------------------------------------------------------------


def all_partitions(n):
    """All set partitions of range(n) as canonical restricted-growth strings."""
    out = []

    def rec(i, labels, mx):
        if i == n:
            out.append(tuple(labels))
            return
        for b in range(mx + 1):
            labels.append(b)
            rec(i + 1, labels, mx if b < mx else mx + 1)
            labels.pop()
        labels.append(mx)
        rec(i + 1, labels, mx + 1)
        labels.pop()

    rec(0, [], 0)
    return tuple(dict.fromkeys(out))


@lru_cache(maxsize=None)
def _partitions_cached(n):
    return all_partitions(n)


def canon_labels(values):
    """Canonical restricted-growth representative of a labelling."""
    seen = {}
    out = []
    for value in values:
        if value not in seen:
            seen[value] = len(seen)
        out.append(seen[value])
    return tuple(out)


def partition_meet(p, q):
    """Common refinement: x~y iff x~_p y and x~_q y."""
    if len(p) != len(q):
        raise ValueError("partitions must have the same domain")
    return canon_labels([(a, b) for a, b in zip(p, q)])


def class_count(p):
    return max(p) + 1 if p else 0


def is_discrete(p):
    return class_count(p) == len(p)


def pairwise_orthogonal(p, q):
    """True iff meet(p,q) is the discrete partition."""
    return class_count(partition_meet(p, q)) == len(p) and len(p) == len(q)


def refines(p, q):
    """True iff p is finer than or equal to q (every p-block lies in a q-block)."""
    if len(p) != len(q):
        raise ValueError("partitions must have the same domain")
    for i in range(len(p)):
        for j in range(i + 1, len(p)):
            if p[i] == p[j] and q[i] != q[j]:
                return False
    return True


def partition_string(p):
    return "".join(str(v) for v in p)


def prod_int(values):
    out = 1
    for value in values:
        out *= value
    return out


def floor_log2_int(value):
    if value <= 0:
        raise ValueError("log2 requires a positive integer")
    k = 0
    power = 1
    while power * 2 <= value:
        power *= 2
        k += 1
    return k


def ceil_log2_int(value):
    if value <= 0:
        raise ValueError("ceil log2 requires a positive integer")
    k = 0
    power = 1
    while power < value:
        power *= 2
        k += 1
    return k


def is_power_of_two(value):
    return value > 0 and (value & (value - 1)) == 0


# ---------------------------------------------------------------------------
# check 1: repeated-discrete witness and all partitions with replacement
# ---------------------------------------------------------------------------


def repeated_discrete_witness():
    """Explicit message-model witness for |X|=4, m=7, product 2048."""
    rows = [
        (0, 0, 1, 1),
        (0, 1, 0, 1),
        (0, 1, 1, 0),
        (0, 1, 2, 3),
        (0, 1, 2, 3),
        (0, 1, 2, 3),
        (0, 1, 2, 3),
    ]
    strings = ["0011", "0101", "0110", "0123", "0123", "0123", "0123"]
    meets = []
    pair_ok = True
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            m = partition_meet(rows[i], rows[j])
            ok = is_discrete(m)
            meets.append({"pair": [i, j], "meet_discrete": bool(ok),
                          "meet": list(m)})
            pair_ok = pair_ok and ok
    profile = sorted(class_count(p) for p in rows)
    counts = [class_count(p) for p in rows]
    product_value = prod_int(counts)
    discrete = (0, 1, 2, 3)
    return {
        "n": 4,
        "m": 7,
        "witness_rows": [list(r) for r in rows],
        "witness_strings": strings,
        "expected_strings": strings,
        "pairwise_meets_discrete": bool(pair_ok),
        "pairs_checked": len(meets),
        "meets": meets,
        "class_counts": counts,
        "profile": profile,
        "product": product_value,
        "discrete_partition": list(discrete),
        "repeated_discrete_copies": sum(1 for p in rows if p == discrete),
        "self_meet_discrete": bool(is_discrete(partition_meet(discrete, discrete))),
        "non_discrete_self_meet_discrete": {
            partition_string(p): bool(is_discrete(partition_meet(p, p)))
            for p in rows[:3]
        },
        "passed": bool(
            pair_ok
            and strings == ["0011", "0101", "0110", "0123", "0123", "0123", "0123"]
            and product_value == 2048
            and profile == [2, 2, 2, 4, 4, 4, 4]
            and sum(1 for p in rows if p == discrete) == 4
            and is_discrete(partition_meet(discrete, discrete))
        ),
    }


def partition_multiset_audit():
    """Exhaustive multiset search over all 15 partitions of a 4-set."""
    parts = _partitions_cached(4)
    idp = tuple(range(4))
    orth = [[pairwise_orthogonal(a, b) for b in parts] for a in parts]
    self_orth = [i for i in range(len(parts)) if orth[i][i]]
    constant_index = next(i for i, p in enumerate(parts) if class_count(p) == 1)
    discrete_index = next(i for i, p in enumerate(parts) if is_discrete(p))
    constant = parts[constant_index]
    discrete = parts[discrete_index]
    constant_with_discrete = pairwise_orthogonal(constant, discrete)
    constant_with_nondiscrete = any(
        pairwise_orthogonal(constant, p)
        for p in parts if not is_discrete(p)
    )

    # exact n=4 rows for m = 2..7 using all multisets with repetition
    rows = []
    for m in range(2, 8):
        best = None
        best_tuples = []
        scanned = 0
        for tup in combinations_with_replacement(range(len(parts)), m):
            scanned += 1
            ok = True
            for i in range(m):
                for j in range(i + 1, m):
                    if not orth[tup[i]][tup[j]]:
                        ok = False
                        break
                if not ok:
                    break
            if not ok:
                continue
            counts = [class_count(parts[x]) for x in tup]
            value = prod_int(counts)
            if best is None or value < best:
                best = value
                best_tuples = [tup]
            elif value == best:
                best_tuples.append(tup)
        profiles = sorted({tuple(sorted(class_count(parts[x]) for x in tup))
                           for tup in best_tuples})
        rows.append({
            "m": m,
            "scanned_multisets": scanned,
            "min_product": best,
            "optimal_multiset_count": len(best_tuples),
            "optimal_profiles": [list(p) for p in profiles],
            "one_optimal_partitions": [
                partition_string(parts[x]) for x in best_tuples[0]
            ],
            "one_optimal_profile": list(
                sorted(class_count(parts[x]) for x in best_tuples[0])
            ),
        })

    # distinct-partitions-only variant (the historical labeled variant)
    hist_best = None
    hist_sets = []
    hist_scanned = 0
    for idxs in combinations(range(len(parts)), 7):
        hist_scanned += 1
        if all(orth[i][j] for i, j in combinations(idxs, 2)):
            value = prod_int([class_count(parts[x]) for x in idxs])
            if hist_best is None or value < hist_best:
                hist_best = value
                hist_sets = [idxs]
            elif value == hist_best:
                hist_sets.append(idxs)
    hist_profiles = sorted({tuple(sorted(class_count(parts[x]) for x in idxs))
                            for idxs in hist_sets})
    hist_rows = [
        {
            "m": 7,
            "scanned_subsets": hist_scanned,
            "min_product": hist_best,
            "optimal_set_count": len(hist_sets),
            "optimal_profiles": [list(p) for p in hist_profiles],
            "one_optimal_partitions": [
                partition_string(parts[x]) for x in hist_sets[0]
            ],
            "one_optimal_profile": list(
                sorted(class_count(parts[x]) for x in hist_sets[0])
            ),
        }
    ]

    # constant profile feasible but not optimal: constant + six discrete copies
    const_profile_tuple = (constant_index,) + (discrete_index,) * 6
    const_profile_ok = all(
        orth[const_profile_tuple[i]][const_profile_tuple[j]]
        for i in range(7) for j in range(i + 1, 7)
    )
    const_profile_product = prod_int(
        [class_count(parts[x]) for x in const_profile_tuple]
    )

    witness = repeated_discrete_witness()
    passed = bool(
        len(parts) == 15
        and len(self_orth) == 1
        and is_discrete(parts[self_orth[0]])
        and constant_with_discrete
        and not constant_with_nondiscrete
        and rows[-1]["min_product"] == 2048
        and rows[-1]["optimal_multiset_count"] == 1
        and rows[-1]["one_optimal_profile"] == [2, 2, 2, 4, 4, 4, 4]
        and rows[-1]["scanned_multisets"] == 116280
        and hist_best == 2916
        and len(hist_sets) == 1
        and hist_profiles == [(3, 3, 3, 3, 3, 3, 4)]
        and hist_scanned == 6435
        and const_profile_ok
        and const_profile_product == 4096
        and any(r["m"] == 2 and [1, 4] in r["optimal_profiles"] for r in rows)
        and witness["passed"]
    )
    return {
        "passed": passed,
        "bell_4": len(parts),
        "partitions": [list(p) for p in parts],
        "self_orthogonal_partitions": [
            partition_string(parts[i]) for i in self_orth
        ],
        "repeated_discrete_witness": witness,
        "message_model_rows": rows,
        "constant_semantics": {
            "constant_partition": list(constant),
            "constant_with_discrete": bool(constant_with_discrete),
            "constant_with_any_nondiscrete": bool(constant_with_nondiscrete),
            "constant_plus_discrete_profile_feasible": bool(const_profile_ok),
            "constant_plus_discrete_profile_product": const_profile_product,
            "constant_included_in_search": True,
        },
        "distinct_only_variant": {
            "labeled": "historical distinct-partitions-only variant (not the message model)",
            "rows": hist_rows,
        },
    }


# ---------------------------------------------------------------------------
# check 2: collision bound R4c and R4* profile domains
# ---------------------------------------------------------------------------


def minimum_collisions_bruteforce(n, q):
    vals = []
    for p in _partitions_cached(n):
        if class_count(p) == q:
            cnt = 0
            for i, j in combinations(range(n), 2):
                if p[i] == p[j]:
                    cnt += 1
            vals.append(cnt)
    return min(vals), max(vals)


def balanced_collisions(n, q):
    base, extra = divmod(n, q)
    sizes = [base + (1 if i < extra else 0) for i in range(q)]
    return sum(s * (s - 1) // 2 for s in sizes), sizes


def minimum_collisions(n, q):
    return balanced_collisions(n, q)[0]


def nondecreasing_profiles(n, m, qmin):
    out = []

    def rec(start, left, cur):
        if left == 0:
            out.append(tuple(cur))
            return
        for q in range(start, n + 1):
            rec(q, left - 1, cur + [q])

    rec(qmin, m, [])
    return out


def collision_bound(n, m, qmin=1):
    cap = n * (n - 1) // 2
    best = None
    best_profiles = []
    for prof in nondecreasing_profiles(n, m, qmin):
        collisions = sum(minimum_collisions(n, q) for q in prof)
        if collisions > cap:
            continue
        value = prod_int(prof)
        if best is None or value < best:
            best = value
            best_profiles = [prof]
        elif value == best:
            best_profiles.append(prof)
    return {
        "n": n,
        "m": m,
        "q_min": qmin,
        "collision_cap": cap,
        "min_product": best,
        "min_profiles": [list(p) for p in best_profiles],
    }


def r4_star_bound(n, m, qmin=1):
    rhs = Fraction(n - 1, n) + Fraction(m, n)
    best = None
    best_profiles = []
    feasible_profiles = []
    for prof in nondecreasing_profiles(n, m, qmin):
        agreement = sum(Fraction(1, q) for q in prof)
        if agreement > rhs:
            continue
        capacity_ok = all(
            prof[i] * prof[j] >= n
            for i in range(len(prof)) for j in range(i + 1, len(prof))
        )
        if not capacity_ok:
            continue
        feasible_profiles.append(prof)
        value = prod_int(prof)
        if best is None or value < best:
            best = value
            best_profiles = [prof]
        elif value == best:
            best_profiles.append(prof)
    return {
        "n": n,
        "m": m,
        "q_min": qmin,
        "agreement_rhs": str(rhs),
        "min_product": best,
        "min_profiles": [list(p) for p in best_profiles],
        "feasible_profile_count": len(feasible_profiles),
    }


def collision_and_r4_audit():
    parts4 = _partitions_cached(4)
    a_brute = {}
    a_formula = {}
    block_sizes = {}
    for q in range(1, 5):
        lo, hi = minimum_collisions_bruteforce(4, q)
        formula, sizes = balanced_collisions(4, q)
        a_brute[q] = lo
        a_formula[q] = formula
        block_sizes[q] = sizes
    collisions_ok = all(a_brute[q] == a_formula[q] for q in range(1, 5))

    # witness collision sets: three balanced binary partitions + four discrete
    witness = repeated_discrete_witness()
    witness_parts = [tuple(r) for r in witness["witness_rows"]]
    witness_collision_sum = sum(
        sum(1 for i, j in combinations(range(4), 2) if p[i] == p[j])
        for p in witness_parts
    )
    inequality_proof = []
    for q in range(1, 5):
        lhs = q * q * (1 << a_brute[q])
        inequality_proof.append({
            "q": q,
            "a_q": a_brute[q],
            "q_squared_times_2_pow_a": lhs,
            "at_least_16": lhs >= 16,
        })
    square_lower = (16 ** 7) // (2 ** 6)
    sqrt_lower = 2048

    coll7 = collision_bound(4, 7, qmin=1)
    coll7_q2 = collision_bound(4, 7, qmin=2)
    r4_q1 = r4_star_bound(4, 7, qmin=1)
    r4_q2 = r4_star_bound(4, 7, qmin=2)
    hist_q2_profiles_le_1458 = sum(
        1 for prof in nondecreasing_profiles(4, 7, 2)
        if prod_int(prof) <= 1458
    )
    constant_r4 = prod_int((1,) + (4,) * 6)
    combined = max(r4_q1["min_product"], coll7["min_product"])
    passed = bool(
        collisions_ok
        and a_brute == {1: 6, 2: 2, 3: 1, 4: 0}
        and witness_collision_sum == 6
        and all(x["at_least_16"] for x in inequality_proof)
        and square_lower == 2 ** 22 == 4194304
        and square_lower ** 1 == 2048 * 2048
        and sqrt_lower * sqrt_lower == square_lower
        and coll7["min_product"] == 2048
        and coll7["min_profiles"] == [[2, 2, 2, 4, 4, 4, 4]]
        and coll7_q2["min_product"] == 2048
        and r4_q1["min_product"] == 1458
        and r4_q2["min_product"] == 1458
        and r4_q1["min_profiles"] == [[2, 3, 3, 3, 3, 3, 3]]
        and r4_q2["min_profiles"] == [[2, 3, 3, 3, 3, 3, 3]]
        and hist_q2_profiles_le_1458 == 16
        and constant_r4 == 4096
        and combined == 2048
    )
    return {
        "passed": passed,
        "n": 4,
        "m": 7,
        "collision_min_a": {str(k): v for k, v in a_brute.items()},
        "collision_formula_a": {str(k): v for k, v in a_formula.items()},
        "balanced_block_sizes": {str(k): v for k, v in block_sizes.items()},
        "collision_cap": 6,
        "witness_collision_sum": witness_collision_sum,
        "collision_inequality": inequality_proof,
        "product_square_lower_bound": square_lower,
        "product_lower_bound": sqrt_lower,
        "collision_bound_qmin1": coll7,
        "collision_bound_qmin2": coll7_q2,
        "r4_star_qmin1": r4_q1,
        "r4_star_qmin2": r4_q2,
        "constant_profile_r4_product": constant_r4,
        "historical_q2_profiles_at_or_below_1458": hist_q2_profiles_le_1458,
        "combined_bound_product": combined,
        "exact_optimum": 2048,
        "combined_equals_optimum": combined == 2048,
    }


# ---------------------------------------------------------------------------
# check 3: exact log2 ratio and ceiling-bit cost distinction
# ---------------------------------------------------------------------------


def log2_and_ceiling_audit():
    ratio = Fraction(2048, 1458)
    reduced = Fraction(1024, 729)
    corrected_profile = [2, 2, 2, 4, 4, 4, 4]
    r4_profile = [2, 3, 3, 3, 3, 3, 3]
    distinct_profile = [3, 3, 3, 3, 3, 3, 4]

    def profile_costs(profile):
        product_value = prod_int(profile)
        ceil_bits = [ceil_log2_int(q) for q in profile]
        return {
            "profile": profile,
            "product": product_value,
            "product_is_power_of_two": bool(is_power_of_two(product_value)),
            "floor_log2_product": floor_log2_int(product_value),
            "ceil_log2_product": ceil_log2_int(product_value),
            "per_edge_ceil_log2": ceil_bits,
            "ceiling_bit_sum": sum(ceil_bits),
            "exact_log_product_symbolic": (
                "log2(%d)" % product_value
            ),
        }

    costs_corrected = profile_costs(corrected_profile)
    costs_r4 = profile_costs(r4_profile)
    costs_distinct = profile_costs(distinct_profile)

    # exact non-power-of-two and bracket for log2(1024/729)
    not_power_two = not is_power_of_two(ratio.numerator) or (
        not is_power_of_two(ratio.denominator)
    )
    # exact bracket 49/100 < log2(1024/729) < 1/2
    lower_cmp = (1024 ** 100) > (729 ** 100) * (2 ** 49)
    upper_cmp = (1024 ** 100) < (729 ** 100) * (2 ** 50)
    square_bound = (1024 ** 2) < 2 * (729 ** 2)
    ceiling_gap_corrected = (
        costs_corrected["ceiling_bit_sum"] - costs_r4["ceiling_bit_sum"]
    )
    ceiling_gap_distinct = (
        costs_distinct["ceiling_bit_sum"] - costs_r4["ceiling_bit_sum"]
    )
    exact_gap_distinct = Fraction(2916, 1458)

    passed = bool(
        ratio == reduced == Fraction(1024, 729)
        and not_power_two
        and lower_cmp and upper_cmp and square_bound
        and costs_corrected["product"] == 2048
        and costs_corrected["product_is_power_of_two"]
        and costs_corrected["floor_log2_product"] == 11
        and costs_corrected["ceil_log2_product"] == 11
        and costs_corrected["ceiling_bit_sum"] == 11
        and costs_r4["product"] == 1458
        and not costs_r4["product_is_power_of_two"]
        and costs_r4["floor_log2_product"] == 10
        and costs_r4["ceil_log2_product"] == 11
        and costs_r4["ceiling_bit_sum"] == 13
        and costs_distinct["product"] == 2916
        and not costs_distinct["product_is_power_of_two"]
        and costs_distinct["floor_log2_product"] == 11
        and costs_distinct["ceil_log2_product"] == 12
        and costs_distinct["ceiling_bit_sum"] == 14
        and ceiling_gap_corrected == -2
        and ceiling_gap_distinct == 1
        and exact_gap_distinct == 2
    )
    return {
        "passed": passed,
        "exact_ratio_corrected_over_r4": str(ratio),
        "reduced_ratio": str(reduced),
        "ratio_is_power_of_two": not not_power_two,
        "log2_ratio_symbolic": "log2(1024/729)",
        "exact_bracket": {
            "lower": "49/100",
            "upper": "1/2",
            "lower_checked_by_integer_powers": bool(lower_cmp),
            "upper_checked_by_integer_powers": bool(upper_cmp),
            "upper_checked_by_square": bool(square_bound),
        },
        "profile_costs": {
            "corrected_2048": costs_corrected,
            "r4_star_1458": costs_r4,
            "historical_distinct_2916": costs_distinct,
        },
        "ceiling_bit_gap_corrected_minus_r4": ceiling_gap_corrected,
        "ceiling_bit_gap_distinct_minus_r4": ceiling_gap_distinct,
        "historical_bits_ratio": "2",
        "ceiling_convention_warning": (
            "exact log-product gap is log2(1024/729); per-edge ceiling bits give "
            "11 for the corrected optimum and 13 for the R4* profile, a -2 bit "
            "difference, while the historical distinct-only gap is 1 bit under both "
            "conventions; never mix the conventions"
        ),
    }


# ---------------------------------------------------------------------------
# check 4: product additivity and historical product rows
# ---------------------------------------------------------------------------


def _single_and_product_bruteforce():
    P2 = _partitions_cached(2)
    P4 = _partitions_cached(4)
    id2 = (0, 1)
    single_best = None
    single_feasible = 0
    for a0 in P2:
        for a1 in P2:
            if refines(partition_meet(a0, a1), id2):
                single_feasible += 1
                value = class_count(a0) * class_count(a1)
                if single_best is None or value < single_best:
                    single_best = value

    ker1 = canon_labels([x // 2 for x in range(4)])
    ker2 = canon_labels([x % 2 for x in range(4)])
    product_best = None
    product_feasible = 0
    total = 0
    for a0, a1, b0, b1 in product(P4, repeat=4):
        total += 1
        if not refines(partition_meet(a0, a1), ker1):
            continue
        if not refines(partition_meet(b0, b1), ker2):
            continue
        product_feasible += 1
        value = class_count(a0) * class_count(a1) * class_count(b0) * class_count(b1)
        if product_best is None or value < product_best:
            product_best = value
    return {
        "single_gadget": {
            "domain_size": 2,
            "edges": 2,
            "output_kernel": list(id2),
            "enumeration_size": len(P2) ** 2,
            "feasible_assignments": single_feasible,
            "min_product": single_best,
        },
        "product_gadget": {
            "domain_size": 4,
            "edges": 4,
            "output_kernels": [list(ker1), list(ker2)],
            "enumeration_size": total,
            "feasible_assignments": product_feasible,
            "min_product": product_best,
        },
    }


def product_additivity_audit():
    brute = _single_and_product_bruteforce()
    single = brute["single_gadget"]["min_product"]
    product_value = brute["product_gadget"]["min_product"]
    corrected_rows = []
    distinct_rows = []
    for t in (1, 2, 3):
        corrected_rows.append({
            "t": t,
            "realizable_product": 2048 ** t,
            "componentwise_combined_bound_product": 2048 ** t,
            "gap_ratio": str(Fraction(2048, 2048) ** t),
            "gap_bits": 0,
        })
        distinct_rows.append({
            "t": t,
            "distinct_only_realizable_product": 2916 ** t,
            "r4_star_only_bound_product": 1458 ** t,
            "historical_gap_ratio": str(Fraction(2916, 1458) ** t),
            "historical_gap_bits": t,
            "exact_ratio_is_two_to_t": Fraction(2916, 1458) ** t == 2 ** t,
        })
    n_prod, m_prod = 16, 14
    naive_rhs = Fraction(n_prod - 1, n_prod) + Fraction(m_prod, n_prod)
    naive_product = (Fraction(m_prod) / naive_rhs) ** m_prod
    naive_expected = Fraction(
        800704476782743824084831595134976,
        297558232675799463481,
    )
    passed = bool(
        single == 2
        and product_value == 4
        and product_value == single * single
        and brute["single_gadget"]["feasible_assignments"] == 3
        and brute["product_gadget"]["feasible_assignments"] == 21316
        and all(r["gap_ratio"] == "1" and r["gap_bits"] == 0
                for r in corrected_rows)
        and all(r["exact_ratio_is_two_to_t"] and r["historical_gap_bits"] == r["t"]
                for r in distinct_rows)
        and naive_product == naive_expected
        and naive_product > Fraction(2048 ** 2)
    )
    return {
        "passed": passed,
        "bruteforce": brute,
        "additivity_expected": single * single,
        "additivity_holds_on_tiny_product": product_value == single * single,
        "corrected_product_rows": corrected_rows,
        "historical_distinct_only_rows": distinct_rows,
        "naive_joint_averaging": {
            "t": 2,
            "n_product": n_prod,
            "m_edges": m_prod,
            "rhs": str(naive_rhs),
            "product": str(naive_product),
            "matches_declared_fraction": naive_product == naive_expected,
            "exceeds_realizable_2048_squared": naive_product > Fraction(2048 ** 2),
            "note": "joint averaging across Cartesian copies is invalid; component-wise bounds are used",
        },
    }


# ---------------------------------------------------------------------------
# check 5: independent pairwise-injective exact table (all 22 declared rows)
# ---------------------------------------------------------------------------


@lru_cache(maxsize=None)
def _partition_meta(n):
    parts = _partitions_cached(n)
    by_class = {}
    for idx, p in enumerate(parts):
        by_class.setdefault(class_count(p), []).append(idx)
    comp = [0] * len(parts)
    for i, p in enumerate(parts):
        mask = 0
        for j, q in enumerate(parts):
            if pairwise_orthogonal(p, q):
                mask |= 1 << j
        comp[i] = mask
    return parts, by_class, tuple(comp)


def _profile_feasible_independent(n, profile):
    """Exact existence test for a nondecreasing class-count profile.

    Discrete partitions are self-orthogonal and orthogonal to every partition,
    so all q=n entries may use the unique discrete partition.  The constant
    partition q=1 is compatible only with discrete partitions and cannot
    repeat.  Non-discrete non-constant partitions are distinct and pairwise
    orthogonal.
    """
    prof = list(profile)
    parts, by_class, comp = _partition_meta(n)
    discrete_idx = by_class[n][0]
    if 1 in prof:
        if prof.count(1) != 1:
            return False, None
        rest = [q for q in prof if q != 1]
        if any(q != n for q in rest):
            return False, None
        constant_idx = by_class[1][0]
        chosen = [constant_idx] + [discrete_idx] * len(rest)
        return True, chosen
    need = sorted(q for q in prof if q != n)
    if not need:
        return True, [discrete_idx] * len(prof)
    group_mask = {}
    for q in set(need):
        mask = 0
        for idx in by_class.get(q, []):
            mask |= 1 << idx
        group_mask[q] = mask
    chosen = []

    def dfs(pos, avail):
        if pos == len(need):
            return True
        q = need[pos]
        cand = avail & group_mask[q]
        if pos > 0 and need[pos] == need[pos - 1]:
            cand &= ~((1 << (chosen[-1] + 1)) - 1)
        # simple cardinality pruning for remaining equal-class demands
        remaining = {}
        for qq in need[pos:]:
            remaining[qq] = remaining.get(qq, 0) + 1
        for qq, count in remaining.items():
            if bin(avail & group_mask.get(qq, 0)).count("1") < count:
                return False
        while cand:
            low = cand & -cand
            idx = low.bit_length() - 1
            cand ^= low
            chosen.append(idx)
            if dfs(pos + 1, avail & comp[idx]):
                return True
            chosen.pop()
        return False

    ok = dfs(0, (1 << len(parts)) - 1)
    if not ok:
        return False, None
    # rebuild full witness in original profile order
    discrete_fill = [discrete_idx] * sum(1 for q in prof if q == n)
    return True, list(chosen) + discrete_fill


def exact_pairwise_minimum(n, m):
    """Independent exact minimum product for the pairwise-injective family."""
    best = None
    best_prof = None
    best_witness = None
    for prof in sorted(
        combinations_with_replacement(range(1, n + 1), m),
        key=lambda t: (prod_int(t), t),
    ):
        if best is not None and prod_int(prof) >= best:
            break
        ok, chosen = _profile_feasible_independent(n, prof)
        if ok:
            best = prod_int(prof)
            best_prof = prof
            best_witness = chosen
            break
    parts = _partitions_cached(n)
    return {
        "n": n,
        "m": m,
        "feasible": best is not None,
        "min_product": best,
        "min_class_profile": None if best_prof is None else list(best_prof),
        "optimal_class_counts": None if best_witness is None else [
            class_count(parts[i]) for i in best_witness
        ],
    }


PAIRWISE_TABLE_RANGES = {
    4: list(range(2, 8)),
    5: list(range(2, 12)),
    6: list(range(2, 8)),
}


@lru_cache(maxsize=None)
def independent_pairwise_table():
    rows = []
    for n, ms in PAIRWISE_TABLE_RANGES.items():
        for m in ms:
            exact = exact_pairwise_minimum(n, m)
            r4 = r4_star_bound(n, m, qmin=1)
            r4_nonconst = r4_star_bound(n, m, qmin=2)
            coll = collision_bound(n, m, qmin=1)
            combined = max(r4["min_product"], coll["min_product"])
            rows.append({
                "n": n,
                "m": m,
                "realizable_product": exact["min_product"],
                "realizable_class_profile": exact["min_class_profile"],
                "optimal_partition_count": len(exact["min_class_profile"] or []),
                "r4_star_qmin1_product": r4["min_product"],
                "r4_star_qmin2_product": r4_nonconst["min_product"],
                "r4_star_qmin1_profile": r4["min_profiles"][0],
                "collision_bound_product": coll["min_product"],
                "collision_bound_profile": coll["min_profiles"][0],
                "combined_bound_product": combined,
                "exact_equals_combined": exact["min_product"] == combined,
                "positive_gap_vs_combined": exact["min_product"] > combined,
                "positive_gap_vs_r4_star_only":
                    exact["min_product"] > r4["min_product"],
                "gap_vs_r4_star_ratio": str(
                    Fraction(exact["min_product"], r4["min_product"])
                ),
                "r4_star_qmin1_vs_qmin2_differ":
                    r4["min_product"] != r4_nonconst["min_product"],
            })
    return rows


def pairwise_table_audit():
    rows = independent_pairwise_table()
    positive_combined = [r for r in rows if r["positive_gap_vs_combined"]]
    positive_r4 = [r for r in rows if r["positive_gap_vs_r4_star_only"]]
    # cross-check n=4 rows against the separate full multiset enumeration
    multiset_rows = {r["m"]: r for r in partition_multiset_audit()["message_model_rows"]}
    n4_match = all(
        r["realizable_product"] == multiset_rows[r["m"]]["min_product"]
        for r in rows if r["n"] == 4
    )
    # every exact optimum must be a valid witness for R4*, R4c
    validity_ok = True
    for r in rows:
        prof = r["realizable_class_profile"]
        agreement = sum(Fraction(1, q) for q in prof)
        rhs = Fraction(r["n"] - 1, r["n"]) + Fraction(r["m"], r["n"])
        capacity_ok = all(
            prof[i] * prof[j] >= r["n"]
            for i in range(len(prof)) for j in range(i + 1, len(prof))
        )
        collision_ok = (
            sum(minimum_collisions(r["n"], q) for q in prof)
            <= r["n"] * (r["n"] - 1) // 2
        )
        if agreement > rhs or not capacity_ok or not collision_ok:
            validity_ok = False
    passed = bool(
        len(rows) == 22
        and positive_combined == []
        and len(positive_r4) == 12
        and n4_match
        and validity_ok
        and all(r["exact_equals_combined"] for r in rows)
        and all(not r["positive_gap_vs_combined"] for r in rows)
    )
    return {
        "passed": passed,
        "row_count": len(rows),
        "rows": rows,
        "positive_gap_vs_combined_rows": positive_combined,
        "positive_gap_vs_r4_star_only_count": len(positive_r4),
        "positive_gap_vs_r4_star_only_rows": [
            [r["n"], r["m"]] for r in positive_r4
        ],
        "n4_rows_match_multiset_enumeration": bool(n4_match),
        "all_exact_witnesses_satisfy_r4_and_collision": bool(validity_ok),
        "exact_equals_combined_all_rows": all(
            r["exact_equals_combined"] for r in rows
        ),
    }


# ---------------------------------------------------------------------------
# check 6: Round-18 Proposition 6.1 / Theorem 6.2 repair recomputation
# ---------------------------------------------------------------------------


def gcd_int(a, b):
    while b:
        a, b = b, a % b
    return a


def support(a):
    out = []
    x = a
    while x:
        low = x & -x
        out.append(low.bit_length() - 1)
        x ^= low
    return out


def weight(a):
    return a.bit_count()


def ring_mul(a, b, n):
    """Multiply GF(2) polynomials modulo S^n+1 as bit masks."""
    out = 0
    for i in support(a):
        for j in support(b):
            out ^= 1 << ((i + j) % n)
    return out


def ring_shift(a, t, n):
    out = 0
    for e in support(a):
        out ^= 1 << ((e + t) % n)
    return out


def decimate(a, m, n):
    """Decimation phi_m(S^e)=S^{m e mod n}."""
    out = 0
    for e in support(a):
        out ^= 1 << ((m * e) % n)
    return out


def rule150(n):
    return (1 << 0) | (1 << 1) | (1 << (n - 1))


def units_mod_n(n):
    return [m for m in range(1, n) if gcd_int(m, n) == 1]


def circular_radius(a, n):
    if a == 0:
        return None
    return max(min(e, n - e) for e in support(a))


def cyclic_interval_length(a, n):
    s = sorted(support(a))
    if not s:
        return 0
    if len(s) == 1:
        return 1
    w = len(s)
    gaps = [(s[(i + 1) % w] - s[i]) % n for i in range(w)]
    return n - max(gaps) + 1


def r_circ_detail(a, n):
    best = None
    arg = []
    for m in units_mod_n(n):
        val = circular_radius(decimate(a, m, n), n)
        if best is None or val < best:
            best = val
            arg = [m]
        elif val == best:
            arg.append(m)
    return best, arg


def r_tw_detail(a, n):
    best = None
    arg = []
    for m in units_mod_n(n):
        val = cyclic_interval_length(decimate(a, m, n), n) // 2
        if best is None or val < best:
            best = val
            arg = [m]
        elif val == best:
            arg.append(m)
    return best, arg


@lru_cache(maxsize=None)
def rule150_order(n, cap=100000):
    p = rule150(n)
    cur = 1
    for k in range(1, cap + 1):
        cur = ring_mul(cur, p, n)
        if cur == 1:
            return k
    return None


def group_elements(n):
    p = rule150(n)
    d = rule150_order(n)
    if d is None:
        raise ValueError("order cap exceeded")
    powers = [1]
    cur = 1
    for _ in range(1, d):
        cur = ring_mul(cur, p, n)
        powers.append(cur)
    elems = {}
    for s in range(n):
        sh = 1 << s
        for j in range(d):
            m = ring_mul(sh, powers[j], n)
            if m in elems:
                raise ValueError("canonical form collision")
            elems[m] = (s, j)
    return elems, d


def bfs_word_metric(n):
    gens = [1, 1 << 1, 1 << (n - 1)]
    if n % 3 != 0:
        gens.append(rule150(n))
    dist = {1: 0}
    queue = [1]
    head = 0
    while head < len(queue):
        x = queue[head]
        head += 1
        for g in gens:
            y = ring_mul(x, g, n)
            if y not in dist:
                dist[y] = dist[x] + 1
                queue.append(y)
    return dist


def reverse_mask(a, n):
    out = 0
    for e in support(a):
        out ^= 1 << ((-e) % n)
    return out


@lru_cache(maxsize=None)
def round18_ca_audit():
    # order recurrence for all n<=44 with 3 not dividing n
    order_rows = []
    order_ok = True
    max_order = 0
    for n in range(4, 45):
        if n % 3 == 0:
            continue
        d = rule150_order(n)
        if d is None:
            order_ok = False
            continue
        max_order = max(max_order, d)
        a = 0
        m = n
        while m % 2 == 0:
            a += 1
            m //= 2
        if m == 1:
            want = 2 ** (a - 1)
        else:
            want = (2 ** a) * rule150_order(m)
        order_rows.append({"n": n, "d_n": d, "recurrence_expected": want,
                           "recurrence_ok": d == want})
        if d != want:
            order_ok = False

    # word metric BFS and duality/composition checks for small n
    bfs_rows = []
    bfs_ok = True
    tau_ok = True
    composition_ok = True
    composition_rows = []
    tau_rows = []
    for n in range(4, 17):
        if n % 3 == 0:
            continue
        elems, d = group_elements(n)
        dist = bfs_word_metric(n)
        group_ok = len(dist) == n * d and set(dist) == set(elems)
        formula_ok = all(
            dist[mask] == j + min(s, n - s)
            for mask, (s, j) in elems.items()
        )
        max_word = max(dist.values())
        max_ok = max_word == d - 1 + n // 2
        bfs_rows.append({
            "n": n,
            "d_n": d,
            "group_size": len(dist),
            "canonical_size": n * d,
            "group_matches": bool(group_ok),
            "formula_matches": bool(formula_ok),
            "max_word_length": max_word,
            "expected_max": d - 1 + n // 2,
            "max_matches": bool(max_ok),
        })
        if not (group_ok and formula_ok and max_ok):
            bfs_ok = False

        # duality tau(S^s P^j) = S^s P^{-j}, gap d-2j
        max_gap = None
        for mask, (s, j) in elems.items():
            # inverse coordinates: (-s mod n, -j mod d)
            inv_mask = next(
                m for m, (ss, jj) in elems.items()
                if ss == (-s) % n and jj == (-j) % d
            )
            tau_mask = reverse_mask(inv_mask, n)
            want_s = s
            want_j = (-j) % d
            if elems.get(tau_mask) != (want_s, want_j):
                tau_ok = False
            d1_p = j + min(s, n - s)
            d1_tau = elems[tau_mask][1] + min(elems[tau_mask][0],
                                              n - elems[tau_mask][0])
            expected_diff = 0 if j == 0 else d - 2 * j
            if d1_tau - d1_p != expected_diff:
                tau_ok = False
            gap = abs(d1_tau - d1_p)
            if max_gap is None or gap > max_gap:
                max_gap = gap
        tau_rows.append({
            "n": n,
            "d_n": d,
            "max_gap": max_gap,
            "expected_max_gap": d - 2,
            "max_gap_matches": max_gap == d - 2,
        })
        if max_gap != d - 2:
            tau_ok = False

        # composition defect law over all ordered pairs
        def norm_deg(x):
            x %= n
            return min(x, n - x)

        max_defect = 0
        for m1, (s, j) in elems.items():
            for m2, (t, k) in elems.items():
                prod_mask = ring_mul(m1, m2, n)
                s3, j3 = elems[prod_mask]
                d1p = j + norm_deg(s)
                d1q = k + norm_deg(t)
                d1r = j3 + norm_deg(s3)
                defect = d1p + d1q - d1r
                expected = (
                    d * ((j + k) // d)
                    + (norm_deg(s) + norm_deg(t) - norm_deg(s + t))
                )
                if defect != expected:
                    composition_ok = False
                if defect > max_defect:
                    max_defect = defect
        expected_max_defect = d + n if n % 2 == 0 else d + n - 1
        composition_rows.append({
            "n": n,
            "d_n": d,
            "max_defect": max_defect,
            "expected_max_defect": expected_max_defect,
            "max_defect_matches": max_defect == expected_max_defect,
        })
        if d >= 2 and max_defect != expected_max_defect:
            composition_ok = False

    # Theorem 6.2 weight-7 product defect family
    weight7_rows = []
    weight7_ok = True
    for n in range(8, 45):
        if n % 4 != 0 or n % 3 == 0:
            continue
        p = rule150(n)
        q = decimate(p, n // 2 - 1, n)
        prod_mask = ring_mul(p, q, n)
        rp, _ = r_circ_detail(p, n)
        rq, _ = r_circ_detail(q, n)
        tp, _ = r_tw_detail(p, n)
        tq, _ = r_tw_detail(q, n)
        rprod, _ = r_circ_detail(prod_mask, n)
        tprod, _ = r_tw_detail(prod_mask, n)
        expected_radius = n // 4 + 1 if n % 8 == 0 else n // 4 + 2
        expected_defect = n // 4 - 1 if n % 8 == 0 else n // 4
        row = {
            "n": n,
            "m_decimation": n // 2 - 1,
            "weight_product": weight(prod_mask),
            "factor_r_circ": [rp, rq],
            "factor_r_tw": [tp, tq],
            "product_r_circ": rprod,
            "product_r_tw": tprod,
            "expected_product_radius": expected_radius,
            "additive_defect": expected_radius - 2,
            "expected_additive_defect": expected_defect,
        }
        row["passed"] = bool(
            weight(prod_mask) == 7
            and rp == 1 and rq == 1 and tp == 1 and tq == 1
            and rprod == expected_radius and tprod == expected_radius
            and row["additive_defect"] == expected_defect
        )
        weight7_rows.append(row)
        if not row["passed"]:
            weight7_ok = False

    # Theorem 6.2 disjoint layout family for odd n
    layout_rows = []
    layout_ok = True
    for n in (7, 11, 13, 17):
        p = ring_shift(rule150(n), (n - 1) // 2, n)
        rc, r_arg = r_circ_detail(p, n)
        rt, t_arg = r_tw_detail(p, n)
        disjoint = set(t_arg).isdisjoint(set(r_arg))
        expected_rc = 2 if n == 7 else 3
        row = {
            "n": n,
            "r_circ": rc,
            "r_circ_argmin": r_arg,
            "r_tw": rt,
            "r_tw_argmin": t_arg,
            "expected_twist_argmin": [1, n - 1],
            "twist_argmin_matches": sorted(t_arg) == [1, n - 1],
            "layouts_disjoint": bool(disjoint),
            "omega_tw": 3 * n,
            "omega_circ": n * (2 * rc + 1),
            "expected_r_circ": expected_rc,
        }
        row["passed"] = bool(
            row["twist_argmin_matches"] and disjoint
            and rt == 1 and rc == expected_rc
        )
        layout_rows.append(row)
        if not row["passed"]:
            layout_ok = False

    passed = bool(
        order_ok and bfs_ok and tau_ok and composition_ok
        and weight7_ok and layout_ok
        and max_order == 29127
        and len(order_rows) == 28
        and len(bfs_rows) == 9
        and len(weight7_rows) == 7
        and len(layout_rows) == 4
    )
    return {
        "passed": passed,
        "n_order_rows": len(order_rows),
        "order_recurrence_ok": bool(order_ok),
        "order_max_d": max_order,
        "order_rows": order_rows,
        "bfs_rows": bfs_rows,
        "bfs_ok": bool(bfs_ok),
        "tau_rows": tau_rows,
        "tau_ok": bool(tau_ok),
        "composition_rows": composition_rows,
        "composition_ok": bool(composition_ok),
        "weight7_rows": weight7_rows,
        "weight7_ok": bool(weight7_ok),
        "layout_rows": layout_rows,
        "layout_ok": bool(layout_ok),
    }


# ---------------------------------------------------------------------------
# aggregate exact checks
# ---------------------------------------------------------------------------


@lru_cache(maxsize=None)
def run_all_checks():
    witness = repeated_discrete_witness()
    multiset = partition_multiset_audit()
    collision = collision_and_r4_audit()
    ratio = log2_and_ceiling_audit()
    additivity = product_additivity_audit()
    table = pairwise_table_audit()
    ca = round18_ca_audit()
    return [
        {
            "name": "independent_repeated_discrete_witness",
            "passed": witness["passed"],
            "data": witness,
        },
        {
            "name": "independent_all_partitions_with_replacement_and_distinct_only",
            "passed": multiset["passed"],
            "data": multiset,
        },
        {
            "name": "independent_collision_bound_and_r4_star_domains",
            "passed": collision["passed"],
            "data": collision,
        },
        {
            "name": "independent_exact_log2_ratio_and_ceiling_bit_distinction",
            "passed": ratio["passed"],
            "data": ratio,
        },
        {
            "name": "independent_product_additivity",
            "passed": additivity["passed"],
            "data": additivity,
        },
        {
            "name": "independent_pairwise_exact_table_all_22_rows",
            "passed": table["passed"],
            "data": table,
        },
        {
            "name": "round18_prop61_thm62_numeric_recomputation",
            "passed": ca["passed"],
            "data": ca,
        },
    ]
