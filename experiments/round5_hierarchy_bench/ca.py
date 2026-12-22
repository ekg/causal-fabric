"""Exact elementary-CA block/ring dynamics and dense truth-table helpers.

Conventions (shared with the rest of the repository)
-----------------------------------------------------
Local rule: ``f_r(l, c, h) = (r >> (4*l + 2*c + h)) & 1``.
A row of width n is a tuple of n bits ordered left to right, cell 0 first.
Integers encoding bit tuples use bit j = entry j (little-endian in the
declared port order).

Open block ``w, h``
    Inputs  (w + 2h bits): ``I_0..I_{w-1}, L_0, R_0, ..., L_{h-1}, R_{h-1}``.
    Outputs (w + 2h bits): ``F_0..F_{w-1}, LT_0..LT_{h-1}, RT_0..RT_{h-1}``
    where ``F = x^h``, ``LT_t = x^t_0`` and ``RT_t = x^t_{w-1}`` for
    ``t = 0..h-1`` (pre-update endpoint emission).

Closed ring ``N, h``
    Inputs: ``I_0..I_{N-1}``.  ``observe='top'`` outputs ``F_0..F_{N-1}``
    (``x^h``); ``observe='spacetime'`` outputs rows ``x^1..x^h`` in
    time-major order, ``N*h`` bits.
"""

from __future__ import annotations

from itertools import product
from typing import Dict, List, Optional, Sequence, Tuple

Bit = int
Row = Tuple[int, ...]


# ---------------------------------------------------------------------------
# Basic rule and dynamics
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * left + 2 * center + right)) & 1


def truth_table(rule: int) -> Tuple[int, ...]:
    return tuple(rule_bit(rule, l, c, r) for l in (0, 1) for c in (0, 1) for r in (0, 1))


def step_open(row: Sequence[int], rule: int, left: int, right: int) -> Row:
    w = len(row)
    out: List[int] = []
    for i in range(w):
        l = left if i == 0 else row[i - 1]
        c = row[i]
        r = right if i == w - 1 else row[i + 1]
        out.append(rule_bit(rule, l, c, r))
    return tuple(out)


def step_ring(row: Sequence[int], rule: int) -> Row:
    n = len(row)
    return tuple(
        rule_bit(rule, row[(i - 1) % n], row[i], row[(i + 1) % n]) for i in range(n)
    )


def step_open_rules(row: Sequence[int], rules: Sequence[int], left: int, right: int) -> Row:
    w = len(row)
    if len(rules) != w:
        raise ValueError("rules width mismatch")
    out: List[int] = []
    for i in range(w):
        l = left if i == 0 else row[i - 1]
        c = row[i]
        r = right if i == w - 1 else row[i + 1]
        out.append(rule_bit(int(rules[i]), l, c, r))
    return tuple(out)


def run_open_rules(
    rules: Sequence[int],
    w: int,
    h: int,
    row: Sequence[int],
    boundaries: Sequence[Tuple[int, int]],
) -> Tuple[Row, Tuple[int, ...], Tuple[int, ...]]:
    if len(rules) != w or len(row) != w or len(boundaries) != h:
        raise ValueError("shape mismatch")
    x = tuple(row)
    lt: List[int] = []
    rt: List[int] = []
    for t in range(h):
        lt.append(x[0])
        rt.append(x[w - 1])
        left, right = boundaries[t]
        x = step_open_rules(x, rules, left, right)
    return x, tuple(lt), tuple(rt)


def bits_of_int(value: int, width: int) -> Tuple[int, ...]:
    return tuple((value >> i) & 1 for i in range(width))


def int_of_bits(bits: Sequence[int]) -> int:
    value = 0
    for i, b in enumerate(bits):
        if b not in (0, 1):
            raise ValueError(f"non-binary bit {b!r}")
        value |= b << i
    return value


def run_open(
    rule: int, w: int, h: int, row: Sequence[int], boundaries: Sequence[Tuple[int, int]]
) -> Tuple[Row, Tuple[int, ...], Tuple[int, ...]]:
    """Run an open block; returns (top row, LT trace, RT trace)."""
    if len(row) != w or len(boundaries) != h:
        raise ValueError("shape mismatch")
    x = tuple(row)
    lt: List[int] = []
    rt: List[int] = []
    for t in range(h):
        lt.append(x[0])
        rt.append(x[w - 1])
        left, right = boundaries[t]
        x = step_open(x, rule, left, right)
    return x, tuple(lt), tuple(rt)


