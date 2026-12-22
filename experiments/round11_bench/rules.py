"""Exact elementary cellular automaton primitives for the Round-11 bench lane.

Conventions (ROUND11_BRIEF.md, canonical):

* ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1`` for ``l, c, h in {0, 1}``.
* A row of length ``n`` stores cell ``i`` in bit ``i`` of a Python integer and
  cell ``0`` is leftmost.  Ring neighbours wrap modulo ``n``; the open line is
  zero-padded outside the stored width.
* ``shift_int(x, s, n)[i] = x[(i - s) mod n]`` (pattern moves right by
  ``s > 0`` on the ring).
* A periodic background is a word ``w`` of minimal spatial period ``p`` with
  ``F_R(w) = shift_s(w)``; its temporal period is ``L = p/gcd(p, s)``
  (``L = 1`` for the fixed point ``s = 0``), and
  ``F_R^t(w)[i] = w[(i - s*t) mod p]``.

All arithmetic is exact integer / Boolean arithmetic.
"""

from __future__ import annotations

import hashlib
from math import gcd
from typing import Dict, List, Optional, Sequence, Tuple

PANEL = (110, 54, 184, 30, 45, 22, 90, 0, 255)


def rule_output(rule: int, left: int, center: int, right: int) -> int:
    if not 0 <= rule <= 255:
        raise ValueError(f"elementary rule must be 0..255, got {rule}")
    if left not in (0, 1) or center not in (0, 1) or right not in (0, 1):
        raise ValueError("binary CA symbols must be 0 or 1")
    return (rule >> (4 * int(left) + 2 * int(center) + int(right))) & 1


def _apply_rule_bits(rule: int, left: int, center: int, right: int, mask: int) -> int:
    """Apply ``rule`` pointwise to three bit rows already aligned per cell."""
    out = 0
    for l in (0, 1):
        ml = left if l else (mask ^ left)
        for c in (0, 1):
            mlc = ml & (center if c else (mask ^ center))
            for h in (0, 1):
                if (rule >> (4 * l + 2 * c + h)) & 1:
                    out |= mlc & (right if h else (mask ^ right))
    return out & mask


def ring_step_int(x: int, rule: int, n: int, steps: int = 1) -> int:
    """Exact ``steps`` synchronous radius-one ring updates on ``n`` cells."""
    if n <= 0:
        raise ValueError("ring must be non-empty")
    if steps < 0:
        raise ValueError("steps must be non-negative")
    mask = (1 << n) - 1
    cur = x & mask
    if rule == 0:
        return 0
    if rule == 255:
        return mask
    for _ in range(steps):
        left = ((cur << 1) & mask) | (cur >> (n - 1))
        right = (cur >> 1) | ((cur & 1) << (n - 1))
        cur = _apply_rule_bits(rule, left, cur, right, mask)
    return cur


def padded_line_step_int(x: int, rule: int, width: int, steps: int = 1) -> int:
    """Exact open-line update on ``width`` cells, zero outside."""
    if width <= 0:
        raise ValueError("line width must be positive")
    mask = (1 << width) - 1
    cur = x & mask
    for _ in range(steps):
        left = (cur << 1) & mask
        right = cur >> 1
        cur = _apply_rule_bits(rule, left, cur, right, mask)
    return cur


def shift_int(x: int, shift: int, n: int) -> int:
    """``shift_s(w)[i] = w[(i - s) mod n]`` on an ``n``-bit ring."""
    if n <= 0:
        raise ValueError("ring must be non-empty")
    shift %= n
    if shift == 0:
        return x
    mask = (1 << n) - 1
    return ((x << shift) | (x >> (n - shift))) & mask


def word_to_int(word: str) -> int:
    x = 0
    for i, ch in enumerate(word):
        if ch not in "01":
            raise ValueError(f"invalid bit {ch!r}")
        if ch == "1":
            x |= 1 << i
    return x


def int_to_word(x: int, n: int) -> str:
    if x < 0 or x >> n:
        raise ValueError("integer has bits outside the requested width")
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def periodic_word_int(word_bits: Sequence[int], n: int, phase: int = 0) -> int:
    p = len(word_bits)
    if p == 0:
        raise ValueError("word must be non-empty")
    x = 0
    for i in range(n):
        if int(word_bits[(i + phase) % p]):
            x |= 1 << i
    return x


def minimal_period_int(x: int, p: int) -> int:
    row = [(x >> i) & 1 for i in range(p)]
    for q in range(1, p + 1):
        if p % q == 0 and all(row[i] == row[i % q] for i in range(p)):
            return q
    return p


def minimal_rotation_word(x: int, p: int) -> str:
    best: Optional[str] = None
    for s in range(p):
        w = int_to_word(shift_int(x, s, p), p)
        if best is None or w < best:
            best = w
    assert best is not None
    return best


def signed_shift(s: int, p: int) -> int:
    """Signed representative of ``s mod p`` in ``(-p/2, p/2]``."""
    s %= p
    if s == 0:
        return 0
    if 2 * s <= p:
        return s
    return s - p


def temporal_period(p: int, s: int) -> int:
    return 1 if s % p == 0 else p // gcd(p, s)


def support_offsets(x: int) -> Tuple[int, ...]:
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
    offs = support_offsets(x)
    base = offs[0]
    return tuple(o - base for o in offs)


def cyclic_span(x: int, n: int) -> int:
    """Smallest cyclic arc length containing the support of ``x`` on an n-ring."""
    offs = support_offsets(x)
    if len(offs) == 1:
        return 1
    gaps = [offs[i + 1] - offs[i] for i in range(len(offs) - 1)]
    gaps.append(n - offs[-1] + offs[0])
    return n - max(gaps) + 1


