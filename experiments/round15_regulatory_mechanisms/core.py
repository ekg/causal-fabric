"""Exact core for Round-15 lane ``regulatory-mechanisms`` (B1).

Standalone stdlib implementation (no sibling-lane imports) of:

* the canonical ECA conventions ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1``,
  ANF stepper, ring/line helpers, SHA-256 over deterministic ASCII;
* the Rule-54 general temporal-cycle background, defect/component readout,
  ``A_n`` oscillator catalog, free ``M``/``P`` two-cell resources and
  safe-anchor convention (Round-14 baseline, re-implemented independently);
* the declared 4-state radius-3 thermostat construct (non-ECA; local rule
  re-implemented independently from its declared total decision clauses),
  its reduced local control table, organization-level run readout and
  event-sparse step;
* panel witness rules 232, 184, 170, 204 and their local tables;
* small encoding / hashing helpers used for cost coordinates.

Every computation is exact integer / Boolean / finite-set arithmetic plus
SHA-256 over deterministic ASCII.  Prior committed lane results are parsed
only as read-only provenance data in ``run_all.py`` (never imported).
"""

from __future__ import annotations

import hashlib
import itertools
import json
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

# ---------------------------------------------------------------------------
# Canonical conventions and scalar primitives
# ---------------------------------------------------------------------------

RULE54 = 54
BACKGROUND_WORDS = ("1000", "1101", "0010", "0111")
BACKGROUND_P = 4
BACKGROUND_L = 4
PRIMARY_N = 80
SAFE_MARGIN = 8
DEFAULT_CYCLE_CAP = 6000


def rule_bit(rule: int, l: int, c: int, h: int) -> int:
    """Canonical ECA local rule: ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1``."""
    return (rule >> (4 * l + 2 * c + h)) & 1


def step_naive(rule: int, x: int, n: int) -> int:
    """Naive radius-1 ring stepper (reference for the ANF stepper)."""
    y = 0
    for i in range(n):
        l = (x >> ((i - 1) % n)) & 1
        c = (x >> i) & 1
        h = (x >> ((i + 1) % n)) & 1
        if rule_bit(rule, l, c, h):
            y |= 1 << i
    return y


def anf_coefficients(rule: int) -> List[int]:
    """Exact algebraic normal form coefficients over GF(2) in monomial order."""
    a = [
        rule_bit(rule, (k >> 2) & 1, (k >> 1) & 1, k & 1)
        for k in range(8)
    ]
    coeff = [0] * 8
    for m in range(8):
        v = 0
        for k in range(8):
            if (k & m) == k:
                v ^= a[k]
        coeff[m] = v
    return coeff


ANF_MONOMIALS = (
    "1",
    "h",
    "c",
    "c*h",
    "l",
    "l*h",
    "l*c",
    "l*c*h",
)


def anf_formula(rule: int) -> str:
    coeff = anf_coefficients(rule)
    terms = [ANF_MONOMIALS[k] for k in range(8) if coeff[k]]
    return "f(l,c,h) = " + (" XOR ".join(terms) if terms else "0")


def make_stepper(rule: int, n: int):
    """Bitwise ANF ring stepper for a declared ECA rule and ring width ``n``."""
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


def sha256_ascii(text: str) -> str:
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def row_sha256(x: int, n: int) -> str:
    return sha256_ascii(int_to_word(x, n))


def rows_sha256(rows: Sequence[int], n: int) -> str:
    return sha256_ascii("\n".join(int_to_word(x, n) for x in rows))


def shift_k_int(x: int, k: int, n: int) -> int:
    """``shift_k(x)[i] = x[(i-k) mod n]`` (pattern moves right for k > 0)."""
    y = 0
    for i in range(n):
        if (x >> ((i - k) % n)) & 1:
            y |= 1 << i
    return y


def popcount(x: int) -> int:
    return x.bit_count()


def bits_for(k: int) -> int:
    """Declared fixed-width encoding: 0 bits if k <= 1 else ceil(log2(k))."""
    if k <= 1:
        return 0
    return (k - 1).bit_length()


def canonical_json(obj: object) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def local_table_rows(rule: int) -> List[Dict[str, int]]:
    rows = []
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                rows.append({"l": l, "c": c, "h": h, "out": rule_bit(rule, l, c, h)})
    return rows


