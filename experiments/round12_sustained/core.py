"""Exact ECA / ring / background / species primitives for lane round12-sustained.

All arithmetic is exact integer/Boolean plus SHA-256 over deterministic ASCII
serialisations.  Conventions follow project ``context.md``:

* ECA rule ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1``.
* Ring: cell ``i`` is bit ``i``, cell 0 leftmost; neighbours ``i-1, i+1 mod n``.
* ``shift_s(w)[i] = w[(i - s) mod p]`` (patterns move right for ``s > 0``).
* Background cycle ``B_0..B_{L-1}`` with minimal spatial period ``p`` and
  temporal period ``L``; ``B_t[i] = B_{t mod L}[i mod p]``.
* Defect ``D_t = X_t XOR B_t``.
"""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from math import gcd
from typing import Dict, Iterable, List, Optional, Sequence, Tuple


def rule_bit(rule: int, l: int, c: int, h: int) -> int:
    return (rule >> (4 * int(l) + 2 * int(c) + int(h))) & 1


def step_ring(x: int, rule: int, n: int) -> int:
    if n <= 0:
        raise ValueError("ring must be non-empty")
    if x < 0 or (x >> n):
        raise ValueError("row has bits outside ring")
    full = (1 << n) - 1
    left = ((x << 1) & full) | (x >> (n - 1))
    center = x
    right = (x >> 1) | ((x & 1) << (n - 1))
    if rule == 110:
        return (((~left) & (center | right)) | (left & (center ^ right))) & full
    if rule == 54:
        return ((left | right) ^ center) & full
    if rule == 184:
        return ((left & ~center) | (center & right) | (left & right)) & full
    out = 0
    for idx in range(8):
        if (rule >> idx) & 1:
            lb = (idx >> 2) & 1
            cb = (idx >> 1) & 1
            hb = idx & 1
            m = left if lb else (~left & full)
            m &= center if cb else (~center & full)
            m &= right if hb else (~right & full)
            out |= m
    return out & full


def shift_row(x: int, s: int, n: int) -> int:
    """``shift_s(x)[i] = x[(i - s) mod n]``."""
    s %= n
    if s == 0:
        return x
    full = (1 << n) - 1
    return ((x << s) | (x >> (n - s))) & full


def word_to_int(word: str, n: Optional[int] = None) -> int:
    p = len(word)
    if p == 0:
        raise ValueError("empty word")
    if n is None:
        n = p
    x = 0
    for i in range(n):
        if word[i % p] == "1":
            x |= 1 << i
    return x


def int_to_word(x: int, n: int) -> str:
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def periodic_row(word: str, p: int, n: int) -> int:
    return word_to_int(word, n)


def offsets_from_int(x: int) -> Tuple[int, ...]:
    out = []
    y = x
    while y:
        lsb = y & -y
        out.append(lsb.bit_length() - 1)
        y ^= lsb
    return tuple(out)


def minimal_spatial_period(word: str) -> int:
    p = len(word)
    for d in range(1, p + 1):
        if p % d == 0 and all(word[i] == word[i % d] for i in range(p)):
            return d
    return p


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def hash_rows(rows: Sequence[int], n: int, header: str) -> str:
    width = (n + 3) // 4
    body = header + "\n" + "".join(f"{r:0{width}x}\n" for r in rows)
    return sha256_text(body)


def rows_to_text(rows: Sequence[int], n: int, header: str = "") -> str:
    lines = [header] if header else []
    for x in rows:
        lines.append("".join("1" if (x >> i) & 1 else "0" for i in range(n)))
    return "\n".join(lines)


def hash_rows_text(rows: Sequence[int], n: int, header: str = "") -> str:
    return sha256_text(rows_to_text(rows, n, header))


def shift_word(word: str, s: int) -> str:
    p = len(word)
    s %= p
    return "".join(word[(i - s) % p] for i in range(p))


