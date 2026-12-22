"""Exact Rule-110 / Rule-54 / Rule-184 background and excitation primitives.

Round-11 lane A4 (`collision-catalog`).  Everything in this module is exact
integer / boolean arithmetic on finite rings; hashes are SHA-256 over
deterministic ASCII serializations.  No floating point, no random sampling
(non-deterministic), no wall-clock dependence.

Canonical conventions (project ``context.md`` / ROUND11_BRIEF):

* ECA rule: ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1`` with ``(l,c,h)`` the
  left, centre and right neighbour bits.
* Ring convention: cell ``i`` is bit ``i`` of an integer; cell ``0`` is
  leftmost; synchronous radius-one update ``x'[i] = f(x[i-1], x[i], x[i+1])``
  with indices modulo ``N``.
* ``shift_s`` on a word/ring: ``shift_s(w)[i] = w[(i - s) mod p]`` (pattern
  moves right by ``s > 0``).  On bit integers the same map is
  ``((x << s) | (x >> (n - s))) & ((1 << n) - 1)``.
* Background cycle: a periodic sequence of spatial words ``B_0, ..., B_{L-1}``
  of minimal spatial period ``p`` with ``F_R(B_t) = B_{(t+1) mod L}``.  For a
  periodic background we use ``B_t[i] = B_{t mod L}[i mod p]``.  A pure-shift
  background additionally satisfies ``F_R(B_0) = shift_s(B_0)`` and
  ``B_t = shift_{s t}(B_0)`` with temporal period ``L = p/gcd(p,s)``.
* Defect: ``D_t = X_t XOR B_t`` on a ring ``N`` with background cycle ``B``.
* Rigid defect (excitation/glider): there are ``q >= 1``, ``e`` with
  ``|e| <= q`` and times ``t0..T-q`` such that ``D_{t+q} = shift_e(D_t)``
  for every checked ``t``, with ``D_t`` non-empty, strictly interior and
  span-bounded.  ``e/q`` is the lab-frame velocity; the ether-frame residue is
  ``(e - s*q) mod p`` for pure-shift backgrounds (for general temporal cycles
  it is recorded as ``None`` and the cycle period ``L`` is used).
* Species signature: minimal ``(q, e)`` plus the canonical cyclic rotation of
  the normalized defect-support cycle (each phase normalized to its smallest
  occupied cell).  Per-phase anchor steps, defect sizes and the set of exact
  placements (alignment pairs ``(phase, anchor_residue mod p)``) that
  reproduce the cycle from time zero on ``B_0`` complete the signature.  No
  species name or Cook glider label is hardcoded.
"""

from __future__ import annotations

import hashlib
from fractions import Fraction
from math import gcd
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

# ---------------------------------------------------------------------------
# Exact ECA primitives
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    """Project ECA truth-table convention."""
    if not 0 <= rule <= 255:
        raise ValueError(f"ECA rule must be 0..255, got {rule}")
    if left not in (0, 1) or center not in (0, 1) or right not in (0, 1):
        raise ValueError("binary CA symbols must be 0 or 1")
    return (rule >> (4 * int(left) + 2 * int(center) + int(right))) & 1


def step_ring(x: int, rule: int, n: int) -> int:
    """One exact radius-one ring update on an ``n``-bit integer."""
    if n <= 0:
        raise ValueError("ring must be non-empty")
    mask = (1 << n) - 1
    if x < 0 or x >> n:
        raise ValueError("row has bits outside the ring")
    left = ((x << 1) & mask) | (x >> (n - 1))
    right = (x >> 1) | ((x & 1) << (n - 1))
    center = x
    if rule == 110:
        return (((~left) & (center | right)) | (left & (center ^ right))) & mask
    if rule == 54:
        return ((left | right) ^ center) & mask
    if rule == 184:
        return ((left & ~center) | (center & right) | (left & right)) & mask
    if rule == 0:
        return 0
    out = 0
    for i in range(n):
        l = (x >> ((i - 1) % n)) & 1
        c = (x >> i) & 1
        h = (x >> ((i + 1) % n)) & 1
        if rule_bit(rule, l, c, h):
            out |= 1 << i
    return out


def shift_int(x: int, shift: int, n: int) -> int:
    """``shift_int(x, s, n)[i] = x[(i - s) mod n]`` on an ``n``-bit ring."""
    if n <= 0:
        raise ValueError("ring must be non-empty")
    shift %= n
    if shift == 0:
        return x
    mask = (1 << n) - 1
    return ((x << shift) | (x >> (n - shift))) & mask


