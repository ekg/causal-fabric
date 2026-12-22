"""Exact Rule-110 lattice primitives shared by Round-9 lane object-rule110.

Conventions (project ``context.md`` / Round-8 lanes):

* ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1`` for ``l, c, h in {0, 1}``.
* A row of length ``n`` stores cell ``i`` in bit ``i`` of an integer and cell
  ``0`` is leftmost; the ring neighbour of cell ``0`` on the left is cell
  ``n-1``.  Synchronous radius-one ring update:
  ``x'[i] = f(x[i-1], x[i], x[i+1])`` with indices modulo ``n``.
* ``shift_row(row, s)[i] = row[(i - s) mod n]`` (pattern moves right by
  ``s`` for ``s > 0``); ``shift_int`` is the same map on bit integers.
* ``shrink_row(ext, rule, q)`` evaluates the local rule ``q`` times on the
  interior of a finite row ``ext`` (length ``L`` -> ``L - 2*q``), i.e. the
  exact causal cone of the surviving cells.  No wrapping and no outside
  cells are consulted.

All arithmetic here is exact integer / boolean arithmetic.
"""

from __future__ import annotations

import hashlib
from typing import Dict, List, Sequence, Tuple

RULE110 = 110


def ceil_log2(n: int) -> int:
    """Least ``k >= 0`` with ``2**k >= n`` (``ceil_log2(1) = 0``)."""
    if n <= 1:
        return 0
    return (n - 1).bit_length()


def rule_output(rule: int, left: int, center: int, right: int) -> int:
    if not 0 <= rule <= 255:
        raise ValueError(f"elementary rule must be 0..255, got {rule}")
    if left not in (0, 1) or center not in (0, 1) or right not in (0, 1):
        raise ValueError("binary CA symbols must be 0 or 1")
    return (rule >> (4 * int(left) + 2 * int(center) + int(right))) & 1


def rule110_step_int(x: int, n: int) -> int:
    """One exact Rule-110 ring step on an ``n``-bit integer (bit ``i`` = cell ``i``)."""
    if n <= 0:
        raise ValueError("ring must be non-empty")
    mask = (1 << n) - 1
    if x < 0 or x >> n:
        raise ValueError("row has bits outside the ring")
    left = ((x << 1) & mask) | (x >> (n - 1))
    right = (x >> 1) | ((x & 1) << (n - 1))
    center = x
    return (((~left) & (center | right)) | (left & (center ^ right))) & mask


def ring_step_int(x: int, rule: int, n: int, steps: int = 1) -> int:
    """Exact ``steps`` ring updates of an arbitrary radius-one Boolean rule."""
    if steps < 0:
        raise ValueError("steps must be non-negative")
    if n <= 0:
        raise ValueError("ring must be non-empty")
    mask = (1 << n) - 1
    cur = x & mask
    if rule == RULE110:
        for _ in range(steps):
            cur = rule110_step_int(cur, n)
        return cur
    if rule == 30:
        for _ in range(steps):
            left = ((cur << 1) & mask) | (cur >> (n - 1))
            right = (cur >> 1) | ((cur & 1) << (n - 1))
            cur = (left ^ (cur | right)) & mask
        return cur
    for _ in range(steps):
        nxt = 0
        for i in range(n):
            left = (cur >> ((i - 1) % n)) & 1
            center = (cur >> i) & 1
            right = (cur >> ((i + 1) % n)) & 1
            if rule_output(rule, left, center, right):
                nxt |= 1 << i
        cur = nxt
    return cur


def shift_int(x: int, shift: int, n: int) -> int:
    """``shift_int(x, s, n)[i] = x[(i - s) mod n]`` on an ``n``-bit ring."""
    if n <= 0:
        raise ValueError("ring must be non-empty")
    shift %= n
    if shift == 0:
        return x
    mask = (1 << n) - 1
    return ((x << shift) | (x >> (n - shift))) & mask


def shift_row(row: Sequence[int], shift: int) -> Tuple[int, ...]:
    n = len(row)
    if n == 0:
        raise ValueError("row must be non-empty")
    return tuple(int(row[(i - shift) % n]) for i in range(n))


