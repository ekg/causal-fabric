"""Exact ECA / particle-kinematics primitives for lane B2 (emergent-simulator).

Everything here is exact integer / boolean / rational arithmetic.  No floating
point, no nondeterministic sampling, no wall-clock dependence.

Canonical conventions (Round-11 brief):

* ECA rule: ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1``.
* Ring convention: cell ``i`` is bit ``i`` of an integer, cell ``0`` leftmost,
  synchronous radius-one update ``x'[i] = f(x[i-1], x[i], x[i+1])`` with
  indices modulo ``N``.
* ``shift_s(w)[i] = w[(i - s) mod p]`` (pattern moves right for ``s > 0``).
* Background cycle: spatial words ``B_0, ..., B_{L-1}`` of minimal period ``p``
  with ``F_R(B_t) = B_{(t+1) mod L}``; rows ``B_t[i] = B_{t mod L}[i mod p]``.
  A pure-shift background additionally obeys ``F_R(B_0) = shift_s(B_0)`` and
  ``B_t = shift_{s t}(B_0)`` with ``L = p / gcd(p, s)``.
* Defect: ``D_t = X_t XOR B_t`` on a ring ``N`` (``N`` a multiple of ``p``).

This module is intentionally free of any dependency on other Round-11 lanes.
"""

from __future__ import annotations

import hashlib
from math import gcd
from typing import Dict, List, Optional, Sequence, Tuple


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    """ECA truth table with the project convention."""
    if not 0 <= rule <= 255:
        raise ValueError(f"ECA rule must be 0..255, got {rule}")
    if left not in (0, 1) or center not in (0, 1) or right not in (0, 1):
        raise ValueError("binary CA symbols must be 0 or 1")
    return (rule >> (4 * int(left) + 2 * int(center) + int(right))) & 1


def step_ring(x: int, rule: int, n: int) -> int:
    """One exact radius-one ring update on an ``n``-bit integer."""
    if n <= 0:
        raise ValueError("ring must be non-empty")
    mask = (1 << n) - 1
    if x < 0 or x >> n:
        raise ValueError("row has bits outside the ring")
    left = ((x << 1) & mask) | (x >> (n - 1))
    right = (x >> 1) | ((x & 1) << (n - 1))
    center = x
    if rule == 110:
        return (((~left) & (center | right)) | (left & (center ^ right))) & mask
    if rule == 54:
        return ((left | right) ^ center) & mask
    if rule == 184:
        return ((left & ~center) | (center & right) | (left & right)) & mask
    if rule == 0:
        return 0
    if rule == 255:
        return mask
    out = 0
    for i in range(n):
        l = (x >> ((i - 1) % n)) & 1
        c = (x >> i) & 1
        h = (x >> ((i + 1) % n)) & 1
        if rule_bit(rule, l, c, h):
            out |= 1 << i
    return out


def shift_int(x: int, shift: int, n: int) -> int:
    """``shift_int(x, s, n)[i] = x[(i - s) mod n]`` on an ``n``-bit ring."""
    if n <= 0:
        raise ValueError("ring must be non-empty")
    shift %= n
    if shift == 0:
        return x
    mask = (1 << n) - 1
    return ((x << shift) | (x >> (n - shift))) & mask


def word_to_int(word: str, n: Optional[int] = None) -> int:
    """Encode a left-to-right bit string (cell 0 first; repeated if ``n``)."""
    if not word:
        raise ValueError("empty word")
    if n is None:
        n = len(word)
    p = len(word)
    x = 0
    for i in range(n):
        ch = word[i % p]
        if ch not in "01":
            raise ValueError(f"invalid bit {ch!r}")
        if ch == "1":
            x |= 1 << i
    return x


def int_to_word(x: int, n: int) -> str:
    if n <= 0:
        raise ValueError("row must be non-empty")
    if x < 0 or x >> n:
        raise ValueError("integer has bits outside the requested width")
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def shift_word(word: str, shift: int) -> str:
    p = len(word)
    if p == 0:
        raise ValueError("empty word")
    shift %= p
    return "".join(word[(i - shift) % p] for i in range(p))


def minimal_spatial_period(word: str) -> int:
    p = len(word)
    for d in range(1, p + 1):
        if p % d == 0 and all(word[i] == word[i % d] for i in range(p)):
            return d
    return p


def offsets_from_int(x: int) -> Tuple[int, ...]:
    out: List[int] = []
    y = x
    while y:
        lsb = y & -y
        out.append(lsb.bit_length() - 1)
        y ^= lsb
    return tuple(out)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def hash_rows(rows: Sequence[int], n: int, header: str) -> str:
    """SHA-256 of a canonical row series (fixed-width hex rows)."""
    width = (n + 3) // 4
    body = header + "\n" + "".join(f"{row:0{width}x}\n" for row in rows)
    return sha256_text(body)


def template_mask(shapes: Sequence[Sequence[int]], phase: int, anchor: int, n: int) -> int:
    """Defect template mask at ``anchor`` on an ``n``-ring (supports wrap mod n)."""
    mask = 0
    for off in shapes[phase]:
        mask |= 1 << ((anchor + off) % n)
    return mask


def template_offsets_interval(shapes: Sequence[Sequence[int]], phase: int, anchor: int, n: int) -> Tuple[int, int]:
    """Circular support interval ``(first, last)`` in unwrapped coordinates.

    Requires the template span to be strictly less than ``n`` (checked by the
    caller against the ring cap).  ``first`` is ``anchor`` and ``last`` is
    ``anchor + max(shape)`` without wrapping.
    """
    return anchor, anchor + max(shapes[phase])


def lcm(a: int, b: int) -> int:
    if a <= 0 or b <= 0:
        raise ValueError("lcm expects positive integers")
    return a * b // gcd(a, b)


def advance_species(
    steps: Sequence[int], q: int, phase: int, pos: int, dt: int
) -> Tuple[int, int]:
    """Exact closed-form free kinematics of one particle species.

    Forward: ``pos_{t+1} = pos_t + steps[phase_t]``, ``phase_{t+1} = phase_t + 1 mod q``.
    Accepts positive or negative ``dt``; exact integer arithmetic.
    """
    if q <= 0:
        raise ValueError("species period must be positive")
    if dt == 0:
        return phase % q, pos
    if dt > 0:
        full, rem = divmod(dt, q)
        pos += full * sum(steps)
        for _ in range(rem):
            pos += steps[phase]
            phase = (phase + 1) % q
        return phase, pos
    # backward
    back = -dt
    full, rem = divmod(back, q)
    pos -= full * sum(steps)
    for _ in range(rem):
        phase = (phase - 1) % q
        pos -= steps[phase]
    return phase, pos


def species_state_period(q: int, steps: Sequence[int], p: int, background_period_eff: int) -> int:
    """Period of ``(phase, pos mod p, t mod background_period_eff)``.

    ``background_period_eff`` is ``1`` for pure-shift ether frames and ``L`` for
    a general temporal background cycle.
    """
    delta = sum(steps)
    if delta % p == 0:
        k = 1
    else:
        k = p // gcd(abs(delta), p)
    return lcm(k * q, background_period_eff)


def reduced_velocity(q: int, e: int) -> Tuple[int, int]:
    """Exact reduced lab velocity ``e/q`` as ``(numerator, denominator)``."""
    if q <= 0:
        raise ValueError("q must be positive")
    if e == 0:
        return 0, 1
    g = gcd(q, abs(e))
    return e // g, q // g


def velocity_fraction_string(q: int, e: int) -> str:
    num, den = reduced_velocity(q, e)
    return f"{num}/{den}"

