"""Exact primitives for Round-14 lane A3 ``panel-org``.

Fresh stdlib-only implementation (no imports from sibling lanes).  All
arithmetic is exact integer / Boolean / rational-free finite enumeration and
SHA-256 over deterministic ASCII JSON; no floating point is used.  Every
search is bounded by the declared caps in ``CAPS`` and bounded scans never
establish asymptotic claims.

Conventions (matching ROUND14_BRIEF.md):
  * ECA rule: ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1``.
  * Ring: cell ``i`` is bit ``i`` of the integer row, cell 0 leftmost;
    ``ring_step(x)[i] = f_R(x[i-1], x[i], x[i+1])`` with indices mod N.
  * Shift: ``shift_s(w)[i] = w[(i-s) mod N]``; patterns move right for s > 0.
  * Background: periodic word of minimal spatial period p with
    ``F_R(B_0) = shift_s(B_0)``; temporal cycle words
    ``B_t = shift_{s*t}(B_0)``, temporal period ``L = p/gcd(p,s)``.
  * Defect: ``D_t = X_t XOR B_t`` relative to the declared background phase.
"""

from __future__ import annotations

import hashlib
import json
from math import gcd
from typing import Dict, List, Optional, Sequence, Tuple

PANEL: Tuple[int, ...] = (110, 54, 184, 30, 45, 22, 90, 0, 255, 170, 204, 60, 102)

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
}

# Declared bounded caps.  All searches below are explicit finite enumerations.
CAPS: Dict[str, object] = {
    "background": {
        "p_max": 14,
        "backgrounds_scan_max": 8,
        "order": "ascending (p, canonical_word)",
        "pure_shift_only": True,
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
    "algebraic": {
        "word_len_max": 4,
        "elementary_len_max": 2,
        "max_rounds": 4,
    },
    "dynamic_closure": {
        "ring_width_min": 128,
        "pair_separation": 18,
        "pair_horizon": 24,
        "pair_margin": 20,
        "q_max": 8,
        "min_checks": 5,
        "width_max": 16,
        "max_rounds": 2,
        "max_pairs_per_round": 200,
    },
    "organization": {
        "ring_width_min": 128,
        "horizon": 30,
        "recovery_horizon": 20,
        "recruit_horizon": 20,
        "perturbation_radius": 1,
        "resource_distances": [2, 3, 4, 5],
        "reproduction_horizon": 30,
    },
}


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
    """Bitwise truth-table ring update, checked equal to ``ring_step``."""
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
    """Lexicographically minimal spatial rotation of the word string.

    Cell 0 is leftmost (word character 0), so this minimizes the word string
    ``int_to_word(shift_s(x), p)``, matching the Round-11/12 word convention.
    """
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


def canonical_rotation_word(x: int, p: int) -> str:
    return int_to_word(canonical_rotation_int(x, p), p)


def reflected_rule(rule: int) -> int:
    """Rule after swapping left/right (spatial reflection conjugation)."""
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


# ---------------------------------------------------------------------------
# Background orbits (pure-shift family, plus explicit temporal-cycle helper)
# ---------------------------------------------------------------------------


def make_pure_shift_background(rule: int, word_int: int, p: int, s: int) -> Dict:
    """Canonical pure-shift background record with temporal cycle words."""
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
        "Temporal_period_L": int(temporal_period),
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


def background_from_cycle_words(rule: int, words: Sequence[str]) -> Dict:
    """Build a background record from a declared exact temporal cycle.

    Spatial rotation is applied uniformly to every word of the cycle (a
    per-word rotation would destroy temporal phase alignment); temporal origin
    is then rotated to the lexicographically minimal cycle tuple.
    """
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
    # Uniform spatial canonicalization.
    best_rot = None
    for r in range(p):
        rot = [shift_int(x, r, p) for x in ints]
        key = tuple(int_to_word(x, p) for x in rot)
        if best_rot is None or key < best_rot[0]:
            best_rot = (key, rot)
    rot_ints = best_rot[1]
    # Temporal origin canonicalization.
    canon_words = None
    for u in range(len(rot_ints)):
        cyc = [int_to_word(rot_ints[(t + u) % len(rot_ints)], p) for t in range(len(rot_ints))]
        key = tuple(cyc)
        if canon_words is None or key < canon_words[0]:
            canon_words = (key, cyc)
    cycle_words = list(canon_words[1])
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
            cycle_words[t] == int_to_word(shift_int(canon0, (shift_s * t) % p, p), p)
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


def enumerate_pure_shift_backgrounds(rule: int, p_max: Optional[int] = None) -> Dict:
    """Enumerate all pure-shift background orbits with minimal period <= p_max."""
    p_max = int(CAPS["background"]["p_max"] if p_max is None else p_max)
    orbits: Dict[Tuple[int, int], Dict] = {}
    states_enumerated = 0
    cycles_pure_shift_raw = 0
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
            cycles_pure_shift_raw += 1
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
        "pure_shift_raw_words": cycles_pure_shift_raw,
        "orbits_total": len(ordered),
        "orbits": ordered,
    }


