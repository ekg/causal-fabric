"""Fresh exact ECA primitives for the Round-14 bench lane.

Stdlib only.  No sibling-lane code is imported.  Every operation is exact
integer / Boolean arithmetic on finite rings and lines.

Conventions (mandatory, fixed and tested):

* Rule: ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1``.
* Ring/line: cell ``i`` is bit ``i`` of an integer, cell ``0`` leftmost;
  ring neighbours are ``(i-1) mod N`` and ``(i+1) mod N``.
* Shift: ``shift_s(w)[i] = w[(i-s) mod N]`` (a pattern moves right for
  ``s > 0``).
* Pure-shift background: minimal-period word ``w`` of spatial period ``p``
  with ``F_R(w) = shift_s(w)``; temporal period ``L = p/gcd(p, s)``
  (``L = 1`` when ``s = 0``).  In the laboratory frame
  ``F_R^t(w)[i] = w[(i - s*t) mod p]``.
* Comoving frame: ``Y_t = shift_{-s*t}(X_t)``; the time-independent map is
  ``G = shift_{-s} o F_R``, with ``G(w) = w``.  The comoving defect is
  ``E_t = Y_t XOR w``.
"""

from __future__ import annotations

import math
from typing import Dict, List, Tuple

PANEL: Tuple[int, ...] = (110, 54, 184, 30, 45, 22, 90, 0, 255)
CONTROLS: Tuple[int, ...] = (8, 170, 204)
ALL_RULES: Tuple[int, ...] = PANEL + CONTROLS


def rule_output(rule: int, l: int, c: int, h: int) -> int:
    """Canonical ECA truth-table access."""
    return (rule >> (4 * l + 2 * c + h)) & 1


def tuple_ring_step(row: List[int], rule: int) -> List[int]:
    """Independent brute-force ring step on a tuple/list of bits."""
    n = len(row)
    return [
        rule_output(rule, row[(i - 1) % n], row[i], row[(i + 1) % n])
        for i in range(n)
    ]


def word_to_int(word: str) -> int:
    """Bit ``i`` is ``word[i]`` (cell 0 = LSB)."""
    x = 0
    for i, ch in enumerate(word):
        if ch == "1":
            x |= 1 << i
    return x


def int_to_word(x: int, n: int) -> str:
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def shift_int(x: int, k: int, n: int) -> int:
    """``shift_k(x)[i] = x[(i-k) mod n]``; pattern moves right for k > 0."""
    mask = (1 << n) - 1
    k %= n
    if k == 0:
        return x & mask
    return ((x << k) | (x >> (n - k))) & mask


def ring_step_int(x: int, rule: int, n: int) -> int:
    """Exact bitwise ECA step on an n-cell ring (cell i = bit i)."""
    mask = (1 << n) - 1
    x &= mask
    left = ((x << 1) & mask) | (x >> (n - 1)) if n > 1 else x
    right = (x >> 1) | ((x & 1) << (n - 1)) if n > 1 else x
    out = 0
    for lval in (0, 1):
        lmask = left if lval else (left ^ mask)
        for cval in (0, 1):
            cmask = x if cval else (x ^ mask)
            lc = lmask & cmask
            for hval in (0, 1):
                if rule_output(rule, lval, cval, hval):
                    hmask = right if hval else (right ^ mask)
                    out |= lc & hmask
    return out & mask


def line_step_int(x: int, rule: int, w: int, left_bit: int, right_bit: int) -> int:
    """Exact step on an open line of ``w`` cells with explicit boundary bits.

    ``left_bit`` is the time-t value of cell ``-1`` (left neighbour of cell 0)
    and ``right_bit`` the time-t value of cell ``w`` (right neighbour of cell
    ``w-1``).  The output is the time-(t+1) row on cells ``0..w-1``.
    """
    mask = (1 << w) - 1
    x &= mask
    left = ((x << 1) & mask) | (left_bit & 1)
    right = (x >> 1) | ((right_bit & 1) << (w - 1))
    out = 0
    for lval in (0, 1):
        lmask = left if lval else (left ^ mask)
        for cval in (0, 1):
            cmask = x if cval else (x ^ mask)
            lc = lmask & cmask
            for hval in (0, 1):
                if rule_output(rule, lval, cval, hval):
                    hmask = right if hval else (right ^ mask)
                    out |= lc & hmask
    return out & mask


def comoving_step_int(y: int, rule: int, s: int, n: int) -> int:
    """One step of ``G = shift_{-s} o F_R`` on an n-cell ring."""
    return shift_int(ring_step_int(y, rule, n), -s, n)


