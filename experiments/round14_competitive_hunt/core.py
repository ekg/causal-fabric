"""Exact core for Round-14 lane ``competitive-hunt``.

Rule-54 general temporal-cycle background (declared extension to the pure-shift
convention): ``B_0=1000, B_1=1101, B_2=0010, B_3=0111`` with spatial period 4
and temporal period 4.  The background supports a family ``A_n`` (n >= 2) of
localized stationary period-4 oscillators with n defect components; free moving
defects M/P are one-component resources.

All arithmetic is exact integer/Boolean plus SHA-256 over canonical ASCII.
Every finite scan is bounded by declared caps in ``run_all.CAPS``.
"""

from __future__ import annotations

import hashlib
from typing import Dict, List, Optional, Sequence, Tuple

RULE = 54
BACKGROUND_WORDS = ("1000", "1101", "0010", "0111")
BACKGROUND_P = 4
BACKGROUND_L = 4
PRIMARY_N = 80
SAFE_MARGIN = 8
DEFAULT_CYCLE_CAP = 6000
SPLIT_GAP = 8


def rule_bit(rule: int, l: int, c: int, h: int) -> int:
    return (rule >> (4 * l + 2 * c + h)) & 1


def step_naive(rule: int, x: int, n: int) -> int:
    y = 0
    for i in range(n):
        l = (x >> ((i - 1) % n)) & 1
        c = (x >> i) & 1
        h = (x >> ((i + 1) % n)) & 1
        if rule_bit(rule, l, c, h):
            y |= 1 << i
    return y


def anf_coefficients(rule: int) -> List[int]:
    a = [rule_bit(rule, (k >> 2) & 1, (k >> 1) & 1, k & 1) for k in range(8)]
    coeff = [0] * 8
    for m in range(8):
        v = 0
        for k in range(8):
            if (k & m) == k:
                v ^= a[k]
        coeff[m] = v
    return coeff


def make_stepper(rule: int, n: int):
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


def word_to_int(word: str) -> int:
    x = 0
    for i, ch in enumerate(word):
        if ch == "1":
            x |= 1 << i
    return x


def int_to_word(x: int, n: int) -> str:
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def row_sha256(x: int, n: int) -> str:
    return hashlib.sha256(int_to_word(x, n).encode("ascii")).hexdigest()


def rows_sha256(rows: Sequence[int], n: int) -> str:
    text = "\n".join(int_to_word(x, n) for x in rows)
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def shift_k_int(x: int, k: int, n: int) -> int:
    """Return shift_k(x)[i] = x[(i-k) mod n] (pattern moves right for k>0)."""
    y = 0
    for i in range(n):
        if (x >> ((i - k) % n)) & 1:
            y |= 1 << i
    return y


def bg_row(n: int, t: int) -> int:
    """Declared background row B_t on a ring of width n (n multiple of 4)."""
    word = BACKGROUND_WORDS[t % BACKGROUND_L]
    x = 0
    for i in range(n):
        if word[i % BACKGROUND_P] == "1":
            x |= 1 << i
    return x


def background_verification(n: int) -> Dict[str, object]:
    step = make_stepper(RULE, n)
    checks = 0
    failures = []
    for t in range(BACKGROUND_L):
        checks += 1
        if step(bg_row(n, t)) != bg_row(n, t + 1):
            failures.append(["F(B_t)=B_{t+1}", t])
    # spatial period minimal 4? and temporal period minimal 4?
    period4_checks = 0
    for t in range(BACKGROUND_L):
        period4_checks += 1
        if bg_row(n, t) != bg_row(n, t + BACKGROUND_L):
            failures.append(["B_{t+4}=B_t", t])
    minimal_spatial = all(bg_row(n, 0) != shift_k_int(bg_row(n, 0), k, n) for k in (1, 2, 3))
    # F(1000) is not a spatial rotation of 1000 -> not a pure-shift background
    b0 = word_to_int("1000")
    f_b0 = make_stepper(RULE, 4)(b0)
    rotations_b0 = {shift_k_int(b0, k, 4) for k in range(4)}
    pure_shift_applicable = f_b0 in rotations_b0
    return {
        "background_words": list(BACKGROUND_WORDS),
        "spatial_period_p": BACKGROUND_P,
        "temporal_period_L": BACKGROUND_L,
        "instances": [[t, int_to_word(bg_row(n, t), min(n, 16))] for t in range(BACKGROUND_L)],
        "background_checks": checks,
        "background_failures": failures,
        "period_checks": period4_checks,
        "minimal_spatial_period_4": bool(minimal_spatial),
        "F_of_1000": int_to_word(f_b0, 4),
        "pure_shift_s": None,
        "pure_shift_applicable": bool(pure_shift_applicable),
        "signed_s": None,
        "note": (
            "general temporal 4-cycle, not representable as F(w)=shift_s(w); "
            "raw s and signed representative are not applicable"
        ),
    }


