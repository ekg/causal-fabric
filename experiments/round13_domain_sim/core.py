"""Exact elementary cellular-automaton, ring and vacuum-orbit primitives.

Round-13 lane B1 (``domain-simulator``) core utilities.  All arithmetic is exact
integer / Boolean arithmetic on finite rings plus SHA-256 over declared
deterministic serialisations.  No floating point, no random sampling, no
wall-clock dependence.

Canonical conventions (shared with Rounds 11-13):

* Rule: ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1``, ``R in 0..255``.
* Ring: cell ``i`` is bit ``i`` of an integer, cell 0 leftmost, synchronous
  radius-one update with neighbours ``i-1, i+1 mod N``.
* Shift: ``shift_s(w)[i] = w[(i - s) mod p]`` (pattern moves right for
  ``s > 0``); ``shift_row(x, s, n)`` is the ring analogue.
* Vacuum orbit: a periodic word ``w`` of minimal spatial period ``p`` with
  ``F_R(w) = shift_s(w)``, raw ``s in 0..p-1``, temporal period
  ``L = p/gcd(p, s)`` and phase formula ``F_R^t(w)[i] = w[(i - s*t) mod p]``.
* Vacuum phase ``phi in Z_p``: the background row
  ``B_t^phi[i] = w[(i - s*t - phi) mod p]``.  A global spatial translation by
  ``k`` adds ``k`` to every phase; a temporal-origin shift by ``tau`` adds
  ``s*tau``; every phase difference ``phi_R - phi_L (mod p)`` is invariant.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from math import gcd
from typing import Dict, List, Optional, Sequence, Tuple


# ---------------------------------------------------------------------------
# Operation counters (declared cost coordinates, kept separate)
# ---------------------------------------------------------------------------


class Counters:
    """Exact integer counters for declared cost coordinates."""

    def __init__(self) -> None:
        self.data: Dict[str, int] = {}

    def add(self, key: str, amount: int = 1) -> None:
        self.data[key] = self.data.get(key, 0) + amount

    def get(self, key: str) -> int:
        return self.data.get(key, 0)

    def snapshot(self) -> Dict[str, int]:
        return {k: self.data[k] for k in sorted(self.data)}


# ---------------------------------------------------------------------------
# Rule and ring primitives
# ---------------------------------------------------------------------------


def rule_bit(rule: int, l: int, c: int, h: int) -> int:
    """ECA local rule ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1``."""
    if not (0 <= rule <= 255):
        raise ValueError("rule must be in 0..255")
    return (rule >> (4 * l + 2 * c + h)) & 1


def step_row(x: int, n: int, rule: int) -> int:
    """One exact radius-one ring update on an ``n``-bit integer row."""
    if n <= 0:
        raise ValueError("ring must be non-empty")
    if x < 0 or x >> n:
        raise ValueError("row has bits outside the ring")
    full = (1 << n) - 1
    left = ((x << 1) & full) | (x >> (n - 1))
    center = x
    right = (x >> 1) | ((x & 1) << (n - 1))
    out = 0
    for idx in range(8):
        if (rule >> idx) & 1:
            lbit = (idx >> 2) & 1
            cbit = (idx >> 1) & 1
            hbit = idx & 1
            m = left if lbit else (~left & full)
            m &= center if cbit else (~center & full)
            m &= right if hbit else (~right & full)
            out |= m
    return out


def shift_row(x: int, s: int, n: int) -> int:
    """Ring shift ``shift_row(x, s, n)[i] = x[(i - s) mod n]``."""
    if n <= 0:
        raise ValueError("ring must be non-empty")
    if x < 0 or x >> n:
        raise ValueError("row has bits outside the ring")
    s %= n
    if s == 0:
        return x
    full = (1 << n) - 1
    return ((x << s) | (x >> (n - s))) & full


def shift_word(word: str, s: int) -> str:
    """Cyclic word shift ``shift_word(w, s)[i] = w[(i - s) mod len(w)]``."""
    p = len(word)
    if p == 0:
        raise ValueError("empty word")
    s %= p
    return "".join(word[(i - s) % p] for i in range(p))


def int_from_word(word: str, n: Optional[int] = None) -> int:
    """Encode a left-to-right periodic bit string into an ``n``-bit row."""
    if not word:
        raise ValueError("empty word")
    if any(ch not in "01" for ch in word):
        raise ValueError("word must contain only 0/1")
    p = len(word)
    if n is None:
        n = p
    x = 0
    for i in range(n):
        if word[i % p] == "1":
            x |= 1 << i
    return x


def periodic_row(pattern_int: int, p: int, n: int) -> int:
    """Repeat a ``p``-bit pattern (cell 0 leftmost) to an ``n``-bit row.

    Uses exact doubling (``O(log n)`` big-integer shifts) instead of a per-cell
    loop; the result is identical to tiling the pattern ``n // p`` times (plus
    the remaining prefix).
    """
    if p <= 0 or n <= 0:
        raise ValueError("pattern and row lengths must be positive")
    if pattern_int < 0 or pattern_int >> p:
        raise ValueError("pattern bits outside period")
    row = pattern_int
    width = p
    if p >= n:
        return pattern_int & ((1 << n) - 1)
    while width * 2 <= n:
        row |= row << width
        width *= 2
    rem = n - width
    if rem > 0:
        # ``row`` is already a valid periodic word of width ``width >= p``, so
        # its own low ``rem`` bits are the required continuation.
        row |= (row & ((1 << rem) - 1)) << width
    return row


def minimal_period_word(word: str) -> int:
    """Minimal spatial period of a non-empty cyclic binary word."""
    p = len(word)
    for d in range(1, p + 1):
        if p % d == 0 and word == word[:d] * (p // d):
            return d
    return p


def canonical_rotation(word: str) -> Tuple[str, int]:
    """Lexicographically smallest cyclic rotation and its offset."""
    p = len(word)
    best: Optional[str] = None
    best_k = 0
    for k in range(p):
        cand = shift_word(word, k)
        if best is None or cand < best:
            best = cand
            best_k = k
    assert best is not None
    return best, best_k


def signed_shift(s: int, p: int) -> int:
    """Signed representative of ``s`` in ``(-p/2, p/2]``."""
    r = s % p
    return r - p if r > p // 2 else r


# ---------------------------------------------------------------------------
# Hashing (deterministic serialisations only)
# ---------------------------------------------------------------------------


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def rows_to_text(rows: Sequence[int], n: int, header: str = "") -> str:
    """Canonical serialisation of a row sequence (cell 0 leftmost)."""
    lines = [header] if header else []
    for x in rows:
        lines.append("".join("1" if (x >> i) & 1 else "0" for i in range(n)))
    return "\n".join(lines)


def hash_rows(rows: Sequence[int], n: int, header: str = "") -> str:
    return sha256_text(rows_to_text(rows, n, header))


# ---------------------------------------------------------------------------
# Rule-derived vacuum orbits
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class VacuumOrbit:
    """A rule-derived pure-shift periodic vacuum orbit.

    ``word`` has minimal spatial period ``p`` and satisfies
    ``F_R(word) = shift_{s_raw}(word)``; ``L = p / gcd(p, s_raw)``.
    """

    rule: int
    word: str
    p: int
    s_raw: int
    L: int
    canonical_word: str
    canonical_offset: int

    @property
    def s_signed(self) -> int:
        return signed_shift(self.s_raw, self.p)

    def phase_pattern(self, t: int, phi: int) -> int:
        """``p``-bit pattern of ``B_t^phi[i] = w[(i - s*t - phi) mod p]``."""
        base = int_from_word(self.word)
        return shift_row(base, (self.s_raw * t + phi) % self.p, self.p)

    def phase_row(self, n: int, t: int, phi: int) -> int:
        """Exact background row ``B_t^phi`` on an ``n``-ring (``p | n``)."""
        if n % self.p != 0:
            raise ValueError("ring size must be a multiple of the orbit period")
        return periodic_row(self.phase_pattern(t, phi), self.p, n)

    def phase_bit(self, i: int, t: int, phi: int) -> int:
        return 1 if self.word[(i - self.s_raw * t - phi) % self.p] == "1" else 0

    def validate(self, n: int, times: Sequence[int]) -> Dict[str, int]:
        """Exact finite-horizon verification of the orbit and phase formula."""
        structure_failures = 0
        if minimal_period_word(self.word) != self.p:
            structure_failures += 1
        mask = (1 << self.p) - 1
        if (step_row(int_from_word(self.word), self.p, self.rule) & mask) != int_from_word(
            shift_word(self.word, self.s_raw)
        ):
            structure_failures += 1
        if self.L != self.p // gcd(self.p, self.s_raw):
            structure_failures += 1
        phase_failures = 0
        for phi in range(self.p):
            row = self.phase_row(n, 0, phi)
            t_cur = 0
            for t in times:
                while t_cur < t:
                    row = step_row(row, n, self.rule)
                    t_cur += 1
                if row != self.phase_row(n, t, phi):
                    phase_failures += 1
        return {
            "structure_failures": structure_failures,
            "phase_rows_checked": len(times) * self.p,
            "phase_formula_failures": phase_failures,
        }


def enumerate_pure_shift_orbits(rule: int, p_max: int = 14) -> List[VacuumOrbit]:
    """Exhaustively list canonical pure-shift vacuum orbits with ``p <= p_max``.

    Every word of each spatial period ``p <= p_max`` is tested for
    ``F_R(w) = shift_s(w)``; the lexicographically smallest cyclic rotation is
    stored as ``word`` so each spatial-shift class appears once and phase labels
    are canonically fixed.
    """
    orbits: List[VacuumOrbit] = []
    seen = set()
    for p in range(1, p_max + 1):
        mask = (1 << p) - 1
        for pattern in range(1 << p):
            word = "".join("1" if (pattern >> i) & 1 else "0" for i in range(p))
            if minimal_period_word(word) != p:
                continue
            canon, offset = canonical_rotation(word)
            if canon in seen:
                continue
            image = step_row(pattern, p, rule) & mask
            s_hit: Optional[int] = None
            for s in range(p):
                if image == int_from_word(shift_word(word, s)):
                    s_hit = s
                    break
            if s_hit is None:
                continue
            seen.add(canon)
            orbits.append(
                VacuumOrbit(
                    rule=rule,
                    word=canon,
                    p=p,
                    s_raw=s_hit,
                    L=p // gcd(p, s_hit),
                    canonical_word=canon,
                    canonical_offset=0,
                )
            )
    orbits.sort(key=lambda o: (o.p, o.canonical_word))
    return orbits


def select_ether_orbit(rule: int, p_max: int = 14) -> VacuumOrbit:
    """Deterministic selection of the maximal-period pure-shift vacuum orbit."""
    orbits = enumerate_pure_shift_orbits(rule, p_max)
    if not orbits:
        raise ValueError("no pure-shift orbit within the declared cap")
    best = max(orbits, key=lambda o: (o.p, -ord("0")))
    max_p = best.p
    tied = [o for o in orbits if o.p == max_p]
    if len(tied) != 1:
        tied.sort(key=lambda o: o.canonical_word)
        best = tied[0]
    return best
