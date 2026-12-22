"""Exact ECA, background, ring/line, cycle and interface primitives.

Canonical conventions (ROUND14_BRIEF.md, context.md):

- ECA rule: ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1``.
- Row representation: cell ``i`` is bit ``i`` of an integer; cell 0 is the
  leftmost character of the corresponding word.
- Ring: neighbours ``(i-1) mod N`` and ``(i+1) mod N``.
- Open line/window: cells ``0..N-1``; outside neighbours are supplied by the
  declared background phase (infinite pure-shift background padding).
- Shift: ``shift_s(w)[i] = w[(i-s) mod p]`` (pattern moves right for ``s>0``).
- Pure-shift background: primitive word ``w`` of minimal spatial period ``p``
  with ``F_R(w) = shift_s(w)``; temporal period ``L = p/gcd(p,s)`` (1 if s=0);
  row at time ``t`` and phase ``phi``: ``B_t[i] = w[(i - s*t - phi) mod p]``.
- Defect set: ``D_t = {i : X_t[i] != B_t[i]}`` relative to the declared
  background phase.

All arithmetic is exact Python integer/Boolean arithmetic.  No floating point,
no RNG, no wall-clock dependence.
"""

from __future__ import annotations

import hashlib
import json
from math import gcd
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

# ---------------------------------------------------------------------------
# Declared panel and hashing helpers
# ---------------------------------------------------------------------------

PANEL: Tuple[int, ...] = (110, 54, 184, 30, 45, 22, 90, 0, 255, 170, 204, 60, 102)
CONSTRUCT_RULES: Tuple[int, ...] = (110, 54, 184)
CONTROL_RULES: Tuple[int, ...] = (0, 255, 30, 45, 22, 90, 170, 204, 60, 102)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def sha256_file(path) -> str:
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def canonical_json(obj) -> str:
    return json.dumps(obj, sort_keys=True, indent=1, ensure_ascii=True) + "\n"


def int_to_word(x: int, n: int) -> str:
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def word_to_int(word: str) -> int:
    x = 0
    for i, ch in enumerate(word):
        if ch == "1":
            x |= 1 << i
        elif ch != "0":
            raise ValueError("word characters must be 0/1")
    return x


def popcount(x: int) -> int:
    return bin(x).count("1")


def min_spatial_period(word: str) -> int:
    p = len(word)
    for d in range(1, p + 1):
        if p % d == 0 and all(word[i] == word[i % d] for i in range(p)):
            return d
    return p


# ---------------------------------------------------------------------------
# Exact ECA primitives
# ---------------------------------------------------------------------------


def rule_bit(rule: int, l: int, c: int, h: int) -> int:
    return (rule >> (4 * int(l) + 2 * int(c) + int(h))) & 1


def _apply_rule_masks(left: int, center: int, right: int, rule: int, mask: int) -> int:
    nl = (~left) & mask
    nc = (~center) & mask
    nr = (~right) & mask
    out = 0
    for triple in range(8):
        if (rule >> triple) & 1:
            lb = (triple >> 2) & 1
            cb = (triple >> 1) & 1
            hb = triple & 1
            out |= (
                (left if lb else nl)
                & (center if cb else nc)
                & (right if hb else nr)
            )
    return out & mask


def ring_step(x: int, rule: int, n: int) -> int:
    """One synchronous radius-one step on an ``n``-cell ring."""
    if x < 0 or x >> n:
        raise ValueError("row bits outside ring")
    mask = (1 << n) - 1
    left = ((x << 1) & mask) | (x >> (n - 1))
    right = (x >> 1) | ((x & 1) << (n - 1))
    return _apply_rule_masks(left, x, right, rule, mask)


def line_step(x: int, rule: int, n: int, left_pad: int = 0, right_pad: int = 0) -> int:
    """One step on cells ``0..n-1`` with declared outside neighbour bits."""
    mask = (1 << n) - 1
    left = ((x << 1) & mask) | (left_pad & 1)
    right = (x >> 1) | ((right_pad & 1) << (n - 1))
    return _apply_rule_masks(left, x, right, rule, mask)


def tuple_ring_step(row: Sequence[int], rule: int) -> List[int]:
    """Independent list-based reference ring step (used only for checks)."""
    n = len(row)
    out = []
    for i in range(n):
        out.append(rule_bit(rule, row[(i - 1) % n], row[i], row[(i + 1) % n]))
    return out


def tuple_line_step(
    row: Sequence[int], rule: int, left_pad: int, right_pad: int
) -> List[int]:
    """Independent list-based reference line step (used only for checks)."""
    n = len(row)
    out = []
    for i in range(n):
        l = row[i - 1] if i > 0 else left_pad
        c = row[i]
        h = row[i + 1] if i + 1 < n else right_pad
        out.append(rule_bit(rule, l, c, h))
    return out


