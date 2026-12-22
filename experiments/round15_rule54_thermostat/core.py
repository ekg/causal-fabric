"""Exact core for Round-15 lane ``rule54-thermostat``.

Own implementation (no sibling-lane imports) of the Rule-54 general
temporal-cycle background machinery, the ``A_n`` oscillator family, free
``M``/``P`` resources, cycle classification, gauge-canonical reference-frame
readout, and declared resource tokens.

All arithmetic is exact integer/Boolean plus SHA-256 over deterministic ASCII.
Every finite scan is bounded by declared caps in ``run_all.CAPS``.
"""

from __future__ import annotations

import hashlib
import itertools
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

RULE = 54
BACKGROUND_WORDS = ("1000", "1101", "0010", "0111")
BACKGROUND_P = 4
BACKGROUND_L = 4
PRIMARY_N = 80
SAFE_MARGIN = 8
DEFAULT_CYCLE_CAP = 6000
SPLIT_GAP = 8


# ---------------------------------------------------------------------------
# Elementary Rule-54 machinery
# ---------------------------------------------------------------------------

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


def rows_hash(rows: Sequence[int], n: int) -> str:
    return rows_sha256(rows, n)


def shift_k_int(x: int, k: int, n: int) -> int:
    """Return ``shift_k(x)[i] = x[(i-k) mod n]`` (pattern moves right for k>0)."""
    y = 0
    for i in range(n):
        if (x >> ((i - k) % n)) & 1:
            y |= 1 << i
    return y


def bg_row(n: int, t: int) -> int:
    """Declared background row ``B_t`` on a ring of width ``n`` (n multiple of 4)."""
    word = BACKGROUND_WORDS[t % BACKGROUND_L]
    x = 0
    for i in range(n):
        if word[i % BACKGROUND_P] == "1":
            x |= 1 << i
    return x


def bg_shift_row(n: int, b: int, k: int) -> int:
    """Background phase row ``shift_k(B_b)`` repeated by absolute cell index."""
    word = BACKGROUND_WORDS[b % BACKGROUND_L]
    x = 0
    for i in range(n):
        if word[(i - k) % BACKGROUND_P] == "1":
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
    period_checks = 0
    for t in range(BACKGROUND_L):
        period_checks += 1
        if bg_row(n, t) != bg_row(n, t + BACKGROUND_L):
            failures.append(["B_{t+4}=B_t", t])
    minimal_spatial = all(
        bg_row(n, 0) != shift_k_int(bg_row(n, 0), k, n) for k in (1, 2, 3)
    )
    b0 = word_to_int("1000")
    f_b0 = make_stepper(RULE, 4)(b0)
    rotations_b0 = {shift_k_int(b0, k, 4) for k in range(4)}
    pure_shift_applicable = f_b0 in rotations_b0
    return {
        "background_words": list(BACKGROUND_WORDS),
        "spatial_period_p": BACKGROUND_P,
        "temporal_period_L": BACKGROUND_L,
        "instances": [
            [t, int_to_word(bg_row(n, t), min(n, 16))] for t in range(BACKGROUND_L)
        ],
        "background_checks": checks,
        "background_failures": failures,
        "period_checks": period_checks,
        "minimal_spatial_period_4": bool(minimal_spatial),
        "F_of_1000": int_to_word(f_b0, 4),
        "pure_shift_s": None,
        "pure_shift_applicable": bool(pure_shift_applicable),
        "signed_s": None,
        "note": (
            "general temporal 4-cycle B_0=1000 -> B_1=1101 -> B_2=0010 -> "
            "B_3=0111; spatial period p=4, temporal period L=4; not a pure-shift "
            "background, so raw s and signed representative are not applicable"
        ),
    }


# ---------------------------------------------------------------------------
# Domains, defects, cycles
# ---------------------------------------------------------------------------

def build_domain_row(
    n: int,
    label: Tuple[int, int],
    start: int,
    length: int,
    background: Tuple[int, int] = (0, 0),
) -> int:
    """Row with a contiguous domain of ``label=(b,k)`` in ``background`` at t=0."""
    x = 0
    for i in range(n):
        lab = label if ((i - start) % n) < length else background
        b, k = lab
        wd = BACKGROUND_WORDS[b]
        if int(wd[(i - k) % BACKGROUND_P]):
            x |= 1 << i
    return x


def defect_cells(x: int, n: int, t: int, background_shift: int = 0) -> List[int]:
    """Cells of ``D_t = X_t XOR B_t`` (optionally shifted background phase)."""
    bg = bg_shift_row(n, t % BACKGROUND_L, background_shift)
    d = x ^ bg
    return [i for i in range(n) if (d >> i) & 1]


def components_from_cells(cells: Sequence[int], n: int) -> List[List[int]]:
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


