"""Exact elementary cellular-automaton primitives for Round-11 lane A2.

Conventions (project ``context.md`` / ROUND11_BRIEF.md):

* ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1`` for ``l, c, h in {0, 1}``.
* A row of length ``n`` stores cell ``i`` in bit ``i`` of an integer and cell
  ``0`` is leftmost.  Ring neighbour of cell ``0`` on the left is cell ``n-1``;
  synchronous radius-one update ``x'[i] = f(x[i-1], x[i], x[i+1])``.
* ``shift_int(x, s, n)[i] = x[(i - s) mod n]`` (pattern moves right by
  ``s > 0``; signed shift is reduced modulo ``n``).
* ``shrink_row(ext, rule, q)`` applies ``q`` interior updates of a finite row
  of length ``L`` -> length ``L - 2*q``.  No wrapping or outside cells are
  consulted.

All arithmetic is exact integer / boolean arithmetic; no floating point is
used anywhere in this lane.
"""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from typing import Dict, List, Sequence, Tuple


# ---------------------------------------------------------------------------
# Rule convention
# ---------------------------------------------------------------------------


def rule_output(rule: int, left: int, center: int, right: int) -> int:
    """Canonical ECA rule ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1``."""
    if not 0 <= rule <= 255:
        raise ValueError(f"elementary rule must be 0..255, got {rule}")
    if left not in (0, 1) or center not in (0, 1) or right not in (0, 1):
        raise ValueError("CA symbols must be 0 or 1")
    return (rule >> (4 * int(left) + 2 * int(center) + int(right))) & 1


def rule_truth_table(rule: int) -> Dict[str, int]:
    """Exact mapping ``lch -> f_R(l,c,h)`` for the eight neighbourhoods."""
    out: Dict[str, int] = {}
    for left in (0, 1):
        for center in (0, 1):
            for right in (0, 1):
                out[f"{left}{center}{right}"] = rule_output(
                    rule, left, center, right
                )
    return out


def rule_algebraic_degree(rule: int) -> int:
    """Algebraic degree of ``f_R`` as a Boolean polynomial over GF(2).

    Computed by the exact Möbius transform on the three Boolean input bits.
    Degree <= 1 is affine/linear; degree >= 2 is nonlinear.
    """
    vals = [rule_output(rule, l, c, h) for l in (0, 1) for c in (0, 1) for h in (0, 1)]
    # Index order: (l,c,h) as binary 4*l+2*c+h matches list order.
    coeff = list(vals)
    for bit in range(3):
        step = 1 << bit
        for mask in range(8):
            if mask & step:
                coeff[mask] ^= coeff[mask ^ step]
    return max((mask.bit_count() for mask, v in enumerate(coeff) if v), default=0)


def is_nonlinear_rule(rule: int) -> bool:
    return rule_algebraic_degree(rule) >= 2


# ---------------------------------------------------------------------------
# Fast bit-parallel arbitrary-rule ring update
# ---------------------------------------------------------------------------


@lru_cache(maxsize=256)
def _rule_minterms(rule: int) -> Tuple[Tuple[int, int, int], ...]:
    return tuple(
        (l, c, h)
        for l in (0, 1)
        for c in (0, 1)
        for h in (0, 1)
        if (rule >> (4 * l + 2 * c + h)) & 1
    )


def ring_step_int(rule: int, n: int, x: int, steps: int = 1) -> int:
    """Exact ``steps`` synchronous radius-one ring updates (bit integer)."""
    if steps < 0:
        raise ValueError("steps must be non-negative")
    if n <= 0:
        raise ValueError("ring must be non-empty")
    if x < 0 or x >> n:
        raise ValueError("row has bits outside the ring")
    mask = (1 << n) - 1
    cur = x
    terms = _rule_minterms(rule)
    if not terms:
        return 0
    for _ in range(steps):
        left = ((cur << 1) & mask) | (cur >> (n - 1))
        right = (cur >> 1) | ((cur & 1) << (n - 1))
        nxt = 0
        for l, c, h in terms:
            a = left if l else (~left) & mask
            b = cur if c else (~cur) & mask
            d = right if h else (~right) & mask
            nxt |= a & b & d
        cur = nxt & mask
    return cur