def ring_rows(x: int, rule: int, n: int, horizon: int) -> List[int]:
    rows = [x]
    for _ in range(horizon):
        rows.append(ring_step(rows[-1], rule, n))
    return rows


def shift_int(x: int, s: int, n: int) -> int:
    """``shift_s(w)[i] = w[(i - s) mod n]`` on an ``n``-bit row."""
    s %= n
    if s == 0:
        return x
    mask = (1 << n) - 1
    return ((x << s) | (x >> (n - s))) & mask


def min_rotation(x: int, n: int) -> int:
    """Minimal-integer cyclic rotation of an ``n``-bit row (gauge canonical key)."""
    mask = (1 << n) - 1
    best = x
    cur = x
    for _ in range(n - 1):
        cur = ((cur << 1) & mask) | (cur >> (n - 1))
        if cur < best:
            best = cur
    return best


def canonical_word(word: str) -> str:
    """Lexicographically smallest cyclic rotation of a word string."""
    p = len(word)
    return min(word[i:] + word[:i] for i in range(p))


def rotations(x: int, n: int) -> List[int]:
    mask = (1 << n) - 1
    out = [x]
    cur = x
    for _ in range(n - 1):
        cur = ((cur << 1) & mask) | (cur >> (n - 1))
        out.append(cur)
    return out


# ---------------------------------------------------------------------------
# Pure-shift backgrounds and phase formula
# ---------------------------------------------------------------------------


def periodic_bit(word: str, i: int) -> int:
    return 1 if word[i % len(word)] == "1" else 0


def pure_shift_certificate(rule: int, word: str) -> Dict[str, object]:
    """Exact check of ``F_rule(word) = shift_s(word)`` on the period ``p`` ring."""
    p = len(word)
    x = word_to_int(word)
    step = ring_step(x, rule, p)
    matches = [s for s in range(p) if shift_int(x, s, p) == step]
    if not matches:
        return {
            "pure_shift": False,
            "rule": rule,
            "word": word,
            "p": p,
            "s": None,
            "signed_s": None,
            "L": None,
            "matches": [],
            "minimal_period": min_spatial_period(word),
        }
    s = matches[0]
    signed = s if s <= p // 2 else s - p
    L = 1 if s == 0 else p // gcd(p, s)
    return {
        "pure_shift": True,
        "rule": rule,
        "word": word,
        "p": p,
        "s": s,
        "signed_s": signed,
        "L": L,
        "matches": matches,
        "minimal_period": min_spatial_period(word),
    }


def enumerate_pure_shift_backgrounds(rule: int, p_max: int = 8) -> Dict[str, object]:
    """Exact census of canonical pure-shift background orbits for ``p <= p_max``.

    Every word ``x`` with ``1 <= len(word) <= p_max`` and minimal period ``p``
    is tested; canonical representative is the minimal cyclic rotation word.
    """
    found: Dict[str, Dict[str, object]] = {}
    tested = 0
    for p in range(1, p_max + 1):
        for x in range(1 << p):
            word = int_to_word(x, p)
            if min_spatial_period(word) != p:
                continue
            tested += 1
            cert = pure_shift_certificate(rule, word)
            if not cert["pure_shift"]:
                continue
            canon = canonical_word(word)
            if canon not in found:
                found[canon] = pure_shift_certificate(rule, canon)
    orbits = sorted(found.values(), key=lambda c: (c["p"], c["word"]))
    return {
        "rule": rule,
        "p_max": p_max,
        "words_tested": tested,
        "canonical_orbits_total": len(orbits),
        "orbits": orbits,
    }


def select_background(rule: int, p_max: int = 8) -> Dict[str, object]:
    """Declared deterministic selection: max p, then max L, then min word."""
    census = enumerate_pure_shift_backgrounds(rule, p_max)
    orbits = census["orbits"]
    best = sorted(
        orbits,
        key=lambda c: (-int(c["p"]), -int(c["L"]), str(c["word"])),
    )[0]
    return {
        "selection_policy": "maximize (p, L), then lexicographically smallest canonical word",
        "p_max": p_max,
        "selected": best,
        "census_orbits_total": census["canonical_orbits_total"],
    }


_BACKGROUND_ROW_CACHE: Dict[Tuple[str, int, int, int, int], int] = {}