def periodic_word_int(word: str, n: int) -> int:
    """Extend a minimal-period word periodically to an n-cell ring."""
    p = len(word)
    if n % p != 0:
        raise ValueError("ring width must be a multiple of the word period")
    x = 0
    for i in range(n):
        if word[i % p] == "1":
            x |= 1 << i
    return x


def phase_row_int(word: str, phase: int, n: int) -> int:
    """Row ``phase_phase[i] = word[(i - phase) mod p]`` on an n-cell ring."""
    p = len(word)
    if n % p != 0:
        raise ValueError("ring width must be a multiple of the word period")
    x = 0
    for i in range(n):
        if word[(i - phase) % p] == "1":
            x |= 1 << i
    return x


def _minimal_period_int(x: int, p: int) -> bool:
    """True iff the p-bit word x has minimal spatial period exactly p."""
    for d in range(1, p):
        if p % d != 0:
            continue
        base = x & ((1 << d) - 1)
        rep = 0
        for k in range(0, p, d):
            rep |= base << k
        if rep == x:
            return False
    return True


def _canonical_rotation(word: str) -> str:
    p = len(word)
    return min(word[k:] + word[:k] for k in range(p))


def signed_shift(s: int, p: int) -> int:
    """Signed balanced representative in ``(-p/2, p/2]``."""
    if s <= p // 2:
        return s
    return s - p


def pure_shift_census(rule: int, p_max: int) -> Dict[str, object]:
    """Exact census of pure-shift background orbits with minimal period <= p_max.

    Elementary/primitive words are enumerated per period; a word is accepted
    when its periodic step is a cyclic shift.  Orbits are canonicalized by the
    lexicographically smallest rotation and deduplicated.  Every accepted
    candidate is re-checked against the phase formula at all ``p`` cells.
    """
    seen: Dict[Tuple[int, str], Dict[str, object]] = {}
    words_tested = 0
    candidates_checked = 0
    failures = 0
    for p in range(1, p_max + 1):
        for x in range(1 << p):
            if not _minimal_period_int(x, p):
                continue
            words_tested += 1
            y = ring_step_int(x, rule, p)
            word = int_to_word(x, p)
            found_s = None
            for s in range(p):
                if y == shift_int(x, s, p):
                    found_s = s
                    break
            if found_s is None:
                continue
            canon = _canonical_rotation(word)
            key = (p, canon)
            if key in seen:
                continue
            s = found_s
            # Lemma 1 (phase formula) direct check at all p cells.
            ok = True
            for i in range(p):
                lhs = rule_output(
                    rule,
                    int(canon[(i - 1) % p]),
                    int(canon[i]),
                    int(canon[(i + 1) % p]),
                )
                rhs = int(canon[(i - s) % p])
                if lhs != rhs:
                    ok = False
                candidates_checked += 1
                if lhs != rhs:
                    failures += 1
            if not ok:
                continue
            L = p // math.gcd(p, s)
            seen[key] = {
                "rule": rule,
                "word": canon,
                "p": p,
                "s": s,
                "signed_s": signed_shift(s, p),
                "temporal_period": L,
                "kind": "pure_shift",
                "background_id": f"r{rule}_p{p}_{canon}_s{s}",
            }
    candidates = sorted(seen.values(), key=lambda c: (c["p"], c["word"]))
    return {
        "rule": rule,
        "p_max": p_max,
        "words_tested": words_tested,
        "candidates": candidates,
        "candidate_count": len(candidates),
        "phase_checks": candidates_checked,
        "phase_failures": failures,
    }


def select_background(census: Dict[str, object], p_max: int) -> Dict[str, object]:
    """Declared rule-only selection: max p, then max L, then lexicographic word."""
    pool = [c for c in census["candidates"] if c["p"] <= p_max]
    if not pool:
        raise ValueError("empty background pool")
    max_p = max(c["p"] for c in pool)
    pool_p = [c for c in pool if c["p"] == max_p]
    max_l = max(c["temporal_period"] for c in pool_p)
    pool_pl = [c for c in pool_p if c["temporal_period"] == max_l]
    chosen = min(pool_pl, key=lambda c: c["word"])
    return {
        "rule": census["rule"],
        "p_max": p_max,
        "policy": "max_p_then_max_temporal_period_then_lexicographic_min_word",
        "candidate_pool_size": len(pool),
        "selected": dict(chosen),
    }