def run_ring(
    rule: int, n: int, h: int, row: Sequence[int], observe: str = "top"
) -> Tuple[int, ...]:
    if len(row) != n:
        raise ValueError("shape mismatch")
    x = tuple(row)
    rows: List[Row] = []
    for _ in range(h):
        x = step_ring(x, rule)
        rows.append(x)
    if observe == "top":
        return x
    if observe == "spacetime":
        return tuple(b for r in rows for b in r)
    raise ValueError(observe)


# ---------------------------------------------------------------------------
# Rule structure helpers
# ---------------------------------------------------------------------------


def constant_value(rule: int) -> Optional[int]:
    tt = truth_table(rule)
    if all(b == 0 for b in tt):
        return 0
    if all(b == 1 for b in tt):
        return 1
    return None


def linear_coefficients(rule: int) -> Optional[Tuple[int, int, int]]:
    """Return (a,b,c) with y = a*l XOR b*c XOR c*r, or None if nonlinear."""
    tt = truth_table(rule)
    if tt[0] != 0:
        return None
    a = tt[4]  # (1,0,0)
    b = tt[2]  # (0,1,0)
    c = tt[1]  # (0,0,1)
    for l, cen, r in product((0, 1), repeat=3):
        idx = 4 * l + 2 * cen + r
        if tt[idx] != (a * l) ^ (b * cen) ^ (c * r):
            return None
    return a, b, c


def single_input_literal(rule: int) -> Optional[Tuple[int, bool]]:
    """If the local rule equals x_j or NOT x_j for one input j, return (j, negated)."""
    for j, name in enumerate(("l", "c", "r")):
        for neg in (False, True):
            ok = True
            for l, cen, r in product((0, 1), repeat=3):
                inp = (l, cen, r)[j]
                want = (1 - inp) if neg else inp
                if rule_bit(rule, l, cen, r) != want:
                    ok = False
                    break
            if ok:
                return j, neg
    return None


# ---------------------------------------------------------------------------
# Truth tables for transducers
# ---------------------------------------------------------------------------


def open_input_names(w: int, h: int) -> Tuple[str, ...]:
    return tuple([f"I_{i}" for i in range(w)] + [n for t in range(h) for n in (f"L_{t}", f"R_{t}")])


def open_output_names(w: int, h: int) -> Tuple[str, ...]:
    return tuple(
        [f"F_{i}" for i in range(w)]
        + [f"LT_{t}" for t in range(h)]
        + [f"RT_{t}" for t in range(h)]
    )


def ring_input_names(n: int) -> Tuple[str, ...]:
    return tuple(f"I_{i}" for i in range(n))


def ring_output_names(n: int, h: int, observe: str = "top") -> Tuple[str, ...]:
    if observe == "top":
        return tuple(f"F_{i}" for i in range(n))
    if observe == "spacetime":
        return tuple(f"X_{t}_{i}" for t in range(1, h + 1) for i in range(n))
    raise ValueError(observe)


def open_block_eval(rule: int, w: int, h: int, input_bits: Sequence[int]) -> Tuple[int, ...]:
    if len(input_bits) != w + 2 * h:
        raise ValueError("input width mismatch")
    row = tuple(input_bits[:w])
    boundaries = []
    p = w
    for _ in range(h):
        boundaries.append((input_bits[p], input_bits[p + 1]))
        p += 2
    top, lt, rt = run_open(rule, w, h, row, boundaries)
    return tuple(top) + tuple(lt) + tuple(rt)


def open_table(rule: int, w: int, h: int) -> List[int]:
    n_in = w + 2 * h
    table: List[int] = []
    for value in range(1 << n_in):
        out = open_block_eval(rule, w, h, bits_of_int(value, n_in))
        table.append(int_of_bits(out))
    return table


def ring_eval(rule: int, n: int, h: int, input_bits: Sequence[int], observe: str = "top") -> Tuple[int, ...]:
    if len(input_bits) != n:
        raise ValueError("input width mismatch")
    return run_ring(rule, n, h, tuple(input_bits), observe)


def ring_table(rule: int, n: int, h: int, observe: str = "top") -> List[int]:
    table: List[int] = []
    for value in range(1 << n):
        out = ring_eval(rule, n, h, bits_of_int(value, n), observe)
        table.append(int_of_bits(out))
    return table


