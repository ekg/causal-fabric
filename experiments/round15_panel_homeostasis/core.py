"""Exact primitives for Round-15 lane A3 ``panel-homeostasis``.

Fresh stdlib-only implementation (no imports from sibling lanes).  Every
quantity is exact integer / Boolean / finite-set enumeration and SHA-256 over
deterministic ASCII; no floating point and no wall-clock dependence are used.
All searches are bounded by the declared caps in ``CAPS``; bounded scans never
establish asymptotic, unbounded, completeness or physical claims.

Conventions (matching ROUND15_BRIEF.md and the Round-14 baseline):

  * ECA rule: ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1``.
  * Ring: cell ``i`` is bit ``i`` of the integer row, cell 0 leftmost;
    ``ring_step(x)[i] = f_R(x[i-1 mod n], x[i], x[i+1 mod n])``.
  * Shift: ``shift_int(x,s,n)[i] = x[(i-s) mod n]`` (patterns move right for
    ``s > 0``).
  * Background: pure-shift periodic word with minimal spatial period ``p`` and
    ``F_R(B_0) = shift_s(B_0)``, temporal cycle ``B_t = shift_{s*t}(B_0)``,
    period ``L = p / gcd(p, s)``; general temporal cycle declared explicitly
    with ``s = None`` (Rule 54 baseline ``1000 -> 1101 -> 0010 -> 0111``).
  * Defect: ``D_t = X_t XOR B_t`` relative to the declared background phase.
  * Gauge: spatial translation and temporal origin/cycle phase are quotiented;
    reflection is NOT declared (kept as an explicit gauge witness).
"""

from __future__ import annotations

import hashlib
import json
from math import gcd
from typing import Dict, List, Optional, Sequence, Tuple

LANE = "round15_panel_homeostasis"
OWNER = "round15-panel-homeostasis"
ROUND = 15

PANEL: Tuple[int, ...] = (
    110, 54, 184, 30, 45, 22, 90, 0, 255,
    170, 204, 60, 102, 232, 8,
)

PANEL_ROLES: Dict[int, str] = {
    110: "primary_chaotic_ether",
    54: "solitary_wave_ether",
    184: "particle_hole_traffic",
    30: "chaotic_control",
    45: "chaotic_control",
    22: "chaotic_control",
    90: "additive_spreading_control",
    0: "trivial_zero_vacuous_control",
    255: "trivial_one_vacuous_control",
    170: "primitive_shift_control",
    204: "primitive_identity_control",
    60: "additive_spreading_control",
    102: "additive_spreading_control",
    232: "majority_repair_control",
    8: "nonlinear_control",
}

# Declared optimal-changeable caps (copied verbatim into results.json["caps"]).
CAPS: Dict[str, object] = {
    "background": {
        "p_max": 14,
        "backgrounds_scan_max": 8,
        "order": "ascending (p, canonical_word)",
        "pure_shift_only": True,
        "selection_score": "(velocity_class_count, species_count, -p, lexicographically smaller canonical word)",
    },
    "species_scan": {
        "ring_width_min": 128,
        "seed_len_max": 4,
        "horizon": 24,
        "q_max": 8,
        "min_checks": 6,
        "span_max": 14,
        "t0_max": 12,
    },
    "organization": {
        "ring_width_min": 128,
        "horizon": 30,
        "match_lookahead": 2,
        "recovery_horizon": 40,
        "injection_horizon": 40,
        "max_phases_tested": 4,
        "resource_gaps": [2, 3],
        "damage_cells_per_phase": 2,
        "resource_sides": ["right", "left"],
        "excess_block_len": 3,
        "delocalized_span_cap": 28,
        "external_restoration_gap": 2,
        "fluctuation_rounds": 3,
        "fluctuation_stride": 8,
        "fluctuation_gap": 2,
        "fluctuation_separation": 4,
    },
    "general_cycle_rule54": {
        "ring_width": 80,
        "background_words": ["1000", "1101", "0010", "0111"],
        "spatial_period_p": 4,
        "temporal_period_L": 4,
        "safe_anchor_margin": 8,
        "catalog_order_max": 12,
        "cycle_detection_cap": 6000,
        "max_growth_order": 8,
        "overgrowth_extra_resources": 2,
    },
}

COLLAPSE_RULES: Tuple[int, ...] = (0, 255, 8)

RULE54_BACKGROUND_WORDS: Tuple[str, ...] = ("1000", "1101", "0010", "0111")
RULE54_BACKGROUND_P = 4
RULE54_BACKGROUND_L = 4
SAFE_MARGIN = 8


# ---------------------------------------------------------------------------
# Hashing / canonical serialization
# ---------------------------------------------------------------------------


