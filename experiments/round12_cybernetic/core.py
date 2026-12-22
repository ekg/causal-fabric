"""Exact ECA / background / species primitives for the Round-12 cybernetic lane.

All arithmetic is exact Boolean / integer / rational (``fractions.Fraction``).
No floating point, no randomness, no wall-clock dependence anywhere in this lane.

Canonical conventions (ROUND12_BRIEF.md Section 1):
- ECA rule bit: ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1``.
- Ring: cell ``i`` is bit ``i`` of an integer, cell 0 leftmost, neighbours
  ``i-1, i+1 mod N``.
- Shift: ``shift_s(w)[i] = w[(i-s) mod N]`` (a pattern moves right for s > 0).
- Pure-shift background: minimal-period word ``w`` with ``F_R(w) = shift_s(w)``;
  temporal period ``L = p/gcd(p,s)`` (``L = 1`` when ``s = 0``) and phase
  formula ``F_R^t(w)[i] = w[(i - s*t) mod p]``.
- Defect: ``D_t = X_t XOR B_t``; comoving defect ``E_t = shift_{-s*t}(D_t)``.
- Species: canonical representative of a periodic localized defect trajectory
  ``D_{t+q} = shift_d(D_t)`` with minimal window width ``<= span_max``.
  Equivalence quotients out temporal phase shift, background-orbit phase and
  spatial translation by multiples of the background period ``p``.  Spatial
  translations by a non-multiple of ``p`` see a different local background word
  and are NOT identified.  Reflection is never quotiented in this lane.
"""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from math import gcd
from typing import Dict, List, Optional, Sequence, Tuple

# ---------------------------------------------------------------------------
# Declared panel and caps (lane-local; every result is bounded by these)
# ---------------------------------------------------------------------------

PANEL: Tuple[int, ...] = (110, 54, 184, 30, 45, 22, 90, 0, 255)
EXTRA_WITNESS_RULES: Tuple[int, ...] = (204,)

CAPS: Dict[str, object] = {
    "panel": list(PANEL),
    "extra_witness_rules": list(EXTRA_WITNESS_RULES),
    # exact background census
    "p_max": 14,
    # initial species discovery
    "backgrounds_scan_max": 8,
    "ring_width_min": 96,
    "horizon": 28,
    "seed_len_max": 4,
    "q_max": 8,
    "d_max": 4,
    "span_max": 14,
    "min_rigid_checks": 8,
    # iterative closure Phi
    "max_rounds": 3,
    "max_species": 8,
    # pair collision probes
    "collision_horizon": 64,
    "collision_ring_width_min": 256,
    "collision_separation": 20,
    "component_gap": 4,
    "max_outgoing_components": 4,
    "tail_len": 8,
    # contact-algebra (sufficiency) probes
    "contact_offset_max": 8,
    "contact_ring_width_min": 128,
    "contact_horizon": 40,
    "contact_settle": 4,
    # event-driven simulation holdout for the sufficiency check
    "sim_ring_width_min": 160,
    "sim_horizon": 40,
}


# ---------------------------------------------------------------------------
# Rule and exact simulators
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, centre: int, right: int) -> int:
    """``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1``."""

    return (rule >> (4 * left + 2 * centre + right)) & 1


def rule_table(rule: int) -> List[int]:
    """Truth table in canonical index order ``4*l + 2*c + h``."""

    return [rule_bit(rule, l, c, h) for l in (0, 1) for c in (0, 1) for h in (0, 1)]


def reflected_rule(rule: int) -> int:
    """Rule with left/right exchanged."""

    out = 0
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                if rule_bit(rule, l, c, h):
                    out |= 1 << (4 * h + 2 * c + l)
    return out


def reflection_symmetric(rule: int) -> bool:
    """True iff ``reflected_rule(rule) == rule``."""

    return reflected_rule(rule) == rule


def ring_step(x: int, rule: int, n: int) -> int:
    """One synchronous radius-one step of rule ``rule`` on an ``n``-ring."""

    mask = (1 << n) - 1
    left = ((x << 1) & mask) | (x >> (n - 1))
    right = (x >> 1) | ((x & 1) << (n - 1))
    out = 0
    for idx in range(8):
        if not ((rule >> idx) & 1):
            continue
        l_bit = (idx >> 2) & 1
        c_bit = (idx >> 1) & 1
        h_bit = idx & 1
        m = mask
        m &= left if l_bit else (~left & mask)
        m &= x if c_bit else (~x & mask)
        m &= right if h_bit else (~right & mask)
        out |= m
    return out


