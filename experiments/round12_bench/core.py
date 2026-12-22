"""Exact ECA/background/species primitives for the Round-12 bench lane.

All arithmetic is exact integer / Boolean / rational (``fractions.Fraction``).
No floating point is used anywhere in this lane.

Canonical conventions (carried from ROUND12_BRIEF.md):
- ECA rule bit formula: ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1``.
- Ring: cell ``i`` is bit ``i``; cell 0 is leftmost; neighbours are
  ``i-1, i+1 mod N``.
- Shift: ``shift_s(w)[i] = w[(i-s) mod n]`` (pattern moves right for s > 0).
- Pure-shift background: minimal-period word ``w`` with ``F_R(w) = shift_s(w)``;
  temporal period ``L = p / gcd(p, s)`` (``L = 1`` when ``s = 0``).
- Background trajectory on a ring: ``B_t = shift_{s*t}(B_0)``;
  ``F_R^t(w)[i] = w[(i - s*t) mod p]``.
- Defect: ``D_t = X_t XOR B_t``.  Species canonicalization uses the comoving
  defect ``E_t = shift_{-s*t}(D_t)`` so that temporal phase shifts act as pure
  cyclic rotations, and spatial translations by multiples of the background
  period ``p`` are exact symmetries (a defect patch translated by a non-multiple
  of ``p`` sees a different local background and is NOT identified).
"""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from math import gcd
from typing import Dict, List, Optional, Sequence, Tuple

PANEL: Tuple[int, ...] = (110, 54, 184, 30, 45, 22, 90, 0, 255)

CAPS: Dict[str, object] = {
    "panel": list(PANEL),
    # exact background census
    "p_max": 14,
    # initial object discovery
    "backgrounds_scan_max": 8,
    "ring_width_min": 96,
    "horizon": 28,
    "seed_len_max": 4,
    "q_max": 8,
    "d_max": 4,
    "span_max": 14,
    "min_rigid_checks": 8,
    # iterative closure
    "max_rounds": 3,
    "max_species": 8,
    # collision probes
    "collision_horizon": 64,
    "collision_ring_width_min": 256,
    "collision_separation": 20,
    "component_gap": 4,
    "max_outgoing_components": 4,
    "tail_len": 8,
    # block transducers
    "transducer_q_max": 3,
    "transducer_w_max": 8,
    "transducer_entries_max": 8192,
}


# ---------------------------------------------------------------------------
# Rule and exact simulators
# ---------------------------------------------------------------------------


def rule_output(rule: int, l: int, c: int, h: int) -> int:
    """Return ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1``."""

    return (rule >> (4 * l + 2 * c + h)) & 1


def rule_table(rule: int) -> List[int]:
    """Truth table in the canonical index order ``4*l + 2*c + h``."""

    return [rule_output(rule, l, c, h) for l in (0, 1) for c in (0, 1) for h in (0, 1)]


def rule_reflection_symmetric(rule: int) -> bool:
    """True iff the rule is invariant under left/right (l <-> h) reflection."""

    return all(
        rule_output(rule, l, c, h) == rule_output(rule, h, c, l)
        for l in (0, 1)
        for c in (0, 1)
        for h in (0, 1)
    )


def ring_step_int(x: int, rule: int, n: int) -> int:
    """One synchronous radius-one step on a ring of ``n`` cells."""

    mask = (1 << n) - 1
    left = ((x << 1) & mask) | (x >> (n - 1))
    right = (x >> 1) | ((x & 1) << (n - 1))
    center = x
    out = 0
    for idx in range(8):
        if not ((rule >> idx) & 1):
            continue
        l = (idx >> 2) & 1
        c = (idx >> 1) & 1
        h = idx & 1
        m = mask
        m &= left if l else (~left & mask)
        m &= center if c else (~center & mask)
        m &= right if h else (~right & mask)
        out |= m
    return out


def shift_int(x: int, s: int, n: int) -> int:
    """``shift_s(w)[i] = w[(i-s) mod n]`` on an ``n``-bit word."""

    mask = (1 << n) - 1
    s %= n
    x &= mask
    if s == 0:
        return x
    return ((x << s) | (x >> (n - s))) & mask


