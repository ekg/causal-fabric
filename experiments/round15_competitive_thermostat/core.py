"""Exact core for Round-15 lane ``competitive-thermostat``.

Two exact finite dynamical systems are implemented independently here:

1. **Rule-54 ECA** on a ring with the declared general temporal-cycle
   background ``B_0=1000 -> B_1=1101 -> B_2=0010 -> B_3=0111`` (spatial
   period 4, temporal period 4, explicitly not pure-shift).  Defects are
   ``D_t = X_t XOR B_t`` and free M/P resources are the declared
   one-component two-cell moving defects.

2. A **declared 4-state radius-3 one-dimensional cellular automaton
   construct** (states ``0`` background, ``S`` structure, ``M`` left-moving
   resource, ``P`` right-moving resource).  This is a declared non-ECA
   construct, not an Elementary Cellular Automaton.

All arithmetic is exact integer/Boolean plus SHA-256 over deterministic ASCII;
no floating point, no RNG, no sibling-lane imports.
"""

from __future__ import annotations

import hashlib
import itertools
from typing import Dict, List, Optional, Sequence, Tuple

# ---------------------------------------------------------------------------
# Rule-54 ECA and declared general temporal-cycle background
# ---------------------------------------------------------------------------

RULE54 = 54
BACKGROUND_WORDS = ("1000", "1101", "0010", "0111")
BACKGROUND_P = 4
BACKGROUND_L = 4
PRIMARY_N = 80
SAFE_MARGIN = 8
DEFAULT_CYCLE_CAP = 6000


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
    """``shift_k(x)[i] = x[(i-k) mod n]`` (pattern moves right for k>0)."""
    y = 0
    for i in range(n):
        if (x >> ((i - k) % n)) & 1:
            y |= 1 << i
    return y


def bg_row(n: int, t: int) -> int:
    """Declared background row ``B_t`` on a ring of width n (n multiple of 4)."""
    word = BACKGROUND_WORDS[t % BACKGROUND_L]
    x = 0
    for i in range(n):
        if word[i % BACKGROUND_P] == "1":
            x |= 1 << i
    return x


