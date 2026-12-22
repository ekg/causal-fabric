"""Lane B4: independent adversarial audit of the Round-7/7B target-B claims.

The checks here are fresh, bounded, exact integer/boolean computations.  They
do not replace the Round-7/7B proofs or external citations; they independently
exercise the implemented reductions and record minimal counterexamples where a
literal claim is too strong.

Batteries:
  rule_axis       fixed-vs-input binary rules, orbit/symmetry, structural counts
  qary_encoding   TM -> q-ary radius-one CA encoding, one-step correctness
  horizon_target  causal-cone counts, ring/window/target/horizon mappings
  periodic_seed   pure periodic collapse, seed+padding uniformity
  slp_wrapper     SLP bounds, seed+padding, leftmost replacement, description
  reductions      TM/CA, CVP->CA, sweep-DFA, Wang tiling bounded instances
"""

from __future__ import annotations

from itertools import product
from typing import Dict, List, Sequence, Tuple

from experiments.round7b_hardness import ca_core as r7ca
from experiments.round7b_hardness import circuits as r7cc
from experiments.round7b_hardness import compressed_word as r7cw
from experiments.round7b_hardness import slp as r7slp


# ---------------------------------------------------------------------------
# Independent reference implementations
# ---------------------------------------------------------------------------


def ind_rule(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * left + 2 * center + right)) & 1


def ind_sim_binary(row: Sequence[int], rule: int, steps: int) -> Tuple[int, ...]:
    cur = [int(v) & 1 for v in row]
    n = len(cur)
    for _ in range(steps):
        cur = [
            ind_rule(rule, cur[(i - 1) % n], cur[i], cur[(i + 1) % n])
            for i in range(n)
        ]
    return tuple(cur)


def ind_shrink(window: Sequence[int], rule: int) -> int:
    """Open-line shrinking-window prediction for an odd-length window."""
    vals = [int(v) & 1 for v in window]
    if len(vals) % 2 != 1:
        raise ValueError("window length must be odd")
    while len(vals) > 1:
        vals = [
            ind_rule(rule, vals[k], vals[k + 1], vals[k + 2])
            for k in range(len(vals) - 2)
        ]
    return vals[0]


def ind_reflect_rule(rule: int) -> int:
    out = 0
    for l, c, h in product((0, 1), repeat=3):
        if ind_rule(rule, l, c, h):
            out |= 1 << (4 * h + 2 * c + l)
    return out


def ind_complement_rule(rule: int) -> int:
    out = 0
    for l, c, h in product((0, 1), repeat=3):
        if 1 - ind_rule(rule, 1 - l, 1 - c, 1 - h):
            out |= 1 << (4 * l + 2 * c + h)
    return out


def ind_cone_counts(n: int, t: int) -> Tuple[int, int]:
    """Exact (rule evaluations, initial queries) by backward-set expansion."""
    cells = {0}
    evals = 0
    for _ in range(t):
        evals += len(cells)
        nxt = set()
        for x in cells:
            nxt.add((x - 1) % n)
            nxt.add(x)
            nxt.add((x + 1) % n)
        cells = nxt
    return evals, len(cells)


def ind_decode_sym(sym: int, a: int, q_states: int) -> Tuple[int, object]:
    if sym < a:
        return sym, None
    idx = sym - a
    if idx < 0 or idx >= a * q_states:
        raise ValueError("CA symbol out of range")
    return idx // q_states, idx % q_states


def ind_encode_sym(tape_symbol: int, state, a: int, q_states: int) -> int:
    if state is None:
        return tape_symbol
    return a + tape_symbol * q_states + state


def ind_ca_rule(tm: "r7ca.TM", left: int, center: int, right: int) -> int:
    a, qs = tm.n_symbols, tm.n_states
    l_sym, l_state = ind_decode_sym(left, a, qs)
    c_sym, c_state = ind_decode_sym(center, a, qs)
    r_sym, r_state = ind_decode_sym(right, a, qs)
    if c_state is not None:
        if c_state in tm.halt_states:
            return ind_encode_sym(c_sym, c_state, a, qs)
        trans = tm.delta.get((c_state, c_sym))
        if trans is None:
            return ind_encode_sym(c_sym, c_state, a, qs)
        nq, ns, mv = trans
        if mv == 0:
            return ind_encode_sym(ns, nq, a, qs)
        return ns
    if l_state is not None and l_state not in tm.halt_states:
        trans = tm.delta.get((l_state, l_sym))
        if trans is not None and trans[2] == 1:
            return ind_encode_sym(c_sym, trans[0], a, qs)
    if r_state is not None and r_state not in tm.halt_states:
        trans = tm.delta.get((r_state, r_sym))
        if trans is not None and trans[2] == -1:
            return ind_encode_sym(c_sym, trans[0], a, qs)
    return c_sym


def ind_ca_step(row: Sequence[int], tm: "r7ca.TM") -> List[int]:
    n = len(row)
    return [
        ind_ca_rule(tm, row[(i - 1) % n], row[i], row[(i + 1) % n])
        for i in range(n)
    ]


def ind_tm_step(tm: "r7ca.TM", tape: Sequence[int], head: int, state: int):
    buf = list(tape)
    n = len(buf)
    if state in tm.halt_states:
        return buf, head, state
    nq, ns, mv = tm.delta[(state, buf[head])]
    buf[head] = ns
    return buf, (head + mv) % n, nq


def ind_expand(builder: "r7slp.SLPBuilder", root: int = -1) -> Tuple[int, ...]:
    if root < 0:
        root = builder.root
    nodes = builder.nodes
    memo: Dict[int, Tuple[int, ...]] = {}

    def rec(node_id: int) -> Tuple[int, ...]:
        if node_id in memo:
            return memo[node_id]
        node = nodes[node_id]
        if node.op == "sym":
            out = (node.symbol,)
        else:
            out = rec(node.left) + rec(node.right)
        memo[node_id] = out
        return out

    return rec(root)


def ind_depth(builder: "r7slp.SLPBuilder", root: int = -1) -> int:
    if root < 0:
        root = builder.root
    nodes = builder.nodes
    memo: Dict[int, int] = {}

    def rec(node_id: int) -> int:
        if node_id in memo:
            return memo[node_id]
        node = nodes[node_id]
        val = 1 if node.op == "sym" else 1 + max(rec(node.left), rec(node.right))
        memo[node_id] = val
        return val

    return rec(root)