def tuple_step(row: Sequence[int], rule: int) -> List[int]:
    """Independent tuple implementation of the same ring step."""

    n = len(row)
    return [
        rule_bit(rule, row[(i - 1) % n], row[i], row[(i + 1) % n])
        for i in range(n)
    ]


def tuple_sim(row: Sequence[int], rule: int, steps: int) -> List[List[int]]:
    rows = [list(row)]
    for _ in range(steps):
        rows.append(tuple_step(rows[-1], rule))
    return rows


def row_to_int(row: Sequence[int]) -> int:
    return sum((1 << i) for i, b in enumerate(row) if b)


def int_to_row(x: int, n: int) -> List[int]:
    return [(x >> i) & 1 for i in range(n)]


def shift(x: int, s: int, n: int) -> int:
    """``shift_s(w)[i] = w[(i-s) mod n]`` on an ``n``-bit word."""

    mask = (1 << n) - 1
    s %= n
    x &= mask
    if s == 0:
        return x
    return ((x << s) | (x >> (n - s))) & mask


def word_to_int(word: str) -> int:
    return sum((1 << i) for i, ch in enumerate(word) if ch == "1")


def int_to_word(x: int, n: int) -> str:
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def support_positions(x: int) -> List[int]:
    out: List[int] = []
    while x:
        lsb = x & -x
        out.append(lsb.bit_length() - 1)
        x ^= lsb
    return out


# ---------------------------------------------------------------------------
# Backgrounds
# ---------------------------------------------------------------------------


def minimal_period(x: int, p: int) -> int:
    for d in range(1, p + 1):
        if p % d:
            continue
        if all(((x >> i) & 1) == ((x >> (i % d)) & 1) for i in range(p)):
            return d
    return p


def canonical_rotation(word: str) -> str:
    p = len(word)
    return min(word[i:] + word[:i] for i in range(p))


def census_backgrounds(rule: int, p_max: int) -> Dict[str, object]:
    """Exact pure-shift background orbit census for ``1 <= p <= p_max``.

    A candidate is a minimal-period word ``w`` with ``F_R(w) = shift_s(w)`` for
    a unique ``s``; the phase formula ``F_R^t(w) = shift_{s t}(w)`` and the
    temporal period ``L = p/gcd(p,s)`` are verified exactly for every candidate.
    Orbits are deduplicated by the lexicographically minimal rotation; ``s`` is
    invariant under rotation.
    """

    orbits: Dict[Tuple[int, str], Dict[str, object]] = {}
    tested = 0
    phase_checks = 0
    failures = 0
    for p in range(1, p_max + 1):
        for x in range(1 << p):
            if minimal_period(x, p) != p:
                continue
            tested += 1
            y = ring_step(x, rule, p)
            s_found = None
            for s in range(p):
                if shift(x, s, p) == y:
                    s_found = s
                    break
            if s_found is None:
                continue
            word = int_to_word(x, p)
            cw = canonical_rotation(word)
            key = (p, cw)
            if key in orbits:
                continue
            cw_int = word_to_int(cw)
            s = s_found
            temporal_period = p // gcd(p, s) if s else 1
            cur = cw_int
            ok = True
            for t in range(temporal_period):
                phase_checks += 1
                if cur != shift(cw_int, (s * t) % p, p):
                    ok = False
                    break
                cur = ring_step(cur, rule, p)
            phase_checks += 1
            if cur != cw_int:
                ok = False
            if not ok:
                failures += 1
                continue
            orbits[key] = {
                "word": cw,
                "p": p,
                "s": s,
                "signed_s": s if 2 * s <= p else s - p,
                "temporal_period": temporal_period,
                "kind": "fixed_point" if s == 0 else "shift_background",
                "word_sha256": hashlib.sha256(cw.encode()).hexdigest(),
            }
    candidates = [orbits[k] for k in sorted(orbits)]
    return {
        "rule": rule,
        "p_max": p_max,
        "minimal_words_tested": tested,
        "candidate_orbits": len(candidates),
        "phase_checks": phase_checks,
        "failures": failures,
        "candidates": candidates,
    }


