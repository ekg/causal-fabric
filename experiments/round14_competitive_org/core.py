"""Exact elementary-CA and domain-interface primitives for the Round-14
``competitive-org`` lane.

Canonical conventions (ROUND14_BRIEF.md / context.md):

- ECA rule: ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1``.
- Row integer: cell ``i`` is bit ``i``; cell 0 is the leftmost character.
- Ring: neighbours ``(i-1) mod N`` and ``(i+1) mod N``; synchronous radius-one.
- Open line: cells ``0..width-1`` with declared constant boundary padding.
- Shift: ``shift_s(w)[i] = w[(i-s) mod p]`` (pattern moves right for ``s>0``).
- Background/ether: a periodic word ``w`` of minimal period ``p`` with
  ``F_R(w) = shift_s(w)``; temporal period ``L = p/gcd(p,s)``; phase ``phi``
  pattern ``phase_phi[i] = w[(i-phi) mod p]`` with
  ``F_R^t(phase_phi) = phase_{phi + s*t mod p}``.
- Defect/window/interface: a sharp phase interface at cut ``c`` has a unique
  phase ``phi_L`` on a left window and a unique phase ``phi_R != phi_L`` on a
  right window; its charge is ``(phi_R - phi_L) mod p``.

All arithmetic is exact integer / Boolean / finite-set enumeration plus
SHA-256 over deterministic ASCII.  No floating point, no randomness, no
wall-clock dependence, no cross-lane imports.
"""

from __future__ import annotations

import hashlib
import math
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

# ---------------------------------------------------------------------------
# Declared constants (Rule-54 p=8 organization witness, round-12 provenance)
# ---------------------------------------------------------------------------

RULE54 = 54
RULE54_BACKGROUND_WORD = "00010111"
RULE54_BACKGROUND_P = 8
RULE54_BACKGROUND_S_RAW = 5
RULE54_RING_N = 320
#: Cyclic walls ``(cut, charge)`` sorted by cut; the domain ending at the first
#: wall has phase ``RULE54_ANCHOR_PHASE``.  Total charge is ``4 + 4 = 0 mod 8``.
RULE54_WALLS = [(40, 4), (96, 1), (152, 1), (208, 1), (248, 1)]
RULE54_ANCHOR_PHASE = 4
RULE54_RECURRENCE_PERIOD = 250
RULE54_RECURRENCE_SHIFT = 238

#: Declared interface species of the Rule-54 p=8 domain ontology.  The charge
#: is the phase jump across the wall; ``q``/``e`` metadata is parsed from the
#: committed round-12 result as provenance.
RULE54_SPECIES: Dict[str, Dict[str, int]] = {
    "I1": {"charge": 1},
    "I4": {"charge": 4},
}

#: Named pure-shift background taken from committed round-13/11 data (period
#: 14 lies above the automatic enumeration cap ``BACKGROUND_P_CAP = 8``).
RULE110_NAMED_BACKGROUND_WORD = "00010011011111"


# ---------------------------------------------------------------------------
# Hashing helpers (deterministic ASCII)
# ---------------------------------------------------------------------------


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def sha256_rows(rows: Sequence[int], n: int, header: str = "") -> str:
    """SHA-256 over ``header`` plus one word row per line (cell 0 leftmost)."""
    h = hashlib.sha256()
    h.update(header.encode("ascii"))
    h.update(b"\n")
    for row in rows:
        h.update(int_to_word(row, n).encode("ascii"))
        h.update(b"\n")
    return h.hexdigest()


# ---------------------------------------------------------------------------
# Elementary CA primitives
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    """Canonical ECA local rule ``f_R(l,c,h) = (R >> (4*l+2*c+h)) & 1``."""
    return (rule >> (4 * int(left) + 2 * int(center) + int(right))) & 1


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
        raise ValueError("row has bits outside the ring")
    mask = (1 << n) - 1
    left = ((x << 1) & mask) | (x >> (n - 1))
    right = (x >> 1) | ((x & 1) << (n - 1))
    return _apply_rule_masks(left, x, right, rule, mask)


def line_step(x: int, rule: int, n: int, left_pad: int = 0, right_pad: int = 0) -> int:
    """One step on cells ``0..n-1`` with declared constant boundary bits."""
    mask = (1 << n) - 1
    left = ((x << 1) & mask) | (left_pad & 1)
    right = (x >> 1) | ((right_pad & 1) << (n - 1))
    return _apply_rule_masks(left, x, right, rule, mask)


def row_to_int(char_list: str) -> int:
    """Parse a word with cell ``i`` = ``word[i]`` (cell 0 leftmost)."""
    x = 0
    for i, ch in enumerate(char_list):
        if ch not in ("0", "1"):
            raise ValueError("row characters must be 0 or 1")
        if ch == "1":
            x |= 1 << i
    return x