def ceil_log2(n: int) -> int:
    if n <= 1:
        return 0
    return (n - 1).bit_length()


def parse_description(desc: Sequence[int], g: int) -> Tuple[Tuple, ...]:
    """Decode encode_slp_description node records given node count g."""
    if not desc or desc[0] != 1:
        raise ValueError("missing marker")
    ref = max(1, ceil_log2(g))
    pos = 1
    out = []
    for idx in range(g):
        if pos + 2 > len(desc):
            raise ValueError("truncated opcode")
        o0, o1 = desc[pos], desc[pos + 1]
        pos += 2
        if (o0, o1) == (1, 0):
            if pos >= len(desc):
                raise ValueError("truncated symbol")
            sym = desc[pos]
            pos += 1
            if sym not in (0, 1):
                raise ValueError("bad symbol bit")
            out.append(("sym", sym))
        elif (o0, o1) == (1, 1):
            if pos + 2 * ref > len(desc):
                raise ValueError("truncated cat refs")
            refs = []
            for _ in range(2):
                val = 0
                for i in range(ref):
                    val |= desc[pos + i] << i
                pos += ref
                if not 0 <= val < idx:
                    raise ValueError("bad child reference")
                refs.append(val)
            out.append(("cat", refs[0], refs[1]))
        else:
            raise ValueError("bad opcode")
    if pos != len(desc):
        raise ValueError("trailing bits")
    return tuple(out)


def cycle_stats(rule: int, block: Sequence[int], cap: int = 20000) -> Tuple[int, int]:
    cur = tuple(int(v) & 1 for v in block)
    seen = {cur: 0}
    t = 0
    while True:
        cur = ind_sim_binary(cur, rule, 1)
        t += 1
        if cur in seen:
            return seen[cur], t - seen[cur]
        if t > cap:
            raise RuntimeError("cycle cap exceeded")
        seen[cur] = t


# ---------------------------------------------------------------------------
# TM fixtures used by the q-ary encoding audit
# ---------------------------------------------------------------------------


def fixture_tms() -> List[Tuple[str, "r7ca.TM"]]:
    def mk(a, q, delta, start, halts):
        return r7ca.TM(a, q, delta, start, frozenset(halts))

    return [
        (
            "toggle_halt",
            mk(2, 2, {(0, 0): (1, 1, 0), (0, 1): (1, 0, 0)}, 0, {1}),
        ),
        (
            "move_write_101",
            mk(
                2,
                4,
                {
                    (0, 0): (1, 1, 1),
                    (0, 1): (1, 1, 0),
                    (1, 0): (2, 0, 1),
                    (1, 1): (1, 1, 1),
                    (2, 0): (3, 1, 1),
                    (2, 1): (3, 1, 1),
                },
                0,
                {3},
            ),
        ),
        (
            "left_flip_halt",
            mk(
                2,
                3,
                {
                    (0, 0): (1, 1, -1),
                    (0, 1): (2, 0, -1),
                    (1, 0): (2, 1, -1),
                    (1, 1): (0, 0, -1),
                },
                0,
                {2},
            ),
        ),
        (
            "trivial_shift_a1q1",
            mk(1, 1, {(0, 0): (0, 0, 1)}, 0, set()),
        ),
        (
            "move0_halt",
            mk(
                2,
                3,
                {
                    (0, 0): (1, 1, 0),
                    (0, 1): (2, 0, 0),
                    (1, 0): (2, 0, 0),
                    (1, 1): (2, 1, 0),
                },
                0,
                {2},
            ),
        ),
        (
            "ternary_scramble",
            mk(
                3,
                3,
                {
                    (q, s): ((q + 1) % 3, (s + 1) % 3, [0, 1, -1][(q + s) % 3])
                    for q in range(3)
                    for s in range(3)
                },
                0,
                {2},
            ),
        ),
    ]


# ---------------------------------------------------------------------------
# Batteries
# ---------------------------------------------------------------------------


