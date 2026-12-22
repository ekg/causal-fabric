"""Exact elementary cellular-automaton and background-orbit primitives.

Round-13 lane A1 (`refdom-formalism`) core utilities.  All arithmetic is exact
integer / boolean / rational arithmetic on finite rings plus SHA-256 over
declared deterministic serializations.  No floating point is used.

Canonical conventions (shared with Rounds 11-13):

* Rule: ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1``.
* Ring: cell ``i`` is bit ``i`` of an integer, cell 0 leftmost, synchronous
  radius-one update with neighbours ``i-1, i+1 mod N``.
* Shift: ``shift_s(w)[i] = w[(i - s) mod p]`` (pattern moves right for
  ``s > 0``).  ``shift_row(x, s, n)`` is the ring analogue.
* Background: a spatial word ``w`` of minimal spatial period ``p`` with
  ``F_R(w) = shift_s(w)``; temporal period ``L = p / gcd(p, s)`` and
  ``F_R^t(w)[i] = w[(i - s t) mod p]``.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from math import gcd
from typing import Dict, List, Optional, Sequence, Tuple


# ---------------------------------------------------------------------------
# Rule and ring primitives
# ---------------------------------------------------------------------------


def rule_bit(rule: int, l: int, c: int, h: int) -> int:
    """ECA local rule ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1``."""
    if not (0 <= rule <= 255):
        raise ValueError("rule must be in 0..255")
    return (rule >> (4 * l + 2 * c + h)) & 1


def step_row(x: int, n: int, rule: int) -> int:
    """One exact radius-one ring update on an ``n``-bit integer row.

    Bitwise implementation of the ECA rule table: for each of the up to eight
    neighbourhood patterns, cells matching that pattern are selected with a
    mask and OR-ed into the output if the rule bit is 1.
    """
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


def word_from_int(x: int, n: int) -> str:
    """Canonical left-to-right bit string (cell 0 first)."""
    if n <= 0:
        raise ValueError("row must be non-empty")
    if x < 0 or x >> n:
        raise ValueError("row has bits outside the requested width")
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def int_from_word(word: str, n: Optional[int] = None) -> int:
    """Encode a periodic left-to-right bit string into an ``n``-bit row."""
    if not word:
        raise ValueError("empty word")
    if any(ch not in "01" for ch in word):
        raise ValueError("word must contain only 0/1")
    if n is None:
        n = len(word)
    p = len(word)
    x = 0
    for i in range(n):
        if word[i % p] == "1":
            x |= 1 << i
    return x


def periodic_row(pattern_int: int, p: int, n: int) -> int:
    """Repeat a ``p``-bit pattern (cell 0 leftmost) to an ``n``-bit row."""
    if p <= 0 or n <= 0:
        raise ValueError("pattern and row lengths must be positive")
    if pattern_int < 0 or pattern_int >> p:
        raise ValueError("pattern bits outside period")
    out = 0
    offset = 0
    while offset < n:
        out |= pattern_int << offset
        offset += p
    return out & ((1 << n) - 1)


# ---------------------------------------------------------------------------
# Canonicalization, shifts, hashes
# ---------------------------------------------------------------------------


def canonical_rotation(word: str) -> Tuple[str, int]:
    """Lexicographically smallest cyclic rotation and its left-rotation offset.

    ``canonical = word[offset:] + word[:offset]``.
    """
    if not word:
        raise ValueError("empty word")
    p = len(word)
    best = word
    best_off = 0
    for off in range(1, p):
        rot = word[off:] + word[:off]
        if rot < best:
            best = rot
            best_off = off
    return best, best_off


def minimal_period_word(word: str) -> int:
    """Minimal spatial period of a periodic word."""
    p = len(word)
    for d in range(1, p + 1):
        if p % d == 0 and all(word[i] == word[i % d] for i in range(p)):
            return d
    return p


def signed_shift(s: int, p: int) -> int:
    """Declared signed representative of ``s mod p`` in ``(-p/2, p/2]``."""
    s %= p
    if s > p // 2:
        s -= p
    return s


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def hash_rows(rows: Sequence[int], n: int, header: str) -> str:
    """SHA-256 of a canonical fixed-width hex row series (Round-11 format)."""
    width = (n + 3) // 4
    body = header + "\n" + "".join(f"{row:0{width}x}\n" for row in rows)
    return sha256_text(body)


# ---------------------------------------------------------------------------
# Rule-derived vacuum backgrounds (pure-shift periodic words)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class BackgroundOrbit:
    """A rule-derived pure-shift periodic background orbit.

    ``word`` is the declared representative of minimal spatial period ``p``;
    ``s_raw`` in ``0..p-1`` satisfies ``F_R(word) = shift_{s_raw}(word)`` and
    ``L = p / gcd(p, s_raw)``.  ``canonical_word`` is the lexicographically
    smallest cyclic rotation (spatial-shift class representative).
    """

    rule: int
    p: int
    word: str
    s_raw: int
    L: int
    canonical_word: str
    canonical_offset: int
    pure_shift: bool = True

    @property
    def s_signed(self) -> int:
        return signed_shift(self.s_raw, self.p)

    @property
    def cycle_words(self) -> List[str]:
        """Rows ``B_0 .. B_{L-1}`` of the declared phase/time origin."""
        return [shift_word(self.word, self.s_raw * t) for t in range(self.L)]

    def phase_background_row(self, n: int, t: int, phi: int = 0) -> int:
        """Exact background row ``w[(i - s t - phi) mod p]`` on an n-ring.

        ``phi`` is the declared spatial phase displacement in ``Z_p``.
        """
        pattern = int_from_word(self.word)
        rotated = shift_row(pattern, (self.s_raw * t + phi) % self.p, self.p)
        return periodic_row(rotated, self.p, n)

    def phase_bit(self, i: int, t: int, phi: int = 0) -> int:
        """Background bit at cell ``i``, time ``t``, phase ``phi``."""
        return 1 if self.word[(i - self.s_raw * t - phi) % self.p] == "1" else 0

    def validate(self, times: Sequence[int], n: int, phi: int = 0) -> Dict[str, int]:
        """Exact finite-horizon verification of the phase formula.

        Checks (i) ``F_R(word) = shift_{s_raw}(word)``, (ii) minimal spatial
        period ``p``, (iii) minimal temporal period ``L``, and (iv) the row
        phase formula ``F_R^t(phase_background_row(n, 0, phi)) ==
        phase_background_row(n, t, phi)`` for every declared ``t``.
        """
        failures = 0
        if minimal_period_word(self.word) != self.p:
            failures += 1
        if int_from_word(shift_word(self.word, self.s_raw)) != step_row(
            int_from_word(self.word), self.p, self.rule
        ):
            failures += 1
        # temporal period minimality
        cur = int_from_word(self.word)
        seen = {cur: 0}
        L_found: Optional[int] = None
        for t in range(1, self.L + 1):
            cur = step_row(cur, self.p, self.rule)
            if cur == int_from_word(self.word):
                L_found = t
                break
        if L_found != self.L:
            failures += 1
        row0 = self.phase_background_row(n, 0, phi)
        cur_row = row0
        phase_failures = 0
        prev_t = 0
        for t in times:
            while prev_t < t:
                cur_row = step_row(cur_row, n, self.rule)
                prev_t += 1
            if cur_row != self.phase_background_row(n, t, phi):
                phase_failures += 1
        return {
            "structure_failures": failures,
            "phase_formula_checks": len(times),
            "phase_formula_failures": phase_failures,
        }


def enumerate_pure_shift_backgrounds(
    rule: int, p_max: int = 14
) -> List[BackgroundOrbit]:
    """Exact census of pure-shift periodic backgrounds with ``p <= p_max``.

    Every word of minimal spatial period ``p`` is tested for
    ``F_R(w) = shift_s(w)`` for some ``s in 0..p-1``; canonical orbits are
    deduplicated by the lexicographically minimal cyclic rotation.  The census
    is exact for the declared cap ``p_max`` and makes no unbounded claim.
    """
    orbits: Dict[Tuple[int, str], BackgroundOrbit] = {}
    for p in range(1, p_max + 1):
        for x in range(1 << p):
            word = word_from_int(x, p)
            if minimal_period_word(word) != p:
                continue
            fx = step_row(x, p, rule)
            s_found: Optional[int] = None
            for s in range(p):
                if fx == shift_row(x, s, p):
                    s_found = s
                    break
            if s_found is None:
                continue
            canon, off = canonical_rotation(word)
            key = (p, canon)
            if key not in orbits:
                L = p // gcd(p, s_found) if s_found != 0 else 1
                orbits[key] = BackgroundOrbit(
                    rule=rule,
                    p=p,
                    word=canon,
                    s_raw=s_found,
                    L=L,
                    canonical_word=canon,
                    canonical_offset=0,
                )
            else:
                # Rotation preserves the shift s of a pure-shift background.
                if orbits[key].s_raw != s_found:
                    raise RuntimeError("inconsistent pure-shift s under rotation")
    return [orbits[k] for k in sorted(orbits)]


def select_maximal_period_pure_shift(
    orbits: Sequence[BackgroundOrbit],
) -> BackgroundOrbit:
    """Select the unique pure-shift orbit of maximal minimal spatial period."""
    if not orbits:
        raise ValueError("empty background census")
    p_max = max(o.p for o in orbits)
    top = [o for o in orbits if o.p == p_max]
    if len(top) != 1:
        raise RuntimeError("maximal-period pure-shift background is not unique")
    return top[0]


def rule_reflection_symmetric(rule: int) -> bool:
    """Exact check whether ``f_R(l, c, h) == f_R(h, c, l)`` for all inputs."""
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                if rule_bit(rule, l, c, h) != rule_bit(rule, h, c, l):
                    return False
    return True


def orbit_reflection_invariant(orbit: BackgroundOrbit) -> bool:
    """Exact check whether reversing the background word yields a rotation."""
    rev = orbit.word[::-1]
    rotations = {orbit.word[s:] + orbit.word[:s] for s in range(orbit.p)}
    return rev in rotations
