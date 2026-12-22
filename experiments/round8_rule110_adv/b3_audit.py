"""Lane B4 follow-up: independent adversarial audit of lane B3 BlockCA hardness.

B3 (experiments/round8_nonlinear_hardness, commit 89d9eba) claims a
comparable hardness result for "another nonlinear CA": fixed binary block CA
BlockCA(b>=2) with P/PSPACE/EXPTIME completeness under a standard fixed-UTM
hypothesis H-UTM.  This module reimplements the mathematical objects from
scratch (no B3 imports) and checks the encoding, the direct-simulation
obstruction, the fixed width/table arithmetic, the SLP recoding, and the
target-B wording/gaps.

All checks are exact bounded integer/boolean computations.
"""

from __future__ import annotations

from itertools import permutations, product
from typing import Callable, Dict, List, Sequence, Tuple

from experiments.round7b_hardness import ca_core as r7ca
from experiments.round7b_hardness import circuits as r7cc
from experiments.round7b_hardness import slp as r7slp

from . import audit_checks as ac


# ---------------------------------------------------------------------------
# Independent reference implementations
# ---------------------------------------------------------------------------


def ind_qary_sim(row: Sequence[int], q: int, rule_fn, steps: int) -> Tuple[int, ...]:
    cur = [int(v) for v in row]
    n = len(cur)
    for v in cur:
        if not 0 <= v < q:
            raise ValueError("symbol outside q-ary alphabet")
    for _ in range(steps):
        cur = [
            int(rule_fn(cur[(i - 1) % n], cur[i], cur[(i + 1) % n]))
            for i in range(n)
        ]
    return tuple(cur)


def ind_block_rule(q: int, b: int, rule_fn, left: int, center: int, right: int) -> int:
    qblock = 1 << b
    for value in (left, center, right):
        if not 0 <= value < qblock:
            raise ValueError("block symbol outside 2^b")
    if left < q and center < q and right < q:
        out = int(rule_fn(left, center, right))
        if not 0 <= out < q:
            raise ValueError("q-ary rule output outside q")
        return out
    return 0


def ind_block_sim(
    row_blocks: Sequence[int], q: int, b: int, rule_fn, steps: int
) -> Tuple[int, ...]:
    qblock = 1 << b
    cur = [int(v) for v in row_blocks]
    for v in cur:
        if not 0 <= v < qblock:
            raise ValueError("block symbol outside 2^b")
    for _ in range(steps):
        cur = [
            ind_block_rule(
                q, b, rule_fn, cur[(i - 1) % len(cur)], cur[i],
                cur[(i + 1) % len(cur)],
            )
            for i in range(len(cur))
        ]
    return tuple(cur)


def ind_encode_bits(blocks: Sequence[int], b: int) -> Tuple[int, ...]:
    bits: List[int] = []
    for value in blocks:
        if not 0 <= value < (1 << b):
            raise ValueError("block symbol out of range")
        bits.extend((value >> j) & 1 for j in range(b))
    return tuple(bits)


def ind_decode_bits(bits: Sequence[int], b: int) -> Tuple[int, ...]:
    if len(bits) % b:
        raise ValueError("bit length not divisible by block width")
    out = []
    for start in range(0, len(bits), b):
        value = 0
        for j in range(b):
            value |= (int(bits[start + j]) & 1) << j
        out.append(value)
    return tuple(out)


def ind_bits_step(bits: Sequence[int], rule: int) -> Tuple[int, ...]:
    n = len(bits)
    return tuple(
        ac.ind_rule(
            rule,
            int(bits[(i - 1) % n]) & 1,
            int(bits[i]) & 1,
            int(bits[(i + 1) % n]) & 1,
        )
        for i in range(n)
    )