def int_to_word(x: int, n: int) -> str:
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def rotate_int(x: int, shift: int, p: int) -> int:
    """``shift_s`` on a ``p``-bit word: output bit ``i`` = input bit ``(i-s) mod p``."""
    shift %= p
    if shift == 0:
        return x
    mask = (1 << p) - 1
    return ((x << shift) | (x >> (p - shift))) & mask


def shift_row(x: int, shift: int, n: int) -> int:
    """``shift_s`` on an ``n``-ring: output bit ``i`` = input bit ``(i-s) mod n``."""
    return rotate_int(x, shift, n)


def min_rotation(x: int, n: int) -> int:
    """Lexicographically minimal cyclic bit rotation of ``x`` (Booth, O(n)).

    The returned integer is canonical under ``shift_row(., s, n)`` for all s.
    """
    bits = [(x >> i) & 1 for i in range(n)]
    doubled = bits + bits
    i, j, k = 0, 1, 0
    while i < n and j < n and k < n:
        a = doubled[i + k]
        b = doubled[j + k]
        if a == b:
            k += 1
        elif a > b:
            i = i + k + 1
            if i <= j:
                i = j + 1
            k = 0
        else:
            j = j + k + 1
            if j <= i:
                j = i + 1
            k = 0
    start = min(i, j)
    value = 0
    for t in range(n):
        if doubled[start + t]:
            value |= 1 << t
    return value


# ---------------------------------------------------------------------------
# Pure-shift backgrounds / phases
# ---------------------------------------------------------------------------


def minimal_period_word(word: str) -> int:
    """Minimal spatial period of a finite non-empty binary word."""
    p = len(word)
    for q in range(1, p + 1):
        if p % q == 0 and all(word[i] == word[i % q] for i in range(p)):
            return q
    return p


def check_pure_shift_background(rule: int, word: str) -> Dict[str, Any]:
    """Certify ``F_R(w) = shift_s(w)`` for a periodic word ``w``.

    The check is exact on a ``p``-periodic ring, which equals the infinite
    periodic line under the declared conventions.  Returns the minimal period,
    the smallest raw shift ``s in 0..p-1`` and the signed representative.
    """
    p = minimal_period_word(word)
    if p != len(word):
        raise ValueError("background word is not of minimal period")
    x = row_to_int(word)
    y = ring_step(x, rule, p)
    shifts = [s for s in range(p) if rotate_int(x, s, p) == y]
    if not shifts:
        return {"pure_shift": False, "word": word, "p": p, "rule": rule}
    s = shifts[0]
    s_signed = s if s <= p // 2 else s - p
    temporal = 1 if s == 0 else p // math.gcd(p, s)
    return {
        "pure_shift": True,
        "word": word,
        "p": p,
        "rule": rule,
        "s_raw": s,
        "s_signed": s_signed,
        "temporal_period": temporal,
        "shifts_found": shifts,
    }


def pure_shift_backgrounds(rule: int, p_cap: int) -> List[Dict[str, Any]]:
    """All primitive words of length ``1..p_cap`` that are pure-shift backgrounds.

    Sorted deterministically by ``(p, word)``.  Enumeration is exact and
    bounded by ``p_cap``; words of length above the cap are not considered.
    """
    out: List[Dict[str, Any]] = []
    for p in range(1, p_cap + 1):
        for x in range(1 << p):
            word = int_to_word(x, p)
            if minimal_period_word(word) != p:
                continue
            cert = check_pure_shift_background(rule, word)
            if cert["pure_shift"]:
                out.append(cert)
    return sorted(out, key=lambda r: (r["p"], r["word"]))


def phase_table(word: str) -> List[int]:
    """Phase patterns ``phase_phi = rotate_int(word_int, phi, p)`` for phi in 0..p-1."""
    p = len(word)
    x = row_to_int(word)
    return [rotate_int(x, phi, p) for phi in range(p)]


def phase_bit(phase_patterns: Sequence[int], phi: int, i: int, p: int) -> int:
    return (phase_patterns[phi % p] >> (i % p)) & 1


def build_piecewise_row(
    pairs: Sequence[Tuple[int, int]], n: int, phase_patterns: Sequence[int], p: int
) -> int:
    """Cyclic piecewise-phase row from sorted ``(cut, phase_of_domain_at_cut)``."""
    items = sorted(pairs)
    k = len(items)
    x = 0
    for j, (a, ph) in enumerate(items):
        b = items[(j + 1) % k][0]
        if b <= a:
            b += n
        for idx in range(a, b):
            i = idx % n
            if phase_bit(phase_patterns, ph, i, p):
                x |= 1 << i
    return x