def background_verification(n: int) -> Dict[str, object]:
    step = make_stepper(RULE54, n)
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
    f_b0 = make_stepper(RULE54, 4)(b0)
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
    """Domain of ``label=(b,k)`` inside ``background`` at t=0.

    ``label=(b,k)`` means pattern ``shift_k(B_b)`` repeated by absolute cell
    index.  Outside the domain cells use ``background``.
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
    """Cells of a free M/P resource at absolute time ``t`` and anchor ``m``."""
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


def safe_anchors(
    x: int, n: int, t: int, species: str, margin: int = SAFE_MARGIN
) -> List[int]:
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
    """Deterministic construction of a representative of class ``A_order``."""
    step = make_stepper(RULE54, n)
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
    """Return ``(key_to_label, cycles)`` for ``A_2..A_nmax`` plus M, P, BG."""
    cycles: Dict[str, Tuple[List[int], int]] = {}
    key_to_label: Dict[Tuple[int, ...], str] = {}
    for order in range(2, nmax + 1):
        cycle, start = build_An(n, order, cap)
        key = cycle_key(cycle, n)
        label = "A%d" % order
        key_to_label[key] = label
        cycles[label] = (cycle, start)
    step = make_stepper(RULE54, n)
    for label, x0 in (
        ("M", build_domain_row(n, (1, 1), 0, 4)),
        ("P", build_domain_row(n, (1, 3), 0, 4)),
        ("BG", build_domain_row(n, (0, 0), 0, n)),
    ):
        cycle, start, period = cycle_of(step, x0, cap)
        if cycle is None:
            raise RuntimeError("reference cycle exceeded cap")
        key_to_label[cycle_key(cycle, n)] = label
        cycles[label] = (cycle, start)
    return key_to_label, cycles


def classify_state(
    step,
    x0: int,
    n: int,
    key_to_label: Dict[Tuple[int, ...], str],
    cap: int = DEFAULT_CYCLE_CAP,
    cache: Optional[Dict[int, int]] = None,
):
    cycle, start, period = cycle_of(step, x0, cap)
    if cycle is None:
        return "CAP", {
            "cycle": None,
            "start": None,
            "period": None,
            "cycle_key_sha256": None,
            "rows_sha256": None,
        }
    key = cycle_key(cycle, n, cache)
    label = key_to_label.get(key, "OTHER")
    sig = cycle_signature(cycle, start, n)
    sig["start"] = start
    sig["cycle_key_sha256"] = cycle_key_sha256(key, n)
    sig["rows_sha256"] = rows_sha256(cycle, n)
    return label, sig


def verify_stepper_rules(rules: Sequence[int], widths: Sequence[int]) -> Dict[str, object]:
    checks = 0
    failures = []
    for rule in rules:
        for width in widths:
            fast = make_stepper(rule, width)
            for x in range(1 << width):
                checks += 1
                if fast(x) != step_naive(rule, x, width):
                    failures.append([rule, width, x])
    return {"rules": list(rules), "widths": list(widths), "checks": checks, "failures": failures}


def verify_resource_injection(n: int, cycles: Dict[str, Tuple[List[int], int]]) -> Dict[str, object]:
    """Exact verification that injected M/P cells are the declared species."""
    step = make_stepper(RULE54, n)
    checks = 0
    failures = []
    for species in ("M", "P"):
        ref_cycle, ref_start = cycles[species]
        for t in range(4):
            ref_cells = defect_cells(ref_cycle[t % len(ref_cycle)], n, ref_start + t)
            expected = sorted(inject_cells(n, t, species, 0))
            checks += 1
            if sorted(ref_cells) != expected:
                failures.append([species, "reference_trajectory", t, sorted(ref_cells), expected])
        bg = bg_row(n, 0)
        for m in range(n // 4):
            y = inject(bg, n, 0, species, m)
            cyc, start, per = cycle_of(step, y, DEFAULT_CYCLE_CAP)
            checks += 1
            if cyc is None:
                failures.append([species, "anchor", m, "CAP"])
                continue
            # A free M/P on N=80 has cycle key distinct from all named classes
            # except M/P; identify by defect count 2 and single component.
            cl = [len(defect_components(xx, n, start + idx)) for idx, xx in enumerate(cyc)]
            dc = [
                sum(len(c) for c in defect_components(xx, n, start + idx))
                for idx, xx in enumerate(cyc)
            ]
            if not (set(cl) == {1} and set(dc) == {2}):
                failures.append([species, "anchor", m, "not_free_particle", sorted(set(cl)), sorted(set(dc))])
    return {"checks": checks, "failures": failures}


# ---------------------------------------------------------------------------
# Declared 4-state radius-3 construct: Minimal thermostat CA
# ---------------------------------------------------------------------------

C_BG = 0
C_S = 1
C_M = 2  # left-moving resource (velocity -1)
C_P = 3  # right-moving resource (velocity +1)
CONSTRUCT_STATES = 4
CONSTRUCT_RADIUS = 3
CONSTRUCT_SETPOINT = 3
CONSTRUCT_CHARS = {C_BG: ".", C_S: "S", C_M: "M", C_P: "P"}
CONSTRUCT_INV = {v: k for k, v in CONSTRUCT_CHARS.items()}
CONSTRUCT_DEFAULT_FLAGS = {
    "allow_refusal": True,
    "allow_repair": True,
    "allow_hole_fill": True,
    "allow_shedding": True,
    "radius": CONSTRUCT_RADIUS,
}


def construct_get(x: int, i: int, n: int) -> int:
    return (x >> (2 * i)) & 3


def construct_set(x: int, i: int, value: int, n: int) -> int:
    sh = 2 * i
    return (x & ~(3 << sh)) | (value << sh)


def construct_word(x: int, n: int) -> str:
    return "".join(CONSTRUCT_CHARS[construct_get(x, i, n)] for i in range(n))


def construct_from_word(word: str, n: Optional[int] = None) -> int:
    if n is None:
        n = len(word)
    word = word + "." * (n - len(word))
    if len(word) != n:
        raise ValueError("word longer than ring n")
    x = 0
    for i, ch in enumerate(word):
        x |= CONSTRUCT_INV[ch] << (2 * i)
    return x


def construct_rows_sha256(rows: Sequence[int], n: int) -> str:
    text = "\n".join(construct_word(x, n) for x in rows)
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def construct_decide(
    center: int,
    left3: int,
    left2: int,
    left1: int,
    right1: int,
    right2: int,
    right3: int,
    flags: Optional[Dict[str, object]] = None,
) -> int:
    """Declared local rule for the 4-state radius-3 construct.

    Arguments are the center state and the six ordered neighbours.  The
    function is total on ``{0,S,M,P}^7`` and is the exact microscopic rule;
    no hidden global program or lattice stepping is used.
    """
    if flags is None:
        flags = CONSTRUCT_DEFAULT_FLAGS
    allow_refusal = bool(flags.get("allow_refusal", True))
    allow_repair = bool(flags.get("allow_repair", True))
    allow_hole_fill = bool(flags.get("allow_hole_fill", True))
    allow_shedding = bool(flags.get("allow_shedding", True))
    radius = int(flags.get("radius", CONSTRUCT_RADIUS))

    def at(d: int) -> int:
        if abs(d) > radius:
            return C_BG
        if d == -3:
            return left3
        if d == -2:
            return left2
        if d == -1:
            return left1
        if d == 1:
            return right1
        if d == 2:
            return right2
        if d == 3:
            return right3
        return C_BG

    if center == C_S:
        # Overgrown block: left boundary sees a run of at least 3 S to the
        # right; shed one cell (asymmetric but deterministic shedding).
        if (
            allow_shedding
            and at(-1) == C_BG
            and at(1) == C_S
            and at(2) == C_S
            and at(3) == C_S
        ):
            return C_BG
        # Structure survives if another S lies within distance 2.
        if any(at(d) == C_S for d in (-2, -1, 1, 2)):
            return C_S
        return C_BG

    if center == C_P:
        # Opposite resources annihilate.
        if at(1) == C_M:
            return C_BG
        # Queue behind another P.
        if at(1) == C_P:
            return C_P
        if at(1) == C_S:
            run = 0
            for d in (1, 2, 3):
                if at(d) == C_S:
                    run += 1
                else:
                    break
            if run >= CONSTRUCT_SETPOINT:
                return C_BG if allow_refusal else C_S
            return C_S if allow_repair else C_BG
        # Free ballistic right motion (destination cell receives it).
        return C_BG

    if center == C_M:
        if at(-1) == C_P:
            return C_BG
        if at(-1) == C_M:
            return C_M
        if at(-1) == C_S:
            run = 0
            for d in (-1, -2, -3):
                if at(d) == C_S:
                    run += 1
                else:
                    break
            if run >= CONSTRUCT_SETPOINT:
                return C_BG if allow_refusal else C_S
            return C_S if allow_repair else C_BG
        return C_BG

    # center == C_BG
    if (
        allow_hole_fill
        and at(-1) == C_S
        and at(1) == C_S
        and sum(1 for d in range(-3, 4) if at(d) == C_S) <= 2
    ):
        return C_S
    # Resource motion into an empty center.  Opposite arrivals annihilate.
    p_in = at(-1) == C_P
    m_in = at(1) == C_M
    if p_in and m_in:
        return C_BG
    if p_in:
        return C_P
    if m_in:
        return C_M
    return C_BG


def construct_step(x: int, n: int, flags: Optional[Dict[str, object]] = None) -> int:
    y = 0
    radius = int((flags or CONSTRUCT_DEFAULT_FLAGS).get("radius", CONSTRUCT_RADIUS))

    def at(xx: int, i: int, d: int) -> int:
        if abs(d) > radius:
            return C_BG
        return construct_get(xx, (i + d) % n, n)

    for i in range(n):
        center = construct_get(x, i, n)
        out = construct_decide(
            center,
            at(x, i, -3),
            at(x, i, -2),
            at(x, i, -1),
            at(x, i, 1),
            at(x, i, 2),
            at(x, i, 3),
            flags,
        )
        y |= out << (2 * i)
    return y


def construct_rule_table() -> Dict[str, object]:
    """Exhaustive 4^7 truth-table hash and output-count census."""
    lines = []
    counts = {C_BG: 0, C_S: 0, C_M: 0, C_P: 0}
    for tup in itertools.product(range(CONSTRUCT_STATES), repeat=7):
        out = construct_decide(tup[3], tup[0], tup[1], tup[2], tup[4], tup[5], tup[6])
        counts[out] += 1
        lines.append("".join(str(v) for v in tup) + "->" + str(out))
    text = "\n".join(lines) + "\n"
    return {
        "neighborhood_entries": len(lines),
        "states": CONSTRUCT_STATES,
        "radius": CONSTRUCT_RADIUS,
        "window_cells": 7,
        "rule_table_sha256": hashlib.sha256(text.encode("ascii")).hexdigest(),
        "rule_table_bytes": len(text.encode("ascii")),
        "output_counts": {str(k): v for k, v in counts.items()},
    }


def construct_structure_runs(x: int, n: int) -> List[List[int]]:
    cells = [i for i in range(n) if construct_get(x, i, n) == C_S]
    if not cells:
        return []
    runs: List[List[int]] = []
    cur = [cells[0]]
    for c in cells[1:]:
        if c == cur[-1] + 1:
            cur.append(c)
        else:
            runs.append(cur)
            cur = [c]
    runs.append(cur)
    if len(runs) > 1 and runs[0][0] == 0 and runs[-1][-1] == n - 1:
        runs[0] = runs[-1] + runs[0]
        runs.pop()
    return runs


def construct_max_run(x: int, n: int) -> int:
    return max((len(r) for r in construct_structure_runs(x, n)), default=0)


def construct_resource_cells(x: int, n: int) -> List[int]:
    return [i for i in range(n) if construct_get(x, i, n) in (C_M, C_P)]


def construct_organization_intact(x: int, n: int) -> bool:
    """Structure readout has exactly one S-run of length 3 (resources ignored)."""
    runs = construct_structure_runs(x, n)
    return len(runs) == 1 and len(runs[0]) == CONSTRUCT_SETPOINT


def construct_is_target(x: int, n: int) -> bool:
    """Set-point class: intact structure and no resource cells in the ring."""
    return construct_organization_intact(x, n) and not construct_resource_cells(x, n)


def construct_target_state(n: int, start: Optional[int] = None) -> Tuple[int, int]:
    if start is None:
        start = n // 3
    x = 0
    for i in range(CONSTRUCT_SETPOINT):
        x |= C_S << (2 * ((start + i) % n))
    return x, start


def construct_simulate(
    stepf, x: int, n: int, steps: int
) -> List[int]:
    rows = []
    xc = x
    for _ in range(steps):
        rows.append(xc)
        xc = stepf(xc, n)
    rows.append(xc)
    return rows
