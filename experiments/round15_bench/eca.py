"""Exact ECA, pure-shift background, and Rule-54 general-cycle primitives.

Fresh stdlib-only implementation for Round-15 lane ``round15_bench``.  All
arithmetic is exact integer/Boolean; row hashes are SHA-256 over canonical
ASCII rows with cell ``i`` as bit ``i`` and cell ``0`` leftmost.
"""

from __future__ import annotations

import hashlib
import math
from typing import Dict, List, Optional, Sequence, Tuple

PANEL_RULES: Tuple[int, ...] = (110, 54, 184, 30, 45, 22, 90, 0, 255)
CONTROL_RULES: Tuple[int, ...] = (8, 170, 204)
ALL_RULES: Tuple[int, ...] = PANEL_RULES + CONTROL_RULES

R54_RULE = 54
R54_BACKGROUND_WORDS: Tuple[str, ...] = ("1000", "1101", "0010", "0111")
R54_BACKGROUND_P = 4
R54_BACKGROUND_L = 4
SAFE_MARGIN_DEFAULT = 8
CYCLE_CAP_DEFAULT = 6000


# ---------------------------------------------------------------------------
# ECA rule and ring steppers
# ---------------------------------------------------------------------------


def rule_output(rule: int, l: int, c: int, h: int) -> int:
    """Canonical ECA rule convention f_R(l,c,h) = (R >> (4*l+2*c+h)) & 1."""
    return (rule >> (4 * l + 2 * c + h)) & 1


def anf_coefficients(rule: int) -> List[int]:
    """Algebraic normal form coefficients in lexical monomial order."""
    values = [
        rule_output(rule, (k >> 2) & 1, (k >> 1) & 1, k & 1) for k in range(8)
    ]
    coeff = [0] * 8
    for m in range(8):
        v = 0
        for k in range(8):
            if (k & m) == k:
                v ^= values[k]
        coeff[m] = v
    return coeff


def make_stepper(rule: int, n: int):
    """Bitwise exact ring stepper on width ``n``; cell i is bit i."""
    mask = (1 << n) - 1
    coeff = anf_coefficients(rule)

    def step(x: int) -> int:
        left = ((x << 1) & mask) | (x >> (n - 1))
        centre = x & mask
        right = (x >> 1) | ((x & 1) << (n - 1))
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

    return step


def tuple_ring_step(row: Sequence[int], rule: int) -> List[int]:
    """Independent tuple implementation used by held-out primitive checks."""
    n = len(row)
    out = []
    for i in range(n):
        l = row[(i - 1) % n]
        c = row[i]
        h = row[(i + 1) % n]
        out.append(rule_output(rule, l, c, h))
    return out


# ---------------------------------------------------------------------------
# Word / shift / canonical utilities
# ---------------------------------------------------------------------------


def word_to_int(word: str) -> int:
    x = 0
    for i, ch in enumerate(word):
        if ch == "1":
            x |= 1 << i
    return x


def int_to_word(x: int, n: int) -> str:
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def popcount(x: int) -> int:
    return bin(x).count("1")


def shift_k_int(x: int, k: int, n: int) -> int:
    """shift_k(x)[i] = x[(i-k) mod n] (pattern moves right for k>0)."""
    y = 0
    for i in range(n):
        if (x >> ((i - k) % n)) & 1:
            y |= 1 << i
    return y


def canon_rotation(x: int, n: int) -> int:
    """Lexicographically smallest cyclic rotation of a width-n bit row."""
    mask = (1 << n) - 1
    best = x
    y = x
    for _ in range(n):
        if y < best:
            best = y
        y = ((y << 1) & mask) | (y >> (n - 1))
    return best


def cycle_key(cycle: Sequence[int], n: int) -> Tuple[int, ...]:
    """Translation-gauge canonical key of a cycle (sorted row canons)."""
    return tuple(sorted({canon_rotation(x, n) for x in cycle}))


def row_sha256(x: int, n: int) -> str:
    return hashlib.sha256(int_to_word(x, n).encode("ascii")).hexdigest()