def word_to_int(word: str) -> int:
    """Encode a left-to-right bit string (cell ``0`` first) as a bit integer."""
    x = 0
    for i, ch in enumerate(word):
        if ch not in "01":
            raise ValueError(f"invalid bit {ch!r}")
        if ch == "1":
            x |= 1 << i
    return x


def int_to_word(x: int, n: int) -> str:
    """Decode bit integer to a left-to-right cell-order string of length ``n``."""
    if x < 0 or x >> n:
        raise ValueError("integer has bits outside the requested width")
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def periodic_word_row(word: Sequence[int], n: int, phase: int = 0) -> Tuple[int, ...]:
    """Length-``n`` slice of the infinite period-``p`` word (cell order)."""
    p = len(word)
    if p == 0:
        raise ValueError("word must be non-empty")
    return tuple(int(word[(i + phase) % p]) for i in range(n))


def periodic_word_int(word: Sequence[int], n: int, phase: int = 0) -> int:
    x = 0
    for i, bit in enumerate(periodic_word_row(word, n, phase)):
        if bit not in (0, 1):
            raise ValueError("word must be binary")
        if bit:
            x |= 1 << i
    return x


def shrink_row(row: Sequence[int], rule: int, steps: int) -> Tuple[int, ...]:
    """Apply ``steps`` interior CA updates to a finite open row.

    ``len(result) == len(row) - 2*steps`` when non-negative.  Result cell
    ``k`` equals the infinite-line value of the original cell ``k + steps``.
    """
    if steps < 0:
        raise ValueError("steps must be non-negative")
    if len(row) - 2 * steps <= 0:
        raise ValueError("row too short for shrinking window")
    cur = [int(bit) for bit in row]
    for bit in cur:
        if bit not in (0, 1):
            raise ValueError("row entries must be 0 or 1")
    for _ in range(steps):
        cur = [
            rule_output(rule, cur[j - 1], cur[j], cur[j + 1])
            for j in range(1, len(cur) - 1)
        ]
    return tuple(cur)


def first_bit(x: int) -> int:
    """Index of the least significant set bit (smallest occupied cell)."""
    if x <= 0:
        raise ValueError("first_bit requires a positive integer")
    return (x & -x).bit_length() - 1


def last_bit(x: int) -> int:
    """Index of the most significant set bit (largest occupied cell)."""
    if x <= 0:
        raise ValueError("last_bit requires a positive integer")
    return x.bit_length() - 1


def support_offsets(x: int) -> Tuple[int, ...]:
    """Sorted occupied cell indices of a non-zero bit integer."""
    if x <= 0:
        raise ValueError("support_offsets requires a positive integer")
    out: List[int] = []
    y = x
    while y:
        lsb = y & -y
        out.append(lsb.bit_length() - 1)
        y ^= lsb
    return tuple(out)


def normalized_support(x: int) -> Tuple[int, ...]:
    """Occupied cell offsets relative to the smallest occupied cell."""
    offs = support_offsets(x)
    base = offs[0]
    return tuple(o - base for o in offs)


def lcg_row_int(seed: int, n: int) -> int:
    """Deterministic LCG bit row (cell ``i`` from the ``i``-th draw)."""
    state = seed & 0x7FFFFFFF
    x = 0
    for i in range(n):
        state = (1103515245 * state + 12345) & 0x7FFFFFFF
        if (state >> 16) & 1:
            x |= 1 << i
    return x


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def rational_string(num: int, den: int) -> str:
    """Exact reduced rational as ``"num/den"`` (integer when ``den == 1``)."""
    if den == 0:
        raise ValueError("zero denominator")
    a, b = num, den
    if b < 0:
        a, b = -a, -b
    while b:
        a, b = b, a % b
    num, den = num // a, den // a
    if den < 0:
        num, den = -num, -den
    return str(num) if den == 1 else f"{num}/{den}"


def rational_parts(num: int, den: int) -> Dict[str, int]:
    """Reduced exact rational plus sign-normalised numerator/denominator."""
    a, b = num, den
    if b < 0:
        a, b = -a, -b
    g, h = a, b
    while h:
        g, h = h, g % h
    return {"numerator": a // g, "denominator": b // g}
