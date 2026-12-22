"""Exact ECA / bit-row primitives for the Round-11 Rule-110 catalogue lane.

Conventions (Round-11 brief and project ``context.md``):

* Rule convention: ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1`` with
  ``(l, c, h)`` the left, centre and right neighbourhood bits and
  ``R in 0..255``.
* Ring convention: cell ``i`` is bit ``i`` of an integer, cell ``0`` is
  leftmost, synchronous radius-one update with neighbours ``i-1, i+1 mod n``.
  ``shift_int(x, s, n)[i] = x[(i - s) mod n]`` so a pattern moves right by
  ``s > 0``.
* Open rows are zero-padded outside; ``shrink_row(row, rule, q)`` applies the
  local rule ``q`` times on the interior of a finite open row (the exact
  causal cone of the surviving cells).
* All arithmetic here is exact integer / boolean arithmetic; the only hash
  function is SHA-256 over explicit ASCII serialisations.
"""

from __future__ import annotations

import hashlib
from typing import Dict, List, Optional, Sequence, Tuple

RULE110 = 110
RULE30 = 30
RULE124 = 124


def ceil_log2(n: int) -> int:
    """Least ``k >= 0`` with ``2**k >= n`` (``ceil_log2(1) = 0``)."""
    if n <= 1:
        return 0
    return (n - 1).bit_length()


def rule_output(rule: int, left: int, center: int, right: int) -> int:
    """Elementary CA local rule ``f_R(l, c, h)``."""
    if not 0 <= rule <= 255:
        raise ValueError(f"elementary rule must be 0..255, got {rule}")
    for value in (left, center, right):
        if value not in (0, 1):
            raise ValueError("binary CA symbols must be 0 or 1")
    return (rule >> (4 * int(left) + 2 * int(center) + int(right))) & 1


def reflected_rule(rule: int) -> int:
    """Rule obtained by reflecting left/right neighbours: ``f'(l,c,h)=f(h,c,l)``."""
    out = 0
    for left in (0, 1):
        for center in (0, 1):
            for right in (0, 1):
                if rule_output(rule, right, center, left):
                    out |= 1 << (4 * left + 2 * center + right)
    return out


def ring_step_int(x: int, rule: int, n: int, steps: int = 1) -> int:
    """Exact ``steps`` synchronous radius-one ring updates of rule ``rule``."""
    if steps < 0:
        raise ValueError("steps must be non-negative")
    if n <= 0:
        raise ValueError("ring must be non-empty")
    mask = (1 << n) - 1
    cur = x & mask
    for _ in range(steps):
        if rule == RULE110:
            left = ((cur << 1) & mask) | (cur >> (n - 1))
            right = (cur >> 1) | ((cur & 1) << (n - 1))
            cur = (((~left) & (cur | right)) | (left & (cur ^ right))) & mask
        elif rule == RULE30:
            left = ((cur << 1) & mask) | (cur >> (n - 1))
            right = (cur >> 1) | ((cur & 1) << (n - 1))
            cur = (left ^ (cur | right)) & mask
        else:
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


def word_to_int(word: str) -> int:
    """Encode a cell-order bit string (cell ``0`` first) as a bit integer."""
    x = 0
    for i, ch in enumerate(word):
        if ch not in "01":
            raise ValueError(f"invalid bit {ch!r}")
        if ch == "1":
            x |= 1 << i
    return x


def int_to_word(x: int, n: int) -> str:
    """Decode an ``n``-bit integer to a cell-order string of length ``n``."""
    if x < 0 or x >> n:
        raise ValueError("integer has bits outside the requested width")
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def periodic_word_int(word: Sequence[int], n: int, phase: int = 0) -> int:
    """Length-``n`` ring row of the infinite period-``p`` word."""
    p = len(word)
    if p == 0:
        raise ValueError("word must be non-empty")
    x = 0
    for i in range(n):
        bit = int(word[(i + phase) % p])
        if bit not in (0, 1):
            raise ValueError("word entries must be binary")
        if bit:
            x |= 1 << i
    return x