def ind_center_block_after_binary_step(
    symbols: Sequence[int], phi_codes: Sequence[int], width: int, rule: int
) -> int:
    if len(symbols) != 3:
        raise ValueError("need three symbols")
    bits: List[int] = []
    for symbol in symbols:
        code = int(phi_codes[symbol])
        bits.extend((code >> j) & 1 for j in range(width))
    stepped = ind_bits_step(bits, rule)
    value = 0
    for j in range(width):
        value |= stepped[width + j] << j
    return value


def ind_anf_degree(truth_table: Sequence[int], nvars: int) -> int:
    size = 1 << nvars
    if len(truth_table) != size:
        raise ValueError("truth table length mismatch")
    arr = [int(v) & 1 for v in truth_table]
    for j in range(nvars):
        bit = 1 << j
        for mask in range(size):
            if mask & bit:
                arr[mask] ^= arr[mask ^ bit]
    degree = 0
    for mask, coeff in enumerate(arr):
        if coeff:
            degree = max(degree, mask.bit_count())
    return degree


def ind_block_rule_anf_max_degree(q: int, b: int, rule_fn) -> int:
    qblock = 1 << b
    nvars = 3 * b
    max_degree = 0
    for out_bit in range(b):
        tt = [0] * (1 << nvars)
        for left, center, right in product(range(qblock), repeat=3):
            out = ind_block_rule(q, b, rule_fn, left, center, right)
            mask = left | (center << b) | (right << (2 * b))
            tt[mask] = (out >> out_bit) & 1
        max_degree = max(max_degree, ind_anf_degree(tt, nvars))
    return max_degree


def ceil_log2(n: int) -> int:
    return 0 if n <= 1 else (n - 1).bit_length()


def ind_recode_block_slp(builder: "r7slp.SLPBuilder", b: int) -> "r7slp.SLPBuilder":
    if builder.root < 0:
        raise ValueError("empty grammar")
    qblock = 1 << b
    target = r7slp.SLPBuilder()
    memo: Dict[int, int] = {}

    def bits_node(code: int) -> int:
        if not 0 <= code < qblock:
            raise ValueError("block symbol out of range")
        bits = [(code >> j) & 1 for j in range(b)]

        def build(lo: int, hi: int) -> int:
            if hi - lo == 1:
                return target.symbol(bits[lo])
            mid = (lo + hi) // 2
            return target.cat(build(lo, mid), build(mid, hi))

        return build(0, b)

    def rec(node_id: int) -> int:
        if node_id in memo:
            return memo[node_id]
        node = builder.nodes[node_id]
        if node.op == "sym":
            out = bits_node(int(node.symbol))
        else:
            out = target.cat(rec(node.left), rec(node.right))
        memo[node_id] = out
        return out

    target.root = rec(builder.root)
    return target


# ---------------------------------------------------------------------------
# Battery 1: exact q-ary -> BlockCA(b) encoding and table arithmetic
# ---------------------------------------------------------------------------