def local_table_sha256(rule: int) -> str:
    lines = [
        "%d%d%d->%d" % (r["l"], r["c"], r["h"], r["out"])
        for r in local_table_rows(rule)
    ]
    return sha256_ascii("\n".join(lines) + "\n")


# ---------------------------------------------------------------------------
# Rule-54 general temporal-cycle background and defect machinery
# ---------------------------------------------------------------------------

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


def background_verification(n: int = PRIMARY_N) -> Dict[str, object]:
    """Exact check of the declared Rule-54 general temporal 4-cycle."""
    step = make_stepper(RULE54, n)
    checks = 0
    failures: List[object] = []
    for t in range(BACKGROUND_L):
        checks += 1
        if step(bg_row(n, t)) != bg_row(n, t + 1):
            failures.append(["F(B_t)=B_(t+1)", t])
    period_checks = 0
    for t in range(BACKGROUND_L):
        period_checks += 1
        if bg_row(n, t) != bg_row(n, t + BACKGROUND_L):
            failures.append(["B_(t+4)=B_t", t])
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
        "instances_t0_prefix": [int_to_word(bg_row(n, t), 16) for t in range(4)],
        "background_checks": checks,
        "period_checks": period_checks,
        "failures": failures,
        "minimal_spatial_period_4": bool(minimal_spatial),
        "F_of_1000": int_to_word(f_b0, 4),
        "pure_shift_s": None,
        "signed_s": None,
        "pure_shift_applicable": bool(pure_shift_applicable),
    }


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
    """Cells of ``D_t = X_t XOR B_t`` (background optional phase shift)."""
    bg = bg_shift_row(n, t % BACKGROUND_L, background_shift)
    d = x ^ bg
    return [i for i in range(n) if (d >> i) & 1]


def components_from_cells(cells: Sequence[int], n: int) -> List[List[int]]:
    """Maximal cyclic contiguous runs of a sorted cell list."""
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


def cycle_of(step, x0: int, cap: int = DEFAULT_CYCLE_CAP):
    """Return ``(cycle_rows, transient_start, period)`` or ``(None,None,None)``."""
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
    return sha256_ascii("\n".join(int_to_word(x, n) for x in key))


def orbit_all_rotations(cycle: Sequence[int], n: int) -> Set[int]:
    mask = (1 << n) - 1
    out: Set[int] = set()
    for row in cycle:
        y = row
        for _ in range(n):
            out.add(y)
            y = ((y << 1) & mask) | (y >> (n - 1))
    return out


def frame_signature(
    cycle: Sequence[int],
    start: int,
    n: int,
    temporal_delta: int = 0,
    background_shift: int = 0,
) -> Dict[str, object]:
    """Defect/component readout in a declared frame (absolute time start+j+delta)."""
    component_counts: List[int] = []
    defect_counts: List[int] = []
    for j, row in enumerate(cycle):
        t = start + j + temporal_delta
        cells = defect_cells(row, n, t, background_shift)
        component_counts.append(len(components_from_cells(cells, n)))
        defect_counts.append(len(cells))
    return {
        "period": len(cycle),
        "component_counts": component_counts,
        "defect_counts": defect_counts,
        "min_components": min(component_counts),
        "max_components": max(component_counts),
        "min_defects": min(defect_counts),
        "max_defects": max(defect_counts),
        "temporal_delta": temporal_delta,
        "background_shift": background_shift,
    }


def inject_cells(n: int, t: int, species: str, anchor: int) -> Tuple[int, int]:
    """Declared free M/P resource cells at absolute time ``t``, anchor m in Z_{N/4}."""
    if species == "M":
        c = (1 - t + 4 * anchor) % n
    elif species == "P":
        c = (2 + t + 4 * anchor) % n
    else:
        raise ValueError("species must be 'M' or 'P'")
    return c, (c + 1) % n


def cell_mask(cells: Iterable[int], n: int) -> int:
    mask = 0
    for c in cells:
        mask ^= 1 << (c % n)
    return mask


def inject(x: int, n: int, t: int, species: str, anchor: int) -> int:
    return x ^ cell_mask(inject_cells(n, t, species, anchor), n)