def shrink_row(row: Sequence[int], rule: int, steps: int) -> Tuple[int, ...]:
    """Apply ``steps`` interior CA updates to a finite open row.

    ``len(result) == len(row) - 2*steps``; result cell ``k`` equals the
    infinite-line value of original cell ``k + steps``.  No outside cells and
    no wrapping are consulted.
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


def step_bits(
    x: int, w: int, u: int, n_left: int, n_right: int, rule: int = RULE110
) -> int:
    """Exact one-step interior update of a moving window.

    The extended row is ``u_L + x + u_R`` (bit ``0`` leftmost):
    ``u_L`` is the ``n_left``-bit integer ``u`` masked to its low bits and
    ``u_R`` the remaining high bits.  The result is the interior width-``w``
    window after one CA step, i.e. cells ``1..w`` of the extended row.
    """
    if w < 1 or n_left < 0 or n_right < 0:
        raise ValueError("invalid window/interface dimensions")
    if u < 0 or u >> (n_left + n_right):
        raise ValueError("input word exceeds declared interface width")
    u_left = u & ((1 << n_left) - 1)
    u_right = u >> n_left
    ext = u_left | (x << n_left) | (u_right << (n_left + w))
    total = n_left + w + n_right
    mask = (1 << total) - 1
    if rule == RULE110:
        center = ext & mask
        left = (ext << 1) & mask
        right = ext >> 1
        y = (((~left) & (center | right)) | (left & (center ^ right))) & mask
        return (y >> 1) & ((1 << w) - 1)
    out = 0
    for j in range(1, w + 1):
        left_bit = (ext >> (j - 1)) & 1
        center_bit = (ext >> j) & 1
        right_bit = (ext >> (j + 1)) & 1
        if rule_output(rule, left_bit, center_bit, right_bit):
            out |= 1 << (j - 1)
    return out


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
    """Occupied offsets relative to the smallest occupied cell."""
    offs = support_offsets(x)
    base = offs[0]
    return tuple(o - base for o in offs)


def span_of_offsets(offsets: Sequence[int]) -> int:
    """Inclusive span ``max - min + 1`` of a non-empty offset sequence."""
    if not offsets:
        raise ValueError("empty support has no span")
    return int(offsets[-1]) - int(offsets[0]) + 1


def lcg_row_int(seed: int, n: int) -> int:
    """Deterministic LCG bit row; cell ``i`` is the ``i``-th draw's bit 16."""
    state = seed & 0x7FFFFFFF
    x = 0
    for i in range(n):
        state = (1103515245 * state + 12345) & 0x7FFFFFFF
        if (state >> 16) & 1:
            x |= 1 << i
    return x


def rational_parts(num: int, den: int) -> Dict[str, int]:
    """Reduced exact rational with positive denominator."""
    if den == 0:
        raise ValueError("zero denominator")
    a, b = num, den
    if b < 0:
        a, b = -a, -b
    g, h = abs(a), b
    while h:
        g, h = h, g % h
    if g == 0:
        return {"numerator": 0, "denominator": 1}
    return {"numerator": a // g, "denominator": b // g}


def rational_string(num: int, den: int) -> str:
    """Exact reduced rational as ``"num/den"`` (integer when ``den == 1``)."""
    parts = rational_parts(num, den)
    num, den = parts["numerator"], parts["denominator"]
    return str(num) if den == 1 else f"{num}/{den}"


def signed_residue(value: int, modulus: int) -> int:
    """Representative of ``value mod modulus`` in ``(-modulus/2, modulus/2]``."""
    if modulus <= 0:
        raise ValueError("modulus must be positive")
    r = value % modulus
    if 2 * r > modulus:
        r -= modulus
    return r


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("ascii")).hexdigest()