def build_from_walls(
    walls: Sequence[Tuple[int, int]],
    anchor_phase: int,
    n: int,
    phase_patterns: Sequence[int],
    p: int,
) -> int:
    """Build a cyclic row from walls ``(cut, charge)``.

    The domain ending at the first wall has ``anchor_phase``; walking walls in
    increasing cut order, the domain starting at wall ``j`` has phase
    ``phi_j = anchor_phase + sum_{i<=j} charge_i mod p``.
    """
    ws = sorted(walls)
    k = len(ws)
    phases: Dict[int, int] = {k - 1: anchor_phase % p}
    cur = anchor_phase % p
    for j in range(0, k - 1):
        cur = (cur + ws[j][1]) % p
        phases[j] = cur
    total = sum(q for _, q in ws) % p
    if total != 0:
        raise ValueError("wall charges do not close mod p")
    return build_piecewise_row(
        [(ws[j][0], phases[j]) for j in range(k)], n, phase_patterns, p
    )


def insert_phase_droplet_pairs(
    pairs: Sequence[Tuple[int, int]],
    pos: int,
    length: int,
    charge: int,
    n: int,
    p: int,
) -> List[Tuple[int, int]]:
    """Polygon pairs after replacing ``[pos, pos+length)`` by phase ``phi+charge``.

    The domain phase ``phi`` is the phase of the unique declared domain that
    contains ``pos``.  The insertion creates two walls (charges ``charge`` and
    ``-charge mod p``), so total charge remains 0 mod p.
    """
    items = sorted(pairs)
    k = len(items)
    phi: Optional[int] = None
    for j, (a, ph) in enumerate(items):
        b = items[(j + 1) % k][0]
        if b <= a:
            b += n
        if a <= pos < b or a <= pos + n < b:
            phi = ph
            break
    if phi is None:
        raise ValueError("position is not inside a declared domain")
    end = (pos + length) % n
    new_pairs = [
        (a, ph)
        for (a, ph) in items
        if not (pos < a < pos + length or pos < a + n < pos + length)
    ]
    new_pairs.append((pos, (phi + charge) % p))
    if end != pos:
        new_pairs.append((end, phi))
    return sorted(new_pairs)


def insert_phase_droplet(
    pairs: Sequence[Tuple[int, int]],
    pos: int,
    length: int,
    charge: int,
    n: int,
    phase_patterns: Sequence[int],
    p: int,
) -> int:
    """Row after inserting a phase droplet (see ``insert_phase_droplet_pairs``)."""
    new_pairs = insert_phase_droplet_pairs(pairs, pos, length, charge, n, p)
    return build_piecewise_row(new_pairs, n, phase_patterns, p)


# ---------------------------------------------------------------------------
# Domain-interface detection (sharp phase walls)
# ---------------------------------------------------------------------------


def _window_phase_set(
    row: int, start: int, window: int, n: int, phase_patterns: Sequence[int], p: int
) -> frozenset:
    """Phases matching ``row`` on the cyclic window ``[start, start+window)``."""
    possible = set(range(p))
    for d in range(window):
        idx = (start + d) % n
        bit = (row >> idx) & 1
        possible = {phi for phi in possible if phase_bit(phase_patterns, phi, idx, p) == bit}
        if not possible:
            break
    return frozenset(possible)


def interface_clusters(
    row: int,
    n: int,
    phase_patterns: Sequence[int],
    p: int,
    window: int,
) -> List[Dict[str, Any]]:
    """Exact sharp domain-wall clusters for a declared background.

    A cut ``c`` is a candidate interface iff the left window ``[c-window, c)``
    matches a unique phase ``phi_L`` and the right window ``[c, c+window)``
    matches a unique phase ``phi_R != phi_L``.  Consecutive candidates with
    gap ``<= window`` and the same phase pair are collapsed into one cluster
    (phase-alignment slack).  Rows that are not piecewise-phase on the window
    scale yield fewer/different clusters; this is a declared detector with
    explicit ``window`` and is reported as such.
    """
    candidates: List[Tuple[int, int, int]] = []
    for c in range(n):
        left = _window_phase_set(row, c - window, window, n, phase_patterns, p)
        right = _window_phase_set(row, c, window, n, phase_patterns, p)
        if len(left) == 1 and len(right) == 1:
            phi_l = next(iter(left))
            phi_r = next(iter(right))
            if phi_l != phi_r:
                candidates.append((c, phi_l, phi_r))
    if not candidates:
        return []
    clusters: List[Dict[str, Any]] = []
    cur = [candidates[0]]
    for cand in candidates[1:]:
        if cand[0] - cur[-1][0] <= window and (cand[1], cand[2]) == (
            cur[-1][1],
            cur[-1][2],
        ):
            cur.append(cand)
        else:
            clusters.append(cur)
            cur = [cand]
    clusters.append(cur)
    out: List[Dict[str, Any]] = []
    for cl in clusters:
        phi_l = cl[0][1]
        phi_r = cl[0][2]
        out.append(
            {
                "cut_start": cl[0][0],
                "cut_end": cl[-1][0],
                "phi_left": phi_l,
                "phi_right": phi_r,
                "charge": (phi_r - phi_l) % p,
            }
        )
    return out


def interface_inventory(
    row: int, n: int, phase_patterns: Sequence[int], p: int, window: int
) -> Dict[str, Any]:
    """Cyclic list of interface charges plus multiset counts."""
    clusters = interface_clusters(row, n, phase_patterns, p, window)
    charges = [cl["charge"] for cl in clusters]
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