def word_to_int(word: str, n: Optional[int] = None) -> int:
    """Encode a left-to-right bit string (cell 0 first; repeated if ``n``)."""
    if not word:
        raise ValueError("empty word")
    if n is None:
        n = len(word)
    x = 0
    p = len(word)
    for i in range(n):
        ch = word[i % p]
        if ch not in "01":
            raise ValueError(f"invalid bit {ch!r}")
        if ch == "1":
            x |= 1 << i
    return x


def int_to_word(x: int, n: int) -> str:
    if n <= 0:
        raise ValueError("row must be non-empty")
    if x < 0 or x >> n:
        raise ValueError("integer has bits outside the requested width")
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def shift_word(word: str, shift: int) -> str:
    """Cyclic word shift ``shift_word(w, s)[i] = w[(i - s) mod p]``."""
    p = len(word)
    if p == 0:
        raise ValueError("empty word")
    shift %= p
    return "".join(word[(i - shift) % p] for i in range(p))


def first_bit(x: int) -> int:
    if x <= 0:
        raise ValueError("first_bit requires a positive integer")
    return (x & -x).bit_length() - 1


def offsets_from_int(x: int) -> Tuple[int, ...]:
    out: List[int] = []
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


def rotate_word(word: str, shift: int) -> str:
    return shift_word(word, shift)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def hash_rows(rows: Sequence[int], n: int, header: str) -> str:
    """SHA-256 of a canonical row series (fixed-width hex rows)."""
    width = (n + 3) // 4
    body = header + "\n" + "".join(f"{row:0{width}x}\n" for row in rows)
    return sha256_text(body)


# ---------------------------------------------------------------------------
# Background cycle census
# ---------------------------------------------------------------------------


def enumerate_background_cycles(rule: int, p_max: int = 14, L_max: int = 14) -> Dict:
    """Exact enumeration of periodic backgrounds up to declared caps.

    A *background cycle* is a spatial word ``w`` of minimal spatial period
    ``p <= p_max`` that is periodic from ``t = 0`` with minimal temporal period
    ``L <= L_max``: ``F_R^L(w) = w`` and no smaller positive ``L'`` works.
    Cycles are canonicalized under arbitrary spatial rotations and temporal
    origin shifts (lexicographically smallest cycle-word tuple) and
    deduplicated.  ``pure_shift`` records whether ``F_R(w) = shift_s(w)`` for a
    constant integer ``s`` (then ``L = p / gcd(p, s)`` exactly).
    """
    cycles: Dict[Tuple[int, int, Tuple[str, ...]], Dict] = {}
    checked = 0
    pure_shift_checks = 0
    for p in range(1, p_max + 1):
        for x in range(1 << p):
            word = int_to_word(x, p)
            if minimal_spatial_period(word) != p:
                continue
            cur = x
            orbit: List[int] = []
            seen: Dict[int, int] = {}
            for t in range(L_max + 1):
                if cur in seen:
                    pre = seen[cur]
                    if pre == 0:
                        L = t
                        if L <= L_max:
                            words = [int_to_word(s, p) for s in orbit]
                            # canonical orientation over time origin and spatial shift
                            best: Optional[Tuple[str, ...]] = None
                            for i in range(L):
                                for s in range(p):
                                    cand = tuple(
                                        shift_word(words[(i + t) % L], s) for t in range(L)
                                    )
                                    if best is None or cand < best:
                                        best = cand
                            assert best is not None
                            # verify canonical cycle is a cycle
                            for t in range(L):
                                nxt = step_ring(word_to_int(best[t]), rule, p)
                                checked += 1
                                if nxt != word_to_int(best[(t + 1) % L]):
                                    raise RuntimeError("canonical cycle verification failed")
                            key = (p, L, best)
                            if key not in cycles:
                                pure = False
                                shift_s = None
                                if L >= 1:
                                    w0 = best[0]
                                    w1 = best[1 % L]
                                    for s in range(p):
                                        if shift_word(w0, s) == w1 and all(
                                            step_ring(word_to_int(best[t]), rule, p)
                                            == word_to_int(shift_word(best[t], s))
                                            for t in range(L)
                                        ):
                                            pure = True
                                            shift_s = s
                                            break
                                pure_shift_checks += 1
                                cycles[key] = {
                                    "rule": rule,
                                    "p": p,
                                    "L": L,
                                    "words": list(best),
                                    "canonical_word": min(best),
                                    "pure_shift": pure,
                                    "shift_s": shift_s,
                                    "spatial_orbit_size": p // gcd(p, shift_s) if pure and shift_s is not None else None,
                                }
                    break
                seen[cur] = len(orbit)
                orbit.append(cur)
                cur = step_ring(cur, rule, p)
    ordered = sorted(cycles.values(), key=lambda c: (c["p"], c["L"], tuple(c["words"])))
    return {
        "rule": rule,
        "p_max": p_max,
        "L_max": L_max,
        "cycle_count": len(ordered),
        "cycles": ordered,
        "checks": checked,
        "pure_shift_checks": pure_shift_checks,
    }