def build_domain_row(
    n: int,
    label: Tuple[int, int],
    start: int,
    length: int,
    background: Tuple[int, int] = (0, 0),
) -> int:
    """Row with a contiguous domain of ``label`` in ``background`` at t=0.

    ``label=(b,k)`` means pattern shift_k(B_b) repeated by absolute cell index,
    where B_b is the time-0 row of the declared general background cycle.
    """
    x = 0
    for i in range(n):
        lab = label if ((i - start) % n) < length else background
        b, k = lab
        wd = BACKGROUND_WORDS[b]
        if int(wd[(i - k) % BACKGROUND_P]):
            x |= 1 << i
    return x


def defect_cells(x: int, n: int, t: int) -> List[int]:
    d = x ^ bg_row(n, t)
    return [i for i in range(n) if (d >> i) & 1]


def defect_components(x: int, n: int, t: int) -> List[List[int]]:
    cells = defect_cells(x, n, t)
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


def defect_gaps(x: int, n: int, t: int) -> List[int]:
    cells = defect_cells(x, n, t)
    if not cells:
        return [n]
    return [b - a - 1 for a, b in zip(cells, cells[1:] + [cells[0] + n])]


def cycle_of(step, x0: int, cap: int = DEFAULT_CYCLE_CAP):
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


def canon_rotation(x: int, n: int, cache: Optional[Dict[int, int]] = None) -> int:
    if cache is not None and x in cache:
        return cache[x]
    mask = (1 << n) - 1
    best = x
    y = x
    for _ in range(n):
        if y < best:
            best = y
        y = ((y << 1) & mask) | (y >> (n - 1))
    if cache is not None:
        cache[x] = best
    return best


def cycle_key(
    cycle: Sequence[int], n: int, cache: Optional[Dict[int, int]] = None
) -> Tuple[int, ...]:
    return tuple(sorted({canon_rotation(x, n, cache) for x in cycle}))


def cycle_key_sha256(key: Sequence[int], n: int) -> str:
    text = "\n".join(int_to_word(x, n) for x in key)
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def cycle_signature(cycle: Sequence[int], start: int, n: int) -> Dict[str, object]:
    defect_counts = []
    component_counts = []
    for idx, x in enumerate(cycle):
        cl = defect_components(x, n, start + idx)
        component_counts.append(len(cl))
        defect_counts.append(sum(len(c) for c in cl))
    return {
        "period": len(cycle),
        "nclasses": len(cycle_key(cycle, n)),
        "defect_counts": defect_counts,
        "component_counts": component_counts,
        "min_components": min(component_counts),
        "max_components": max(component_counts),
        "min_defects": min(defect_counts),
        "max_defects": max(defect_counts),
    }


def inject_cells(n: int, t: int, species: str, anchor: int) -> Tuple[int, int]:
    """Cells of a free M/P resource at absolute time t and anchor m in Z_{n/4}."""
    if species == "M":
        c = (1 - t + 4 * anchor) % n
    elif species == "P":
        c = (2 + t + 4 * anchor) % n
    else:
        raise ValueError("resource species must be 'M' or 'P'")
    return c, (c + 1) % n


def inject(x: int, n: int, t: int, species: str, anchor: int) -> int:
    a, b = inject_cells(n, t, species, anchor)
    return x ^ (1 << a) ^ (1 << b)