# ---------------------------------------------------------------------------
# Exact dense relation tensors (indicator tables over external bits)
# ---------------------------------------------------------------------------


def open_rectangle_port_names(w: int, h: int) -> Tuple[str, ...]:
    return tuple(
        [f"I_{i}" for i in range(w)]
        + [f"L_{t}" for t in range(h)]
        + [f"R_{t}" for t in range(h)]
        + [f"F_{i}" for i in range(w)]
        + [f"LT_{t}" for t in range(h)]
        + [f"RT_{t}" for t in range(h)]
    )


def open_rectangle_support(rule: int, w: int, h: int) -> Tuple[int, Tuple[int, ...]]:
    """Exact 0/1 relation support over all ``2w+4h`` rectangle port bits.

    Returns (n_ports, sorted assignment integers that satisfy the relation).
    """
    n_ports = 2 * w + 4 * h
    inputs = open_input_names(w, h)
    outputs = open_output_names(w, h)
    index = {name: i for i, name in enumerate(open_rectangle_port_names(w, h))}
    support = set()
    for value in range(1 << (w + 2 * h)):
        in_bits = bits_of_int(value, w + 2 * h)
        out_bits = open_block_eval(rule, w, h, in_bits)
        assign = 0
        for name, b in zip(inputs, in_bits):
            if b:
                assign |= 1 << index[name]
        for name, b in zip(outputs, out_bits):
            if b:
                assign |= 1 << index[name]
        support.add(assign)
    return n_ports, tuple(sorted(support))


def ring_spacetime_port_names(n: int, h: int) -> Tuple[str, ...]:
    return tuple(f"X_{t}_{i}" for t in range(h + 1) for i in range(n))


def ring_spacetime_support(rule: int, n: int, h: int) -> Tuple[int, Tuple[int, ...]]:
    """Exact 0/1 support over all ``n*(h+1)`` trajectory cell variables."""
    n_ports = n * (h + 1)
    support = set()
    for x0 in range(1 << n):
        row = bits_of_int(x0, n)
        rows = [row]
        cur = row
        for _ in range(h):
            cur = step_ring(cur, rule)
            rows.append(cur)
        assign = 0
        idx = 0
        for r in rows:
            for b in r:
                if b:
                    assign |= 1 << idx
                idx += 1
        support.add(assign)
    return n_ports, tuple(sorted(support))


def dense_indicator(n_bits: int, support: Sequence[int]) -> List[int]:
    arr = [0] * (1 << n_bits)
    for a in support:
        arr[a] = 1
    return arr


# ---------------------------------------------------------------------------
# GF(2) linear ring dynamics (exact polynomial arithmetic modulo z^N - 1)
# ---------------------------------------------------------------------------


def ring_poly_from_rule(rule: int, n: int) -> Optional[Tuple[int, ...]]:
    coeffs = linear_coefficients(rule)
    if coeffs is None:
        return None
    a, b, c = coeffs
    poly = [0] * n
    poly[0] ^= b
    poly[1 % n] ^= c  # x_{i+1}
    poly[(n - 1) % n] ^= a  # x_{i-1}
    return tuple(poly)


def poly_mul_mod(p: Sequence[int], q: Sequence[int], n: int) -> Tuple[int, ...]:
    out = [0] * n
    for i, pi in enumerate(p):
        if not pi:
            continue
        for j, qj in enumerate(q):
            if qj:
                out[(i + j) % n] ^= 1
    return tuple(out)


def poly_pow_mod(base: Sequence[int], exp: int, n: int) -> Tuple[int, ...]:
    result = [0] * n
    result[0] = 1
    cur = tuple(int(b) for b in base)
    e = exp
    while e:
        if e & 1:
            result = list(poly_mul_mod(result, cur, n))
        cur = poly_mul_mod(cur, cur, n)
        e >>= 1
    return tuple(result)


def poly_apply_to_row(poly: Sequence[int], row: Sequence[int], n: int) -> Row:
    """(T x)_i = XOR_{k: poly[k]=1} x_{(i+k) mod n}."""
    out = []
    for i in range(n):
        acc = 0
        for k, ck in enumerate(poly):
            if ck:
                acc ^= row[(i + k) % n]
        out.append(acc)
    return tuple(out)
