"""Fresh, non-importing exact primitives for Round-14 lane C1 (``org-adv``).

Everything here is written from scratch using only the Python standard library:
ECA rule convention ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1``, ring/line
updates, pure-shift background certification, canonical rotations, exact
cycles, a declared sharp interface window detector and template-copy readout.

No module from any other ``experiments.round14_*`` lane is imported.
"""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

# ---------------------------------------------------------------------------
# Canonical helpers
# ---------------------------------------------------------------------------


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_json(obj: Any) -> str:
    return sha256_text(canonical_json(obj))


def sha256_file(path: str) -> Tuple[str, int]:
    raw = open(path, "rb").read()
    return hashlib.sha256(raw).hexdigest(), len(raw)


def popcount(x: int) -> int:
    return bin(x).count("1")


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * left + 2 * center + right)) & 1


def word_to_int(word: str) -> int:
    x = 0
    for i, ch in enumerate(word):
        if ch == "1":
            x |= 1 << i
    return x


def int_to_word(x: int, n: int) -> str:
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def row_sha256(x: int, n: int) -> str:
    return sha256_text(int_to_word(x, n))


# ---------------------------------------------------------------------------
# Exact ECA updates (bitwise ANF form plus independent naive implementations)
# ---------------------------------------------------------------------------


def anf_coefficients(rule: int) -> List[int]:
    truth = [rule_bit(rule, (k >> 2) & 1, (k >> 1) & 1, k & 1) for k in range(8)]
    coeff = [0] * 8
    for m in range(8):
        v = 0
        for k in range(8):
            if (k & m) == k:
                v ^= truth[k]
        coeff[m] = v
    return coeff


def _apply_anf(coeff: Sequence[int], left: int, centre: int, right: int, mask: int) -> int:
    y = 0
    if coeff[0]:
        y ^= mask
    if coeff[1]:
        y ^= right
    if coeff[2]:
        y ^= centre
    if coeff[3]:
        y ^= centre & right
    if coeff[4]:
        y ^= left
    if coeff[5]:
        y ^= left & right
    if coeff[6]:
        y ^= left & centre
    if coeff[7]:
        y ^= left & centre & right
    return y


def naive_ring_step(x: int, rule: int, n: int) -> int:
    y = 0
    for i in range(n):
        l = (x >> ((i - 1) % n)) & 1
        c = (x >> i) & 1
        h = (x >> ((i + 1) % n)) & 1
        if rule_bit(rule, l, c, h):
            y |= 1 << i
    return y


def naive_line_step(x: int, rule: int, n: int, left_pad: int = 0, right_pad: int = 0) -> int:
    y = 0
    for i in range(n):
        l = left_pad if i == 0 else (x >> (i - 1)) & 1
        c = (x >> i) & 1
        h = right_pad if i == n - 1 else (x >> (i + 1)) & 1
        if rule_bit(rule, l, c, h):
            y |= 1 << i
    return y


def ring_step(x: int, rule: int, n: int) -> int:
    mask = (1 << n) - 1
    coeff = anf_coefficients(rule)
    left = ((x << 1) & mask) | (x >> (n - 1))
    centre = x & mask
    right = (x >> 1) | ((x & 1) << (n - 1))
    return _apply_anf(coeff, left, centre, right, mask) & mask


def line_step(x: int, rule: int, n: int, left_pad: int = 0, right_pad: int = 0) -> int:
    mask = (1 << n) - 1
    coeff = anf_coefficients(rule)
    x &= mask
    left = ((x << 1) & mask) | (left_pad & 1)
    centre = x
    right = (x >> 1) | ((right_pad & 1) << (n - 1))
    return _apply_anf(coeff, left, centre, right, mask) & mask


def make_ring_stepper(rule: int, n: int):
    mask = (1 << n) - 1
    coeff = anf_coefficients(rule)

    def step(x: int) -> int:
        left = ((x << 1) & mask) | (x >> (n - 1))
        centre = x & mask
        right = (x >> 1) | ((x & 1) << (n - 1))
        return _apply_anf(coeff, left, centre, right, mask) & mask

    return step


def make_line_stepper_var(rule: int, n: int):
    """Line stepper with per-step boundary padding bits (lp, rp)."""
    mask = (1 << n) - 1
    coeff = anf_coefficients(rule)

    def step(x: int, left_pad: int, right_pad: int) -> int:
        xm = x & mask
        left = ((xm << 1) & mask) | (left_pad & 1)
        centre = xm
        right = (xm >> 1) | ((right_pad & 1) << (n - 1))
        return _apply_anf(coeff, left, centre, right, mask) & mask

    return step