def defect_components(
    x: int, n: int, t: int, background_shift: int = 0
) -> List[List[int]]:
    return components_from_cells(defect_cells(x, n, t, background_shift), n)


def defect_gaps(x: int, n: int, t: int, background_shift: int = 0) -> List[int]:
    cells = defect_cells(x, n, t, background_shift)
    if not cells:
        return [n]
    return [b - a - 1 for a, b in zip(cells, cells[1:] + [cells[0] + n])]


def long_gap_count(
    x: int, n: int, t: int, gap: int = SPLIT_GAP, background_shift: int = 0
) -> int:
    cells = defect_cells(x, n, t, background_shift)
    if not cells:
        return 0
    return sum(
        1 for g in defect_gaps(x, n, t, background_shift) if g >= gap
    )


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


def orbit_all_rotations(cycle: Sequence[int], n: int) -> set:
    """All spatial rotations of every row of a cycle (exact orbit membership)."""
    mask = (1 << n) - 1
    out = set()
    for row in cycle:
        y = row
        for _ in range(n):
            out.add(y)
            y = ((y << 1) & mask) | (y >> (n - 1))
    return out


def first_hit_time(
    step, state: int, target_orbit_rotations: set, horizon: int
) -> Optional[int]:
    """Earliest t <= horizon with state_t in the target orbit (rotation-closed)."""
    x = state
    for t in range(horizon + 1):
        if x in target_orbit_rotations:
            return t
        x = step(x)
    return None


def raw_cycle_signature(
    cycle: Sequence[int], start: int, n: int
) -> Dict[str, object]:
    """Defect readout in the raw lab frame (background phase (0,0))."""
    return frame_signature(cycle, start, n, temporal_delta=0, background_shift=0)


def frame_signature(
    cycle: Sequence[int],
    start: int,
    n: int,
    temporal_delta: int,
    background_shift: int,
) -> Dict[str, object]:
    """Defect readout under declared reference-frame alignment (delta, shift).

    Row ``cycle[j]`` is read against ``shift_{background_shift}(B_{start+j+delta})``.
    The component/defect count vectors are in cycle order.
    """
    component_counts: List[int] = []
    defect_counts: List[int] = []
    for j, row in enumerate(cycle):
        t = start + j + temporal_delta
        cells = defect_cells(row, n, t, background_shift)
        component_counts.append(len(components_from_cells(cells, n)))
        defect_counts.append(len(cells))
    return {
        "period": len(cycle),
        "nclasses": len(set(cycle)),
        "component_counts": component_counts,
        "defect_counts": defect_counts,
        "min_components": min(component_counts),
        "max_components": max(component_counts),
        "min_defects": min(defect_counts),
        "max_defects": max(defect_counts),
        "temporal_delta": temporal_delta,
        "background_shift": background_shift,
    }


def min_frame_signature(
    cycle: Sequence[int], start: int, n: int
) -> Dict[str, object]:
    """Minimum-component readout over the 16 frame alignments.

    AUDIT ONLY: this is *not* used for organization classification.  Minimizing
    over background phase can trivialize an extended train (e.g. the wrapped
    40-component state is a pure background-phase shift with 0 components under
    ``background_shift=2``).  Organization classes are defined by the raw orbit
    ``cycle_key``; readouts are reported in the declared frame (0,0).
    """
    best = None
    for delta in range(BACKGROUND_L):
        for shift in range(BACKGROUND_P):
            sig = frame_signature(cycle, start, n, delta, shift)
            score = (
                sig["max_components"],
                sum(sig["component_counts"]),
                tuple(sig["component_counts"]),
                sig["max_defects"],
                sum(sig["defect_counts"]),
                tuple(sig["defect_counts"]),
                delta,
                shift,
            )
            if best is None or score < best[0]:
                best = (score, sig)
    return best[1]


def cycle_signature(cycle: Sequence[int], start: int, n: int) -> Dict[str, object]:
    """Backwards-compatible alias for the raw lab-frame signature."""
    return raw_cycle_signature(cycle, start, n)


# ---------------------------------------------------------------------------
# Resources M/P and declared tokens
# ---------------------------------------------------------------------------

def inject_cells(n: int, t: int, species: str, anchor: int) -> Tuple[int, int]:
    """Cells of a free M/P resource at absolute time t and anchor m in Z_{N/4}."""
    if species == "M":
        c = (1 - t + 4 * anchor) % n
    elif species == "P":
        c = (2 + t + 4 * anchor) % n
    else:
        raise ValueError("species must be 'M' or 'P'")
    return c, (c + 1) % n


def inject(x: int, n: int, t: int, species: str, anchor: int) -> int:
    a, b = inject_cells(n, t, species, anchor)
    return x ^ (1 << a) ^ (1 << b)