def background_rows(background: Dict, n: int, horizon: int) -> List[int]:
    """Exact rows B_0..B_horizon repeated to a ring width multiple of p."""
    p = int(background["p"])
    if n % p:
        raise ValueError("ring width must be a multiple of the background period")
    word0 = word_to_int(background["canonical_word"])
    base = repeat_word_to_width(word0, p, n)
    words = background["canonical_words"]
    period = len(words)
    rows = []
    for t in range(horizon + 1):
        if background["pure_shift"]:
            s = int(background["shift_s"])
            rows.append(shift_int(base, (s * t) % p, n))
        else:
            w = word_to_int(words[t % period])
            rows.append(repeat_word_to_width(w, p, n))
    return rows


def ring_width_for_background(background: Dict, width_min: int) -> int:
    p = int(background["p"])
    return p * ((int(width_min) + p - 1) // p)


# ---------------------------------------------------------------------------
# Bounded localized-defect species discovery / canonicalization
# ---------------------------------------------------------------------------


def _occupied(row: int) -> List[int]:
    out = []
    x = int(row)
    i = 0
    while x:
        if x & 1:
            out.append(i)
        x >>= 1
        i += 1
    return out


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
            pos_c = _occupied(cur)
            pos_n = _occupied(nxt)
            if not pos_c or not pos_n:
                continue
            # shortest span check on the starting support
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
                pa = _occupied(a)
                if not pa:
                    ok = False
                    break
                sp = pa[-1] - pa[0] + 1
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
    readout: str = "defect_support_cycle_v1",
) -> Dict:
    width = max((max(sh) + 1 for sh in shapes), default=0)
    return {
        "rule": int(rule),
        "background_canonical_sha256": background["canonical_sha256"],
        "background_p": int(background["p"]),
        "background_word": background["canonical_word"],
        "q": int(q),
        "d": int(d),
        "reduced_velocity": f"{int(d)}/{int(q)}",
        "shapes": [list(int(o) for o in sh) for sh in shapes],
        "steps": [int(x) for x in steps],
        "minimal_window_width": int(width),
        "window_convention": "periodic_integer_schedule_max_phase_span",
        "readout": readout,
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
        pos = _occupied(row)
        if not pos:
            raise ValueError("empty defect support in species phase")
        a = pos[0]
        anchors.append(a)
        shapes.append([p - a for p in pos])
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
    """Scan bounded orbits and select the primary background deterministically.

    Score key maximized: ``(velocity_class_count, species_count, -p,
    lexicographically smaller canonical word)``.  Only the first
    ``backgrounds_scan_max`` orbits in ascending ``(p, canonical_word)`` order
    are scanned; this keeps every rule's uniform/small-period controls and
    includes the Rule-110 p=14 ether because Rule 110 has only five pure-shift
    orbits up to p=14.
    """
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
            best = {"score": key, "background": bg, "scan": scan, "velocity_classes": vel_classes}
    if best is None:
        raise ValueError(f"no pure-shift background orbit for rule {rule}")
    species = best["scan"]["species"]
    for sid in sorted(species):
        al = valid_alignments(rule, best["background"], species[sid]["rep"])
        species[sid]["alignments"] = al["alignments"]
        species[sid]["alignment_checks"] = int(al["checks"])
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
        "scan": best["scan"],
        "species": species,
        "ring_width": int(best["scan"]["ring_width"]),
    }


# ---------------------------------------------------------------------------
# Exact template realization / verification
# ---------------------------------------------------------------------------


def template_mask(shape: Sequence[int], anchor: int, n: int) -> int:
    out = 0
    for o in shape:
        out |= 1 << ((int(anchor) + int(o)) % n)
    return out