def safe_anchors(
    x: int, n: int, t: int, species: str, margin: int = SAFE_MARGIN
) -> List[int]:
    """Anchors whose two resource cells are cyclic distance >= margin from defects."""
    cells = defect_cells(x, n, t, 0)
    out: List[int] = []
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


# ---------------------------------------------------------------------------
# Rule-54 A_n organization catalog and framed classification
# ---------------------------------------------------------------------------

def build_An_domain(n: int, order: int, cap: int = DEFAULT_CYCLE_CAP):
    """Aligned ``A_order`` representative from the domain seed ``(0,2)`` length 2n."""
    x0 = build_domain_row(n, (0, 2), 0, 2 * order)
    cycle, start, period = cycle_of(make_stepper(RULE54, n), x0, cap)
    if cycle is None:
        raise RuntimeError("A_%d domain seed exceeded cycle cap" % order)
    return cycle, start, period


def build_catalog(
    n: int = PRIMARY_N, nmax: int = 12, cap: int = DEFAULT_CYCLE_CAP
) -> Dict[str, object]:
    """Own re-implementation of the ``A_2..A_nmax`` catalog plus M, P, BG cycles."""
    step = make_stepper(RULE54, n)
    cache: Dict[int, int] = {}
    records: List[Dict[str, object]] = []
    cycles: Dict[object, Dict[str, object]] = {}
    orbit_aliases: Dict[Tuple[int, ...], List[str]] = {}
    for order in range(2, nmax + 1):
        cycle, start, period = build_An_domain(n, order, cap)
        key = cycle_key(cycle, n, cache)
        sig = frame_signature(cycle, start, n)
        cycles[order] = {"cycle": cycle, "start": start, "period": period, "key": key}
        orbit_aliases.setdefault(key, []).append("A%d" % order)
        records.append(
            {
                "order": order,
                "period": period,
                "start_t": start,
                "component_counts": sig["component_counts"],
                "defect_counts": sig["defect_counts"],
                "cycle_rows_sha256": rows_sha256(cycle, n),
                "cycle_key_sha256": cycle_key_sha256(key, n),
            }
        )
    refs: Dict[str, Dict[str, object]] = {}
    for name, x0 in (
        ("M", build_domain_row(n, (1, 1), 0, 4)),
        ("P", build_domain_row(n, (1, 3), 0, 4)),
        ("BG", build_domain_row(n, (0, 0), 0, n)),
    ):
        cycle, start, period = cycle_of(step, x0, cap)
        if cycle is None:
            raise RuntimeError("reference cycle %s exceeded cap" % name)
        key = cycle_key(cycle, n, cache)
        refs[name] = {
            "cycle": cycle,
            "start": start,
            "period": period,
            "key": key,
            "cycle_rows_sha256": rows_sha256(cycle, n),
            "cycle_key_sha256": cycle_key_sha256(key, n),
            "defect_cells_t0": defect_cells(cycle[0], n, start),
        }
    return {
        "n": n,
        "nmax": nmax,
        "cycles": cycles,
        "refs": refs,
        "records": records,
        "orbit_aliases": orbit_aliases,
        "cache": cache,
    }


def classify_cycle(
    cycle: Sequence[int],
    start: int,
    n: int,
    catalog: Dict[str, object],
    cache: Optional[Dict[int, int]] = None,
) -> Dict[str, object]:
    """Classify a raw cycle by orbit key and declared-frame component readout."""
    cache = catalog["cache"] if cache is None else cache
    key = cycle_key(cycle, n, cache)
    sig = frame_signature(cycle, start, n)
    cc = tuple(sig["component_counts"])
    dc = tuple(sig["defect_counts"])
    aliases = list(catalog["orbit_aliases"].get(key, []))
    ref_label = None
    for ref in ("M", "P", "BG"):
        if catalog["refs"][ref]["key"] == key:
            ref_label = ref
            break
    label: Optional[str] = ref_label
    if label is None and len(set(cc)) == 1:
        cand = "A%d" % cc[0]
        if cand in aliases:
            label = cand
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
        "raw_aliases": aliases,
        "period": len(cycle),
        "component_counts": sig["component_counts"],
        "defect_counts": sig["defect_counts"],
        "raw_orbit_is_An": bool(aliases),
    }