def check_block_encoding() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def chk(cond: bool, msg: str) -> None:
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(msg)

    # q=2, b=1: all 256 binary rules equal BlockCA(1) rules.
    for r in range(256):
        fn = lambda l, c, h, r=r: ac.ind_rule(r, l, c, h)
        for l, c, h in product((0, 1), repeat=3):
            chk(ind_block_rule(2, 1, fn, l, c, h) == fn(l, c, h),
                f"q=2 b=1 table r={r}")
        for n in (1, 2, 3):
            for row in product((0, 1), repeat=n):
                for t in (0, 1, 2):
                    qary = ac.ind_sim_binary(row, r, t)
                    block = ind_block_sim(row, 2, 1, fn, t)
                    chk(qary == block, f"q=2 b=1 traj r={r} n={n} T={t}")

    # Selected nonlinear q-ary rules on all small rows.
    def rule_add(q):
        return lambda l, c, h: (l + 2 * c + 3 * h) % q

    def rule_mul(q):
        return lambda l, c, h: (l * c + h * h + c + 1) % q

    def rule_bitwise(binary_rule, b):
        def fn(l, c, h):
            out = 0
            for j in range(b):
                bit = ac.ind_rule(
                    binary_rule, (l >> j) & 1, (c >> j) & 1, (h >> j) & 1
                )
                out |= bit << j
            return out
        return fn

    selected = [
        (3, 2, rule_add(3)),
        (3, 2, rule_mul(3)),
        (4, 2, rule_add(4)),
        (4, 2, rule_mul(4)),
        (4, 2, rule_bitwise(30, 2)),
        (5, 3, rule_add(5)),
        (5, 3, rule_mul(5)),
        (8, 3, rule_add(8)),
        (8, 3, rule_mul(8)),
        (8, 3, rule_bitwise(30, 3)),
    ]
    for q, b, fn in selected:
        # Closure of valid triples under the q-ary rule.
        closure = all(
            0 <= fn(l, c, h) < q
            for l, c, h in product(range(q), repeat=3)
        )
        chk(closure, f"valid-triple closure q={q}")
        for n in ((1, 2, 3) if q <= 4 else (1, 2)):
            rows = list(product(range(q), repeat=n))
            for row in rows:
                for t in (0, 1, 2):
                    qary = ind_qary_sim(row, q, fn, t)
                    block = ind_block_sim(row, q, b, fn, t)
                    chk(qary == block, f"block trajectory q={q} n={n} T={t}")
        # Materialized block table equals symbolic rule on all block triples.
        qblock = 1 << b
        table_ok = True
        for l, c, h in product(range(qblock), repeat=3):
            want = fn(l, c, h) if (l < q and c < q and h < q) else 0
            got = ind_block_rule(q, b, fn, l, c, h)
            if got != want:
                table_ok = False
        chk(table_ok, f"materialized block table q={q}")

    # Invalid/unused block codes default to 0 for non-power-of-two q.
    for q, b in ((3, 2), (5, 3)):
        qblock = 1 << b
        def fn(l, c, h, q=q):
            return (l + 2 * c + 3 * h) % q
        invalid_default_ok = True
        for l, c, h in product(range(qblock), repeat=3):
            if not (l < q and c < q and h < q):
                if ind_block_rule(q, b, fn, l, c, h) != 0:
                    invalid_default_ok = False
        chk(invalid_default_ok, f"unused-code default 0 q={q}")

    # Flatten/decode inverse.
    for b in (1, 2, 3, 4):
        qblock = 1 << b
        for blocks in product(range(qblock), repeat=3):
            bits = ind_encode_bits(blocks, b)
            chk(ind_decode_bits(bits, b) == blocks, f"flatten inverse b={b}")

    # Table-size inequalities and rule counts.
    for q in (2, 3, 4, 5, 6, 7, 8, 14, 30, 64, 66):
        b = ceil_log2(q)
        qblock = 1 << b
        qary_bits = (q ** 3) * b
        block_bits = b * (qblock ** 3)
        chk(q <= qblock and (b == 1 or q > (1 << (b - 1))),
            f"minimal block width q={q}")
        chk(qary_bits <= block_bits <= 8 * b * (q ** 3),
            f"table-bit inequality q={q}")
    rule_counts = {
        2: 2 ** (2 ** 3),
        3: 3 ** (3 ** 3),
        4: 4 ** (4 ** 3),
    }
    chk(rule_counts[2] == 256, "binary rule count 256")
    chk(rule_counts[3] == 3 ** 27, "q=3 rule count")
    chk(rule_counts[4] == 4 ** 64 == 2 ** 128, "q=4 rule count")
    chk((1 << 2) ** ((1 << 2) ** 3) == 2 ** 128, "BlockCA(2) rule count")
    chk((1 << 3) ** ((1 << 3) ** 3) == 2 ** 1536, "BlockCA(3) rule count")
    for q in (3, 4, 5, 8):
        bound = q ** (4 * q)
        total = q ** (q ** 3)
        chk(bound < total and q ** 3 - 4 * q > 0,
            f"direct simulation bound q={q}")

    return {"checks": checks, "failures": failures}


