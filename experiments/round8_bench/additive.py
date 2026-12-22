"""Track A: held-out exact benchmark for additive/affine SLP query candidates.

Candidates:
  * expanded_baseline       - explicit row expansion + simulation (brute reference)
  * cone_candidate          - memoized causal cone from the SLP (any rule/boundary)
  * dyadic_candidate        - canonical-dyadic 4x4 GF(2) matrix contraction
  * terms_candidate         - arbitrary-SLP Frobenius term enumeration
  * periodic_candidate      - known-period (p+1)x(p+1) GF(2) exponentiation
  * delta_formula_candidate - independent scalar carry-DP formula for delta rows

Naive_* functions are negative controls used only to expose boundary failures
and false positives; they are not benchmark candidates.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Tuple

from .core import (
    AFFINE_RULES,
    CandidateRejected,
    ResourceLimitError,
    SLP,
    affine_accumulation,
    affine_coefficients,
    anf_gate_ops,
    ceil_log2,
    fraction_record,
    is_affine_rule,
    linear_part_rule,
    polynomial_terms,
    rule_bit,
    step_ring,
    total_ops,
    zero_counters,
)


def _memory_record(grammar_bits: int, algorithm_bits: int, detail: Optional[Dict[str, int]] = None) -> int:
    return int(grammar_bits) + int(algorithm_bits)


# ---------------------------------------------------------------------------
# Brute / expanded baseline
# ---------------------------------------------------------------------------


def expanded_baseline(
    slp: SLP,
    rule: int,
    T: int,
    target: int,
    model: str = "ring",
    max_len: int = 8192,
    max_steps: int = 64,
) -> Dict[str, Any]:
    """Expand the SLP row and run synchronous simulation on a finite window."""
    if model not in ("ring", "infinite", "open"):
        raise CandidateRejected("unsupported_model", model)
    if T < 0:
        raise ValueError("negative time")
    if T > max_steps:
        raise ResourceLimitError(f"T {T} exceeds baseline max_steps {max_steps}")
    row, exp = slp.expand_with_counts(max_len=max_len)
    N = len(row)
    gate_ops = anf_gate_ops(rule)
    if model == "ring":
        width = N
        current = list(row)
        for _ in range(T):
            current = list(step_ring(current, rule))
        output = int(current[target % N])
    elif model == "open":
        width = N
        current = list(row)
        for _ in range(T):
            nxt = []
            for p in range(N):
                left = current[p - 1] if p > 0 else 0
                center = current[p]
                right = current[p + 1] if p + 1 < N else 0
                nxt.append(rule_bit(rule, left, center, right))
            current = nxt
        output = int(current[target]) if 0 <= target < N else 0
    else:  # infinite
        pad = T + 2
        lo = min(0, target) - pad
        hi = max(N - 1, target) + pad
        width = hi - lo + 1
        if width > max_len:
            raise ResourceLimitError(f"window width {width} exceeds cap {max_len}")
        current = [0] * width
        for idx, value in enumerate(row):
            current[idx - lo] = value
        for _ in range(T):
            nxt = [0] * width
            for p in range(1, width - 1):
                nxt[p] = rule_bit(rule, current[p - 1], current[p], current[p + 1])
            current = nxt
        out_idx = target - lo
        output = int(current[out_idx]) if 0 <= out_idx < width else 0

    rule_evals = width * T
    counters = zero_counters()
    counters["slp_node_visits"] = exp["node_visits"]
    counters["rule_evals"] = rule_evals
    counters["bit_ops"] = (
        exp["leaf_writes"]
        + 1
        + rule_evals * (4 + gate_ops)
    )
    counters["index_ops"] = rule_evals
    grammar_bits = slp.program_bits()["program_bits"]
    memory_bits = _memory_record(grammar_bits, 2 * width)
    return {
        "algorithm": "expanded_baseline",
        "output": output,
        "applicable": True,
        "counters": counters,
        "total_ops": total_ops(counters),
        "memory_bits": memory_bits,
        "simulation_width": width,
        "expanded_row_bits": N,
        "baseline_rule_evals": rule_evals,
    }


# ---------------------------------------------------------------------------
# Generic memoized causal cone (all rules and boundary models)
# ---------------------------------------------------------------------------


def cone_candidate(
    slp: SLP,
    rule: int,
    T: int,
    target: int,
    model: str = "ring",
    max_cells: int = 200000,
) -> Dict[str, Any]:
    if model not in ("ring", "infinite", "open"):
        raise CandidateRejected("unsupported_model", model)
    if T < 0:
        raise ValueError("negative time")
    if T + 1 > max_cells:
        raise ResourceLimitError(f"T {T} exceeds cone depth cap {max_cells}")
    N = slp.length
    gate_ops = anf_gate_ops(rule)
    memo: Dict[Tuple[int, int], int] = {}
    stats = {"rule_evals": 0, "slp_point_queries": 0, "slp_node_visits": 0, "get_calls": 0}

    def get(t: int, pos: int) -> int:
        stats["get_calls"] += 1
        if model == "ring":
            pos %= N
        elif model == "open":
            if pos < 0 or pos >= N:
                return 0
        key = (t, pos)
        if key in memo:
            return memo[key]
        if len(memo) >= max_cells:
            raise ResourceLimitError(f"cone cells exceed cap {max_cells}")
        if t == 0:
            if 0 <= pos < N:
                bit, visits = slp.point_query(pos)
                stats["slp_point_queries"] += 1
                stats["slp_node_visits"] += visits
                value = bit
            else:
                value = 0
        else:
            left = get(t - 1, pos - 1)
            center = get(t - 1, pos)
            right = get(t - 1, pos + 1)
            stats["rule_evals"] += 1
            value = rule_bit(rule, left, center, right)
        memo[key] = value
        return value

    output = int(get(T, target))
    counters = zero_counters()
    counters["slp_node_visits"] = stats["slp_node_visits"]
    counters["slp_point_queries"] = stats["slp_point_queries"]
    counters["rule_evals"] = stats["rule_evals"]
    counters["bit_ops"] = stats["rule_evals"] * (4 + gate_ops) + stats["slp_point_queries"]
    counters["index_ops"] = stats["get_calls"]
    grammar_bits = slp.program_bits()["program_bits"]
    step_bits = ceil_log2(T + 1)
    pos_bits = max(1, ceil_log2(N + 2 * T + 3)) + 1
    algorithm_bits = len(memo) * (step_bits + pos_bits + 1)
    return {
        "algorithm": "cone_candidate",
        "output": output,
        "applicable": True,
        "counters": counters,
        "total_ops": total_ops(counters),
        "memory_bits": _memory_record(grammar_bits, algorithm_bits),
        "computed_cells": len(memo),
        "memo_entries": len(memo),
        "get_calls": stats["get_calls"],
    }


# ---------------------------------------------------------------------------
# Canonical dyadic 4x4 GF(2) matrix contraction
# ---------------------------------------------------------------------------

STATE_LIST: Tuple[Tuple[int, int], ...] = (
    (0, -1),
    (0, 0),
    (1, -1),
    (1, 0),
)
STATE_INDEX: Dict[Tuple[int, int], int] = {s: i for i, s in enumerate(STATE_LIST)}
START_STATE_INDEX = STATE_INDEX[(0, 0)]
MAT_IDENTITY: Tuple[int, ...] = (1, 2, 4, 8)
MAT_ZERO: Tuple[int, ...] = (0, 0, 0, 0)


def gf2_mat_mul(A: Sequence[int], B: Sequence[int]) -> Tuple[Tuple[int, ...], int]:
    """4x4 GF(2) matmul; returns (matrix, selected_row_xor_ops)."""
    rows: List[int] = [0, 0, 0, 0]
    row_ops = 0
    for i in range(4):
        out = 0
        row = A[i]
        for k in range(4):
            if (row >> k) & 1:
                out ^= B[k]
                row_ops += 1
        rows[i] = out
    return tuple(rows), row_ops


def gf2_mat_vec(A: Sequence[int], v: int) -> Tuple[int, int]:
    out = 0
    ops = 0
    for i in range(4):
        ops += 1
        if (A[i] & v).bit_count() & 1:
            out |= 1 << i
    return out, ops


def _transition_shift(
    D: Sequence[int], Tbit: int, i_bit: int, j_bit: int, b: int, c: int
) -> Tuple[int, int]:
    t = i_bit - j_bit - b
    xbit = t & 1
    b2 = 1 if t < 0 else 0
    digits = D if Tbit else (0,)
    out = 0
    toggles = 0
    for d in digits:
        if ((c + d - xbit) & 1) == 0:
            c2 = (c + d - xbit) // 2
            if c2 in (-1, 0):
                out ^= 1 << STATE_INDEX[(b2, c2)]
                toggles += 1
    return out, toggles


def build_low_transitions(
    D: Sequence[int], T: int, i: int, height: int
) -> Tuple[List[Tuple[Tuple[int, ...], Tuple[int, ...]]], int]:
    lows: List[Tuple[Tuple[int, ...], Tuple[int, ...]]] = []
    toggles = 0
    for r in range(height):
        ib = (i >> r) & 1
        tb = (T >> r) & 1
        pair: List[Tuple[int, ...]] = []
        for jb in (0, 1):
            rows: List[int] = [0, 0, 0, 0]
            for u, (b, c) in enumerate(STATE_LIST):
                row_mask, tog = _transition_shift(D, tb, ib, jb, b, c)
                rows[u] = row_mask
                toggles += tog
            pair.append(tuple(rows))
        lows.append((pair[0], pair[1]))
    return lows, toggles


def final_accept_mask_infinite(
    D: Sequence[int], T: int, i: int, height: int
) -> Tuple[int, int, int]:
    L = max(
        height,
        T.bit_length() + 1,
        (abs(i) + (1 << height)).bit_length() + 1,
        2,
    ) + 4
    acc = 0
    for u, (b, c) in enumerate(STATE_LIST):
        sign = 1 if i < 0 else b
        if c == -sign:
            acc |= 1 << u
    v = acc
    vec_ops = 0
    for r in range(L - 1, height - 1, -1):
        ib = (i >> r) & 1
        tb = (T >> r) & 1
        rows: List[int] = [0, 0, 0, 0]
        for u, (b, c) in enumerate(STATE_LIST):
            rows[u], _ = _transition_shift(D, tb, ib, 0, b, c)
        v, ops = gf2_mat_vec(tuple(rows), v)
        vec_ops += ops
    return v, L - height, vec_ops


def dyadic_candidate(
    slp: SLP,
    rule: int,
    T: int,
    target: int,
    model: str = "ring",
) -> Dict[str, Any]:
    """Canonical dyadic grammar, affine rule, ring N=2^H or infinite line."""
    if model not in ("ring", "infinite"):
        raise CandidateRejected("unsupported_model", model)
    if not is_affine_rule(rule):
        raise CandidateRejected("non_affine_rule", f"rule {rule}")
    if not slp.is_canonical_dyadic():
        raise CandidateRejected("canonical_dyadic_grammar_required", "")
    if T < 0:
        raise ValueError("negative time")
    linear_rule = linear_part_rule(rule)
    D = polynomial_terms(linear_rule)
    N = slp.length
    H = N.bit_length() - 1

    transition_toggles = 0
    transition_levels_built = 0
    high_levels = 0
    vector_ops = 0
    if model == "ring":
        i_eff = target % N
        high_pop = (T >> H).bit_count()
        m = len(D) & 1
        high_factor = 1 if (m == 1 or high_pop == 0) else 0
        if high_factor == 0:
            shortcut_zero = True
            lows: List[Tuple[Tuple[int, ...], Tuple[int, ...]]] = []
            accept_mask = 0
        else:
            shortcut_zero = False
            lows, transition_toggles = build_low_transitions(D, T, i_eff, H)
            transition_levels_built = H
            accept_mask = 0b1111
    else:
        i_eff = target
        shortcut_zero = False
        lows, transition_toggles = build_low_transitions(D, T, i_eff, H)
        transition_levels_built = H
        accept_mask, high_levels, vector_ops = final_accept_mask_infinite(
            D, T, i_eff, H
        )
        if accept_mask == 0:
            shortcut_zero = True

    node_evals = 0
    matrix_muls = 0
    row_ops = 0
    if shortcut_zero:
        linear_bit = 0
    else:
        reachable = slp.reachable_ids()
        mats: Dict[int, Tuple[int, ...]] = {}
        for u in reachable:
            node = slp.nodes[u]
            if node.op == "bit":
                mats[u] = MAT_IDENTITY if node.bit else MAT_ZERO
                node_evals += 1
                row_ops += 0
            else:
                level = node.length.bit_length() - 1
                if node.length != (1 << level) or level == 0:
                    raise CandidateRejected("canonical_dyadic_grammar_required", "")
                left_node = slp.nodes[node.left]
                right_node = slp.nodes[node.right]
                if left_node.length != (1 << (level - 1)) or right_node.length != (
                    1 << (level - 1)
                ):
                    raise CandidateRejected("canonical_dyadic_grammar_required", "")
                A0, A1 = lows[level - 1]
                X, ops_l = gf2_mat_mul(mats[node.left], A0)
                Y, ops_r = gf2_mat_mul(mats[node.right], A1)
                matrix_muls += 2
                row_ops += ops_l + ops_r + 4
                mats[u] = tuple(X[r] ^ Y[r] for r in range(4))
                node_evals += 1
        root_mat = mats[slp.root]
        linear_bit = (root_mat[START_STATE_INDEX] & accept_mask).bit_count() & 1

    affine_const = (
        affine_accumulation(T, D) if affine_coefficients(rule)[3] else 0
    )
    output = int(linear_bit ^ affine_const)
    counters = zero_counters()
    counters["bit_ops"] = (
        transition_toggles
        + vector_ops
        + row_ops
        + (0 if shortcut_zero else 1)
    )
    counters["index_ops"] = (
        transition_levels_built + high_levels + node_evals + matrix_muls
    )
    counters["matrix_muls"] = matrix_muls
    grammar_bits = slp.program_bits()["program_bits"]
    transition_bits = 32 * H if transition_levels_built else 0
    algorithm_bits = 16 * node_evals + transition_bits + 16
    return {
        "algorithm": "dyadic_candidate",
        "output": output,
        "applicable": True,
        "counters": counters,
        "total_ops": total_ops(counters),
        "memory_bits": _memory_record(grammar_bits, algorithm_bits),
        "linear_bit": int(linear_bit),
        "affine_constant": int(affine_const),
        "grammar_height": H,
        "node_evaluations": node_evals,
        "matrix_multiplications": matrix_muls,
        "matrix_row_ops": row_ops,
        "transition_levels_built": transition_levels_built,
        "high_levels_processed": high_levels,
        "shortcut_zero": shortcut_zero,
    }


# ---------------------------------------------------------------------------
# Arbitrary-SLP Frobenius term enumeration
# ---------------------------------------------------------------------------


def frobenius_support(
    D: Sequence[int],
    T: int,
    modulus: Optional[int],
    max_terms: int,
    max_updates: int,
) -> Dict[str, Any]:
    D_tuple = tuple(D)
    if T < 0:
        raise ValueError("negative time")
    effective_T = T
    dyadic_shortcut = False
    if modulus is not None and modulus > 0 and (modulus & (modulus - 1)) == 0:
        H = modulus.bit_length() - 1
        m = len(D_tuple) & 1
        if (T >> H) != 0 and m == 0:
            return {
                "terms": {},
                "support_size": 0,
                "term_updates": 0,
                "shortcut_zero": True,
                "max_support": 0,
            }
        effective_T = T & (modulus - 1) if H > 0 else 0
        dyadic_shortcut = True
    support = {0: 1}
    updates = 0
    max_support = 1
    bit_pos = 0
    tt = effective_T
    while tt:
        if tt & 1:
            factor = [d << bit_pos for d in D_tuple]
            if modulus is not None:
                factor = [v % modulus for v in factor]
            nxt: Dict[int, int] = {}
            for e in support:
                for v in factor:
                    updates += 1
                    if updates > max_updates:
                        raise ResourceLimitError(
                            f"term updates {updates} exceed cap {max_updates}"
                        )
                    ne = e + v
                    if modulus is not None:
                        ne %= modulus
                    nxt[ne] = nxt.get(ne, 0) ^ 1
            support = {e: c for e, c in nxt.items() if c}
            max_support = max(max_support, len(support))
            if len(support) > max_terms:
                raise ResourceLimitError(
                    f"term support {len(support)} exceeds cap {max_terms}"
                )
        tt >>= 1
        bit_pos += 1
    return {
        "terms": support,
        "support_size": len(support),
        "term_updates": updates,
        "shortcut_zero": False,
        "max_support": max_support,
        "dyadic_shortcut": dyadic_shortcut,
    }


def terms_candidate(
    slp: SLP,
    rule: int,
    T: int,
    target: int,
    model: str = "ring",
    max_terms: int = 200000,
    max_updates: int = 2000000,
) -> Dict[str, Any]:
    if model not in ("ring", "infinite"):
        raise CandidateRejected("unsupported_model", model)
    if not is_affine_rule(rule):
        raise CandidateRejected("non_affine_rule", f"rule {rule}")
    if T < 0:
        raise ValueError("negative time")
    linear_rule = linear_part_rule(rule)
    D = polynomial_terms(linear_rule)
    N = slp.length
    modulus = N if model == "ring" else None
    support_data = frobenius_support(D, T, modulus, max_terms, max_updates)
    terms = support_data["terms"]
    linear_bit = 0
    slp_queries = 0
    node_visits = 0
    terms_in_range = 0
    for x in sorted(terms):
        if model == "ring":
            pos = (target - x) % N
        else:
            pos = target - x
            if not (0 <= pos < N):
                continue
        terms_in_range += 1
        bit, visits = slp.point_query(pos)
        slp_queries += 1
        node_visits += visits
        linear_bit ^= bit
    affine_const = (
        affine_accumulation(T, D) if affine_coefficients(rule)[3] else 0
    )
    output = int(linear_bit ^ affine_const)
    counters = zero_counters()
    counters["slp_node_visits"] = node_visits
    counters["slp_point_queries"] = slp_queries
    counters["bit_ops"] = terms_in_range + 1
    counters["index_ops"] = support_data["term_updates"] + len(terms)
    counters["term_updates"] = support_data["term_updates"]
    grammar_bits = slp.program_bits()["program_bits"]
    width_bits = max(1, ceil_log2(N + 1))
    algorithm_bits = support_data["support_size"] * width_bits + 16
    return {
        "algorithm": "terms_candidate",
        "output": output,
        "applicable": True,
        "counters": counters,
        "total_ops": total_ops(counters),
        "memory_bits": _memory_record(grammar_bits, algorithm_bits),
        "support_size": support_data["support_size"],
        "max_support": support_data["max_support"],
        "terms_in_range": terms_in_range,
        "shortcut_zero": support_data["shortcut_zero"],
        "linear_bit": int(linear_bit),
        "affine_constant": int(affine_const),
    }


# ---------------------------------------------------------------------------
# Known-period augmented matrix formula
# ---------------------------------------------------------------------------


def periodic_candidate(
    pattern: Sequence[int],
    rule: int,
    T: int,
    target: int,
    N: int,
    slp: Optional[SLP] = None,
) -> Dict[str, Any]:
    if not is_affine_rule(rule):
        raise CandidateRejected("non_affine_rule", f"rule {rule}")
    if T < 0:
        raise ValueError("negative time")
    p = len(pattern)
    if p <= 0 or N <= 0 or N % p != 0:
        raise CandidateRejected("period_not_divisor", f"N={N} p={p}")
    _a, _b, _c, e = affine_coefficients(rule)
    D = polynomial_terms(rule)
    size = p + 1
    const_col = 1 << p
    rows: List[int] = []
    for out_i in range(p):
        row_mask = 0
        for d in D:
            row_mask ^= 1 << ((out_i - d) % p)
        if e:
            row_mask ^= const_col
        rows.append(row_mask)
    rows.append(const_col)

    def mat_mul(A: Sequence[int], B: Sequence[int]) -> List[int]:
        C = [0] * size
        for r in range(size):
            out = 0
            row = A[r]
            for k in range(size):
                if (row >> k) & 1:
                    out ^= B[k]
            C[r] = out
        return C

    init_vec = const_col
    for j, bit in enumerate(pattern):
        if bit & 1:
            init_vec |= 1 << j
    result_rows = [1 << r for r in range(size)]
    power = list(rows)
    exponent = T
    mults = 0
    bit_ops = 0
    while exponent:
        if exponent & 1:
            result_rows = mat_mul(result_rows, power)
            mults += 1
            bit_ops += size * size
        exponent >>= 1
        if exponent:
            power = mat_mul(power, power)
            mults += 1
            bit_ops += size * size
    final_vec = 0
    for r in range(size):
        if (result_rows[r] & init_vec).bit_count() & 1:
            final_vec |= 1 << r
    bit_ops += size
    output = (final_vec >> (target % p)) & 1
    counters = zero_counters()
    counters["bit_ops"] = bit_ops
    counters["index_ops"] = mults
    counters["matrix_muls"] = mults
    grammar_bits = slp.program_bits()["program_bits"] if slp is not None else p
    algorithm_bits = size * size + 8
    return {
        "algorithm": "periodic_candidate",
        "output": int(output),
        "applicable": True,
        "counters": counters,
        "total_ops": total_ops(counters),
        "memory_bits": _memory_record(grammar_bits, algorithm_bits),
        "period": p,
        "matrix_dimension": size,
        "matrix_multiplications": mults,
        "result_vector": final_vec,
    }


# ---------------------------------------------------------------------------
# Independent scalar carry-DP delta formula
# ---------------------------------------------------------------------------


def _scalar_coefficient(
    D: Sequence[int], T: int, x: int, modulus: Optional[int]
) -> Dict[str, int]:
    D_tuple = tuple(D)
    if modulus is None:
        L = max(T.bit_length(), abs(x).bit_length() + 2, 2) + 3
        x_eff = x
        sign = 1 if x < 0 else 0
        accept_carry = -sign
        ring_scalar = False
    else:
        if modulus <= 0 or (modulus & (modulus - 1)) != 0:
            raise CandidateRejected("dyadic_ring_required", f"N={modulus}")
        H = modulus.bit_length() - 1
        m = len(D_tuple) & 1
        if (T >> H) != 0 and m == 0:
            return {"value": 0, "bit_levels": 0, "state_updates": 0, "shortcut_zero": 1}
        L = H
        x_eff = x % modulus
        accept_carry = None
        ring_scalar = True
    states: Dict[int, int] = {0: 1}
    updates = 0
    for r in range(L):
        tb = (T >> r) & 1
        xb = (x_eff >> r) & 1
        digits = D_tuple if tb else (0,)
        nxt: Dict[int, int] = {}
        for c, v in states.items():
            for d in digits:
                updates += 1
                if ((c + d - xb) & 1) == 0:
                    c2 = (c + d - xb) // 2
                    if c2 in (-1, 0):
                        nxt[c2] = nxt.get(c2, 0) ^ v
        states = {c: v for c, v in nxt.items() if v}
        if not states:
            return {
                "value": 0,
                "bit_levels": r + 1,
                "state_updates": updates,
                "shortcut_zero": 0,
            }
    if ring_scalar:
        value = 0
        for v in states.values():
            value ^= v
    else:
        value = states.get(accept_carry, 0)
    return {
        "value": int(value),
        "bit_levels": L,
        "state_updates": updates,
        "shortcut_zero": 0,
    }


def delta_formula_candidate(
    rule: int,
    T: int,
    target: int,
    model: str = "ring",
    N: Optional[int] = None,
    seed_pos: int = 0,
    slp: Optional[SLP] = None,
) -> Dict[str, Any]:
    if not is_affine_rule(rule):
        raise CandidateRejected("non_affine_rule", f"rule {rule}")
    if model not in ("ring", "infinite"):
        raise CandidateRejected("unsupported_model", model)
    if T < 0:
        raise ValueError("negative time")
    linear_rule = linear_part_rule(rule)
    D = polynomial_terms(linear_rule)
    if model == "ring":
        if N is None:
            raise CandidateRejected("dyadic_ring_required", "missing N")
        x = (target - seed_pos) % N
        coeff = _scalar_coefficient(D, T, x, modulus=N)
    else:
        if N is not None and not (0 <= seed_pos < N):
            raise ValueError("seed outside support")
        x = target - seed_pos
        coeff = _scalar_coefficient(D, T, x, modulus=None)
    affine_const = (
        affine_accumulation(T, D) if affine_coefficients(rule)[3] else 0
    )
    output = int(coeff["value"] ^ affine_const)
    counters = zero_counters()
    counters["bit_ops"] = coeff["bit_levels"] + 1
    counters["index_ops"] = coeff["state_updates"] + coeff["bit_levels"]
    grammar_bits = slp.program_bits()["program_bits"] if slp is not None else 0
    return {
        "algorithm": "delta_formula_candidate",
        "output": output,
        "applicable": True,
        "counters": counters,
        "total_ops": total_ops(counters),
        "memory_bits": _memory_record(grammar_bits, 16),
        "linear_bit": int(coeff["value"]),
        "affine_constant": int(affine_const),
        "bit_levels": coeff["bit_levels"],
        "state_updates": coeff["state_updates"],
        "shortcut_zero": bool(coeff["shortcut_zero"]),
    }


# ---------------------------------------------------------------------------
# Negative controls (false-positive / boundary-bug probes)
# ---------------------------------------------------------------------------


def naive_root_power2_dyadic_screen(slp: SLP) -> bool:
    """Broken screen: accepts a grammar if the root length is a power of two.

    It misses internal non-dyadic splits (e.g., a left-fold grammar of length
    8 has root length 8 but is not canonical dyadic).
    """
    n = slp.length
    return n > 0 and (n & (n - 1)) == 0


def naive_homogeneous_linearity_filter(rule: int) -> bool:
    """Broken affine screen: tests only E=0 homogeneous linearity.

    It classifies the 8 affine-with-offset rules as non-affine.
    """
    return is_affine_rule(rule) and affine_coefficients(rule)[3] == 0


def naive_offset_drop_candidate(
    slp: SLP, rule: int, T: int, target: int, model: str = "ring"
) -> Dict[str, Any]:
    """Broken affine shortcut: discards the affine constant E."""
    if not is_affine_rule(rule):
        raise CandidateRejected("non_affine_rule", f"rule {rule}")
    return terms_candidate(
        slp, linear_part_rule(rule), T, target, model=model
    )


def naive_open_equals_infinite_candidate(
    slp: SLP, rule: int, T: int, target: int
) -> Dict[str, Any]:
    """Broken boundary treatment: answers open-block queries as infinite line."""
    if is_affine_rule(rule) and slp.is_canonical_dyadic():
        return dyadic_candidate(slp, rule, T, target, model="infinite")
    if is_affine_rule(rule):
        return terms_candidate(slp, rule, T, target, model="infinite")
    return cone_candidate(slp, rule, T, target, model="infinite")


def naive_ring_equals_infinite_candidate(
    slp: SLP, rule: int, T: int, target: int
) -> Dict[str, Any]:
    """Broken boundary treatment: answers infinite-line queries as a ring."""
    if is_affine_rule(rule) and slp.is_canonical_dyadic():
        return dyadic_candidate(slp, rule, T, target, model="ring")
    if is_affine_rule(rule):
        return terms_candidate(slp, rule, T, target, model="ring")
    return cone_candidate(slp, rule, T, target, model="ring")
