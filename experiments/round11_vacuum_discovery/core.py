"""Round-11 lane A1: rule-derived periodic background / ether discovery.

Everything in this module is derived from the elementary CA rule number ``R``
and the declared finite caps; no background word, shift, period or rule-specific
branch is hardcoded.  Only the witness *verification* in ``run_all.py`` names
expected words, strictly post hoc after the discovery output already exists.

Canonical conventions (Round-11 brief / project ``context.md``):

* rule ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1`` for ``l, c, h in {0, 1}``;
* a length-``p`` spatial word stores cell ``i`` in bit ``i`` of an integer and
  cell ``0`` is the leftmost cell; the radius-one update on the periodic ring of
  length ``p`` is ``F_R(x)[i] = f_R(x[i-1], x[i], x[i+1])`` with indices mod ``p``;
* ``shift_s(w)[i] = w[(i - s) mod p]`` (pattern moves right by ``s > 0``);
  ``rotate_int(x, s, p)`` implements exactly this map on bit integers;
* a *periodic background class* is the shift equivalence class of a temporal
  cycle of ``F_R`` on primitive (minimal spatial period ``p``) words;
* the *shift return* of a class is the least ``q >= 1`` for which there is a
  shift ``d`` with ``F_R^q(w) = shift_d(w)``; the temporal period is then
  ``L = q * p / gcd(p, d)`` (``1`` for fixed points).

All arithmetic here is exact integer / boolean arithmetic.  Every search carries
explicit finite caps; bounded results never imply asymptotic claims.
"""

from __future__ import annotations

import hashlib
import math
from typing import Dict, List, Optional, Sequence, Tuple

DEFAULT_CAPS = {
    "p_max": 16,
    "certificate_cap_required": 1024,
    "certificate_cap_control": 32,
    "basin_ring_sizes": [4, 6, 8, 10, 12, 14],
    "basin_top_entries": 8,
    "lcg_ring_size": 56,
    "lcg_trials": 32,
    "lcg_horizon": 160,
    "lcg_seed": 20261101,
    "lcg_trial_stride": 7919,
    "lcg_periodic_return_cap": 256,
}


# ---------------------------------------------------------------------------
# Exact local rule and ring primitives
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    """``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1``."""
    if not 0 <= rule <= 255:
        raise ValueError(f"elementary rule must be 0..255, got {rule}")
    if left not in (0, 1) or center not in (0, 1) or right not in (0, 1):
        raise ValueError("binary CA symbols must be 0 or 1")
    return (rule >> (4 * int(left) + 2 * int(center) + int(right))) & 1


def ring_step_naive(x: int, rule: int, p: int) -> int:
    """Reference cell-loop ring update (used for cross-checks and tests)."""
    if p <= 0:
        raise ValueError("ring must be non-empty")
    if x < 0 or x >> p:
        raise ValueError("row has bits outside the ring")
    out = 0
    for i in range(p):
        left = (x >> ((i - 1) % p)) & 1
        center = (x >> i) & 1
        right = (x >> ((i + 1) % p)) & 1
        if rule_bit(rule, left, center, right):
            out |= 1 << i
    return out


def ring_step_int(x: int, rule: int, p: int) -> int:
    """Exact bitwise ring update of arbitrary radius-one Boolean rule ``rule``."""
    if p <= 0:
        raise ValueError("ring must be non-empty")
    mask = (1 << p) - 1
    if x < 0 or x >> p:
        raise ValueError("row has bits outside the ring")
    left = ((x << 1) & mask) | (x >> (p - 1))
    right = (x >> 1) | ((x & 1) << (p - 1))
    not_left = (~left) & mask
    not_center = (~x) & mask
    not_right = (~right) & mask
    out = 0
    for triple in range(8):
        if (rule >> triple) & 1:
            lbit = (triple >> 2) & 1
            cbit = (triple >> 1) & 1
            hbit = triple & 1
            out |= (
                (left if lbit else not_left)
                & (x if cbit else not_center)
                & (right if hbit else not_right)
            )
    return out