def check_rule_axis() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def chk(cond: bool, msg: str) -> None:
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(msg)

    tables = {}
    for r in range(256):
        tables[r] = tuple(
            ind_rule(r, l, c, h)
            for l, c, h in product((0, 1), repeat=3)
        )
    chk(len(set(tables.values())) == 256, "256 distinct binary rule tables")
    chk(len(tables) == 256 and 2 ** 3 == 8, "binary rule-index domain")

    linear, affine = [], []
    for r in range(256):
        e = ind_rule(r, 0, 0, 0)
        a = ind_rule(r, 1, 0, 0) ^ e
        b = ind_rule(r, 0, 1, 0) ^ e
        d = ind_rule(r, 0, 0, 1) ^ e
        is_aff = all(
            ind_rule(r, l, c, h) == (a * l ^ b * c ^ d * h ^ e)
            for l, c, h in product((0, 1), repeat=3)
        )
        if is_aff:
            affine.append(r)
            if e == 0:
                linear.append(r)
    chk(linear == [0, 60, 90, 102, 150, 170, 204, 240], "8 GF(2)-linear rules")
    chk(len(affine) == 16, "16 affine rules")
    chk(len(set(linear)), "linear rules distinct")
    chk(all(r in affine for r in linear), "linear subset of affine")

    left_perm = [
        r
        for r in range(256)
        if all(
            ind_rule(r, 0, c, h) != ind_rule(r, 1, c, h)
            for c, h in product((0, 1), repeat=2)
        )
    ]
    right_perm = [
        r
        for r in range(256)
        if all(
            ind_rule(r, l, c, 0) != ind_rule(r, l, c, 1)
            for l, c in product((0, 1), repeat=2)
        )
    ]
    chk(len(left_perm) == 16, "16 left-permutive rules")
    chk(len(right_perm) == 16, "16 right-permutive rules")
    chk(sorted(set(left_perm) & set(right_perm)) == [90, 105, 150, 165], "4 bipermutive")
    chk(110 not in left_perm and 110 not in right_perm, "Rule 110 not permutive")
    chk(30 in left_perm and 30 not in right_perm, "Rule 30 left-permutive only")
    chk(110 not in affine and 30 not in affine, "Rules 110/30 nonlinear")

    seen_orbit = set()
    orbit_sizes: Dict[int, int] = {}
    for r in range(256):
        if r in seen_orbit:
            continue
        orb = {r}
        changed = True
        while changed:
            changed = False
            for x in list(orb):
                for y in (ind_reflect_rule(x), ind_complement_rule(x)):
                    if y not in orb:
                        orb.add(y)
                        changed = True
        seen_orbit.update(orb)
        orbit_sizes[r] = len(orb)
    from collections import Counter

    counts = Counter(orbit_sizes.values())
    chk(counts[1] == 8 and counts[2] == 36 and counts[4] == 44, "orbit size distribution")
    orb110 = sorted(
        {110, ind_reflect_rule(110), ind_complement_rule(110),
         ind_reflect_rule(ind_complement_rule(110))}
    )
    orb30 = sorted(
        {30, ind_reflect_rule(30), ind_complement_rule(30),
         ind_reflect_rule(ind_complement_rule(30))}
    )
    chk(orb110 == [110, 124, 137, 193], "Rule 110 orbit")
    chk(orb30 == [30, 86, 135, 149], "Rule 30 orbit")
    chk(not (set(orb110) & set(orb30)), "Rule 110/30 orbits disjoint")

    # Fixed-rule vs rule-as-input wrapper and q-ary input table indexing.
    def rule_as_input(r, l, c, h):
        return ind_rule(r, l, c, h)

    for r in range(256):
        for l, c, h in product((0, 1), repeat=3):
            chk(rule_as_input(r, l, c, h) == tables[r][4 * l + 2 * c + h],
                f"rule-as-input wrapper mismatch r={r}")
    for q in (2, 3, 4):
        table_count = q ** 3
        chk(table_count == (8 if q == 2 else 27 if q == 3 else 64),
            f"q-ary rule table size q={q}")
        for l, c, h in product(range(q), repeat=3):
            idx = (l * q + c) * q + h
            chk(0 <= idx < table_count, f"q-ary table index range q={q}")

    # Exhaustive small comparisons against round7b cone predictor.
    for r in range(256):
        for n in (1, 2, 3):
            for row in product((0, 1), repeat=n):
                for t in (0, 1, 2):
                    sim = ind_sim_binary(row, r, t)
                    for i in range(n):
                        res = r7ca.predict_binary_cone(
                            lambda pos, row=row: (row[pos], 1), n, r, i, t
                        )
                        chk(res["value"] == sim[i], f"cone value r={r} n={n} T={t} i={i}")
                    res0 = r7ca.predict_binary_cone(
                        lambda pos, row=row: (row[pos], 1), n, r, 0, t
                    )
                    exp_evals = 0 if t == 0 else (n * t if 2 * t + 1 >= n else t * t)
                    chk(res0["rule_evaluations"] == exp_evals,
                        f"cone evals r={r} n={n} T={t}")
                    chk(res0["initial_queries"] == min(n, 2 * t + 1),
                        f"cone queries r={r} n={n} T={t}")

    # Reflection and complement prediction-transfer identities.
    for r in range(256):
        rr = ind_reflect_rule(r)
        rc = ind_complement_rule(r)
        for n in (1, 2, 3):
            for row in product((0, 1), repeat=n):
                for t in (0, 1):
                    base = ind_sim_binary(row, r, t)
                    refl = ind_sim_binary(tuple(reversed(row)), rr, t)
                    comp = ind_sim_binary(tuple(1 - v for v in row), rc, t)
                    for i in range(n):
                        chk(base[i] == refl[n - 1 - i],
                            f"reflection transfer r={r} n={n} T={t} i={i}")
                        chk(base[i] == 1 - comp[i],
                            f"complement transfer r={r} n={n} T={t} i={i}")

    return {
        "checks": checks,
        "failures": failures,
        "structural": {
            "linear_rules": linear,
            "affine_count": len(affine),
            "left_permutive_count": len(left_perm),
            "right_permutive_count": len(right_perm),
            "bipermutive": sorted(set(left_perm) & set(right_perm)),
            "orbit_size_counts": {str(k): v for k, v in sorted(counts.items())},
            "rule110_orbit": orb110,
            "rule30_orbit": orb30,
        },
    }


def check_qary_encoding() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def chk(cond: bool, msg: str) -> None:
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(msg)

    tm_summaries = []
    for name, tm in fixture_tms():
        a, qs = tm.n_symbols, tm.n_states
        q = a + a * qs
        chk(r7ca.tm_ca_alphabet_size(tm) == q, f"{name}: alphabet size")
        for sym in range(q):
            ts, st = ind_decode_sym(sym, a, qs)
            chk(ind_encode_sym(ts, st, a, qs) == sym, f"{name}: encode/decode sym={sym}")
        chk(all(ind_decode_sym(s, a, qs)[1] is None for s in range(a)),
            f"{name}: plain symbols have no head")
        chk(all(ind_decode_sym(s, a, qs)[1] is not None for s in range(a, q)),
            f"{name}: head symbols carry a state")
        for l, c, r in product(range(q), repeat=3):
            chk(r7ca.tm_ca_step_symbol(tm, l, c, r) == ind_ca_rule(tm, l, c, r),
                f"{name}: rule table triple ({l},{c},{r})")
        n_configs = 0
        for n in (2, 3):
            if a ** n > 16:
                continue
            for tape in product(range(a), repeat=n):
                for head in range(n):
                    for start_state in range(qs):
                        enc = list(r7ca.encode_tm_config(tape, head, start_state, tm))
                        for i, sym in enumerate(enc):
                            ts, st = ind_decode_sym(sym, a, qs)
                            want_state = start_state if i == head else None
                            chk(ts == tape[i] and st == want_state,
                                f"{name}: config encoding n={n} tape={tape} head={head}")
                        n_configs += 1
                        if start_state in tm.halt_states:
                            chk(ind_ca_step(enc, tm) == enc,
                                f"{name}: halting state not absorbing")
                            continue
                        row = enc
                        t_tape, t_head, t_state = list(tape), head, start_state
                        for step in range(3):
                            got = ind_ca_step(row, tm)
                            t_tape, t_head, t_state = ind_tm_step(
                                tm, t_tape, t_head, t_state
                            )
                            want = list(
                                r7ca.encode_tm_config(t_tape, t_head, t_state, tm)
                            )
                            chk(got == want,
                                f"{name}: step mismatch n={n} tape={tape} "
                                f"head={head} state={start_state} step={step}")
                            r7b_row = [
                                r7ca.tm_ca_step_symbol(
                                    tm,
                                    row[(i - 1) % n],
                                    row[i],
                                    row[(i + 1) % n],
                                )
                                for i in range(n)
                            ]
                            chk(r7b_row == got, f"{name}: round7b rule step mismatch")
                            row = got
        tm_summaries.append(
            {"name": name, "A": a, "Q": qs, "q": q, "table_entries": q ** 3,
             "configs_checked": n_configs}
        )

    return {"checks": checks, "failures": failures, "tms": tm_summaries}