def select_rule110_background(cycles: Sequence[Dict]) -> Dict:
    """Select the pure-shift background of maximal minimal spatial period.

    Declared selection criterion (no hardcoded word): among pure-shift
    backgrounds with ``s != 0`` choose maximal minimal spatial period ``p``;
    ties broken by ``(L, words)``.  For Rule 110 under ``p_max=14`` this is the
    unique 14-cell ether ``00010011011111`` (``s=10``, ``L=7``), which agrees
    with the Round-9 observation-selected ether (data-only comparison).
    """
    cands = [c for c in cycles if c["pure_shift"] and c["shift_s"] not in (None, 0, c["p"])]
    if not cands:
        raise ValueError("no non-trivial pure-shift background in census")
    max_p = max(c["p"] for c in cands)
    top = [c for c in cands if c["p"] == max_p]
    top.sort(key=lambda c: (c["L"], tuple(c["words"])))
    return top[0]


def select_high_period_cycle(cycles: Sequence[Dict], p_max: int, pure_shift: Optional[bool] = None) -> Dict:
    """Select the maximal-``p``, then maximal-``L`` cycle (lexicographic tie-break)."""
    cands = [c for c in cycles if c["p"] <= p_max]
    if pure_shift is not None:
        cands = [c for c in cands if c["pure_shift"] == pure_shift]
    max_p = max(c["p"] for c in cands)
    cands = [c for c in cands if c["p"] == max_p]
    max_L = max(c["L"] for c in cands)
    cands = [c for c in cands if c["L"] == max_L]
    cands.sort(key=lambda c: tuple(c["words"]))
    return cands[0]


def background_rows(cycle: Dict, n: int, T: int) -> List[int]:
    """Exact background rows ``B_0 .. B_T`` on an ``n``-ring."""
    p = cycle["p"]
    L = cycle["L"]
    words = cycle["words"]
    if n % p != 0:
        raise ValueError("ring size must be a multiple of background spatial period")
    return [word_to_int(words[t % L], n) for t in range(T + 1)]


# ---------------------------------------------------------------------------
# Species discovery and canonical signatures
# ---------------------------------------------------------------------------


def find_rigid_defect(
    D: Sequence[int],
    n: int,
    t0: int,
    T: int,
    q_max: int,
    min_checks: int,
    span_max: int,
) -> Optional[Tuple[int, int]]:
    """Find the smallest ``(q, e)`` with ``D_{t+q} = shift_e(D_t)``."""
    d0 = D[t0]
    if d0 == 0:
        return None
    f0 = first_bit(d0)
    l0 = d0.bit_length() - 1
    if l0 - f0 + 1 > span_max or f0 == 0 or l0 == n - 1:
        return None
    pop0 = d0.bit_count()
    for q in range(1, q_max + 1):
        if T - q + 1 - t0 < min_checks:
            break
        dq = D[t0 + q]
        if dq == 0 or dq.bit_count() != pop0:
            continue
        e = first_bit(dq) - f0
        if abs(e) > q:
            continue
        ok = True
        for t in range(t0, T - q + 1):
            dt = D[t]
            if dt == 0:
                ok = False
                break
            ft = first_bit(dt)
            lt = dt.bit_length() - 1
            if lt - ft + 1 > span_max:
                ok = False
                break
            if shift_int(dt, e, n) != D[t + q]:
                ok = False
                break
        if ok:
            return q, e
    return None