def make_line_stepper(rule: int, n: int, left_pad: int = 0, right_pad: int = 0):
    mask = (1 << n) - 1
    coeff = anf_coefficients(rule)
    lp = left_pad & 1
    rp = right_pad & 1

    def step(x: int) -> int:
        xm = x & mask
        left = ((xm << 1) & mask) | lp
        centre = xm
        right = (xm >> 1) | (rp << (n - 1))
        return _apply_anf(coeff, left, centre, right, mask) & mask

    return step


# ---------------------------------------------------------------------------
# Shifts, rotations, background certification
# ---------------------------------------------------------------------------


def shift_int(x: int, k: int, n: int) -> int:
    """shift_k(x)[i] = x[(i-k) mod n]; patterns move right for k>0."""
    mask = (1 << n) - 1
    k %= n
    if k == 0:
        return x & mask
    return (((x & mask) << k) & mask) | ((x & mask) >> (n - k))


def canonical_rotation_int(x: int, p: int) -> int:
    mask = (1 << p) - 1
    best = x & mask
    y = best
    for _ in range(p):
        if y < best:
            best = y
        y = ((y << 1) & mask) | (y >> (p - 1))
    return best


def canonical_rotation_word(x: int, p: int) -> str:
    return int_to_word(canonical_rotation_int(x, p), p)


def canonical_word_lex(word: str) -> str:
    """Lexicographically minimal cyclic rotation of a word string."""
    p = len(word)
    return min(word[k:] + word[:k] for k in range(p))


def minimal_spatial_period_word(word: str) -> int:
    p = len(word)
    for d in range(1, p + 1):
        if p % d == 0 and all(word[i] == word[i % d] for i in range(p)):
            return d
    return p


def pure_shift_certificate(rule: int, word: str) -> Dict[str, Any]:
    """Certify F_R(word) = shift_s(word) on the minimal period-p ring."""
    p = len(word)
    base = word_to_int(word)
    image = naive_ring_step(base, rule, p)
    shifts = [s for s in range(p) if image == shift_int(base, s, p)]
    if not shifts:
        return {
            "rule": rule,
            "word": word,
            "p": p,
            "minimal_period": minimal_spatial_period_word(word),
            "image_word": int_to_word(image, p),
            "pure_shift": False,
            "shifts_found": [],
            "s": None,
            "signed_s": None,
            "L": None,
        }
    s = shifts[0]
    signed = s if s <= p // 2 else s - p
    g = 1
    a, b = p, s
    while b:
        a, b = b, a % b
    g = a
    return {
        "rule": rule,
        "word": word,
        "p": p,
        "minimal_period": minimal_spatial_period_word(word),
        "image_word": int_to_word(image, p),
        "pure_shift": True,
        "shifts_found": shifts,
        "s": s,
        "signed_s": signed,
        "L": p // g if s else 1,
    }


_CENSUS_CACHE: Dict[Tuple[int, int], Dict[str, Any]] = {}


def enumerate_pure_shift_orbits(rule: int, p_max: int = 14) -> Dict[str, Any]:
    """Enumerate all primitive words of minimal period p <= p_max.

    Mirrors the declared census convention: words of minimal spatial period p
    are tested for F_R(w) = shift_s(w); candidate orbits are deduplicated by
    ``(p, canonical_rotation_word)``.
    """
    cache_key = (int(rule), int(p_max))
    if cache_key in _CENSUS_CACHE:
        return _CENSUS_CACHE[cache_key]
    words_tested = 0
    orbits: Dict[Tuple[int, int], Dict[str, Any]] = {}
    for p in range(1, p_max + 1):
        mask = (1 << p) - 1
        step = make_ring_stepper(rule, p)
        for value in range(0, 1 << p):
            word = int_to_word(value, p)
            if minimal_spatial_period_word(word) != p:
                continue
            words_tested += 1
            x = value & mask
            image = step(x)
            for s in range(p):
                if image == shift_int(x, s, p):
                    can = canonical_rotation_int(x, p)
                    key = (p, can)
                    if key not in orbits:
                        signed = s if s <= p // 2 else s - p
                        g = 1
                        a, b = p, s
                        while b:
                            a, b = b, a % b
                        g = a
                        orbits[key] = {
                            "p": p,
                            "word": canonical_word_lex(int_to_word(can, p)),
                            "s": s,
                            "signed_s": signed,
                            "L": p // g if s else 1,
                        }
                    break
    result = {
        "rule": rule,
        "p_max": p_max,
        "words_tested": words_tested,
        "orbit_count": len(orbits),
        "orbits": {
            f"{p}:{int_to_word(can, p)}": rec
            for (p, can), rec in sorted(orbits.items())
        },
    }
    _CENSUS_CACHE[cache_key] = result
    return result