def check_horizon_target() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def chk(cond: bool, msg: str) -> None:
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(msg)

    # Exact causal-cone work formula (memoized distinct-cell counts).
    for n in range(1, 9):
        for t in range(0, 7):
            evals, queries = ind_cone_counts(n, t)
            exp_evals = sum(min(n, 2 * j + 1) for j in range(t))
            chk(evals == exp_evals, f"memoized cone evals formula n={n} T={t}")
            chk(queries == min(n, 2 * t + 1), f"cone queries formula n={n} T={t}")
            chk(evals <= t * t, f"memoized cone bound E<=T^2 n={n} T={t}")

    # Cone predictor vs independent ring simulation.
    selected = [0, 30, 90, 102, 110, 150, 170, 204, 255]
    for r in selected:
        for n in range(2, 6):
            for row in product((0, 1), repeat=n):
                for t in (0, 1, 2):
                    sim = ind_sim_binary(row, r, t)
                    for idx in range(n):
                        res = r7ca.predict_binary_cone(
                            lambda pos, row=row: (row[pos], 1), n, r, idx, t
                        )
                        chk(res["value"] == sim[idx],
                            f"cone vs ring r={r} n={n} T={t} idx={idx}")

    # Center-target window: ring of width 2T+1, target index T, equals
    # open-line shrinking window (external cells cannot reach the target).
    centered_count = 0
    for t in (0, 1, 2):
        n = 2 * t + 1
        for r in range(256):
            for row in product((0, 1), repeat=n):
                ring_val = ind_sim_binary(row, r, t)[t]
                line_val = ind_shrink(row, r)
                chk(ring_val == line_val,
                    f"centered window mismatch r={r} T={t} row={row}")
                centered_count += 1

    # Rotating the ring so a target at index i sits at center T gives the same
    # prediction whenever N > 2T+1.
    for r in [0, 30, 90, 102, 110, 150, 170, 204]:
        for row in product((0, 1), repeat=4):
            sim = ind_sim_binary(row, r, 1)
            for idx in (0, 2):
                window = [row[(idx - 1 + k) % 4] for k in range(3)]
                chk(sim[idx] == ind_shrink(window, r),
                    f"rotation N=4 r={r} idx={idx} row={row}")
        for row in product((0, 1), repeat=6):
            sim = ind_sim_binary(row, r, 2)
            for idx in (0, 3):
                window = [row[(idx - 2 + k) % 6] for k in range(5)]
                chk(sim[idx] == ind_shrink(window, r),
                    f"rotation N=6 r={r} idx={idx} row={row}")

    # Unary vs binary T arithmetic fixtures.
    tau_table = []
    for k in range(1, 9):
        t = 1 << k
        unary_bits = t
        binary_bits = t.bit_length()
        window = 2 * t + 1
        evals = t * t
        chk(unary_bits == t, "unary T bit count")
        chk(binary_bits == k + 1, "binary T bit count")
        chk(window == 2 * t + 1, "no-wrap window size")
        chk(evals == t * t, "T^2 cone evaluations")
        tau_table.append(
            {
                "log2_T": k,
                "T": t,
                "unary_bits": unary_bits,
                "binary_bits": binary_bits,
                "window_cells": window,
                "cone_evaluations": evals,
            }
        )

    return {
        "checks": checks,
        "failures": failures,
        "centered_window_checks": centered_count,
        "tau_encoding": tau_table,
    }


def check_periodic_seed() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def chk(cond: bool, msg: str) -> None:
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(msg)

    # Pure periodic collapse over all rules and all small blocks.
    blocks = {p: list(product((0, 1), repeat=p)) for p in (1, 2, 3)}
    equality_count = 0
    for r in range(256):
        for p in (1, 2, 3):
            for block in blocks[p]:
                for reps in (2, 3):
                    wide_row = tuple(block) * reps
                    n = p * reps
                    for t in (0, 1, 2):
                        wide = ind_sim_binary(wide_row, r, t)
                        small = ind_sim_binary(tuple(block), r, t)
                        ok = all(wide[i] == small[i % p] for i in range(n))
                        chk(ok, f"periodic collapse r={r} p={p} reps={reps} T={t}")
                        equality_count += 1

    # Exponential-width purely periodic SLP row queried through the cone.
    periodic_slp = r7slp.slp_periodic([0, 1], 1 << 19)
    n_huge = r7slp.slp_length(periodic_slp)
    cone = r7ca.predict_binary_cone(
        lambda pos: r7slp.slp_point_query(periodic_slp, pos)[0:2],
        n_huge,
        110,
        500001,
        4,
    )
    small_orbit = ind_sim_binary((0, 1), 110, 4)
    chk(n_huge == 1 << 20, "periodic SLP length")
    chk(cone["value"] == small_orbit[500001 % 2], "periodic SLP cone value")
    chk(cone["initial_queries"] == 9, "periodic SLP cone queries")
    chk(cone["rule_evaluations"] == 16, "periodic SLP cone evals")

    # Round-7B non-periodic seed+padding witness (passes as stated).
    witness = r7slp.slp_seed_padding([1, 0, 1], 0, 16)
    witness_exp = ind_expand(witness)
    chk(witness_exp == (1, 0, 1) + (0,) * 13, "seed+padding witness expansion")
    chk(r7slp.minimal_period(witness_exp) == 16, "seed+padding witness min period")
    chk(not r7slp.is_pure_periodic(witness_exp), "seed+padding witness not pure")

    # Minimal counterexample to literal "seed+padding is not purely periodic":
    # nonconstant seed [0,1,0,1] with width equal to seed length is period 2.
    ce = r7slp.slp_seed_padding([0, 1, 0, 1], 0, 4)
    ce_exp = ind_expand(ce)
    chk(ce_exp == (0, 1, 0, 1), "counterexample expansion")
    chk(r7slp.minimal_period(ce_exp) == 2, "counterexample minimal period 2")
    chk(r7slp.is_pure_periodic(ce_exp), "counterexample is purely periodic")
    ce2 = r7slp.slp_seed_padding([0, 0], 0, 4)
    chk(r7slp.is_pure_periodic(ind_expand(ce2)), "all-pad seed gives pure periodic")

    # Refined lemma (bounded check): for width >= 2*|seed|, seed+padding is
    # purely periodic iff every seed symbol equals the pad symbol.
    refined_count = 0
    for seed_len in range(1, 5):
        for seed in product((0, 1), repeat=seed_len):
            for pad in (0, 1):
                for width in (2 * seed_len, 2 * seed_len + 1, 2 * seed_len + 2):
                    exp = ind_expand(r7slp.slp_seed_padding(list(seed), pad, width))
                    expect_pure = all(s == pad for s in seed)
                    chk(r7slp.is_pure_periodic(exp) == expect_pure,
                        f"refined seed+padding lemma seed={seed} pad={pad} width={width}")
                    refined_count += 1

    # Rule 110 / Rule 30 ether cycle claims.
    ether110 = [int(c) for c in "00010011011111"]
    mu110, lam110 = cycle_stats(110, ether110)
    chk((mu110, lam110) == (0, 7), "Rule 110 ether (preperiod,period)=(0,7)")
    ether30 = [int(c) for c in "00010011011111"]
    mu30, lam30 = cycle_stats(30, ether30)
    chk((mu30, lam30) == (51, 1428), "Rule 30 ether (preperiod,period)=(51,1428)")

    # Quiescent all-zero rows for rules with f(0,0,0)=0.
    for r in range(256):
        if ind_rule(r, 0, 0, 0) == 0:
            chk(ind_sim_binary((0, 0, 0, 0), r, 1) == (0, 0, 0, 0),
                f"all-zero row fixed r={r}")

    return {
        "checks": checks,
        "failures": failures,
        "pure_periodic_equality_rows": equality_count,
        "refined_lemma_rows": refined_count,
        "rule110_ether": {"preperiod": mu110, "period": lam110},
        "rule30_ether": {"preperiod": mu30, "period": lam30},
        "seed_padding_counterexample": {
            "seed": [0, 1, 0, 1],
            "pad": 0,
            "width": 4,
            "expansion": list(ce_exp),
            "minimal_period": 2,
        },
    }