def safe_anchors(
    x: int, n: int, t: int, species: str, margin: int = SAFE_MARGIN
) -> List[int]:
    cells = defect_cells(x, n, t, 0)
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


def token_mask_cells(cells: Iterable[int], n: int) -> int:
    mask = 0
    for c in cells:
        mask ^= 1 << (c % n)
    return mask


def token_contiguous(n: int, start: int, length: int) -> int:
    return token_mask_cells([(start + j) % n for j in range(length)], n)


def token_pair(n: int, i: int, j: int) -> int:
    return (1 << (i % n)) ^ (1 << (j % n))


def token_window_masks(
    n: int, window: int, sizes: Sequence[int]
) -> List[Tuple[int, Tuple[int, ...]]]:
    """Distinct token masks with support inside some ``window``-cell arc."""
    seen: Dict[int, Tuple[int, ...]] = {}
    for start in range(n):
        arc = [(start + j) % n for j in range(window)]
        for size in sizes:
            for comb in itertools.combinations(arc, size):
                mask = token_mask_cells(comb, n)
                if mask not in seen:
                    seen[mask] = tuple(sorted(comb))
    return sorted(seen.items())


# ---------------------------------------------------------------------------
# Family construction
# ---------------------------------------------------------------------------

def build_An_domain(n: int, order: int, cap: int = DEFAULT_CYCLE_CAP):
    """Domain-seed construction of ``A_order`` (aligned representative)."""
    x0 = build_domain_row(n, (0, 2), 0, 2 * order)
    cycle, start, period = cycle_of(make_stepper(RULE, n), x0, cap)
    if cycle is None:
        raise RuntimeError("A_%d domain seed exceeded cap" % order)
    return cycle, start, period


def build_round14_catalog(
    n: int, nmax: int = 12, cap: int = DEFAULT_CYCLE_CAP
):
    """Own re-implementation of the Round-14 declared A_n catalog construction.

    Even orders use the aligned domain seed; odd orders use one safe M uptake
    from the previous even/odd cycle.  Reference M/P/BG cycles use the declared
    domain seeds.
    """
    step = make_stepper(RULE, n)
    cycles: Dict[object, Tuple[List[int], int]] = {}
    key_to_name: Dict[Tuple[int, ...], Tuple[object, ...]] = {}
    for order in range(2, nmax + 1):
        if order % 2 == 0:
            x0 = build_domain_row(n, (0, 2), 0, 2 * order)
            cycle, start, _ = cycle_of(step, x0, cap)
            if cycle is None:
                raise RuntimeError("even order capped")
        else:
            prev_cycle, prev_start = cycles[order - 1]
            x = prev_cycle[0]
            t = prev_start
            anchors = safe_anchors(x, n, t, "M", SAFE_MARGIN)
            if not anchors:
                raise RuntimeError("no safe anchor for odd build")
            y = inject(x, n, t, "M", anchors[0])
            cycle, start, _ = cycle_of(step, y, cap)
            if cycle is None:
                raise RuntimeError("odd order capped")
        key = cycle_key(cycle, n)
        key_to_name[key] = ("A", order)
        cycles[order] = (cycle, start)
    for name, x0 in (
        ("M", build_domain_row(n, (1, 1), 0, 4)),
        ("P", build_domain_row(n, (1, 3), 0, 4)),
        ("BG", build_domain_row(n, (0, 0), 0, n)),
    ):
        cycle, start, _ = cycle_of(step, x0, cap)
        if cycle is None:
            raise RuntimeError("reference cycle capped")
        key = cycle_key(cycle, n)
        key_to_name[key] = (name,)
        cycles[name] = (cycle, start)
    return key_to_name, cycles


def build_extended_catalog(
    n: int, nmax: int = 38, cap: int = DEFAULT_CYCLE_CAP
):
    """Extended framed catalog A_2..A_nmax via aligned domain seeds + M/P/BG.

    Raw orbit keys alias A_n with A_{N/2-n} on ring N (e.g. A_5 and A_35 on
    N=80 are rotations of the same row set), so classification uses the framed
    key ``(raw_cycle_key, component_counts, defect_counts)`` in the declared
    frame (0,0), which separates the aliased readouts.
    """
    step = make_stepper(RULE, n)
    framed_map: Dict[Tuple[object, ...], str] = {}
    orbit_map: Dict[Tuple[int, ...], List[str]] = {}
    cycles: Dict[object, Tuple[List[int], int]] = {}
    for order in range(2, nmax + 1):
        cycle, start, _ = build_An_domain(n, order, cap)
        key = cycle_key(cycle, n)
        sig = raw_cycle_signature(cycle, start, n)
        label = "A%d" % order
        framed_map[(key, tuple(sig["component_counts"]), tuple(sig["defect_counts"]))] = label
        orbit_map.setdefault(key, []).append(label)
        cycles[order] = (cycle, start)
    for name, x0 in (
        ("M", build_domain_row(n, (1, 1), 0, 4)),
        ("P", build_domain_row(n, (1, 3), 0, 4)),
        ("BG", build_domain_row(n, (0, 0), 0, n)),
    ):
        cycle, start, _ = cycle_of(step, x0, cap)
        if cycle is not None:
            key = cycle_key(cycle, n)
            sig = raw_cycle_signature(cycle, start, n)
            framed_map.setdefault(
                (key, tuple(sig["component_counts"]), tuple(sig["defect_counts"])), name
            )
            orbit_map.setdefault(key, []).append(name)
            cycles.setdefault(name, (cycle, start))
    return framed_map, orbit_map, cycles


