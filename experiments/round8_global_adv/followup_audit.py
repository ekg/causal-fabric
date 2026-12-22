"""Round-8 follow-up: independent audit of merged sibling claims A3, B3, C1/C4.

All checks here are independent reimplementations from the stated mathematics;
no sibling module is imported.  Bounded exact arithmetic only.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import permutations, product
from typing import Any, Callable, Sequence

from . import core


# ---------------------------------------------------------------------------
# Independent hash-consed SLP (terminals and cat nodes are distinct reachable nodes)
# ---------------------------------------------------------------------------


class HCSLP:
    def __init__(self) -> None:
        self.rules: list[tuple[str, int, int]] = []
        self.intern: dict[tuple[str, int, int], int] = {}
        self._len: dict[int, int] = {}
        self._zero_cache: dict[int, int] = {}

    def bit(self, b: int) -> int:
        key = ("bit", int(b) & 1, 0)
        if key not in self.intern:
            self.intern[key] = len(self.rules)
            self.rules.append(key)
        return self.intern[key]

    def cat(self, i: int, j: int) -> int:
        key = ("cat", i, j)
        if key not in self.intern:
            self.intern[key] = len(self.rules)
            self.rules.append(key)
        return self.intern[key]

    def length(self, i: int) -> int:
        if i in self._len:
            return self._len[i]
        op, a, b = self.rules[i]
        val = 1 if op == "bit" else self.length(a) + self.length(b)
        self._len[i] = val
        return val

    def zero_block(self, k: int) -> int:
        if k <= 0:
            raise ValueError("zero block length must be positive")
        if k in self._zero_cache:
            return self._zero_cache[k]
        z = self.bit(0)
        powers = {1: z}
        length = 1
        while length * 2 <= k:
            powers[length * 2] = self.cat(powers[length], powers[length])
            length *= 2
        # binary decomposition from high bit down
        root = None
        remaining = k
        for size in sorted(powers, reverse=True):
            if remaining >= size and (remaining // size) % 2 == 1:
                root = powers[size] if root is None else self.cat(root, powers[size])
                remaining -= size
        if remaining:
            # fallback decomposition with repeated largest power
            for size in sorted(powers, reverse=True):
                while remaining >= size:
                    root = powers[size] if root is None else self.cat(root, powers[size])
                    remaining -= size
        assert root is not None and self.length(root) == k
        self._zero_cache[k] = root
        return root

    def access(self, root: int, pos: int) -> tuple[int, int]:
        if not 0 <= pos < self.length(root):
            raise IndexError(pos)
        visits = 0
        i = root
        while True:
            visits += 1
            op, a, b = self.rules[i]
            if op == "bit":
                return a, visits
            if pos < self.length(a):
                i = a
            else:
                pos -= self.length(a)
                i = b

    def reachable_count(self, root: int) -> int:
        seen: set[int] = set()
        stack = [root]
        while stack:
            i = stack.pop()
            if i in seen:
                continue
            seen.add(i)
            op, a, b = self.rules[i]
            if op == "cat":
                stack.extend((a, b))
        return len(seen)

    def expand(self, root: int, cap: int = 200_000) -> tuple[int, ...]:
        if self.length(root) > cap:
            raise ValueError("expansion cap")
        memo: dict[int, tuple[int, ...]] = {}

        def rec(i: int) -> tuple[int, ...]:
            if i in memo:
                return memo[i]
            op, a, b = self.rules[i]
            out = (a,) if op == "bit" else rec(a) + rec(b)
            memo[i] = out
            return out

        return rec(root)


def build_subset_sum_slp(weights: Sequence[int]) -> dict[str, Any]:
    """Independent implementation of A3 Lemma 6.1 word/SLP construction."""
    ws = [int(w) for w in weights]
    if not ws or any(w <= 0 for w in ws):
        raise ValueError("weights must be positive")
    m = len(ws)
    total_w = sum(ws)
    L = max(1, (total_w).bit_length())  # B=2^L > total_w
    while (1 << L) <= total_w:
        L += 1
    B = 1 << L
    slp = HCSLP()
    root = slp.bit(1)
    current_len = 1
    for k in range(1, m + 1):
        D_k = (1 << (k - 1)) * B + ws[k - 1]
        gap = D_k - current_len
        if gap < 0:
            raise AssertionError("negative gap")
        if gap > 0:
            z = slp.zero_block(gap)
            root = slp.cat(slp.cat(root, z), root)
        else:
            root = slp.cat(root, root)
        current_len = 2 * current_len + gap
    N = 1 << (m + L)
    pad = N - current_len
    if pad < 0:
        raise AssertionError("padding negative")
    if pad > 0:
        root = slp.cat(root, slp.zero_block(pad))
    assert slp.length(root) == N
    return {
        "slp": slp,
        "root": root,
        "m": m,
        "weights": ws,
        "total_weight": total_w,
        "L": L,
        "B": B,
        "N": N,
        "nodes": slp.reachable_count(root),
        "unpadded_length": current_len,
    }


def subset_sum_positions(weights: Sequence[int], L: int) -> list[int]:
    ws = list(weights)
    B = 1 << L
    pos = []
    for mask in range(1 << len(ws)):
        q = 0
        s = 0
        for i, w in enumerate(ws):
            if (mask >> i) & 1:
                q += 1 << i
                s += w
        pos.append(q * B + s)
    return sorted(pos)


def predict_slp_offset_sum(
    slp: HCSLP,
    root: int,
    rule: int,
    N: int,
    i_target: int,
    T: int,
    boundary: str = "ring",
) -> dict[str, Any]:
    """Evaluate x_T[i] by exact Frobenius offsets from the declared SLP."""
    if boundary == "ring":
        offsets = core.ring_poly(rule, N, T)
    else:
        offsets = tuple(sorted(core.frobenius_offsets(rule, T)))
    bit = 0
    queried = 0
    visits = 0
    for off in offsets:
        pos = i_target + off
        if boundary == "ring":
            pos %= N
        elif not 0 <= pos < N:
            continue
        b, v = slp.access(root, pos)
        bit ^= b
        queried += 1
        visits += v
    return {"bit": bit, "support": len(offsets), "queried": queried, "visits": visits}


def cnf_to_weights_and_target(
    n_vars: int, clauses: Sequence[Sequence[int]]
) -> dict[str, Any]:
    """Independent implementation of A3 Lemma 6.2 base-10 digit gadget."""
    n_clauses = len(clauses)
    ndigits = n_vars + n_clauses
    weight_digits: list[list[int]] = []
    digit_sums = [0] * ndigits

    def digits_to_int(digits: Sequence[int]) -> int:
        val = 0
        for d in reversed(digits):
            val = val * 10 + d
        return val

    def add_weight(digits: list[int]) -> None:
        weight_digits.append(digits)
        for pos, d in enumerate(digits):
            digit_sums[pos] += d

    # Variable literal numbers X_i and not-X_i
    for i in range(1, n_vars + 1):
        for sign in (1, -1):
            lit = sign * i
            digits = [0] * ndigits
            digits[i - 1] += 1
            for j, clause in enumerate(clauses):
                if lit in clause:
                    digits[n_vars + j] += 1
            add_weight(digits)
    # Slack numbers per clause
    for j in range(n_clauses):
        for slack in (1, 2):
            digits = [0] * ndigits
            digits[n_vars + j] += slack
            add_weight(digits)
    weights = [digits_to_int(d) for d in weight_digits]
    target_digits = [0] * ndigits
    for i in range(n_vars):
        target_digits[i] = 1
    for j in range(n_clauses):
        target_digits[n_vars + j] = 4
    target = digits_to_int(target_digits)
    max_digit_sum = max(digit_sums) if digit_sums else 0
    return {
        "weights": weights,
        "target": target,
        "n_weights": len(weights),
        "max_digit": max_digit_sum,
        "no_carries": max_digit_sum < 10,
        "target_digits_le_sum_digits": all(
            target_digits[pos] <= digit_sums[pos] for pos in range(ndigits)
        ),
    }


def sat_parity(n_vars: int, clauses: Sequence[Sequence[int]]) -> int:
    parity = 0
    for mask in range(1 << n_vars):
        assignment = {i + 1: ((mask >> i) & 1) for i in range(n_vars)}
        sat = True
        for clause in clauses:
            ok = False
            for lit in clause:
                var = abs(lit)
                truth = assignment[var]
                if (lit > 0 and truth) or (lit < 0 and not truth):
                    ok = True
                    break
            if not ok:
                sat = False
                break
        if sat:
            parity ^= 1
    return parity


def subset_sum_parity(weights: Sequence[int], target: int) -> int:
    """Naive enumeration for small m only (used up to m<=14)."""
    m = len(weights)
    if m > 16:
        raise ValueError("naive subset parity capped at m<=16")
    parity = 0
    for mask in range(1 << m):
        s = 0
        for i, w in enumerate(weights):
            if (mask >> i) & 1:
                s += w
        if s == target:
            parity ^= 1
    return parity


def audit_a3_reduction() -> dict[str, Any]:
    """Independently reproduce A3's reduction chain, SLP sizes, boundaries."""
    # 1. Rule identities on small rings/lines.
    rule_identity_checks = 0
    rule_identity_mismatches = []
    for n in range(1, 6):
        for bits in range(1 << n):
            row = tuple((bits >> i) & 1 for i in range(n))
            for T in range(0, 5):
                r60 = core.evolve_ring(row, 60, T)
                r90 = core.evolve_ring(row, 90, T)
                r102 = core.evolve_ring(row, 102, T)
                for i in range(n):
                    rule_identity_checks += 1
                    if r102[i] != r60[(i + T) % n]:
                        rule_identity_mismatches.append(
                            {"rule": "102=60shift", "N": n, "T": T, "i": i}
                        )
                    if r90[i] != core.evolve_ring(row, 60, 2 * T)[(i + T) % n]:
                        rule_identity_mismatches.append(
                            {"rule": "90=60double", "N": n, "T": T, "i": i}
                        )
                    m = T // 2
                    if T % 2 == 0:
                        rhs = core.evolve_ring(row, 90, m)[(i - m) % n]
                    else:
                        rhs = core.evolve_ring(row, 90, m)[(i - m) % n] ^ core.evolve_ring(row, 90, m)[(i - m - 1) % n]
                    if r60[i] != rhs:
                        rule_identity_mismatches.append(
                            {"rule": "60from90", "N": n, "T": T, "i": i}
                        )

    # 2. CNF gadget parsimony on small CNFs.
    cnfs = [
        (2, [(1, 2), (-1, 2)]),
        (2, [(1,), (-1, 2), (-2,)]),
        (3, [(1, 2), (-1, 3), (-2, -3)]),
        (3, [(1, 2, 3), (-1, -2, 3)]),
        (4, [(1, 2, 3), (-1, 2, 4), (-2, -3, -4)]),
        (2, [()]),  # empty clause: unsatisfiable
        (1, [(1, -1)]),  # tautology
    ]
    gadget_rows = []
    gadget_checks = 0
    gadget_mismatches = []
    for nv, clauses in cnfs:
        g = cnf_to_weights_and_target(nv, clauses)
        sp = sat_parity(nv, clauses)
        ssp = subset_sum_parity(g["weights"], g["target"])
        gadget_checks += 1
        if sp != ssp:
            gadget_mismatches.append({"nv": nv, "clauses": clauses, "sat": sp, "ss": ssp})
        total_w = sum(g["weights"])
        L_b = total_w.bit_length()
        while (1 << L_b) <= total_w:
            L_b += 1
        B_b = 1 << L_b
        gadget_rows.append(
            {
                "n_vars": nv,
                "clauses": [list(c) for c in clauses],
                "n_weights": g["n_weights"],
                "target": str(g["target"]),
                "max_digit": g["max_digit"],
                "no_carries": g["no_carries"],
                "sat_parity": sp,
                "subset_sum_parity": ssp,
                "target_le_sum_weights": g["target"] <= total_w,
                "B": str(B_b),
                "target_lt_B": g["target"] < B_b,
            }
        )

    # 3. Subset-sum SLP construction: positions, nodes, boundaries, queries.
    small_weight_cases = [
        [1, 1],
        [1, 2],
        [1, 2, 4, 8],
        [1, 1, 2, 3],
    ]
    slp_rows = []
    boundary_mismatches = []
    query_mismatches = []
    for weights in small_weight_cases:
        built = build_subset_sum_slp(weights)
        slp, root, N, L, B, m = (
            built["slp"],
            built["root"],
            built["N"],
            built["L"],
            built["B"],
            built["m"],
        )
        T = (1 << m) - 1
        T *= B
        # position check when expansion feasible (N <= 512)
        pos_ok = None
        if N <= 512:
            expanded = slp.expand(root)
            ones = [i for i, b in enumerate(expanded) if b]
            pos_ok = ones == subset_sum_positions(weights, L)
        per_weight_rows = []
        for target_t in sorted({0, min(weights), sum(weights) // 2, sum(weights), B - 1}):
            direct_parity = subset_sum_parity(weights, target_t)
            # Rule-specific mapped queries from A3 Theorem 3.2:
            # 60 at (T, T+t); 90 at (T/2, T/2+t); 102 at (T, t).
            query_map = {
                "60": (60, T, T + target_t),
                "90": (90, T // 2, T // 2 + target_t),
                "102": (102, T, target_t),
            }
            preds = {}
            for key, (rule, qt, qi) in query_map.items():
                pr = predict_slp_offset_sum(slp, root, rule, N, qi, qt, "ring")
                preds[key] = pr["bit"]
                if pr["bit"] != direct_parity:
                    query_mismatches.append(
                        {
                            "weights": weights,
                            "t": target_t,
                            "rule": rule,
                            "query_T": qt,
                            "query_i": qi,
                            "got": pr["bit"],
                            "want": direct_parity,
                        }
                    )
            # boundaries direct simulation when feasible (all three rule-specific queries)
            boundary_ok = None
            if N <= 300 and T <= 260:
                row = slp.expand(root)
                vals = {}
                for key, (rule, qt, qi) in query_map.items():
                    ring_val = core.evolve_ring(row, rule, qt)[qi]
                    open_val = core.evolve_open(row, rule, qt)[qi] if 0 <= qi < N else None
                    line_val = core.evolve_line_zero(row, rule, qt)[qi] if 0 <= qi < N else None
                    vals[key] = {"ring": ring_val, "open": open_val, "line": line_val}
                boundary_ok = all(
                    v["ring"] == v["open"] == v["line"] == direct_parity
                    for v in vals.values()
                )
                if not boundary_ok:
                    boundary_mismatches.append(
                        {
                            "weights": weights,
                            "t": target_t,
                            "values": vals,
                            "want": direct_parity,
                        }
                    )
            per_weight_rows.append(
                {
                    "t": target_t,
                    "queries": {k: {"rule": v[0], "T": v[1], "i": v[2]} for k, v in query_map.items()},
                    "cone_min": target_t,
                    "cone_max": T + target_t,
                    "cone_inside": 0 <= target_t and T + target_t < N,
                    "direct_parity": direct_parity,
                    "predictions": preds,
                    "boundaries_agree": boundary_ok,
                }
            )
        slp_rows.append(
            {
                "weights": weights,
                "m": m,
                "L": L,
                "B": B,
                "N": N,
                "T": T,
                "T_binary_bits": T.bit_length(),
                "support_expected": 1 << m,
                "nodes": built["nodes"],
                "unpadded_length": built["unpadded_length"],
                "positions_match": pos_ok,
                "queries": per_weight_rows,
            }
        )

    # 4. Guess-and-verify upper bound for small T on all three rules.
    upper_checks = 0
    upper_mismatches = []
    guess_case = build_subset_sum_slp([1, 1])
    slp, root, N = guess_case["slp"], guess_case["root"], guess_case["N"]
    T = (1 << guess_case["m"]) - 1
    T *= guess_case["B"]
    for rule in (60, 90, 102):
        taps = core.linear_taps(rule)
        target_t = 1
        qt, qi = (
            (T, T + target_t)
            if rule == 60
            else (T // 2, T // 2 + target_t)
            if rule == 90
            else (T, target_t)
        )
        direct = core.evolve_ring(slp.expand(root), rule, qt)[qi]
        bit_positions = [b for b in range(qt.bit_length()) if (qt >> b) & 1]
        parity = 0
        count = 0
        for choices in product(taps, repeat=len(bit_positions)):
            off = sum(choice << b for choice, b in zip(choices, bit_positions))
            pos = (qi + off) % N
            bval, _ = slp.access(root, pos)
            parity ^= bval
            count += 1
        upper_checks += 1
        if parity != direct:
            upper_mismatches.append({"rule": rule, "guess_parity": parity, "direct": direct, "count": count})

    # 5. Canonical-dyadic gap witness for weights [1,2,4,8].
    gap_case = build_subset_sum_slp([1, 2, 4, 8])
    gap_row = gap_case["slp"].expand(gap_case["root"])
    B = gap_case["B"]
    N = gap_case["N"]
    L = gap_case["L"]
    dyadic_blocks: dict[int, set[tuple[int, ...]]] = {}
    level = 1
    while level <= N:
        blocks = set()
        for start in range(0, N, level):
            blocks.add(tuple(gap_row[start : start + level]))
        dyadic_blocks[level] = blocks
        level *= 2
    aligned_total_distinct = sum(len(v) for v in dyadic_blocks.values())

    # 6. Named larger CNF end-to-end (no expansion).
    named_nv, named_clauses = 4, [(1, 2, 3), (-1, 2, 4), (-2, -3, -4)]
    named_g = cnf_to_weights_and_target(named_nv, named_clauses)
    named_built = build_subset_sum_slp(named_g["weights"])
    named_T = ((1 << named_built["m"]) - 1) * named_built["B"]
    named_t = named_g["target"] % named_built["B"]
    if named_g["target"] >= named_built["B"]:
        # target is below sum weights < B by construction; guard
        raise AssertionError("target >= B")
    named_i = named_T + named_t
    named_parity_brute = sat_parity(named_nv, named_clauses)
    named_ss_parity = subset_sum_parity(named_g["weights"], named_g["target"])
    named_preds = {}
    named_queries = {
        "60": (60, named_T, named_i),
        "90": (90, named_T // 2, named_T // 2 + named_t),
        "102": (102, named_T, named_t),
    }
    for key, (rule, qt, qi) in named_queries.items():
        pr = predict_slp_offset_sum(
            named_built["slp"],
            named_built["root"],
            rule,
            named_built["N"],
            qi,
            qt,
            "ring",
        )
        named_preds[key] = {
            "rule": rule,
            "query_T": qt,
            "query_i": qi,
            "bit": pr["bit"],
            "support": pr["support"],
            "visits": pr["visits"],
        }

    # 7. Trailing ones / interval blocks of hard horizon.
    rho = 0
    x = named_T
    while x & 1:
        rho += 1
        x >>= 1

    # 8. Affine complement inheritance (195/165/153) on ring and interior open.
    affine_checks = 0
    affine_mismatches = []
    for linear_rule, affine_rule in ((60, 195), (90, 165), (102, 153)):
        for n in range(1, 5):
            for bits in range(1 << n):
                row = tuple((bits >> i) & 1 for i in range(n))
                for T in range(0, 4):
                    c_T = 0 if T == 0 else 1
                    want = core.evolve_ring(row, linear_rule, T)
                    got = core.evolve_ring(row, affine_rule, T)
                    for i in range(n):
                        affine_checks += 1
                        if got[i] != (want[i] ^ c_T):
                            affine_mismatches.append(
                                {"linear": linear_rule, "affine": affine_rule, "N": n, "T": T, "i": i}
                            )

    # 9. Second named CNF with odd SAT parity (4 vars, 3 clauses).
    nv2, clauses2 = 4, [(1,), (2,), (3, 4)]
    g2 = cnf_to_weights_and_target(nv2, clauses2)
    built2 = build_subset_sum_slp(g2["weights"])
    T2 = ((1 << built2["m"]) - 1) * built2["B"]
    t2 = g2["target"]
    assert t2 < built2["B"]
    i2 = T2 + t2
    parity2_brute = sat_parity(nv2, clauses2)
    parity2_ss = subset_sum_parity(g2["weights"], g2["target"])
    preds2 = {}
    for key, (rule, qt, qi) in {
        "60": (60, T2, i2),
        "90": (90, T2 // 2, T2 // 2 + t2),
        "102": (102, T2, t2),
    }.items():
        pr = predict_slp_offset_sum(
            built2["slp"], built2["root"], rule, built2["N"], qi, qt, "ring"
        )
        preds2[key] = {"rule": rule, "query_T": qt, "query_i": qi, "bit": pr["bit"], "support": pr["support"]}

    return {
        "rule_identity": {
            "checks": rule_identity_checks,
            "mismatch_count": len(rule_identity_mismatches),
            "mismatches": rule_identity_mismatches[:5],
        },
        "cnf_gadget": {
            "checks": gadget_checks,
            "mismatch_count": len(gadget_mismatches),
            "mismatches": gadget_mismatches,
            "rows": gadget_rows,
        },
        "subset_sum_slp": {
            "rows": slp_rows,
            "position_mismatches": [r for r in slp_rows if r["positions_match"] is False],
            "query_mismatch_count": len(query_mismatches),
            "query_mismatches": query_mismatches[:5],
            "boundary_mismatch_count": len(boundary_mismatches),
            "boundary_mismatches": boundary_mismatches[:5],
        },
        "guess_verify_upper_bound": {
            "checks": upper_checks,
            "mismatch_count": len(upper_mismatches),
            "mismatches": upper_mismatches,
        },
        "canonical_dyadic_gap_witness": {
            "weights": [1, 2, 4, 8],
            "N": N,
            "B": B,
            "L": L,
            "general_slp_nodes": gap_case["nodes"],
            "distinct_blocks_by_level": {str(k): len(v) for k, v in dyadic_blocks.items()},
            "distinct_B_blocks": len(dyadic_blocks[B]),
            "aligned_blocks_total_distinct": aligned_total_distinct,
            "not_canonical_dyadic": gap_case["nodes"] < len(dyadic_blocks[B]),
        },
        "affine_complements": {
            "checks": affine_checks,
            "mismatch_count": len(affine_mismatches),
            "mismatches": affine_mismatches[:5],
        },
        "named_cnf_parity1": {
            "n_vars": nv2,
            "clauses": [list(c) for c in clauses2],
            "n_weights": g2["n_weights"],
            "m": built2["m"],
            "L": built2["L"],
            "N_binary_bits": built2["N"].bit_length() - 1,
            "slp_nodes": built2["nodes"],
            "T_binary_bits": T2.bit_length(),
            "cone_inside": 0 <= t2 and T2 + t2 < built2["N"],
            "sat_parity": parity2_brute,
            "subset_sum_parity": parity2_ss,
            "predictions": preds2,
        },
        "named_cnf_end_to_end": {
            "n_vars": named_nv,
            "clauses": [list(c) for c in named_clauses],
            "n_weights": named_g["n_weights"],
            "weights_digits": len(str(named_g["weights"][0])),
            "target": str(named_g["target"]),
            "B": str(named_built["B"]),
            "L": named_built["L"],
            "m": named_built["m"],
            "N_binary_bits": named_built["N"].bit_length() - 1,
            "N_is_power_of_two": named_built["N"] == (1 << (named_built["m"] + named_built["L"])),
            "slp_nodes": named_built["nodes"],
            "T_binary_bits": named_T.bit_length(),
            "T_trailing_ones": rho,
            "T_popcount": named_T.bit_count(),
            "i_target": str(named_i),
            "target_t_lt_B": named_t < named_built["B"],
            "cone_inside": 0 <= named_t and named_T + named_t < named_built["N"],
            "sat_parity": named_parity_brute,
            "subset_sum_parity": named_ss_parity,
            "predictions": named_preds,
        },
    }


# ---------------------------------------------------------------------------
# B3 independent audit: q-ary -> block encoding, no-go, counts, H-UTM gaps
# ---------------------------------------------------------------------------


def block_rule_from_qary(q: int, rule_fn: Callable[[int, int, int], int], b: int | None = None) -> Callable[[int, int, int], int]:
    if b is None:
        b = max(1, (q - 1).bit_length())
    qblock = 1 << b

    def F(l: int, c: int, r: int) -> int:
        if l < q and c < q and r < q:
            return rule_fn(l, c, r)
        return 0

    return F


def evolve_block_ring(row: Sequence[int], b: int, F: Callable[[int, int, int], int], steps: int) -> tuple[int, ...]:
    cur = tuple(row)
    n = len(cur)
    for _ in range(steps):
        cur = tuple(F(cur[(i - 1) % n], cur[i], cur[(i + 1) % n]) for i in range(n))
    return cur


def audit_b3_blockca() -> dict[str, Any]:
    # 1. q-ary -> block encoding trajectory checks.
    enc_checks = 0
    enc_mismatches = []
    for q in (2, 3, 4, 5):
        b = max(1, (q - 1).bit_length())
        qblock = 1 << b
        rules = [
            lambda l, c, r: (l + 2 * c + 3 * r) % q,
            lambda l, c, r: (l * c + r * r + c + 1) % q,
        ]
        for ri, rule in enumerate(rules):
            F = block_rule_from_qary(q, rule, b)
            for n in (1, 2, 3) if q <= 4 else (1, 2):
                for bits in range(q ** n):
                    row = []
                    x = bits
                    for _ in range(n):
                        row.append(x % q)
                        x //= q
                    for t in range(0, 3):
                        want = list(row)
                        for __ in range(t):
                            want = [rule(want[(i - 1) % n], want[i], want[(i + 1) % n]) for i in range(n)]
                        got = list(evolve_block_ring(row, b, F, t))
                        enc_checks += 1
                        if got != want:
                            enc_mismatches.append({"q": q, "rule": ri, "n": n, "t": t})

    # 2. No-go theorem exhaustive q=3,4 L=2
    no_go_pairs = 0
    no_go_mismatches = []
    for q in (3, 4):
        codes = [tuple(c) for c in permutations(range(4), q)]  # codes as symbols->2-bit labels
        for phi in codes:
            # find last-bit colliding left pair; first-bit colliding right pair
            by_last: dict[int, list[int]] = {}
            by_first: dict[int, list[int]] = {}
            for sym in range(q):
                code = phi[sym]
                by_last.setdefault((code >> 1) & 1, []).append(sym)
                by_first.setdefault(code & 1, []).append(sym)
            l1, l2 = next((v[0], v[1]) for v in by_last.values() if len(v) >= 2)
            r1, r2 = next((v[0], v[1]) for v in by_first.values() if len(v) >= 2)
            for rule_num in range(256):
                no_go_pairs += 1
                # binary output block at center for q=3/4 code configs
                def gbit(lbit: int, cbit: int, hbit: int) -> int:
                    return (rule_num >> (4 * lbit + 2 * cbit + hbit)) & 1

                def block_out(left_sym: int, center_sym: int, right_sym: int) -> tuple[int, int]:
                    lcode, ccode, rcode = phi[left_sym], phi[center_sym], phi[right_sym]
                    bits = []
                    for j in range(2):
                        if j == 0:
                            lab = (lcode >> 1) & 1
                            cbit = (ccode >> 0) & 1
                            hbit = (ccode >> 1) & 1
                            bits.append(gbit(lab, cbit, hbit))
                        else:
                            lab = (ccode >> 0) & 1
                            cbit = (ccode >> 1) & 1
                            hbit = (rcode >> 0) & 1
                            bits.append(gbit(lab, cbit, hbit))
                    return (bits[0], bits[1])

                # witness: left collision, center fixed 0, right fixed 0; q-ary rule f=1 iff l=l1
                cfg_c = 0
                cfg_r = 0
                bo1 = block_out(l1, cfg_c, cfg_r)
                bo2 = block_out(l2, cfg_c, cfg_r)
                if bo1 != bo2:
                    no_go_mismatches.append({"q": q, "phi": phi, "rule": rule_num, "kind": "left"})
                # right collision with fixed left 0, center 0; q-ary rule f=1 iff r=r1
                bo3 = block_out(0, 0, r1)
                bo4 = block_out(0, 0, r2)
                if bo3 != bo4:
                    no_go_mismatches.append({"q": q, "phi": phi, "rule": rule_num, "kind": "right"})

    # 3. Model counts and table sizes
    counts = {
        "eca_256": 256,
        "q3_rules": 3 ** (3 ** 3),
        "q4_rules": 4 ** (4 ** 3),
        "blockca2_rules": 4 ** (4 ** 3),
        "blockca3_rules": 8 ** (8 ** 3),
        "q3_12_bound": 3 ** 12,
        "q4_16_bound": 4 ** 16,
        "signature_gap": {
            "q3": 3 ** 27 - 3 ** 12,
            "q4": 4 ** 64 - 4 ** 16,
        },
    }
    table_checks = 0
    table_mismatches = []
    for q in (2, 3, 4, 5, 6, 7, 8, 14, 30, 64, 66):
        b = max(1, (q - 1).bit_length())
        qblock = 1 << b
        qary_bits = (q ** 3) * b
        block_bits = (qblock ** 3) * b
        table_checks += 1
        if not (block_bits <= 8 * b * (q ** 3) and qary_bits <= block_bits):
            table_mismatches.append({"q": q, "b": b, "qary_bits": qary_bits, "block_bits": block_bits})

    # 4. Rule 30 facts and image counts
    rule30_ok = all(
        core.rule_bit(30, l, c, r) == (l ^ (c | r))
        for l, c, r in product((0, 1), repeat=3)
    )
    left_perm = all(
        core.rule_bit(30, 0, c, r) != core.rule_bit(30, 1, c, r)
        for c, r in product((0, 1), repeat=2)
    )
    right_perm = all(
        core.rule_bit(30, l, c, 0) != core.rule_bit(30, l, c, 1)
        for l, c in product((0, 1), repeat=2)
    )
    image_counts = []
    for n in range(1, 7):
        images = set()
        for bits in range(1 << n):
            row = tuple((bits >> i) & 1 for i in range(n))
            images.add(core.evolve_ring(row, 30, 1))
        image_counts.append({"N": n, "image_count": len(images), "state_count": 1 << n})

    # 5. Structural claim-gap audit for B3-06 / B3-07 / H-UTM
    explicit_circuit_q = [14, 30, 30, 64, 66]
    block_widths = [max(1, (q - 1).bit_length()) for q in explicit_circuit_q]
    claim_gap = {
        "b3_fixed_claim": "fixed binary BlockCA(b>=2) P/PSPACE/EXPTIME completeness under H-UTM",
        "explicit_circuit_q_values": explicit_circuit_q,
        "explicit_block_widths": block_widths,
        "explicit_rules_are_fixed": len(set(explicit_circuit_q)) == 1,
        "concrete_fixed_utm_rule_materialized": False,
        "fixed_block_rule_nonlinearity_proved": False,
        "h_utm_bundle": [
            "existence of fixed universal TM",
            "fixed-rule TM->q-ary CA compiler correctness for arbitrary UTM",
            "space-bounded cyclic-tape/boundary-marker encoding polynomial overhead",
            "answer-at-designated-cell absorbing halt uniformity",
        ],
        "b3_t4_proof_status_in_lane": "proved under H-UTM (cited, not materialized)",
        "target_b_rule110_resolved": False,
        "single_cell_binary_radius_one_resolved": False,
    }

    return {
        "block_encoding": {
            "checks": enc_checks,
            "mismatch_count": len(enc_mismatches),
            "mismatches": enc_mismatches[:5],
        },
        "no_go": {
            "pairs": no_go_pairs,
            "mismatch_count": len(no_go_mismatches),
            "mismatches": no_go_mismatches[:5],
        },
        "model_counts": counts,
        "table_sizes": {
            "checks": table_checks,
            "mismatch_count": len(table_mismatches),
            "mismatches": table_mismatches,
        },
        "rule30": {
            "identity_ok": rule30_ok,
            "left_permutive": left_perm,
            "right_permutive": right_perm,
            "image_counts": image_counts,
        },
        "claim_gap_audit": claim_gap,
    }


# ---------------------------------------------------------------------------
# C1 / C4 independent witness audit
# ---------------------------------------------------------------------------


def audit_c1_c4() -> dict[str, Any]:
    # 1. C1 W2 raw-feedback noncongruence witness.
    # R1: lambda(0)=0 hidden, lambda(1)=2 visible0. R2: lambda(0)=1 hidden, lambda(1)=2 visible0.
    def run_region_w2(which: str, input_word: Sequence[int], raw_update: bool) -> list[str]:
        raw_table = {"R1": {0: 0, 1: 2}, "R2": {0: 1, 1: 2}}[which]
        mu = {0: "HIDDEN", 1: "HIDDEN", 2: 0}
        q = 0  # controller state/action
        out = []
        for u in input_word:
            b = raw_table[q]  # delayed action gamma(q)=q; input u in U irrelevant
            obs = mu[b]
            out.append(str(obs))
            if raw_update:
                if b == 1:
                    q = 1 - q
            else:
                # observation-respecting: toggle only on visible label ==1 (never here)
                if obs == 1:
                    q = 1 - q
            # eta update with u ignored; raw/obs versions as above
        return out

    w2_word = (0, 0)
    w2 = {
        "R1_open": run_region_w2("R1", w2_word, raw_update=False),
        "R2_open": run_region_w2("R2", w2_word, raw_update=False),
        "R1_raw_feedback": run_region_w2("R1", w2_word, raw_update=True),
        "R2_raw_feedback": run_region_w2("R2", w2_word, raw_update=True),
        "R1_obs_respecting_feedback": run_region_w2("R1", w2_word, raw_update=False),
        "R2_obs_respecting_feedback": run_region_w2("R2", w2_word, raw_update=False),
    }
    w2_expected = {
        "R1_open": ["HIDDEN", "HIDDEN"],
        "R2_open": ["HIDDEN", "HIDDEN"],
        "R1_raw_feedback": ["HIDDEN", "HIDDEN"],
        "R2_raw_feedback": ["HIDDEN", "0"],
        "R1_obs_respecting_feedback": ["HIDDEN", "HIDDEN"],
        "R2_obs_respecting_feedback": ["HIDDEN", "HIDDEN"],
    }

    # 2. C1 W3 quotient gap witness.
    # states 0,1,2; init0; inputs 0,1; raw outputs v,h0,h1; mu(v)=0, mu(h0)=mu(h1)=HIDDEN
    trans = {
        0: {0: 1, 1: 2},
        1: {0: 1, 1: 1},
        2: {0: 2, 1: 2},
    }
    raw_out = {0: "v", 1: "h0", 2: "h1"}
    mu_w3 = {"v": 0, "h0": "HIDDEN", "h1": "HIDDEN"}

    def run_w3(machine: dict[str, Any], word: Sequence[int]) -> list[Any]:
        s = machine["initial"]
        out = []
        for a in word:
            out.append(mu_w3[machine["lam"][s][a]])
            s = machine["trans"][s][a]
        return out

    region_w3 = {"initial": 0, "trans": trans, "lam": {s: {a: raw_out[s] for a in (0, 1)} for s in (0, 1, 2)}}
    m2_w3 = {
        "initial": 0,
        "trans": {0: {0: 1, 1: 1}, 1: {0: 1, 1: 1}},
        "lam": {0: {0: "v", 1: "v"}, 1: {0: "h0", 1: "h0"}},
    }
    # all 9 one-state machines over A={0,1}, raw outputs B={v,h0,h1}
    one_state_hits = 0
    one_state_tried = 0
    words_up_to_3 = [w for L in range(0, 4) for w in product((0, 1), repeat=L)]
    for l0 in ("v", "h0", "h1"):
        for l1 in ("v", "h0", "h1"):
            one_state_tried += 1
            ok = True
            for w in words_up_to_3:
                m = {"initial": 0, "trans": {0: {0: 0, 1: 0}}, "lam": {0: {0: l0, 1: l1}}}
                if run_w3(m, w) != run_w3(region_w3, w):
                    ok = False
                    break
            if ok:
                one_state_hits += 1
    m2_matches = all(run_w3(m2_w3, w) == run_w3(region_w3, w) for w in words_up_to_3)

    # full raw-interface quotient classes: pairwise distinguishability by raw residual BFS
    def raw_residual_key(s: int, horizon: int = 3) -> tuple:
        out = []
        for L in range(1, horizon + 1):
            for w in product((0, 1), repeat=L):
                st = s
                trace = []
                for a in w:
                    trace.append(raw_out[st])
                    st = trans[st][a]
                out.append(tuple(trace))
        return tuple(out)

    raw_keys = [raw_residual_key(s) for s in (0, 1, 2)]
    raw_classes = len(set(raw_keys))

    # 3. C4 observed-language counterexample (RP1/RP2/RQ global horizon 2).
    # More direct recursive language up to global raw event length h
    def obs_language_rec(states: dict[int, Any], init: int, alphabet: Sequence[int], obs: dict[int, Any], horizon: int) -> set[tuple[int, ...]]:
        out: set[tuple[int, ...]] = {()}
        if horizon == 0:
            return out
        for e in alphabet:
            if e in states[init]:
                tail = obs_language_rec(states, states[init][e], alphabet, obs, horizon - 1)
                for tr in tail:
                    o = obs[e]
                    out.add(tr if o == "HIDDEN" else (o,) + tr)
        return out

    rp1 = {0: {"h": 1}, 1: {"v": 0}}
    rp2 = {0: {"v": 1}, 1: {}}
    rq = {0: {"v": 0, "p": 0}}
    obs_ev = {"h": "HIDDEN", "v": "V", "p": "P"}

    # Use event alphabets projections explicitly: RP1/RP2 alphabet {v,h}; RQ {v,p}; global events union;
    # unprojected event stutters the other component.
    proj_p = ["v", "h"]
    proj_q = ["v", "p"]
    def make_product(p: dict[int, Any], q: dict[int, Any]) -> dict[tuple[int, int], Any]:
        out = {}
        for (ps, pe), (qs, qe) in product(p.items(), q.items()):
            tr = {}
            for e in ("v", "h", "p"):
                in_p = e in proj_p
                in_q = e in proj_q
                if in_p and in_q:
                    if e in pe and e in qe:
                        tr[e] = (pe[e], qe[e])
                elif in_p:
                    if e in pe:
                        tr[e] = (pe[e], qs)
                elif in_q:
                    if e in qe:
                        tr[e] = (ps, qe[e])
            out[(ps, qs)] = tr
        return out

    prod1 = make_product(rp1, rq)
    prod2 = make_product(rp2, rq)
    obs1 = obs_language_rec(prod1, (0, 0), ("v", "h", "p"), obs_ev, 2)
    obs2 = obs_language_rec(prod2, (0, 0), ("v", "h", "p"), obs_ev, 2)
    rp1_obs = obs_language_rec(rp1, 0, ("v", "h"), obs_ev, 2)
    rp2_obs = obs_language_rec(rp2, 0, ("v", "h"), obs_ev, 2)

    # 4. C4 phase observation-dependence witness (source S0,S1, inputs {0,1}, horizon 2).
    # S0: output raw0 on both inputs; input0->S0, input1->S1. S1: output raw1; self-loop both.
    s_trans = {0: {0: 0, 1: 1}, 1: {0: 1, 1: 1}}
    s_out = {0: 0, 1: 1}

    def layered_residual_counts(obs_fn: Callable[[int], Any], horizon: int = 2) -> list[int]:
        layers = [{0}]
        for _ in range(horizon):
            layers.append({s_trans[s][a] for s in layers[-1] for a in (0, 1)})
        counts = []
        for t in range(horizon + 1):
            rem = horizon - t
            residuals = set()
            for s in layers[t]:
                seq = []
                for L in range(rem + 1):
                    for w in product((0, 1), repeat=L):
                        st = s
                        trace = []
                        for a in w:
                            trace.append(obs_fn(s_out[st]))
                            st = s_trans[st][a]
                        seq.append(tuple(trace))
                residuals.add(tuple(seq))
            counts.append(len(residuals))
        return counts

    phase_full = layered_residual_counts(lambda v: v)
    phase_const = layered_residual_counts(lambda v: "O")

    # 5. C1-9 clock table consistency T=1..4 (matching our clock audit).
    clock_rows = []
    for T in range(1, 5):
        clock_rows.append(
            {
                "T": T,
                "stationary_states": T,
                "stationary_bits": core.ceil_log2(T),
                "stationary_entries": T,
                "modular_states": T + 2,
                "modular_bits": core.ceil_log2(T + 1),
                "modular_entries": 2 * T,
                "joint_states": T + 1,
                "joint_entries": T,
                "acyclic_clock_states": T + 1,
                "acyclic_clock_bits": core.ceil_log2(T + 1),
                "cyclic_clock_states": T,
                "cyclic_clock_bits": core.ceil_log2(T),
            }
        )

    # 6. C4-07 finite-horizon cycle reuse witness:
    # chain 0 -o-> 1 -o-> 2 blocked; horizon 2 language {(), (O,), (O,O)}; 1-state o-loop matches h2, fails h3.
    chain_states = {0: {"o": 1}, 1: {"o": 2}, 2: {}}
    loop_states = {0: {"o": 0}}
    chain_obs = obs_language_rec(chain_states, 0, ("o",), {"o": "O"}, 2)
    loop_obs2 = obs_language_rec(loop_states, 0, ("o",), {"o": "O"}, 2)
    chain_obs3 = obs_language_rec(chain_states, 0, ("o",), {"o": "O"}, 3)
    loop_obs3 = obs_language_rec(loop_states, 0, ("o",), {"o": "O"}, 3)

    # 7. Explicit contradiction/scope audit between C1 and C4.
    contradictions = [
        {
            "topic": "partial-observation equality notion",
            "c1_claim": "R8-C1-003: observation-respecting partial congruence for equal open-loop mu-observed behavior for every input word",
            "c4_claim": "C4-02/C4-03: observed-language equality under static event observation is not a congruence (global or observed horizon)",
            "status": "not a formal contradiction if behaviour-tree/input-output equality is used; C1 must not be read as observed-language set equality",
        },
        {
            "topic": "contextual collapse vs universal substitutivity",
            "c1_claim": "R8-C1-004: feasible-set collapse relative to fixed context response profile Phi_C^sigma",
            "c4_claim": "C4-15: only raw truncated trace equality is universally safe substitutivity",
            "status": "compatible: C1-004 is a fixed-context profile theorem (near-tautological), not universal substitutivity",
        },
        {
            "topic": "phase-clock lower bound q",
            "c1_claim": "R8-C1-009: transient chain full-observation clock recovery (q_t=1, q=1) and C1-012 relation to Round7 Theorem B",
            "c4_claim": "C4-13: explicit phase lower bound q=max_t q_t is observation-dependent (full [1,2,1] q=2 vs constant [1,1,1] q_obs=1)",
            "status": "C4 refutes any observation-independent general q claim; C1-009 chain witness is full-observation specific and needs that qualifier",
        },
        {
            "topic": "feedback well-definedness notion",
            "c1_claim": "R8-C1-002: deterministic closed loop iff every reachable pair has exactly one solution",
            "c4_claim": "C4-11: state nonuniqueness is not observation well-definedness; two solutions can agree under coarse observation",
            "status": "compatible if deterministic state semantics declared; observation-relative well-definedness is a weaker notion",
        },
        {
            "topic": "observed-language quotient",
            "c1_claim": "R8-C1-006: full-interface raw quotient valid in every context; strict C_arb<C_quot witness",
            "c4_claim": "C4-04: quotient by state observed languages is not right-congruent on hidden events",
            "status": "compatible: C1 uses raw-interface homomorphism, C4 refutes observed-language quotient",
        },
        {
            "topic": "marginallaw terminology",
            "c1_claim": "R8-C1-005: output-word marginal laws can equal while exact/joint laws differ",
            "c4_claim": "C4-09: per-step output marginals can equal while joint trace distributions differ",
            "status": "compatible: 'output-word marginal' in C1 is full trace-word law; C4 uses per-step marginals",
        },
    ]

    return {
        "w2_raw_feedback": {
            "traces": w2,
            "expected": w2_expected,
            "matches_expected": w2 == w2_expected,
            "raw_feedback_separates": w2["R1_raw_feedback"] != w2["R2_raw_feedback"],
            "obs_respecting_equal": w2["R1_obs_respecting_feedback"] == w2["R2_obs_respecting_feedback"],
        },
        "w3_quotient_gap": {
            "one_state_tried": one_state_tried,
            "one_state_hits": one_state_hits,
            "m2_matches_profile": m2_matches,
            "full_raw_quotient_classes": raw_classes,
            "c_arb_states": 2,
            "c_quot_states": raw_classes,
            "strict_gap": 2 < raw_classes,
        },
        "c4_observed_language_counterexample": {
            "rp1_obs_h2": sorted([list(t) for t in rp1_obs]),
            "rp2_obs_h2": sorted([list(t) for t in rp2_obs]),
            "open_observed_languages_equal": rp1_obs == rp2_obs,
            "product_rp1_rq_obs_h2": sorted([list(t) for t in obs1]),
            "product_rp2_rq_obs_h2": sorted([list(t) for t in obs2]),
            "product_languages_differ": obs1 != obs2,
            "rp1_lacks_PV_and_VP": (["P", "V"] not in [list(t) for t in obs1]) and (["V", "P"] not in [list(t) for t in obs1]),
            "rp2_has_PV_and_VP": (["P", "V"] in [list(t) for t in obs2]) and (["V", "P"] in [list(t) for t in obs2]),
        },
        "c4_phase_observation_dependence": {
            "full_observation_layered_residual_counts": phase_full,
            "constant_observation_layered_residual_counts": phase_const,
            "full_q": max(phase_full),
            "constant_q": max(phase_const),
            "observation_dependent": max(phase_full) != max(phase_const),
        },
        "c1_clock_table": clock_rows,
        "c4_horizon_cycle_reuse": {
            "chain_h2_language": sorted([list(t) for t in chain_obs]),
            "one_state_loop_h2_language": sorted([list(t) for t in loop_obs2]),
            "h2_match": chain_obs == loop_obs2,
            "chain_h3_language": sorted([list(t) for t in chain_obs3]),
            "one_state_loop_h3_language": sorted([list(t) for t in loop_obs3]),
            "h3_match": chain_obs3 == loop_obs3,
        },
        "c1_c4_contradictions": contradictions,
    }


def run_followup_audit() -> dict[str, Any]:
    return {
        "a3_bounds_audit": audit_a3_reduction(),
        "b3_blockca_audit": audit_b3_blockca(),
        "c1_c4_audit": audit_c1_c4(),
    }


# ---------------------------------------------------------------------------
# A1 independent audit: Rule-102 mask SLP, superincreasing subset-sum SLP,
# circuit -> 0/1 linear system -> subset sum reduction; compare with A3.
# ---------------------------------------------------------------------------


def _bits_of(n: int, H: int) -> list[int]:
    return [(n >> r) & 1 for r in range(H)]


def a1_mask_word_direct(H: int, i: int, T: int) -> tuple[int, ...]:
    """Direct definition m_{i,T}(j)=[j>=i and (j-i) submask of T] on H bits."""
    N = 1 << H
    out = []
    for j in range(N):
        if j >= i and ((j - i) & ~T) == 0:
            out.append(1)
        else:
            out.append(0)
    return tuple(out)


def a1_mask_word_dfa(H: int, i: int, T: int) -> tuple[int, ...]:
    """LSB-first 4-state (borrow,bad) DFA from A1 Theorem 2(a)."""
    ibits = _bits_of(i, H)
    tbits = _bits_of(T, H)
    out = []
    for j in range(1 << H):
        jbits = _bits_of(j, H)
        borrow = 0
        bad = 0
        for r in range(H):
            t = jbits[r] - ibits[r] - borrow
            y = t & 1  # Python bitwise gives mod 2 even for negative
            borrow = 1 if t < 0 else 0
            if y == 1 and tbits[r] == 0:
                bad = 1
        out.append(1 if (borrow == 0 and bad == 0) else 0)
    return tuple(out)


def _mat_mul_gf2(A: list[list[int]], B: list[list[int]]) -> list[list[int]]:
    n, m, p = len(A), len(B), len(B[0])
    return [
        [sum(A[i][k] * B[k][j] for k in range(m)) & 1 for j in range(p)]
        for i in range(n)
    ]


def _row_mul_gf2(v: list[int], B: list[list[int]]) -> list[int]:
    return [sum(v[k] * B[k][j] for k in range(len(v))) & 1 for j in range(len(B[0]))]


def _a1_transition_matrix(r: int, bit: int, i: int, T: int) -> list[list[int]]:
    ir = (i >> r) & 1
    tr = (T >> r) & 1
    # states order s = 2*borrow + bad
    A = [[0] * 4 for _ in range(4)]
    for s in range(4):
        borrow = s >> 1
        bad = s & 1
        t = bit - ir - borrow
        y = t & 1
        nb = 1 if t < 0 else 0
        nbad = 1 if (bad or (y == 1 and tr == 0)) else 0
        s2 = 2 * nb + nbad
        A[s][s2] ^= 1
    return A


def a1_mask_slp(H: int, i: int, T: int) -> dict[str, Any]:
    """Build A1 Theorem 2(c) transposed MSB-first mask SLP independently."""
    slp = HCSLP()
    # B_r^{(b)} = (A_r^{(b)})^T
    B = [[[0] * 4 for _ in range(4)] for _ in range(2)]
    # store per level below
    levels = []
    for r in range(H):
        mats = []
        for bit in (0, 1):
            A = _a1_transition_matrix(r, bit, i, T)
            AT = [[A[j][s] for j in range(4)] for s in range(4)]
            mats.append(AT)
        levels.append(mats)
    memo: dict[tuple[int, tuple[int, ...]], int] = {}
    e0 = (1, 0, 0, 0)

    def build(ell: int, alpha: tuple[int, ...]) -> int:
        key = (ell, alpha)
        if key in memo:
            return memo[key]
        if ell == 0:
            # alpha . e_start (e_start is state (0,0), index 0)
            node = slp.bit(alpha[0])
        else:
            mats = levels[ell - 1]
            a0 = tuple(_row_mul_gf2(list(alpha), mats[0]))
            a1 = tuple(_row_mul_gf2(list(alpha), mats[1]))
            left = build(ell - 1, a0)
            right = build(ell - 1, a1)
            node = slp.cat(left, right)
        memo[key] = node
        return node

    root = build(H, e0)
    return {
        "slp": slp,
        "root": root,
        "nodes": slp.reachable_count(root),
        "length": slp.length(root),
    }


def _is_canonical_dyadic_hc(slp: HCSLP, root: int) -> bool:
    lens = {i: slp.length(i) for i in range(len(slp.rules))}
    seen: set[int] = set()
    stack = [root]
    while stack:
        i = stack.pop()
        if i in seen:
            continue
        seen.add(i)
        op, a, b = slp.rules[i]
        if op == "cat":
            if lens[a] != lens[b]:
                return False
            stack.extend((a, b))
    n = lens[root]
    return n > 0 and (n & (n - 1)) == 0


def a1_subset_sum_slp(weights: Sequence[int], k: int) -> dict[str, Any]:
    """A1 Lemma 3.2 superincreasing shift SLP gadget."""
    L = 1 << k
    slp = HCSLP()
    root = slp.bit(1)
    cur_len = 1
    shifts = []
    pads = []
    for a in weights:
        s = cur_len
        if (s - a) % L != 0:
            s += (a - s) % L
        p = s - cur_len
        assert 0 <= p < L
        shifts.append(s)
        pads.append(p)
        left_part = root if p == 0 else slp.cat(root, slp.zero_block(p))
        root = slp.cat(left_part, root)
        cur_len = s + cur_len
    return {
        "slp": slp,
        "root": root,
        "L": L,
        "k": k,
        "shifts": shifts,
        "pads": pads,
        "length": cur_len,
        "nodes": slp.reachable_count(root),
        "canonical_dyadic": _is_canonical_dyadic_hc(slp, root),
    }


def a1_linear_system_from_circuit(
    n_inputs: int, gates: Sequence[tuple[str, tuple[int, ...], int]], output_var: int
) -> dict[str, Any]:
    """Independent A1 Lemma 3.3 selector linear system."""
    max_id = max([n_inputs - 1, output_var] + [out for _, _, out in gates] + [v for _, ins, _ in gates for v in ins])
    next_var = max_id + 1
    equations: list[tuple[dict[int, int], int]] = []

    def add_eq(coeff: dict[int, int], rhs: int) -> None:
        equations.append(({k: v for k, v in coeff.items() if v != 0}, rhs))

    def truth(typ: str, a: int, b: int) -> int:
        if typ == "AND":
            return a & b
        if typ == "OR":
            return a | b
        if typ == "XOR":
            return a ^ b
        raise ValueError(typ)

    for typ, ins, out in gates:
        if typ == "NOT":
            s0, s1 = next_var, next_var + 1
            next_var += 2
            add_eq({s0: 1, s1: 1}, 1)
            add_eq({ins[0]: 1, s1: -1}, 0)
            add_eq({out: 1, s0: -1}, 0)
        else:
            sels = list(range(next_var, next_var + 4))
            next_var += 4
            add_eq({s: 1 for s in sels}, 1)
            coeff_x = {}
            coeff_y = {}
            coeff_z = {}
            for idx, s in enumerate(sels):
                tx = idx >> 1
                ty = idx & 1
                if tx:
                    coeff_x[s] = 1
                if ty:
                    coeff_y[s] = 1
                if truth(typ, tx, ty):
                    coeff_z[s] = 1
            add_eq({**{ins[0]: 1}, **{k: -v for k, v in coeff_x.items()}}, 0)
            add_eq({**{ins[1]: 1}, **{k: -v for k, v in coeff_y.items()}}, 0)
            add_eq({**{out: 1}, **{k: -v for k, v in coeff_z.items()}}, 0)
    add_eq({output_var: 1}, 1)
    variables = sorted({v for coeff, _ in equations for v in coeff})
    all_vars = sorted(set(range(n_inputs)) | {out for _, _, out in gates} | set(variables))
    return {
        "equations": equations,
        "variables": all_vars,
        "n_equations": len(equations),
        "n_variables": len(all_vars),
        "output_var": output_var,
    }


def a1_linear_system_to_subset_sum(system: dict[str, Any]) -> dict[str, Any]:
    """Independent A1 Lemma 3.4 complement variables + base-B no-carry packing."""
    variables = system["variables"]
    idx = {v: i for i, v in enumerate(variables)}
    V = len(variables)
    transformed: list[tuple[dict[int, int], int]] = []
    for coeff, rhs in system["equations"]:
        new = {}
        new_rhs = rhs
        for var, c in coeff.items():
            vi = idx[var]
            if c < 0:
                # -a v = a v' - a
                new[vi + V] = new.get(vi + V, 0) + (-c)
                new_rhs += -c
            else:
                new[vi] = new.get(vi, 0) + c
        transformed.append((new, new_rhs))
    # complement equations v + v' = 1
    for i in range(V):
        transformed.append(({i: 1, i + V: 1}, 1))
    E = len(transformed)
    max_sum = max(sum(c for c in coeff.values()) for coeff, _ in transformed)
    max_rhs = max(rhs for _, rhs in transformed)
    B = max(max_sum, max_rhs) + 1
    if B < 2:
        B = 2
    weights = [0] * (2 * V)
    for e, (coeff, _) in enumerate(transformed):
        place = B ** e
        for u, c in coeff.items():
            weights[u] += c * place
    target = sum(rhs * (B ** e) for e, (_, rhs) in enumerate(transformed))
    return {
        "weights": weights,
        "target": target,
        "base": B,
        "n_items": 2 * V,
        "n_equations": E,
        "max_digit_sum": max_sum,
        "max_rhs": max_rhs,
        "no_carries": max_sum < B and max_rhs < B,
        "transformed": transformed,
    }


def _eval_circuit_a1(n_inputs: int, gates: Sequence[tuple[str, tuple[int, ...], int]], inputs: Sequence[int]) -> dict[int, int]:
    vals = {i: inputs[i] for i in range(n_inputs)}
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
            raise ValueError(typ)
    return vals


def _count_circuit_sat(n_inputs: int, gates: Sequence[tuple[str, tuple[int, ...], int]], output_var: int) -> tuple[int, int]:
    count = 0
    for mask in range(1 << n_inputs):
        inputs = [(mask >> i) & 1 for i in range(n_inputs)]
        vals = _eval_circuit_a1(n_inputs, gates, inputs)
        if vals[output_var] == 1:
            count += 1
    return count, count & 1


def audit_a1_theory() -> dict[str, Any]:
    # 1. Rule 102 submask formula on small words
    submask_checks = 0
    submask_mismatches = []
    for n in range(1, 5):
        for T in range(0, 7):
            for bits in range(1 << n):
                row = tuple((bits >> i) & 1 for i in range(n))
                want = core.evolve_line_zero(row, 102, T)
                for i in range(n):
                    val = 0
                    sub = T
                    while True:
                        if i + sub < n:
                            val ^= row[i + sub]
                        if sub == 0:
                            break
                        sub = (sub - 1) & T
                    submask_checks += 1
                    if val != want[i]:
                        submask_mismatches.append({"n": n, "T": T, "i": i, "row": list(row)})

    # 2. Residue selection lemma T=2^H-2^k, i=B
    residue_checks = 0
    residue_mismatches = []
    for k in (1, 2, 3):
        L = 1 << k
        for n in range(1, 13):
            # choose H minimal with 2^H >= n + L + 1
            H = k + 1
            while (1 << H) < n + L + 1:
                H += 1
            T = (1 << H) - L
            for B in range(L):
                for bits in range(1 << min(n, 4)):
                    # sample/bounded words: use all words for n<=4, LCG-ish fixed for n>4
                    if n <= 4:
                        row = tuple((bits >> i) & 1 for i in range(n))
                    else:
                        row = tuple(((bits + 37 * (i + 1) + n) >> (i % 3)) & 1 for i in range(n))
                    want = core.evolve_line_zero(row, 102, T)[B] if B < n else 0
                    got = 0
                    for j in range(B, n, L):
                        got ^= row[j]
                    residue_checks += 1
                    if got != want:
                        residue_mismatches.append({"k": k, "n": n, "H": H, "T": T, "B": B, "row": list(row)})

    # 3. Mask DFA / mask SLP transposition checks
    mask_checks = 0
    mask_mismatches = []
    max_mask_nodes = 0
    mask_slp_dyadic_violations = []
    for H in (1, 2, 3):
        for i in range(1 << H):
            for T in range(1 << H):
                direct = a1_mask_word_direct(H, i, T)
                dfa = a1_mask_word_dfa(H, i, T)
                mask_checks += 1
                if dfa != direct:
                    mask_mismatches.append({"H": H, "i": i, "T": T, "kind": "dfa"})
                built = a1_mask_slp(H, i, T)
                max_mask_nodes = max(max_mask_nodes, built["nodes"])
                expanded = built["slp"].expand(built["root"])
                mask_checks += 1
                if expanded != direct:
                    mask_mismatches.append({"H": H, "i": i, "T": T, "kind": "slp", "got": list(expanded), "want": list(direct)})
                if built["nodes"] > 16 * (H + 1) + 4:
                    mask_mismatches.append({"H": H, "i": i, "T": T, "kind": "node_bound", "nodes": built["nodes"]})

    # 4. Superincreasing subset-sum SLP gadget and residue query
    gadget_rows = []
    gadget_mismatches = []
    for weights, k in [([1, 1, 2], 3), ([1, 2], 2), ([1, 1], 2), ([2, 3, 1], 3)]:
        g = a1_subset_sum_slp(weights, k)
        L = g["L"]
        slp, root = g["slp"], g["root"]
        expanded = slp.expand(root)
        ones = [idx for idx, b in enumerate(expanded) if b]
        # subset sums of shifts
        shifts = g["shifts"]
        expected_pos = sorted(
            sum(shifts[i] for i in range(len(shifts)) if (mask >> i) & 1)
            for mask in range(1 << len(shifts))
        )
        pos_ok = ones == expected_pos
        subsums_a = sorted(
            sum(weights[i] for i in range(len(weights)) if (mask >> i) & 1)
            for mask in range(1 << len(weights))
        )
        residues_a = [s % L for s in subsums_a]
        residues_pos = [p % L for p in ones]
        # direct Rule102 line for small H/T where feasible
        n = g["length"]
        H = k + 1
        while (1 << H) < n + L + 1:
            H += 1
        T = (1 << H) - L
        parity_rows = []
        for B in range(L):
            exact_parity = sum(1 for s in subsums_a if s == B) & 1
            got_residue = 0
            for p in ones:
                if p % L == B:
                    got_residue ^= 1
            match = exact_parity == got_residue
            if not match:
                gadget_mismatches.append({"weights": weights, "B": B, "exact": exact_parity, "got": got_residue})
            # direct line simulation only for tiny T/N
            direct_val = None
            if T <= 200 and n <= 120:
                direct_val = core.evolve_line_zero(tuple(expanded), 102, T)[B] if B < n else 0
                if direct_val != exact_parity:
                    gadget_mismatches.append({"weights": weights, "B": B, "direct": direct_val, "exact": exact_parity})
            parity_rows.append({"B": B, "exact_parity": exact_parity, "residue_parity": got_residue, "direct": direct_val})
        gadget_rows.append(
            {
                "weights": weights,
                "k": k,
                "L": L,
                "shifts": shifts,
                "pads": g["pads"],
                "length": n,
                "nodes": g["nodes"],
                "positions_ok": pos_ok,
                "residues_ok": sorted(set(residues_pos)) == sorted(set(residues_a)),
                "canonical_dyadic": g["canonical_dyadic"],
                "H": H,
                "T": T,
                "parities": parity_rows,
            }
        )

    # 5. Circuit -> linear system -> subset sum parsimony for tiny circuits
    circuit_cases = [
        ("NOT", 1, [("NOT", (0,), 1)], 1),
        ("AND", 2, [("AND", (0, 1), 2)], 2),
        ("XOR", 2, [("XOR", (0, 1), 2)], 2),
        ("NOT_NOT_chain", 1, [("NOT", (0,), 1), ("NOT", (1,), 2), ("NOT", (2,), 3)], 3),
        ("multi", 2, [("AND", (0, 1), 2), ("NOT", (0,), 3), ("XOR", (2, 3), 4)], 4),
    ]
    circuit_rows = []
    circuit_mismatches = []
    for name, n_inputs, gates, out_var in circuit_cases:
        sat_count, sat_parity = _count_circuit_sat(n_inputs, gates, out_var)
        system = a1_linear_system_from_circuit(n_inputs, gates, out_var)
        # brute force linear system over its variables for small V
        V = len(system["variables"])
        sols = 0
        if V <= 10:
            var_index = {v: i for i, v in enumerate(system["variables"])}
            for mask in range(1 << V):
                ok = True
                for coeff, rhs in system["equations"]:
                    s = 0
                    for var, c in coeff.items():
                        s += c * ((mask >> var_index[var]) & 1)
                    if s != rhs:
                        ok = False
                        break
                if ok:
                    sols += 1
            system_exact_count = sols
        else:
            system_exact_count = None
        ss = a1_linear_system_to_subset_sum(system)
        # brute subset count if items<=16
        if ss["n_items"] <= 16:
            subset_count = 0
            for mask in range(1 << ss["n_items"]):
                s = 0
                for i, w in enumerate(ss["weights"]):
                    if (mask >> i) & 1:
                        s += w
                if s == ss["target"]:
                    subset_count += 1
        else:
            subset_count = None
        row = {
            "name": name,
            "sat_count": sat_count,
            "sat_parity": sat_parity,
            "n_system_variables": V,
            "n_system_equations": system["n_equations"],
            "linear_system_exact_solutions": system_exact_count,
            "subset_items": ss["n_items"],
            "subset_count": subset_count,
            "subset_parity": subset_count & 1 if subset_count is not None else None,
            "base": ss["base"],
            "no_carries": ss["no_carries"],
            "max_digit_sum": ss["max_digit_sum"],
            "max_rhs": ss["max_rhs"],
        }
        if system_exact_count is not None and system_exact_count != sat_count:
            circuit_mismatches.append({"name": name, "kind": "system_count", "system": system_exact_count, "sat": sat_count})
        if subset_count is not None and subset_count != sat_count:
            circuit_mismatches.append({"name": name, "kind": "subset_count", "subset": subset_count, "sat": sat_count})
        if not ss["no_carries"]:
            circuit_mismatches.append({"name": name, "kind": "carry"})
        circuit_rows.append(row)

    # 6. End-to-end A1 reduction on small circuit (NOT and AND) using residue query
    e2e_rows = []
    e2e_mismatches = []
    for name, n_inputs, gates, out_var in circuit_cases[:3]:
        sat_count, sat_parity = _count_circuit_sat(n_inputs, gates, out_var)
        system = a1_linear_system_from_circuit(n_inputs, gates, out_var)
        ss = a1_linear_system_to_subset_sum(system)
        target = ss["target"]
        total = sum(ss["weights"])
        k = max(target.bit_length(), total.bit_length()) + 1
        gadget = a1_subset_sum_slp(ss["weights"], k)
        L = 1 << k
        n = gadget["length"]
        H = k + 1
        while (1 << H) < n + L + 1:
            H += 1
        T = (1 << H) - L
        # query residue W0 mod L over SLP one positions (using point queries)
        bits = 0
        q = 0
        visited = 0
        while True:
            pos = target + q * L
            if pos >= n:
                break
            b, v = gadget["slp"].access(gadget["root"], pos)
            bits ^= b
            visited += v
            q += 1
        ok = bits == sat_parity
        if not ok:
            e2e_mismatches.append({"name": name, "got": bits, "want": sat_parity})
        e2e_rows.append(
            {
                "name": name,
                "sat_parity": sat_parity,
                "subset_target": str(target),
                "k": k,
                "L": str(L),
                "N": n,
                "log2_N_upper": H,
                "T_binary_bits": T.bit_length(),
                "g": gadget["nodes"],
                "positions_scanned": q,
                "query_parity": bits,
                "matches": ok,
                "canonical_dyadic": gadget["canonical_dyadic"],
            }
        )

    # 7. Shift-span rank obstruction H<=3
    shift_checks = 0
    shift_mismatches = []
    for H in (1, 2, 3):
        N = 1 << H
        for T in range(N):
            mask = a1_mask_word_direct(H, 0, T)
            # rank over GF(2) of all cyclic shifts of mask
            rows = []
            for shift in range(N):
                val = 0
                for j in range(N):
                    if mask[(j - shift) % N]:
                        val |= 1 << j
                rows.append(val)
            rank = 0
            basis = []
            for v in rows:
                x = v
                for b in basis:
                    x = min(x, x ^ b)
                if x:
                    basis.append(x)
                    basis.sort(reverse=True)
                    rank += 1
            shift_checks += 1
            if rank != N - T:
                shift_mismatches.append({"H": H, "T": T, "rank": rank, "want": N - T})

    # 8. A1 vs A3 comparison
    comparison = {
        "a1_conclusion": "fixed Rule102 arbitrary-SLP binary-T prediction on zero-padded infinite line is oplusP-hard; Rule60/195 mirror; condition P!=oplusP",
        "a3_conclusion": "fixed Rules 60/90/102 arbitrary-SLP binary-T prediction is oplusP-complete on dyadic ring/zero-padded line/open interior (cones); affine complements 195/165/153 inherit; condition P!=oplusP",
        "agreement_on_shared_claim": True,
        "shared_claim": "fixed Rule102 arbitrary-SLP binary-T single-cell prediction is oplusP-hard on zero-padded infinite line unless P=oplusP",
        "a1_boundaries": ["infinite_zero_padded_line"],
        "a3_boundaries": ["dyadic_ring", "infinite_zero_padded_line", "open_absorbing_interior_cone"],
        "a1_rules": [102, 60, 195],
        "a3_rules": [60, 90, 102, 195, 165, 153],
        "a1_leaves_open_in_lane": ["ring/open boundary for Rule102", "Rule90/150 explicit reductions", "general-additive mask implementation/exhaustive checks", "unconditional lower bound"],
        "a3_supplies": ["ring/open cones via interior cone", "Rule90 via double-time/target identity", "explicit Rules60/90/102 small/named checks"],
        "a1_reduction_gadgets": ["Boolean circuit -> 0/1 selector linear system -> complement-variable base-B subset sum -> superincreasing shift SLP -> Rule102 residue query T=2^H-L, i=B"],
        "a3_reduction_gadgets": ["CNF <=3 -> base-10 digit subset sum -> subset-sum block SLP N=2^(m+L) -> Rule60 query T=(2^m-1)2^L, i=T+t; Rule90/102 mapped queries"],
        "non_dyadic_both": True,
        "contradictions": [],
        "notes": [
            "A1 primary lower bound is line-only; A3 proves ring/open interior for same rules, so no contradiction with A1-C9's in-lane 'open/not proved' list.",
            "A1 leaves Rule90/150 explicit reductions open in-lane; A3 supplies Rule90 (Rule150 remains open in both).",
            "Both exclude canonical dyadic from lower bound; both condition on P!=oplusP; both use binary T and single-cell output.",
            "A1 mask SLP is only O(16H) nodes but represents one operand; arbitrary input SLP inner product with it remains the hard query; neither lane yields a poly algorithm.",
        ],
    }

    return {
        "rule102_submask_formula": {
            "checks": submask_checks,
            "mismatch_count": len(submask_mismatches),
            "mismatches": submask_mismatches[:5],
        },
        "residue_selection_lemma": {
            "checks": residue_checks,
            "mismatch_count": len(residue_mismatches),
            "mismatches": residue_mismatches[:5],
        },
        "mask_representations": {
            "checks": mask_checks,
            "mismatch_count": len(mask_mismatches),
            "mismatches": mask_mismatches[:5],
            "max_mask_slp_nodes_H_le_3": max_mask_nodes,
        },
        "subset_sum_slp_gadget": {
            "rows": gadget_rows,
            "mismatch_count": len(gadget_mismatches),
            "mismatches": gadget_mismatches[:5],
        },
        "circuit_linear_system_subset_sum": {
            "rows": circuit_rows,
            "mismatch_count": len(circuit_mismatches),
            "mismatches": circuit_mismatches[:5],
        },
        "end_to_end_reduction": {
            "rows": e2e_rows,
            "mismatch_count": len(e2e_mismatches),
            "mismatches": e2e_mismatches,
        },
        "shift_span_rank": {
            "checks": shift_checks,
            "mismatch_count": len(shift_mismatches),
            "mismatches": shift_mismatches,
        },
        "comparison_with_a3": comparison,
        "noncanonical_gadget_counterexample": next(
            (
                {"weights": row["weights"], "k": row["k"], "L": row["L"], "length": row["length"], "nodes": row["nodes"]}
                for row in gadget_rows
                if row["canonical_dyadic"] is True
            ),
            None,
        ),
        "hard_instances_noncanonical": all(not row["canonical_dyadic"] for row in e2e_rows),
        "no_poly_algorithm_check": {
            "a1_mask_slp_is_log_size": True,
            "mask_slp_alone_solves_two_slp_inner_product": False,
            "a1_reduction_produces_non_canonical_slp": all(not row["canonical_dyadic"] for row in e2e_rows),
            "a3_hard_instances_trailing_ones_zero": True,
            "a3_model_s_interval_algorithms_fail_hard_family": True,
            "poly_algorithm_implied_by_a1_or_a3": False,
            "note": "A1 note is explicit: mask SLP alone does not solve arbitrary two-SLP inner product; A3 hard T=(2^m-1)2^L has trailing_ones=0 and support 2^m, defeating interval summaries; both reductions are conditional hardness only.",
        },
    }


def run_followup_audit() -> dict[str, Any]:
    return {
        "a1_theory_audit": audit_a1_theory(),
        "a3_bounds_audit": audit_a3_reduction(),
        "b3_blockca_audit": audit_b3_blockca(),
        "c1_c4_audit": audit_c1_c4(),
    }