def rows_sha256(rows: Sequence[int], n: int) -> str:
    text = "\n".join(int_to_word(x, n) for x in rows)
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def cycle_key_sha256(key: Sequence[int], n: int) -> str:
    text = "\n".join(int_to_word(x, n) for x in key)
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def cycle_of(step, x0: int, cap: int):
    """Return (cycle_rows, start_index, period) or (None, None, None) at cap."""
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


# ---------------------------------------------------------------------------
# Pure-shift background selection
# ---------------------------------------------------------------------------


def minimal_period_int(x: int, p: int) -> int:
    for d in range(1, p + 1):
        if p % d != 0:
            continue
        ok = True
        for i in range(p):
            if ((x >> i) & 1) != ((x >> ((i + d) % p)) & 1):
                ok = False
                break
        if ok:
            return d
    return p


def pure_shift_candidates(rule: int, pmax: int) -> List[Dict[str, object]]:
    """All primitive pure-shift background words with minimal period <= pmax."""
    out: List[Dict[str, object]] = []
    for p in range(1, pmax + 1):
        step = make_stepper(rule, p)
        for x in range(1 << p):
            if minimal_period_int(x, p) != p:
                continue
            fx = step(x)
            s = None
            for cand in range(p):
                if fx == shift_k_int(x, cand, p):
                    s = cand
                    break
            if s is None:
                continue
            canon_word = min(
                int_to_word(shift_k_int(x, k, p), p) for k in range(p)
            )
            L = p // math.gcd(p, s) if p else 1
            out.append(
                {
                    "p": p,
                    "s": s,
                    "signed_s": s if s <= p // 2 else s - p,
                    "L": L,
                    "word": canon_word,
                }
            )
    return out


def select_pure_shift_background(rule: int, pmax: int) -> Dict[str, object]:
    """Declared deterministic selection: max p, max L, smallest word.

    Bounded finite policy over pure-shift backgrounds with minimal period
    ``p <= pmax``.  It is a benchmark selection convention, not an intrinsic
    canonical background.
    """
    cands = pure_shift_candidates(rule, pmax)
    if not cands:
        raise RuntimeError("no pure-shift background for rule %d p<=%d" % (rule, pmax))
    cands.sort(key=lambda r: (-int(r["p"]), -int(r["L"]), str(r["word"])))
    best = cands[0]
    p = int(best["p"])
    s = int(best["s"])
    L = int(best["L"])
    word = str(best["word"])
    return {
        "rule": rule,
        "p": p,
        "word": word,
        "s": s,
        "signed_s": best["signed_s"],
        "temporal_period": L,
        "minimal_period": minimal_period_int(word_to_int(word), p),
        "background_id": "r%d_p%d_%s_s%d" % (rule, p, word, s),
        "candidate_count": len(cands),
    }


def periodic_row(
    sel: Dict[str, object], n: int, t: int, phi: int = 0
) -> int:
    """Phase row w[(i - s*t - phi) mod p] of a pure-shift background."""
    p = int(sel["p"])
    s = int(sel["s"])
    word = str(sel["word"])
    x = 0
    for i in range(n):
        if word[(i - s * t - phi) % p] == "1":
            x |= 1 << i
    return x