def word_to_int(word: str) -> int:
    """Bit ``i`` of the result is character ``i`` of ``word`` (cell 0 leftmost)."""

    return sum((1 << i) for i, ch in enumerate(word) if ch == "1")


def int_to_word(x: int, n: int) -> str:
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def tuple_ring_step(row: Sequence[int], rule: int) -> List[int]:
    """Independent tuple-based ring step (literal rule bit formula)."""

    n = len(row)
    return [
        rule_output(rule, row[(i - 1) % n], row[i], row[(i + 1) % n])
        for i in range(n)
    ]


def tuple_ring_sim(row: Sequence[int], rule: int, steps: int) -> List[List[int]]:
    rows = [list(row)]
    for _ in range(steps):
        rows.append(tuple_ring_step(rows[-1], rule))
    return rows


def tuple_ring_to_int(row: Sequence[int]) -> int:
    return sum((1 << i) for i, b in enumerate(row) if b)


def padded_line_evolve_int(row_int: int, rule: int, length: int, steps: int) -> int:
    """Evolve a finite row of ``length`` cells with zero padding for ``steps``."""

    x = row_int & ((1 << length) - 1)
    for _ in range(steps):
        out = 0
        for i in range(length):
            l = (x >> (i - 1)) & 1 if i > 0 else 0
            c = (x >> i) & 1
            h = (x >> (i + 1)) & 1 if i + 1 < length else 0
            out |= rule_output(rule, l, c, h) << i
        x = out
    return x


# ---------------------------------------------------------------------------
# Backgrounds
# ---------------------------------------------------------------------------


def minimal_period_bits(x: int, p: int) -> int:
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
    """Exact pure-shift background orbit census for periods ``1 <= p <= p_max``.

    Minimal-period words are enumerated and verified against
    ``F_R(w) = shift_s(w)`` and the phase formula ``F_R^t(w) = shift_{s*t}(w)``.
    Backgrounds are deduplicated by the lexicographically minimal spatial
    rotation (the canonical background word); the shift ``s`` is invariant under
    spatial rotation.
    """

    orbits: Dict[Tuple[int, str], Dict[str, object]] = {}
    minimal_words_tested = 0
    phase_checks = 0
    failures = 0
    for p in range(1, p_max + 1):
        for x in range(1 << p):
            if minimal_period_bits(x, p) != p:
                continue
            minimal_words_tested += 1
            word = int_to_word(x, p)
            y = ring_step_int(x, rule, p)
            found_s: Optional[int] = None
            for s in range(p):
                if shift_int(x, s, p) == y:
                    found_s = s
                    break
            if found_s is None:
                continue
            cw = canonical_rotation(word)
            key = (p, cw)
            if key in orbits:
                continue
            cw_int = word_to_int(cw)
            s = found_s
            # exact verification of the phase formula for the canonical word
            temporal_period = p // gcd(p, s) if s else 1
            cur = cw_int
            ok = True
            for t in range(temporal_period):
                expected = shift_int(cw_int, (s * t) % p, p)
                phase_checks += 1
                if cur != expected:
                    ok = False
                    break
                cur = ring_step_int(cur, rule, p)
            phase_checks += 1
            if cur != cw_int:
                ok = False
            if not ok:
                failures += 1
                continue
            signed_s = s if 2 * s <= p else s - p
            orbits[key] = {
                "word": cw,
                "p": p,
                "s": s,
                "signed_s": signed_s,
                "kind": "fixed_point" if s == 0 else "shift_background",
                "temporal_period": temporal_period,
                "word_sha256": hashlib.sha256(cw.encode()).hexdigest(),
            }
    candidates = [orbits[k] for k in sorted(orbits)]
    return {
        "rule": rule,
        "p_max": p_max,
        "minimal_words_tested": minimal_words_tested,
        "candidate_orbits": len(candidates),
        "phase_checks": phase_checks,
        "failures": failures,
        "candidates": candidates,
    }