# ---------------------------------------------------------------------------
# Battery 2: independent direct-simulation obstruction / no-go audit
# ---------------------------------------------------------------------------


def check_no_go() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def chk(cond: bool, msg: str) -> None:
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(msg)

    def last_bit(code: int, width: int) -> int:
        return (code >> (width - 1)) & 1

    def first_bit(code: int, width: int) -> int:
        return code & 1

    def last_collision(codes: Sequence[int], width: int):
        by_bit: Dict[int, int] = {}
        for sym, code in enumerate(codes):
            bit = last_bit(code, width)
            if bit in by_bit:
                return by_bit[bit], sym
            by_bit[bit] = sym
        return None

    def first_collision(codes: Sequence[int], width: int):
        by_bit: Dict[int, int] = {}
        for sym, code in enumerate(codes):
            bit = first_bit(code, width)
            if bit in by_bit:
                return by_bit[bit], sym
            by_bit[bit] = sym
        return None

    pair_count = 0
    for q in (3, 4):
        width = 2
        codes_list = list(permutations(range(1 << width), q))
        chk(len(codes_list) == 24, f"q={q} L=2 injective codes count")
        for codes in codes_list:
            for binary_rule in range(256):
                pair_count += 1
                left_pair = last_collision(codes, width)
                right_pair = first_collision(codes, width)
                chk(left_pair is not None and right_pair is not None,
                    f"pigeonhole collision q={q}")
                l1, l2 = left_pair
                r1, r2 = right_pair
                # Left collision: binary output block invariant for all c,r.
                left_inv = all(
                    ind_center_block_after_binary_step(
                        (l1, c, r), codes, width, binary_rule
                    )
                    == ind_center_block_after_binary_step(
                        (l2, c, r), codes, width, binary_rule
                    )
                    for c in range(q)
                    for r in range(q)
                )
                chk(left_inv,
                    f"left last-bit invariance q={q} rule={binary_rule}")
                # Right collision: binary output block invariant for all l,c.
                right_inv = all(
                    ind_center_block_after_binary_step(
                        (l, c, r1), codes, width, binary_rule
                    )
                    == ind_center_block_after_binary_step(
                        (l, c, r2), codes, width, binary_rule
                    )
                    for l in range(q)
                    for c in range(q)
                )
                chk(right_inv,
                    f"right first-bit invariance q={q} rule={binary_rule}")
                # Witness rule separating the left collision cannot commute.
                out1 = ind_center_block_after_binary_step(
                    (l1, 0, 0), codes, width, binary_rule
                )
                out2 = ind_center_block_after_binary_step(
                    (l2, 0, 0), codes, width, binary_rule
                )
                expected1 = codes[1]
                expected2 = codes[0]
                chk(out1 == out2 and expected1 != expected2
                    and not (out1 == expected1 and out2 == expected2),
                    f"witness non-commutation q={q} rule={binary_rule}")

    # Dependency-signature check for identity embedding, q=3,4.
    for q in (3, 4):
        b = 2
        codes = tuple(range(q))
        for binary_rule in range(256):
            by_sig: Dict[Tuple[int, int, int], int] = {}
            ok = True
            for l, c, r in product(range(q), repeat=3):
                sig = (last_bit(codes[l], b), c, first_bit(codes[r], b))
                out = ind_center_block_after_binary_step(
                    (l, c, r), codes, b, binary_rule
                )
                if sig in by_sig and by_sig[sig] != out:
                    ok = False
                    break
                by_sig[sig] = out
            chk(ok, f"signature factorization q={q} rule={binary_rule}")

    # Fixed nonlinear rule f(l,c,r) = (l*c + r) mod q cannot be directly
    # simulated by any of the 256 binary rules under identity code.
    for q in (3, 4):
        b = 2
        codes = tuple(range(q))
        mismatch_rules = 0
        for binary_rule in range(256):
            failed = False
            for l, c, r in product(range(q), repeat=3):
                got = ind_center_block_after_binary_step(
                    (l, c, r), codes, b, binary_rule
                )
                want = codes[(l * c + r) % q]
                if got != want:
                    failed = True
                    break
            if failed:
                mismatch_rules += 1
            chk(failed, f"fixed nonlinear rule not simulated q={q} rule={binary_rule}")
        chk(mismatch_rules == 256, f"all 256 binary rules fail q={q}")

    # Canonical witness ANF degrees (q=3,q=4 identity code, indicator of a
    # last-bit collision left symbol).
    witness_degrees = {}
    for q in (3, 4):
        b = 2
        codes = tuple(range(q))
        l1, l2 = last_collision(codes, b)
        witness = lambda l, c, r, l1=l1: 1 if l == l1 else 0
        degree = ind_block_rule_anf_max_degree(q, b, witness)
        witness_degrees[str(q)] = {"l1": l1, "l2": l2, "max_anf_degree": degree}
        chk(degree >= 2, f"witness rule nonlinear q={q}")
    chk(witness_degrees["3"]["max_anf_degree"] == 6, "q=3 witness ANF degree 6")
    chk(witness_degrees["4"]["max_anf_degree"] == 2, "q=4 witness ANF degree 2")

    # L=1 q=3 has no injective code; L=3 samples q=5,8 identity fail all rules.
    chk(list(permutations(range(2), 3)) == [], "q=3 L=1 no injective code")
    sample_summary = {}
    for q in (5, 8):
        width = 3
        codes = tuple(range(q))
        ok_count = 0
        for binary_rule in range(256):
            l1, l2 = last_collision(codes, width)
            left_ok = all(
                ind_center_block_after_binary_step(
                    (l1, c, r), codes, width, binary_rule
                )
                == ind_center_block_after_binary_step(
                    (l2, c, r), codes, width, binary_rule
                )
                for c in range(q)
                for r in range(q)
            )
            if left_ok:
                ok_count += 1
            chk(left_ok, f"L=3 left invariance q={q} rule={binary_rule}")
        sample_summary[str(q)] = {"encodings": 1, "rules_checked": 256,
                                  "left_invariance_ok": ok_count}

    # Positive boundary q=2,L=1: all 256 rules simulate themselves.
    for binary_rule in range(256):
        fn = lambda l, c, h, r=binary_rule: ac.ind_rule(r, l, c, h)
        ok = True
        for l, c, h in product((0, 1), repeat=3):
            bits = (l, c, h)
            stepped = ind_bits_step(bits, binary_rule)
            if stepped[1] != fn(l, c, h):
                ok = False
        chk(ok, f"q=2 L=1 boundary rule={binary_rule}")

    return {
        "checks": checks,
        "failures": failures,
        "q3_q4_pairs_checked": pair_count,
        "witness_anf": witness_degrees,
        "l3_identity_samples": sample_summary,
    }