def background_row(
    word: str, s: int, t: int, n: int, phi: int = 0
) -> int:
    p = len(word)
    if n % p != 0:
        raise ValueError("ring/line width must be a multiple of background period")
    x = 0
    for i in range(n):
        if word[(i - s * t - phi) % p] == "1":
            x |= 1 << i
    return x


def background_row_any_width(word: str, s: int, t: int, n: int, phi: int = 0) -> int:
    p = len(word)
    x = 0
    for i in range(n):
        if word[(i - s * t - phi) % p] == "1":
            x |= 1 << i
    return x


def defect_row(row: int, word: str, s: int, t: int, n: int, phi: int = 0) -> int:
    return row ^ background_row_any_width(word, s, t, n, phi)


def line_background_padding(
    word: str, s: int, t: int, n: int, phi: int = 0
) -> Tuple[int, int]:
    """Declared infinite-background padding bits at positions -1 and n."""
    p = len(word)
    left = 1 if word[(-1 - s * t - phi) % p] == "1" else 0
    right = 1 if word[(n - s * t - phi) % p] == "1" else 0
    return left, right


# ---------------------------------------------------------------------------
# Cycles and canonical cycle keys
# ---------------------------------------------------------------------------


def cycle_of(step, x0: int, cap: int) -> Tuple[Optional[List[int]], Optional[int], Optional[int]]:
    seen: Dict[int, int] = {}
    rows: List[int] = []
    x = x0
    for _ in range(cap):
        if x in seen:
            start = seen[x]
            return rows[start:], start, len(rows) - start
        seen[x] = len(rows)
        rows.append(x)
        x = step(x)
    return None, None, None


def canonical_class_of_cycle(cycle: Sequence[int], n: int, cache: Optional[Dict[int, int]] = None) -> Tuple[int, ...]:
    keys = []
    for x in cycle:
        if cache is not None and x in cache:
            v = cache[x]
        else:
            v = canonical_rotation_int(x, n)
            if cache is not None:
                cache[x] = v
        keys.append(v)
    return tuple(sorted(set(keys)))


def cycle_key_sha256(key: Sequence[int], n: int) -> str:
    return sha256_text("\n".join(int_to_word(x, n) for x in key))


def rows_sha256(rows: Sequence[int], n: int) -> str:
    return sha256_text("\n".join(int_to_word(x, n) for x in rows))


def orbit_cycle(
    initial_state: int,
    rule: int,
    n: int,
    temporal_period: int = 1,
    cap: int = 200000,
) -> Dict[str, Any]:
    seen: Dict[Tuple[int, int], int] = {}
    seq: List[Tuple[int, int]] = []
    x = initial_state
    ph = 0
    t = 0
    step = make_ring_stepper(rule, n)
    while (x, ph) not in seen and t < cap:
        seen[(x, ph)] = t
        seq.append((x, ph))
        x = step(x)
        ph = (ph + 1) % temporal_period
        t += 1
    closed = (x, ph) in seen
    return {
        "closed": closed,
        "transient": seen[(x, ph)] if closed else None,
        "period": (t - seen[(x, ph)]) if closed else None,
        "orbit_length": len(seq),
        "sequence": seq,
    }


# ---------------------------------------------------------------------------
# Declared sharp interface window detector (Rule-54 organization)
# ---------------------------------------------------------------------------


def phase_patterns(word: str, n: int) -> List[int]:
    p = len(word)
    return [
        sum((1 if word[(i - phi) % p] == "1" else 0) << i for i in range(n))
        for phi in range(p)
    ]


