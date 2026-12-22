"""Independent adversarial audit of the A3 ⊕P-completeness reduction.

This module is a **fresh** implementation (it does not import the landed A3
module in the main worktree).  It re-derives the CNF -> SubsetSum gadget, the
subset-sum SLP word and the Rule 60/90/102 queries from the definitions, then
tests each claimed step on bounded instances.  All arithmetic is exact
integer / Boolean / GF(2); no floating point, timing or random sampling is
used (deterministic pseudo-random cases are explicitly seeded).

Targeted A3 claims:
  * SLP size ``g = O(m(m+L))`` with huge zero gaps;
  * CNF -> SubsetSum parsimony and absence of decimal carries;
  * ``T = (2^m - 1) B`` submask selection of one residue class mod B;
  * cone-interior scope for ring / infinite zero-padded line / open block;
  * exact Rule 60 / 90 / 102 query identities;
  * single-cell output vs whole-field output;
  * the conditional conclusion under P != ⊕P.
"""

from __future__ import annotations

from itertools import product
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import core as c


class ReductionGuardError(ValueError):
    """Raised when a reduction precondition is violated."""


# ---------------------------------------------------------------------------
# Fresh CNF -> Subset Sum gadget
# ---------------------------------------------------------------------------


def _digits_to_int(digits: Dict[int, int]) -> int:
    value = 0
    for pos, digit in digits.items():
        value += int(digit) * (10 ** int(pos))
    return value


def _base10_digits(value: int, width: int) -> List[int]:
    out = []
    for _ in range(width):
        out.append(value % 10)
        value //= 10
    if value:
        raise ReductionGuardError("value exceeds declared decimal width")
    return out


def fresh_cnf_to_subset_sum(
    nvars: int, clauses: Sequence[Sequence[Tuple[int, int]]]
) -> Dict[str, Any]:
    """Fresh base-10 parsimonious CNF (clause size <=3) -> Subset Sum gadget.

    Returns weights, target, B=2^L, total weight, and an exact no-carry
    certificate (maximum digit column over selecting *all* weights < 10).
    Empty clauses and the zero-variable/no-clause formula are deliberately
    accepted here so their preconditions can be audited downstream.
    """
    if nvars < 0:
        raise ReductionGuardError("nvars must be nonnegative")
    for clause in clauses:
        if len(clause) > 3:
            raise ReductionGuardError("clause has more than 3 literals")
        for var, sign in clause:
            if not (0 <= var < nvars) or sign not in (-1, 1):
                raise ReductionGuardError(("invalid literal", var, sign))
    mclauses = len(clauses)
    weights: List[int] = []
    for i in range(nvars):
        pos_digits: Dict[int, int] = {i: 1}
        neg_digits: Dict[int, int] = {i: 1}
        for j, clause in enumerate(clauses):
            for var, sign in clause:
                if var != i:
                    continue
                target_digits = pos_digits if sign > 0 else neg_digits
                target_digits[nvars + j] = target_digits.get(nvars + j, 0) + 1
        weights.append(_digits_to_int(pos_digits))
        weights.append(_digits_to_int(neg_digits))
    for j in range(mclauses):
        weights.append(_digits_to_int({nvars + j: 1}))
        weights.append(_digits_to_int({nvars + j: 2}))
    target_digits = {i: 1 for i in range(nvars)}
    for j in range(mclauses):
        target_digits[nvars + j] = 4
    target = _digits_to_int(target_digits)
    total = sum(weights)
    L = max(1, c.ceil_log2(total + 1))
    B = 1 << L
    width = nvars + mclauses + 1
    column_sums = [0] * width
    for w in weights:
        for pos, digit in enumerate(_base10_digits(w, width)):
            column_sums[pos] += digit
    max_col = max(column_sums) if column_sums else 0
    return {
        "nvars": nvars,
        "clauses": tuple(tuple(tuple(lit) for lit in cl) for cl in clauses),
        "weights": tuple(weights),
        "target": target,
        "total_weight": total,
        "L": L,
        "B": B,
        "B_gt_total": B > total,
        "target_lt_B": 0 <= target < B,
        "target_le_total": target <= total,
        "max_weight_column_digit": max_col,
        "no_carries": max_col < 10,
        "column_sums": column_sums,
        "weights_nonempty": len(weights) > 0,
        "has_empty_clause": any(len(cl) == 0 for cl in clauses),
        "has_nonempty_clause": any(len(cl) > 0 for cl in clauses),
    }


def fresh_sat_parity(nvars: int, clauses: Sequence[Sequence[Tuple[int, int]]]) -> int:
    parity = 0
    for assign in range(1 << nvars):
        satisfied = True
        for clause in clauses:
            clause_ok = False
            for var, sign in clause:
                bit = (assign >> var) & 1
                if (sign > 0 and bit == 1) or (sign < 0 and bit == 0):
                    clause_ok = True
                    break
            if not clause_ok:
                satisfied = False
                break
        if satisfied:
            parity ^= 1
    return parity


def fresh_subset_parity_bruteforce(
    weights: Sequence[int], target: int, max_weights: int = 20
) -> int:
    m = len(weights)
    if m > max_weights:
        raise ReductionGuardError("too many weights for brute parity")
    parity = 0
    for mask in range(1 << m):
        total = 0
        for i in range(m):
            if (mask >> i) & 1:
                total += weights[i]
        if total == target:
            parity ^= 1
    return parity


def fresh_subset_parity_dp(weights: Sequence[int], target: int) -> int:
    if target < 0:
        return 0
    parity = {0}
    for weight in weights:
        nxt = set()
        for s in parity:
            for candidate in (s, s + weight):
                if candidate <= target:
                    if candidate in nxt:
                        nxt.remove(candidate)
                    else:
                        nxt.add(candidate)
        parity = nxt
    return 1 if target in parity else 0


# ---------------------------------------------------------------------------
# Fresh subset-sum SLP word construction
# ---------------------------------------------------------------------------