def make_background_word_int(word: str, n: int) -> int:
    p = len(word)
    if n % p:
        raise ValueError("ring width must be a multiple of background period")
    return word_to_int(word * (n // p))


def background_rows_int(word: str, p: int, s: int, n: int, steps: int) -> List[int]:
    base = make_background_word_int(word, n)
    return [shift_int(base, (s * t) % p, n) for t in range(steps + 1)]


# ---------------------------------------------------------------------------
# Support geometry and periodicity
# ---------------------------------------------------------------------------


def support_positions(x: int) -> List[int]:
    positions: List[int] = []
    while x:
        lsb = x & -x
        positions.append(lsb.bit_length() - 1)
        x ^= lsb
    return positions


def minimal_arc(positions: Sequence[int], n: int) -> Optional[Tuple[int, int, List[int]]]:
    """Minimal cyclic arc containing ``positions``: ``(span, start, unwrapped)``.

    Tie-break is the lexicographically smallest pair ``(span, start)``.  For an
    empty support returns ``None``.
    """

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


def find_periodicity(
    d_rows: Sequence[int],
    n: int,
    q_max: int,
    d_max: int,
    span_max: int,
    min_checks: int,
    steps: int,
) -> Optional[Tuple[int, int, int]]:
    """Find the lexicographically first rigid periodicity ``(t0, q, d)``.

    Requires ``D_{t+q} = shift_d(D_t)`` for ``min_checks`` consecutive times
    from ``t0``, nonempty localized defects with cyclic span ``<= span_max``.
    Candidate order is ``t0`` increasing, ``q`` increasing, then ``d`` by
    ``(|d|, d)``; all arithmetic is exact on ring integers.
    """

    support = []
    for d_int in d_rows:
        if d_int == 0:
            support.append(None)
        else:
            pos = support_positions(d_int)
            support.append(minimal_arc(pos, n))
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
                    if shift_int(d_rows[t], d, n) != d_rows[t + q]:
                        ok = False
                        break
                    if support[t][0] > span_max or support[t + q][0] > span_max:
                        ok = False
                        break
                if ok:
                    return (t0, q, d)
    return None


def canonical_species_from_trajectory(
    d_rows: Sequence[int],
    rule: int,
    bg: Dict[str, object],
    n: int,
    t0: int,
    q: int,
    d: int,
    span_max: int,
) -> Optional[Dict[str, object]]:
    """Canonicalize a periodic localized defect trajectory in the comoving frame.

    ``E_t = shift_{-s*t}(D_t)``.  Each phase ``r = 0..q-1`` is represented by
    ``(anchor_residue_mod_p, shape)`` where ``shape`` is the normalized minimal
    arc of ``E_{t0+r}``.  The canonical cycle is the lexicographically minimal
    cyclic rotation of this phase tuple.  Temporal phase shifts rotate the
    cycle; spatial translations by multiples of ``p`` leave residues and shapes
    unchanged.
    """

    word = str(bg["word"])
    p = int(bg["p"])
    s = int(bg["s"])
    phases: List[Tuple[int, Tuple[int, ...]]] = []
    for r in range(q):
        t = t0 + r
        d_int = d_rows[t]
        if d_int == 0:
            return None
        e_int = shift_int(d_int, -(s * t), n)
        pos = support_positions(e_int)
        arc = minimal_arc(pos, n)
        if arc is None:
            return None
        span, start, unwrapped = arc
        if span > span_max:
            return None
        shape = tuple(x - start for x in unwrapped)
        phases.append((start % p, shape))
    ether_residue_raw = d - s * q
    g = gcd(p, ether_residue_raw % p)
    extended_period = q * (p // g)
    extended: List[Tuple[int, Tuple[int, ...]]] = []
    for r in range(extended_period):
        base_res, base_shape = phases[r % q]
        extended.append(((base_res + (r // q) * ether_residue_raw) % p, base_shape))
    best: Optional[Tuple[Tuple[int, Tuple[int, ...]], ...]] = None
    for k in range(extended_period):
        cyc = tuple(extended[(k + r) % extended_period] for r in range(extended_period))
        if best is None or cyc < best:
            best = cyc
    assert best is not None
    residue0, shape0 = best[0]
    ether_residue = ether_residue_raw % p
    canonical_key = {
        "rule": rule,
        "bg": word,
        "p": p,
        "q": q,
        "q_extended": extended_period,
        "d": d,
        "ether_residue_mod_p": ether_residue,
        "cycle": [[res, list(sh)] for res, sh in best],
    }
    key_json = json.dumps(canonical_key, sort_keys=True, separators=(",", ":"))
    species_sha256 = hashlib.sha256(key_json.encode()).hexdigest()
    sid = "R%d-%s" % (rule, species_sha256[:12])
    width = max(sh[-1] for _res, sh in best) + 1
    return {
        "id": sid,
        "species_sha256": species_sha256,
        "canonical_key_json": key_json,
        "rule": rule,
        "bg": word,
        "p": p,
        "s": s,
        "q": q,
        "q_extended": extended_period,
        "d": d,
        "ether_residue_mod_p": ether_residue,
        "velocity_lab": _fraction_str(d, q),
        "velocity_ether_frame": _fraction_str(ether_residue_raw, q),
        "width": width,
        "cycle": [[res, list(sh)] for res, sh in best],
        "patch0": list(shape0),
        "residue0": residue0,
        "spacetime_rigid": ether_residue == 0,
    }


def _fraction_str(num: int, den: int) -> str:
    f = Fraction(num, den)
    return str(f.numerator) if f.denominator == 1 else "%d/%d" % (f.numerator, f.denominator)


def instantiate_patch(
    patch: Sequence[int],
    residue: int,
    pos_target: int,
    p: int,
    n: int,
) -> Tuple[int, int]:
    """Place a defect patch so its anchor has the required background residue.

    Returns ``(bitmask, anchor)`` where ``anchor % p == residue`` and the anchor
    is selected in ``[pos_target, pos_target + p - 1]``.
    """

    anchor = pos_target + ((residue - pos_target) % p)
    mask = 0
    for off in patch:
        bit = (anchor + off) % n
        if (mask >> bit) & 1:
            raise ValueError("patch has duplicate cells")
        mask |= 1 << bit
    return mask, anchor


# ---------------------------------------------------------------------------
# Species scan
# ---------------------------------------------------------------------------


def species_sort_key(sp: Dict[str, object]) -> Tuple[object, ...]:
    return (
        int(sp["q"]),
        int(sp["width"]),
        abs(int(sp["d"])),
        int(sp["d"]),
        str(sp["id"]),
    )


def scan_species_for_background(
    rule: int,
    bg: Dict[str, object],
    caps: Dict[str, object],
) -> Tuple[Dict[str, Dict[str, object]], Dict[str, object]]:
    """Deterministic seed scan on one background with all background phases.

    For every seed word of length ``1..seed_len_max`` and every placement
    residue ``0..p-1`` the seed is XORed onto ``B_0``; the trajectory is
    simulated for ``horizon`` steps and checked for rigid periodicity.  Species
    are deduplicated by canonical ID; repeated discoveries increment
    ``occurrences`` and verify patch/residue consistency.
    """

    word = str(bg["word"])
    p = int(bg["p"])
    s = int(bg["s"])
    ring_width_min = int(caps["ring_width_min"])
    horizon = int(caps["horizon"])
    n = p * ((ring_width_min + p - 1) // p)
    b_rows = background_rows_int(word, p, s, n, horizon)
    b0 = b_rows[0]
    center = n // 2 + 1
    found: Dict[str, Dict[str, object]] = {}
    seeds_tested = 0
    seeds_accepted = 0
    patch_consistency_failures = 0
    for length in range(1, int(caps["seed_len_max"]) + 1):
        for bits in range(1, 1 << length):
            for phase in range(p):
                seeds_tested += 1
                x0 = b0 ^ (bits << (center + phase - length // 2))
                x = x0
                d_rows = [x ^ b_rows[0]]
                for t in range(horizon):
                    x = ring_step_int(x, rule, n)
                    d_rows.append(x ^ b_rows[t + 1])
                res = find_periodicity(
                    d_rows,
                    n,
                    int(caps["q_max"]),
                    int(caps["d_max"]),
                    int(caps["span_max"]),
                    int(caps["min_rigid_checks"]),
                    horizon,
                )
                if res is None:
                    continue
                t0, q, d = res
                sp = canonical_species_from_trajectory(
                    d_rows, rule, bg, n, t0, q, d, int(caps["span_max"])
                )
                if sp is None:
                    continue
                seeds_accepted += 1
                sid = str(sp["id"])
                rec = found.get(sid)
                if rec is None:
                    rec = dict(sp)
                    rec["occurrences"] = 1
                    rec["first_hit"] = {
                        "seed_len": length,
                        "seed_bits_int": bits,
                        "phase": phase,
                        "t0": t0,
                    }
                    found[sid] = rec
                else:
                    rec["occurrences"] = int(rec["occurrences"]) + 1
                    if list(rec["patch0"]) != list(sp["patch0"]) or int(rec["residue0"]) != int(sp["residue0"]):
                        patch_consistency_failures += 1
    return found, {
        "ring_width": n,
        "seeds_tested": seeds_tested,
        "seeds_accepted": seeds_accepted,
        "species_unique": len(found),
        "patch_consistency_failures": patch_consistency_failures,
    }


def discover_primary(
    rule: int,
    caps: Dict[str, object],
) -> Dict[str, object]:
    """Census backgrounds and select the deterministic primary background.

    Scan at most ``backgrounds_scan_max`` background orbits in canonical
    ``(p, word)`` order.  The primary background maximizes
    ``(velocity_class_count, species_count, -p)`` with ties broken by smallest
    ``(p, word)``.  A rule with zero species on every scanned background keeps
    the smallest background orbit as its declared primary (``vacuous``).
    """

    census = census_backgrounds(rule, int(caps["p_max"]))
    candidates = list(census["candidates"])
    scan_candidates = candidates[: int(caps["backgrounds_scan_max"])]
    background_scan_rows = []
    best = None
    best_stats: Dict[str, object] = {
        "seeds_tested": 0,
        "seeds_accepted": 0,
        "species_unique": 0,
        "occurrences_total": 0,
        "patch_consistency_failures": 0,
    }
    total_seeds = 0
    total_accepted = 0
    total_pcf = 0
    for bg in scan_candidates:
        found, stats = scan_species_for_background(rule, bg, caps)
        total_seeds += int(stats["seeds_tested"])
        total_accepted += int(stats["seeds_accepted"])
        total_pcf += int(stats["patch_consistency_failures"])
        velocity_classes = sorted({(int(sp["q"]), int(sp["d"])) for sp in found.values()})
        score = (len(velocity_classes), len(found), -int(bg["p"]))
        row = {
            "word": bg["word"],
            "p": bg["p"],
            "s": bg["s"],
            "signed_s": bg["signed_s"],
            "temporal_period": bg["temporal_period"],
            "kind": bg["kind"],
            "velocity_class_count": len(velocity_classes),
            "velocity_classes": [[q, d] for q, d in velocity_classes],
            "species_count": len(found),
            "seeds_tested": stats["seeds_tested"],
            "seeds_accepted": stats["seeds_accepted"],
            "patch_consistency_failures": stats["patch_consistency_failures"],
        }
        background_scan_rows.append(row)
        tie_key = (int(bg["p"]), str(bg["word"]))
        if (
            best is None
            or score > best[0]
            or (score == best[0] and tie_key < best[1])
        ):
            best = (score, tie_key, bg, found)
            best_stats = {
                "seeds_tested": stats["seeds_tested"],
                "seeds_accepted": stats["seeds_accepted"],
                "species_unique": len(found),
                "occurrences_total": sum(int(sp["occurrences"]) for sp in found.values()),
                "patch_consistency_failures": stats["patch_consistency_failures"],
            }
    if best is None:
        # No pure-shift background at all under p_max (possible for some rules).
        primary = None
        species: Dict[str, Dict[str, object]] = {}
    else:
        _, _, primary, species = best
    return {
        "rule": rule,
        "background_census": {
            "p_max": census["p_max"],
            "minimal_words_tested": census["minimal_words_tested"],
            "candidate_orbits": census["candidate_orbits"],
            "phase_checks": census["phase_checks"],
            "failures": census["failures"],
            "backgrounds_scanned": len(scan_candidates),
            "backgrounds_skipped": len(candidates) - len(scan_candidates),
        },
        "background_scan": background_scan_rows,
        "primary_background": primary,
        "species": species,
        "primary_scan": best_stats,
        "scan_totals": {
            "seeds_tested": total_seeds,
            "seeds_accepted": total_accepted,
            "other_background_seeds_accepted": total_accepted
            - int(best_stats["seeds_accepted"]),
            "patch_consistency_failures": total_pcf,
            "occurrences_total": int(best_stats["occurrences_total"]),
        },
    }


# ---------------------------------------------------------------------------
# Exact rational nullspace (table-relative conservation basis)
# ---------------------------------------------------------------------------


def rational_nullspace(
    matrix: Sequence[Sequence[int]], ncols: int
) -> Dict[str, object]:
    """Exact rational nullspace of an integer matrix (RREF over ``Fraction``).

    Returns rank, dimension, and a basis as lists of exact rational strings
    (integers are rendered without denominator).
    """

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
        basis.append([str(v.numerator) if v.denominator == 1 else "%d/%d" % (v.numerator, v.denominator) for v in vec])
    return {
        "n_rows": nrows,
        "n_cols": ncols,
        "rank": len(pivot_cols),
        "dimension": len(free_cols),
        "basis": basis,
    }


# ---------------------------------------------------------------------------
# Block transducer (exact deterministic cost vector)
# ---------------------------------------------------------------------------


def build_block_transducer(
    rule: int, q: int, d: int, w: int, entries_max: int
) -> Optional[Dict[str, object]]:
    """Build the exact block-step transducer for ``(q, d, w)``.

    State = window word of width ``w`` in the sheared frame moving by ``d`` per
    block of ``q`` steps.  Input = ``2q`` exterior causal-cone bits
    (``n_L = max(0, q-d)`` left, ``n_R = max(0, q+d)`` right).  Transition:
    pad the concatenated row, evolve ``q`` steps, crop the shifted window.
    Output readout: edge bits of the state word.  Returns ``None`` when the
    declared entry cap is exceeded.
    """

    n_l = max(0, q - d)
    n_r = max(0, q + d)
    input_bits = n_l + n_r
    if input_bits != 2 * q:
        raise ValueError("causal-cone exterior width must be 2q")
    entries = (1 << w) * (1 << input_bits)
    if entries > entries_max:
        return None
    row_len = w + input_bits
    state_mask = (1 << w) - 1
    transitions = [0] * entries
    rule_evaluations = 0
    min_pos = d - q
    for state in range(1 << w):
        for u in range(1 << input_bits):
            row_int = 0
            for idx in range(row_len):
                pos = min_pos + idx
                if 0 <= pos < w:
                    bit = (state >> pos) & 1
                elif pos < 0:
                    bit = (u >> (pos - min_pos)) & 1
                else:
                    bit = (u >> (n_l + (pos - w))) & 1
                row_int |= bit << idx
            evolved = padded_line_evolve_int(row_int, rule, row_len, q)
            nxt = (evolved >> q) & state_mask
            transitions[(state << input_bits) | u] = nxt
            rule_evaluations += q * row_len
    nstates = 1 << w
    outputs = []
    for state in range(nstates):
        left_bit = state & 1
        right_bit = (state >> (w - 1)) & 1
        outputs.append(left_bit | (right_bit << 1))
    # exact Moore partition refinement
    cls: Dict[int, int] = {}
    for v in sorted(set(outputs)):
        cls[v] = len(cls)
    classes = [cls[outputs[s]] for s in range(nstates)]
    while True:
        sig_to_class: Dict[Tuple[int, ...], int] = {}
        new_classes: List[int] = []
        for s in range(nstates):
            sig = (
                classes[s],
                *(
                    classes[transitions[(s << input_bits) | u]]
                    for u in range(1 << input_bits)
                ),
            )
            if sig not in sig_to_class:
                sig_to_class[sig] = len(sig_to_class)
            new_classes.append(sig_to_class[sig])
        if new_classes == classes:
            break
        classes = new_classes
    qstates = len(set(classes))
    return {
        "q": q,
        "d": d,
        "w": w,
        "n_L": n_l,
        "n_R": n_r,
        "state_count": nstates,
        "state_bits": w,
        "input_bits": input_bits,
        "transition_entries": entries,
        "output_mode": "edge_bits",
        "quotient_states": qstates,
        "quotient_state_bits": (qstates - 1).bit_length(),
        "build_rule_evaluations": rule_evaluations,
        "transitions": transitions,
    }