def ceil_log2(n: int) -> int:
    if n <= 1:
        return 0
    return (n - 1).bit_length()


def rational_string(num: int, den: int) -> str:
    if den == 0:
        raise ValueError("zero denominator")
    a, b = num, den
    if b < 0:
        a, b = -a, -b
    g, h = a, b
    while h:
        g, h = h, g % a if False else g % h
    num, den = a // g, b // g
    return str(num) if den == 1 else f"{num}/{den}"


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("ascii")).hexdigest()


# ---------------------------------------------------------------------------
# Exact periodic-background census
# ---------------------------------------------------------------------------


def _shift_amount(x: int, rule: int, p: int) -> Optional[int]:
    nxt = ring_step_int(x, rule, p, 1)
    for s in range(p):
        if shift_int(x, s, p) == nxt:
            return s
    return None


def census_backgrounds(rule: int, p_max: int) -> Dict:
    """Enumerate all minimal-spatial-period pure-shift backgrounds ``p <= p_max``.

    Includes fixed points (``s = 0``) and shift-gliders (``s != 0``).  Each
    candidate is verified directly (minimal period, ``F(w) = shift_s(w)``,
    temporal period, ``F^L(w) = w``, and the phase formula on the orbit).
    """
    if p_max > 14:
        raise ValueError("p_max <= 14 keeps 2**p enumeration bounded")
    candidates: List[Dict] = []
    checks = 0
    failures = 0
    enumerated = 0
    seen: Dict[str, Dict] = {}
    for p in range(1, p_max + 1):
        nstates = 1 << p
        enumerated += nstates
        for x in range(nstates):
            if minimal_period_int(x, p) != p:
                continue
            s = _shift_amount(x, rule, p)
            if s is None:
                continue
            word = minimal_rotation_word(x, p)
            if word in seen:
                continue
            w_int = word_to_int(word)
            L = temporal_period(p, s)
            # Direct verification of the candidate.
            checks += 1
            if minimal_period_int(w_int, p) != p:
                failures += 1
            checks += 1
            if ring_step_int(w_int, rule, p, 1) != shift_int(w_int, s, p):
                failures += 1
            checks += 1
            if ring_step_int(w_int, rule, p, L) != w_int:
                failures += 1
            # Temporal minimality: no earlier return to the word.
            for t in range(1, L):
                checks += 1
                if ring_step_int(w_int, rule, p, t) == w_int:
                    failures += 1
            # Phase formula over the full orbit.
            cur = w_int
            for t in range(L):
                for i in range(p):
                    checks += 1
                    if ((cur >> i) & 1) != int(word[(i - s * t) % p]):
                        failures += 1
                cur = ring_step_int(cur, rule, p, 1)
            row = {
                "word": word,
                "word_int": w_int,
                "p": p,
                "s": s,
                "signed_s": signed_shift(s, p),
                "temporal_period": L,
                "kind": "fixed_point" if s == 0 else "shift_background",
            }
            seen[word] = row
            candidates.append(row)
    candidates.sort(key=lambda r: (r["p"], r["s"], r["word"]))
    return {
        "rule": rule,
        "p_max": p_max,
        "states_enumerated": enumerated,
        "checks": checks,
        "failures": failures,
        "candidate_count": len(candidates),
        "fixed_point_count": sum(1 for c in candidates if c["s"] == 0),
        "shift_background_count": sum(1 for c in candidates if c["s"] != 0),
        "candidates": candidates,
    }


def lcg_row_int(seed: int, n: int) -> int:
    """Deterministic LCG bit row (cell ``i`` from the ``i``-th draw)."""
    state = seed & 0x7FFFFFFF
    x = 0
    for i in range(n):
        state = (1103515245 * state + 12345) & 0x7FFFFFFF
        if (state >> 16) & 1:
            x |= 1 << i
    return x


def tuple_ring_step(row: Sequence[int], rule: int) -> List[int]:
    """Independent tuple-based ring step using ``rule_output`` directly."""
    n = len(row)
    return [
        rule_output(rule, row[(i - 1) % n], row[i], row[(i + 1) % n])
        for i in range(n)
    ]


def tuple_ring_sim(initial_row: Sequence[int], rule: int, steps: int) -> List[List[int]]:
    """Independent direct ring simulation; returns rows ``0..steps``."""
    row = [int(b) for b in initial_row]
    rows = [row[:]]
    for _ in range(steps):
        row = tuple_ring_step(row, rule)
        rows.append(row[:])
    return rows


def tuple_padded_line_step(row: Sequence[int], rule: int) -> List[int]:
    """Independent open-line step with zero padding outside the stored row."""
    n = len(row)
    padded = [0] + [int(b) for b in row] + [0]
    return [
        rule_output(rule, padded[i], padded[i + 1], padded[i + 2])
        for i in range(n)
    ]


def tuple_padded_line_sim(initial_row: Sequence[int], rule: int, steps: int) -> List[List[int]]:
    row = [int(b) for b in initial_row]
    rows = [row[:]]
    for _ in range(steps):
        row = tuple_padded_line_step(row, rule)
        rows.append(row[:])
    return rows


def shrink_row_tuple(row: Sequence[int], rule: int, steps: int) -> Tuple[int, ...]:
    """Exact interior cone iteration on an open finite row (no wrapping)."""
    if steps < 0:
        raise ValueError("steps must be non-negative")
    if len(row) - 2 * steps <= 0:
        raise ValueError("row too short for shrinking window")
    cur = [int(b) for b in row]
    for _ in range(steps):
        cur = [
            rule_output(rule, cur[j - 1], cur[j], cur[j + 1])
            for j in range(1, len(cur) - 1)
        ]
    return tuple(cur)