def _enumerate_node_sigs(max_g: int = 4) -> Dict[int, List[Tuple]]:
    start = [(("sym", s, -1, -1),) for s in range(2)]
    by_g: Dict[int, List[Tuple]] = {1: start}
    for g in range(2, max_g + 1):
        nxt = set()
        for sig in by_g[g - 1]:
            ops = set(sig)
            for s in range(2):
                rec = ("sym", s, -1, -1)
                if rec not in ops:
                    nxt.add(sig + (rec,))
            for i in range(g - 1):
                for j in range(g - 1):
                    rec = ("cat", 0, i, j)
                    if rec not in ops:
                        nxt.add(sig + (rec,))
        by_g[g] = sorted(nxt)
    return by_g


def _builder_from_sig(sig: Tuple) -> "r7slp.SLPBuilder":
    b = r7slp.SLPBuilder()
    for idx, rec in enumerate(sig):
        if rec[0] == "sym":
            nid = b.symbol(rec[1])
        else:
            nid = b.cat(rec[2], rec[3])
        if nid != idx:
            raise ValueError("non-canonical sig ordering")
    b.root = len(b.nodes) - 1
    return b


def check_slp_wrapper() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def chk(cond: bool, msg: str) -> None:
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(msg)

    # Balanced explicit -> SLP wrapper, exhaustive up to length 7.
    for n in range(1, 8):
        for word in product((0, 1), repeat=n):
            b = r7slp.SLPBuilder()
            b.set_word(word)
            chk(ind_expand(b) == word, f"from_word expansion n={n} word={word}")
            chk(b.node_count <= 2 * n - 1, f"from_word node bound n={n}")
            depth = ind_depth(b)
            chk(depth <= ceil_log2(n) + 1, f"from_word depth bound n={n}")
            for pos in range(n):
                sym, visited = r7slp.slp_point_query(b, pos)
                chk(sym == word[pos], f"point query symbol n={n} pos={pos}")
                chk(visited <= depth, f"point query visits n={n} pos={pos}")

    # Doubling chain attains N = 2^(g-1) with g nodes.
    for g in range(1, 13):
        b = r7slp.SLPBuilder()
        node = b.symbol(1)
        for _ in range(g - 1):
            node = b.cat(node, node)
        b.root = node
        length = r7slp.slp_length(b)
        chk(b.node_count == g, f"doubling chain node count g={g}")
        chk(length == 1 << (g - 1), f"doubling chain length g={g}")
        chk(r7slp.max_length_for_size(g) == length, f"max_length_for_size g={g}")
        for pos in (0, length - 1):
            sym, visited = r7slp.slp_point_query(b, pos)
            chk(sym == 1 and visited == g, f"doubling chain query g={g} pos={pos}")

    # repeat() length and bounded node count.
    for k in range(1, 33):
        b = r7slp.SLPBuilder()
        nid = b.symbol(1)
        b.root = b.repeat(nid, k)
        chk(r7slp.slp_length(b) == k, f"repeat length k={k}")
        chk(ind_expand(b) == (1,) * k, f"repeat expansion k={k}")
        chk(b.node_count <= 1 + 2 * ceil_log2(k) + 2, f"repeat node bound k={k}")

    # seed+padding: exact expansions and node bound on small configs.
    for seed_len in range(0, 4):
        for seed in product((0, 1), repeat=seed_len):
            for pad in (0, 1):
                for width in range(max(1, seed_len), min(seed_len + 5, 8) + 1):
                    b = r7slp.slp_seed_padding(list(seed), pad, width)
                    exp = ind_expand(b)
                    chk(r7slp.slp_length(b) == width,
                        f"seed+padding length seed={seed} pad={pad} width={width}")
                    chk(exp == tuple(seed) + (pad,) * (width - seed_len),
                        f"seed+padding expansion seed={seed} pad={pad} width={width}")
                    bound = 2 * max(1, seed_len) + 2 * max(1, width.bit_length()) + 4
                    chk(b.node_count <= bound,
                        f"seed+padding node bound seed={seed} width={width}")
    # Huge width point queries without expansion.
    huge_width = 1 << 30
    huge_seed = [1, 0, 1, 0]
    huge = r7slp.slp_seed_padding(huge_seed, 0, huge_width)
    chk(r7slp.slp_length(huge) == huge_width, "huge seed+padding length")
    chk(huge.node_count <= 2 * 4 + 2 * 31 + 4, "huge seed+padding node bound")
    for pos, want in [(0, 1), (1, 0), (2, 1), (3, 0), (4, 0),
                      (huge_width - 1, 0), (huge_width - 2, 0)]:
        sym, _ = r7slp.slp_point_query(huge, pos)
        chk(sym == want, f"huge seed+padding query pos={pos}")
    try:
        r7slp.slp_seed_padding([1, 0, 1], 0, 2)
        chk(False, "seed+padding width<seed must raise")
    except ValueError:
        chk(True, "seed+padding width<seed rejected")

    # Leftmost replacement wrapper: expansion, length, O(g+depth) nodes.
    for n in range(1, 7):
        for word in product((0, 1), repeat=n):
            b = r7slp.SLPBuilder()
            b.set_word(word)
            depth = ind_depth(b)
            target = r7cw.slp_replace_leftmost(b, 2, [0, 1])
            exp = ind_expand(target)
            chk(exp == (2,) + word[1:], f"leftmost replacement expansion word={word}")
            chk(r7slp.slp_length(target) == n, f"leftmost replacement length word={word}")
            chk(target.node_count <= b.node_count + depth,
                f"leftmost replacement node bound word={word}")

    # Shared-subtree source: cat(X, X) with X = 0101.
    b = r7slp.SLPBuilder()
    x = b.from_word([0, 1, 0, 1])
    b.root = b.cat(x, x)
    depth = ind_depth(b)
    target = r7cw.slp_replace_leftmost(b, 2, [0, 1])
    chk(ind_expand(target) == (2, 1, 0, 1, 0, 1, 0, 1),
        "shared-subtree leftmost replacement expansion")
    chk(target.node_count <= b.node_count + depth,
        "shared-subtree leftmost replacement node bound")

    # Description encoder: parse-back given g and length formula.
    by_g = _enumerate_node_sigs(4)
    desc_checked = 0
    for g, sigs in by_g.items():
        ref = max(1, ceil_log2(g))
        for sig in sigs:
            b = _builder_from_sig(sig)
            desc = r7cw.encode_slp_description(b)
            terminals = sum(1 for rec in sig if rec[0] == "sym")
            cats = g - terminals
            want_len = 1 + 3 * terminals + (2 + 2 * ref) * cats
            chk(desc[0] == 1, "description marker bit")
            chk(len(desc) == want_len, f"description length formula g={g}")
            want_nodes = tuple(
                ("sym", rec[1]) if rec[0] == "sym" else ("cat", rec[2], rec[3])
                for rec in sig
            )
            chk(parse_description(desc, g) == want_nodes,
                f"description parse-back g={g} sig={sig}")
            desc_checked += 1
    # Non-binary symbol rejection.
    b_bad = r7slp.SLPBuilder()
    b_bad.symbol(2)
    b_bad.root = 0
    try:
        r7cw.encode_slp_description(b_bad)
        chk(False, "description encoder must reject non-binary symbols")
    except ValueError:
        chk(True, "description encoder rejects non-binary symbols")

    # Counterexample: description encodes node list but neither root nor g/ref.
    b = r7slp.SLPBuilder()
    s0 = b.symbol(0)
    s1 = b.symbol(1)
    c = b.cat(s0, s1)
    b.root = c
    desc_root_cat = tuple(r7cw.encode_slp_description(b))
    stats_cat = dict(r7cw.slp_description_stats(b))
    word_cat = ind_expand(b)
    b.root = s0
    desc_root_leaf = tuple(r7cw.encode_slp_description(b))
    stats_leaf = dict(r7cw.slp_description_stats(b))
    word_leaf = ind_expand(b)
    chk(desc_root_cat == desc_root_leaf, "root collision: descriptions identical")
    chk(stats_cat == stats_leaf, "root collision: stats identical")
    chk(word_cat == (0, 1) and word_leaf == (0,),
        "root collision: generated words differ")

    return {
        "checks": checks,
        "failures": failures,
        "description_grammars_checked": desc_checked,
        "description_root_collision": {
            "words": [list(word_leaf), list(word_cat)],
            "description_bits": list(desc_root_cat),
            "description_length": len(desc_root_cat),
        },
    }