def classify_from_state(
    step,
    x0: int,
    n: int,
    catalog: Dict[str, object],
    t_abs: int,
    cycle_cap: int = 600,
) -> Dict[str, object]:
    """Evolve ``x0`` (assumed at absolute time ``t_abs``) to its cycle and classify."""
    cyc, start_rel, period = cycle_of(step, x0, cycle_cap)
    if cyc is None:
        return {
            "label": "CAP",
            "raw_aliases": [],
            "period": None,
            "component_counts": None,
            "defect_counts": None,
            "raw_orbit_is_An": False,
        }
    res = classify_cycle(cyc, t_abs + start_rel, n, catalog)
    res["transient_steps"] = start_rel
    return res


def first_hit_in_orbit(
    step,
    x0: int,
    target_rotations: Set[int],
    horizon: int,
) -> Optional[int]:
    x = x0
    for t in range(horizon + 1):
        if x in target_rotations:
            return t
        x = step(x)
    return None


def framed_aligned_at_hit(
    step,
    x_hit: int,
    n: int,
    order: int,
    t_abs_hit: int,
    cycle_cap: int = 600,
) -> Dict[str, object]:
    """Check that the cycle entered from ``x_hit`` has declared-frame n components."""
    cyc, start_rel, period = cycle_of(step, x_hit, cycle_cap)
    if cyc is None:
        return {"framed_aligned": False, "label": "CAP", "component_counts": None}
    sig = frame_signature(cyc, t_abs_hit + start_rel, n)
    aligned = (
        period == 4
        and len(set(sig["component_counts"])) == 1
        and sig["component_counts"][0] == order
    )
    return {
        "framed_aligned": bool(aligned),
        "period": period,
        "component_counts": sig["component_counts"],
        "defect_counts": sig["defect_counts"],
    }


def delete_component(x: int, n: int, t: int, index: int) -> Tuple[int, List[int]]:
    """Flip all cells of defect component ``index`` at absolute time ``t``."""
    comps = defect_components(x, n, t, 0)
    comp = comps[index]
    return x ^ cell_mask(comp, n), comp


# ---------------------------------------------------------------------------
# Declared 4-state radius-3 thermostat construct (non-ECA)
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
DEFAULT_CONSTRUCT_CLAUSES = frozenset({"refuse", "repair", "hole_fill", "shedding"})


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
    x = 0
    for i, ch in enumerate(word):
        x |= CONSTRUCT_INV[ch] << (2 * i)
    return x


def construct_rows_sha256(rows: Sequence[int], n: int) -> str:
    return sha256_ascii("\n".join(construct_word(x, n) for x in rows))


def construct_decide(
    center: int,
    left3: int,
    left2: int,
    left1: int,
    right1: int,
    right2: int,
    right3: int,
    clauses: frozenset = DEFAULT_CONSTRUCT_CLAUSES,
    radius: int = CONSTRUCT_RADIUS,
) -> int:
    """Exact total local rule on a 7-cell radius-3 window over {0,S,M,P}."""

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
        # Overgrown left boundary: shed one cell when at least 3 S lie right.
        if (
            "shedding" in clauses
            and at(-1) == C_BG
            and at(1) == C_S
            and at(2) == C_S
            and at(3) == C_S
        ):
            return C_BG
        if any(at(d) == C_S for d in (-2, -1, 1, 2)):
            return C_S
        return C_BG

    if center == C_P:
        if at(1) == C_M:
            return C_BG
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
                return C_BG if "refuse" in clauses else C_S
            return C_S if "repair" in clauses else C_BG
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
                return C_BG if "refuse" in clauses else C_S
            return C_S if "repair" in clauses else C_BG
        return C_BG

    # center == C_BG
    if (
        "hole_fill" in clauses
        and at(-1) == C_S
        and at(1) == C_S
        and sum(1 for d in range(-3, 4) if at(d) == C_S) <= 2
    ):
        return C_S
    p_in = at(-1) == C_P
    m_in = at(1) == C_M
    if p_in and m_in:
        return C_BG
    if p_in:
        return C_P
    if m_in:
        return C_M
    return C_BG


def construct_step(
    x: int,
    n: int,
    clauses: frozenset = DEFAULT_CONSTRUCT_CLAUSES,
    radius: int = CONSTRUCT_RADIUS,
) -> int:
    y = 0

    def at(i: int, d: int) -> int:
        if abs(d) > radius:
            return C_BG
        return construct_get(x, (i + d) % n, n)

    for i in range(n):
        out = construct_decide(
            construct_get(x, i, n),
            at(i, -3),
            at(i, -2),
            at(i, -1),
            at(i, 1),
            at(i, 2),
            at(i, 3),
            clauses=clauses,
            radius=radius,
        )
        y |= out << (2 * i)
    return y