def classify_cycle_framed(
    cycle: Sequence[int],
    start: int,
    n: int,
    framed_map: Dict[Tuple[object, ...], str],
    orbit_map: Dict[Tuple[int, ...], List[str]],
    cache: Optional[Dict[int, int]] = None,
) -> Dict[str, object]:
    """Classify a cycle by raw orbit and declared-frame readout.

    * Exact framed match in ``framed_map`` (reference M/P/BG cycles and exact
      aligned catalog representatives with their defect-count pattern).
    * Otherwise an ``A_n`` readout label if the raw orbit is an alias orbit of
      A_n and every cycle phase has exactly n defect components (the Round-14
      operational A_n predicate: localized stationary period-4 oscillator with
      n components).  A_n and A_{N/2-n} share a raw orbit but have distinct
      component counts, so the component count breaks the raw-orbit alias.
    * Otherwise ``FRAME_SHIFTED`` for a raw orbit alias whose declared-frame
      component counts are not all a single alias order, or ``OTHER``.

    Physical note: raw-orbit aliases A_n / A_{N/2-n} are gauge-dual under
    background-phase redeclaration; the framed component count is reported
    explicitly and is not intrinsic to the raw orbit alone.
    """
    key = cycle_key(cycle, n, cache)
    sig = raw_cycle_signature(cycle, start, n)
    cc = tuple(sig["component_counts"])
    dc = tuple(sig["defect_counts"])
    aliases = orbit_map.get(key, [])
    label = framed_map.get((key, cc, dc))
    if label is None and len(set(cc)) == 1:
        c = cc[0]
        for a in aliases:
            if a.startswith("A") and a == "A%d" % c:
                label = a
                break
    framed_aligned = label is not None and label.startswith("A")
    if label is None:
        if aliases:
            label = "FRAME_SHIFTED(%s;p=%d,cc=%d-%d,dc=%d-%d)" % (
                "/".join(aliases),
                len(cycle),
                sig["min_components"],
                sig["max_components"],
                sig["min_defects"],
                sig["max_defects"],
            )
        else:
            label = "OTHER(p=%d,cc=%d-%d,dc=%d-%d)" % (
                len(cycle),
                sig["min_components"],
                sig["max_components"],
                sig["min_defects"],
                sig["max_defects"],
            )
    return {
        "label": label,
        "raw_orbit_label": "/".join(aliases),
        "framed_aligned": bool(framed_aligned),
        "cycle_key": key,
        "raw_signature": sig,
        "period": len(cycle),
        "start": start,
    }


def target_raw_orbit_set(cycle: Sequence[int], n: int) -> set:
    return orbit_all_rotations(cycle, n)


def target_dc_counter(cycle: Sequence[int], start: int, n: int):
    from collections import Counter
    sig = raw_cycle_signature(cycle, start, n)
    return Counter(sig["defect_counts"]), list(sig["component_counts"]), len(cycle)


def label_for_key(
    key: Tuple[int, ...], key_to_name: Dict[Tuple[int, ...], Tuple[object, ...]]
) -> Optional[str]:
    name = key_to_name.get(key)
    if name is None:
        return None
    if name[0] == "A":
        return "A%d" % int(name[1])
    return str(name[0])


def outcome_label(
    cycle: Sequence[int], start: int, n: int, key_to_name, cache=None
) -> str:
    """Exact bounded label: A_n catalog match, M/P/BG, else OTHER signature."""
    key = cycle_key(cycle, n, cache)
    lab = label_for_key(key, key_to_name)
    if lab is not None:
        return lab
    sig = raw_cycle_signature(cycle, start, n)
    return "OTHER(p=%d,cc=%d-%d,dc=%d-%d)" % (
        sig["period"],
        sig["min_components"],
        sig["max_components"],
        sig["min_defects"],
        sig["max_defects"],
    )


def remove_components(x: int, components: Sequence[Sequence[int]], indices: Sequence[int]) -> int:
    y = x
    for ci in indices:
        for cell in components[ci]:
            y ^= 1 << cell
    return y