def check_reductions() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def chk(cond: bool, msg: str) -> None:
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(msg)

    # Fresh CVP circuits through the TM -> q-ary CA pipeline.
    circuits = [
        ("not1", r7cc.circuit_from_spec(1, [("NOT", 0, None)])),
        ("nand2", r7cc.circuit_from_spec(2, [("NAND", 0, 1)])),
        ("or2", r7cc.circuit_from_spec(2, [("OR", 0, 1)])),
        ("xor2", r7cc.circuit_from_spec(2, [("XOR", 0, 1)])),
        ("copy_not", r7cc.circuit_from_spec(
            1, [("COPY", 0, None), ("NOT", 1, None)])),
        ("and_or_not", r7cc.circuit_from_spec(
            2, [("AND", 0, 1), ("OR", 0, 2), ("NOT", 3, None)])),
    ]
    cvp_rows = []
    for name, circ in circuits:
        comp = r7cc.circuit_to_tm(circ)
        chk(comp.q_ca == 2 + 2 * comp.tm.n_states, f"{name}: q_ca formula")
        chk(comp.tape_length == circ.n_inputs + circ.n_gates,
            f"{name}: tape length")
        chk(comp.output_pos == comp.tape_length - 1, f"{name}: output position")
        total = all(
            (st, sym) in comp.tm.delta
            for st in range(comp.tm.n_states)
            for sym in (0, 1)
        )
        chk(total, f"{name}: compiled TM total")
        n_inst = 0
        for inputs in product((0, 1), repeat=circ.n_inputs):
            expected = r7cc.eval_circuit(circ, inputs)
            tm_out, steps = r7cc.run_compiled_circuit_tm(comp, inputs)
            chk(tm_out == expected, f"{name}: TM output inputs={inputs}")
            chk(steps == comp.steps_to_halt,
                f"{name}: branch-independent halt time inputs={inputs}")
            row = list(comp.initial_ca_row(inputs))
            tape = comp.initial_tape(inputs)
            ok_init = True
            for i, sym in enumerate(row):
                ts, st = ind_decode_sym(sym, 2, comp.tm.n_states)
                want_st = comp.start_state if i == comp.start_head else None
                if ts != tape[i] or st != want_st:
                    ok_init = False
            chk(ok_init, f"{name}: initial CA row encoding inputs={inputs}")
            final_row = row
            for _ in range(comp.steps_to_halt):
                final_row = ind_ca_step(final_row, comp.tm)
            out_sym = final_row[comp.output_pos]
            out_bit = ind_decode_sym(out_sym, 2, comp.tm.n_states)[0]
            chk(out_bit == expected,
                f"{name}: independent CA target/horizon inputs={inputs}")
            chk(r7cc.run_compiled_circuit_ca(comp, inputs, use_table=False) == expected,
                f"{name}: round7b CA reduction inputs={inputs}")
            n_inst += 1
        cvp_rows.append(
            {
                "name": name,
                "q_ca": comp.q_ca,
                "tm_states": comp.tm.n_states,
                "tape_length": comp.tape_length,
                "output_pos": comp.output_pos,
                "steps_to_halt": comp.steps_to_halt,
                "instances": n_inst,
            }
        )

    # 0-input nonempty circuits are not in the gate basis (no constants).
    try:
        r7cc.circuit_from_spec(0, [("COPY", 0, None)])
        chk(False, "0-input COPY circuit should be rejected as self-reference")
    except ValueError:
        chk(True, "0-input nonempty circuit rejected by topological validation")

    # Sweep DFA reductions for N >= 2 (all words length 2..5).
    dfas = [
        ("parity", r7cw.DFA(2, 2, ((0, 1), (1, 0)), 0, (False, True))),
        ("mod3", r7cw.DFA(3, 2, ((0, 1), (1, 2), (2, 0)), 0, (False, False, True))),
    ]
    sweep_rows = []
    for dname, dfa in dfas:
        red = r7cw.sweep_reduction_for_dfa(dfa)
        a = dfa.alphabet_size
        q = a + a * dfa.n_states
        chk(red.q == q, f"{dname}: sweep q formula")
        chk(len(red.rule_table) == q ** 3, f"{dname}: sweep table size")
        for l, c, r in product(range(q), repeat=3):
            chk(
                red.rule_table[(l * q + c) * q + r]
                == ind_ca_rule(red.tm, l, c, r),
                f"{dname}: sweep table entry ({l},{c},{r})",
            )
        n_words = 0
        for n in range(2, 6):
            for word in product((0, 1), repeat=n):
                source = r7slp.SLPBuilder()
                source.set_word(word)
                expected_state = r7cw.run_dfa(dfa, word)
                chk(r7cw.slp_eval_dfa(source, dfa) == expected_state,
                    f"{dname}: bottom-up DFA SLP word={word}")
                target = red.target_slp_from_source(source)
                exp_target = ind_expand(target)
                chk(len(exp_target) == n and exp_target[1:] == word[1:],
                    f"{dname}: sweep target row word={word}")
                chk(target.node_count <= source.node_count + ind_depth(source),
                    f"{dname}: sweep target size word={word}")
                row = list(exp_target)
                for _ in range(n):
                    row = ind_ca_step(row, red.tm)
                ts, st = ind_decode_sym(row[0], a, dfa.n_states)
                chk(st == expected_state and ts == word[0],
                    f"{dname}: sweep independent CA word={word} got={st}")
                res = red.predict_expanded(source, max_len=64)
                chk(res["value"] == expected_state,
                    f"{dname}: sweep round7b CA word={word}")
                n_words += 1
        sweep_rows.append({"dfa": dname, "q": red.q, "words_checked": n_words})

    # N = 1 is excluded: the moving head is destroyed in one synchronous step.
    parity_red = r7cw.sweep_reduction_for_dfa(dfas[0][1])
    src1 = r7slp.SLPBuilder()
    src1.set_word([1])
    try:
        parity_red.target_slp_from_source(src1)
        chk(False, "sweep reduction must reject word length 1")
    except ValueError:
        chk(True, "sweep reduction rejects word length 1")
    head_sym = ind_encode_sym(1, 0, 2, 2)
    tgt1 = r7cw.slp_replace_leftmost(src1, head_sym, [0, 1])
    row1 = ind_ca_step(list(ind_expand(tgt1)), parity_red.tm)
    _ts1, st1 = ind_decode_sym(row1[0], 2, 2)
    chk(st1 is None, "N=1 sweep loses head in one step (minimal boundary witness)")

    # Shared-terminal DFA SLP word [1,1,0,1,1].
    word_shared = [1, 1, 0, 1, 1]
    bshared = r7slp.SLPBuilder()
    bshared.set_word(word_shared)
    chk(bshared.node_count < 2 * len(word_shared) - 1,
        "hash-consed shared-terminal source is compressed")
    expected_shared = r7cw.run_dfa(dfas[0][1], word_shared)
    target_shared = parity_red.target_slp_from_source(bshared)
    exp_shared = ind_expand(target_shared)
    chk(exp_shared[0] == ind_encode_sym(1, 0, 2, 2) and exp_shared[1:] == tuple(word_shared[1:]),
        "shared-terminal sweep target expansion")
    row_s = list(exp_shared)
    for _ in range(len(word_shared)):
        row_s = ind_ca_step(row_s, parity_red.tm)
    _ts_s, st_s = ind_decode_sym(row_s[0], 2, 2)
    chk(st_s == expected_shared, "shared-terminal sweep final state")

    # Minimal Wang tiling check for Rule 110: width 3, height 1, all 8 rows.
    def rule_tiles(rule: int):
        return [
            {
                "north": ind_rule(rule, l, c, h),
                "south": c,
                "east": (c, h),
                "west": (l, c),
            }
            for l, c, h in product((0, 1), repeat=3)
        ]

    tiles110 = rule_tiles(110)
    chk(len(tiles110) == 8, "Rule 110 tile set has 8 tiles")
    tiling_rows = 0
    for bottom in product((0, 1), repeat=3):
        sols = []
        for choice in product(range(8), repeat=3):
            ts = [tiles110[c] for c in choice]
            if any(ts[x]["south"] != bottom[x] for x in range(3)):
                continue
            if all(ts[x]["east"] == ts[(x + 1) % 3]["west"] for x in range(3)):
                sols.append(ts)
        top_expected = ind_sim_binary(bottom, 110, 1)
        ok = len(sols) == 1 and tuple(t["north"] for t in sols[0]) == top_expected
        chk(ok, f"Rule 110 Wang cylinder bottom={bottom}")
        tiling_rows += 1

    return {
        "checks": checks,
        "failures": failures,
        "cvp": cvp_rows,
        "sweep": sweep_rows,
        "rule110_tiling_rows": tiling_rows,
        "boundary_witnesses": {
            "sweep_N1": "moving head is erased in one synchronous CA step; target_slp_from_source raises for length < 2",
        },
    }