def rotate_int(x: int, shift: int, p: int) -> int:
    """``shift_s`` on a ``p``-bit word: output bit ``i`` = input bit ``(i-s) mod p``."""
    if p <= 0:
        raise ValueError("ring must be non-empty")
    shift %= p
    if shift == 0:
        return x
    mask = (1 << p) - 1
    return ((x << shift) | (x >> (p - shift))) & mask


def word_to_int(word: str) -> int:
    """Encode left-to-right cell string (cell 0 first) as a bit integer."""
    x = 0
    for i, ch in enumerate(word):
        if ch not in "01":
            raise ValueError(f"invalid bit {ch!r}")
        if ch == "1":
            x |= 1 << i
    return x


def int_to_word(x: int, p: int) -> str:
    """Decode a ``p``-bit integer into a left-to-right cell string."""
    if p <= 0:
        raise ValueError("word length must be positive")
    if x < 0 or x >> p:
        raise ValueError("integer has bits outside requested width")
    return "".join("1" if (x >> i) & 1 else "0" for i in range(p))


def reverse_bits(x: int, p: int) -> int:
    """Reverse the ``p`` bits of ``x`` so numeric order equals lexicographic word order."""
    out = 0
    for i in range(p):
        if (x >> i) & 1:
            out |= 1 << (p - 1 - i)
    return out


def build_reverse_table(p: int) -> List[int]:
    """Table ``rev[x]`` for all ``p``-bit integers (numeric order = word lex order)."""
    size = 1 << p
    rev = [0] * size
    high = 1 << (p - 1)
    for x in range(1, size):
        rev[x] = ((x & 1) * high) | (rev[x >> 1] >> 1)
    return rev


def minimal_period_int(x: int, p: int) -> int:
    """Minimal spatial period of the ``p``-bit word ``x`` (a divisor of ``p``)."""
    if p <= 0:
        raise ValueError("word length must be positive")
    for q in range(1, p + 1):
        if p % q:
            continue
        ok = True
        for i in range(q, p):
            if ((x >> i) & 1) != ((x >> (i - q)) & 1):
                ok = False
                break
        if ok:
            return q
    return p


def minimal_rotation_int(x: int, p: int, rev: Optional[List[int]] = None) -> Tuple[int, str]:
    """Lexicographically smallest cyclic rotation of the word as ``(int, word)``."""
    if rev is None:
        rev = build_reverse_table(p)
    best_key = rev[x]
    best_int = x
    for s in range(1, p):
        r = rotate_int(x, s, p)
        key = rev[r]
        if key < best_key:
            best_key = key
            best_int = r
    return best_int, int_to_word(best_int, p)


def signed_shift(s: int, p: int) -> int:
    """Signed representative of ``s`` in ``(-p/2, p/2]``."""
    r = s % p
    return r - p if 2 * r > p else r