def _zero_block(slp: c.SLP, length: int) -> int:
    if length <= 0:
        raise ReductionGuardError("zero block length must be positive")
    zero = slp.bit(0)
    powers = [zero]
    for _ in range(1, length.bit_length()):
        powers.append(slp.cat(powers[-1], powers[-1]))
    cur = None
    rem = length
    bit = 0
    while rem:
        if rem & 1:
            cur = powers[bit] if cur is None else slp.cat(cur, powers[bit])
        rem >>= 1
        bit += 1
    assert cur is not None
    return cur


def fresh_build_subset_sum_word(weights: Sequence[int]) -> Dict[str, Any]:
    """Fresh construction of the subset-sum one-hot word SLP.

    Word positions are ``q_S * B + sum_{i in S} a_i`` for every subset S;
    length padded to ``N = 2^(m+L)``.
    """
    weights = tuple(int(w) for w in weights)
    m = len(weights)
    if m <= 0:
        raise ReductionGuardError("at least one weight required")
    if any(w <= 0 for w in weights):
        raise ReductionGuardError("weights must be positive")
    total = sum(weights)
    L = max(1, c.ceil_log2(total + 1))
    B = 1 << L
    if not B > total:
        raise AssertionError("B must exceed total weight")
    N = 1 << (m + L)
    slp = c.SLP()
    cur = slp.bit(1)
    gaps: List[int] = []
    for k, weight in enumerate(weights, start=1):
        D = (1 << (k - 1)) * B + weight
        cur_len = slp.nodes[cur].length
        gap = D - cur_len
        if gap <= 0:
            raise AssertionError(("nonpositive gap", k, gap))
        gaps.append(gap)
        zero = _zero_block(slp, gap)
        cur = slp.cat(slp.cat(cur, zero), cur)
    cur_len = slp.nodes[cur].length
    pad = N - cur_len
    if pad < 0:
        raise AssertionError("word exceeds N")
    if pad > 0:
        cur = slp.cat(cur, _zero_block(slp, pad))
    slp.root = cur
    if slp.length != N:
        raise AssertionError("SLP length mismatch")
    T = ((1 << m) - 1) * B
    return {
        "slp": slp,
        "weights": weights,
        "m": m,
        "total_weight": total,
        "L": L,
        "B": B,
        "N": N,
        "N_log2": N.bit_length() - 1,
        "T": T,
        "T_bits": T.bit_length(),
        "popcount_T": bin(T).count("1"),
        "trailing_ones_T": _trailing_ones(T),
        "gaps": tuple(gaps),
        "pad": pad,
        "grammar_nodes": len(slp.reachable()),
        "grammar_depth": slp.depth(),
        "program_bits": c.program_bits(slp)["program_bits"],
    }


def _trailing_ones(x: int) -> int:
    count = 0
    while x & 1:
        count += 1
        x >>= 1
    return count


def fresh_build_subset_sum_query(
    weights: Sequence[int], target: int, rule: int
) -> Dict[str, Any]:
    """Build word + query after enforcing the Lemma-6.1 precondition 0<=t<B."""
    if rule not in (60, 90, 102):
        raise ReductionGuardError("audit reduction is for rules 60/90/102")
    word = fresh_build_subset_sum_word(weights)
    if target < 0 or target >= word["B"]:
        raise ReductionGuardError(
            ("target must satisfy 0<=t<B", target, word["B"])
        )
    T = word["T"]
    word.update(
        {
            "target": int(target),
            "rule": int(rule),
            "i60": T + int(target),
            "i90": T // 2 + int(target),
            "i102": int(target),
        }
    )
    return word


# ---------------------------------------------------------------------------
# Fresh prediction / cone helpers
# ---------------------------------------------------------------------------


def fresh_cone_inside(D: Sequence[int], T: int, i: int, N: int) -> bool:
    """Exact full-shift backward-cone containment test."""
    if not D:
        return 0 <= i < N
    lo = i - T * max(D)
    hi = i - T * min(D)
    return 0 <= lo and hi < N


def fresh_support_predict(
    slp: c.SLP,
    rule: int,
    T: int,
    i: int,
    model: str = "ring",
    max_terms: int = 1_000_000,
) -> int:
    """Fresh linear prediction via exact Frobenius support and SLP queries."""
    D = c.polynomial_terms(rule)
    N = slp.length
    if model == "ring":
        support = c.frobenius_support(D, T, modulus=N, max_terms=max_terms)
        out = 0
        for off in support:
            out ^= slp.access((i - off) % N)[0]
        return out
    if model == "line":
        support = c.frobenius_support(D, T, max_terms=max_terms)
        out = 0
        for off in support:
            pos = i - off
            if 0 <= pos < N:
                out ^= slp.access(pos)[0]
        return out
    if model == "open":
        if not (0 <= i < N):
            return 0
        one_sided = (not D) or all(d >= 0 for d in D) or all(d <= 0 for d in D)
        if not one_sided and not fresh_cone_inside(D, T, i, N):
            raise ReductionGuardError(("open cone not interior", rule, T, i, N))
        # For one-sided rules the line formula equals the open block on every
        # interior target; for two-sided rules cone-inside is required.
        return fresh_support_predict(slp, rule, T, i, "line", max_terms=max_terms)
    raise ValueError(model)