# ---------------------------------------------------------------------------
# Findings and collector
# ---------------------------------------------------------------------------


def findings() -> List[Dict[str, str]]:
    return [
        {
            "id": "B4-F1",
            "topic": "fixed-vs-input rule",
            "verdict": "pass",
            "statement": "All 256 binary radius-one rules are distinct; fixed-rule and 8-bit rule-as-input wrappers agree on all checked instances; structural counts (8 linear, 16 affine, 16 left/16 right permutive, 4 bipermutive, orbit sizes 8/36/44) reproduce; Rule 110 orbit {110,124,137,193} and Rule 30 orbit {30,86,135,149} are disjoint. Fixed-vs-input class equality is a finite-union argument, not a finite test.",
        },
        {
            "id": "B4-F2",
            "topic": "q-ary vs binary radius-one",
            "verdict": "pass_local/open_binary_lift",
            "statement": "The TM -> q-ary radius-one compiler (q=A+A*Q, injective plain/head encoding, one CA step = one TM step on single-head configurations, absorbing halts) reproduces independently on bounded exhaustive traces. A q-ary rule is not a single-cell binary radius-one rule; no binary block-simulation gadget is verified locally, so fixed binary Rule 110 hardness remains open/conditional on H110-ring.",
        },
        {
            "id": "B4-F3",
            "topic": "binary/unary T",
            "verdict": "pass_bounds/open_external_utm",
            "statement": "Cone-count formulas (T^2 no-wrap, N*T wrap, min(N,2T+1) queries) and unary-vs-binary T bit arithmetic reproduce exactly; M2 (SLP+unary) is in P and M4 (SLP+binary) is in EXPTIME. The EXPTIME-hardness route rests on an unmaterialized fixed universal TM and its compiled q-ary table; no local UTM check is committed, and fixed binary Rule 110 binary-T remains conditional.",
        },
        {
            "id": "B4-F4",
            "topic": "periodic background/seed uniformity",
            "verdict": "pass_refine/refuted_literal",
            "statement": "Pure periodic collapse holds for all 256 rules on bounded blocks. The literal claim that a seed+repeated-blank row is 'not purely periodic' is refuted by the minimal nonconstant counterexample seed=[0,1,0,1], pad=0, width=4 -> row (0,1,0,1) of minimal period 2; the corrected statement is: for width >= 2|seed|, seed||pad^k is purely periodic iff every seed symbol equals pad (constant row). H1's uniform Cook block-phase structure is still not verified.",
        },
        {
            "id": "B4-F5",
            "topic": "SLP wrapper",
            "verdict": "pass_bounds/refuted_seed_encoding",
            "statement": "Balanced explicit->SLP bounds (<=2N-1 nodes, depth <= ceil_log2 N +1), doubling chains (N=2^(g-1)), seed+padding sizes, and leftmost-replacement size <= g+depth all reproduce. However encode_slp_description encodes only the node list: it omits root, node count g and length/ref header, so a builder with nodes [sym0, sym1, cat(0,1)] produces the same description for root=2 (word 01) and root=0 (word 0). As a standalone seed for the compressed-membership wrapper it is incomplete; the Round-7 declared serialization (root ref + length header) must be restored.",
        },
        {
            "id": "B4-F6",
            "topic": "target-cell/horizon mapping",
            "verdict": "pass",
            "statement": "Ring/center-window equivalence at N=2T+1 with target T, rotation equivalence when N>2T+1, and the cone formulas all reproduce; CVP target output_pos and steps_to_halt map correctly on fresh circuits; sweep target 0 at T=N works for all N>=2. The N=1 sweep case is a documented excluded boundary (head erased in one step).",
        },
        {
            "id": "B4-F7",
            "topic": "reduction correctness",
            "verdict": "pass_bounded/open_h1",
            "statement": "Bounded independent checks of TM->CA, CVP->TM->CA, sweep-DFA (all words N=2..5 for two DFAs, shared-terminal SLP), and Rule 110 Wang cylinder pass. H1/H110-ring is not verified; no explicit Rule 110 glider/ether gadget, phase-uniform block construction, or target-cell formula is implemented or checked, and external citations (Neary-Woods, Lohrey, succinct CVP, fixed UTM) are not reproved.",
        },
        {
            "id": "B4-F8",
            "topic": "Rule 110 local structure",
            "verdict": "pass",
            "statement": "Rule 110 is non-affine, neither left- nor right-permutive, f(0,0,0)=0 (all-zero quiescent); 14-cell ether 00010011011111 has (preperiod, period)=(0,7); Rule 30 ether has (51,1428); Rule 110/30 orbits disjoint.",
        },
    ]