def shift_int(x: int, shift: int, n: int) -> int:
    """``shift_int(x, s, n)[i] = x[(i - s) mod n]`` (pattern right by ``s``)."""
    if n <= 0:
        raise ValueError("ring must be non-empty")
    if x < 0 or x >> n:
        raise ValueError("row has bits outside the ring")
    s = shift % n
    if s == 0:
        return x
    mask = (1 << n) - 1
    return ((x << s) | (x >> (n - s))) & mask


def word_to_int(word: str) -> int:
    """Encode a left-to-right cell-order bit string as a bit integer."""
    x = 0
    for i, ch in enumerate(word):
        if ch not in "01":
            raise ValueError(f"invalid bit {ch!r}")
        if ch == "1":
            x |= 1 << i
    return x


def int_to_word(x: int, n: int) -> str:
    """Decode bit integer to left-to-right cell-order string of length ``n``."""
    if x < 0 or x >> n:
        raise ValueError("integer has bits outside the requested width")
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def minimal_spatial_period_int(x: int, p: int) -> int:
    """Smallest divisor ``q`` of ``p`` with ``x`` invariant under ``shift_q``."""
    for q in range(1, p + 1):
        if p % q == 0 and shift_int(x, q, p) == x:
            return q
    return p


def minimal_rotation_word(x: int, p: int) -> str:
    """Lexicographically smallest cyclic rotation (cell order) of word ``x``."""
    return min(int_to_word(shift_int(x, s, p), p) for s in range(p))


def periodic_word_int(word: Sequence[int], n: int, phase: int = 0) -> int:
    """Length-``n`` slice of an infinite period-``p`` word (cell order)."""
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


def periodic_ring_int(p_word_int: int, p: int, n: int) -> int:
    """Repeat the ``p``-cell word ``p_word_int`` to an ``n``-cell ring."""
    if n % p != 0:
        raise ValueError("ring width must be a multiple of background period")
    x = 0
    for start in range(0, n, p):
        x |= p_word_int << start
    mask = (1 << (n - p)) - 1
    return x & ((1 << n) - 1)


def shrink_row(row: Sequence[int], rule: int, steps: int) -> Tuple[int, ...]:
    """Apply ``steps`` interior CA updates to a finite open row.

    ``len(result) == len(row) - 2*steps``; result cell ``k`` is the exact
    infinite-line value of original cell ``k + steps``.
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


def lcg_row_int(seed: int, n: int) -> int:
    """Deterministic LCG bit row (cell ``i`` from the ``i``-th draw)."""
    state = seed & 0x7FFFFFFF
    x = 0
    for i in range(n):
        state = (1103515245 * state + 12345) & 0x7FFFFFFF
        if (state >> 16) & 1:
            x |= 1 << i
    return x


def lcg_word(seed: int, n: int) -> str:
    return int_to_word(lcg_row_int(seed, n), n)


# ---------------------------------------------------------------------------
# Exact rationals, hashes, misc
# ---------------------------------------------------------------------------


def ceil_log2(n: int) -> int:
    if n <= 1:
        return 0
    return (n - 1).bit_length()


def rational_parts(num: int, den: int) -> Dict[str, int]:
    """Reduced exact rational numerator/denominator with sign on numerator."""
    if den == 0:
        raise ValueError("zero denominator")
    a, b = num, den
    if b < 0:
        a, b = -a, -b
    g, h = a, b
    while h:
        g, h = h, g % h
    if g == 0:
        return {"numerator": 0, "denominator": 1}
    return {"numerator": a // g, "denominator": b // g}


def rational_string(num: int, den: int) -> str:
    parts = rational_parts(num, den)
    n, d = parts["numerator"], parts["denominator"]
    return str(n) if d == 1 else f"{n}/{d}"


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def sha256_json(obj: object) -> str:
    return sha256_text(json.dumps(obj, sort_keys=True, separators=(",", ":")))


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


def signed_representative_one_sided(s_raw: int, p: int) -> int:
    """Signed shift representative in ``(-p/2, p/2]``."""
    s = s_raw % p
    if 2 * s > p:
        s -= p
    return s