def cyclic_sequence_canon(seq: Sequence[int]) -> Tuple[int, ...]:
    """Lexicographically minimal cyclic rotation of a charge sequence."""
    n = len(seq)
    if n == 0:
        return tuple()
    return min(tuple(seq[i:] + seq[:i]) for i in range(n))


def interaction_episodes(
    rows: Sequence[int],
    n: int,
    phase_patterns: Sequence[int],
    p: int,
    window: int,
) -> Dict[str, Any]:
    """Interaction episodes as time-runs whose interface count differs from the
    declared free count (the modal cluster count, ties broken by larger count).
    """
    counts = [
        len(interface_clusters(row, n, phase_patterns, p, window)) for row in rows
    ]
    freq: Dict[int, int] = {}
    for c in counts:
        freq[c] = freq.get(c, 0) + 1
    free_count = sorted(freq.items(), key=lambda kv: (-kv[1], -kv[0]))[0][0]
    low_times = [t for t, c in enumerate(counts) if c < free_count]
    high_times = [t for t, c in enumerate(counts) if c > free_count]
    episodes: List[Tuple[int, int]] = []
    run: List[int] = []
    for t in low_times:
        if run and t == run[-1] + 1:
            run.append(t)
        else:
            if run:
                episodes.append((run[0], run[-1]))
            run = [t]
    if run:
        episodes.append((run[0], run[-1]))
    return {
        "window": window,
        "free_interface_count": free_count,
        "count_distribution": {str(k): v for k, v in sorted(freq.items())},
        "episodes": episodes,
        "episode_count": len(episodes),
        "high_count_times": high_times,
        "min_count": min(counts) if counts else 0,
        "max_count": max(counts) if counts else 0,
    }


# ---------------------------------------------------------------------------
# Finite-ring cycle utilities
# ---------------------------------------------------------------------------


def find_canonical_cycle(
    x: int, rule: int, n: int, horizon: int
) -> Dict[str, Any]:
    """Bounded exact cycle detection modulo spatial translation.

    Iterates the radius-one ring map for at most ``horizon`` steps and looks
    for the first repeat of the canonical (minimal-rotation) row.  The returned
    cycle is exact for the iterated states; ``cap_no_cycle`` means only that no
    repeat was seen within the declared horizon.
    """
    rows = [x]
    seen: Dict[int, int] = {min_rotation(x, n): 0}
    for t in range(1, horizon + 1):
        y = ring_step(rows[-1], rule, n)
        rows.append(y)
        canon = min_rotation(y, n)
        if canon in seen:
            tau = seen[canon]
            period = t - tau
            nclasses = len({min_rotation(r, n) for r in rows[:t]})
            shift: Optional[int] = None
            for s in range(n):
                if shift_row(rows[tau], s, n) == y:
                    shift = s
                    break
            return {
                "kind": "cycle",
                "transient": tau,
                "period": period,
                "shift": shift,
                "canonical_classes_in_prefix": nclasses,
                "rows_generated": t,
                "seed_row_sha256": sha256_text(int_to_word(x, n)),
            }
        seen[canon] = t
    return {
        "kind": "cap_no_cycle",
        "horizon": horizon,
        "rows_generated": horizon,
        "seed_row_sha256": sha256_text(int_to_word(x, n)),
        "final_row_sha256": sha256_text(int_to_word(rows[-1], n)),
        "final_popcount": rows[-1].bit_count(),
    }


def exhaustive_ring_census(rule: int, n: int) -> Dict[str, Any]:
    """Exact functional-graph census of ``F_R`` on all ``2^n`` ring states.

    Every orbit is followed to its exact cycle (no horizon cap is needed
    because a finite deterministic map enters a cycle within ``2^n`` steps).
    Developmental cycles are classified as:
    - ``fixed_point_cycles``: exact cycle length 1;
    - ``translation_cycles``: cycle length > 1 whose states are all spatial
      shifts of one word (one canonical class);
    - ``nontranslational_cycles``: cycle with at least two canonical classes.
    """
    total = 1 << n
    nxt = {x: ring_step(x, rule, n) for x in range(total)}
    status: Dict[int, Tuple[int, int]] = {}  # state -> (cycle_id, transient)
    cycles: List[List[int]] = []
    for start in range(total):
        if start in status:
            continue
        path: List[int] = []
        index: Dict[int, int] = {}
        y = start
        while y not in status and y not in index:
            index[y] = len(path)
            path.append(y)
            y = nxt[y]
        if y in index:
            cid = len(cycles)
            cyc = path[index[y] :]
            cycles.append(cyc)
            for z in cyc:
                status[z] = (cid, 0)
            tail = path[: index[y]]
            for k, z in enumerate(reversed(tail)):
                status[z] = (cid, k + 1)
        else:
            cid, tau = status[y]
            for k, z in enumerate(reversed(path)):
                status[z] = (cid, tau + k + 1)
    fixed = 0
    translation = 0
    nontranslational = 0
    max_cycle = 0
    witnesses: List[Dict[str, Any]] = []
    for cyc in cycles:
        length = len(cyc)
        max_cycle = max(max_cycle, length)
        canon_count = len({min_rotation(z, n) for z in cyc})
        if length == 1:
            fixed += 1
        elif canon_count == 1:
            translation += 1
        else:
            nontranslational += 1
            if len(witnesses) < 3:
                witnesses.append(
                    {
                        "period": length,
                        "canonical_classes": canon_count,
                        "cycle_start_sha256": sha256_text(int_to_word(cyc[0], n)),
                    }
                )
    return {
        "rule": rule,
        "ring_n": n,
        "state_count": total,
        "cycle_count": len(cycles),
        "fixed_point_cycles": fixed,
        "translation_cycles": translation,
        "nontranslational_cycles": nontranslational,
        "max_cycle_length": max_cycle,
        "nontranslational_witnesses": witnesses,
    }


