"""Exact elementary cellular automaton primitives for the Round-13 bench lane.

Canonical conventions (ROUND13_BRIEF.md / project context.md):

* ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1`` for ``l, c, h in {0, 1}``.
* A row of length ``n`` stores cell ``i`` in bit ``i`` of a Python integer and
  cell ``0`` is leftmost.  Ring neighbours wrap modulo ``n``.
* ``shift_int(x, s, n)[i] = x[(i - s) mod n]`` (a pattern moves right by
  ``s > 0`` on the ring).
* A periodic background word ``w`` has minimal spatial period ``p`` and
  satisfies ``F_R(w) = shift_s(w)`` (pure-shift / ``q = 1`` backgrounds only).
  Its temporal period is ``L = p / gcd(p, s)`` (``L = 1`` when ``s = 0``) and
  the phase formula is ``F_R^t(w)[i] = w[(i - s*t) mod p]``.

All arithmetic is exact integer / Boolean arithmetic.  No floating point is
used anywhere in this lane.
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


def periodic_word_int(word_bits: Sequence[int], n: int) -> int:
    """Embed a periodic word repeated to width ``n`` (``n`` a multiple of p)."""
    p = len(word_bits)
    if p == 0:
        raise ValueError("periodic word must be non-empty")
    if n % p != 0:
        raise ValueError("ring width must be a multiple of the period")
    x = 0
    for i in range(n):
        if int(word_bits[i % p]):
            x |= 1 << i
    return x


def minimal_period_int(x: int, p: int) -> int:
    if p <= 0:
        raise ValueError("word length must be positive")
    for q in range(1, p + 1):
        if p % q:
            continue
        ok = True
        for i in range(q, p):
            if ((x >> i) & 1) != ((x >> (i - q)) & 1):
                ok = False
                break
        if ok:
            return q
    return p


def minimal_rotation_int(x: int, p: int) -> Tuple[int, str]:
    """Lexicographically smallest cyclic rotation of a ``p``-bit word."""
    best_word: Optional[str] = None
    best_int = x
    for s in range(p):
        y = shift_int(x, s, p)
        w = int_to_word(y, p)
        if best_word is None or w < best_word:
            best_word = w
            best_int = y
    assert best_word is not None
    return best_int, best_word


def signed_shift(s: int, p: int) -> int:
    """Signed representative of ``s mod p`` in ``(-p/2, p/2]``."""
    s %= p
    if 2 * s > p:
        return s - p
    return s


def temporal_period_from_shift(p: int, s: int) -> int:
    if s % p == 0:
        return 1
    return p // gcd(p, s)


def ceil_log2(n: int) -> int:
    if n <= 1:
        return 0
    return (n - 1).bit_length()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("ascii")).hexdigest()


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
    """Independent tuple-based ring update using ``rule_output`` directly."""
    n = len(row)
    return [
        rule_output(rule, row[(i - 1) % n], row[i], row[(i + 1) % n])
        for i in range(n)
    ]


def tuple_ring_sim(initial_row: Sequence[int], rule: int, steps: int) -> List[List[int]]:
    row = [int(b) for b in initial_row]
    rows = [row[:]]
    for _ in range(steps):
        row = tuple_ring_step(row, rule)
        rows.append(row[:])
    return rows


def tuple_row_from_int(x: int, n: int) -> List[int]:
    return [(x >> i) & 1 for i in range(n)]


def cyclic_span(x: int, n: int) -> int:
    """Smallest cyclic arc length containing the support of ``x`` on an n-ring."""
    if x == 0:
        return 0
    offs: List[int] = []
    y = x
    while y:
        lsb = y & -y
        offs.append(lsb.bit_length() - 1)
        y ^= lsb
    if len(offs) == 1:
        return 1
    gaps = [offs[i + 1] - offs[i] for i in range(len(offs) - 1)]
    gaps.append(n - offs[-1] + offs[0])
    return n - max(gaps) + 1


# ---------------------------------------------------------------------------
# Exact pure-shift background census (q = 1 only)
# ---------------------------------------------------------------------------


def pure_shift_census(rule: int, p_max: int) -> Dict:
    """Enumerate canonical minimal-period pure-shift backgrounds ``p <= p_max``.

    A candidate is a minimal spatial period word ``w`` with ``F_R(w) = shift_s(w)``.
    Candidates are verified directly: minimal period, shift relation, temporal
    period ``L``, temporal minimality ``F^t(w) != w`` for ``1 <= t < L``, and
    the phase formula ``F^t(w)[i] = w[(i - s*t) mod p]`` over the whole orbit.
    """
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
            w_int = x
            nxt = ring_step_int(w_int, rule, p, 1)
            shifts = [s for s in range(p) if shift_int(w_int, s, p) == nxt]
            if not shifts:
                continue
            if len(shifts) != 1:
                # Minimal period p makes the shift unique modulo p.
                failures += 1
            s = shifts[0]
            canon_int, word = minimal_rotation_int(w_int, p)
            if word in seen:
                continue
            L = temporal_period_from_shift(p, s)
            checks += 1
            if minimal_period_int(canon_int, p) != p:
                failures += 1
            checks += 1
            if ring_step_int(canon_int, rule, p, 1) != shift_int(canon_int, s, p):
                failures += 1
            checks += 1
            if ring_step_int(canon_int, rule, p, L) != canon_int:
                failures += 1
            for t in range(1, L):
                checks += 1
                if ring_step_int(canon_int, rule, p, t) == canon_int:
                    failures += 1
            cur = canon_int
            for t in range(L):
                for i in range(p):
                    checks += 1
                    if ((cur >> i) & 1) != int(word[(i - s * t) % p]):
                        failures += 1
                cur = ring_step_int(cur, rule, p, 1)
            row = {
                "word": word,
                "word_int": canon_int,
                "p": p,
                "s": s,
                "signed_s": signed_shift(s, p),
                "temporal_period": L,
                "kind": "fixed_point" if s == 0 else "pure_shift",
                "is_uniform": p == 1,
            }
            seen[word] = row
            candidates.append(row)
    candidates.sort(key=lambda r: (r["p"], r["word"], r["s"]))
    return {
        "rule": rule,
        "p_max": p_max,
        "states_enumerated": enumerated,
        "checks": checks,
        "failures": failures,
        "candidate_count": len(candidates),
        "fixed_point_count": sum(1 for c in candidates if c["kind"] == "fixed_point"),
        "pure_shift_count": sum(1 for c in candidates if c["kind"] == "pure_shift"),
        "candidates": candidates,
    }