def background_row(
    word: str, s: int, t: int, n: int, phi: int = 0
) -> int:
    """Row ``B_t[i] = word[(i - s*t - phi) mod p]`` on cells ``0..n-1``."""
    key = (word, s, t, n, phi)
    cached = _BACKGROUND_ROW_CACHE.get(key)
    if cached is not None:
        return cached
    p = len(word)
    out = 0
    for i in range(n):
        if word[(i - s * t - phi) % p] == "1":
            out |= 1 << i
    _BACKGROUND_ROW_CACHE[key] = out
    return out


def background_padding(
    word: str, s: int, t: int, n: int, phi: int = 0
) -> Tuple[int, int]:
    """Infinite-background outside neighbours for cells ``0..n-1`` at time t."""
    p = len(word)
    left = 1 if word[(-1 - s * t - phi) % p] == "1" else 0
    right = 1 if word[(n - s * t - phi) % p] == "1" else 0
    return left, right


def line_rows_with_background(
    x: int,
    rule: int,
    word: str,
    s: int,
    n: int,
    horizon: int,
    phi: int = 0,
    t0: int = 0,
) -> List[int]:
    """Direct exact evolution on ``0..n-1`` with infinite-background padding."""
    rows = [x]
    for t in range(horizon):
        left, right = background_padding(word, s, t0 + t, n, phi)
        rows.append(line_step(rows[-1], rule, n, left, right))
    return rows


def defect_mask(row: int, background: int) -> int:
    return row ^ background


def support_summary(x: int, n: int) -> Dict[str, object]:
    pos: List[int] = []
    y = x
    while y:
        lsb = y & -y
        pos.append(lsb.bit_length() - 1)
        y ^= lsb
    if not pos:
        return {"count": 0, "span": 0, "min": None, "max": None, "positions": []}
    return {
        "count": len(pos),
        "span": pos[-1] - pos[0] + 1,
        "min": pos[0],
        "max": pos[-1],
        "positions": pos,
    }


# ---------------------------------------------------------------------------
# Exact finite-ring cycle utilities
# ---------------------------------------------------------------------------


def find_exact_cycle(
    x: int, rule: int, n: int, horizon: int
) -> Dict[str, object]:
    """Iterate the ring map up to ``horizon`` steps; exact row repeat detection."""
    rows = [x]
    seen: Dict[int, int] = {x: 0}
    for t in range(1, horizon + 1):
        y = ring_step(rows[-1], rule, n)
        rows.append(y)
        if y in seen:
            tau = seen[y]
            period = t - tau
            cyc = rows[tau:t]
            return _cycle_record(cyc, tau, period, x, n, horizon)
        seen[y] = t
    return {
        "kind": "cap_no_cycle",
        "horizon": horizon,
        "rows_generated": horizon,
        "seed_row_sha256": sha256_text(int_to_word(x, n)),
        "final_row_sha256": sha256_text(int_to_word(rows[-1], n)),
        "final_popcount": popcount(rows[-1]),
        "rows": rows,
    }


def find_canonical_cycle(
    x: int, rule: int, n: int, horizon: int
) -> Dict[str, object]:
    """Bounded cycle detection modulo spatial translation (canonical class)."""
    rows = [x]
    seen: Dict[int, int] = {min_rotation(x, n): 0}
    for t in range(1, horizon + 1):
        y = ring_step(rows[-1], rule, n)
        rows.append(y)
        canon = min_rotation(y, n)
        if canon in seen:
            tau = seen[canon]
            period = t - tau
            cyc = rows[tau:t]
            # find translation shift taking cycle row to the repeated row
            shift = None
            for s in range(n):
                if shift_int(rows[tau], s, n) == y:
                    shift = s
                    break
            rec = _cycle_record(cyc, tau, period, x, n, horizon)
            rec["canonical_shift"] = shift
            rec["rows"] = rows
            return rec
        seen[canon] = t
    return {
        "kind": "cap_no_cycle",
        "horizon": horizon,
        "rows_generated": horizon,
        "seed_row_sha256": sha256_text(int_to_word(x, n)),
        "final_row_sha256": sha256_text(int_to_word(rows[-1], n)),
        "final_popcount": popcount(rows[-1]),
        "rows": rows,
    }


def _cycle_record(
    cyc: Sequence[int], tau: int, period: int, seed: int, n: int, horizon: int
) -> Dict[str, object]:
    canon_classes = sorted({min_rotation(r, n) for r in cyc})
    return {
        "kind": "cycle",
        "transient": tau,
        "period": period,
        "canonical_classes_in_cycle": len(canon_classes),
        "rows_generated": tau + period,
        "seed_row_sha256": sha256_text(int_to_word(seed, n)),
        "cycle_row_sha256": [sha256_text(int_to_word(r, n)) for r in cyc[:4]],
        "cycle_popcounts_unique": sorted({popcount(r) for r in cyc}),
        "horizon": horizon,
    }