def valid_alignments(
    rule: int,
    background: Dict,
    rep: Dict,
    n: Optional[int] = None,
    horizon: Optional[int] = None,
) -> Dict:
    """Exact placements ``(species_phase, anchor_residue mod p)``.

    A placement is valid iff placing ``shapes[phase]`` at an anchor with
    residue ``anchor_residue mod p`` on the phase-0 background row evolves for
    ``horizon`` steps exactly as the canonical shape/anchor-step cycle.
    """
    c = CAPS["organization"]
    if n is None:
        n = ring_width_for_background(background, int(c["ring_width_min"]))
    if horizon is None:
        horizon = max(12, int(c["horizon"]))
    p = int(background["p"])
    center = (n // 2 // p) * p if p else n // 2
    b_rows = background_rows(background, n, horizon)
    shapes = rep["shapes"]
    steps = rep["steps"]
    q = int(rep["q"])
    alignments: List[Dict[str, int]] = []
    checks = 0
    for phase in range(q):
        for residue in range(p):
            anchor = center + residue
            x = b_rows[0] ^ template_mask(shapes[phase], anchor, n)
            at = anchor
            ok = True
            for t in range(horizon + 1):
                checks += 1
                ph = (phase + t) % q
                expected = template_mask(shapes[ph], at, n)
                if (x ^ b_rows[t]) != expected:
                    ok = False
                    break
                if t < horizon:
                    x = fast_ring_step(x, rule, n)
                    at += int(steps[ph])
            if ok:
                alignments.append({"phase": phase, "anchor_residue": residue})
    alignments.sort(key=lambda a: (a["phase"], a["anchor_residue"]))
    return {
        "alignments": alignments,
        "alignment_count": len(alignments),
        "checks": checks,
        "horizon": horizon,
        "ring_width": n,
    }


def verify_species_template(
    rule: int,
    background: Dict,
    rep: Dict,
    n: Optional[int] = None,
    horizon: Optional[int] = None,
    alignment: Optional[Dict[str, int]] = None,
) -> Dict:
    """Exact template replay on the ring for ``horizon`` steps."""
    c = CAPS["organization"]
    if n is None:
        n = ring_width_for_background(background, int(c["ring_width_min"]))
    if horizon is None:
        horizon = int(c["horizon"])
    p = int(background["p"])
    center = (n // 2 // p) * p if p else n // 2
    b_rows = background_rows(background, n, horizon)
    shapes = rep["shapes"]
    steps = rep["steps"]
    q = int(rep["q"])
    if alignment is None:
        va = valid_alignments(rule, background, rep, n=n, horizon=min(horizon, 12))
        if not va["alignments"]:
            return {
                "ring_width": n,
                "horizon": horizon,
                "center": center,
                "checks": 0,
                "failures": 1,
                "anchor_range": [center, center],
                "verified": False,
                "alignment": None,
                "reason": "no_valid_alignment",
            }
        alignment = va["alignments"][0]
    phase0 = int(alignment["phase"])
    residue0 = int(alignment["anchor_residue"])
    anchor = center + residue0
    x = b_rows[0] ^ template_mask(shapes[phase0], anchor, n)
    checks = 0
    failures = 0
    max_pos = anchor
    min_pos = anchor
    for t in range(horizon):
        checks += 1
        ph = (phase0 + t) % q
        expected = template_mask(shapes[ph], anchor, n)
        if (x ^ b_rows[t]) != expected:
            failures += 1
        if t < horizon:
            x = fast_ring_step(x, rule, n)
            anchor += int(steps[ph])
            if anchor > max_pos:
                max_pos = anchor
            if anchor < min_pos:
                min_pos = anchor
    checks += 1
    ph = (phase0 + horizon) % q
    expected = template_mask(shapes[ph], anchor, n)
    if (x ^ b_rows[horizon]) != expected:
        failures += 1
    return {
        "ring_width": n,
        "horizon": horizon,
        "center": center,
        "checks": checks,
        "failures": failures,
        "anchor_range": [min_pos, max_pos],
        "verified": failures == 0,
        "alignment": dict(alignment),
    }


def reflect_species_rep(rep: Dict, background: Dict, rule: int) -> Dict:
    """Reflected canonical representative (declared reflection quotient)."""
    if not is_reflection_symmetric(rule):
        raise ValueError("reflection quotient only allowed for symmetric rules")
    shapes = [list(sh) for sh in rep["shapes"]]
    steps = [int(x) for x in rep["steps"]]
    q = int(rep["q"])
    maxima = [max(sh) if sh else 0 for sh in shapes]
    r_shapes = []
    for r, sh in enumerate(shapes):
        m = maxima[r]
        r_shapes.append(sorted(m - int(o) for o in sh))
    r_steps = []
    for r in range(q):
        nxt = (r + 1) % q
        r_steps.append(-steps[r] - (maxima[nxt] - maxima[r]))
    r_shapes, r_steps = _canonical_cycle(r_shapes, r_steps)
    r_d = -int(rep["d"])
    payload = species_payload(
        rule,
        background,
        q,
        r_d,
        r_shapes,
        r_steps,
        readout=rep["payload"]["readout"],
    )
    payload["reflection_declared"] = True
    digest = sha256_json(payload)
    return {
        "id": f"R{int(rule)}-{digest[:12]}",
        "canonical_sha256": digest,
        "payload": payload,
        "q": q,
        "d": r_d,
        "reduced_velocity": f"{r_d}/{q}",
        "minimal_window_width": int(payload["minimal_window_width"]),
        "shapes": r_shapes,
        "steps": r_steps,
    }


def reflection_canonical_id(rep: Dict, background: Dict, rule: int) -> Dict:
    """Canonical ID of a species under the declared reflection equivalence."""
    if not is_reflection_symmetric(rule):
        raise ValueError("reflection quotient only allowed for symmetric rules")
    orig_payload = dict(rep["payload"])
    orig_payload["reflection_declared"] = True
    orig_digest = sha256_json(orig_payload)
    orig_id = f"R{int(rule)}-{orig_digest[:12]}"
    refl = reflect_species_rep(rep, background, rule)
    best = min((orig_digest, orig_id), (refl["canonical_sha256"], refl["id"]))
    return {
        "id": best[1],
        "canonical_sha256": best[0],
        "original_id_under_reflection": orig_id,
        "reflected_id_under_reflection": refl["id"],
    }


# ---------------------------------------------------------------------------
# Algebraic closure over declared local defect-word grammar
# ---------------------------------------------------------------------------


def _all_binary_words(length: int) -> List[str]:
    return [int_to_word(x, length) for x in range(1, 1 << length)]


def algebraic_elementary_species(
    rule: int,
    background: Dict,
    caps: Optional[Dict[str, object]] = None,
) -> Dict:
    """Rule-active defect words of length 1..elementary_len_max.

    A defect word ``w`` (relative to the background phase 0) is *active* for an
    offset ``a in 0..p-1`` iff one exact ring step from the background row with
    ``w`` flipped in at ``a`` produces a non-zero defect row relative to the
    exact next background row.  This is a purely local rule-derived criterion
    (no persistence/horizon check); it is the algebraic generating set.
    """
    c = dict(CAPS["algebraic"] if caps is None else caps)
    p = int(background["p"])
    n = ring_width_for_background(background, 96)
    center = (n // 2 // p) * p
    b0 = background_rows(background, n, 1)[0]
    b1 = background_rows(background, n, 1)[1]
    active: List[str] = []
    active_witness: Dict[str, Dict] = {}
    tested = 0
    for length in range(1, int(c["elementary_len_max"]) + 1):
        for word in _all_binary_words(length):
            tested += 1
            is_active = False
            witness = None
            for offset in range(p):
                pos = center + offset
                mask = 0
                for j, ch in enumerate(word):
                    if ch == "1":
                        mask |= 1 << (pos + j)
                init = b0 ^ mask
                d1 = fast_ring_step(init, rule, n) ^ b1
                if d1 != 0:
                    is_active = True
                    witness = {
                        "offset": offset,
                        "one_step_defect_cells": len(_occupied(d1)),
                        "one_step_defect_row": d1,
                    }
                    break
            if is_active:
                active.append(word)
                active_witness[word] = witness
    return {
        "tested_words": tested,
        "active_words": active,
        "active_count": len(active),
        "witness": active_witness,
        "definition": "word w with at least one background offset whose exact one-step output defect is nonzero",
    }


def algebraic_closure(
    rule: int,
    background: Dict,
    caps: Optional[Dict[str, object]] = None,
) -> Dict:
    """Finite syntactic algebraic closure ``P_{n+1}=P_n U Products(P_n,P_n)``.

    ``Products(P,P) = {a+b : a,b in P, len(a)+len(b) <= word_len_max}``.
    Products exceeding the width cap are counted as ``width_cap_escape`` but not
    inserted.  This is a declared abstract vocabulary closure, independent of
    whether a word is spatially realizable.
    """
    c = dict(CAPS["algebraic"] if caps is None else caps)
    max_len = int(c["word_len_max"])
    max_rounds = int(c["max_rounds"])
    elem = algebraic_elementary_species(rule, background, c)
    p0 = sorted(set(elem["active_words"]))
    species = set(p0)
    rounds = []
    escaped = 0
    fixed = False
    for r in range(max_rounds):
        products = set()
        round_escaped = 0
        for a in sorted(species):
            for b in sorted(species):
                if len(a) + len(b) <= max_len:
                    products.add(a + b)
                else:
                    round_escaped += 1
        escaped += round_escaped
        new = sorted(products - species)
        rounds.append(
            {
                "round": r + 1,
                "before": len(species),
                "products": len(products),
                "new": new,
                "new_count": len(new),
                "width_cap_escape_products": round_escaped,
            }
        )
        if not new:
            fixed = True
            break
        species |= products
        if round_escaped == 0 and not new:
            fixed = True
    return {
        "elementary": elem,
        "word_len_max": max_len,
        "elementary_len_max": int(c["elementary_len_max"]),
        "max_rounds": max_rounds,
        "initial_species": p0,
        "final_species": sorted(species),
        "final_count": len(species),
        "rounds": rounds,
        "rounds_run": len(rounds),
        "fixed_point_at_width_cap": fixed,
        "width_cap_escape_products_total": escaped,
        "width_cap_truncated": escaped > 0,
        "status": (
            "vacuous"
            if not species
            else ("fixed_point_at_width_cap" if fixed else "capped_round_limit")
        ),
        "scope": "declared syntactic concatenation grammar over defect words; not a spatial realization claim",
    }


def realized_algebraic_words(
    algebraic_final: Sequence[str],
    species_records: Sequence[Dict],
) -> Dict:
    """Which algebraic words appear as exact defect supports of species phases."""
    word_set = set(algebraic_final)
    matched: Dict[str, List[Dict]] = {w: [] for w in sorted(word_set)}
    for rec in species_records:
        rep = rec["rep"] if "rep" in rec else rec
        for phase, shape in enumerate(rep["shapes"]):
            max_o = max(shape) if shape else -1
            if max_o + 1 > 0:
                w = int_to_word(sum(1 << int(o) for o in shape), max_o + 1)
                if w in matched:
                    matched[w].append({"species_id": rep["id"], "phase": phase})
    return {
        "algebraic_word_count": len(word_set),
        "matched_words": {w: v for w, v in matched.items() if v},
        "unmatched_words": [w for w in sorted(word_set) if not matched[w]],
        "matched_count": sum(1 for v in matched.values() if v),
        "unmatched_count": sum(1 for v in matched.values() if not v),
    }


# ---------------------------------------------------------------------------
# Dynamic pair-probe closure
# ---------------------------------------------------------------------------


def _first_alignment(species_record: Dict) -> Dict[str, int]:
    aligns = species_record.get("alignments") or []
    if aligns:
        return aligns[0]
    return {"phase": 0, "anchor_residue": 0}


def _place_pair_row(
    background: Dict,
    rec_a: Dict,
    rec_b: Dict,
    n: int,
    separation: int,
) -> Tuple[int, int]:
    p = int(background["p"])
    center = (n // 2 // p) * p
    rep_a = rec_a["rep"] if "rep" in rec_a else rec_a
    rep_b = rec_b["rep"] if "rep" in rec_b else rec_b
    al_a = _first_alignment(rec_a)
    al_b = _first_alignment(rec_b)
    half = int(separation) // 2
    base_a = ((center - half) // p) * p
    base_b = ((center + half + p - 1) // p) * p
    anchor_a = base_a + int(al_a["anchor_residue"])
    anchor_b = base_b + int(al_b["anchor_residue"])
    b0 = background_rows(background, n, 0)[0]
    x = b0 ^ template_mask(rep_a["shapes"][int(al_a["phase"])], anchor_a, n)
    x ^= template_mask(rep_b["shapes"][int(al_b["phase"])], anchor_b, n)
    return x, center


def _components(row: int, n: int, gap: int = 2) -> List[int]:
    """Split a defect row into connected clusters separated by > gap empty cells."""
    pos = _occupied(row)
    if not pos:
        return []
    comps: List[List[int]] = []
    cur = [pos[0]]
    for p in pos[1:]:
        if p - cur[-1] <= gap + 1:
            cur.append(p)
        else:
            comps.append(cur)
            cur = [p]
    comps.append(cur)
    # Circular merge of first/last component when they wrap.
    if len(comps) > 1 and (comps[0][0] + n - comps[-1][-1]) <= gap + 1:
        merged = comps[-1] + comps[0]
        comps = [merged] + comps[1:-1]
    return [sum(1 << p for p in comp) for comp in comps]


def _outcome_from_trajectory(
    rule: int,
    background: Dict,
    d_rows: Sequence[int],
    n: int,
    known: Dict[str, Dict],
    known_records: Dict[str, Dict],
    caps: Dict[str, object],
) -> Dict:
    horizon = len(d_rows) - 1
    # Full annihilation at the end (and background-consistent thereafter).
    if d_rows[-1] == 0:
        return {"outcome_kind": "annihilation", "detail": "final defect row empty"}
    # Non-colliding two-object final state: multiple separated clusters each
    # matching a known species shape (neutral outcome, not an escape).
    comps = _components(d_rows[-1], n)
    if len(comps) >= 2:
        matched = []
        for comp in comps:
            sid = _matches_known_species(comp, n, background, known_records)
            if sid is None:
                matched = []
                break
            matched.append(sid)
        if matched:
            return {
                "outcome_kind": "non_colliding",
                "component_species_ids": sorted(matched),
            }
    found = find_rigid_cycle(
        d_rows,
        n,
        int(caps["q_max"]),
        int(caps["min_checks"]),
        int(caps["width_max"]),
        max(0, horizon - int(caps["min_checks"]) - 1),
    )
    if found is not None:
        rep = canonicalize_species(
            rule,
            background,
            int(found["t0"]),
            int(found["q"]),
            int(found["d"]),
            d_rows,
            n,
        )
        if rep["id"] in known:
            return {
                "outcome_kind": "resolved_known",
                "species_id": rep["id"],
                "q": rep["q"],
                "d": rep["d"],
                "width": rep["minimal_window_width"],
            }
        return {
            "outcome_kind": "emergent_resolved",
            "species_id": rep["id"],
            "q": rep["q"],
            "d": rep["d"],
            "width": rep["minimal_window_width"],
        }
    # Cap-escape witness: look for any rigid cycle ignoring caps.
    loose = find_rigid_cycle(d_rows, n, 64, int(caps["min_checks"]), n, 0)
    if loose is not None and (
        int(loose["q"]) > int(caps["q_max"])
        or int(loose["span"]) > int(caps["width_max"])
    ):
        return {
            "outcome_kind": "foreign",
            "q": int(loose["q"]),
            "span": int(loose["span"]),
            "reason": "persistent product exceeds declared q/width cap",
        }
    return {"outcome_kind": "unresolved", "detail": "no resolved rigid outcome within caps"}


def dynamic_closure(
    rule: int,
    background: Dict,
    initial_species: Dict[str, Dict],
    caps: Optional[Dict[str, object]] = None,
) -> Dict:
    """Bounded pair-probe closure operator over realized species."""
    c = dict(CAPS["dynamic_closure"] if caps is None else caps)
    n = ring_width_for_background(background, int(c["ring_width_min"]))
    horizon = int(c["pair_horizon"])
    b_rows = background_rows(background, n, horizon)
    species = {sid: rec["rep"] for sid, rec in initial_species.items()}
    records = {sid: dict(rec) for sid, rec in initial_species.items()}
    initial_ids = sorted(species)
    rounds = []
    total_pairs = 0
    total_unresolved = 0
    total_foreign = 0
    total_emergent_new = 0
    fixed = False
    approaching_domain_empty = True
    for r in range(int(c["max_rounds"])):
        ids = sorted(species)
        ordered_approaching = []
        vel = {
            sid: (int(species[sid]["d"]), int(species[sid]["q"]))
            for sid in ids
        }
        for a in ids:
            for b in ids:
                if a == b:
                    continue
                da, qa = vel[a]
                db, qb = vel[b]
                if da * qb > db * qa:
                    ordered_approaching.append((a, b))
        ordered_approaching = ordered_approaching[: int(c["max_pairs_per_round"])]
        if ordered_approaching:
            approaching_domain_empty = False
        outcome_counts: Dict[str, int] = {}
        new_species: Dict[str, Dict] = {}
        new_ids: List[str] = []
        for a, b in ordered_approaching:
            total_pairs += 1
            x, center = _place_pair_row(
                background, records[a], records[b], n, int(c["pair_separation"])
            )
            cur = x
            d_rows = [cur ^ b_rows[0]]
            for t in range(horizon):
                cur = fast_ring_step(cur, rule, n)
                d_rows.append(cur ^ b_rows[t + 1])
            outcome = _outcome_from_trajectory(
                rule, background, d_rows, n, species, records, c
            )
            kind = outcome["outcome_kind"]
            outcome_counts[kind] = outcome_counts.get(kind, 0) + 1
            if kind == "unresolved":
                total_unresolved += 1
            elif kind == "foreign":
                total_foreign += 1
            elif kind == "emergent_resolved":
                total_emergent_new += 1
                sid = outcome["species_id"]
                if sid not in species and sid not in new_species:
                    # Re-canonicalize to store full representative.
                    found = find_rigid_cycle(
                        d_rows,
                        n,
                        int(c["q_max"]),
                        int(c["min_checks"]),
                        int(c["width_max"]),
                        max(0, horizon - int(c["min_checks"]) - 1),
                    )
                    if found is not None:
                        rep = canonicalize_species(
                            rule,
                            background,
                            int(found["t0"]),
                            int(found["q"]),
                            int(found["d"]),
                            d_rows,
                            n,
                        )
                        new_species[sid] = rep
                        new_ids.append(sid)
        rounds.append(
            {
                "round": r + 1,
                "species_before": ids,
                "ordered_approaching_pairs": len(ordered_approaching),
                "outcome_counts": {k: outcome_counts[k] for k in sorted(outcome_counts)},
                "new_species_ids": sorted(new_ids),
                "new_species": [
                    {
                        "id": sid,
                        "q": new_species[sid]["q"],
                        "d": new_species[sid]["d"],
                        "width": new_species[sid]["minimal_window_width"],
                    }
                    for sid in sorted(new_species)
                ],
            }
        )
        if not new_species and total_foreign == 0:
            fixed = True
            break
        species.update(new_species)
        for sid, rep in sorted(new_species.items()):
            al = valid_alignments(rule, background, rep, n=n)
            records[sid] = {"rep": rep, "alignments": al["alignments"]}
            species[sid] = rep
    outcome_totals: Dict[str, int] = {}
    for rd in rounds:
        for k, v in rd["outcome_counts"].items():
            outcome_totals[k] = outcome_totals.get(k, 0) + int(v)
    if approaching_domain_empty:
        modality = "degenerate_empty_domain"
    elif total_foreign > 0:
        modality = "non_closure_foreign"
    elif total_unresolved > 0:
        modality = "weak_closure_unresolved"
    elif not fixed:
        modality = "capped_open"
    else:
        modality = "strong_closure"
    return {
        "caps": c,
        "ring_width": n,
        "initial_species_ids": initial_ids,
        "final_species_ids": sorted(species),
        "final_species_count": len(species),
        "rounds": rounds,
        "rounds_run": len(rounds),
        "round_fixed_point": fixed,
        "approaching_domain_empty": approaching_domain_empty,
        "outcome_totals": {k: outcome_totals[k] for k in sorted(outcome_totals)},
        "total_pairs_probed": total_pairs,
        "unresolved_total": total_unresolved,
        "foreign_total": total_foreign,
        "emergent_new_total": total_emergent_new,
        "modality": modality,
    }


# ---------------------------------------------------------------------------
# Operational organization / maintenance tests
# ---------------------------------------------------------------------------


def _normalized_shape(row: int, n: int) -> Optional[Tuple[int, ...]]:
    pos = _occupied(row)
    if not pos:
        return None
    # Handle wrap: take the shortest circular span containing all defects.
    best = None
    for start in pos:
        rel = sorted((p - start) % n for p in pos)
        if rel[-1] < n // 2:
            cand = tuple(rel)
            if best is None or (cand[-1], cand) < (best[-1], best):
                best = cand
    if best is None:
        best = tuple(p - pos[0] for p in pos)
    return best


def _matches_known_species(
    row: int,
    n: int,
    background: Dict,
    species: Dict[str, Dict],
) -> Optional[str]:
    shape = _normalized_shape(row, n)
    if shape is None:
        return None
    pos = _occupied(row)
    anchor = pos[0]
    residue = anchor % int(background["p"])
    for sid, rec in sorted(species.items()):
        rep = rec["rep"] if "rep" in rec else rec
        aligns = rec.get("alignments") if isinstance(rec, dict) else None
        for phase, sh in enumerate(rep["shapes"]):
            if tuple(int(o) for o in sh) != shape:
                continue
            if aligns is None:
                return sid
            if any(
                int(a["phase"]) == phase and int(a["anchor_residue"]) == residue
                for a in aligns
            ):
                return sid
    return None


def maintenance_tests(
    rule: int,
    background: Dict,
    initial_species: Dict[str, Dict],
    caps: Optional[Dict[str, object]] = None,
) -> Dict:
    """Declared operational maintenance tests for one organization witness.

    The organization witness is the set of realized species on the primary
    background.  A deterministic primary species (smallest width, then q, then
    id) is used for perturbation/repair/recruitment/reproduction probes.
    """
    c = dict(CAPS["organization"] if caps is None else caps)
    if not initial_species:
        return {
            "empty_organization": True,
            "primary_species_id": None,
            "persistence": {"passed": False, "verified": False, "reason": "no realized species"},
            "perturbation_recovery": {"passed": False, "trials": 0, "recovered": 0},
            "deletion_repair": {"passed": False, "trials": 0, "recovered": 0},
            "resource_recruitment": {"passed": False, "trials": 0, "recruited": 0},
            "reproduction": {"passed": False, "max_copies": 0},
            "candidate_criteria_met": False,
            "candidate_criteria": {
                "persistence": False,
                "perturbation_recovery": False,
                "deletion_repair": False,
                "resource_recruitment": False,
                "reproduction_duplication": False,
            },
        }
    species = {sid: rec["rep"] for sid, rec in initial_species.items()}
    species_records = {sid: rec for sid, rec in initial_species.items()}
    primary_id = sorted(
        species,
        key=lambda sid: (
            int(species[sid]["minimal_window_width"]),
            int(species[sid]["q"]),
            abs(int(species[sid]["d"])),
            sid,
        ),
    )[0]
    primary = species[primary_id]
    primary_alignment = _first_alignment(initial_species[primary_id])
    n = ring_width_for_background(background, int(c["ring_width_min"]))
    p = int(background["p"])
    center = (n // 2 // p) * p
    org_horizon = int(c["horizon"])
    b_rows = background_rows(background, n, org_horizon)
    b0 = b_rows[0]
    primary_anchor = center + int(primary_alignment["anchor_residue"])
    x0 = b0 ^ template_mask(
        primary["shapes"][int(primary_alignment["phase"])], primary_anchor, n
    )
    persistence = verify_species_template(
        rule, background, primary, n=n, horizon=org_horizon, alignment=primary_alignment
    )

    def recover_check(x_init: int, horizon: int) -> Dict:
        cur = x_init
        d_rows = [cur ^ b_rows[0]]
        first_recovery = None
        for t in range(horizon):
            cur = fast_ring_step(cur, rule, n)
            d_rows.append(cur ^ b_rows[(t + 1) % len(b_rows)])
        # Exact trajectory match to any known species template under translation
        # at the final row; also scan sequential rows for first recovery.
        for t in range(1, horizon + 1):
            row = d_rows[t]
            sid = _matches_known_species(row, n, background, species_records)
            if sid == primary_id:
                first_recovery = t
                break
        return {
            "recovered": first_recovery is not None,
            "first_recovery_time": first_recovery,
            "final_matched_species": _matches_known_species(d_rows[-1], n, background, species_records),
            "final_defect_cells": len(_occupied(d_rows[-1])),
        }

    # Perturbation/recovery: single-cell flips in hull plus declared radius.
    shape0 = primary["shapes"][int(primary_alignment["phase"])]
    min_o = min(shape0)
    max_o = max(shape0)
    radius = int(c["perturbation_radius"])
    pert_positions = list(
        range(primary_anchor + min_o - radius, primary_anchor + max_o + radius + 1)
    )
    recovery_horizon = int(c["recovery_horizon"])
    rec_rows = []
    for pos in pert_positions:
        rec = recover_check(x0 ^ (1 << pos), recovery_horizon)
        rec_rows.append({"position_relative": pos - primary_anchor, **rec})
    recovered_pert = sum(1 for r in rec_rows if r["recovered"])

    # Deletion/repair: flip every occupied defect support cell back to background.
    support_positions = [primary_anchor + int(o) for o in shape0]
    del_rows = []
    for pos in support_positions:
        rec = recover_check(x0 ^ (1 << pos), recovery_horizon)
        del_rows.append({"position_relative": pos - primary_anchor, **rec})
    recovered_del = sum(1 for r in del_rows if r["recovered"])

    # Resource recruitment: exogenous single-cell resource placed at declared
    # distances left and right; success iff the final row matches exactly the
    # primary species template (resource consumed, organization maintained).
    recruit_horizon = int(c["recruit_horizon"])
    recr_rows = []
    for dist in c["resource_distances"]:
        for sign in (-1, 1):
            pos = primary_anchor + sign * (max_o + int(dist) + 1)
            rec = recover_check(x0 ^ (1 << pos), recruit_horizon)
            recr_rows.append(
                {
                    "distance": int(dist),
                    "side": "right" if sign > 0 else "left",
                    "recruited": rec["final_matched_species"] == primary_id,
                    "final_matched_species": rec["final_matched_species"],
                    "final_defect_cells": rec["final_defect_cells"],
                }
            )
    recruited = sum(1 for r in recr_rows if r["recruited"])

    # Reproduction / duplication: count disjoint copies of the primary support
    # shape in every defect row up to reproduction_horizon.
    repro_horizon = int(c["reproduction_horizon"])
    b_repro = background_rows(background, n, repro_horizon)
    cur = x0
    max_copies = 0
    copies_trace = []
    shape_set = set(int(o) for o in shape0)
    width_span = max_o - min_o
    for t in range(repro_horizon + 1):
        d = cur ^ b_repro[t]
        pos = _occupied(d)
        pos_set = set(pos)
        count = 0
        used = set()
        for anchor in pos:
            needed = {(anchor + o) % n for o in shape_set}
            if needed & used:
                continue
            if needed.issubset(pos_set):
                count += 1
                used |= needed
        if count > max_copies:
            max_copies = count
        copies_trace.append(count)
        if t < repro_horizon:
            cur = fast_ring_step(cur, rule, n)

    perturbation_passed = recovered_pert == len(rec_rows) and len(rec_rows) > 0
    deletion_passed = recovered_del == len(del_rows) and len(del_rows) > 0
    recruitment_passed = recruited == len(recr_rows) and len(recr_rows) > 0
    reproduction_passed = max_copies >= 2
    candidate = (
        bool(persistence["verified"])
        and perturbation_passed
        and deletion_passed
        and recruitment_passed
        and reproduction_passed
    )
    return {
        "empty_organization": False,
        "primary_species_id": primary_id,
        "primary_species_parameters": {
            "q": int(primary["q"]),
            "d": int(primary["d"]),
            "width": int(primary["minimal_window_width"]),
            "shape_cycle": [list(sh) for sh in primary["shapes"]],
            "steps": list(primary["steps"]),
        },
        "ring_width": n,
        "center": center,
        "persistence": persistence,
        "perturbation_recovery": {
            "passed": perturbation_passed,
            "trials": len(rec_rows),
            "recovered": recovered_pert,
            "trials_detail": rec_rows,
        },
        "deletion_repair": {
            "passed": deletion_passed,
            "trials": len(del_rows),
            "recovered": recovered_del,
            "trials_detail": del_rows,
        },
        "resource_recruitment": {
            "passed": recruitment_passed,
            "trials": len(recr_rows),
            "recruited": recruited,
            "trials_detail": recr_rows,
        },
        "reproduction": {
            "passed": reproduction_passed,
            "max_copies": int(max_copies),
            "copies_trace": copies_trace,
            "heritable_variation_tested": False,
            "note": "bounded duplication count only at Stage A; heritable variation is outside this lane",
        },
        "candidate_criteria_met": bool(candidate),
        "candidate_criteria": {
            "persistence": bool(persistence["verified"]),
            "perturbation_recovery": bool(perturbation_passed),
            "deletion_repair": bool(deletion_passed),
            "resource_recruitment": bool(recruitment_passed),
            "reproduction_duplication": bool(reproduction_passed),
        },
    }


# ---------------------------------------------------------------------------
# Rule classification
# ---------------------------------------------------------------------------


def classify_rule_record(
    algebraic: Dict,
    spatial_species_count: int,
    dynamic: Dict,
    maintenance: Dict,
) -> Dict:
    """Apply the declared explicit classification precedence.

    Categories:
      1. ``vacuous``: algebraic elementary set empty AND zero spatial species.
      2. ``algebraic_only``: algebraic vocabulary non-empty but zero spatial
         species realized within caps.
      3. ``unresolved_non_closure``: spatial species exist and dynamic pair
         closure has unresolved/foreign outcomes, or it is capped open, or the
         algebraic closure did not stabilize within the round cap.
      4. ``organizationally_self_maintaining_candidate``: spatial species exist,
         dynamic closure has no unresolved/foreign/foreign product, and the
         declared maintenance criteria (persistence, perturbation recovery,
         deletion repair, resource recruitment, duplication) all pass.
      5. ``dynamically_closed_no_maintenance``: spatial species exist and
         dynamic closure is strong/weak/degenerate without unresolved/foreign
         products, but maintenance criteria fail.
    """
    alg_status = algebraic["status"]
    if spatial_species_count == 0 and alg_status == "vacuous":
        category = "vacuous"
        reason = "no rule-active algebraic word and no spatial species within caps"
    elif spatial_species_count == 0:
        category = "algebraic_only"
        reason = "non-empty algebraic vocabulary but zero spatially realized species within caps"
    else:
        modality = dynamic["modality"]
        unresolved_like = (
            modality in ("weak_closure_unresolved", "non_closure_foreign", "capped_open")
            or alg_status == "capped_round_limit"
        )
        if maintenance.get("candidate_criteria_met"):
            category = "organizationally_self_maintaining_candidate"
            reason = "all declared maintenance criteria pass within caps"
        elif unresolved_like:
            category = "unresolved_non_closure"
            reason = (
                f"dynamic modality {modality} and algebraic status {alg_status}"
            )
        else:
            category = "dynamically_closed_no_maintenance"
            reason = (
                f"dynamic modality {modality} with maintenance criteria failing"
            )
    return {
        "category": category,
        "reason": reason,
        "dynamic_modality": dynamic["modality"],
        "algebraic_status": alg_status,
        "maintenance_candidate_criteria_met": bool(
            maintenance.get("candidate_criteria_met")
        ),
    }


COUNTEREXAMPLE_CATEGORIES = (
    "algebraic_only",
    "dynamically_closed_no_maintenance",
    "organizationally_self_maintaining_candidate",
    "unresolved_non_closure",
    "vacuous",
)
