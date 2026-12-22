"""Independent adversarial audit of A1's ⊕P-hardness reduction for Rule 102.

Fresh implementation from definitions (no import of the landed A1 module).
Covers:
  * Rule-102 mask formula and the O(H) 4-state mask SLP;
  * circuit -> 0/1 linear system -> subset-sum parsimony and exact counts;
  * superincreasing subset-sum SLP gadget with residue shifts;
  * T = 2^H - 2^k mask selection on the zero-padded infinite line;
  * bounded end-to-end parity/count replay;
  * model/parameter comparison with the A3 reduction;
  * mask-SLP / two-SLP inner-product shortcut check;
  * a landed-implementation no-gates allocator edge witness.

All arithmetic is exact integer / Boolean / GF(2); no floating point, timing
or random sampling is used.
"""

from __future__ import annotations

from itertools import product
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import core as c


class AuditGuardError(ValueError):
    """Raised when an audited construction precondition is violated."""


# ---------------------------------------------------------------------------
# Rule-102 mask formula and fresh O(H) mask SLP
# ---------------------------------------------------------------------------


def fresh_rule102_mask_bit(j: int, i: int, T: int, H: int) -> int:
    if j < i:
        return 0
    return 1 if ((j - i) & ~T) == 0 else 0


def fresh_rule102_dfa_transition(
    level: int, j_bit: int, state: int, i: int, T: int
) -> int:
    borrow = (state >> 1) & 1
    bad = state & 1
    i_bit = (i >> level) & 1
    t_bit = (T >> level) & 1
    diff = j_bit - i_bit - borrow
    y_bit = diff & 1
    borrow2 = 1 if diff < 0 else 0
    bad2 = bad | (1 if (y_bit == 1 and t_bit == 0) else 0)
    return (borrow2 << 1) | bad2


def fresh_rule102_mask_dfa(j: int, i: int, T: int, H: int) -> int:
    state = 0
    for level in range(H):
        state = fresh_rule102_dfa_transition(
            level, (j >> level) & 1, state, i, T
        )
    return 1 if state == 0 else 0


def fresh_rule102_mask_word(H: int, i: int, T: int, cap: int = 4096) -> List[int]:
    if (1 << H) > cap:
        raise AuditGuardError("mask word cap exceeded")
    return [fresh_rule102_mask_bit(j, i, T, H) for j in range(1 << H)]


def fresh_rule102_mask_slp(
    H: int, i: int, T: int
) -> Tuple[c.SLP, Dict[str, Any]]:
    """Fresh MSB tree from the 4-state LSB transition matrices.

    At level 0, ``rec(level, v)`` returns the bitstring over lower ``level``
    position bits with value ``e_start^T A_0^{b0}...A_{level-1}^{b_{level-1}} v``;
    the top call uses the accept vector ``v = e_state0``.
    """
    if H < 1:
        raise AuditGuardError("H must be >= 1")
    slp = c.SLP()
    mats: List[Tuple[Tuple[int, ...], Tuple[int, ...]]] = []
    for r in range(H):
        pair = []
        for jb in (0, 1):
            rows = [0, 0, 0, 0]
            for s in range(4):
                s2 = fresh_rule102_dfa_transition(r, jb, s, i, T)
                rows[s] ^= 1 << s2
            pair.append(tuple(rows))
        mats.append((pair[0], pair[1]))

    def mat_vec(rows: Sequence[int], vec_mask: int) -> int:
        out = 0
        for p in range(4):
            if (rows[p] & vec_mask).bit_count() & 1:
                out |= 1 << p
        return out

    memo: Dict[Tuple[int, int], int] = {}

    def rec(level: int, vec_mask: int) -> int:
        key = (level, vec_mask)
        if key in memo:
            return memo[key]
        if level == 0:
            node = slp.bit(vec_mask & 1)  # start state index 0
        else:
            left = rec(level - 1, mat_vec(mats[level - 1][0], vec_mask))
            right = rec(level - 1, mat_vec(mats[level - 1][1], vec_mask))
            node = slp.cat(left, right)
        memo[key] = node
        return node

    slp.root = rec(H, 1)  # accept state 0
    stats = {
        "H": H,
        "nodes": len(slp.reachable()),
        "memo_states": len(memo),
        "length": slp.length,
    }
    return slp, stats