def construct_rule_table() -> Dict[str, object]:
    """Exhaustive 4^7 truth-table hash and output-count census (default clauses)."""
    lines: List[str] = []
    counts = {C_BG: 0, C_S: 0, C_M: 0, C_P: 0}
    for tup in itertools.product(range(CONSTRUCT_STATES), repeat=7):
        out = construct_decide(
            tup[3], tup[0], tup[1], tup[2], tup[4], tup[5], tup[6]
        )
        counts[out] += 1
        lines.append("".join(str(v) for v in tup) + "->" + str(out))
    text = "\n".join(lines) + "\n"
    return {
        "neighborhood_entries": len(lines),
        "states": CONSTRUCT_STATES,
        "radius": CONSTRUCT_RADIUS,
        "window_cells": 7,
        "rule_table_sha256": sha256_ascii(text),
        "rule_table_bytes": len(text.encode("ascii")),
        "output_counts": {str(k): v for k, v in counts.items()},
    }


def construct_window_category(
    center: int,
    left3: int,
    left2: int,
    left1: int,
    right1: int,
    right2: int,
    right3: int,
) -> str:
    """Exact functional category of a radius-3 window under the declared rule."""
    vals = {-3: left3, -2: left2, -1: left1, 0: center, 1: right1, 2: right2, 3: right3}

    def at(d: int) -> int:
        return vals[d]

    if center == C_S:
        if at(-1) == C_BG and at(1) == C_S and at(2) == C_S and at(3) == C_S:
            return "shed_left_overgrowth"
        if any(at(d) == C_S for d in (-2, -1, 1, 2)):
            return "s_survive"
        return "s_die_isolated"
    if center == C_P:
        if at(1) == C_M:
            return "p_annihilate_opposite"
        if at(1) == C_P:
            return "p_queue"
        if at(1) == C_S:
            run = 0
            for d in (1, 2, 3):
                if at(d) == C_S:
                    run += 1
                else:
                    break
            if run >= CONSTRUCT_SETPOINT:
                return "p_refuse_at_setpoint"
            return "p_repair_below_setpoint"
        return "p_free_right_motion"
    if center == C_M:
        if at(-1) == C_P:
            return "m_annihilate_opposite"
        if at(-1) == C_M:
            return "m_queue"
        if at(-1) == C_S:
            run = 0
            for d in (-1, -2, -3):
                if at(d) == C_S:
                    run += 1
                else:
                    break
            if run >= CONSTRUCT_SETPOINT:
                return "m_refuse_at_setpoint"
            return "m_repair_below_setpoint"
        return "m_free_left_motion"
    if (
        at(-1) == C_S
        and at(1) == C_S
        and sum(1 for d in range(-3, 4) if at(d) == C_S) <= 2
    ):
        return "bg_hole_fill"
    p_in = at(-1) == C_P
    m_in = at(1) == C_M
    if p_in and m_in:
        return "bg_annihilate_opposite_arrivals"
    if p_in:
        return "bg_receive_p_motion"
    if m_in:
        return "bg_receive_m_motion"
    return "bg_idle"