def panel_ring_width(p: int, target: int = 48) -> int:
    """Declared ring rule for the panel: N = p * max(1, target // p)."""
    return p * max(1, target // p)


# ---------------------------------------------------------------------------
# Rule-54 general temporal-cycle background
# ---------------------------------------------------------------------------


def r54_bg_row(n: int, t: int) -> int:
    """Declared background B_t with B_0..B_3 repeated on a ring of width n."""
    word = R54_BACKGROUND_WORDS[t % R54_BACKGROUND_L]
    x = 0
    for i in range(n):
        if word[i % R54_BACKGROUND_P] == "1":
            x |= 1 << i
    return x


def r54_background_verification(n: int = 80) -> Dict[str, object]:
    step = make_stepper(R54_RULE, n)
    checks = 0
    failures: List[object] = []
    for t in range(R54_BACKGROUND_L):
        checks += 1
        if step(r54_bg_row(n, t)) != r54_bg_row(n, t + 1):
            failures.append(["F(B_t)=B_{t+1}", t])
    for t in range(R54_BACKGROUND_L):
        checks += 1
        if r54_bg_row(n, t) != r54_bg_row(n, t + R54_BACKGROUND_L):
            failures.append(["B_{t+4}=B_t", t])
    b0 = word_to_int(R54_BACKGROUND_WORDS[0])
    f_b0 = make_stepper(R54_RULE, 4)(b0)
    rotations = {shift_k_int(b0, k, 4) for k in range(4)}
    return {
        "rule": R54_RULE,
        "background_words": list(R54_BACKGROUND_WORDS),
        "spatial_period_p": R54_BACKGROUND_P,
        "temporal_period_L": R54_BACKGROUND_L,
        "F_of_1000": int_to_word(f_b0, 4),
        "pure_shift_applicable": bool(f_b0 in rotations),
        "pure_shift_s": None,
        "signed_s": None,
        "checks": checks,
        "failures": failures,
    }


def defect_cells_against(x: int, n: int, bg: int) -> List[int]:
    d = x ^ bg
    return [i for i in range(n) if (d >> i) & 1]


def defect_components_from_cells(cells: Sequence[int], n: int) -> List[List[int]]:
    if not cells:
        return []
    clusters: List[List[int]] = []
    cur = [cells[0]]
    for i in cells[1:]:
        if i == cur[-1] + 1:
            cur.append(i)
        else:
            clusters.append(cur)
            cur = [i]
    clusters.append(cur)
    if len(clusters) > 1 and clusters[0][0] == 0 and clusters[-1][-1] == n - 1:
        clusters[0] = clusters[-1] + clusters[0]
        clusters.pop()
    return clusters


def defect_stats_against(x: int, n: int, bg: int) -> Dict[str, object]:
    cells = defect_cells_against(x, n, bg)
    comps = defect_components_from_cells(cells, n)
    if not cells:
        return {
            "defect_count": 0,
            "component_count": 0,
            "max_gap": n,
            "components": [],
            "defect_cells": [],
        }
    gaps = [b - a - 1 for a, b in zip(cells, cells[1:] + [cells[0] + n])]
    return {
        "defect_count": len(cells),
        "component_count": len(comps),
        "max_gap": max(gaps),
        "components": comps,
        "defect_cells": cells,
    }


def r54_defect_stats(x: int, n: int, t: int) -> Dict[str, object]:
    return defect_stats_against(x, n, r54_bg_row(n, t))


def r54_defect_cells(x: int, n: int, t: int) -> List[int]:
    return defect_cells_against(x, n, r54_bg_row(n, t))


# ---------------------------------------------------------------------------
# Rule-54 general-cycle A_n / M / P family
# ---------------------------------------------------------------------------


def r54_domain_row(
    n: int,
    label: Tuple[int, int],
    start: int,
    length: int,
    background: Tuple[int, int] = (0, 0),
) -> int:
    """Contiguous phase domain of ``label=(b,k)`` length ``length`` at start."""
    x = 0
    for i in range(n):
        lab = label if ((i - start) % n) < length else background
        b, k = lab
        wd = R54_BACKGROUND_WORDS[b]
        if int(wd[(i - k) % R54_BACKGROUND_P]):
            x |= 1 << i
    return x


def r54_inject_cells(n: int, t: int, species: str, anchor: int) -> Tuple[int, int]:
    if species == "M":
        c = (1 - t + 4 * anchor) % n
    elif species == "P":
        c = (2 + t + 4 * anchor) % n
    else:
        raise ValueError("resource species must be 'M' or 'P'")
    return c, (c + 1) % n


def r54_inject(x: int, n: int, t: int, species: str, anchor: int) -> int:
    a, b = r54_inject_cells(n, t, species, anchor)
    return x ^ (1 << a) ^ (1 << b)


def r54_safe_anchors(
    x: int, n: int, t: int, species: str, margin: int = SAFE_MARGIN_DEFAULT
) -> List[int]:
    cells = r54_defect_cells(x, n, t)
    out: List[int] = []
    for m in range(n // 4):
        a, b = r54_inject_cells(n, t, species, m)
        ok = True
        for cc in (a, b):
            for dc in cells:
                if min((cc - dc) % n, (dc - cc) % n) < margin:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            out.append(m)
    return out


def r54_build_An(n: int, order: int, cap: int = CYCLE_CAP_DEFAULT):
    step = make_stepper(R54_RULE, n)
    if order % 2 == 0:
        x0 = r54_domain_row(n, (0, 2), 0, 2 * order)
        cycle, start, _ = cycle_of(step, x0, cap)
        if cycle is None:
            raise RuntimeError("A_%d even seed exceeded cycle cap" % order)
        return cycle, start
    prev_cycle, prev_start = r54_build_An(n, order - 1, cap)
    x = prev_cycle[0]
    t = prev_start
    anchors = r54_safe_anchors(x, n, t, "M", SAFE_MARGIN_DEFAULT)
    if not anchors:
        raise RuntimeError("no safe anchor for A_%d construction" % order)
    y = r54_inject(x, n, t, "M", anchors[0])
    cycle, start, _ = cycle_of(step, y, cap)
    if cycle is None:
        raise RuntimeError("A_%d odd construction exceeded cycle cap" % order)
    return cycle, start


def r54_cycle_signature(cycle: Sequence[int], start: int, n: int) -> Dict[str, object]:
    comp_counts = []
    defect_counts = []
    for idx, x in enumerate(cycle):
        st = r54_defect_stats(x, n, start + idx)
        comp_counts.append(st["component_count"])
        defect_counts.append(st["defect_count"])
    key = cycle_key(cycle, n)
    return {
        "period": len(cycle),
        "nclasses": len(key),
        "component_counts": comp_counts,
        "defect_counts": defect_counts,
        "min_components": min(comp_counts),
        "max_components": max(comp_counts),
        "min_defects": min(defect_counts),
        "max_defects": max(defect_counts),
        "cycle_key_sha256": cycle_key_sha256(key, n),
        "cycle_rows_sha256": rows_sha256(cycle, n),
    }


def r54_build_catalog(
    n: int = 80, nmax: int = 12, cap: int = CYCLE_CAP_DEFAULT
) -> Dict[str, object]:
    """Build A_2..A_nmax, M, P, BG with exact hashes and signatures."""
    key_to_label: Dict[Tuple[int, ...], str] = {}
    name_to_key: Dict[str, Tuple[int, ...]] = {}
    cycles: Dict[str, Tuple[List[int], int]] = {}
    orders: List[Dict[str, object]] = []
    for order in range(2, nmax + 1):
        cyc, start = r54_build_An(n, order, cap)
        key = cycle_key(cyc, n)
        label = "A%d" % order
        key_to_label[key] = label
        name_to_key[label] = key
        cycles[label] = (cyc, start)
        sig = r54_cycle_signature(cyc, start, n)
        orders.append({"label": label, "order": order, **sig})
    step = make_stepper(R54_RULE, n)
    for name, x0 in (
        ("M", r54_domain_row(n, (1, 1), 0, 4)),
        ("P", r54_domain_row(n, (1, 3), 0, 4)),
        ("BG", r54_domain_row(n, (0, 0), 0, n)),
    ):
        cyc, start, _ = cycle_of(step, x0, cap)
        if cyc is None:
            raise RuntimeError("reference cycle %s exceeded cap" % name)
        key = cycle_key(cyc, n)
        key_to_label[key] = name
        name_to_key[name] = key
        cycles[name] = (cyc, start)
        sig = r54_cycle_signature(cyc, start, n)
        orders.append({"label": name, "order": None, **sig})
    return {
        "ring_n": n,
        "nmax": nmax,
        "cycle_cap": cap,
        "key_to_label": key_to_label,
        "name_to_key": name_to_key,
        "cycles": cycles,
        "records": orders,
        "named_class_count": len(cycles),
    }


def r54_classify_cycle(
    cycle: Sequence[int],
    n: int,
    key_to_label: Dict[Tuple[int, ...], str],
) -> str:
    return key_to_label.get(cycle_key(cycle, n), "OTHER")


def r54_classify_state(
    step,
    x0: int,
    n: int,
    key_to_label: Dict[Tuple[int, ...], str],
    cap: int = CYCLE_CAP_DEFAULT,
):
    cycle, start, _ = cycle_of(step, x0, cap)
    if cycle is None:
        return "CAP", None, None
    label = r54_classify_cycle(cycle, n, key_to_label)
    return label, cycle, start