def enumerate_cycles(rule: int, p_max: int, L_max: int) -> List[Dict]:
    """Exact periodic background cycles with minimal spatial period p<=p_max
    and minimal temporal period L<=L_max, canonicalised by spatial rotation and
    temporal origin (same convention as Round-11 lane A4)."""
    seen = {}
    for p in range(1, p_max + 1):
        for x in range(1 << p):
            word = int_to_word(x, p)
            if minimal_spatial_period(word) != p:
                continue
            cur = x
            orbit: List[int] = []
            idx: Dict[int, int] = {}
            for t in range(L_max + 1):
                if cur in idx:
                    pre = idx[cur]
                    if pre == 0:
                        L = t
                        if L <= L_max:
                            words = [int_to_word(s, p) for s in orbit]
                            best = None
                            for i in range(L):
                                for sh in range(p):
                                    cand = tuple(shift_word(words[(i + r) % L], sh) for r in range(L))
                                    if best is None or cand < best:
                                        best = cand
                            key = (rule, p, L, best)
                            if key not in seen:
                                pure = False
                                s_raw = None
                                for s in range(p):
                                    if word_to_int(shift_word(best[0], s)) == step_ring(word_to_int(best[0]), rule, p):
                                        pure = True
                                        s_raw = s
                                        break
                                seen[key] = {
                                    "rule": rule,
                                    "p": p,
                                    "L": L,
                                    "words": list(best),
                                    "pure_shift": pure,
                                    "shift_s": s_raw,
                                }
                    break
                idx[cur] = t
                orbit.append(cur)
                cur = step_ring(cur, rule, p)
    return sorted(seen.values(), key=lambda c: (c["p"], c["L"], c["words"]))


def background_rows(cycle: Dict, n: int, times: Iterable[int]) -> Dict[int, int]:
    return {t: word_to_int(cycle["words"][t % cycle["L"]], n) for t in times}


def velocity_fraction(sp: Dict) -> Fraction:
    return Fraction(sp["e"], sp["q"])


def find_alignments(cycle: Dict, sp: Dict, align_periods: int = 16) -> List[Dict]:
    """Exact finite placement test: placement (phase, anchor_residue) is valid
    iff it reproduces the full species cycle for the declared alignment horizon."""
    rule = cycle["rule"]
    p = cycle["p"]
    n = max(p * align_periods, 160)
    if n % p:
        n += p - (n % p)
    q = sp["q"]
    horizon = max(2 * q + 2 * cycle["L"] + 10, 30)
    B = [word_to_int(cycle["words"][t % cycle["L"]], n) for t in range(horizon + 1)]
    base = B[0]
    center = (n // 2 // p) * p
    shapes = sp["shapes"]
    steps = sp["steps"]
    out = []
    for phase0 in range(q):
        for a0 in range(p):
            anchor = center + a0
            D0 = 0
            for o in shapes[phase0]:
                D0 |= 1 << ((anchor + o) % n)
            cur = base ^ D0
            ok = True
            for t in range(horizon + 1):
                D = cur ^ B[t]
                ph = phase0
                a = anchor
                for _ in range(t):
                    a += steps[ph]
                    ph = (ph + 1) % q
                expect = 0
                for o in shapes[ph]:
                    expect |= 1 << ((a + o) % n)
                if D != expect:
                    ok = False
                    break
                if t < horizon:
                    cur = step_ring(cur, rule, n)
            if ok:
                out.append({"phase": phase0, "anchor_residue": a0})
    return out


def canonical_shape_rotation(shapes: Sequence[Sequence[int]], steps: Sequence[int]) -> Tuple[Tuple[Tuple[int, ...], ...], Tuple[int, ...]]:
    q = len(shapes)
    block = tuple(tuple(sh) for sh in shapes)
    best = None
    for r in range(q):
        cand = (tuple(block[(r + i) % q] for i in range(q)), tuple(steps[(r + i) % q] for i in range(q)))
        if best is None or cand < best:
            best = cand
    return best


def canonical_species_id(rule: int, cycle: Dict, sp: Dict, prefix: int = 12) -> str:
    payload = {
        "rule": rule,
        "background": cycle["words"],
        "q": sp["q"],
        "d": sp["e"],
        "steps": list(sp["steps"]),
        "shapes": [list(sh) for sh in sp["shapes"]],
        "width": sp["defect_width"],
        "readout": "defect_support_cycle",
        "reflection": False,
    }
    text = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return f"R{rule}-{sha256_text(text)[:prefix]}"