# ---------------------------------------------------------------------------
# Perturbation / repair scans
# ---------------------------------------------------------------------------


def build_shifted_state_map(
    cycle_rows: Sequence[int], n: int
) -> Dict[int, Tuple[int, int]]:
    """Map every spatial shift of every cycle row to ``(cycle_time, shift)``.

    ``state_map[y] = (u, s)`` iff ``y == shift_row(cycle_rows[u], s, n)``.
    Duplicate ``(u, s)`` pairs collapse to the first one encountered; the
    Rule-54 witness cycle has 250 distinct canonical classes and the map has
    exactly ``250 * 320 = 80000`` distinct states.
    """
    state_map: Dict[int, Tuple[int, int]] = {}
    for u, row in enumerate(cycle_rows):
        for s in range(n):
            state_map.setdefault(shift_row(row, s, n), (u, s))
    return state_map


def _classify_restoration(
    restored_at: int, target: Tuple[int, int], loop_time: int
) -> Dict[str, int]:
    u, s = target
    return {
        "t_restore": restored_at,
        "baseline_cycle_time": u,
        "spatial_shift": s,
        "time_offset": u - restored_at,
    }


def perturbation_scan_single_cell(
    x0: int,
    rule: int,
    n: int,
    horizon: int,
    state_map: Dict[int, Tuple[int, int]],
    cycle_rows: Sequence[int],
) -> Dict[str, Any]:
    """Exact exhaustive single-cell flip scan over all ``n`` cells.

    For each cell ``c`` the perturbed row ``x0 XOR (1 << c)`` is evolved by
    direct radius-one ring updates for at most ``horizon`` steps.  Restoration
    means the perturbed state matches a spatial shift of some state on the
    declared unperturbed cycle: ``y_t == shift_row(cycle_rows[u], s, n)``.
    Since the radius-one map commutes with shifts and is deterministic, the
    entire future is then the same (shifted/time-offset) cycle.  A restoration
    with ``t_restore == u`` and ``s == 0`` is an *exact* same-time rejoin;
    any other ``(u, s)`` is a *gauge* rejoin (same cycle, different time origin
    and/or spatial alignment).  No restoration within the horizon is reported
    as such and is a bounded statement only.
    """
    restored: List[Dict[str, Any]] = []
    non_restored_cells: List[int] = []
    non_restored_final_hashes: List[str] = []
    for c in range(n):
        xp = x0 ^ (1 << c)
        if xp in state_map:
            hit = _classify_restoration(0, state_map[xp], 0)
            hit["cell"] = c
            restored.append(hit)
            continue
        y = xp
        found: Optional[Dict[str, Any]] = None
        for t in range(1, horizon + 1):
            y = ring_step(y, rule, n)
            if y in state_map:
                found = _classify_restoration(t, state_map[y], t)
                found["cell"] = c
                break
        if found is None:
            non_restored_cells.append(c)
            non_restored_final_hashes.append(sha256_text(int_to_word(y, n)))
        else:
            restored.append(found)
    exact = [
        r
        for r in restored
        if r["t_restore"] > 0
        and r["time_offset"] == 0
        and r["spatial_shift"] == 0
    ]
    gauge_dynamic = [
        r
        for r in restored
        if r["t_restore"] > 0
        and not (r["time_offset"] == 0 and r["spatial_shift"] == 0)
    ]
    initial_gauge = [r for r in restored if r["t_restore"] == 0]
    non_restored_digest = sha256_text("\n".join(non_restored_final_hashes))
    return {
        "cells_scanned": n,
        "horizon": horizon,
        "restored_count": len(restored),
        "initial_gauge_count": len(initial_gauge),
        "dynamic_restored_count": len(exact) + len(gauge_dynamic),
        "exact_dynamic_restoration_count": len(exact),
        "gauge_dynamic_restoration_count": len(gauge_dynamic),
        "exact_restoration_count": len(
            [
                r
                for r in restored
                if r["time_offset"] == 0 and r["spatial_shift"] == 0
            ]
        ),
        "gauge_restoration_count": len(
            [
                r
                for r in restored
                if not (r["time_offset"] == 0 and r["spatial_shift"] == 0)
            ]
        ),
        "restorations": restored,
        "non_restored_count": len(non_restored_cells),
        "non_restored_cells": non_restored_cells,
        "non_restored_final_rows_sha256": non_restored_digest,
    }