def temporal_period(p: int, q: int, d: int) -> int:
    """``L = q * p / gcd(p, d)`` (gives ``L = 1`` for fixed points)."""
    return q * (p // math.gcd(p, d))


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def mobius(n: int) -> int:
    """Number-theoretic Möbius function (exact integer)."""
    if n < 1:
        raise ValueError("mobius needs a positive integer")
    m = n
    primes = 0
    d = 2
    while d * d <= m:
        if m % d == 0:
            m //= d
            primes += 1
            if m % d == 0:
                return 0
            while m % d == 0:
                m //= d
        d += 1
    if m > 1:
        primes += 1
    return -1 if primes % 2 else 1


def primitive_word_count(p: int) -> int:
    """Number of binary words of minimal spatial period exactly ``p``."""
    total = 0
    for d in range(1, p + 1):
        if p % d == 0:
            total += mobius(d) * (1 << (p // d))
    return total


def primitive_necklace_count_total(p_max: int) -> int:
    """Sum over ``p <= p_max`` of primitive binary necklaces (shift orbits)."""
    return sum(primitive_word_count(p) // p for p in range(1, p_max + 1))


# ---------------------------------------------------------------------------
# Functional graph of F_R on the p-ring
# ---------------------------------------------------------------------------


def ring_functional_cycles(rule: int, p: int) -> List[List[int]]:
    """All temporal cycles of ``F_R`` on the ``2**p`` states of the ``p``-ring.

    Each cycle is returned in temporal order ``[x, F(x), F^2(x), ...]``.
    """
    size = 1 << p
    color = bytearray(size)  # 0 unvisited, 1 visited
    pos = [-1] * size
    cycles: List[List[int]] = []
    for start in range(size):
        if color[start]:
            continue
        path: List[int] = []
        cur = start
        while not color[cur] and pos[cur] == -1:
            pos[cur] = len(path)
            path.append(cur)
            cur = ring_step_int(cur, rule, p)
        if pos[cur] != -1:
            cycles.append(path[pos[cur]:])
        for v in path:
            color[v] = 1
            pos[v] = -1
    return cycles


def canonicalize_cycle(cycle: Sequence[int], p: int, rev: Sequence[int]) -> Tuple[int, int, str]:
    """Shift-class key of an F-cycle: ``(key_int, canonical_int, canonical_word)``.

    The key is the minimum (under word lexicographic order) over all rotations of
    all states in the cycle, so two cycles share a key iff they are related by a
    spatial shift.
    """
    best_key: Optional[int] = None
    for y in cycle:
        for s in range(p):
            key = rev[rotate_int(y, s, p)]
            if best_key is None or key < best_key:
                best_key = key
    assert best_key is not None
    canonical_int = rev[best_key]
    return best_key, canonical_int, int_to_word(canonical_int, p)


def cycle_shift_return(cycle: Sequence[int], p: int) -> Tuple[int, int]:
    """Smallest ``q >= 1`` with ``F^q(x) = shift_d(x)`` for ``x = cycle[0]``.

    Returns ``(q, d)`` with ``0 <= d < p``.  ``q = 1, d = 0`` for fixed points;
    ``q = 1, d != 0`` for single-step shift ethers; otherwise a general temporal
    cycle (``d != 0`` marks a generalized ``q``-step shift wave).
    """
    L = len(cycle)
    if L == 1:
        return 1, 0
    rep = cycle[0]
    rot_map = {rotate_int(rep, s, p): s for s in range(p)}
    for t in range(1, L):
        y = cycle[t]
        if y in rot_map:
            return t, rot_map[y]
    return L, 0


def _kind_of(q: int, d: int) -> str:
    if q == 1 and d == 0:
        return "fixed_point"
    if q == 1:
        return "shift_ether"
    return "general_temporal_cycle"


def _shift_return_category(q: int, d: int) -> str:
    if q == 1 and d == 0:
        return "fixed_point_q1_d0"
    if q == 1:
        return "shift_ether_q1_d_nonzero"
    if d != 0:
        return "generalized_shift_wave_q_gt1_d_nonzero"
    return "plain_temporal_cycle_q_gt1_d0"


# ---------------------------------------------------------------------------
# Background discovery and exact certificates
# ---------------------------------------------------------------------------


def build_class_certificate(rule: int, summary: Dict) -> Tuple[Dict, int, int]:
    """Exact certificate for one discovered shift class.

    Verifies: minimal spatial period, ``F^L(w) = w``, the generalized shift-return
    phase formula ``F^(q*k+r)(w) = shift_(k*d)(F^r(w))`` for the whole temporal
    period, minimality of ``L`` and ``q``, orbit closure under ``F`` and full
    orbit membership, plus recorded orbit/cycle SHA-256 hashes.
    """
    p = int(summary["p"])
    word = str(summary["word"])
    x = int(summary["word_int"])
    q = int(summary["q"])
    d = int(summary["d"])
    L = int(summary["L"])
    kind = str(summary["kind"])
    checks = 0
    failures = 0

    # Minimal spatial period.
    checks += 1
    if minimal_period_int(x, p) != p:
        failures += 1

    # Temporal cycle starting at the canonical representative.
    cycle = [x]
    cur = x
    for _ in range(1, L):
        cur = ring_step_int(cur, rule, p)
        cycle.append(cur)
    checks += 1
    if ring_step_int(cur, rule, p) != x:
        failures += 1

    # Generalized shift-return identity and phase formula over the whole period.
    g = math.gcd(p, d)
    M = p // g
    checks += 1
    if L != q * M:
        failures += 1
    base = [x]
    for _ in range(q - 1):
        base.append(ring_step_int(base[-1], rule, p))
    checks += 1
    if ring_step_int(base[-1], rule, p) != rotate_int(x, d, p):
        failures += 1

    phase_cell_checks = 0
    cur = x
    for t in range(L):
        r = t % q
        k = t // q
        pred = rotate_int(base[r], (k * d) % p, p)
        for i in range(p):
            phase_cell_checks += 1
            if ((cur >> i) & 1) != ((pred >> i) & 1):
                failures += 1
        cur = ring_step_int(cur, rule, p)

    # Minimal temporal period: F^t(x) != x for 1 <= t < L.
    minimal_temporal_checks = 0
    cur = x
    for _ in range(1, L):
        cur = ring_step_int(cur, rule, p)
        minimal_temporal_checks += 1
        if cur == x:
            failures += 1

    # Minimal shift return: F^t(x) is not a rotation of x for 1 <= t < q.
    minimal_shift_return_checks = 0
    rotations = {rotate_int(x, s, p) for s in range(p)}
    cur = x
    for _ in range(1, q):
        cur = ring_step_int(cur, rule, p)
        minimal_shift_return_checks += 1
        if cur in rotations:
            failures += 1

    # Orbit membership and closure.
    orbit = set()
    for y in cycle:
        for s in range(p):
            orbit.add(rotate_int(y, s, p))
    orbit_states = len(orbit)
    orbit_closure_checks = 0
    for y in orbit:
        orbit_closure_checks += 1
        if ring_step_int(y, rule, p) not in orbit:
            failures += 1
    if x not in orbit:
        failures += 1
    orbit_shift_checks = 0
    if q == 1:
        for y in orbit:
            orbit_shift_checks += 1
            if ring_step_int(y, rule, p) != rotate_int(y, d, p):
                failures += 1

    # Cross-check against the independent traversal counts.
    if orbit_states != int(summary["states_traversal"]):
        failures += 1
    f_cycles = orbit_states // L
    if f_cycles != int(summary["cycles_traversal"]):
        failures += 1

    orbit_sha = sha256_text("\n".join(sorted(int_to_word(y, p) for y in orbit)))
    cycle_words = [int_to_word(y, p) for y in cycle]
    cycle_sha = sha256_text("\n".join(cycle_words))

    cert = {
        "id": f"R{rule}-p{p}-{kind}-{word}",
        "rule": rule,
        "kind": kind,
        "word": word,
        "p": p,
        "s_raw": d if q == 1 else None,
        "s_signed": signed_shift(d, p) if q == 1 else None,
        "L": L,
        "shift_return_q": q,
        "shift_return_d": d,
        "shift_return_d_signed": signed_shift(d, p),
        "phase_formula_kind": (
            "shift_phase" if q == 1 else (
                "generalized_shift_return" if d != 0 else "temporal_cycle"
            )
        ),
        "F_word": int_to_word(ring_step_int(x, rule, p), p),
        "orbit_states": orbit_states,
        "f_cycles": f_cycles,
        "phase_formula_cell_checks": phase_cell_checks,
        "minimal_temporal_checks": minimal_temporal_checks,
        "minimal_shift_return_checks": minimal_shift_return_checks,
        "orbit_closure_checks": orbit_closure_checks,
        "orbit_shift_checks": orbit_shift_checks,
        "failures": failures,
        "orbit_sha256": orbit_sha,
        "cycle_sha256": cycle_sha,
    }
    total_checks = (
        checks
        + phase_cell_checks
        + minimal_temporal_checks
        + minimal_shift_return_checks
        + orbit_closure_checks
        + orbit_shift_checks
        + 2  # orbit membership of canonical word + traversal count cross-checks
    )
    return cert, total_checks, failures


def enumerate_rule_backgrounds(
    rule: int, p_max: int = 16, certificate_cap: int = 1024
) -> Dict:
    """Rule-only bounded discovery of all periodic background shift classes.

    Enumerates the exact functional graph of ``F_R`` on every ring of size
    ``p = 1..p_max``, keeps the cycles whose states have minimal spatial period
    exactly ``p`` (constant around a cycle), deduplicates cycles into shift
    classes and classifies each class by its minimal shift return ``(q, d)``.
    """
    classes: Dict[Tuple[int, int], Dict] = {}
    cycles_scanned = 0
    primitive_cycles = 0
    consistency_failures = 0

    for p in range(1, p_max + 1):
        rev = build_reverse_table(p)
        cycles = ring_functional_cycles(rule, p)
        cycles_scanned += len(cycles)
        for cyc in cycles:
            if minimal_period_int(cyc[0], p) != p:
                continue
            primitive_cycles += 1
            L = len(cyc)
            key_int, canonical_int, canonical_word = canonicalize_cycle(cyc, p, rev)
            key = (p, key_int)
            if key not in classes:
                q, d = cycle_shift_return(cyc, p)
                if temporal_period(p, q, d) != L:
                    consistency_failures += 1
                classes[key] = {
                    "rule": rule,
                    "p": p,
                    "word": canonical_word,
                    "word_int": canonical_int,
                    "L": L,
                    "q": q,
                    "d": d,
                    "kind": _kind_of(q, d),
                    "cycles_traversal": 1,
                    "states_traversal": L,
                }
            else:
                entry = classes[key]
                if entry["L"] != L:
                    consistency_failures += 1
                entry["cycles_traversal"] += 1
                entry["states_traversal"] += L

    ordered = sorted(classes.values(), key=lambda e: (e["p"], e["word"]))
    by_kind = {"fixed_point": 0, "shift_ether": 0, "general_temporal_cycle": 0}
    by_shift_return = {
        "fixed_point_q1_d0": 0,
        "shift_ether_q1_d_nonzero": 0,
        "generalized_shift_wave_q_gt1_d_nonzero": 0,
        "plain_temporal_cycle_q_gt1_d0": 0,
    }
    by_p: Dict[str, int] = {}
    temporal_histogram: Dict[str, int] = {}
    for e in ordered:
        by_kind[e["kind"]] += 1
        by_shift_return[_shift_return_category(e["q"], e["d"])] += 1
        by_p[str(e["p"])] = by_p.get(str(e["p"]), 0) + 1
        temporal_histogram[str(e["L"])] = temporal_histogram.get(str(e["L"]), 0) + 1

    digest = sha256_text(
        "\n".join(f"p={e['p']}:{e['word']}:{e['kind']}" for e in ordered)
    )

    selected = ordered[:certificate_cap]
    certificates = []
    cert_checks = 0
    cert_failures = 0
    for e in selected:
        cert, checks, failures = build_class_certificate(rule, e)
        certificates.append(cert)
        cert_checks += checks
        cert_failures += failures

    class_index = [
        {
            "p": e["p"],
            "word": e["word"],
            "kind": e["kind"],
            "L": e["L"],
            "q": e["q"],
            "d": e["d"],
            "s_raw": e["d"] if e["q"] == 1 else None,
            "s_signed": signed_shift(e["d"], e["p"]) if e["q"] == 1 else None,
        }
        for e in ordered
    ]

    return {
        "rule": rule,
        "p_max": p_max,
        "classes_total": len(ordered),
        "classes_certified": len(certificates),
        "certificate_cap": certificate_cap,
        "truncated": len(ordered) > len(certificates),
        "class_counts": {"by_kind": by_kind, "by_shift_return": by_shift_return},
        "classes_by_p": {str(p): by_p.get(str(p), 0) for p in range(1, p_max + 1)},
        "temporal_period_histogram": dict(sorted(temporal_histogram.items(), key=lambda kv: int(kv[0]))),
        "all_classes_sha256": digest,
        "classes": certificates,
        "class_index": class_index,
        "checks": {
            "cycles_scanned": cycles_scanned,
            "primitive_cycles": primitive_cycles,
            "class_consistency_failures": consistency_failures,
            "certificate_checks": cert_checks,
            "certificate_failures": cert_failures,
        },
    }


# ---------------------------------------------------------------------------
# Bounded basin / dominance evidence on finite rings
# ---------------------------------------------------------------------------


def ring_attractor_census(
    rule: int, n: int, known_classes: Dict[Tuple[int, str], str]
) -> Dict:
    """Exact exhaustive attractor/basin census of ``F_R`` on the ``n``-ring.

    Every ring state is assigned to its eventual temporal cycle; cycles are
    grouped into the discovered background shift classes.  This is exact for the
    declared finite ring ``n`` (bounded evidence, not an asymptotic statement).
    """
    size = 1 << n
    nxt = [ring_step_int(x, rule, n) for x in range(size)]
    cid = [-1] * size
    cycles: List[List[int]] = []
    for start in range(size):
        if cid[start] >= 0:
            continue
        path: List[int] = []
        pos: Dict[int, int] = {}
        cur = start
        while cid[cur] < 0 and cur not in pos:
            pos[cur] = len(path)
            path.append(cur)
            cur = nxt[cur]
        if cur in pos:
            cyc = path[pos[cur]:]
            c = len(cycles)
            cycles.append(cyc)
            for v in cyc:
                cid[v] = c
        base = cid[cur]
        if base < 0:
            raise RuntimeError("attractor resolution failed")
        for v in reversed(path):
            if cid[v] < 0:
                cid[v] = base

    basin_counts = [0] * len(cycles)
    for x in range(size):
        basin_counts[cid[x]] += 1

    rev_tables: Dict[int, List[int]] = {}
    grouped: Dict[Tuple[int, str], Dict] = {}
    unmatched_states = 0
    matched_states = 0
    period_ok_failures = 0
    for c, cyc in enumerate(cycles):
        d = minimal_period_int(cyc[0], n)
        for y in cyc:
            if minimal_period_int(y, n) != d:
                period_ok_failures += 1
                break
        if d not in rev_tables:
            rev_tables[d] = build_reverse_table(d)
        rev = rev_tables[d]
        mask_d = (1 << d) - 1
        # primitive d-bit words of the cycle (all states are d-periodic on ring n)
        prim_cycle = [y & mask_d for y in cyc]
        key, _canonical_int, canonical_word = canonicalize_cycle(prim_cycle, d, rev)
        cls_key = (d, canonical_word)
        if cls_key in known_classes:
            matched_states += basin_counts[c]
            entry = grouped.get(cls_key)
            if entry is None:
                entry = {
                    "p": d,
                    "word": canonical_word,
                    "kind": known_classes[cls_key],
                    "basin_states": 0,
                    "cycle_count": 0,
                }
                grouped[cls_key] = entry
            entry["basin_states"] += basin_counts[c]
            entry["cycle_count"] += 1
        else:
            unmatched_states += basin_counts[c]

    entries = sorted(
        grouped.values(), key=lambda e: (-e["basin_states"], e["p"], e["word"])
    )
    for e in entries:
        g = math.gcd(e["basin_states"], size)
        e["basin_fraction"] = f"{e['basin_states'] // g}/{size // g}"
    all_basin_sha = sha256_text(
        "\n".join(
            f"p={e['p']}:{e['word']}:{e['basin_states']}" for e in entries
        )
    )
    top = entries[: int(DEFAULT_CAPS["basin_top_entries"])]
    return {
        "rule": rule,
        "n": n,
        "ring_size": size,
        "cycle_count": len(cycles),
        "background_classes_visited": len(entries),
        "background_classes_listed": len(top),
        "truncated": len(entries) > len(top),
        "all_basin_sha256": all_basin_sha,
        "unmatched_basin_states": unmatched_states,
        "matched_basin_states": matched_states,
        "spatial_period_cycle_failures": period_ok_failures,
        "top_basins": top,
    }


# ---------------------------------------------------------------------------
# Deterministic LCG probe on a larger ring (bounded numerical evidence)
# ---------------------------------------------------------------------------


def lcg_row_int(seed: int, n: int) -> int:
    """Deterministic LCG bit row (cell ``i`` from the ``i``-th draw)."""
    state = seed & 0x7FFFFFFF
    x = 0
    for i in range(n):
        state = (1103515245 * state + 12345) & 0x7FFFFFFF
        if (state >> 16) & 1:
            x |= 1 << i
    return x


def lcg_ring_probe(
    rule: int,
    known_classes: Dict[Tuple[int, str], str],
    size: int,
    trials: int,
    horizon: int,
    seed: int,
    stride: int,
    periodic_return_cap: int,
) -> Dict:
    """Bounded deterministic LCG sample on a large ring, classified at ``horizon``."""
    p_max = max((p for p, _ in known_classes), default=0)
    hits: Dict[str, int] = {}
    hit_trials = 0
    spatial_above_cap = 0
    transient_or_long = 0
    min_period_histogram: Dict[str, int] = {}
    for t in range(trials):
        row = lcg_row_int(seed + stride * t, size)
        for _ in range(horizon):
            row = ring_step_int(row, rule, size)
        mp = minimal_period_int(row, size)
        min_period_histogram[str(mp)] = min_period_histogram.get(str(mp), 0) + 1
        if mp > p_max:
            spatial_above_cap += 1
            continue
        mask = (1 << mp) - 1
        w = row & mask
        # The row must be exactly periodic with period mp on the large ring.
        ok = True
        for i in range(mp, size):
            if ((row >> i) & 1) != ((row >> (i % mp)) & 1):
                ok = False
                break
        if not ok:
            transient_or_long += 1
            continue
        # Determine whether w lies on a periodic F-cycle of the mp-ring.
        cycle = [w]
        cur = ring_step_int(w, rule, mp)
        returned = cur == w
        steps = 1
        while not returned and steps <= periodic_return_cap:
            cycle.append(cur)
            cur = ring_step_int(cur, rule, mp)
            steps += 1
            returned = cur == w
        if not returned:
            transient_or_long += 1
            continue
        rev = build_reverse_table(mp)
        _key, _ci, canonical_word = canonicalize_cycle(cycle, mp, rev)
        cls_key = (mp, canonical_word)
        if cls_key in known_classes:
            hit_trials += 1
            cid = f"p{mp}:{canonical_word}:{known_classes[cls_key]}"
            hits[cid] = hits.get(cid, 0) + 1
        else:
            transient_or_long += 1
    return {
        "rule": rule,
        "ring_size": size,
        "trials": trials,
        "horizon": horizon,
        "seed": seed,
        "trial_stride": stride,
        "periodic_return_cap": periodic_return_cap,
        "hit_trials": hit_trials,
        "hits_by_class": dict(sorted(hits.items())),
        "spatial_period_above_p_max": spatial_above_cap,
        "transient_or_long_period": transient_or_long,
        "final_min_spatial_period_histogram": dict(
            sorted(min_period_histogram.items(), key=lambda kv: int(kv[0]))
        ),
    }