# ---------------------------------------------------------------------------
# Exact sharp-interface detector for piecewise pure-shift phase rows
# ---------------------------------------------------------------------------

_PHASE_PATTERN_CACHE: Dict[Tuple[str, int], Tuple[List[int], int, int]] = {}


def phase_patterns(word: str, n: int) -> Tuple[List[int], int, int]:
    """Bit patterns for phases ``phi = 0..p-1`` repeated over ``n`` cells.

    ``pattern_phi[i] = word[(i - phi) mod p]``.  Returns (full patterns, p,
    n-bit mask).  This is the ``t=0`` phase convention of the background
    formula ``B_t[i] = w[(i - s*t - phi) mod p]``.
    """
    key = (word, n)
    cached = _PHASE_PATTERN_CACHE.get(key)
    if cached is not None:
        return cached
    p = len(word)
    mask = (1 << n) - 1
    full: List[int] = []
    for phi in range(p):
        pat = 0
        for i in range(p):
            if word[(i - phi) % p] == "1":
                pat |= 1 << i
        full_pat = 0
        for i in range(n):
            if (pat >> (i % p)) & 1:
                full_pat |= 1 << i
        full.append(full_pat)
    out = (full, p, mask)
    _PHASE_PATTERN_CACHE[key] = out
    return out


def phase_row(word: str, phi: int, n: int) -> int:
    """``B_0[i] = word[(i - phi) mod p]`` on cells ``0..n-1``."""
    return phase_patterns(word, n)[0][phi % len(word)]


def build_from_walls(
    walls: Sequence[Tuple[int, int]],
    anchor_phase: int,
    word: str,
    n: int,
) -> int:
    """Build a cyclic piecewise-phase row from ``(cut, charge)`` walls.

    The domain ending at the first wall has ``anchor_phase``; walking walls in
    increasing cut order, the domain starting at wall ``j`` has phase
    ``anchor_phase + sum_{i<=j} charge_i mod p``.  Charges must sum to 0 mod p.
    """
    p = len(word)
    ws = sorted(walls)
    k = len(ws)
    if k == 0:
        return phase_row(word, anchor_phase, n)
    phases: Dict[int, int] = {k - 1: anchor_phase % p}
    cur = anchor_phase % p
    for j in range(0, k - 1):
        cur = (cur + ws[j][1]) % p
        phases[j] = cur
    if sum(q for _, q in ws) % p != 0:
        raise ValueError("wall charges do not sum to 0 mod p")
    pats = phase_patterns(word, n)[0]
    x = 0
    for j in range(k):
        a = ws[j][0]
        b = ws[(j + 1) % k][0]
        if b <= a:
            b += n
        pat = pats[phases[j]]
        for idx in range(a, b):
            i = idx % n
            if (pat >> i) & 1:
                x |= 1 << i
    return x


def interface_clusters(
    row: int, word: str, n: int, window: int = 8
) -> List[Dict[str, int]]:
    """Exact declared sharp-domain-wall clusters.

    A cut ``c`` is a candidate interface iff the cyclic left window
    ``[c-window, c)`` matches a unique phase ``phi_L`` and the right window
    ``[c, c+window)`` matches a unique phase ``phi_R != phi_L``.  Consecutive
    candidates with gap ``<= window`` and the same phase pair are collapsed
    into one cluster.  The detector is exact for the declared window; rows that
    are not piecewise-phase on that scale yield fewer or different clusters.
    """
    full, p, mask = phase_patterns(word, n)
    match = [~(row ^ pat) & mask for pat in full]
    left_masks = []
    right_masks = []
    for m in match:
        lm = mask
        for j in range(1, window + 1):
            lm &= shift_int(m, j, n)
        left_masks.append(lm)
        rm = mask
        for k in range(window):
            rm &= shift_int(m, -k, n)
        right_masks.append(rm)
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
        pl = group[0][1]
        pr = group[0][2]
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


def interface_inventory(
    row: int, word: str, n: int, window: int = 8
) -> Dict[str, object]:
    clusters = interface_clusters(row, word, n, window)
    charges = [c["charge"] for c in clusters]
    counts: Dict[str, int] = {}
    for q in charges:
        key = f"Q{q}"
        counts[key] = counts.get(key, 0) + 1
    return {
        "cluster_count": len(clusters),
        "charges_cyclic": charges,
        "charge_multiset": counts,
        "clusters": clusters,
    }


def cyclic_sequence_canon(seq: Iterable[int]) -> Tuple[int, ...]:
    values = list(seq)
    if not values:
        return tuple()
    k = len(values)
    return min(tuple(values[i:] + values[:i]) for i in range(k))
