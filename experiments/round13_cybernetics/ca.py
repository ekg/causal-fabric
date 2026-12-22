"""Exact elementary cellular automaton primitives for the cybernetics lane.

Canonical conventions (ROUND13_BRIEF.md / context.md):

- ECA rule: ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1``, ``R in 0..255``.
- A row is an integer with cell ``i`` at bit ``i`` (cell 0 is the leftmost
  character of the corresponding word).
- Ring: neighbours ``(i-1) mod N`` and ``(i+1) mod N``.
- Open line: cells ``0..width-1`` with declared constant (zero) padding.
- Shift: ``shift_s(w)[i] = w[(i-s) mod p]`` (pattern moves right for ``s>0``).

All operations are exact integer / Boolean arithmetic.
"""

from __future__ import annotations

from typing import Dict, List, Sequence, Tuple


def rule_bit(rule: int, l: int, c: int, h: int) -> int:
    """Canonical ECA local rule ``f_R(l,c,h)``."""
    return (rule >> (4 * l + 2 * c + h)) & 1


def chars_to_int(word: str) -> int:
    """Word with cell ``i`` = ``word[i]`` to integer (bit ``i`` = cell ``i``)."""
    x = 0
    for i, ch in enumerate(word):
        if ch == "1":
            x |= 1 << i
    return x


def bits_to_word(x: int, width: int) -> str:
    """Integer to word of ``width`` cells, cell 0 leftmost."""
    return "".join("1" if (x >> i) & 1 else "0" for i in range(width))


def popcount(x: int) -> int:
    return bin(x).count("1")


def ring_step(rule: int, state: int, n: int) -> int:
    """One synchronous radius-one step on an ``n``-cell ring."""
    out = 0
    for i in range(n):
        l = (state >> ((i - 1) % n)) & 1
        c = (state >> i) & 1
        h = (state >> ((i + 1) % n)) & 1
        out |= rule_bit(rule, l, c, h) << i
    return out


def ring_rows(rule: int, state: int, n: int, horizon: int) -> List[int]:
    """Rows ``t = 0..horizon`` on the ring."""
    rows = [state]
    for _ in range(horizon):
        rows.append(ring_step(rule, rows[-1], n))
    return rows


def ring_shift(state: int, n: int, s: int) -> int:
    """``shift_s(w)[i] = w[(i-s) mod n]`` on an ``n``-ring."""
    out = 0
    for i in range(n):
        if (state >> ((i - s) % n)) & 1:
            out |= 1 << i
    return out


def line_step(
    rule: int, state: int, width: int, left: int = 0, right: int = 0
) -> int:
    """One step on cells ``0..width-1`` with constant boundary bits."""
    out = 0
    for i in range(width):
        l = (state >> (i - 1)) & 1 if i > 0 else left & 1
        c = (state >> i) & 1
        h = (state >> (i + 1)) & 1 if i + 1 < width else right & 1
        out |= rule_bit(rule, l, c, h) << i
    return out


def line_rows(
    rule: int,
    state: int,
    width: int,
    horizon: int,
    left: int = 0,
    right: int = 0,
) -> List[int]:
    """Rows ``t = 0..horizon`` on a constant-padded open line."""
    rows = [state]
    for _ in range(horizon):
        rows.append(line_step(rule, rows[-1], width, left, right))
    return rows


def periodic_bit(word: str, i: int) -> int:
    """Cell ``i`` of the infinite ``periodic`` background ``word``."""
    return 1 if word[i % len(word)] == "1" else 0


def background_row(word: str, shift_per_step: int, t: int, width: int) -> int:
    """Background row at time ``t`` on cells ``0..width-1``.

    Pure-shift phase formula: ``F_R^t(w)[i] = w[(i - s t) mod p]``.
    """
    p = len(word)
    out = 0
    for i in range(width):
        if periodic_bit(word, i - shift_per_step * t):
            out |= 1 << i
    return out


def background_boundary_bits(
    word: str, shift_per_step: int, t: int, width: int
) -> Tuple[int, int]:
    """Far-field neighbours of the window ``0..width-1`` at time ``t``."""
    left = periodic_bit(word, -1 - shift_per_step * t)
    right = periodic_bit(word, width - shift_per_step * t)
    return left, right


def defect_mask(row: int, background: int) -> int:
    return row ^ background


def support_positions(x: int, width: int) -> Tuple[int, ...]:
    return tuple(i for i in range(width) if (x >> i) & 1)


def support_summary(x: int, width: int) -> Dict[str, object]:
    pos = support_positions(x, width)
    if not pos:
        return {"count": 0, "span": 0, "min": None, "max": None, "positions": []}
    return {
        "count": len(pos),
        "span": pos[-1] - pos[0] + 1,
        "min": pos[0],
        "max": pos[-1],
        "positions": list(pos),
    }


def pure_shift_certificate(rule: int, word: str) -> Dict[str, object]:
    """Check whether a periodic word is a pure-shift background of ``rule``.

    Returns the smallest shift ``s in 0..p-1`` with ``F_R(w) = shift_s(w)``
    when it exists (all matching shifts are also listed), plus the temporal
    period ``L = p / gcd(p, s)`` (1 if ``s = 0``).
    """
    p = len(word)
    x = chars_to_int(word)
    step = ring_step(rule, x, p)
    matches = [s for s in range(p) if ring_shift(x, p, s) == step]
    if not matches:
        return {"pure_shift": False, "s": None, "L": None, "matches": []}
    s = matches[0]
    from math import gcd

    L = 1 if s == 0 else p // gcd(p, s)
    return {
        "pure_shift": True,
        "s": s,
        "L": L,
        "p": p,
        "word": word,
        "matches": matches,
    }


def min_spatial_period(word: str) -> int:
    p = len(word)
    for d in range(1, p + 1):
        if p % d == 0 and all(word[i] == word[i % d] for i in range(p)):
            return d
    return p