def tile_background(word: str, n: int) -> int:
    p = len(word)
    if n % p:
        raise ValueError("ring width must be a multiple of the background period")
    return word_to_int(word * (n // p))


def background_rows(word: str, p: int, s: int, n: int, steps: int) -> List[int]:
    base = tile_background(word, n)
    return [shift(base, (s * t) % p, n) for t in range(steps + 1)]


# ---------------------------------------------------------------------------
# Support geometry
# ---------------------------------------------------------------------------


def minimal_arc(positions: Sequence[int], n: int) -> Optional[Tuple[int, int, List[int]]]:
    """Minimal cyclic arc ``(span, start, unwrapped_positions)``; ties by start."""

    if not positions:
        return None
    pts = sorted(positions)
    k = len(pts)
    best: Optional[Tuple[int, int, List[int]]] = None
    for i in range(k):
        rot = sorted(pts[i:] + [q + n for q in pts[:i]])
        span = rot[-1] - rot[0] + 1
        if best is None or (span, rot[0]) < (best[0], best[1]):
            best = (span, rot[0], rot)
    return best


def find_rigid_cycle(
    d_rows: Sequence[int],
    n: int,
    q_max: int,
    d_max: int,
    span_max: int,
    min_checks: int,
    steps: int,
) -> Optional[Tuple[int, int, int]]:
    """Lexicographically first exact rigid cycle ``(t0, q, d)``.

    Requires ``D_{t+q} = shift_d(D_t)`` for ``min_checks`` consecutive times
    from ``t0`` with non-empty localized defects of cyclic span ``<= span_max``.
    Candidate order: ``t0``, then ``q``, then ``d`` by ``(|d|, d)``.
    """

    arcs: List[Optional[Tuple[int, int, List[int]]]] = [
        minimal_arc(support_positions(v), n) if v else None for v in d_rows
    ]
    d_order = sorted(range(-d_max, d_max + 1), key=lambda v: (abs(v), v))
    for t0 in range(0, steps - min_checks + 1):
        for q in range(1, q_max + 1):
            if t0 + min_checks + q > steps + 1:
                continue
            for d in d_order:
                ok = True
                for t in range(t0, t0 + min_checks):
                    if d_rows[t] == 0 or d_rows[t + q] == 0:
                        ok = False
                        break
                    if shift(d_rows[t], d, n) != d_rows[t + q]:
                        ok = False
                        break
                    a0 = arcs[t]
                    a1 = arcs[t + q]
                    if a0 is None or a1 is None:
                        ok = False
                        break
                    if a0[0] > span_max or a1[0] > span_max:
                        ok = False
                        break
                if ok:
                    return (t0, q, d)
    return None


def fraction_str(num: int, den: int) -> str:
    f = Fraction(num, den)
    return str(f.numerator) if f.denominator == 1 else "%d/%d" % (f.numerator, f.denominator)


def canonical_species(
    d_rows: Sequence[int],
    rule: int,
    bg: Dict[str, object],
    n: int,
    t0: int,
    q: int,
    d: int,
    span_max: int,
) -> Optional[Dict[str, object]]:
    """Canonical representative of a periodic localized defect trajectory.

    Comoving frame ``E_t = shift_{-s t}(D_t)``; phase ``r`` is stored as
    ``(anchor_residue mod p, normalized_shape)``.  Because the comoving residue
    advances by ``d - s q`` per ``q`` steps, the canonical cycle uses the
    extended period ``q_ext = q * p / gcd(p, d - s q)``; the canonical cycle is
    the lexicographically minimal rotation of that extended cycle.  The species
    id is ``R{rule}-{sha256(canonical_key)[:12]}``.
    """

    word = str(bg["word"])
    p = int(bg["p"])
    s = int(bg["s"])
    phases: List[Tuple[int, Tuple[int, ...]]] = []
    for r in range(q):
        d_int = int(d_rows[t0 + r])
        if d_int == 0:
            return None
        e_int = shift(d_int, -(s * (t0 + r)), n)
        arc = minimal_arc(support_positions(e_int), n)
        if arc is None:
            return None
        span, start, unwrapped = arc
        if span > span_max:
            return None
        phases.append((start % p, tuple(v - start for v in unwrapped)))
    ether_raw = d - s * q
    g = gcd(p, ether_raw % p)
    q_ext = q * (p // g)
    extended: List[Tuple[int, Tuple[int, ...]]] = []
    for r in range(q_ext):
        res, shape = phases[r % q]
        extended.append(((res + (r // q) * ether_raw) % p, shape))
    best: Optional[Tuple[Tuple[int, Tuple[int, ...]], ...]] = None
    for k in range(q_ext):
        cyc = tuple(extended[(k + r) % q_ext] for r in range(q_ext))
        if best is None or cyc < best:
            best = cyc
    assert best is not None
    residue0, shape0 = best[0]
    ether_residue = ether_raw % p
    canonical_key = {
        "rule": rule,
        "bg": word,
        "p": p,
        "q": q,
        "q_extended": q_ext,
        "d": d,
        "ether_residue_mod_p": ether_residue,
        "cycle": [[res, list(sh)] for res, sh in best],
    }
    key_json = json.dumps(canonical_key, sort_keys=True, separators=(",", ":"))
    species_sha256 = hashlib.sha256(key_json.encode()).hexdigest()
    return {
        "id": "R%d-%s" % (rule, species_sha256[:12]),
        "species_sha256": species_sha256,
        "canonical_key_json": key_json,
        "rule": rule,
        "bg": word,
        "p": p,
        "s": s,
        "q": q,
        "q_extended": q_ext,
        "d": d,
        "ether_residue_mod_p": ether_residue,
        "velocity_lab": fraction_str(d, q),
        "velocity_ether_frame": fraction_str(ether_raw, q),
        "width": max(sh[-1] for _res, sh in best) + 1,
        "cycle": [[res, list(sh)] for res, sh in best],
        "patch0": list(shape0),
        "residue0": residue0,
        "phase_locked": ether_residue == 0,
    }


def instantiate_patch(
    patch: Sequence[int], residue: int, target: int, p: int, n: int
) -> Tuple[int, int]:
    """Place ``patch`` with anchor ``anchor % p == residue`` near ``target``.

    Returns ``(bitmask, anchor)`` with ``anchor`` the smallest integer
    ``>= target`` satisfying ``anchor % p == residue``.
    """

    anchor = target + ((residue - target) % p)
    mask = 0
    for off in patch:
        bit = (anchor + off) % n
        if (mask >> bit) & 1:
            raise ValueError("patch has duplicate cells")
        mask |= 1 << bit
    return mask, anchor


# ---------------------------------------------------------------------------
# Exact rational nullspace
# ---------------------------------------------------------------------------


def rational_nullspace(matrix: Sequence[Sequence[int]], ncols: int) -> Dict[str, object]:
    """Exact rational nullspace by RREF over ``Fraction``."""

    rows = [[Fraction(int(v)) for v in row] for row in matrix]
    nrows = len(rows)
    pivot_cols: List[int] = []
    r = 0
    for c in range(ncols):
        pivot = None
        for i in range(r, nrows):
            if rows[i][c] != 0:
                pivot = i
                break
        if pivot is None:
            continue
        rows[r], rows[pivot] = rows[pivot], rows[r]
        pv = rows[r][c]
        rows[r] = [v / pv for v in rows[r]]
        for i in range(nrows):
            if i != r and rows[i][c] != 0:
                factor = rows[i][c]
                rows[i] = [rows[i][j] - factor * rows[r][j] for j in range(ncols)]
        pivot_cols.append(c)
        r += 1
        if r == nrows:
            break
    free_cols = [c for c in range(ncols) if c not in pivot_cols]
    basis: List[List[str]] = []
    for f in free_cols:
        vec = [Fraction(0)] * ncols
        vec[f] = Fraction(1)
        for i, pc in enumerate(pivot_cols):
            vec[pc] = -rows[i][f]
        basis.append(
            [
                str(v.numerator) if v.denominator == 1 else "%d/%d" % (v.numerator, v.denominator)
                for v in vec
            ]
        )
    return {
        "n_rows": nrows,
        "n_cols": ncols,
        "rank": len(pivot_cols),
        "dimension": len(free_cols),
        "basis": basis,
    }


def sha256_json(obj: object) -> str:
    payload = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()


def sha256_file(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()