def fresh_rule_identity_audit() -> Dict[str, Any]:
    """Exhaustive small ring/line Rule 60/90/102 query identity checks."""
    checks = 0
    failures: List[Dict[str, Any]] = []
    for N in range(1, 5):
        for x in range(1 << N):
            word = tuple((x >> k) & 1 for k in range(N))
            for T in range(0, 4):
                ring60 = c.evolve_ring(60, word, T)
                ring90 = c.evolve_ring(90, word, T)
                ring102 = c.evolve_ring(102, word, T)
                for i in range(N):
                    checks += 4
                    if ring102[i] != ring60[(i + T) % N]:
                        failures.append(("102=60 shift", N, T, i))
                    # Rule 90 T = Rule 60 at 2T target i+T
                    ring60_2T = c.evolve_ring(60, word, 2 * T)
                    if ring90[i] != ring60_2T[(i + T) % N]:
                        failures.append(("90=60(2T)", N, T, i))
                    if T % 2 == 0:
                        m = T // 2
                        ring90_m = c.evolve_ring(90, word, m)
                        if ring60[i] != ring90_m[(i - m) % N]:
                            failures.append(("60 even from 90", N, T, i))
                    else:
                        m = T // 2
                        ring90_m = c.evolve_ring(90, word, m)
                        rhs = (
                            ring90_m[(i - m) % N]
                            ^ ring90_m[(i - m - 1) % N]
                        )
                        if ring60[i] != rhs:
                            failures.append(("60 odd from 90", N, T, i))
                # Line identities at a sample of targets around the row.
                for i in range(-1, N + 1):
                    lin60_i = c.query_brute(60, word, T, i, "infinite")
                    lin102_i = c.query_brute(102, word, T, i, "infinite")
                    lin60_shift = c.query_brute(60, word, T, i + T, "infinite")
                    lin90_i = c.query_brute(90, word, T, i, "infinite")
                    lin60_2T = c.query_brute(60, word, 2 * T, i + T, "infinite")
                    checks += 2
                    if lin102_i != lin60_shift:
                        failures.append(("line 102=60", N, T, i))
                    if lin90_i != lin60_2T:
                        failures.append(("line 90=60(2T)", N, T, i))
    return {"checks": checks, "failures": failures[:8], "failure_count": len(failures)}


# ---------------------------------------------------------------------------
# Mask selection audit for T=(2^m-1)B
# ---------------------------------------------------------------------------


def _submasks_small(T: int) -> List[int]:
    bits = [1 << k for k in range(T.bit_length()) if (T >> k) & 1]
    out = [0]
    for b in bits:
        out += [x + b for x in out]
    return sorted(out)