def interface_clusters(
    row: int, word: str, n: int, window: int = 10
) -> List[Dict[str, int]]:
    """Window detector: cut c has unique left phase phi_L and unique right phase
    phi_R != phi_L on [c-window,c) and [c,c+window); adjacent candidates with gap
    <= window and the same phase pair collapse."""
    p = len(word)
    mask = (1 << n) - 1
    pats = phase_patterns(word, n)
    match = [(~(row ^ pat)) & mask for pat in pats]

    def all_left(m: int) -> int:
        out = mask
        for j in range(1, window + 1):
            out &= shift_int(m, j, n)
        return out & mask

    def all_right(m: int) -> int:
        out = mask
        for j in range(0, window):
            out &= shift_int(m, -j, n)
        return out & mask

    left_masks = [all_left(m) for m in match]
    right_masks = [all_right(m) for m in match]
    unique_left = []
    unique_right = []
    for phi in range(p):
        other_l = 0
        other_r = 0
        for psi in range(p):
            if psi != phi:
                other_l |= left_masks[psi]
                other_r |= right_masks[psi]
        unique_left.append(left_masks[phi] & ~other_l & mask)
        unique_right.append(right_masks[phi] & ~other_r & mask)

    candidates: List[Tuple[int, int, int]] = []
    for pl in range(p):
        for pr in range(p):
            if pl == pr:
                continue
            bits = unique_left[pl] & unique_right[pr]
            while bits:
                lsb = bits & -bits
                c = lsb.bit_length() - 1
                candidates.append((c, pl, pr))
                bits ^= lsb
    candidates.sort()
    if not candidates:
        return []
    groups: List[List[Tuple[int, int, int]]] = [[candidates[0]]]
    for cand in candidates[1:]:
        prev = groups[-1][-1]
        if cand[0] - prev[0] <= window and (cand[1], cand[2]) == (prev[1], prev[2]):
            groups[-1].append(cand)
        else:
            groups.append([cand])
    out = []
    for group in groups:
        pl, pr = group[0][1], group[0][2]
        out.append(
            {
                "cut_start": group[0][0],
                "cut_end": group[-1][0],
                "phi_left": pl,
                "phi_right": pr,
                "charge": (pr - pl) % p,
            }
        )
    return out


def interface_inventory(row: int, word: str, n: int, window: int = 10) -> Dict[str, Any]:
    clusters = interface_clusters(row, word, n, window)
    charges = [c["charge"] for c in clusters]
    counts: Dict[int, int] = {}
    for q in charges:
        counts[q] = counts.get(q, 0) + 1
    return {"clusters": clusters, "count": len(clusters), "charges": sorted(charges), "charge_counts": counts}


# ---------------------------------------------------------------------------
# Exact template copy readout for reproduction replication
# ---------------------------------------------------------------------------

TEMPLATE_WORDS: Tuple[str, ...] = ("1", "11", "101", "111", "1001", "1011", "1101", "1111")


def isolated_occurrences_line(row_bits: Sequence[int], template: str) -> List[int]:
    """Positions of isolated occurrences of ``template`` on a zero-padded line."""
    n = len(row_bits)
    length = len(template)
    bits = [int(b) for b in row_bits]
    out = []
    for start in range(0, n - length + 1):
        if any(bits[start + j] != (1 if template[j] == "1" else 0) for j in range(length)):
            continue
        left = bits[start - 1] if start > 0 else 0
        right = bits[start + length] if start + length < n else 0
        if left == 0 and right == 0:
            out.append(start)
    return out


def exact_copy_decomposition_line(
    row_bits: Sequence[int], template: str, gap_min: int = 1
) -> Optional[Dict[str, Any]]:
    """Return exact separated-copy configuration info for ``template`` on line.

    The support (positions with 1) must equal the disjoint union of isolated
    copies of the same template and nothing else; consecutive copy supports are
    separated by at least ``gap_min`` background cells.
    """
    n = len(row_bits)
    length = len(template)
    tbits = [1 if ch == "1" else 0 for ch in template]
    ones = [i for i, b in enumerate(row_bits) if b]
    if not ones:
        return None
    # greedy leftmost scan from the first 1
    pos = 0
    anchors: List[int] = []
    while pos < n:
        if not row_bits[pos]:
            pos += 1
            continue
        # must be start of an isolated copy
        if pos + length > n:
            return None
        if any(row_bits[pos + j] != tbits[j] for j in range(length)):
            return None
        left = row_bits[pos - 1] if pos > 0 else 0
        right = row_bits[pos + length] if pos + length < n else 0
        if left != 0 or right != 0:
            return None
        anchors.append(pos)
        pos += length
        # skip gap background
        gap = 0
        while pos < n and not row_bits[pos]:
            gap += 1
            pos += 1
        if anchors and pos < n and gap < gap_min:
            return None
    # verify coverage
    covered = set()
    for a in anchors:
        for j in range(length):
            if tbits[j]:
                covered.add(a + j)
    if covered != set(ones):
        return None
    return {"template": template, "k": len(anchors), "anchors": anchors}


def trimmed_support_word(row_bits: Sequence[int]) -> str:
    ones = [i for i, b in enumerate(row_bits) if b]
    if not ones:
        return ""
    return "".join("1" if row_bits[i] else "0" for i in range(ones[0], ones[-1] + 1))


def fraction_string(num: int, den: int) -> str:
    if den == 0:
        raise ZeroDivisionError
    f = Fraction(num, den)
    return f"{f.numerator}/{f.denominator}"