def perturbation_scan_regions(
    x0: int,
    rule: int,
    n: int,
    horizon: int,
    state_map: Dict[int, Tuple[int, int]],
    regions: Sequence[Tuple[int, int]],
) -> Dict[str, Any]:
    """Exact contiguous-region flip scan for declared ``(start, length)`` regions."""
    entries: List[Dict[str, Any]] = []
    for start, length in regions:
        mask = 0
        for j in range(length):
            mask |= 1 << ((start + j) % n)
        xp = x0 ^ mask
        if xp in state_map:
            hit = _classify_restoration(0, state_map[xp], 0)
            hit["start"] = start
            hit["length"] = length
            entries.append(hit)
            continue
        y = xp
        found: Optional[Dict[str, Any]] = None
        for t in range(1, horizon + 1):
            y = ring_step(y, rule, n)
            if y in state_map:
                found = _classify_restoration(t, state_map[y], t)
                found["start"] = start
                found["length"] = length
                break
        if found is None:
            entries.append(
                {
                    "start": start,
                    "length": length,
                    "t_restore": None,
                    "final_row_sha256": sha256_text(int_to_word(y, n)),
                    "final_popcount": y.bit_count(),
                }
            )
        else:
            entries.append(found)
    restored = [e for e in entries if e.get("t_restore") is not None]
    initial_gauge = [e for e in restored if e["t_restore"] == 0]
    dynamic = [e for e in restored if e["t_restore"] > 0]
    exact_dynamic = [
        e
        for e in dynamic
        if e["time_offset"] == 0 and e["spatial_shift"] == 0
    ]
    return {
        "regions_scanned": len(entries),
        "horizon": horizon,
        "restored_count": len(restored),
        "initial_gauge_count": len(initial_gauge),
        "dynamic_restored_count": len(dynamic),
        "exact_dynamic_restoration_count": len(exact_dynamic),
        "restorations": restored,
        "entries": entries,
    }


# ---------------------------------------------------------------------------
# Algebraic closure / reaction vocabulary
# ---------------------------------------------------------------------------


def algebraic_closure(
    seed_species: Iterable[str],
    reactions: Sequence[Sequence[Sequence[str]]],
    max_rounds: int = 8,
) -> Dict[str, Any]:
    """Iterated species-closure ``P_{n+1} = P_n U Products(P_n, P_n)``.

    Each reaction is ``(incoming_species, outgoing_species)``; it is enabled at
    round ``n`` iff the set of incoming species is contained in ``P_n`` (species
    vocabulary semantics, not multiplicities).  The closure is computed for at
    most ``max_rounds`` strict rounds; ``stabilized`` is exact for those rounds
    and ``cap_truncated`` reports a non-fixed-point at the cap.
    """
    current = set(seed_species)
    rounds: List[List[str]] = []
    stabilized = False
    for _ in range(max_rounds):
        new_species = set()
        for incoming, outgoing in reactions:
            if set(incoming) <= current:
                for s in outgoing:
                    if s not in current:
                        new_species.add(s)
        if not new_species:
            stabilized = True
            break
        current |= new_species
        rounds.append(sorted(new_species))
    return {
        "seed_species": sorted(seed_species),
        "max_rounds": max_rounds,
        "nonempty_rounds": len(rounds),
        "new_species_by_round": rounds,
        "closure": sorted(current),
        "stabilized": stabilized,
        "cap_truncated": not stabilized,
    }


def synthetic_grammar_closure_demo(max_rounds: int = 6) -> Dict[str, Any]:
    """Synthetic closure demos separating vocabulary growth kinds.

    - ``ground``: finite closed ground set in one strict round;
    - ``two_step``: ``A+B->C`` then ``C+C->D`` closes in two strict rounds;
    - ``unbounded_cap``: unary string doubling ``x -> xx`` exceeds any finite
      round cap (``cap_truncated``), distinguishing cap truncation from a
      fixed point.
    """
    ground = algebraic_closure(
        ["A", "B"], [(["A", "B"], ["A", "B"])], max_rounds=max_rounds
    )
    two_step = algebraic_closure(
        ["A", "B"], [(["A", "B"], ["C"]), (["C", "C"], ["D"])], max_rounds=max_rounds
    )
    # Unary schema: species are strings, reaction x -> xx for each x in P_n.
    species = {"x"}
    rounds = []
    truncated = False
    for _ in range(max_rounds):
        new = {s + s for s in species if s + s not in species}
        if not new:
            break
        species |= new
        rounds.append(len(new))
    if rounds and len(rounds) == max_rounds:
        truncated = True
    return {
        "ground_stabilized_with_zero_new_rounds": ground["stabilized"]
        and ground["nonempty_rounds"] == 0
        and ground["closure"] == ["A", "B"],
        "ground": ground,
        "two_step": two_step,
        "two_step_closure": two_step["closure"],
        "two_step_nonempty_rounds": two_step["nonempty_rounds"],
        "unbounded_doubling_species_counts_by_round": rounds,
        "unbounded_doubling_cap_truncated": truncated,
    }