# ---------------------------------------------------------------------------
# Battery 3: hardness-transfer structure, fixed width/table, nonlinearity gap
# ---------------------------------------------------------------------------


def check_hardness_structure() -> Dict[str, object]:
    checks = 0
    failures: List[str] = []

    def chk(cond: bool, msg: str) -> None:
        nonlocal checks
        checks += 1
        if not cond:
            failures.append(msg)

    # Degenerate compiled TM can be affine: A=2,Q=1, identity move-0.
    tm_identity = r7ca.TM(
        2, 1, {(0, 0): (0, 0, 0), (0, 1): (0, 1, 0)}, 0, frozenset()
    )
    q_id = r7ca.tm_ca_alphabet_size(tm_identity)
    b_id = ceil_log2(q_id)
    rule_id = lambda l, c, r: ac.ind_ca_rule(tm_identity, l, c, r)
    degree_id = ind_block_rule_anf_max_degree(q_id, b_id, rule_id)
    chk(q_id == 4 and b_id == 2, "degenerate TM q=4 b=2")
    chk(degree_id == 1, "degenerate compiled block rule is affine degree 1")
    identity_center = all(
        ind_block_rule(q_id, b_id, rule_id, l, c, r) == c
        for l, c, r in product(range(1 << b_id), repeat=3)
    )
    chk(identity_center, "degenerate compiled block rule equals center block")

    # Nontrivial compiled circuit TM rules are nonlinear (independent ANF).
    circuit_degrees = {}
    for name, circuit in [
        ("not1", r7cc.circuit_from_spec(1, [("NOT", 0, None)])),
        ("nand2", r7cc.circuit_from_spec(2, [("NAND", 0, 1)])),
    ]:
        comp = r7cc.circuit_to_tm(circuit)
        q = comp.q_ca
        b = ceil_log2(q)
        rule_fn = lambda l, c, r, tm=comp.tm: ac.ind_ca_rule(tm, l, c, r)
        degree = ind_block_rule_anf_max_degree(q, b, rule_fn)
        circuit_degrees[name] = {"q": q, "b": b, "max_anf_degree": degree}
        chk(degree >= 2, f"{name} compiled block rule nonlinear")
    chk(circuit_degrees["not1"]["max_anf_degree"] == 10,
        "not1 compiled block rule ANF degree reproduces B3 value 10")

    # Independent CVP -> TM -> qary -> BlockCA(b) trajectory checks.
    circuits = [
        ("not1", r7cc.circuit_from_spec(1, [("NOT", 0, None)])),
        ("nand2", r7cc.circuit_from_spec(2, [("NAND", 0, 1)])),
        ("xor2", r7cc.circuit_from_spec(2, [("XOR", 0, 1)])),
        ("and_or_not", r7cc.circuit_from_spec(
            2, [("AND", 0, 1), ("OR", 0, 2), ("NOT", 3, None)])),
    ]
    cvp_rows = []
    for name, circuit in circuits:
        comp = r7cc.circuit_to_tm(circuit)
        q, b = comp.q_ca, ceil_log2(comp.q_ca)
        rule_fn = lambda l, c, r, tm=comp.tm: ac.ind_ca_rule(tm, l, c, r)
        n_inst = 0
        for inputs in product((0, 1), repeat=circuit.n_inputs):
            expected = r7cc.eval_circuit(circuit, inputs)
            row = list(comp.initial_ca_row(inputs))
            qrow = list(row)
            brow = list(row)
            for _ in range(comp.steps_to_halt):
                qrow = list(ind_qary_sim(qrow, q, rule_fn, 1))
                brow = list(ind_block_sim(brow, q, b, rule_fn, 1))
            chk(qrow == brow, f"{name} block/qary rows inputs={inputs}")
            out_block = brow[comp.output_pos]
            out_bit = ac.ind_decode_sym(out_block, 2, comp.tm.n_states)[0]
            chk(out_bit == expected, f"{name} block output inputs={inputs}")
            chk(comp.output_pos == comp.tape_length - 1,
                f"{name} target block position")
            n_inst += 1
        cvp_rows.append({"name": name, "q_ca": q, "block_width": b,
                         "target_block_cell": comp.output_pos,
                         "instances": n_inst})

    # BlockCA(b) cone/window boundary applies with block alphabet.
    def rule_mul4(l, c, r):
        return (l * c + r * r + c + 1) % 4

    def block_shrink(window, rule_fn):
        vals = list(window)
        while len(vals) > 1:
            vals = [
                int(rule_fn(vals[k], vals[k + 1], vals[k + 2]))
                for k in range(len(vals) - 2)
            ]
        return vals[0]

    centered_rows = 0
    for t in (0, 1, 2):
        n = 2 * t + 1
        for row in product(range(4), repeat=n):
            ring = ind_block_sim(row, 4, 2, rule_mul4, t)[t]
            line = block_shrink(row, rule_mul4)
            chk(ring == line, f"block centered window T={t} row={row}")
            centered_rows += 1

    # Seed+padding block SLP and independent binary recoding (wide).
    width = 1 << 30
    seed = [1, 2, 3]
    q = 14
    b = ceil_log2(q)
    block_slp = r7slp.slp_seed_padding(seed, 0, width)
    bit_slp = ind_recode_block_slp(block_slp, b)
    chk(r7slp.slp_length(block_slp) == width, "block seed+padding length")
    chk(block_slp.node_count == 64, "block seed+padding node count 64")
    chk(r7slp.slp_length(bit_slp) == width * b, "bit recoding length")
    chk(bit_slp.node_count == 70, "bit recoding node count 70")
    positions = [0, 1, 2, 3, 4, 5, width // 2, width - 2, width - 1]
    queries_ok = True
    max_bit_visits = 0
    for pos in positions:
        expected = seed[pos] if pos < len(seed) else 0
        sym, _ = r7slp.slp_point_query(block_slp, pos)
        if sym != expected:
            queries_ok = False
        for j in range(b):
            bit, visited = r7slp.slp_point_query(bit_slp, pos * b + j)
            max_bit_visits = max(max_bit_visits, visited)
            if bit != ((expected >> j) & 1):
                queries_ok = False
    chk(queries_ok, "block/bit seed+padding point queries")
    chk(max_bit_visits <= 34, "bit seed+padding query visit bound")
    # Small exact recoding expansion.
    small = r7slp.slp_seed_padding(seed, 0, 64)
    small_bits = ind_recode_block_slp(small, b)
    chk(ac.ind_expand(small_bits) == ind_encode_bits(ac.ind_expand(small), b),
        "small bit recoding exact expansion")
    try:
        ind_recode_block_slp(r7slp.slp_seed_padding([16], 0, 4), b)
        chk(False, "bit recoder must reject block symbol >= 2^b")
    except ValueError:
        chk(True, "bit recoder rejects block symbol >= 2^b")

    # Fixed width/table constants for compiled test instances.
    fixed_rows = []
    for name, qv in (("not1", 14), ("and2", 30), ("fanout2", 64),
                     ("three2", 66)):
        bv = ceil_log2(qv)
        entries = (1 << bv) ** 3
        fixed_rows.append({"name": name, "q": qv, "b": bv,
                           "block_table_entries": entries,
                           "block_table_bits": bv * entries})
        chk(bv == ceil_log2(qv), f"{name} fixed block width")
        chk(entries == (1 << bv) ** 3, f"{name} fixed block table entries")

    return {
        "checks": checks,
        "failures": failures,
        "degenerate_tm_anf_degree": degree_id,
        "circuit_anf_degrees": circuit_degrees,
        "cvp_block_rows": cvp_rows,
        "block_centered_window_rows": centered_rows,
        "block_seed_padding": {
            "q": q,
            "block_width": b,
            "width_blocks": width,
            "width_bits": width * b,
            "block_slp_nodes": block_slp.node_count,
            "binary_slp_nodes": bit_slp.node_count,
            "max_bit_query_visits": max_bit_visits,
        },
        "fixed_width_rows": fixed_rows,
    }


def check_b3_audit() -> Dict[str, object]:
    encoding = check_block_encoding()
    no_go = check_no_go()
    structure = check_hardness_structure()
    batteries = {
        "block_encoding": encoding,
        "no_go": no_go,
        "hardness_structure": structure,
    }
    total = sum(int(b["checks"]) for b in batteries.values())
    failures = sum(len(b["failures"]) for b in batteries.values())
    return {
        "checks": total,
        "failures": failures,
        "batteries": {
            name: {
                "checks": b["checks"],
                "failures": len(b["failures"]),
                "failure_samples": list(b["failures"])[:5],
                **{k: v for k, v in b.items() if k not in ("checks", "failures")},
            }
            for name, b in batteries.items()
        },
    }


def findings() -> List[Dict[str, str]]:
    return [
        {
            "id": "B4-F9",
            "topic": "B3 BlockCA exact encoding",
            "verdict": "pass",
            "statement": "Independent reimplementation reproduces the q-ary -> BlockCA(b=ceil_log2 q) identity embedding: all 256 q=2 rules on all triples and ring trajectories match; selected q=3,4,5,8 nonlinear rules match on small rows; unused block codes default to 0; valid triples stay in the alphabet; table-bit bounds and rule counts reproduce. This part is trivial but correct.",
        },
        {
            "id": "B4-F10",
            "topic": "B3 direct-simulation no-go",
            "verdict": "pass_bounded",
            "statement": "Independent enumeration of all 24 injective L=2 encodings for q=3 and q=4 cross all 256 binary rules confirms last-bit left invariance, first-bit right invariance, witness non-commutation, signature factorization and the q^(4q) bound; identity-code fixed nonlinear rule fails all 256 binary rules; witness ANF degrees q=3/4 are 6/2. The theorem is correctly scoped to zero-overhead one-step symbolwise block codes only.",
        },
        {
            "id": "B4-F11",
            "topic": "B3 BlockCA hardness transfer under H-UTM",
            "verdict": "conditional_pass_with_gaps",
            "statement": "Given an efficient fixed universal TM U with polynomial overhead and a valid cyclic-tape/space encoding, the fixed-width block transfer yields the claimed P/PSPACE/EXPTIME hierarchy for BlockCA(b) with b=ceil_log2(A+A*Q) and fixed block table F_U; independent small-circuit block trajectories and seed+padding SLP recoding (64 block/70 bit nodes, width 2^30 blocks) reproduce. Gaps: H-UTM as written omits polynomial time/space overhead and ring/no-wrap encoding; neither U nor F_U is materialized; cyclic-tape boundary overhead is unverified; and nonlinearity of F_U is unproven (a degenerate compiled TM rule is affine degree 1).",
        },
        {
            "id": "B4-F12",
            "topic": "B3 target-B wording",
            "verdict": "partially_satisfies_weaker_reading/not_strong_reading",
            "statement": "BlockCA(b>=2) is a radius-one CA over b-bit blocks (alphabet 2^b>=4), explicitly not a single-cell binary radius-one CA; it is a trivial block relabeling of the already-proved Round-7B fixed q-ary universal rule theorem, not a concrete new nonlinear rule. It gives a comparable complexity-level theorem only under the weak reading that admits fixed alphabets of size >2 and abstract efficient UTM existence; it does not satisfy a requirement for a concrete fixed nonlinear CA rule/table or fixed single-cell binary radius-one hardness, and it leaves Rule-110/H1 and all 256 elementary-rule binary-T questions unchanged.",
        },
        {
            "id": "B4-F13",
            "topic": "B3 nonlinearity/source proof gaps",
            "verdict": "refuted_implicit_automatic_nonlinearity/open_citations",
            "statement": "Compiled TM->CA block rules are not automatically nonlinear: the degenerate A=2,Q=1 move-0 identity TM compiles to an affine degree-1 block rule (while not1 compiles to degree 10, matching B3). Thus B3's verification of nonlinearity only on small circuit/DFA instances does not establish that its abstract fixed universal F_U is nonlinear. H-CM-PSPACE (Lohrey Cor. 6.7), succinct CVP, and standard UTM/CVP facts are cited and not reproved; B3's own 11 tests / 371,009 checks reproduce in its worktree commit 89d9eba, but that is self-verification.",
        },
    ]