def safe_anchors(x: int, n: int, t: int, species: str, margin: int = SAFE_MARGIN) -> List[int]:
    cells = defect_cells(x, n, t)
    out = []
    for m in range(n // 4):
        a, b = inject_cells(n, t, species, m)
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


def build_An(n: int, order: int, cap: int = DEFAULT_CYCLE_CAP):
    """Deterministic construction of a representative of class A_order."""
    step = make_stepper(RULE, n)
    if order % 2 == 0:
        x0 = build_domain_row(n, (0, 2), 0, 2 * order)
        cycle, start, period = cycle_of(step, x0, cap)
        if cycle is None:
            raise RuntimeError("A_n even seed exceeded cap")
        return cycle, start
    prev_cycle, prev_start = build_An(n, order - 1, cap)
    x = prev_cycle[0]
    t = prev_start
    anchors = safe_anchors(x, n, t, "M", SAFE_MARGIN)
    if not anchors:
        raise RuntimeError("no safe anchor for A_n construction")
    y = inject(x, n, t, "M", anchors[0])
    cycle, start, period = cycle_of(step, y, cap)
    if cycle is None:
        raise RuntimeError("A_n odd construction exceeded cap")
    return cycle, start


def build_catalog(n: int, nmax: int = 12, cap: int = DEFAULT_CYCLE_CAP):
    key_to_name: Dict[Tuple[int, ...], Tuple[object, ...]] = {}
    name_to_key: Dict[Tuple[object, ...], Tuple[int, ...]] = {}
    cycles: Dict[object, Tuple[List[int], int]] = {}
    for order in range(2, nmax + 1):
        cycle, start = build_An(n, order, cap)
        key = cycle_key(cycle, n)
        name = ("A", order)
        key_to_name[key] = name
        name_to_key[name] = key
        cycles[order] = (cycle, start)
    step = make_stepper(RULE, n)
    for name, x0 in (
        ("M", build_domain_row(n, (1, 1), 0, 4)),
        ("P", build_domain_row(n, (1, 3), 0, 4)),
        ("BG", build_domain_row(n, (0, 0), 0, n)),
    ):
        cycle, start, period = cycle_of(step, x0, cap)
        if cycle is None:
            raise RuntimeError("reference cycle exceeded cap")
        key = cycle_key(cycle, n)
        key_to_name[key] = (name,)
        name_to_key[(name,)] = key
        cycles[name] = (cycle, start)
    return key_to_name, name_to_key, cycles


def classify_cycle(
    cycle: Sequence[int],
    start: int,
    n: int,
    key_to_name: Dict[Tuple[int, ...], Tuple[object, ...]],
    cache: Optional[Dict[int, int]] = None,
) -> Tuple[str, Dict[str, object]]:
    key = cycle_key(cycle, n, cache)
    name = key_to_name.get(key)
    sig = cycle_signature(cycle, start, n)
    if name is not None:
        if name[0] == "A":
            label = "A%d" % int(name[1])
        else:
            label = str(name[0])
        return label, sig
    return "OTHER", sig


def classify_state(
    step,
    x0: int,
    n: int,
    key_to_name: Dict[Tuple[int, ...], Tuple[object, ...]],
    cap: int = DEFAULT_CYCLE_CAP,
    cache: Optional[Dict[int, int]] = None,
):
    cycle, start, period = cycle_of(step, x0, cap)
    if cycle is None:
        return "CAP", {"cycle": None, "start": None, "period": None}
    label, sig = classify_cycle(cycle, start, n, key_to_name, cache)
    sig["start"] = start
    sig["cycle_key_sha256"] = cycle_key_sha256(cycle_key(cycle, n, cache), n)
    sig["rows_sha256"] = rows_sha256(cycle, n)
    return label, sig


def long_gap_count(x: int, n: int, t: int, gap: int = SPLIT_GAP) -> int:
    cells = defect_cells(x, n, t)
    if not cells:
        return 0
    return sum(1 for g in defect_gaps(x, n, t) if g >= gap)


def max_long_gap_count(cycle: Sequence[int], start: int, n: int, gap: int = SPLIT_GAP) -> int:
    return max(long_gap_count(x, n, start + idx, gap) for idx, x in enumerate(cycle))


def verify_resource_injection(n: int, key_to_name, cycles, cap: int = DEFAULT_CYCLE_CAP):
    """Exact verification that injected M/P cells are the declared species."""
    step = make_stepper(RULE, n)
    checks = 0
    failures = []
    for species in ("M", "P"):
        ref_cycle, ref_start = cycles[species]
        # Defect-cell trajectory of the reference particle at times 0..3.
        for t in range(4):
            ref_cells = defect_cells(ref_cycle[t % len(ref_cycle)], n, ref_start + t)
            expected = sorted(inject_cells(n, t, species, 0))
            checks += 1
            if sorted(ref_cells) != expected:
                failures.append([species, "reference_trajectory", t, sorted(ref_cells), expected])
        # All anchors at t=0: injection into pure background must land in M/P.
        bg = bg_row(n, 0)
        for m in range(n // 4):
            y = inject(bg, n, 0, species, m)
            label, _ = classify_state(step, y, n, key_to_name, cap)
            checks += 1
            if label != species:
                failures.append([species, "anchor", m, label])
    return {"checks": checks, "failures": failures}


def verify_anchor_invariance(n: int, key_to_name, cycles, cap: int = DEFAULT_CYCLE_CAP):
    """Check every safe M anchor on A_{n-1} yields the same A_n class for small n."""
    step = make_stepper(RULE, n)
    checks = 0
    failures = []
    records = []
    for order in (3, 5, 7, 9, 11):
        prev_cycle, prev_start = cycles[order - 1]
        x = prev_cycle[0]
        t = prev_start
        anchors = safe_anchors(x, n, t, "M", SAFE_MARGIN)
        keys = set()
        for m in anchors:
            y = inject(x, n, t, "M", m)
            cyc, start, period = cycle_of(step, y, cap)
            checks += 1
            if cyc is None:
                failures.append([order, m, "cap"])
                continue
            key = cycle_key(cyc, n)
            keys.add(key)
            if key_to_name.get(key) != ("A", order):
                failures.append([order, m, "wrong_class", key_to_name.get(key)])
        if len(keys) > 1:
            failures.append([order, "multiple_keys", len(keys)])
        records.append({"order": order, "safe_anchors": len(anchors), "distinct_keys": len(keys)})
    return {"checks": checks, "failures": failures, "records": records}


# ---------------------------------------------------------------------------
# Generic bounded panel screen (all rules in the declared panel)
# ---------------------------------------------------------------------------

PANEL_RULES = [0, 22, 30, 45, 54, 90, 110, 184, 170, 204, 255]
PANEL_BG_CAP = 8
PANEL_GENERAL_P4_CAP = 4
PANEL_PHASE_CAP = 8
PANEL_SEG_LENGTHS = [4, 8]
PANEL_SEG_STARTS = [0]
PANEL_N_TARGET = 40
PANEL_HORIZON = 300
NAMED_BACKGROUNDS = {
    54: [("named_general", 4, ["1000", "1101", "0010", "0111"])],
    110: [("named_pure_shift", 8, ["00101111"])],
    184: [("named_pure_shift", 2, ["01"])],
}


def _bits_word(x: int, p: int) -> str:
    return int_to_word(x, p)


def _rot_word_int(x: int, p: int, k: int) -> int:
    y = 0
    for i in range(p):
        if (x >> ((i - k) % p)) & 1:
            y |= 1 << i
    return y


def _primitive_pure_shift_backgrounds(rule: int, pmax: int = 8, cap: int = 8):
    out = []
    seen = set()
    for p in range(1, pmax + 1):
        step = make_stepper(rule, p)
        for x in range(1 << p):
            minp = next(
                (
                    d
                    for d in range(1, p + 1)
                    if p % d == 0
                    and all(
                        ((x >> i) & 1) == ((x >> ((i + d) % p)) & 1)
                        for i in range(p)
                    )
                ),
                p,
            )
            if minp != p:
                continue
            fx = step(x)
            s = None
            for cand in range(p):
                if fx == _rot_word_int(x, p, cand):
                    s = cand
                    break
            if s is None:
                continue
            canon = min(_bits_word(_rot_word_int(x, p, cand), p) for cand in range(p))
            if (p, canon) in seen:
                continue
            seen.add((p, canon))
            out.append(("pure_shift", p, s, x))
    out.sort(
        key=lambda t: (
            t[1],
            min(_bits_word(_rot_word_int(t[3], t[1], k), t[1]) for k in range(t[1])),
        )
    )
    return out[:cap]


def _pure_shift_cycle_words(rule: int, p: int, x: int) -> List[str]:
    step = make_stepper(rule, p)
    seq = []
    y = x
    while y not in seq:
        seq.append(y)
        y = step(y)
    seq = seq[seq.index(y):]
    return [_bits_word(z, p) for z in seq]


def _general_cycles_p4(rule: int):
    p = 4
    step = make_stepper(rule, p)
    visited = set()
    cycles = []
    for x in range(1 << p):
        if x in visited:
            continue
        path = []
        idx = {}
        y = x
        while y not in idx and y not in visited:
            idx[y] = len(path)
            path.append(y)
            y = step(y)
        if y in idx:
            cycles.append(path[idx[y]:])
        visited.update(path)
    groups: Dict[int, List[int]] = {}
    for cyc in cycles:
        key = min(min(_rot_word_int(x, p, k) for k in range(p)) for x in cyc)
        groups.setdefault(key, cyc)
    out = []
    for key, cyc in sorted(groups.items()):
        all_rots = {_rot_word_int(cyc[0], p, k) for k in range(p)}
        is_pure = all(x in all_rots for x in cyc)
        if not is_pure:
            out.append(("general", p, [_bits_word(z, p) for z in cyc]))
    return out[:PANEL_GENERAL_P4_CAP]


def _unique_phase_patterns(rows_words: Sequence[str], p: int, cap: int = 8) -> List[str]:
    vals = set()
    for wd in rows_words:
        x = word_to_int(wd)
        for k in range(p):
            vals.add(_bits_word(_rot_word_int(x, p, k), p))
    return sorted(vals, key=lambda w: (w.count("1"), w))[:cap]


def _generic_bg_row(n: int, p: int, rows_words: Sequence[str], t: int) -> int:
    wd = rows_words[t % len(rows_words)]
    x = 0
    for i in range(n):
        if wd[i % p] == "1":
            x |= 1 << i
    return x


def _generic_defect_info(
    x: int, n: int, t: int, p: int, rows_words: Sequence[str]
) -> Tuple[int, int, int]:
    d = x ^ _generic_bg_row(n, p, rows_words, t)
    cells = [i for i in range(n) if (d >> i) & 1]
    if not cells:
        return 0, 0, n
    cl = []
    cur = [cells[0]]
    for i in cells[1:]:
        if i == cur[-1] + 1:
            cur.append(i)
        else:
            cl.append(cur)
            cur = [i]
    cl.append(cur)
    if len(cl) > 1 and cl[0][0] == 0 and cl[-1][-1] == n - 1:
        cl[0] = cl[-1] + cl[0]
        cl.pop()
    gaps = [b - a - 1 for a, b in zip(cells, cells[1:] + [cells[0] + n])]
    return len(cl), len(cells), max(gaps)


def _build_generic_seed(
    n: int, p: int, rows_words: Sequence[str], phase_word: str, length: int, start: int
) -> int:
    bg_word = rows_words[0]
    x = 0
    for i in range(n):
        wd = phase_word if start <= i < start + length else bg_word
        if wd[i % p] == "1":
            x |= 1 << i
    return x


def _classify_generic_seed(
    rule: int, n: int, p: int, rows_words: Sequence[str], seed: int, cap: int
):
    step = make_stepper(rule, n)
    cycle, start, period = cycle_of(step, seed, cap)
    if cycle is None:
        return {"kind": "cap"}
    comps = []
    counts = []
    maxgaps = []
    for idx, xx in enumerate(cycle):
        c, cnt, mg = _generic_defect_info(xx, n, start + idx, p, rows_words)
        comps.append(c)
        counts.append(cnt)
        maxgaps.append(mg)
    dynamic = period >= 2
    localized = (
        dynamic
        and min(comps) >= 2
        and min(counts) > 0
        and min(maxgaps) >= n // 3
        and max(comps) == min(comps)
        and period <= 32
    )
    static_localized = (
        period == 1
        and min(comps) >= 2
        and min(counts) > 0
        and min(maxgaps) >= n // 3
        and max(comps) == min(comps)
    )
    return {
        "kind": "cycle",
        "period": period,
        "min_components": min(comps),
        "max_components": max(comps),
        "min_defects": min(counts),
        "max_defects": max(counts),
        "min_max_gap": min(maxgaps),
        "dynamic_candidate": bool(localized),
        "static_identity_candidate": bool(static_localized),
    }


def panel_screen() -> Dict[str, object]:
    per_rule = []
    for rule in PANEL_RULES:
        bgs = []
        for kind, p, s, x in _primitive_pure_shift_backgrounds(rule, 8, PANEL_BG_CAP):
            bgs.append((kind, p, _pure_shift_cycle_words(rule, p, x)))
        for kind, p, words in _general_cycles_p4(rule):
            bgs.append((kind, p, words))
        uniq = []
        seen = set()
        for kind, p, words in bgs:
            key = (p, tuple(words))
            if key in seen:
                continue
            seen.add(key)
            uniq.append((kind, p, words))
        for kind, p, words in NAMED_BACKGROUNDS.get(rule, []):
            if (p, tuple(words)) not in seen:
                seen.add((p, tuple(words)))
                uniq.insert(0, (kind, p, words))
        bgs = uniq
        seeds = 0
        cycles = 0
        caps = 0
        dynamic_candidates = []
        static_identity_candidates = 0
        for kind, p, words in bgs:
            n = p * max(1, PANEL_N_TARGET // p)
            phases = _unique_phase_patterns(words, p, PANEL_PHASE_CAP)
            bg0 = words[0]
            for ph in phases:
                if ph == bg0:
                    continue
                for seg_len in PANEL_SEG_LENGTHS:
                    if seg_len >= n:
                        continue
                    for start in PANEL_SEG_STARTS:
                        seed = _build_generic_seed(n, p, words, ph, seg_len, start)
                        seeds += 1
                        res = _classify_generic_seed(
                            rule, n, p, words, seed, PANEL_HORIZON
                        )
                        if res["kind"] == "cycle":
                            cycles += 1
                            if res["dynamic_candidate"]:
                                dynamic_candidates.append(
                                    {
                                        "rule": rule,
                                        "background_kind": kind,
                                        "p": p,
                                        "n": n,
                                        "bg0": bg0,
                                        "phase_word": ph,
                                        "segment_length": seg_len,
                                        "start": start,
                                        **res,
                                    }
                                )
                            if res["static_identity_candidate"]:
                                static_identity_candidates += 1
                        else:
                            caps += 1
        per_rule.append(
            {
                "rule": rule,
                "backgrounds": len(bgs),
                "background_kinds": sorted(k for k, _, _ in bgs),
                "seeds": seeds,
                "cycles": cycles,
                "cap_no_cycle": caps,
                "dynamic_localized_candidates": len(dynamic_candidates),
                "dynamic_candidate_witnesses": dynamic_candidates[:4],
                "static_identity_candidates": static_identity_candidates,
            }
        )
    return {
        "panel_rules": PANEL_RULES,
        "background_cap_per_rule": PANEL_BG_CAP,
        "general_p4_cap_per_rule": PANEL_GENERAL_P4_CAP,
        "phase_cap_per_background": PANEL_PHASE_CAP,
        "segment_lengths": PANEL_SEG_LENGTHS,
        "segment_starts": PANEL_SEG_STARTS,
        "ring_rule": "n = p * max(1, 40 // p)",
        "horizon_cap": PANEL_HORIZON,
        "per_rule": per_rule,
        "total_dynamic_localized_candidates": sum(
            r["dynamic_localized_candidates"] for r in per_rule
        ),
        "total_static_identity_candidates": sum(
            r["static_identity_candidates"] for r in per_rule
        ),
    }