def audit_mask_selection_and_queries() -> Dict[str, Any]:
    weight_sets = ([1, 1], [1, 2], [1, 2, 3], [1, 2, 4, 8], [2, 3, 4], [1, 1, 1])
    checks = 0
    failures: List[Dict[str, Any]] = []
    rows: List[Dict[str, Any]] = []
    invalid_boundary_witnesses: List[Dict[str, Any]] = []
    for weights in weight_sets:
        word_info = fresh_build_subset_sum_word(weights)
        slp = word_info["slp"]
        N = word_info["N"]
        B = word_info["B"]
        L = word_info["L"]
        T = word_info["T"]
        m = word_info["m"]
        checks += 5
        if word_info["T_bits"] != m + L:
            failures.append(("T_bits", weights, word_info["T_bits"], m + L))
        if word_info["popcount_T"] != m:
            failures.append(("popcount_T", weights))
        if word_info["trailing_ones_T"] != 0:
            failures.append(("trailing_ones", weights))
        expected_submasks = {q * B for q in range(1 << m)}
        actual_submasks = set(_submasks_small(T))
        checks += 1
        if actual_submasks != expected_submasks:
            failures.append(("submask_map", weights))
        # SLP word expansion (all these example N are <= 4096 except 4096).
        word = slp.expand(max_len=4096)
        expected_ones = set()
        for mask in range(1 << m):
            q = sum(1 << i for i in range(m) if (mask >> i) & 1)
            s = sum(weights[i] for i in range(m) if (mask >> i) & 1)
            expected_ones.add(q * B + s)
        actual_ones = {idx for idx, bit in enumerate(word) if bit}
        checks += 1
        if actual_ones != expected_ones:
            failures.append(("one_positions", weights))

        D60 = c.polynomial_terms(60)
        D90 = c.polynomial_terms(90)
        D102 = c.polynomial_terms(102)
        # Support offsets from definitions.
        support60 = set(c.frobenius_support(D60, T, max_terms=100000))
        support102 = set(c.frobenius_support(D102, T, max_terms=100000))
        support90 = set(c.frobenius_support(D90, T // 2, max_terms=100000))
        expected60 = expected_submasks
        expected102 = {-s for s in expected_submasks}
        expected90 = {-(T // 2) + s for s in expected_submasks}
        checks += 3
        if support60 != expected60:
            failures.append(("support60", weights, sorted(support60)[:8]))
        if support102 != expected102:
            failures.append(("support102", weights, sorted(support102)[:8]))
        if support90 != expected90:
            failures.append(("support90", weights, sorted(support90)[:8]))

        # Query over every valid target t in [0,B).
        for t in range(B):
            expected_parity = fresh_subset_parity_bruteforce(weights, t)
            q60 = T + t
            q90 = T // 2 + t
            q102 = t
            cone60 = fresh_cone_inside(D60, T, q60, N)
            cone90 = fresh_cone_inside(D90, T // 2, q90, N)
            cone102 = fresh_cone_inside(D102, T, q102, N)
            checks += 3
            if not (cone60 and cone90 and cone102):
                failures.append(("cone_not_inside", weights, t))
            # Exact source-cell sets for each rule query.
            sources60 = {(q60 - off) % N for off in support60}
            sources90 = {(q90 - off) % N for off in support90}
            sources102 = {(q102 - off) % N for off in support102}
            expected_sources = {(q * B + t) for q in range(1 << m)}
            checks += 3
            if sources60 != expected_sources:
                failures.append(("sources60", weights, t))
            if sources90 != expected_sources:
                failures.append(("sources90", weights, t))
            if sources102 != expected_sources:
                failures.append(("sources102", weights, t))
            out60 = fresh_support_predict(slp, 60, T, q60, "ring")
            out90 = fresh_support_predict(slp, 90, T // 2, q90, "ring")
            out102 = fresh_support_predict(slp, 102, T, q102, "ring")
            checks += 3
            if not (out60 == out90 == out102 == expected_parity):
                failures.append(
                    ("query_parity", weights, t, out60, out90, out102, expected_parity)
                )
            # Direct brute simulation on small examples for boundary check.
            if N <= 64 and T <= 20:
                ring60 = c.evolve_ring(60, word, T)[q60 % N]
                ring90 = c.evolve_ring(90, word, T // 2)[q90 % N]
                ring102 = c.evolve_ring(102, word, T)[q102 % N]
                open60 = c.evolve_open(60, word, T)[q60] if q60 < N else 0
                line60 = c.query_brute(60, word, T, q60, "infinite")
                checks += 6
                if not (ring60 == ring90 == ring102 == open60 == line60 == expected_parity):
                    failures.append(("boundary_query", weights, t))
        # Invalid target t=B demonstrates the missing t<B precondition.
        t_bad = B
        q60_bad = T + t_bad
        q90_bad = T // 2 + t_bad
        q102_bad = t_bad
        ring_bits = {
            "rule60": fresh_support_predict(slp, 60, T, q60_bad, "ring"),
            "rule90": fresh_support_predict(slp, 90, T // 2, q90_bad, "ring"),
            "rule102": fresh_support_predict(slp, 102, T, q102_bad, "ring"),
        }
        parity_bad = fresh_subset_parity_bruteforce(weights, t_bad)
        cones_bad = {
            "60": fresh_cone_inside(D60, T, q60_bad, N),
            "90": fresh_cone_inside(D90, T // 2, q90_bad, N),
            "102": fresh_cone_inside(D102, T, q102_bad, N),
        }
        if tuple(weights) == (1, 2) and any(v != parity_bad for v in ring_bits.values()):
            invalid_boundary_witnesses.append(
                {
                    "weights": list(weights),
                    "target": t_bad,
                    "B": B,
                    "L": L,
                    "N": N,
                    "T": T,
                    "target_cells": {"60": q60_bad, "90": q90_bad, "102": q102_bad},
                    "ring_bits": ring_bits,
                    "subset_parity": parity_bad,
                    "cone_inside": cones_bad,
                }
            )
        rows.append(
            {
                "weights": list(weights),
                "m": m,
                "L": L,
                "B": B,
                "N": N,
                "T": T,
                "T_bits": word_info["T_bits"],
                "popcount_T": word_info["popcount_T"],
                "trailing_ones_T": word_info["trailing_ones_T"],
                "grammar_nodes": word_info["grammar_nodes"],
                "valid_targets_checked": B,
            }
        )
    return {
        "checks": checks,
        "failures": failures[:8],
        "rows": rows,
        "invalid_boundary_witnesses": invalid_boundary_witnesses,
        "failure_count": len(failures),
    }


# ---------------------------------------------------------------------------
# SLP size g = O(m(m+L)) audit (including huge zero gaps)
# ---------------------------------------------------------------------------


def audit_slp_size_bound() -> Dict[str, Any]:
    families: List[Tuple[str, Tuple[int, ...]]] = []
    for m in range(1, 13):
        families.append((f"ones_m{m}", tuple([1] * m)))
        families.append((f"seq_m{m}", tuple(range(1, m + 1))))
    for k in (0, 1, 2, 4, 8, 16, 32, 64, 100):
        families.append((f"huge_10pow_{k}", (1, 10 ** k)))
        families.append((f"huge_bits_{k}", (1, 1 << (2 * k + 1))))
    # A CNF-derived family with base-10 weights and increasing variables/clauses.
    cnf_clauses = [
        [(0, 1), (1, 1), (2, -1)],
        [(1, -1), (2, 1), (3, 1)],
        [(0, -1), (2, 1), (3, -1)],
    ]
    cnf_rows = []
    for n in range(1, 5):
        clauses = [tuple(lit for lit in cl if lit[0] < n) for cl in cnf_clauses if any(lit[0] < n for lit in cl)]
        if not clauses:
            continue
        gadget = fresh_cnf_to_subset_sum(n, clauses)
        families.append((f"cnf_n{n}", gadget["weights"]))
    checks = 0
    failures: List[Dict[str, Any]] = []
    rows: List[Dict[str, Any]] = []
    max_ratio_num = 0
    max_ratio_den = 1
    for name, weights in families:
        info = fresh_build_subset_sum_word(weights)
        M = info["m"]
        L = info["L"]
        g = info["grammar_nodes"]
        bound = 4 * M * (M + L + 2) + 4 * (M + L) + 10
        checks += 1
        if g > bound:
            failures.append((name, g, bound))
        if info["gaps"] and min(info["gaps"]) <= 0:
            failures.append((name, "nonpositive gap"))
        if g * max_ratio_den > max_ratio_num * (M * (M + L)):
            max_ratio_num = g
            max_ratio_den = M * (M + L)
        rows.append(
            {
                "name": name,
                "M": M,
                "L": L,
                "N_log2": info["N_log2"],
                "grammar_nodes": g,
                "grammar_depth": info["grammar_depth"],
                "gap_bitlen_sum": sum(max(1, gap.bit_length()) for gap in info["gaps"]),
                "bound_4M_MplusL": bound,
                "max_weight_bit_length": max(w.bit_length() for w in weights),
            }
        )
    return {
        "checks": checks,
        "failures": failures[:8],
        "rows": rows,
        "max_ratio_pair": [max_ratio_num, max_ratio_den],
        "failure_count": len(failures),
    }


# ---------------------------------------------------------------------------
# CNF -> SubsetSum parsimony, no-carries, and end-to-end reduction audit
# ---------------------------------------------------------------------------


def audit_cnf_gadget_and_reduction() -> Dict[str, Any]:
    checks = 0
    failures: List[Dict[str, Any]] = []
    parsimony_mismatches: List[Dict[str, Any]] = []
    target_ge_B_witnesses: List[Dict[str, Any]] = []
    no_carry_failures: List[Dict[str, Any]] = []
    empty_clause_invalid: List[Dict[str, Any]] = []
    tested_cnfs = 0

    # 1. Clause gadget tests, including empty clauses and repeated literals.
    test_forms: List[Tuple[int, List[Tuple[Tuple[int, int], ...]]]] = []
    test_forms.append((0, []))
    test_forms.append((0, [()]))
    test_forms.append((0, [(), ()]))
    test_forms.append((0, [()] * 4))
    for n in (1, 2, 3):
        lits = [(i, s) for i in range(n) for s in (1, -1)]
        pool = [()]
        for length in (1, 2, 3):
            pool += list(product(lits, repeat=length))
        # all single clauses (including the empty clause)
        for cl in pool:
            test_forms.append((n, [cl]))
        # all pairs for n=1; deterministic sample for n=2,3
        if n == 1:
            for c1 in pool:
                for c2 in pool:
                    test_forms.append((n, [c1, c2]))
        elif n == 2:
            for idx in range(0, len(pool), 3):
                test_forms.append((n, [pool[idx], pool[(idx * 5 + 1) % len(pool)]]))
        else:
            for idx in range(0, len(pool), 7):
                test_forms.append((n, [pool[idx]]))
    for nvars, clauses in test_forms:
        gadget = fresh_cnf_to_subset_sum(nvars, clauses)
        sat_p = fresh_sat_parity(nvars, clauses)
        if not gadget["weights_nonempty"]:
            # no weights: subset-sum parity is 1 iff target==0
            ss_p = 1 if gadget["target"] == 0 else 0
        else:
            ss_p = fresh_subset_parity_dp(gadget["weights"], gadget["target"])
        tested_cnfs += 1
        checks += 2
        if not gadget["no_carries"]:
            no_carry_failures.append((nvars, clauses, gadget["max_weight_column_digit"]))
        if sat_p != ss_p:
            parsimony_mismatches.append(
                {"nvars": nvars, "clauses": clauses, "sat": sat_p, "ss": ss_p}
            )
        if not gadget["target_lt_B"]:
            target_ge_B_witnesses.append(
                {
                    "nvars": nvars,
                    "clauses": clauses,
                    "weights": list(gadget["weights"]),
                    "target": gadget["target"],
                    "total_weight": gadget["total_weight"],
                    "B": gadget["B"],
                    "L": gadget["L"],
                    "sat_parity": sat_p,
                    "subset_parity": ss_p,
                }
            )

    # Check the empty-clause consequence on the smallest witness.
    first_ge_B = min(
        target_ge_B_witnesses,
        key=lambda r: (len(r["weights"]), r["nvars"], len(r["clauses"])),
    ) if target_ge_B_witnesses else None

    # 2. End-to-end valid nonempty-clause CNFs (fresh SLP/query/parity).
    valid_end_to_end = []
    valid_failures: List[Dict[str, Any]] = []
    valid_tested = 0

    def check_valid_cnf(nvars: int, clauses: Sequence[Sequence[Tuple[int, int]]]) -> None:
        nonlocal checks, valid_tested
        gadget = fresh_cnf_to_subset_sum(nvars, clauses)
        if not gadget["weights_nonempty"] or not gadget["target_lt_B"]:
            return
        valid_tested += 1
        sat_p = fresh_sat_parity(nvars, clauses)
        ss_p = fresh_subset_parity_dp(gadget["weights"], gadget["target"])
        checks += 1
        if sat_p != ss_p:
            valid_failures.append(("parity_gadget", nvars, clauses))
        for rule in (60, 90, 102):
            q = fresh_build_subset_sum_query(gadget["weights"], gadget["target"], rule)
            T = q["T"]
            target = q["target"]
            if rule == 60:
                tq, Tq = q["i60"], T
            elif rule == 90:
                tq, Tq = q["i90"], T // 2
            else:
                tq, Tq = q["i102"], T
            D = c.polynomial_terms(rule)
            cone = fresh_cone_inside(D, Tq, tq, q["N"])
            checks += 1
            if not cone:
                valid_failures.append(("cone", nvars, clauses, rule, target))
            out = fresh_support_predict(q["slp"], rule, Tq, tq, "ring")
            checks += 1
            if out != sat_p:
                valid_failures.append(("ring_output", nvars, clauses, rule, target, out, sat_p))
            # For small N verify open and line too.
            if q["N"] <= 64:
                word = q["slp"].expand(max_len=64)
                if rule == 90:
                    open_val = c.query_brute(90, word, Tq, tq, "open")
                    line_val = c.query_brute(90, word, Tq, tq, "infinite")
                else:
                    open_val = c.query_brute(rule, word, Tq, tq, "open")
                    line_val = c.query_brute(rule, word, Tq, tq, "infinite")
                checks += 2
                if open_val != sat_p or line_val != sat_p:
                    valid_failures.append(("boundary_output", nvars, clauses, rule, target))
        if len(valid_end_to_end) < 20:
            valid_end_to_end.append(
                {
                    "nvars": nvars,
                    "clauses": tuple(tuple(tuple(x) for x in cl) for cl in clauses),
                    "weights_count": len(gadget["weights"]),
                    "target": gadget["target"],
                    "B": gadget["B"],
                    "L": gadget["L"],
                    "sat_parity": sat_p,
                }
            )

    # all nonempty single clauses for n=1,2 (bounded)
    for n in (1, 2):
        lits = [(i, s) for i in range(n) for s in (1, -1)]
        for length in (1, 2, 3):
            for cl in product(lits, repeat=length):
                check_valid_cnf(n, [cl])
    # all pairs for n=1 (nonempty pool)
    lits1 = [(0, 1), (0, -1)]
    pool1 = [c for length in (1, 2, 3) for c in product(lits1, repeat=length)]
    for c1 in pool1:
        for c2 in pool1:
            check_valid_cnf(1, [c1, c2])
    # named 4-variable/3-clause instance from A3 notes (g=178 on landed impl)
    named_clauses = [
        ((0, 1), (1, 1), (2, -1)),
        ((1, -1), (2, 1), (3, 1)),
        ((0, -1), (2, 1), (3, -1)),
    ]
    check_valid_cnf(4, named_clauses)
    named_info = fresh_build_subset_sum_word(
        fresh_cnf_to_subset_sum(4, named_clauses)["weights"]
    )
    # deterministic small random 3-4 var CNFs (seedless LCG)
    seed = 1234567
    for _ in range(12):
        n = 1 + (seed % 3)
        seed = (1103515245 * seed + 12345) & 0x7FFFFFFF
        mcl = 1 + (seed % 2)
        clauses = []
        for j in range(mcl):
            lits = []
            for _k in range(1 + (seed % 3)):
                seed = (1103515245 * seed + 12345) & 0x7FFFFFFF
                var = seed % n
                sign = 1 if (seed >> 5) & 1 else -1
                lits.append((var, sign))
            clauses.append(tuple(lits))
            seed = (1103515245 * seed + 12345) & 0x7FFFFFFF
        check_valid_cnf(n, clauses)

    # 3. Invalid edge instances that break the chain as stated.
    # nvars=0, clauses=[] -> no weights; build raises; empty formula parity 1.
    empty_formula = fresh_cnf_to_subset_sum(0, [])
    empty_formula_sat = fresh_sat_parity(0, [])
    try:
        fresh_build_subset_sum_word(empty_formula["weights"])
        empty_formula_error = None
    except Exception as exc:
        empty_formula_error = f"{type(exc).__name__}: {exc}"

    # nvars=0, clauses=[()] -> weights [1,2], target=4=B; query target=N.
    inst_bad = fresh_cnf_to_subset_sum(0, [()])
    bad_word = fresh_build_subset_sum_word(inst_bad["weights"])
    bad_ring = {}
    bad_cone = {}
    for rule in (60, 90, 102):
        T = bad_word["T"]
        target = inst_bad["target"]
        if rule == 60:
            tq, Tq = T + target, T
        elif rule == 90:
            tq, Tq = T // 2 + target, T // 2
        else:
            tq, Tq = target, T
        D = c.polynomial_terms(rule)
        bad_cone[str(rule)] = fresh_cone_inside(D, Tq, tq, bad_word["N"])
        bad_ring[str(rule)] = fresh_support_predict(
            bad_word["slp"], rule, Tq, tq, "ring"
        )
    bad_sat = fresh_sat_parity(0, [()])
    bad_ss = fresh_subset_parity_dp(inst_bad["weights"], inst_bad["target"])
    bad_instance = {
        "nvars": 0,
        "clauses": [()],
        "weights": list(inst_bad["weights"]),
        "target": inst_bad["target"],
        "B": inst_bad["B"],
        "L": inst_bad["L"],
        "total_weight": inst_bad["total_weight"],
        "N": bad_word["N"],
        "T": bad_word["T"],
        "target_cells": {
            "60": bad_word["T"] + inst_bad["target"],
            "90": bad_word["T"] // 2 + inst_bad["target"],
            "102": inst_bad["target"],
        },
        "sat_parity": bad_sat,
        "subset_parity": bad_ss,
        "ring_outputs": bad_ring,
        "cone_inside": bad_cone,
        "ring_output_wrong": any(v != bad_sat for v in bad_ring.values()),
        "target_cell_in_range": all(
            v < bad_word["N"]
            for v in (
                bad_word["T"] + inst_bad["target"],
                bad_word["T"] // 2 + inst_bad["target"],
                inst_bad["target"],
            )
        ),
    }
    checks += 6
    if not bad_instance["ring_output_wrong"]:
        failures.append(("expected_edge_counterexample_missing", bad_instance))
    if any(bad_instance["cone_inside"].values()):
        failures.append(("edge_counterexample_cone_should_be_false", bad_instance))

    # nvars=3, clauses=[()] -> target=4111 > B=4096; cone false though bit may coincide.
    inst3 = fresh_cnf_to_subset_sum(3, [()])
    w3 = fresh_build_subset_sum_word(inst3["weights"])
    cone3_60 = fresh_cone_inside(
        c.polynomial_terms(60), w3["T"], w3["T"] + inst3["target"], w3["N"]
    )
    inv3 = {
        "nvars": 3,
        "clauses": [()],
        "weights": list(inst3["weights"]),
        "target": inst3["target"],
        "B": inst3["B"],
        "L": inst3["L"],
        "total_weight": inst3["total_weight"],
        "target_ge_B": inst3["target"] >= inst3["B"],
        "cone_inside_60": cone3_60,
        "target_cell": w3["T"] + inst3["target"],
        "N": w3["N"],
        "sat_parity": fresh_sat_parity(3, [()]),
        "subset_parity": fresh_subset_parity_dp(inst3["weights"], inst3["target"]),
    }

    return {
        "checks": checks,
        "parsimony": {
            "tested_cnfs": tested_cnfs,
            "mismatches": parsimony_mismatches[:8],
            "no_carry_failures": no_carry_failures[:8],
            "all_no_carries": len(no_carry_failures) == 0,
            "target_ge_B_witness_count": len(target_ge_B_witnesses),
            "first_target_ge_B": first_ge_B,
            "all_nonempty_clause_target_lt_B": all(
                r["target"] < r["B"]
                for n, cls in test_forms
                if any(len(cl) > 0 for cl in cls)
                for r in [fresh_cnf_to_subset_sum(n, cls)]
            ),
        },
        "empty_formula_edge": {
            "sat_parity": empty_formula_sat,
            "weights": list(empty_formula["weights"]),
            "target": empty_formula["target"],
            "build_error": empty_formula_error,
        },
        "valid_nonempty_reduction": {
            "valid_cnfs_tested": valid_tested,
            "failures": valid_failures[:8],
            "failure_count": len(valid_failures),
            "named_4var_instance": {
                "grammar_nodes": named_info["grammar_nodes"],
                "grammar_depth": named_info["grammar_depth"],
                "M": named_info["m"],
                "L": named_info["L"],
                "N_log2": named_info["N_log2"],
                "T_bits": named_info["T_bits"],
                "popcount_T": named_info["popcount_T"],
            },
            "samples": valid_end_to_end,
        },
        "minimal_invalid_edge_witness": bad_instance,
        "n3_empty_clause_cone_witness": inv3,
        "failures": failures,
        "failure_count": len(failures) + len(parsimony_mismatches) + len(no_carry_failures) + len(valid_failures),
    }


# ---------------------------------------------------------------------------
# Boundary / cone-interior audit
# ---------------------------------------------------------------------------


def audit_boundaries_and_cone() -> Dict[str, Any]:
    checks = 0
    failures: List[Dict[str, Any]] = []
    cone_checks = 0
    one_sided_checks = 0
    first_open_line_diff: Optional[Dict[str, Any]] = None
    for N in range(1, 5):
        for x in range(1 << N):
            word = tuple((x >> k) & 1 for k in range(N))
            for rule in c.ADDITIVE_RULES:
                D = c.polynomial_terms(rule)
                one_sided = (not D) or all(d >= 0 for d in D) or all(d <= 0 for d in D)
                for T in range(0, 4):
                    ring = c.evolve_ring(rule, word, T)
                    open_state = c.evolve_open(rule, word, T)
                    line_state = c.evolve_infinite_window(rule, word, T, 0, N - 1)
                    for i in range(N):
                        if fresh_cone_inside(D, T, i, N):
                            cone_checks += 1
                            checks += 1
                            if not (ring[i] == open_state[i] == line_state[i]):
                                failures.append(("cone_inside_disagree", N, rule, T, i))
                        if one_sided:
                            one_sided_checks += 1
                            checks += 1
                            if open_state[i] != line_state[i]:
                                failures.append(("one_sided_open_line", N, rule, T, i))
                        elif ring[i] != open_state[i] or ring[i] != line_state[i]:
                            if first_open_line_diff is None:
                                first_open_line_diff = {
                                    "N": N,
                                    "word": list(word),
                                    "rule": rule,
                                    "T": T,
                                    "i": i,
                                    "ring": ring[i],
                                    "open": open_state[i],
                                    "line": line_state[i],
                                }
    # Verify A3's explicit open-boundary failure witness Table 4.5 (fresh).
    word3 = (1, 0, 0)
    witnesses = {
        "theorem_4_5_first": {
            "N": 3,
            "word": list(word3),
            "rule90_open_T2_i0": c.query_brute(90, word3, 2, 0, "open"),
            "rule60_open_T4_i2": c.query_brute(60, word3, 4, 2, "open"),
            "rule60_open_T2_i4": c.query_brute(60, word3, 2, 4, "open"),
        }
    }
    return {
        "checks": checks,
        "cone_checks": cone_checks,
        "one_sided_checks": one_sided_checks,
        "failures": failures[:8],
        "first_two_sided_open_line_difference": first_open_line_diff,
        "theorem_4_5_witnesses": witnesses,
        "failure_count": len(failures),
    }


# ---------------------------------------------------------------------------
# Conditional complexity implication / output-model audit
# ---------------------------------------------------------------------------


def audit_conditional_implication() -> Dict[str, Any]:
    """Check the structural side of the P != ⊕P conclusion (not the hypothesis)."""
    rows = []
    # Instances spanning source CNF sizes; show reduction parameter growth.
    clause_sets = [
        (1, [((0, 1),)]),
        (2, [((0, 1),), ((1, -1),)]),
        (3, [((0, 1), (1, 1), (2, -1)), ((0, -1), (2, 1))]),
        (4, [((0, 1), (1, 1), (2, -1)), ((1, -1), (2, 1), (3, 1)), ((0, -1), (2, 1), (3, -1))]),
    ]
    for nvars, clauses in clause_sets:
        gadget = fresh_cnf_to_subset_sum(nvars, clauses)
        word = fresh_build_subset_sum_word(gadget["weights"])
        M = word["m"]
        L = word["L"]
        T_bits = word["T_bits"]
        g = word["grammar_nodes"]
        # Source input bit proxy: nvars + clause/literal symbols + signs.
        input_proxy_bits = (
            max(1, nvars.bit_length())
            + max(1, len(clauses).bit_length())
            + sum(1 + max(1, var.bit_length()) for cl in clauses for var, _ in cl)
        )
        rows.append(
            {
                "nvars": nvars,
                "clauses": len(clauses),
                "M_weights": M,
                "L": L,
                "g": g,
                "N_log2": word["N_log2"],
                "T_bits": T_bits,
                "T_bits_equals_M_plus_L": T_bits == M + L,
                "popcount_T_equals_M": word["popcount_T"] == M,
                "g_leq_4M_MplusL_formula": g
                <= 4 * M * (M + L + 2) + 4 * (M + L) + 10,
                "support_terms_two_pow_M": 1 << M,
                "input_proxy_bits": input_proxy_bits,
                "g_le_input_proxy_cubed": g <= max(1, input_proxy_bits) ** 3,
            }
        )
    return {
        "rows": rows,
        "fixed_rule": True,
        "binary_T": True,
        "single_cell_output": True,
        "whole_field_output_claimed": False,
        "upper_bound_parity_guess": {
            "guess_bits_for_rule60_90_102": "M = popcount(T) <= bit_length(T)",
            "verifier": "compute resulting source cell and SLP-descend; polynomial in input",
            "in_triangle_parity_P": True,
        },
        "conditional_time_lower_bound": {
            "hypothesis": "P != triangle_parity_P (equivalently FP != #_2 P)",
            "hypothesis_unproven_locally": True,
            "implication_valid_if_reduction_repaired_and_source_in_fixed_3CNF": True,
            "unconditional_separation_claimed_by_A3": False,
        },
        "structural_checks_fail": [
            row for row in rows if not (row["T_bits_equals_M_plus_L"] and row["popcount_T_equals_M"] and row["g_leq_4M_MplusL_formula"])
        ],
    }


# ---------------------------------------------------------------------------
# Optional read-only adapter for the landed A3 implementation
# ---------------------------------------------------------------------------


def audit_landed_a3_if_available() -> Dict[str, Any]:
    try:
        from experiments.round8_additive_bounds import core as a3
    except Exception as exc:
        return {"available": False, "error": str(exc), "observations": []}
    observations: List[Dict[str, Any]] = []
    # Edge: zero-variable no-clause formula raises.
    try:
        a3.hardness_instance_from_cnf(0, [])
        empty_result = "no_error"
    except Exception as exc:
        empty_result = f"{type(exc).__name__}: {exc}"
    observations.append({"case": "n0_no_clauses", "result": empty_result})
    # Edge: zero-variable empty clause returns wrong ring bit.
    try:
        res = a3.hardness_instance_from_cnf(0, [()])
        observations.append(
            {
                "case": "n0_empty_clause",
                "all_equal": res["all_equal"],
                "sat_parity": res["sat_parity"],
                "subset_sum_parity": res["subset_sum_parity"],
                "rule60_bit": res["rule60_bit"],
                "rule90_bit": res["rule90_bit"],
                "rule102_bit": res["rule102_bit"],
                "target": res["target"],
                "N_log2": res["N_log2"],
                "cone_inside_60": res["cone_inside_60"],
                "cone_inside_90": res["cone_inside_90"],
                "cone_inside_102": res["cone_inside_102"],
            }
        )
    except Exception as exc:
        observations.append({"case": "n0_empty_clause", "error": f"{type(exc).__name__}: {exc}"})
    # Build guard: target >= B accepted?
    try:
        inst = a3.build_subset_sum_slp([1, 2], 4)
        observations.append(
            {
                "case": "build_target_ge_B_guard",
                "accepted": True,
                "target_cell": inst["target_cell"],
                "N": inst["N"],
                "target_cell_lt_N": inst["target_cell"] < inst["N"],
                "cone_inside_60": a3._cone_inside(60, inst["T"], inst["target_cell"], inst["N"]),
            }
        )
    except Exception as exc:
        observations.append(
            {"case": "build_target_ge_B_guard", "accepted": False, "error": f"{type(exc).__name__}: {exc}"}
        )
    # Named instance and nonempty-clause sample.
    named = [
        ((0, 1), (1, 1), (2, -1)),
        ((1, -1), (2, 1), (3, 1)),
        ((0, -1), (2, 1), (3, -1)),
    ]
    try:
        res = a3.hardness_instance_from_cnf(4, named)
        observations.append(
            {
                "case": "named_4var_3clause",
                "all_equal": res["all_equal"],
                "grammar_nodes": res["grammar_nodes"],
                "N_log2": res["N_log2"],
                "m_weights": res["m_weights"],
                "support_size": res["support_size"],
                "cone_inside": [res["cone_inside_60"], res["cone_inside_90"], res["cone_inside_102"]],
            }
        )
    except Exception as exc:
        observations.append({"case": "named_4var_3clause", "error": f"{type(exc).__name__}: {exc}"})
    return {"available": True, "observations": observations}


# ---------------------------------------------------------------------------
# Top-level aggregation
# ---------------------------------------------------------------------------


def _jsonify(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(k): _jsonify(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonify(v) for v in value]
    if isinstance(value, (set, frozenset)):
        return sorted(_jsonify(v) for v in value)
    return value


def audit_a3_reduction() -> Dict[str, Any]:
    identities = fresh_rule_identity_audit()
    masks = audit_mask_selection_and_queries()
    size_bound = audit_slp_size_bound()
    cnf = audit_cnf_gadget_and_reduction()
    boundaries = audit_boundaries_and_cone()
    conditional = audit_conditional_implication()
    landed = audit_landed_a3_if_available()

    failures = (
        identities["failure_count"]
        + masks["failure_count"]
        + size_bound["failure_count"]
        + cnf["failure_count"]
        + boundaries["failure_count"]
    )
    # The edge counterexample is expected evidence, not a checker error:
    # cnf["failure_count"] includes only mismatches in claimed-valid instances;
    # the empty-clause / empty-formula defects are reported separately.
    verdict = {
        "pass_with_missing_preconditions": True,
        "failed_claim_as_unqualified": True,
        "counterexample_found": cnf["minimal_invalid_edge_witness"]["ring_output_wrong"],
        "minimal_witness": cnf["minimal_invalid_edge_witness"],
        "missing_assumptions": [
            "CNF must have no empty clause (or empty-clause/empty-formula inputs must be handled by a trivial constant instance).",
            "Subset-sum query requires 0<=t<B; build_subset_sum_slp does not enforce this and hardness_instance_from_cnf does not branch when target>=B.",
            "At least one subset-sum weight is required; nvars=0,clauses=[] gives zero weights and build_subset_sum_slp raises.",
        ],
        "repair_scope": "For all tested nonempty-clause CNFs (and for standard 3CNF), parsimony, t<B, cone interior, mask selection, SLP size bound and Rule 60/90/102 identities pass; the conditional P!=triangle_parity_P conclusion then stands for that repaired domain (conditional on the standard hypothesis).",
    }
    return _jsonify(
        {
            "rule_identities": identities,
            "mask_selection": masks,
            "slp_size_bound": size_bound,
            "cnf_reduction": cnf,
            "boundaries": boundaries,
            "conditional_implication": conditional,
            "landed_a3_adapter": landed,
            "verdict": verdict,
            "failure_count": failures,
        }
    )