def canonical_json(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_json(obj) -> str:
    return sha256_text(canonical_json(obj))


def sha256_file(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# Exact ECA / ring / shift primitives
# ---------------------------------------------------------------------------


def rule_output(rule: int, left: int, center: int, right: int) -> int:
    return (int(rule) >> (4 * int(left) + 2 * int(center) + int(right))) & 1


def ring_step(x: int, rule: int, n: int) -> int:
    """Naive exact ring update; cell i is bit i, cell 0 leftmost."""
    if n <= 0:
        raise ValueError("ring must be non-empty")
    mask = (1 << n) - 1
    if x < 0 or x >> n:
        raise ValueError("row has bits outside the ring")
    out = 0
    for i in range(n):
        left = (x >> ((i - 1) % n)) & 1
        center = (x >> i) & 1
        right = (x >> ((i + 1) % n)) & 1
        if rule_output(rule, left, center, right):
            out |= 1 << i
    return out & mask


def fast_ring_step(x: int, rule: int, n: int) -> int:
    """Bitwise truth-table ring update, verified equal to ``ring_step``."""
    if n <= 0:
        raise ValueError("ring must be non-empty")
    mask = (1 << n) - 1
    if x < 0 or x >> n:
        raise ValueError("row has bits outside the ring")
    left = ((x << 1) & mask) | (x >> (n - 1))
    right = (x >> 1) | ((x & 1) << (n - 1))
    center = x
    out = 0
    for idx in range(8):
        if not ((int(rule) >> idx) & 1):
            continue
        a = (idx >> 2) & 1
        b = (idx >> 1) & 1
        c = idx & 1
        m = mask
        m &= left if a else (~left & mask)
        m &= center if b else (~center & mask)
        m &= right if c else (~right & mask)
        out |= m
    return out


def shift_int(x: int, shift: int, n: int) -> int:
    """``shift_int(x,s,n)[i] = x[(i-s) mod n]`` (moves right for s > 0)."""
    mask = (1 << n) - 1
    shift %= n
    x &= mask
    if shift == 0:
        return x
    return ((x << shift) | (x >> (n - shift))) & mask


def word_to_int(word: str) -> int:
    """Word index equals cell index: char i is cell i (cell 0 leftmost)."""
    x = 0
    for i, ch in enumerate(word):
        if ch not in ("0", "1"):
            raise ValueError(f"invalid binary word {word!r}")
        if ch == "1":
            x |= 1 << i
    return x


def int_to_word(x: int, n: int) -> str:
    return "".join("1" if (int(x) >> i) & 1 else "0" for i in range(int(n)))


def repeat_word_to_width(word_int: int, p: int, n: int) -> int:
    if n % p:
        raise ValueError("target width must be a multiple of the word period")
    block_mask = (1 << p) - 1
    block = int(word_int) & block_mask
    out = 0
    for b in range(n // p):
        out |= block << (b * p)
    return out


def minimal_spatial_period_int(x: int, p: int) -> int:
    for d in range(1, p + 1):
        if p % d:
            continue
        ok = True
        for i in range(p):
            if ((int(x) >> i) & 1) != ((int(x) >> (i % d)) & 1):
                ok = False
                break
        if ok:
            return d
    return p


def canonical_rotation_int(x: int, p: int) -> int:
    """Lexicographically minimal spatial rotation of the word string."""
    mask = (1 << p) - 1
    best = int(x) & mask
    best_word = int_to_word(best, p)
    for s in range(1, p):
        y = ((int(x) << s) | (int(x) >> (p - s))) & mask
        wy = int_to_word(y, p)
        if wy < best_word:
            best = y
            best_word = wy
    return best


def reflected_rule(rule: int) -> int:
    out = 0
    for idx in range(8):
        l = (idx >> 2) & 1
        c = (idx >> 1) & 1
        h = idx & 1
        if rule_output(rule, l, c, h):
            out |= 1 << (4 * h + 2 * c + l)
    return out


def is_reflection_symmetric(rule: int) -> bool:
    return reflected_rule(rule) == rule


def affine_representation(rule: int) -> Optional[Dict[str, int]]:
    """Return affine GF(2) coefficients if the rule is affine, else None."""
    for a0 in (0, 1):
        for al in (0, 1):
            for ac in (0, 1):
                for ah in (0, 1):
                    ok = True
                    for l in (0, 1):
                        for c in (0, 1):
                            for h in (0, 1):
                                val = a0 ^ (al & l) ^ (ac & c) ^ (ah & h)
                                if val != rule_output(rule, l, c, h):
                                    ok = False
                                    break
                            if not ok:
                                break
                        if not ok:
                            break
                    if ok:
                        return {
                            "constant": a0,
                            "left": al,
                            "center": ac,
                            "right": ah,
                        }
    return None


def defect_cells(x: int, d: int, n: int) -> List[int]:
    return [i for i in range(n) if (d >> i) & 1]


def occupied_cells(row: int) -> List[int]:
    out = []
    x = int(row)
    i = 0
    while x:
        if x & 1:
            out.append(i)
        x >>= 1
        i += 1
    return out


def defect_components_from_int(d: int, n: int) -> List[List[int]]:
    """Maximal cyclic contiguous defect runs of an integer defect row."""
    cells = occupied_cells(d)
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


def cyclic_span(d: int, n: int) -> int:
    """Minimal cyclic span of the occupied support of defect row ``d``."""
    cells = occupied_cells(d)
    if not cells:
        return 0
    if len(cells) == 1:
        return 1
    gaps = [
        (cells[(i + 1) % len(cells)] - cells[i]) % n
        for i in range(len(cells))
    ]
    max_gap = max(gaps)
    if max_gap == 0:
        max_gap = n
    return n - max_gap + 1


def support_shape(d: int, n: int) -> Tuple[int, ...]:
    """Canonical translation-invariant support shape of defect row ``d``.

    The support is anchored at the occupied cell after the largest cyclic gap
    (lexicographically minimal sorted forward offsets).
    """
    cells = occupied_cells(d)
    if not cells:
        return ()
    best = None
    for a in cells:
        offs = tuple(sorted((c - a) % n for c in cells))
        key = (offs[-1], offs)
        if best is None or key < best[0]:
            best = (key, offs)
    return best[1]


# ---------------------------------------------------------------------------
# Background orbits (pure-shift census plus explicit temporal cycles)
# ---------------------------------------------------------------------------


def make_pure_shift_background(rule: int, word_int: int, p: int, s: int) -> Dict:
    if minimal_spatial_period_int(word_int, p) != p:
        raise ValueError("word does not have minimal spatial period p")
    if fast_ring_step(word_int, rule, p) != shift_int(word_int, s, p):
        raise ValueError("background is not an exact pure-shift orbit")
    canon = canonical_rotation_int(word_int, p)
    canon_word = int_to_word(canon, p)
    signed_shift = s if 2 * s <= p else s - p
    temporal_period = p // gcd(p, s) if s else 1
    canonical_words = [
        int_to_word(shift_int(canon, (s * t) % p, p), p)
        for t in range(temporal_period)
    ]
    payload = {
        "rule": int(rule),
        "kind": "pure_shift",
        "p": int(p),
        "canonical_word": canon_word,
        "shift_s": int(s),
        "L": int(temporal_period),
    }
    return {
        "rule": int(rule),
        "kind": "pure_shift",
        "p": int(p),
        "L": int(temporal_period),
        "pure_shift": True,
        "shift_s": int(s),
        "signed_shift": int(signed_shift),
        "canonical_word": canon_word,
        "word_int": canon,
        "canonical_words": canonical_words,
        "canonical_sha256": sha256_json(payload),
    }


def background_from_cycle_words(
    rule: int, words: Sequence[str], canonicalize: bool = True
) -> Dict:
    """Build a background record from a declared exact temporal cycle."""
    if not words:
        raise ValueError("empty cycle")
    p = len(words[0])
    ints = [word_to_int(w) for w in words]
    if any(len(w) != p for w in words):
        raise ValueError("cycle words differ in length")
    if any(minimal_spatial_period_int(x, p) != p for x in ints):
        raise ValueError("cycle word lacks minimal spatial period p")
    for t in range(len(ints)):
        if fast_ring_step(ints[t], rule, p) != ints[(t + 1) % len(ints)]:
            raise ValueError("declared words are not an exact F_R cycle")
    if canonicalize:
        # Uniform spatial rotation, then temporal origin.
        best_rot = None
        for r in range(p):
            rot = [shift_int(x, r, p) for x in ints]
            key = tuple(int_to_word(x, p) for x in rot)
            if best_rot is None or key < best_rot[0]:
                best_rot = (key, rot)
        rot_ints = best_rot[1]
        best_cyc = None
        for u in range(len(rot_ints)):
            cyc = [
                int_to_word(rot_ints[(t + u) % len(rot_ints)], p)
                for t in range(len(rot_ints))
            ]
            key = tuple(cyc)
            if best_cyc is None or key < best_cyc[0]:
                best_cyc = (key, cyc)
        cycle_words = list(best_cyc[1])
    else:
        cycle_words = list(words)
    canon0 = word_to_int(cycle_words[0])
    pure = fast_ring_step(canon0, rule, p)
    shift_s = None
    for s in range(p):
        if shift_int(canon0, s, p) == pure:
            shift_s = s
            break
    expected_L = (p // gcd(p, shift_s) if shift_s else 1) if shift_s is not None else None
    pure_shift = (
        shift_s is not None
        and len(cycle_words) == expected_L
        and all(
            cycle_words[t]
            == int_to_word(shift_int(canon0, (shift_s * t) % p, p), p)
            for t in range(len(cycle_words))
        )
    )
    payload = {
        "rule": int(rule),
        "kind": "pure_shift" if pure_shift else "temporal_cycle",
        "p": int(p),
        "canonical_word": cycle_words[0],
        "canonical_words": cycle_words,
        "shift_s": shift_s if pure_shift else None,
    }
    return {
        "rule": int(rule),
        "kind": "pure_shift" if pure_shift else "temporal_cycle",
        "p": int(p),
        "L": len(cycle_words),
        "pure_shift": bool(pure_shift),
        "shift_s": shift_s if pure_shift else None,
        "signed_shift": None
        if not pure_shift
        else (shift_s if 2 * shift_s <= p else shift_s - p),
        "canonical_word": cycle_words[0],
        "word_int": canon0,
        "canonical_words": cycle_words,
        "canonical_sha256": sha256_json(payload),
    }


def declared_rule54_general_background() -> Dict:
    """Declared Rule-54 general temporal 4-cycle (Round-14 baseline)."""
    bg = background_from_cycle_words(
        54, list(RULE54_BACKGROUND_WORDS), canonicalize=False
    )
    if bg["pure_shift"]:
        raise ValueError("declared Rule-54 general cycle must not be pure-shift")
    return bg


def enumerate_pure_shift_backgrounds(rule: int, p_max: Optional[int] = None) -> Dict:
    p_max = int(CAPS["background"]["p_max"] if p_max is None else p_max)
    orbits: Dict[Tuple[int, int], Dict] = {}
    states_enumerated = 0
    raw_words = 0
    for p in range(1, p_max + 1):
        states_enumerated += 1 << p
        seen = set()
        for x in range(1 << p):
            if x in seen:
                continue
            mask = (1 << p) - 1
            rotations = set()
            for s in range(p):
                rotations.add(((x << s) | (x >> (p - s))) & mask)
            seen.update(rotations)
            if minimal_spatial_period_int(x, p) != p:
                continue
            f = fast_ring_step(x, rule, p)
            shift_s = None
            for s in range(p):
                if shift_int(x, s, p) == f:
                    shift_s = s
                    break
            if shift_s is None:
                continue
            raw_words += 1
            canon = canonical_rotation_int(x, p)
            if (p, canon) in orbits:
                continue
            orbits[(p, canon)] = make_pure_shift_background(rule, x, p, shift_s)
    ordered = sorted(
        orbits.values(),
        key=lambda bg: (int(bg["p"]), str(bg["canonical_word"])),
    )
    return {
        "rule": int(rule),
        "p_max": p_max,
        "states_enumerated": states_enumerated,
        "pure_shift_raw_words": raw_words,
        "orbits_total": len(ordered),
        "orbits": ordered,
    }


def background_rows(
    background: Dict, n: int, horizon: int, offset: int = 0
) -> List[int]:
    """Exact rows B_{offset}, ..., B_{offset+horizon} repeated to width n."""
    p = int(background["p"])
    if n % p:
        raise ValueError("ring width must be a multiple of the background period")
    words = background["canonical_words"]
    period = len(words)
    if background["pure_shift"]:
        base = repeat_word_to_width(word_to_int(words[0]), p, n)
        s = int(background["shift_s"])
        return [
            shift_int(base, (s * (offset + t)) % p, n)
            for t in range(horizon + 1)
        ]
    rows = []
    for t in range(horizon + 1):
        w = word_to_int(words[(offset + t) % period])
        rows.append(repeat_word_to_width(w, p, n))
    return rows


def background_word_at(background: Dict, offset: int) -> str:
    words = background["canonical_words"]
    return str(words[offset % len(words)])


def ring_width_for_background(background: Dict, width_min: int) -> int:
    p = int(background["p"])
    return p * ((int(width_min) + p - 1) // p)


# ---------------------------------------------------------------------------
# Bounded localized species discovery
# ---------------------------------------------------------------------------


def find_rigid_cycle(
    d_rows: Sequence[int],
    n: int,
    q_max: int,
    min_checks: int,
    span_max: int,
    t0_max: int,
) -> Optional[Dict]:
    """Find ``D_{t+q} = shift_d(D_t)`` for ``min_checks`` consecutive times."""
    horizon = len(d_rows) - 1
    best = None
    limit_t0 = min(int(t0_max), horizon)
    for t0 in range(limit_t0 + 1):
        for q in range(1, int(q_max) + 1):
            if t0 + q + int(min_checks) - 1 > horizon:
                continue
            cur = d_rows[t0]
            nxt = d_rows[t0 + q]
            if cur == 0 or nxt == 0:
                continue
            pos_c = occupied_cells(cur)
            pos_n = occupied_cells(nxt)
            if not pos_c or not pos_n:
                continue
            d = (pos_n[0] - pos_c[0]) % n
            if d > n // 2:
                d -= n
            if shift_int(cur, d, n) != nxt:
                continue
            ok = True
            span = 0
            checks = 0
            for t in range(t0, t0 + int(min_checks)):
                if t + q > horizon:
                    ok = False
                    break
                a = d_rows[t]
                b = d_rows[t + q]
                if a == 0 or b == 0 or shift_int(a, d, n) != b:
                    ok = False
                    break
                sp = cyclic_span(a, n)
                if sp > span:
                    span = sp
                checks += 1
            if not ok or checks < int(min_checks) or span > int(span_max):
                continue
            score = (t0, q, abs(d), d)
            if best is None or score < best["score"]:
                best = {
                    "score": score,
                    "t0": t0,
                    "q": q,
                    "d": d,
                    "checks": checks,
                    "span": span,
                }
    return best


def _canonical_cycle(
    shapes: Sequence[Sequence[int]], steps: Sequence[int]
) -> Tuple[List[List[int]], List[int]]:
    q = len(shapes)
    if q == 0:
        return [], []
    best = None
    for u in range(q):
        sh = [list(shapes[(i + u) % q]) for i in range(q)]
        st = [int(steps[(i + u) % q]) for i in range(q)]
        key = (tuple(tuple(x) for x in sh), tuple(st))
        if best is None or key < best[0]:
            best = (key, sh, st)
    return best[1], best[2]


def species_payload(
    rule: int,
    background: Dict,
    q: int,
    d: int,
    shapes: Sequence[Sequence[int]],
    steps: Sequence[int],
) -> Dict:
    width = max((max(sh) + 1 for sh in shapes if sh), default=0)
    return {
        "rule": int(rule),
        "background_canonical_sha256": background["canonical_sha256"],
        "background_kind": background["kind"],
        "background_p": int(background["p"]),
        "background_L": int(background["L"]),
        "background_word": background["canonical_word"],
        "q": int(q),
        "d": int(d),
        "reduced_velocity": f"{int(d)}/{int(q)}",
        "shapes": [list(int(o) for o in sh) for sh in shapes],
        "steps": [int(x) for x in steps],
        "minimal_window_width": int(width),
        "readout": "defect_support_cycle_v1",
        "reflection_declared": False,
    }


def canonicalize_species(
    rule: int,
    background: Dict,
    t0: int,
    q: int,
    d: int,
    d_rows: Sequence[int],
    n: int,
) -> Dict:
    shapes: List[List[int]] = []
    anchors: List[int] = []
    for r in range(int(q)):
        row = d_rows[int(t0) + r]
        shape = support_shape(row, n)
        if not shape:
            raise ValueError("empty defect support in species phase")
        shapes.append(list(shape))
        # anchor = occupied cell after the largest gap (support_shape anchor).
        cells = occupied_cells(row)
        best = None
        for a in cells:
            offs = tuple(sorted((c - a) % n for c in cells))
            if offs == shape:
                best = a
                break
        anchors.append(int(best))
    steps: List[int] = []
    for r in range(int(q) - 1):
        steps.append(anchors[r + 1] - anchors[r])
    steps.append(anchors[0] + int(d) - anchors[q - 1])
    if sum(steps) != int(d):
        raise ValueError("anchor step sum does not equal displacement")
    shapes, steps = _canonical_cycle(shapes, steps)
    payload = species_payload(rule, background, q, d, shapes, steps)
    digest = sha256_json(payload)
    return {
        "id": f"R{int(rule)}-{digest[:12]}",
        "canonical_sha256": digest,
        "payload": payload,
        "q": int(q),
        "d": int(d),
        "reduced_velocity": f"{int(d)}/{int(q)}",
        "minimal_window_width": int(payload["minimal_window_width"]),
        "shapes": shapes,
        "steps": steps,
    }


def scan_species_on_background(
    rule: int,
    background: Dict,
    caps: Optional[Dict[str, object]] = None,
) -> Dict:
    """Bounded seed scan for rigid localized defect species on one background."""
    c = dict(CAPS["species_scan"] if caps is None else caps)
    p = int(background["p"])
    n = ring_width_for_background(background, int(c["ring_width_min"]))
    center = (n // 2 // p) * p
    horizon = int(c["horizon"])
    b_rows = background_rows(background, n, horizon)
    base = b_rows[0]
    species: Dict[str, Dict] = {}
    seeds_tested = 0
    seeds_accepted = 0
    consistency_failures = 0
    for length in range(1, int(c["seed_len_max"]) + 1):
        for offset in range(p):
            pos = center + offset
            block_mask = ((1 << length) - 1) << pos
            bg_block = (base >> pos) & ((1 << length) - 1)
            for bits in range(1 << length):
                if bits == bg_block:
                    continue
                seeds_tested += 1
                init = (base & ~block_mask) | (bits << pos)
                cur = init
                d_rows = [init ^ base]
                for t in range(horizon):
                    cur = fast_ring_step(cur, rule, n)
                    d_rows.append(cur ^ b_rows[t + 1])
                found = find_rigid_cycle(
                    d_rows,
                    n,
                    int(c["q_max"]),
                    int(c["min_checks"]),
                    int(c["span_max"]),
                    int(c["t0_max"]),
                )
                if found is None:
                    continue
                seeds_accepted += 1
                rep = canonicalize_species(
                    rule,
                    background,
                    int(found["t0"]),
                    int(found["q"]),
                    int(found["d"]),
                    d_rows,
                    n,
                )
                sid = rep["id"]
                if sid not in species:
                    species[sid] = {
                        "rep": rep,
                        "occurrences": 1,
                        "first_hit": {
                            "seed_len": length,
                            "seed_bits_int": bits,
                            "seed_offset": offset,
                            "t0": int(found["t0"]),
                            "q": int(found["q"]),
                            "d": int(found["d"]),
                            "ring_width": n,
                            "checks": int(found["checks"]),
                        },
                        "witness": {
                            "ring_width": n,
                            "initial_row": init,
                            "horizon": horizon,
                            "background_sha256": background["canonical_sha256"],
                        },
                    }
                else:
                    rec = species[sid]
                    rec["occurrences"] = int(rec["occurrences"]) + 1
                    if canonical_json(rec["rep"]["payload"]) != canonical_json(
                        rep["payload"]
                    ):
                        consistency_failures += 1
    return {
        "rule": int(rule),
        "background_canonical_sha256": background["canonical_sha256"],
        "ring_width": n,
        "caps": c,
        "seeds_tested": seeds_tested,
        "seeds_accepted": seeds_accepted,
        "species_count": len(species),
        "patch_consistency_failures": consistency_failures,
        "species": species,
    }


def select_primary_background(
    rule: int,
    census: Optional[Dict] = None,
    caps: Optional[Dict[str, object]] = None,
) -> Dict:
    """Scan bounded pure-shift orbits and select the primary background."""
    bg_caps = CAPS["background"] if caps is None else caps
    census = enumerate_pure_shift_backgrounds(rule) if census is None else census
    orbits = list(census["orbits"])[: int(bg_caps["backgrounds_scan_max"])]
    rows = []
    best = None
    for bg in orbits:
        scan = scan_species_on_background(rule, bg)
        vel_classes = sorted(
            {rec["rep"]["reduced_velocity"] for rec in scan["species"].values()}
        )
        key = (
            len(vel_classes),
            int(scan["species_count"]),
            -int(bg["p"]),
            tuple(-ord(ch) for ch in str(bg["canonical_word"])),
        )
        row = {
            "p": int(bg["p"]),
            "L": int(bg["L"]),
            "pure_shift": bool(bg["pure_shift"]),
            "shift_s": bg.get("shift_s"),
            "signed_shift": bg.get("signed_shift"),
            "canonical_word": bg["canonical_word"],
            "canonical_sha256": bg["canonical_sha256"],
            "species_count": int(scan["species_count"]),
            "velocity_class_count": len(vel_classes),
            "velocity_classes": vel_classes,
            "seeds_tested": int(scan["seeds_tested"]),
            "seeds_accepted": int(scan["seeds_accepted"]),
        }
        rows.append(row)
        if best is None or key > best["score"]:
            best = {
                "score": key,
                "background": bg,
                "scan": scan,
                "velocity_classes": vel_classes,
            }
    if best is None:
        raise ValueError(f"no pure-shift background orbit for rule {rule}")
    return {
        "rule": int(rule),
        "census_stats": {
            "p_max": int(census["p_max"]),
            "states_enumerated": int(census["states_enumerated"]),
            "orbits_total": int(census["orbits_total"]),
        },
        "background_scan": rows,
        "backgrounds_scanned": len(orbits),
        "backgrounds_skipped": int(census["orbits_total"]) - len(orbits),
        "primary_background": best["background"],
        "primary_score": {
            "velocity_class_count": int(best["score"][0]),
            "species_count": int(best["score"][1]),
            "negative_p": int(best["score"][2]),
            "velocity_classes": best["velocity_classes"],
        },
        "seeds_tested": int(best["scan"]["seeds_tested"]),
        "seeds_accepted": int(best["scan"]["seeds_accepted"]),
        "patch_consistency_failures": int(best["scan"]["patch_consistency_failures"]),
        "species": best["scan"]["species"],
        "ring_width": int(best["scan"]["ring_width"]),
    }


# ---------------------------------------------------------------------------
# Homeostatic criteria harness: target matching, damage, uptake, overgrowth,
# fluctuations and exact category logic
# ---------------------------------------------------------------------------


def shape_and_anchor(d: int, n: int) -> Tuple[Tuple[int, ...], Optional[int]]:
    """Return ``(support_shape, anchor_cell)`` for a defect row."""
    cells = occupied_cells(d)
    if not cells:
        return (), None
    best = None
    for a in cells:
        offs = tuple(sorted((c - a) % n for c in cells))
        key = (offs[-1], offs)
        if best is None or key < best[0]:
            best = (key, offs, a)
    return best[1], best[2]


def match_phase_at(
    d_rows: Sequence[int],
    t: int,
    rep: Dict,
    n: int,
    lookahead: int,
) -> Optional[int]:
    """Return target phase index if ``D_t`` lies on the target cycle."""
    shape_list = [tuple(sh) for sh in rep["shapes"]]
    steps = [int(x) for x in rep["steps"]]
    q = int(rep["q"])
    # Background-point target: empty defect support.
    if q == 1 and len(shape_list[0]) == 0:
        for r in range(0, lookahead + 1):
            if t + r >= len(d_rows):
                return None
            if d_rows[t + r] != 0:
                return None
        return 0
    sh, anc = shape_and_anchor(d_rows[t], n)
    if not sh:
        return None
    for ph, tsh in enumerate(shape_list):
        if sh != tsh:
            continue
        ok = True
        prev_anc = anc
        for r in range(1, lookahead + 1):
            if t + r >= len(d_rows):
                ok = False
                break
            sh2, anc2 = shape_and_anchor(d_rows[t + r], n)
            if sh2 != shape_list[(ph + r) % q]:
                ok = False
                break
            if anc2 is None or prev_anc is None:
                ok = False
                break
            if (anc2 - prev_anc) % n != steps[(ph + r - 1) % q] % n:
                ok = False
                break
            prev_anc = anc2
        if ok:
            return ph
    return None


def simulate_rows(
    rule: int,
    x0: int,
    n: int,
    steps: int,
) -> List[int]:
    rows = [int(x0)]
    x = int(x0)
    for _ in range(steps):
        x = fast_ring_step(x, rule, n)
        rows.append(x)
    return rows


def defect_rows_for(
    xs: Sequence[int], bs: Sequence[int]
) -> List[int]:
    return [int(a) ^ int(b) for a, b in zip(xs, bs)]


def classify_trajectory(
    rule: int,
    background: Dict,
    rep: Dict,
    x0: int,
    bg_offset: int,
    n: int,
    horizon: int,
    caps: Optional[Dict[str, object]] = None,
) -> Dict:
    """Exact bounded outcome of a trajectory relative to a target class."""
    c = CAPS["organization"] if caps is None else caps
    lookahead = int(c["match_lookahead"])
    max_span = int(c["delocalized_span_cap"])
    xs = simulate_rows(rule, x0, n, horizon + lookahead)
    bs = background_rows(background, n, horizon + lookahead, offset=bg_offset)
    d_rows = defect_rows_for(xs, bs)
    match_times: List[int] = []
    for t in range(horizon + 1):
        ph = match_phase_at(d_rows, t, rep, n, lookahead)
        if ph is not None:
            match_times.append(t)
    background_time = next((t for t in range(horizon + 1) if d_rows[t] == 0), None)
    spans = [cyclic_span(d_rows[t], n) for t in range(horizon + 1)]
    spreading_time = next(
        (t for t in range(horizon + 1) if spans[t] > max_span), None
    )
    if match_times:
        outcome = "target"
        detail = {"first_match_time": match_times[0], "match_count": len(match_times)}
    elif background_time is not None:
        outcome = "background"
        detail = {"background_time": background_time}
    elif spreading_time is not None:
        outcome = "spreading"
        detail = {"spreading_time": spreading_time, "max_span": max(spans)}
    else:
        found = find_rigid_cycle(
            d_rows[: horizon + 1],
            n,
            q_max=8,
            min_checks=6,
            span_max=max_span,
            t0_max=horizon,
        )
        if found is not None:
            outcome = "other_localized_cycle"
            detail = {
                "q": int(found["q"]),
                "d": int(found["d"]),
                "span": int(found["span"]),
                "t0": int(found["t0"]),
            }
        else:
            outcome = "cap_unresolved"
            detail = {"max_span": max(spans)}
    return {
        "outcome": outcome,
        "detail": detail,
        "max_span": max(spans),
        "final_span": spans[horizon],
    }


def persistence_check(
    rule: int,
    background: Dict,
    rep: Dict,
    x0: int,
    bg_offset: int,
    n: int,
    horizon: int,
    caps: Optional[Dict[str, object]] = None,
) -> Dict:
    c = CAPS["organization"] if caps is None else caps
    lookahead = int(c["match_lookahead"])
    xs = simulate_rows(rule, x0, n, horizon + lookahead)
    bs = background_rows(background, n, horizon + lookahead, offset=bg_offset)
    d_rows = defect_rows_for(xs, bs)
    checks = 0
    failures = 0
    match_count = 0
    for t in range(horizon + 1):
        checks += 1
        if match_phase_at(d_rows, t, rep, n, lookahead) is not None:
            match_count += 1
        else:
            failures += 1
    return {
        "checks": checks,
        "match_count": match_count,
        "failures": failures,
        "persistent": failures == 0,
        "horizon": horizon,
    }


def _phase_state(
    rule: int,
    background: Dict,
    n: int,
    d_rows: Sequence[int],
    t_abs: int,
) -> Tuple[int, int, int]:
    """State row, background offset and defect row at absolute time t_abs."""
    L = int(background["L"])
    offset = int(t_abs) % L
    b0 = background_rows(background, n, 0, offset=offset)[0]
    d = int(d_rows[t_abs])
    return d ^ b0, offset, d


def _hull_cells(anchor: int, shape: Sequence[int], n: int) -> List[int]:
    return [(int(anchor) + int(o)) % n for o in shape]


def _damage_scenarios(d: int, anchor: int, shape: Sequence[int], n: int) -> List[Dict]:
    cells = _hull_cells(anchor, shape, n)
    out = []
    first = cells[0]
    last = cells[-1]
    out.append({"name": "flip_first", "cells": [first]})
    if last != first:
        out.append({"name": "flip_last", "cells": [last]})
    comps = defect_components_from_int(d, n)
    if len(comps) > 1:
        comp_cells = sorted(set(c % n for c in comps[0]))
        out.append({"name": "delete_first_component", "cells": comp_cells})
    return out


def _injection_cell(
    anchor: int, shape: Sequence[int], n: int, side: str, gap: int
) -> int:
    if shape:
        hull_end = (int(anchor) + int(shape[-1])) % n
    else:
        hull_end = int(anchor)
    if side == "right":
        return (hull_end + int(gap)) % n
    if side == "left":
        return (int(anchor) - int(gap)) % n
    raise ValueError(side)


def evaluate_species_construct(
    rule: int,
    background: Dict,
    species_rec: Dict,
    caps: Optional[Dict[str, object]] = None,
    external_growth_witness_override: bool = False,
) -> Dict:
    """Apply the declared homeostatic test suite to one species construct."""
    c = CAPS["organization"] if caps is None else caps
    w = species_rec["witness"]
    n = int(w["ring_width"])
    disc_horizon = int(w["horizon"])
    init = int(w["initial_row"])
    rep = species_rec["rep"]
    q = int(rep["q"])
    t0 = int(species_rec["first_hit"]["t0"])
    bg0 = background_rows(background, n, disc_horizon)
    cur = init
    d_rows = [init ^ bg0[0]]
    for t in range(disc_horizon):
        cur = fast_ring_step(cur, rule, n)
        d_rows.append(cur ^ bg0[t + 1])
    if t0 + q > len(d_rows):
        raise ValueError("species witness trajectory too short for its cycle")
    phases_tested = min(q, int(c["max_phases_tested"]))
    lookahead = int(c["match_lookahead"])
    max_span = int(c["delocalized_span_cap"])

    phase_records = []
    for ph in range(phases_tested):
        t_abs = t0 + ph
        x0, offset, d_phase = _phase_state(rule, background, n, d_rows, t_abs)
        shape, anchor = shape_and_anchor(d_phase, n)
        if anchor is None:
            raise ValueError("empty defect support in species phase")
        phase_records.append(
            {
                "phase": ph,
                "bg_offset": offset,
                "x0": x0,
                "d": d_phase,
                "shape": shape,
                "anchor": anchor,
            }
        )

    # Persistence from the first cycle phase state.
    ph0 = phase_records[0]
    pers = persistence_check(
        rule,
        background,
        rep,
        ph0["x0"],
        ph0["bg_offset"],
        n,
        int(c["horizon"]),
        caps,
    )

    damage_trials = []
    autonomous_restoration = False
    external_restoration_witness = False
    external_witness_record = None
    injection_matrix = []
    excess_outcomes = []
    unresolved_count = 0
    injection_other_localized_count = 0
    for pr in phase_records:
        ph = pr["phase"]
        x0 = pr["x0"]
        d_phase = pr["d"]
        shape = pr["shape"]
        anchor = pr["anchor"]
        off = pr["bg_offset"]
        dam_outcomes = []
        for dam in _damage_scenarios(d_phase, anchor, shape, n):
            xd = x0
            for cell in dam["cells"]:
                xd ^= 1 << (int(cell) % n)
            res = classify_trajectory(
                rule, background, rep, xd, off, n, int(c["recovery_horizon"]), caps
            )
            dam_outcomes.append({"scenario": dam["name"], "cells": dam["cells"], **res})
            if res["outcome"] == "target":
                autonomous_restoration = True
            if res["outcome"] == "cap_unresolved":
                unresolved_count += 1
        damage_trials.append({"phase": ph, "trials": dam_outcomes})

        # External restoration counterfactual: flip_first damage + one injected
        # resource cell at the declared right gap restores target while the
        # same damage without injection does not.  Restricted to compound
        # targets (>=3 defect cells) so that injecting an unrelated particle to
        # replace a deleted single particle is not scored as restoration.
        first_trial = dam_outcomes[0]
        compound_target = max((len(sh) for sh in rep["shapes"]), default=0) >= 3
        if compound_target and first_trial["outcome"] != "target":
            cell = _injection_cell(
                anchor, shape, n, "right", int(c["external_restoration_gap"])
            )
            xd = x0 ^ (1 << anchor) ^ (1 << (cell % n))
            res = classify_trajectory(
                rule, background, rep, xd, off, n, int(c["recovery_horizon"]), caps
            )
            if res["outcome"] == "target":
                external_restoration_witness = True
                if external_witness_record is None:
                    external_witness_record = {
                        "phase": ph,
                        "damage": "flip_first",
                        "damage_cell": anchor,
                        "injected_cell": cell,
                        "outcome": "target",
                    }
            if res["outcome"] == "cap_unresolved":
                unresolved_count += 1

        # Resource uptake / refusal outcomes (intact target + one resource cell).
        inj_outcomes = []
        for side in c["resource_sides"]:
            for gap in c["resource_gaps"]:
                cell = _injection_cell(anchor, shape, n, str(side), int(gap))
                xi = x0 ^ (1 << (cell % n))
                res = classify_trajectory(
                    rule, background, rep, xi, off, n, int(c["injection_horizon"]), caps
                )
                inj_outcomes.append(
                    {"side": str(side), "gap": int(gap), "cell": int(cell), **res}
                )
                if res["outcome"] == "other_localized_cycle":
                    injection_other_localized_count += 1
                if res["outcome"] == "cap_unresolved":
                    unresolved_count += 1
        injection_matrix.append({"phase": ph, "trials": inj_outcomes})

        # Excess resource block.
        ex_start = _injection_cell(
            anchor, shape, n, "right", int(c["resource_gaps"][0])
        )
        xe = x0
        for i in range(int(c["excess_block_len"])):
            xe ^= 1 << ((ex_start + i) % n)
        res = classify_trajectory(
            rule, background, rep, xe, off, n, int(c["injection_horizon"]), caps
        )
        excess_outcomes.append({"phase": ph, **res})
        if res["outcome"] == "cap_unresolved":
            unresolved_count += 1

    # Internal-state-conditioned uptake: same declared injection scenario has
    # both target (refusal/neutral) and non-target outcomes across phases.
    state_conditioned_uptake = False
    state_conditioning_witness = None
    if len(injection_matrix) >= 2:
        keys = [
            (t["side"], t["gap"])
            for t in injection_matrix[0]["trials"]
        ]
        for side, gap in keys:
            outcomes = {}
            for row in injection_matrix:
                for t in row["trials"]:
                    if t["side"] == side and t["gap"] == gap:
                        outcomes[row["phase"]] = t["outcome"]
            vals = set(outcomes.values())
            if "target" in vals and any(v != "target" for v in vals):
                state_conditioned_uptake = True
                if state_conditioning_witness is None:
                    state_conditioning_witness = {
                        "side": side,
                        "gap": gap,
                        "phase_outcomes": outcomes,
                    }
                break

    overgrowth_resistance = bool(
        excess_outcomes
        and all(e["outcome"] == "target" for e in excess_outcomes)
    )

    # Sustained deterministic disturbance schedule (no corrective actuator):
    # single-cell flips at separated cells outside the hull, one per window.
    rounds = int(c["fluctuation_rounds"])
    stride = int(c["fluctuation_stride"])
    total = rounds * stride
    shape0 = ph0["shape"]
    anchor0 = ph0["anchor"]
    flip_cells = [
        _injection_cell(anchor0, shape0, n, "right", int(c["fluctuation_gap"]))
        + int(c["fluctuation_separation"]) * r
        for r in range(rounds)
    ]
    flip_cells = [cell % n for cell in flip_cells]
    xs = []
    x = ph0["x0"]
    for t in range(total + lookahead + 1):
        if t < total and t % stride == 0:
            r = t // stride
            x ^= 1 << flip_cells[r]
        xs.append(x)
        if t < total + lookahead:
            x = fast_ring_step(x, rule, n)
    bs = background_rows(background, n, total + lookahead, offset=ph0["bg_offset"])
    fl_d_rows = defect_rows_for(xs, bs)
    fluct_rounds = []
    for r in range(rounds):
        end = (r + 1) * stride - 1
        rec_times = []
        for t in range(r * stride, end + 1):
            if match_phase_at(fl_d_rows, t, rep, n, 0) is not None:
                rec_times.append(t)
        recovered = bool(rec_times) and (
            match_phase_at(fl_d_rows, end, rep, n, 0) is not None
        )
        fluct_rounds.append(
            {
                "round": r,
                "flip_cell": flip_cells[r],
                "window": [r * stride, end],
                "recovered": recovered,
                "first_recovery_time": rec_times[0] if rec_times else None,
            }
        )
    fluctuation_persistence = all(r["recovered"] for r in fluct_rounds)

    record = {
        "rule": int(rule),
        "construct_id": species_rec["rep"]["id"],
        "construct_kind": "species",
        "background": {
            "kind": background["kind"],
            "p": int(background["p"]),
            "L": int(background["L"]),
            "canonical_word": background["canonical_word"],
            "canonical_sha256": background["canonical_sha256"],
        },
        "rep": {
            "id": rep["id"],
            "q": int(rep["q"]),
            "d": int(rep["d"]),
            "reduced_velocity": rep["reduced_velocity"],
            "shapes": [list(sh) for sh in rep["shapes"]],
            "steps": [int(s) for s in rep["steps"]],
            "minimal_window_width": int(rep["minimal_window_width"]),
            "canonical_sha256": rep["canonical_sha256"],
        },
        "ring_width": n,
        "phases_tested": phases_tested,
        "persistence": pers,
        "damage_trials": damage_trials,
        "injection_matrix": injection_matrix,
        "excess_outcomes": excess_outcomes,
        "external_restoration_witness": external_restoration_witness,
        "external_restoration_witness_record": external_witness_record,
        "external_growth_witness": bool(external_growth_witness_override),
        "injection_other_localized_count": injection_other_localized_count,
        "state_conditioned_uptake": state_conditioned_uptake,
        "state_conditioning_witness": state_conditioning_witness,
        "overgrowth_resistance": overgrowth_resistance,
        "fluctuation_persistence": bool(fluctuation_persistence),
        "fluctuation_rounds": fluct_rounds,
        "unresolved_outcome_count": unresolved_count,
        "criteria": {
            "persistent": bool(pers["persistent"]),
            "autonomous_restoration": bool(autonomous_restoration),
            "state_conditioned_uptake": bool(state_conditioned_uptake),
            "overgrowth_resistance": bool(overgrowth_resistance),
            "fluctuation_persistence": bool(fluctuation_persistence),
            "external_restoration_witness": bool(external_restoration_witness),
            "external_growth_witness": bool(external_growth_witness_override),
            "unresolved_outcome_count": int(unresolved_count),
        },
    }
    record["category"] = classify_construct(record["criteria"])
    return record


def evaluate_background_point_construct(
    rule: int,
    background: Dict,
    caps: Optional[Dict[str, object]] = None,
) -> Dict:
    """Evaluate the empty-defect (background) target class of one background."""
    c = CAPS["organization"] if caps is None else caps
    p = int(background["p"])
    n = ring_width_for_background(background, int(c["ring_width_min"]))
    center = (n // 2 // p) * p
    rep = {
        "id": f"BG-R{int(rule)}-{background['canonical_sha256'][:12]}",
        "q": 1,
        "d": 0,
        "reduced_velocity": "0/1",
        "shapes": [[]],
        "steps": [0],
        "minimal_window_width": 0,
        "canonical_sha256": background["canonical_sha256"],
    }
    b0 = background_rows(background, n, 0, offset=0)[0]
    ph = {"phase": 0, "bg_offset": 0, "x0": b0, "d": 0, "shape": (), "anchor": center}
    pers = persistence_check(
        rule, background, rep, b0, 0, n, int(c["horizon"]), caps
    )
    damage_trials = []
    autonomous_restoration = False
    external_restoration_witness = False
    external_witness_record = None
    injection_matrix = []
    excess_outcomes = []
    unresolved_count = 0
    for r in range(p):
        cell = (center + r) % n
        xd = b0 ^ (1 << cell)
        res = classify_trajectory(
            rule, background, rep, xd, 0, n, int(c["recovery_horizon"]), caps
        )
        damage_trials.append(
            {"phase": 0, "residue": r, "cells": [cell], "scenario": "single_flip", **res}
        )
        if res["outcome"] == "target":
            autonomous_restoration = True
        if res["outcome"] == "cap_unresolved":
            unresolved_count += 1
        # External restoration is not scored for the empty-defect background
        # point: with no compound target, an injected defect that cancels the
        # damage would be indistinguishable from trivial replacement.
    # Injection matrix over residues and right/left gaps.
    for r in range(p):
        anchor = center + r
        inj = []
        for side in c["resource_sides"]:
            for gap in c["resource_gaps"]:
                cell = _injection_cell(anchor, (), n, str(side), int(gap))
                xi = b0 ^ (1 << cell)
                res = classify_trajectory(
                    rule, background, rep, xi, 0, n, int(c["injection_horizon"]), caps
                )
                inj.append(
                    {"side": str(side), "gap": int(gap), "cell": int(cell), **res}
                )
                if res["outcome"] == "cap_unresolved":
                    unresolved_count += 1
        injection_matrix.append({"phase": 0, "residue": r, "trials": inj})
    state_conditioned_uptake = False
    state_conditioning_witness = None
    if p >= 2:
        keys = [
            (t["side"], t["gap"]) for t in injection_matrix[0]["trials"]
        ]
        for side, gap in keys:
            outcomes = {}
            for row in injection_matrix:
                for t in row["trials"]:
                    if t["side"] == side and t["gap"] == gap:
                        outcomes[row["residue"]] = t["outcome"]
            vals = set(outcomes.values())
            if "target" in vals and any(v != "target" for v in vals):
                state_conditioned_uptake = True
                if state_conditioning_witness is None:
                    state_conditioning_witness = {
                        "side": side,
                        "gap": gap,
                        "residue_outcomes": outcomes,
                    }
                break
    # Excess block on the declared first residue.
    ex_start = (center + int(c["resource_gaps"][0])) % n
    xe = b0
    for i in range(int(c["excess_block_len"])):
        xe ^= 1 << ((ex_start + i) % n)
    res = classify_trajectory(
        rule, background, rep, xe, 0, n, int(c["injection_horizon"]), caps
    )
    excess_outcomes.append({"phase": 0, **res})
    if res["outcome"] == "cap_unresolved":
        unresolved_count += 1
    overgrowth_resistance = all(e["outcome"] == "target" for e in excess_outcomes)
    # Sustained single-cell fluctuation schedule at separated cells.
    rounds = int(c["fluctuation_rounds"])
    stride = int(c["fluctuation_stride"])
    total = rounds * stride
    lookahead = int(c["match_lookahead"])
    flip_cells = [
        (center + int(c["fluctuation_separation"]) * r) % n for r in range(rounds)
    ]
    xs = []
    x = b0
    for t in range(total + lookahead + 1):
        if t < total and t % stride == 0:
            r = t // stride
            x ^= 1 << flip_cells[r]
        xs.append(x)
        if t < total + lookahead:
            x = fast_ring_step(x, rule, n)
    bs = background_rows(background, n, total + lookahead, offset=0)
    fl_d = defect_rows_for(xs, bs)
    fluct_rounds = []
    for r in range(rounds):
        end = (r + 1) * stride - 1
        rec_times = []
        for t in range(r * stride, end + 1):
            if match_phase_at(fl_d, t, rep, n, 0) is not None:
                rec_times.append(t)
        recovered = bool(rec_times) and (
            match_phase_at(fl_d, end, rep, n, 0) is not None
        )
        fluct_rounds.append(
            {
                "round": r,
                "flip_cell": flip_cells[r],
                "window": [r * stride, end],
                "recovered": recovered,
                "first_recovery_time": rec_times[0] if rec_times else None,
            }
        )
    fluctuation_persistence = all(r["recovered"] for r in fluct_rounds)
    record = {
        "rule": int(rule),
        "construct_id": rep["id"],
        "construct_kind": "background_point",
        "background": {
            "kind": background["kind"],
            "p": int(background["p"]),
            "L": int(background["L"]),
            "canonical_word": background["canonical_word"],
            "canonical_sha256": background["canonical_sha256"],
        },
        "rep": {
            "id": rep["id"],
            "q": 1,
            "d": 0,
            "reduced_velocity": "0/1",
            "shapes": [[]],
            "steps": [0],
            "minimal_window_width": 0,
            "canonical_sha256": rep["canonical_sha256"],
        },
        "ring_width": n,
        "phases_tested": p,
        "persistence": pers,
        "damage_trials": damage_trials,
        "injection_matrix": injection_matrix,
        "excess_outcomes": excess_outcomes,
        "external_restoration_witness": external_restoration_witness,
        "external_restoration_witness_record": external_witness_record,
        "external_growth_witness": False,
        "state_conditioned_uptake": state_conditioned_uptake,
        "state_conditioning_witness": state_conditioning_witness,
        "overgrowth_resistance": overgrowth_resistance,
        "fluctuation_persistence": bool(fluctuation_persistence),
        "fluctuation_rounds": fluct_rounds,
        "unresolved_outcome_count": unresolved_count,
        "criteria": {
            "persistent": bool(pers["persistent"]),
            "autonomous_restoration": bool(autonomous_restoration),
            "state_conditioned_uptake": bool(state_conditioned_uptake),
            "overgrowth_resistance": bool(overgrowth_resistance),
            "fluctuation_persistence": bool(fluctuation_persistence),
            "external_restoration_witness": bool(external_restoration_witness),
            "external_growth_witness": False,
            "unresolved_outcome_count": int(unresolved_count),
        },
    }
    record["category"] = classify_construct(record["criteria"])
    return record


def background_point_is_candidate(record: Dict) -> bool:
    """Include the background point only if it shows nontrivial response."""
    cr = record["criteria"]
    return bool(
        cr["persistent"]
        and (
            cr["autonomous_restoration"]
            or cr["state_conditioned_uptake"]
            or cr["overgrowth_resistance"]
            or cr["fluctuation_persistence"]
            or cr["external_restoration_witness"]
        )
    )


CATEGORY_ORDER = {
    "endogenous_homeostatic_candidate": 4,
    "externally_controlled_only": 3,
    "unresolved/non_closure": 2,
    "persistent_only": 1,
    "non_regulating": 0,
}


def classify_construct(criteria: Dict) -> str:
    """Declared exact category logic for one construct."""
    if (
        criteria["persistent"]
        and criteria["autonomous_restoration"]
        and criteria["state_conditioned_uptake"]
        and criteria["overgrowth_resistance"]
        and criteria["fluctuation_persistence"]
    ):
        return "endogenous_homeostatic_candidate"
    if not criteria["persistent"]:
        if int(criteria.get("unresolved_outcome_count", 0)) > 0:
            return "unresolved/non_closure"
        return "non_regulating"
    if criteria.get("external_restoration_witness", False) or criteria.get(
        "external_growth_witness", False
    ):
        return "externally_controlled_only"
    if int(criteria.get("unresolved_outcome_count", 0)) > 0:
        return "unresolved/non_closure"
    return "persistent_only"


def aggregate_rule_category(categories: Sequence[str], vacuous: bool = False) -> str:
    if vacuous:
        return "non_regulating"
    cats = [c for c in categories if c in CATEGORY_ORDER]
    if not cats:
        return "non_regulating"
    return max(cats, key=lambda c: CATEGORY_ORDER[c])


# ---------------------------------------------------------------------------
# Rule-54 general temporal-cycle A_n family (declared Round-14 baseline)
# ---------------------------------------------------------------------------


def bg_row54_general(n: int, t: int) -> int:
    """Declared Rule-54 general background row at absolute time t."""
    if n % RULE54_BACKGROUND_P:
        raise ValueError("ring width must be a multiple of p=4")
    word = RULE54_BACKGROUND_WORDS[t % RULE54_BACKGROUND_L]
    x = 0
    for i in range(n):
        if word[i % RULE54_BACKGROUND_P] == "1":
            x |= 1 << i
    return x


def build_domain_row(
    n: int,
    label: Tuple[int, int],
    start: int,
    length: int,
    background: Tuple[int, int] = (0, 0),
) -> int:
    """Contiguous domain of label ``(b,k)`` in declared background label."""
    x = 0
    for i in range(n):
        lab = label if ((i - start) % n) < length else background
        b, k = lab
        wd = RULE54_BACKGROUND_WORDS[b % RULE54_BACKGROUND_L]
        if int(wd[(i - k) % RULE54_BACKGROUND_P]):
            x |= 1 << i
    return x


def defect_cells_general(x: int, n: int, t: int) -> List[int]:
    d = x ^ bg_row54_general(n, t)
    return [i for i in range(n) if (d >> i) & 1]


def defect_components_general(x: int, n: int, t: int) -> List[List[int]]:
    return defect_components_from_int(x ^ bg_row54_general(n, t), n)


def inject_cells(n: int, t: int, species: str, anchor: int) -> Tuple[int, int]:
    if species == "M":
        c = (1 - t + 4 * anchor) % n
    elif species == "P":
        c = (2 + t + 4 * anchor) % n
    else:
        raise ValueError("resource species must be 'M' or 'P'")
    return c, (c + 1) % n


def inject_resource(x: int, n: int, t: int, species: str, anchor: int) -> int:
    a, b = inject_cells(n, t, species, anchor)
    return x ^ (1 << a) ^ (1 << b)


def safe_anchors(
    x: int, n: int, t: int, species: str, margin: int = SAFE_MARGIN
) -> List[int]:
    cells = defect_cells_general(x, n, t)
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


def cycle_of(step, x0: int, cap: int = 6000):
    seen: Dict[int, int] = {}
    rows: List[int] = []
    x = int(x0)
    for _ in range(int(cap)):
        if x in seen:
            start = seen[x]
            return rows[start:], start, len(rows) - start
        seen[x] = len(rows)
        rows.append(x)
        x = step(x)
    return None, None, None


def canon_rotation_int_min(x: int, n: int) -> int:
    """Minimal integer rotation (Round-14 ``canon_rotation`` convention)."""
    mask = (1 << n) - 1
    best = x & mask
    y = best
    for _ in range(n):
        if y < best:
            best = y
        y = ((y << 1) & mask) | (y >> (n - 1))
    return best


def cycle_key_min(cycle: Sequence[int], n: int) -> Tuple[int, ...]:
    return tuple(sorted({canon_rotation_int_min(x, n) for x in cycle}))


def cycle_key_sha256_min(key: Sequence[int], n: int) -> str:
    text = "\n".join(int_to_word(x, n) for x in key)
    return sha256_text(text)


def rows_sha256(rows: Sequence[int], n: int) -> str:
    text = "\n".join(int_to_word(x, n) for x in rows)
    return sha256_text(text)


def build_An(n: int, order: int, cap: int = 6000):
    """Deterministic construction of class A_order on ring n (Rule 54)."""
    step = make_fast_stepper(54, n)
    if order % 2 == 0:
        x0 = build_domain_row(n, (0, 2), 0, 2 * order)
        cycle, start, period = cycle_of(step, x0, cap)
        if cycle is None:
            raise RuntimeError("A_n even seed exceeded cap")
        return cycle, start
    prev_cycle, prev_start = build_An(n, order - 1, cap)
    x = prev_cycle[0]
    anchors = safe_anchors(x, n, prev_start, "M", SAFE_MARGIN)
    if not anchors:
        raise RuntimeError("no safe anchor for A_n odd construction")
    y = inject_resource(x, n, prev_start, "M", anchors[0])
    cycle, start, period = cycle_of(step, y, cap)
    if cycle is None:
        raise RuntimeError("A_n odd construction exceeded cap")
    return cycle, start


def make_fast_stepper(rule: int, n: int):
    def step(x: int) -> int:
        return fast_ring_step(x, rule, n)

    return step


def build_An_catalog(n: int = 80, nmax: int = 12, cap: int = 6000) -> Dict:
    catalog: Dict[int, Dict] = {}
    name_to_key: Dict[str, Tuple[int, ...]] = {}
    for order in range(2, nmax + 1):
        cycle, start = build_An(n, order, cap)
        key = cycle_key_min(cycle, n)
        name_to_key[f"A{order}"] = key
        comps = [len(defect_components_general(x, n, start + i)) for i, x in enumerate(cycle)]
        dcounts = [len(defect_cells_general(x, n, start + i)) for i, x in enumerate(cycle)]
        catalog[order] = {
            "order": order,
            "start_t": int(start),
            "period": len(cycle),
            "spatial_classes": len(key),
            "component_counts": comps,
            "defect_counts": dcounts,
            "cycle_rows": cycle,
            "cycle_rows_sha256": rows_sha256(cycle, n),
            "cycle_key_sha256": cycle_key_sha256_min(key, n),
            "key": key,
        }
    # Reference free resources M, P and background BG.
    step = make_fast_stepper(54, n)
    refs = {}
    for name, x0 in (
        ("M", build_domain_row(n, (1, 1), 0, 4)),
        ("P", build_domain_row(n, (1, 3), 0, 4)),
        ("BG", build_domain_row(n, (0, 0), 0, n)),
    ):
        cycle, start, period = cycle_of(step, x0, cap)
        if cycle is None:
            raise RuntimeError("reference cycle exceeded cap")
        key = cycle_key_min(cycle, n)
        name_to_key[name] = key
        refs[name] = {
            "start_t": int(start),
            "period": len(cycle),
            "cycle_rows": cycle,
            "cycle_rows_sha256": rows_sha256(cycle, n),
            "cycle_key_sha256": cycle_key_sha256_min(key, n),
            "key": key,
        }
    return {
        "n": int(n),
        "orders": catalog,
        "refs": refs,
        "name_to_key": name_to_key,
    }


def classify_state_min(
    rule: int,
    x0: int,
    n: int,
    name_to_key: Dict[str, Tuple[int, ...]],
    cap: int = 6000,
) -> Dict:
    step = make_fast_stepper(rule, n)
    cycle, start, period = cycle_of(step, x0, cap)
    if cycle is None:
        return {"label": "CAP", "period": None, "start": None}
    key = cycle_key_min(cycle, n)
    label = "OTHER"
    for name, k in name_to_key.items():
        if k == key:
            label = name
            break
    return {
        "label": label,
        "period": len(cycle),
        "start": int(start),
        "cycle_rows_sha256": rows_sha256(cycle, n),
        "cycle_key_sha256": cycle_key_sha256_min(key, n),
    }