def construct_reduced_control_table() -> Dict[str, object]:
    """Exact category census over all 4^7 windows and its deterministic hash."""
    counts: Dict[str, int] = {}
    lines: List[str] = []
    for tup in itertools.product(range(CONSTRUCT_STATES), repeat=7):
        cat = construct_window_category(
            tup[3], tup[0], tup[1], tup[2], tup[4], tup[5], tup[6]
        )
        out = construct_decide(
            tup[3], tup[0], tup[1], tup[2], tup[4], tup[5], tup[6]
        )
        counts[cat] = counts.get(cat, 0) + 1
        lines.append("".join(str(v) for v in tup) + "->" + cat + ":" + str(out))
    return {
        "category_counts": dict(sorted(counts.items())),
        "category_alphabet_size": len(counts),
        "entries": len(lines),
        "reduced_table_sha256": sha256_ascii("\n".join(lines) + "\n"),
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


def construct_s_count(x: int, n: int) -> int:
    return sum(1 for i in range(n) if construct_get(x, i, n) == C_S)


def construct_organization_intact(x: int, n: int) -> bool:
    """Structure readout: exactly one S-run of length 3 (resources ignored)."""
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


def construct_simulate(x: int, n: int, steps: int) -> List[int]:
    rows: List[int] = []
    cur = x
    for _ in range(steps):
        rows.append(cur)
        cur = construct_step(cur, n)
    rows.append(cur)
    return rows


def construct_decode_sets(x: int, n: int) -> Tuple[Set[int], Set[int], Set[int]]:
    s_set: Set[int] = set()
    m_set: Set[int] = set()
    p_set: Set[int] = set()
    for i in range(n):
        v = construct_get(x, i, n)
        if v == C_S:
            s_set.add(i)
        elif v == C_M:
            m_set.add(i)
        elif v == C_P:
            p_set.add(i)
    return s_set, m_set, p_set


def construct_encode_sets(
    s_set: Set[int], m_set: Set[int], p_set: Set[int], n: int
) -> int:
    x = 0
    for i in s_set:
        x |= C_S << (2 * (i % n))
    for i in m_set:
        x |= C_M << (2 * (i % n))
    for i in p_set:
        x |= C_P << (2 * (i % n))
    return x


def construct_event_local(
    i: int,
    s_set: Set[int],
    m_set: Set[int],
    p_set: Set[int],
    n: int,
) -> int:
    """Evaluate the declared local rule at cell ``i`` from compact event sets."""

    def at(d: int) -> int:
        j = (i + d) % n
        if j in s_set:
            return C_S
        if j in m_set:
            return C_M
        if j in p_set:
            return C_P
        return C_BG

    return construct_decide(
        at(0), at(-3), at(-2), at(-1), at(1), at(2), at(3)
    )


def construct_event_step(
    s_set: Set[int], m_set: Set[int], p_set: Set[int], n: int
) -> Tuple[Set[int], Set[int], Set[int], Dict[str, object]]:
    """Event-sparse exact step: evaluate only windows within radius 3 of events.

    Not used for the direct CA verification path; returns the exact same row
    as ``construct_step`` for every state (verified separately) while counting
    local window evaluations and the functional event categories.
    """
    events = s_set | m_set | p_set
    candidates: Set[int] = set()
    for c in events:
        for d in range(-CONSTRUCT_RADIUS, CONSTRUCT_RADIUS + 1):
            candidates.add((c + d) % n)
    new_s: Set[int] = set()
    new_m: Set[int] = set()
    new_p: Set[int] = set()
    cat_counts: Dict[str, int] = {}
    for i in sorted(candidates):
        out = construct_event_local(i, s_set, m_set, p_set, n)

        def at(d: int) -> int:
            j = (i + d) % n
            if j in s_set:
                return C_S
            if j in m_set:
                return C_M
            if j in p_set:
                return C_P
            return C_BG

        cat = construct_window_category(
            at(0), at(-3), at(-2), at(-1), at(1), at(2), at(3)
        )
        cat_counts[cat] = cat_counts.get(cat, 0) + 1
        if out == C_S:
            new_s.add(i)
        elif out == C_M:
            new_m.add(i)
        elif out == C_P:
            new_p.add(i)
    stats = {
        "affected_window_evaluations": len(candidates),
        "event_category_counts": dict(sorted(cat_counts.items())),
    }
    return new_s, new_m, new_p, stats


def construct_alias_base_step(x: int, n: int) -> int:
    """Non-regulating base rule used by matched external-controller toy models.

    Background and structure S are static; resources move ballistically by +-1
    into empty cells and queue when blocked.  No sensing of structure extent,
    no refusal, no repair, no hole fill, no shedding.
    """
    y = 0
    for i in range(n):
        center = construct_get(x, i, n)
        l1 = construct_get(x, (i - 1) % n, n)
        r1 = construct_get(x, (i + 1) % n, n)
        if center == C_S:
            out = C_S
        elif center == C_P:
            out = C_BG if r1 == C_BG else C_P
        elif center == C_M:
            out = C_BG if l1 == C_BG else C_M
        else:
            p_in = l1 == C_P
            m_in = r1 == C_M
            if p_in and m_in:
                out = C_BG
            elif p_in:
                out = C_P
            elif m_in:
                out = C_M
            else:
                out = C_BG
        y |= out << (2 * i)
    return y


def apply_external_writes(x: int, writes: Sequence[Tuple[int, int]], n: int) -> int:
    for cell, value in writes:
        x = construct_set(x, cell % n, value, n)
    return x


def replay_alias(
    endogenous_rows: Sequence[int],
    n: int,
    base_step,
) -> Dict[str, object]:
    """Matched external-controller replay: base rule + clocked cell writes.

    Computes the minimal per-step writes that turn ``base_step(row)`` into the
    observed next row of the endogenous trajectory.  The replayed rows are
    identical to ``endogenous_rows`` by construction; the external write and
    clock costs are charged explicitly.
    """
    replayed: List[int] = [endogenous_rows[0]]
    writes_by_step: List[Dict[str, object]] = []
    total_writes = 0
    for t in range(len(endogenous_rows) - 1):
        base_next = base_step(endogenous_rows[t], n)
        target = endogenous_rows[t + 1]
        diff = base_next ^ target
        writes: List[Tuple[int, int]] = []
        cell = 0
        # extract differing 2-bit symbols in cell order
        for i in range(n):
            b = (base_next >> (2 * i)) & 3
            tv = (target >> (2 * i)) & 3
            if b != tv:
                writes.append((i, tv))
        if writes:
            writes_by_step.append({"step": t, "writes": writes})
            total_writes += len(writes)
        replayed.append(apply_external_writes(base_next, writes, n))
    return {
        "replayed_rows_identical": list(replayed) == list(endogenous_rows),
        "replayed_rows_sha256": construct_rows_sha256(replayed, n),
        "endogenous_rows_sha256": construct_rows_sha256(endogenous_rows, n),
        "external_write_events": len(writes_by_step),
        "external_cell_writes": total_writes,
        "writes_by_step": writes_by_step[:10],
        "clock_bits": bits_for(len(endogenous_rows)),
        "interface_event_bits": bits_for(n) + bits_for(CONSTRUCT_STATES),
    }


# ---------------------------------------------------------------------------
# Panel witness rules 232 (majority), 184, 170, 204
# ---------------------------------------------------------------------------

def majority3(l: int, c: int, h: int) -> int:
    return 1 if (l + c + h) >= 2 else 0


def rule184_identity(l: int, c: int, h: int) -> int:
    return l * (1 - c) + c * h


def rule170_identity(l: int, c: int, h: int) -> int:
    return h


def rule204_identity(l: int, c: int, h: int) -> int:
    return c


def local_identity_checks(rule: int, ident) -> Dict[str, object]:
    checks = 0
    failures: List[object] = []
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                checks += 1
                if rule_bit(rule, l, c, h) != ident(l, c, h):
                    failures.append([l, c, h, rule_bit(rule, l, c, h), ident(l, c, h)])
    return {"rule": rule, "checks": checks, "failures": failures}


def ring_state_exhaustive_check(
    rule: int, widths: Sequence[int]
) -> Dict[str, object]:
    """Compare ANF stepper to naive local rule on every state of each width."""
    checks = 0
    failures: List[object] = []
    for n in widths:
        step = make_stepper(rule, n)
        for x in range(1 << n):
            checks += 1
            if step(x) != step_naive(rule, x, n):
                failures.append([n, x])
    return {"rule": rule, "widths": list(widths), "checks": checks, "failures": failures}


def ring_popcount_conservation_checks(
    widths: Sequence[int],
) -> Dict[str, object]:
    checks = 0
    failures: List[object] = []
    for n in widths:
        step = make_stepper(184, n)
        for x in range(1 << n):
            checks += 1
            if popcount(step(x)) != popcount(x):
                failures.append([n, x])
    return {"widths": list(widths), "checks": checks, "failures": failures}


def uniform_blocks_rule232(
    n: int, lengths: Sequence[int], background: int, horizon: int = 12
) -> List[Dict[str, object]]:
    """Exact evolution of a contiguous block of ``1-background`` under Rule 232."""
    step = make_stepper(232, n)
    bg_ones = ((1 << n) - 1) if background == 1 else 0
    records: List[Dict[str, object]] = []
    for length in lengths:
        x = bg_ones
        for j in range(length):
            x ^= 1 << (j % n)
        rows = [x]
        cur = x
        hit_fixed = None
        for t in range(horizon):
            nxt = step(cur)
            rows.append(nxt)
            if nxt == cur and hit_fixed is None:
                hit_fixed = t
            cur = nxt
        # block length = maximal cyclic run of flipped cells relative to background
        def run_len(state: int) -> int:
            defect = state ^ bg_ones
            if defect == 0:
                return 0
            cells = [i for i in range(n) if (defect >> i) & 1]
            comps = components_from_cells(cells, n)
            return max(len(c) for c in comps)
        records.append(
            {
                "initial_block_length": length,
                "background": background,
                "block_length_sequence": [run_len(r) for r in rows[: min(horizon, 8) + 1]],
                "final_block_length": run_len(cur),
                "fixed_point_after": hit_fixed,
                "trajectory_rows_sha256": rows_sha256(rows, n),
            }
        )
    return records


def rule232_ring_single_cell_heal(n: int, background: int) -> Dict[str, object]:
    """Flip each single cell of the uniform background; check 1-step healing."""
    step = make_stepper(232, n)
    bg = ((1 << n) - 1) if background == 1 else 0
    checks = 0
    failures: List[int] = []
    for i in range(n):
        x = bg ^ (1 << i)
        checks += 1
        if step(x) != bg:
            failures.append(i)
    return {
        "n": n,
        "background": background,
        "checks": checks,
        "failures": failures,
    }


# ---------------------------------------------------------------------------
# Declared caps and cost encodings
# ---------------------------------------------------------------------------

CAPS: Dict[str, object] = {
    "rule54": {
        "ring_n": 80,
        "catalog_order_max": 12,
        "cycle_cap": 6000,
        "experiment_cycle_cap": 6000,
        "safe_margin": 8,
        "phases": [0, 1, 2, 3],
        "safe_uptake_orders": [2, 3, 4, 5, 6, 7, 8],
        "repair_orders": [4, 5, 6, 7],
        "repair_horizon": 300,
        "all_anchor_orders": [4],
        "all_anchor_count_per_species": 20,
        "readout_orders": [5, 6],
        "growth_chain_rounds": 8,
    },
    "construct": {
        "ring_n": 24,
        "block_start": 8,
        "radius": 3,
        "states": 4,
        "setpoint_length": 3,
        "injection_resolution_horizon": 30,
        "combined_schedule_T": 240,
        "alternating_schedule_T": 200,
        "prediction_direct_T": 400,
        "prediction_long_T": 2000,
        "ballistic_all_sites_T": 20,
        "ablation_clauses": ["refuse", "repair", "hole_fill", "shedding"],
    },
    "panel": {
        "rule232_ring_n": 16,
        "rule232_horizon": 12,
        "rule232_block_lengths": [1, 2, 3, 4, 8],
        "rule184_ring_n": 12,
        "ring_check_widths": [1, 2, 3, 4, 5, 6, 7, 8],
        "stepper_check_rules": [54, 232, 184, 170, 204, 0, 255],
        "stepper_check_widths": [1, 2, 3, 4, 5],
    },
}

COST_ENCODING: Dict[str, object] = {
    "rule": "bits_for(k) = 0 if k <= 1 else ceil(log2(k)); no combined scalar score",
    "rule54": {
        "local_sensor_bits": 3,
        "organization_readout_bits": 4,
        "actuator_bits": 1,
        "resource_species_bits": 1,
        "anchor_bits": 5,
        "memory_phase_bits": 2,
        "memory_order_bits": 4,
        "clock_bits_endogenous": 0,
        "background_phase_frame_bits": 2,
        "local_table_entries": 8,
    },
    "construct": {
        "raw_local_window_bits": 14,
        "reduced_sensor_alphabet_categories": None,
        "actuator_output_bits": 2,
        "memory_run_length_bits": 2,
        "memory_run_count_bits": 1,
        "clock_bits_endogenous": 0,
        "raw_rule_table_entries": 16384,
        "organization_state_action_entries": 21,
    },
    "panel": {
        "rule232_local_window_bits": 3,
        "rule232_output_bits": 1,
        "rule232_memory_bits": 0,
        "rule232_local_table_entries": 8,
    },
}