# ---------------------------------------------------------------------------
# Predicate table: algebraic membership vs dynamical realization vs
# organizational maintenance
# ---------------------------------------------------------------------------


def organizational_maintenance_predicates(
    *,
    algebraic_member: bool,
    dynamically_realized: bool,
    persistence: bool,
    recurrent_internal_interactions: bool,
    repair_witness_count: int,
    recruitment_witness: bool,
) -> Dict[str, Any]:
    """Declared operational predicates with explicit component breakdown.

    ``organizationally_maintaining`` is true iff the entity is dynamically
    realized, persists, has recurrent internal interactions, AND at least one
    declared maintenance operation succeeds (autonomous repair above zero
    witnesses OR exogenous resource recruitment into the ongoing organization).
    The repair/recruitment components are reported separately so a weak
    gauge-only repair cannot be mistaken for robust self-maintenance.
    """
    maintenance_operation = (repair_witness_count > 0) or recruitment_witness
    org = bool(
        dynamically_realized
        and persistence
        and recurrent_internal_interactions
        and maintenance_operation
    )
    return {
        "algebraic_member": algebraic_member,
        "dynamically_realized": dynamically_realized,
        "persistence": persistence,
        "recurrent_internal_interactions": recurrent_internal_interactions,
        "repair_witness_count": repair_witness_count,
        "recruitment_witness": recruitment_witness,
        "organizational_maintenance": org,
    }


# ---------------------------------------------------------------------------
# Rule-54 organization witness helpers
# ---------------------------------------------------------------------------


def rule54_phase_patterns() -> List[int]:
    return phase_table(RULE54_BACKGROUND_WORD)


def rule54_org_row(
    n: int = RULE54_RING_N,
    walls: Sequence[Tuple[int, int]] = RULE54_WALLS,
    anchor_phase: int = RULE54_ANCHOR_PHASE,
) -> int:
    return build_from_walls(
        walls, anchor_phase, n, rule54_phase_patterns(), RULE54_BACKGROUND_P
    )


def rule54_org_pairs(n: int = RULE54_RING_N) -> List[Tuple[int, int]]:
    """Domain pairs ``(cut, phase)`` of the declared Rule-54 5-wall organization."""
    ws = sorted(RULE54_WALLS)
    k = len(ws)
    phases = {k - 1: RULE54_ANCHOR_PHASE % RULE54_BACKGROUND_P}
    cur = RULE54_ANCHOR_PHASE % RULE54_BACKGROUND_P
    for j in range(0, k - 1):
        cur = (cur + ws[j][1]) % RULE54_BACKGROUND_P
        phases[j] = cur
    return [(ws[j][0], phases[j]) for j in range(k)]


def verify_recurrence(
    rows: Sequence[int], period: int, shift: int, n: int, max_t: int
) -> Dict[str, Any]:
    """Check ``rows[t+period] == shift_shift(rows[t])`` for ``t = 0..max_t``."""
    checks = 0
    failures = 0
    first_failure: Optional[int] = None
    for t in range(0, max_t + 1):
        if t + period >= len(rows):
            break
        checks += 1
        if rows[t + period] != shift_row(rows[t], shift, n):
            failures += 1
            if first_failure is None:
                first_failure = t
    return {
        "period": period,
        "shift": shift,
        "checks": checks,
        "cell_comparisons": checks * n,
        "failures": failures,
        "first_failure": first_failure,
    }


# ---------------------------------------------------------------------------
# Bounded structured organization search
# ---------------------------------------------------------------------------