def species_from_trajectory(
    D: Sequence[int], t0: int, q: int, e: int, n: int
) -> Dict:
    """Build the exact canonical species signature from a rigid trajectory."""
    raw_shapes: List[Tuple[int, ...]] = []
    raw_anchors: List[int] = []
    raw_sizes: List[int] = []
    for r in range(q):
        offs = offsets_from_int(D[t0 + r])
        raw_anchors.append(offs[0])
        raw_shapes.append(tuple(o - offs[0] for o in offs))
        raw_sizes.append(len(offs))
    raw_steps: List[int] = []
    for r in range(q):
        if r < q - 1:
            raw_steps.append(raw_anchors[r + 1] - raw_anchors[r])
        else:
            raw_steps.append(raw_anchors[0] + e - raw_anchors[r])
    shape_rots = [tuple(raw_shapes[r:] + raw_shapes[:r]) for r in range(q)]
    step_rots = [tuple(raw_steps[r:] + raw_steps[:r]) for r in range(q)]
    c = min(range(q), key=lambda r: (shape_rots[r], step_rots[r]))
    shapes = shape_rots[c]
    steps = step_rots[c]
    sizes = [raw_sizes[(c + j) % q] for j in range(q)]
    width = max(max(sh) for sh in shapes) + 1
    g = gcd(q, abs(e)) if e != 0 else q
    prim = (q // g, e // g) if e != 0 else (1, 0)
    return {
        "q": q,
        "e": e,
        "reduced_velocity": {"numerator": prim[1], "denominator": prim[0], "string": f"{prim[1]}/{prim[0]}"},
        "shapes": [list(sh) for sh in shapes],
        "steps": list(steps),
        "sizes": sizes,
        "defect_width": width,
        "defect_sizes_by_phase": sizes,
        "canonical_shape_cycle": [list(sh) for sh in shapes],
    }


def _lcg_next(state: int) -> int:
    return (1103515245 * state + 12345) & 0x7FFFFFFF


def lcg_bits(seed: int, length: int) -> int:
    state = seed & 0x7FFFFFFF
    x = 0
    for k in range(length):
        state = _lcg_next(state)
        if (state >> 16) & 1:
            x |= 1 << k
    return x


def _seed_scan(
    rule: int,
    cycle: Dict,
    seeds: Iterable[Tuple[int, int, int]],
    ring_periods: int,
    T: int,
    t0_max: int,
    q_max: int,
    min_checks: int,
    span_max: int,
) -> Tuple[Dict[Tuple, Dict], Dict]:
    p = cycle["p"]
    n = p * ring_periods
    center = n // 2
    if center % p != 0:
        raise ValueError("ring centre must be a multiple of the background period")
    B = background_rows(cycle, n, T)
    base = B[0]
    species: Dict[Tuple, Dict] = {}
    stats = {"seeds_tested": 0, "seeds_accepted": 0, "seeds_empty_at_T": 0, "first_shift_checks": 0}
    for length, offset, bits in seeds:
        pos = center + offset
        block_mask = ((1 << length) - 1) << pos
        bg_block = (base >> pos) & ((1 << length) - 1)
        if bits == bg_block:
            continue
        stats["seeds_tested"] += 1
        init = (base & ~block_mask) | (bits << pos)
        cur = init
        D: List[int] = [init ^ base]
        for t in range(T):
            cur = step_ring(cur, rule, n)
            D.append(cur ^ B[t + 1])
        if D[T] == 0:
            stats["seeds_empty_at_T"] += 1
        hit = None
        for t0 in range(0, t0_max + 1):
            r = find_rigid_defect(D, n, t0, T, q_max, min_checks, span_max)
            if r is not None:
                hit = (t0, r[0], r[1])
                break
        if hit is None:
            continue
        stats["seeds_accepted"] += 1
        t0, q, e = hit
        sp = species_from_trajectory(D, t0, q, e, n)
        key = (q, e, tuple(tuple(sh) for sh in sp["shapes"]))
        if key not in species:
            sp["witness"] = {
                "seed_len": length,
                "seed_offset": offset,
                "seed_bits_int": bits,
                "seed_word": "".join("1" if (bits >> k) & 1 else "0" for k in range(length)),
                "t0": t0,
                "ring_size": n,
                "horizon": T,
            }
            sp["occurrences"] = 0
            species[key] = sp
        species[key]["occurrences"] += 1
    return species, stats


def decompose_species(species_list: Sequence[Dict]) -> Tuple[List[Dict], List[Dict]]:
    """Remove same-velocity composites that are exact unions of smaller species.

    A species ``S`` is decomposable if there exist (not necessarily distinct)
    species ``T, U`` with the same ``q``, ``e`` and per-phase anchor steps and
    strictly smaller widths, and fixed offsets ``d1, d2`` such that at every
    phase the shifted supports of ``T`` and ``U`` are disjoint and their union
    equals the support of ``S``.
    """
    kept: List[Dict] = []
    removed: List[Dict] = []
    for S in species_list:
        witness = None
        for T in species_list:
            if T["q"] != S["q"] or T["e"] != S["e"] or T["steps"] != S["steps"]:
                continue
            if T["defect_width"] >= S["defect_width"]:
                continue
            for U in species_list:
                if U["q"] != S["q"] or U["e"] != S["e"] or U["steps"] != S["steps"]:
                    continue
                if T["defect_width"] + U["defect_width"] > S["defect_width"] + 1:
                    continue
                for d1 in range(S["defect_width"]):
                    for d2 in range(S["defect_width"]):
                        ok = True
                        for r in range(S["q"]):
                            ts = {o + d1 for o in T["shapes"][r]}
                            us = {o + d2 for o in U["shapes"][r]}
                            ss = set(S["shapes"][r])
                            if ts & us or (ts | us) != ss:
                                ok = False
                                break
                        if ok:
                            witness = {
                                "component_a_width": T["defect_width"],
                                "component_b_width": U["defect_width"],
                                "offset_a": d1,
                                "offset_b": d2,
                            }
                            break
                    if witness:
                        break
                if witness:
                    break
            if witness:
                break
        if witness is None:
            kept.append(S)
        else:
            removed.append({"species": S, "decomposition": witness})
    return kept, removed


def find_alignments(
    rule: int,
    cycle: Dict,
    species: Dict,
    align_periods: int = 16,
    align_horizon: Optional[int] = None,
) -> List[Dict]:
    """Exact finite test of every ``(phase, anchor_residue)`` placement.

    A placement is valid iff starting from the species shape at that phase and
    that anchor residue on ``B_0`` reproduces the whole species cycle exactly
    for ``align_horizon`` time steps.  This is a bounded exact certificate; the
    horizon is recorded in the result.
    """
    p = cycle["p"]
    n = max(p * align_periods, 160)
    if n % p != 0:
        n += p - (n % p)
    q = species["q"]
    if align_horizon is None:
        align_horizon = max(2 * q + 2 * cycle["L"] + 10, 30)
    B = background_rows(cycle, n, align_horizon)
    base = B[0]
    center = (n // 2 // p) * p
    shapes = species["shapes"]
    steps = species["steps"]
    out: List[Dict] = []
    for phase0 in range(q):
        for a0 in range(p):
            anchor = center + a0
            shape = shapes[phase0]
            D0 = 0
            for o in shape:
                D0 |= 1 << ((anchor + o) % n)
            cur = base ^ D0
            ok = True
            for t in range(align_horizon + 1):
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
                if t < align_horizon:
                    cur = step_ring(cur, rule, n)
            if ok:
                out.append({"phase": phase0, "anchor_residue": a0})
    return out


def attach_alignments(rule: int, cycle: Dict, species_list: List[Dict]) -> None:
    for sp in species_list:
        alignments = find_alignments(rule, cycle, sp)
        if not alignments:
            raise ValueError(f"species q={sp['q']} e={sp['e']} has no valid alignment")
        sp["alignments"] = alignments
        sp["alignment_count"] = len(alignments)


def discover_rule110_species(cycle: Dict, caps: Dict) -> Dict:
    """Bounded two-stage species discovery from Rule 110 seeds."""
    p = cycle["p"]
    # Stage A: exhaustive small seeds
    small_seeds: List[Tuple[int, int, int]] = []
    for length in range(1, caps["small_seed_len_max"] + 1):
        for off in range(p):
            for bits in range(1 << length):
                small_seeds.append((length, off, bits))
    small_map, small_stats = _seed_scan(
        rule=110,
        cycle=cycle,
        seeds=small_seeds,
        ring_periods=caps["small_ring_periods"],
        T=caps["small_horizon"],
        t0_max=caps["small_t0_max"],
        q_max=caps["small_q_max"],
        min_checks=caps["small_min_checks"],
        span_max=caps["small_span_max"],
    )
    small_list = list(small_map.values())
    # Stage B: deterministic LCG wider-seed scan for new reduced velocities
    lcg_seeds: List[Tuple[int, int, int]] = []
    for trial in range(caps["lcg_trials"]):
        r1 = _lcg_next((caps["lcg_seed"] + trial * caps["lcg_stride"]) & 0x7FFFFFFF)
        length = 1 + (r1 % caps["lcg_max_seed_len"])
        off = (r1 >> 8) % p
        bits = lcg_bits(caps["lcg_bits_seed"] + trial, length)
        lcg_seeds.append((length, off, bits))
    scan_map, scan_stats = _seed_scan(
        rule=110,
        cycle=cycle,
        seeds=lcg_seeds,
        ring_periods=caps["scan_ring_periods"],
        T=caps["scan_horizon"],
        t0_max=caps["scan_t0_max"],
        q_max=caps["scan_q_max"],
        min_checks=caps["scan_min_checks"],
        span_max=caps["scan_span_max"],
    )
    # reduced velocity key
    def prim_key(sp):
        return (sp["reduced_velocity"]["numerator"], sp["reduced_velocity"]["denominator"])

    seen_prim = {prim_key(sp) for sp in small_list}
    extra_by_prim: Dict[Tuple[int, int], Dict] = {}
    for sp in scan_map.values():
        key = prim_key(sp)
        if key in seen_prim:
            continue
        sort_key = (
            sp["defect_width"],
            sp["q"],
            sum(sp["sizes"]),
            tuple(tuple(sh) for sh in sp["shapes"]),
            sp["witness"]["seed_len"],
            sp["witness"]["seed_offset"],
            sp["witness"]["seed_bits_int"],
        )
        if key not in extra_by_prim or sort_key < extra_by_prim[key][0]:
            extra_by_prim[key] = (sort_key, sp)
    extra_list = [v[1] for v in extra_by_prim.values()]
    all_sp = small_list + extra_list
    kept, removed = decompose_species(all_sp)
    # deterministic species identifiers by (vel, width, q, shapes)
    kept.sort(
        key=lambda s: (
            Fraction(s["reduced_velocity"]["numerator"], s["reduced_velocity"]["denominator"]),
            s["defect_width"],
            s["q"],
            tuple(tuple(sh) for sh in s["shapes"]),
        )
    )
    for i, sp in enumerate(kept):
        sp["species_id"] = f"R110-S{i + 1:02d}"
    attach_alignments(110, cycle, kept)
    return {
        "species": kept,
        "decomposable_species_removed": removed,
        "stage_small": small_stats,
        "stage_scan": scan_stats,
        "stage_small_species_count": len(small_list),
        "stage_new_velocity_count": len(extra_list),
        "species_count": len(kept),
    }


def discover_species_on_cycle(
    rule: int,
    cycle: Dict,
    seed_len_max: int,
    ring_periods: int,
    T: int,
    t0_max: int,
    q_max: int,
    min_checks: int,
    span_max: int,
    id_prefix: str,
) -> Dict:
    """Generic single-stage exhaustive seed discovery (used for Rules 54/184)."""
    p = cycle["p"]
    seeds: List[Tuple[int, int, int]] = []
    for length in range(1, seed_len_max + 1):
        for off in range(p):
            for bits in range(1 << length):
                seeds.append((length, off, bits))
    sp_map, stats = _seed_scan(
        rule=rule,
        cycle=cycle,
        seeds=seeds,
        ring_periods=ring_periods,
        T=T,
        t0_max=t0_max,
        q_max=q_max,
        min_checks=min_checks,
        span_max=span_max,
    )
    all_sp = list(sp_map.values())
    kept, removed = decompose_species(all_sp)
    kept.sort(
        key=lambda s: (
            Fraction(s["reduced_velocity"]["numerator"], s["reduced_velocity"]["denominator"]),
            s["defect_width"],
            s["q"],
            tuple(tuple(sh) for sh in s["shapes"]),
        )
    )
    for i, sp in enumerate(kept):
        sp["species_id"] = f"{id_prefix}-S{i + 1:02d}"
    attach_alignments(rule, cycle, kept)
    return {
        "species": kept,
        "decomposable_species_removed": removed,
        "scan": stats,
        "species_count": len(kept),
    }