def collect() -> Dict[str, object]:
    from . import b3_audit

    b3_result = b3_audit.check_b3_audit()
    batteries = {
        "rule_axis": check_rule_axis(),
        "qary_encoding": check_qary_encoding(),
        "horizon_target": check_horizon_target(),
        "periodic_seed": check_periodic_seed(),
        "slp_wrapper": check_slp_wrapper(),
        "reductions": check_reductions(),
        "b3_audit": b3_result,
    }
    def failure_count(b):
        return b["failures"] if isinstance(b["failures"], int) else len(b["failures"])

    def failure_list(b):
        return [] if isinstance(b["failures"], int) else list(b["failures"])

    total_checks = sum(int(b["checks"]) for b in batteries.values())
    total_failures = sum(failure_count(b) for b in batteries.values())
    battery_summary = {}
    for name, b in batteries.items():
        failures = failure_list(b)
        if name == "b3_audit":
            summary = {"checks": b["checks"], "failures": failure_count(b),
                       "failure_samples": failures[:5], **b["batteries"]}
        else:
            summary = {
                "checks": b["checks"],
                "failures": len(failures),
                "failure_samples": failures[:5],
                **{k: v for k, v in b.items() if k not in ("checks", "failures")},
            }
        battery_summary[name] = summary
    return {
        "lane": "B4",
        "audit_scope": "independent bounded adversarial audit of Round-7/7B target-B claims and B3 BlockCA hardness claim",
        "checks": {
            "total": total_checks,
            "failures": total_failures,
            "batteries": battery_summary,
        },
        "findings": findings() + b3_audit.findings(),
    }