def structured_droplet_search(
    rules: Sequence[int],
    background_p_cap: int,
    background_cap_per_rule: int,
    named_backgrounds: Sequence[Tuple[int, str]],
    ring_multipliers: Sequence[int],
    ring_min: int,
    ring_max: int,
    horizon: int,
    charge_markers: Sequence[int] = (1, 2, 4),
) -> Dict[str, Any]:
    """Bounded structured search over pure-shift backgrounds and phase droplets.

    For each rule and each declared pure-shift background (automatic
    enumeration up to ``background_p_cap`` capped at
    ``background_cap_per_rule`` sorted by ``(p, word)``, plus any named
    backgrounds), rings ``N = p * m`` for ``m`` in ``ring_multipliers`` with
    ``ring_min <= N <= ring_max`` are seeded with (i) the pure background and
    (ii) single phase droplets of charge ``q`` in
    ``{1, 2, 4, p-1} intersect [1, p-1]`` at cut ``N//4`` of length
    ``min(N//2, max(2, p))``.  Each seed is iterated directly on the ring for
    at most ``horizon`` steps and classified in the exact spatial-translation
    quotient:

    - ``shift_fixed_point``: ``F(x)`` is a spatial shift of ``x`` (period 1 in
      the canonical quotient, i.e. a pure-shift background on that ring);
    - ``nontranslational_cycle``: canonical cycle period ``>= 2``.
    - ``cap_no_cycle``: no canonical repeat within ``horizon``.

    The search is a bounded discovery scan; counts are exact for the declared
    rules, backgrounds, seeds and caps and are not asymptotic claims.
    """
    named_map: Dict[int, List[str]] = {}
    for rule, word in named_backgrounds:
        named_map.setdefault(rule, []).append(word)
    rule_records: List[Dict[str, Any]] = []
    total_counts = {
        "backgrounds": 0,
        "seeds": 0,
        "shift_fixed_point": 0,
        "nontranslational_cycle": 0,
        "cap_no_cycle": 0,
    }
    for rule in rules:
        auto = pure_shift_backgrounds(rule, background_p_cap)
        auto_capped = auto[:background_cap_per_rule]
        bg_list: List[Dict[str, Any]] = [dict(b) for b in auto_capped]
        seen_words = {b["word"] for b in bg_list}
        for word in named_map.get(rule, []):
            if word in seen_words:
                continue
            cert = check_pure_shift_background(rule, word)
            if cert["pure_shift"]:
                bg_list.append(cert)
                seen_words.add(word)
        counts = {
            "backgrounds": len(bg_list),
            "seeds": 0,
            "shift_fixed_point": 0,
            "nontranslational_cycle": 0,
            "cap_no_cycle": 0,
        }
        runtime_witnesses: List[Dict[str, Any]] = []
        for bg in bg_list:
            p = bg["p"]
            word = bg["word"]
            phases = phase_table(word)
            for m in ring_multipliers:
                n = p * m
                if n < ring_min or n > ring_max:
                    continue
                seed_rows: List[Tuple[str, int, Optional[int]]] = [
                    ("pure_background", build_piecewise_row([(0, 0)], n, phases, p), None)
                ]
                droplet_pos = n // 4
                droplet_len = min(n // 2, max(2, p))
                charges = sorted(
                    set(q for q in tuple(charge_markers) + (p - 1,) if 1 <= q <= p - 1)
                )
                for q in charges:
                    droplet_pairs = [
                        (0, 0),
                        (droplet_pos, q),
                        ((droplet_pos + droplet_len) % n, 0),
                    ]
                    # When the droplet reaches the ring end, phase 0 wraps and
                    # the end cut coincides with cut 0; keep the cut at 0 only.
                    if (droplet_pos + droplet_len) % n == 0:
                        droplet_pairs = [(0, 0), (droplet_pos, q)]
                    row = build_piecewise_row(droplet_pairs, n, phases, p)
                    seed_rows.append((f"droplet_q{q}", row, q))
                for seed_kind, row, q in seed_rows:
                    info = find_canonical_cycle(row, rule, n, horizon)
                    counts["seeds"] += 1
                    if info["kind"] == "cap_no_cycle":
                        counts["cap_no_cycle"] += 1
                        kind = "cap_no_cycle"
                    elif info["period"] == 1:
                        counts["shift_fixed_point"] += 1
                        kind = "shift_fixed_point"
                    else:
                        counts["nontranslational_cycle"] += 1
                        kind = "nontranslational_cycle"
                        if len(runtime_witnesses) < 3:
                            runtime_witnesses.append(
                                {
                                    "background_word": word,
                                    "background_p": p,
                                    "background_s_raw": bg["s_raw"],
                                    "ring_n": n,
                                    "seed_kind": seed_kind,
                                    "droplet_charge": q,
                                    "droplet_pos": droplet_pos,
                                    "droplet_len": droplet_len,
                                    "seed_row_sha256": info["seed_row_sha256"],
                                    "transient": info["transient"],
                                    "period": info["period"],
                                    "shift": info["shift"],
                                    "canonical_classes_in_prefix": info[
                                        "canonical_classes_in_prefix"
                                    ],
                                }
                            )
        for key in total_counts:
            total_counts[key] += counts[key]
        rule_records.append(
            {
                "rule": rule,
                "counts": counts,
                "witnesses": runtime_witnesses,
                "background_words_used": [b["word"] for b in bg_list],
            }
        )
    return {
        "rules": list(rules),
        "background_p_cap": background_p_cap,
        "background_cap_per_rule": background_cap_per_rule,
        "named_backgrounds": [list(x) for x in named_backgrounds],
        "ring_multipliers": list(ring_multipliers),
        "ring_min": ring_min,
        "ring_max": ring_max,
        "horizon": horizon,
        "charge_markers": list(charge_markers),
        "per_rule": rule_records,
        "totals": total_counts,
    }