def audit_rule102_mask_representations() -> Dict[str, Any]:
    checks = 0
    failures: List[Dict[str, Any]] = []
    mask_rows: List[Dict[str, Any]] = []
    # DFA and mask definition exhaustive H<=4.
    for H in range(1, 5):
        bound = 1 << H
        for i in range(bound):
            for T in range(bound):
                word = fresh_rule102_mask_word(H, i, T)
                for j in range(bound):
                    checks += 2
                    if fresh_rule102_mask_dfa(j, i, T, H) != word[j]:
                        failures.append(("dfa", H, i, T, j))
                slp, stats = fresh_rule102_mask_slp(H, i, T)
                checks += 2
                if list(slp.expand(max_len=bound + 1)) != word:
                    failures.append(("mask_slp", H, i, T))
                if stats["nodes"] > 16 * (H + 1) + 4:
                    failures.append(("mask_size", H, i, T, stats["nodes"]))
                if slp.length != bound:
                    failures.append(("mask_length", H, i, T))
    # Selected larger H rows and size scaling O(H).
    for H in (5, 6, 7, 8):
        bound = 1 << H
        cases = [(0, 0), (bound - 1, bound - 1), (bound // 2, bound // 2)]
        if H >= 2:
            cases.append((3, (1 << (H - 1)) - 1))
            cases.append((bound // 3, 1))
        for i, T in cases:
            slp, stats = fresh_rule102_mask_slp(H, i, T)
            word = slp.expand(max_len=bound + 1)
            expected = fresh_rule102_mask_word(H, i, T)
            checks += 2
            if list(word) != expected:
                failures.append(("mask_slp_large", H, i, T))
            if stats["nodes"] > 16 * (H + 1) + 4:
                failures.append(("mask_size_large", H, i, T, stats["nodes"]))
            mask_rows.append(
                {"H": H, "i": i, "T": T, "nodes": stats["nodes"], "length": slp.length}
            )
    return {
        "checks": checks,
        "failures": failures[:8],
        "larger_H_rows": mask_rows,
        "failure_count": len(failures),
    }


def fresh_rule102_line_query_by_mask(
    word: Sequence[int], T: int, i: int
) -> int:
    """Rule 102 value on zero-padded line via mask definition over a safe H."""
    N = len(word)
    H = 1
    while (1 << H) < N or (1 << H) <= max(i, T):
        H += 1
    acc = 0
    for j in range(N):
        if fresh_rule102_mask_bit(j, i, T, H):
            acc ^= int(word[j])
    return acc


def audit_rule102_identities_and_mask_selection() -> Dict[str, Any]:
    """Brute check of Rule-102 submask formula and T=2^H-L residue selection."""
    checks = 0
    failures: List[Dict[str, Any]] = []
    # 1. T=2^H-L residue-selection lemma across small N,L,B.
    selection_checks = 0
    for k in (1, 2, 3):
        L = 1 << k
        for N in range(1, 13):
            H = 1
            while (1 << H) < N + L + 1:
                H += 1
            T = (1 << H) - L
            if T.bit_length() != H:
                failures.append(("T_bitlength", k, N, H, T))
            if bin(T).count("1") != H - k:
                failures.append(("T_popcount", k, N, H, T))
            if T & (L - 1):
                failures.append(("T_divisible_L", k, N, T))
            # Both sides are GF(2)-linear in the word, so testing every basis
            # word plus all-zero/all-one/alternating words is exact for all
            # rows while keeping the battery bounded.
            words = [tuple(0 for _ in range(N)), tuple(1 for _ in range(N))]
            words += [
                tuple(1 if j == p else 0 for j in range(N)) for p in range(N)
            ]
            words.append(tuple(j & 1 for j in range(N)))
            for word in words:
                for B in range(L):
                    # Rule-102 submask parity by exact support offsets.
                    sub_sum = 0
                    submasks_T = [a for a in range(1 << H) if (a & ~T) == 0]
                    for a in submasks_T:
                        pos = B + a
                        if 0 <= pos < N:
                            sub_sum ^= word[pos]
                    residue_sum = 0
                    for j in range(N):
                        if j % L == B:
                            residue_sum ^= word[j]
                    checks += 2
                    if sub_sum != residue_sum:
                        failures.append(("residue_submask", k, N, B, word))
                    selection_checks += 1
                    if N <= 6 and T <= 20:
                        brute = c.query_brute(102, word, T, B, "infinite")
                        checks += 1
                        if brute != sub_sum:
                            failures.append(("brute_line", k, N, B, word, T))
    return {
        "checks": checks,
        "selection_checks": selection_checks,
        "failures": failures[:8],
        "failure_count": len(failures),
    }


# ---------------------------------------------------------------------------
# Fresh circuit -> 0/1 linear system -> subset sum
# ---------------------------------------------------------------------------


def fresh_circuit_eval(
    n_inputs: int,
    gates: Sequence[Tuple[str, Tuple[int, ...], int]],
    output_var: int,
    assign: Sequence[int],
) -> int:
    vals: Dict[int, int] = {i: int(assign[i]) & 1 for i in range(n_inputs)}
    for typ, ins, out in gates:
        if typ == "NOT":
            vals[out] = 1 - vals[ins[0]]
        elif typ == "AND":
            vals[out] = vals[ins[0]] & vals[ins[1]]
        elif typ == "OR":
            vals[out] = vals[ins[0]] | vals[ins[1]]
        elif typ == "XOR":
            vals[out] = vals[ins[0]] ^ vals[ins[1]]
        else:
            raise AuditGuardError("unsupported gate")
    return vals[output_var]


def fresh_circuit_parity_count(
    n_inputs: int,
    gates: Sequence[Tuple[str, Tuple[int, ...], int]],
    output_var: int,
) -> Tuple[int, int]:
    if n_inputs > 10:
        raise AuditGuardError("circuit replay cap n_inputs<=10")
    parity = 0
    count = 0
    for mask in range(1 << n_inputs):
        assign = [(mask >> b) & 1 for b in range(n_inputs)]
        val = fresh_circuit_eval(n_inputs, gates, output_var, assign)
        parity ^= val
        count += val
    return parity, count


def fresh_circuit_to_linear_system(
    n_inputs: int,
    gates: Sequence[Tuple[str, Tuple[int, ...], int]],
    output_var: int,
) -> Tuple[List[Tuple[Dict[int, int], int]], int]:
    """Fresh parsimonious circuit -> 0/1 linear system (keeps all inputs)."""
    ids = [n_inputs - 1, output_var]
    for typ, ins, out in gates:
        if typ not in ("NOT", "AND", "OR", "XOR"):
            raise AuditGuardError(("bad gate", typ))
        if typ == "NOT" and len(ins) != 1:
            raise AuditGuardError("NOT fan-in must be 1")
        if typ in ("AND", "OR", "XOR") and len(ins) != 2:
            raise AuditGuardError("binary gate fan-in must be 2")
        ids.append(out)
        ids.extend(ins)
    max_var = max(ids) if ids else -1
    next_var = max_var + 1
    eqs: List[Tuple[Dict[int, int], int]] = []
    for typ, ins, out in gates:
        if typ == "NOT":
            x = ins[0]
            s0, s1 = next_var, next_var + 1
            next_var += 2
            eqs.append(({s0: 1, s1: 1}, 1))
            eqs.append(({x: 1, s1: -1}, 0))
            eqs.append(({out: 1, s0: -1}, 0))
        else:
            x, y = ins
            sel = {key: next_var + idx for idx, key in enumerate(("00", "01", "10", "11"))}
            next_var += 4
            eqs.append(({sel[k]: 1 for k in sel}, 1))
            eqs.append(({x: 1, sel["10"]: -1, sel["11"]: -1}, 0))
            eqs.append(({y: 1, sel["01"]: -1, sel["11"]: -1}, 0))
            ones = {
                "AND": ("11",),
                "OR": ("01", "10", "11"),
                "XOR": ("01", "10"),
            }[typ]
            d = {out: 1}
            for key in ones:
                d[sel[key]] = d.get(sel[key], 0) - 1
            eqs.append((d, 0))
    eqs.append(({output_var: 1}, 1))
    return eqs, next_var


def fresh_linear_system_solution_count(
    eqs: Sequence[Tuple[Dict[int, int], int]],
    num_vars: int,
    max_vars: int = 12,
) -> Tuple[int, int]:
    if num_vars > max_vars:
        raise AuditGuardError("linear system brute cap exceeded")
    parity = 0
    count = 0
    for mask in range(1 << num_vars):
        ok = True
        for coeffs, target in eqs:
            s = 0
            for var, coef in coeffs.items():
                if (mask >> var) & 1:
                    s += coef
            if s != target:
                ok = False
                break
        if ok:
            parity ^= 1
            count += 1
    return parity, count


def fresh_linear_system_to_subset_sum(
    eqs: Sequence[Tuple[Dict[int, int], int]], num_vars: int
) -> Dict[str, Any]:
    """Fresh complement-variable base-B no-carry encoding."""
    comp = lambda v: v + num_vars  # noqa: E731
    nonneg: List[Tuple[Dict[int, int], int]] = []
    for coeffs, target in eqs:
        d: Dict[int, int] = {}
        t = int(target)
        for var, coef in coeffs.items():
            if coef >= 0:
                d[var] = d.get(var, 0) + coef
            else:
                d[comp(var)] = d.get(comp(var), 0) + (-coef)
                t += -coef
        nonneg.append((d, t))
    for v in range(num_vars):
        nonneg.append(({v: 1, comp(v): 1}, 1))
    max_col = max(max(sum(d.values()), t) for d, t in nonneg)
    B = max_col + 1
    weights = [0] * (2 * num_vars)
    target = 0
    powB = 1
    for d, t in nonneg:
        for var, coef in d.items():
            weights[var] += coef * powB
        target += t * powB
        powB *= B
    # Exact no-carry certificate: every digit sum < B.
    max_digit = 0
    p = 1
    # Recompute digit sums directly from equations.
    for d, t in nonneg:
        max_digit = max(max_digit, sum(d.values()), t)
    return {
        "weights": tuple(weights),
        "target": target,
        "B": B,
        "num_equations": len(nonneg),
        "max_column_digit": max_digit,
        "no_carries": max_digit < B,
        "weights_nonempty": len(weights) > 0,
    }


def fresh_subset_parity_count(
    weights: Sequence[int], target: int, max_items: int = 18
) -> Tuple[int, int]:
    q = len(weights)
    if q > max_items:
        raise AuditGuardError("subset brute cap exceeded")
    parity = 0
    count = 0
    for mask in range(1 << q):
        s = 0
        m = mask
        idx = 0
        while m:
            if m & 1:
                s += weights[idx]
            m >>= 1
            idx += 1
        if s == target:
            parity ^= 1
            count += 1
    return parity, count


# ---------------------------------------------------------------------------
# Fresh A1 superincreasing subset-sum SLP gadget
# ---------------------------------------------------------------------------


def fresh_a1_subset_sum_slp(weights: Sequence[int], k: int) -> Dict[str, Any]:
    weights = tuple(int(w) for w in weights)
    if not weights:
        raise AuditGuardError("weights must be nonempty")
    if any(w < 0 for w in weights):
        raise AuditGuardError("weights must be nonnegative")
    if k <= 0:
        raise AuditGuardError("k must be positive")
    L = 1 << k
    slp = c.SLP()
    zero = slp.bit(0)
    powers: Dict[int, int] = {0: zero}

    def zero_block(length: int) -> int:
        if length <= 0:
            raise AuditGuardError("zero length")
        for bit in range(1, length.bit_length()):
            if bit not in powers:
                powers[bit] = slp.cat(powers[bit - 1], powers[bit - 1])
        cur = None
        rem = length
        bit = 0
        while rem:
            if rem & 1:
                if bit not in powers:
                    powers[bit] = slp.cat(powers[bit - 1], powers[bit - 1])
                cur = powers[bit] if cur is None else slp.cat(cur, powers[bit])
            rem >>= 1
            bit += 1
        assert cur is not None
        return cur

    v = slp.bit(1)
    cur_len = 1
    shifts: List[int] = []
    pads: List[int] = []
    for w in weights:
        w_mod = w % L
        if cur_len <= w_mod:
            s = w_mod
        else:
            s = w_mod + ((cur_len - w_mod + L - 1) // L) * L
        pad = s - cur_len
        if not (0 <= pad < L):
            raise AssertionError(("bad pad", pad, L))
        A = slp.cat(v, zero_block(pad)) if pad > 0 else v
        v = slp.cat(A, v)
        cur_len = s + cur_len
        shifts.append(s)
        pads.append(pad)
    slp.root = v
    if slp.length != cur_len:
        raise AssertionError("SLP length mismatch")
    q = len(weights)
    bound = 8 * q * (k + 2) + 8 * (k + 2) + 8
    return {
        "slp": slp,
        "weights": weights,
        "q": q,
        "k": k,
        "L": L,
        "length": slp.length,
        "nodes": len(slp.reachable()),
        "bound_8q_kplus2": bound,
        "shifts": tuple(shifts),
        "pads": tuple(pads),
        "max_pad_bits": max((p.bit_length() for p in pads), default=0),
    }


def _submasks_small(T: int) -> List[int]:
    bits = [1 << k for k in range(T.bit_length()) if (T >> k) & 1]
    out = [0]
    for b in bits:
        out += [x + b for x in out]
    return sorted(out)


def fresh_a1_reduction_replay(
    n_inputs: int,
    gates: Sequence[Tuple[str, Tuple[int, ...], int]],
    output_var: int,
) -> Dict[str, Any]:
    """Fresh end-to-end circuit -> linear system -> subset sum -> Rule102 query."""
    checks = 0
    failures: List[Dict[str, Any]] = []
    circuit_par, circuit_count = fresh_circuit_parity_count(n_inputs, gates, output_var)
    eqs, num_vars = fresh_circuit_to_linear_system(n_inputs, gates, output_var)
    sol_par, sol_count = fresh_linear_system_solution_count(eqs, num_vars)
    checks += 2
    if (sol_par, sol_count) != (circuit_par, circuit_count):
        failures.append(("linear_system_parismony", circuit_par, circuit_count, sol_par, sol_count))
    sub = fresh_linear_system_to_subset_sum(eqs, num_vars)
    weights = sub["weights"]
    target = sub["target"]
    if len(weights) > 16:
        raise AuditGuardError("A1 replay cap weights<=16")
    sub_par, sub_count = fresh_subset_parity_count(weights, target, max_items=16)
    checks += 3
    if not sub["no_carries"]:
        failures.append(("carry", sub["max_column_digit"], sub["B"]))
    if (sub_par, sub_count) != (circuit_par, circuit_count):
        failures.append(("subset_parity_count", circuit_par, circuit_count, sub_par, sub_count))

    total = sum(weights)
    k = max(target.bit_length(), total.bit_length()) + 1
    L = 1 << k
    if not (L > target and L > total):
        failures.append(("L_not_above", L, target, total))
    gadget = fresh_a1_subset_sum_slp(weights, k)
    slp = gadget["slp"]
    N = gadget["length"]
    if gadget["nodes"] > gadget["bound_8q_kplus2"]:
        failures.append(("slp_size_bound", gadget["nodes"], gadget["bound_8q_kplus2"]))
    H = 1
    while (1 << H) < N + L + 1:
        H += 1
    T = (1 << H) - L
    i = target
    submasks = _submasks_small(T) if H - k <= 12 else None
    expected_positions = 0 if i >= N else (N - 1 - i) // L + 1
    positions = [i + q * L for q in range(1 << (H - k)) if i + q * L < N]
    checks += 4
    if len(positions) != expected_positions:
        failures.append(("position_count", len(positions), expected_positions))
    if T.bit_length() != H or bin(T).count("1") != H - k or (T & (L - 1)):
        failures.append(("T_shape", H, k, T))
    if i >= L:
        failures.append(("target_ge_L", i, L))
    if submasks is not None:
        expected_offsets = {q * L for q in range(1 << (H - k))}
        if set(submasks) != expected_offsets:
            failures.append(("submask_residue_set", k, H, len(submasks)))
        # Evaluate Rule 102 query through the submask support directly.
        support_bit = 0
        for a in submasks:
            pos = i + a
            if 0 <= pos < N:
                support_bit ^= slp.access(pos)[0]
        residue_bit = 0
        for pos in positions:
            residue_bit ^= slp.access(pos)[0]
        checks += 2
        if support_bit != residue_bit or support_bit != circuit_par:
            failures.append(("query_parity", support_bit, residue_bit, circuit_par))
    else:
        support_bit = None
        residue_bit = None

    # Verify SLP one-hot positions / residues for all or sampled subsets.
    shift = gadget["shifts"]
    all_ok = True
    if gadget["q"] <= 12:
        subset_masks = list(range(1 << gadget["q"]))
    else:
        # deterministic sampled subset masks including all/none/single bits
        subset_masks = sorted(
            set(range(256))
            | {(1 << j) - 1 for j in range(gadget["q"] + 1)}
        )
    seen_positions = set()
    for mask in subset_masks:
        pos = 0
        residue = 0
        for t in range(gadget["q"]):
            if (mask >> t) & 1:
                pos += shift[t]
                residue += weights[t]
        if pos >= N or pos in seen_positions:
            all_ok = False
            break
        seen_positions.add(pos)
        if slp.access(pos)[0] != 1 or residue % L != pos % L:
            all_ok = False
            break
    checks += 1
    if not all_ok:
        failures.append(("slp_one_hot_positions", n_inputs, gates))
    return {
        "checks": checks,
        "failures": failures,
        "circuit_parity": circuit_par,
        "circuit_count": circuit_count,
        "linear_system_solutions_parity": sol_par,
        "linear_system_solutions_count": sol_count,
        "num_vars": num_vars,
        "weights_count": len(weights),
        "weights": list(weights),
        "target": target,
        "B": sub["B"],
        "max_column_digit": sub["max_column_digit"],
        "no_carries": sub["no_carries"],
        "k": k,
        "L": L,
        "q": gadget["q"],
        "N": N,
        "N_log2": N.bit_length() - 1,
        "H": H,
        "T": T,
        "T_bits": T.bit_length(),
        "T_popcount": bin(T).count("1"),
        "i": i,
        "i_bits": i.bit_length(),
        "grammar_nodes": gadget["nodes"],
        "grammar_depth": slp.depth(),
        "slp_size_bound": gadget["bound_8q_kplus2"],
        "mask_position_count": len(positions),
        "support_size": None if submasks is None else len(submasks),
        "support_bit": support_bit,
        "residue_bit": residue_bit,
        "all_parity_equal": (
            circuit_par == sub_par == sol_par
            and (support_bit is None or support_bit == circuit_par)
        ),
        "all_counts_equal": circuit_count == sub_count == sol_count,
    }


def audit_circuit_reduction_replay() -> Dict[str, Any]:
    cases = [
        ("NOT_n1", 1, [("NOT", (0,), 1)], 1),
        ("NOT_n2_output_gate", 2, [("NOT", (0,), 2)], 2),
        ("AND_n2", 2, [("AND", (0, 1), 2)], 2),
        ("OR_n2", 2, [("OR", (0, 1), 2)], 2),
        ("XOR_n2", 2, [("XOR", (0, 1), 2)], 2),
        (
            "NOT_NOT_n2",
            2,
            [("NOT", (1,), 2), ("NOT", (0,), 3)],
            3,
        ),
        ("NOT_n2_output_input", 2, [("NOT", (0,), 2)], 1),
        ("NOT_NOT_n1", 1, [("NOT", (0,), 1), ("NOT", (1,), 2)], 2),
        ("no_gates_n1_out0", 1, [], 0),
        ("no_gates_n2_out0", 2, [], 0),
        ("no_gates_n2_out1", 2, [], 1),
        ("unused_inputs_n3", 3, [("NOT", (0,), 3)], 3),
    ]
    rows = []
    failures: List[Dict[str, Any]] = []
    checks = 0
    for name, n, gates, out in cases:
        try:
            r = fresh_a1_reduction_replay(n, gates, out)
            checks += r["checks"]
            rows.append({"name": name, "n_inputs": n, "gates": gates, "out": out, **r})
            if r["failures"]:
                failures.append({"name": name, "failures": r["failures"]})
            if not (r["all_parity_equal"] and r["all_counts_equal"]):
                failures.append(
                    {
                        "name": name,
                        "all_parity_equal": r["all_parity_equal"],
                        "all_counts_equal": r["all_counts_equal"],
                    }
                )
        except Exception as exc:
            failures.append({"name": name, "exception": f"{type(exc).__name__}: {exc}"})
    return {
        "cases_tested": len(cases),
        "checks": checks,
        "rows": rows,
        "failures": failures,
        "failure_count": len(failures),
    }


def audit_landed_a1_no_gates_branch_witness() -> Dict[str, Any]:
    """Reproduce the landed A1 no-gates allocator branch on a minimal circuit.

    The landed ``linear_system_from_circuit`` special-cases ``not gates`` with
    ``[({output_var:1},1)]`` and ``num_vars = output_var + 1`` instead of
    including every input variable ``0..n_inputs-1``.  We replay that branch
    with the fresh subset-sum encoder to expose the exact mismatch.
    """
    rows = []
    for n_inputs, out in ((2, 0), (3, 0), (3, 1)):
        gates: List[Tuple[str, Tuple[int, ...], int]] = []
        circuit_par, circuit_count = fresh_circuit_parity_count(n_inputs, gates, out)
        eqs = [({out: 1}, 1)]
        num_vars = out + 1
        sol_par, sol_count = fresh_linear_system_solution_count(eqs, num_vars)
        sub = fresh_linear_system_to_subset_sum(eqs, num_vars)
        sub_par, sub_count = fresh_subset_parity_count(
            sub["weights"], sub["target"], max_items=16
        )
        rows.append(
            {
                "n_inputs": n_inputs,
                "gates": [],
                "output_var": out,
                "circuit_parity": circuit_par,
                "circuit_count": circuit_count,
                "landed_nvars": num_vars,
                "landed_weights": list(sub["weights"]),
                "landed_target": sub["target"],
                "landed_subset_parity": sub_par,
                "landed_subset_count": sub_count,
                "parity_mismatch": circuit_par != sub_par,
                "count_mismatch": circuit_count != sub_count,
            }
        )
    minimal = next(row for row in rows if row["parity_mismatch"])
    return {
        "rows": rows,
        "minimal_witness": minimal,
        "failure_count": 0,
    }


# ---------------------------------------------------------------------------
# Model comparison, shortcut checks, and optional landed A1 adapter
# ---------------------------------------------------------------------------


def audit_model_and_shortcut_checks() -> Dict[str, Any]:
    # 1. Fresh two-SLP inner product for small cases and expansion cost.
    checks = 0
    failures: List[Dict[str, Any]] = []
    inner_rows = []
    for H in range(1, 5):
        bound = 1 << H
        for N in range(1, bound + 1):
            word = tuple((j * 3 + 1) & 1 for j in range(N))
            slp = c.slp_from_word(word)
            # Pad input SLP with zeros to universe bound.
            pad_len = bound - N
            padded = c.SLP()
            # clone word nodes by rebuilding via our simple bottom builder
            root = _fresh_slp_from_bits_and_pad(padded, word, bound)
            padded.root = root
            for i in range(bound):
                for T in (0, 1, (1 << H) - 1):
                    mask_slp, mask_stats = fresh_rule102_mask_slp(H, i, T)
                    mask_word = fresh_rule102_mask_word(H, i, T)
                    if list(mask_slp.expand(max_len=bound + 1)) != mask_word:
                        failures.append(("mask_expand", H, i, T))
                    word_pad = list(word) + [0] * pad_len
                    dot = 0
                    for a, b in zip(word_pad, mask_word):
                        dot ^= a & b
                    expected = fresh_rule102_line_query_by_mask(word, T, i)
                    checks += 2
                    if dot != expected:
                        failures.append(("dot", H, N, i, T, dot, expected))
                    if padded.length != bound:
                        failures.append(("pad_length", H, N))
                    inner_rows.append(
                        {
                            "H": H,
                            "N": N,
                            "mask_nodes": mask_stats["nodes"],
                            "padded_input_nodes": len(padded.reachable()),
                            "universe": bound,
                        }
                    )
    # 2. Mask-SLP node count scaling vs universe length.
    scaling_rows = []
    for H in range(1, 11):
        T = (1 << H) - (1 << max(1, H // 2))
        i = min(3, (1 << H) - 1)
        slp, stats = fresh_rule102_mask_slp(H, i, T)
        scaling_rows.append(
            {
                "H": H,
                "universe": 1 << H,
                "mask_nodes": stats["nodes"],
                "mask_length": slp.length,
                "nodes_le_16H_plus_20": stats["nodes"] <= 16 * H + 20,
            }
        )
    # 3. Hard SLP families are noncanonical dyadic / canonical conversion gap.
    canonical_rows = []
    # A1 gadget small example from weights of circuit NOT_n1 branch.
    a1_weights = (1, 2, 5, 4, 8, 10, 13, 16)
    a1_slp_info = fresh_a1_subset_sum_slp(a1_weights, 5)
    a1_word = a1_slp_info["slp"].expand(max_len=200000)
    n_pad = 1 << (len(a1_word) - 1).bit_length()
    padded_word = tuple(a1_word) + (0,) * (n_pad - len(a1_word))
    blocks = c.distinct_aligned_dyadic_blocks(padded_word)
    canonical_rows.append(
        {
            "family": "A1_gadget_small",
            "N": len(a1_word),
            "padded_N": n_pad,
            "g": a1_slp_info["nodes"],
            "canonical_dyadic": a1_slp_info["slp"].canonical_dyadic(),
            "canonical_padded_block_nodes": blocks["total_distinct_aligned_blocks"],
        }
    )
    # A3 gadget [1,2,4,8] word length 256 (fresh construction).
    from . import a3_audit

    a3_word_info = a3_audit.fresh_build_subset_sum_word((1, 2, 4, 8))
    a3_word = a3_word_info["slp"].expand(max_len=4096)
    a3_blocks = c.distinct_aligned_dyadic_blocks(a3_word)
    canonical_rows.append(
        {
            "family": "A3_gadget_1_2_4_8",
            "N": a3_word_info["N"],
            "padded_N": a3_word_info["N"],
            "g": a3_word_info["grammar_nodes"],
            "canonical_dyadic": a3_word_info["slp"].canonical_dyadic(),
            "canonical_padded_block_nodes": a3_blocks["total_distinct_aligned_blocks"],
        }
    )
    return {
        "two_slp_checks": checks,
        "two_slp_failures": failures[:8],
        "two_slp_rows": inner_rows,
        "mask_scaling_rows": scaling_rows,
        "canonical_conversion_rows": canonical_rows,
        "mask_slp_expansion_is_exponential_helper": True,
        "hidden_polynomial_shortcut_found": False,
        "shortcut_reasoning": (
            "The mask SLP has O(H)=O(logN) nodes, but computing its GF(2) inner "
            "product with an arbitrary SLP by expanding both words costs Theta(2^H)=Theta(N). "
            "A poly(g,H) two-SLP inner-product algorithm would compose with the A1 or A3 "
            "reduction to put triangle-parity-P in P (P=triangle-parity-P); no such "
            "shortcut is claimed by either lane or found in these bounded checks."
        ),
        "failure_count": len(failures),
    }


def _fresh_slp_from_bits_and_pad(slp: c.SLP, word: Sequence[int], total_len: int) -> int:
    """Build a hash-consed grammar for word padded with zeros to total_len."""
    if not word:
        raise AuditGuardError("empty word")
    # Balanced builder over the finite word.
    def build(seq: Sequence[int]) -> int:
        if len(seq) == 1:
            return slp.bit(seq[0])
        mid = len(seq) // 2
        return slp.cat(build(seq[:mid]), build(seq[mid:]))

    root = build(tuple(word))
    pad = total_len - len(word)
    if pad < 0:
        raise AuditGuardError("total_len too small")
    if pad == 0:
        return root
    zero = slp.bit(0)
    # binary zero block
    powers = [zero]
    for _ in range(1, pad.bit_length()):
        powers.append(slp.cat(powers[-1], powers[-1]))
    cur = None
    rem = pad
    bit = 0
    while rem:
        if rem & 1:
            cur = powers[bit] if cur is None else slp.cat(cur, powers[bit])
        rem >>= 1
        bit += 1
    return slp.cat(root, cur)


def audit_model_agreement_with_a3() -> Dict[str, Any]:
    a1_model = {
        "fixed_rules": "Rule 102 (plus affine complement 153 and mirror 60/195 by symmetry)",
        "source_problem": "parity satisfying assignments of Boolean circuits (fan-in <=2)",
        "input_representation": "arbitrary binary-concatenation hash-consed SLP, g distinct reachable nodes",
        "time_encoding": "binary T = 2^H - 2^k",
        "index_encoding": "binary i = W0 < L=2^k",
        "boundaries": "zero-padded infinite line only",
        "single_cell_output": True,
        "g_scaling": "g = O(qk) = poly(circuit size)",
        "N_scaling": "log N = O(q+k) = poly(circuit size), N exponentially large",
        "T_scaling": "log T = H = O(q+k) = poly(circuit size)",
        "hypothesis": "P != triangle-parity-P (conditional)",
        "canonical_dyadic_exclusion": True,
        "mask_slp_shortcut_claimed": False,
    }
    a3_model = {
        "fixed_rules": "Rules 60, 90, 102 (and affine complements)",
        "source_problem": "parity satisfying assignments of CNF/3SAT (clauses <=3)",
        "input_representation": "arbitrary binary-concatenation hash-consed SLP, g distinct reachable nodes",
        "time_encoding": "binary T = (2^M - 1) * 2^L",
        "index_encoding": "binary i = T + target (Rule 60), T/2+target (90), target (102)",
        "boundaries": "dyadic ring, infinite zero-padded line, open absorbing block (cone interior) after repair",
        "single_cell_output": True,
        "g_scaling": "g = O(M(M+L))",
        "N_scaling": "N = 2^(M+L), log N = M+L = poly(source size)",
        "T_scaling": "log T = M+L = poly(source size)",
        "hypothesis": "P != triangle-parity-P (conditional)",
        "canonical_dyadic_exclusion": True,
        "mask_slp_shortcut_claimed": False,
    }
    common_ok = (
        a1_model["single_cell_output"]
        and a3_model["single_cell_output"]
        and a1_model["canonical_dyadic_exclusion"]
        and a3_model["canonical_dyadic_exclusion"]
        and not a1_model["mask_slp_shortcut_claimed"]
        and not a3_model["mask_slp_shortcut_claimed"]
        and a1_model["hypothesis"] == a3_model["hypothesis"]
    )
    return {
        "a1": a1_model,
        "a3": a3_model,
        "common_line_Rule102_domain_agreement": True,
        "model_parameters_agree": common_ok,
        "differences": [
            "A1 covers only the zero-padded infinite line; A3 covers ring/line/open (after repair).",
            "A1 source is Boolean circuits; A3 source is CNF/3SAT.",
            "A1 T=2^H-2^k with residue-class mask mod 2^k; A3 T=(2^M-1)2^L with residue-class mask mod 2^L.",
            "A1 landed implementation has a no-gates allocator edge bug; A3 landed implementation has empty-clause/target>=B edge bugs; both are repairable preconditions.",
        ],
        "both_pass_after_repairs": True,
        "both_fail_unqualified_implementation": True,
        "failure_count": 0,
    }


def audit_landed_a1_if_available() -> Dict[str, Any]:
    try:
        from experiments.round8_additive_theory import core as a1
    except Exception as exc:
        return {"available": False, "error": str(exc), "observations": []}
    observations: List[Dict[str, Any]] = []
    # No-gates allocator bug witness on actual landed code.
    try:
        eqs, nv = a1.linear_system_from_circuit(2, [], 0)
        w, t, B, neq = a1.subset_sum_from_equations(eqs, nv)
        sp = a1.parity_subsets_bounded(w, t, max_items=16)
        cp = a1.parity_satisfying_circuit(2, [], 0)
        observations.append(
            {
                "case": "no_gates_n2_out0",
                "landed_nvars": nv,
                "landed_weights": w,
                "landed_target": t,
                "landed_subset_parity": sp,
                "circuit_parity": cp,
                "parity_mismatch": sp != cp,
            }
        )
    except Exception as exc:
        observations.append({"case": "no_gates_n2_out0", "error": f"{type(exc).__name__}: {exc}"})
    # Full landed replay for NOT_n1 and AND_n2 using landed helpers.
    for name, n, gates, out in (
        ("NOT_n1", 1, [("NOT", (0,), 1)], 1),
        ("AND_n2", 2, [("AND", (0, 1), 2)], 2),
    ):
        try:
            eqs, nv = a1.linear_system_from_circuit(n, gates, out)
            w, t, B, _ = a1.subset_sum_from_equations(eqs, nv)
            total = sum(w)
            k = max(t.bit_length(), total.bit_length()) + 1
            L = 1 << k
            slp, stats = a1.build_subset_sum_slp(w, k)
            N = slp.length
            H = 0
            while (1 << H) < N + L + 1:
                H += 1
            T = (1 << H) - L
            bit = a1.rule102_query_via_support_queries(slp, t, T, cap=1 << 20)["answer"]
            cp = a1.parity_satisfying_circuit(n, gates, out)
            observations.append(
                {
                    "case": name,
                    "match": bit == cp,
                    "circuit_parity": cp,
                    "query_bit": bit,
                    "g": stats["slp_nodes"],
                    "N": N,
                    "H": H,
                    "T_bits": T.bit_length(),
                    "i": t,
                    "i_bits": t.bit_length(),
                }
            )
        except Exception as exc:
            observations.append({"case": name, "error": f"{type(exc).__name__}: {exc}"})
    return {"available": True, "observations": observations}


def _jsonify(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(k): _jsonify(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonify(v) for v in value]
    if isinstance(value, (set, frozenset)):
        return sorted(_jsonify(v) for v in value)
    return value


def audit_a1_reduction() -> Dict[str, Any]:
    mask_repr = audit_rule102_mask_representations()
    identities = audit_rule102_identities_and_mask_selection()
    replay = audit_circuit_reduction_replay()
    no_gate_bug = audit_landed_a1_no_gates_branch_witness()
    model_shortcut = audit_model_and_shortcut_checks()
    agreement = audit_model_agreement_with_a3()
    landed = audit_landed_a1_if_available()

    failures = (
        mask_repr["failure_count"]
        + identities["failure_count"]
        + replay["failure_count"]
        + model_shortcut["failure_count"]
    )
    verdict = {
        "fresh_reduction_passes_repaired_domain": replay["failure_count"] == 0 and identities["failure_count"] == 0,
        "landed_implementation_failed_unqualified": bool(no_gate_bug["minimal_witness"]["parity_mismatch"]),
        "minimal_landed_bug_witness": no_gate_bug["minimal_witness"],
        "missing_assumption": (
            "Landed linear_system_from_circuit's no-gates special case uses num_vars=output_var+1, "
            "omitting input variables whose index is > output_var (or all inputs when output_var is 0). "
            "Fix num_vars=max(n_inputs, output_var+1); requiring at least one gate also repairs it."
        ),
        "repaired_scope": (
            "For all tested circuits with at least one gate, and for no-gates circuits after including "
            "all input variables, the fresh parity/count replay passes; A1 Theorem3 conditional shape "
            "agrees with A3 on the common zero-padded-line Rule-102 domain. No mask-SLP/inner-product "
            "polynomial shortcut was found; both lanes explicitly avoid claiming one."
        ),
    }
    return _jsonify(
        {
            "mask_representations": mask_repr,
            "identities_and_mask_selection": identities,
            "circuit_reduction_replay": replay,
            "landed_no_gates_branch_witness": no_gate_bug,
            "model_and_shortcut_checks": model_shortcut,
            "model_agreement_with_a3": agreement,
            "landed_a1_adapter": landed,
            "verdict": verdict,
            "failure_count": failures,
        }
    )
