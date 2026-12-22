"""Exact primitives and canonical species equivalence for Round-12 lane A2.

Lane ``rule110-closure``.  Self-contained re-implementation of the canonical
conventions committed by lane A1 ``closure-model`` so that canonical species
IDs are identical.  All arithmetic is exact integer / boolean / rational
(``fractions.Fraction`` for conservation); hashes are SHA-256 over
deterministic ASCII JSON.  No floating point, no wall-clock dependence.

Conventions (project context / ROUND12_BRIEF):

* ECA rule ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1``.
* Ring cell ``i`` is bit ``i`` of an integer, cell 0 leftmost; synchronous
  radius-one update with indices modulo ``N``.
* Shift ``shift_s(w)[i] = w[(i - s) mod p]`` (patterns move right for s > 0).
* Background: a minimal temporal cycle of minimal-period spatial words,
  canonical under uniform spatial rotation and temporal-origin rotation.  A
  pure-shift background satisfies ``F_R(B_t) = shift_s(B_t)`` with
  ``L = p / gcd(p, s)``.
* Defect ``D_t = X_t XOR B_t``; rigid species ``D_{t+q} = shift_d(D_t)`` with
  canonical support-shape cycle, anchor-step cycle summing to ``d`` and
  minimal periodic window width ``max_phase span``.
* Species equivalence quotients spatial translation (anchor), temporal phase
  shift and background-orbit phase/spatial rotation.  Reflection is only
  quotiented when the rule is reflection symmetric; Rule 110 is not
  (``reflected_rule(110) = 124``), so no reflection quotient is used.
"""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from itertools import combinations
from math import gcd
from typing import Dict, Iterable, List, Optional, Sequence, Tuple


# ---------------------------------------------------------------------------
# Exact ECA and word primitives
# ---------------------------------------------------------------------------


def rule_output(rule: int, left: int, center: int, right: int) -> int:
    if not 0 <= rule <= 255:
        raise ValueError(f"ECA rule must be 0..255, got {rule}")
    if left not in (0, 1) or center not in (0, 1) or right not in (0, 1):
        raise ValueError("binary CA symbols must be 0 or 1")
    return (rule >> (4 * int(left) + 2 * int(center) + int(right))) & 1


def step_ring(x: int, rule: int, n: int) -> int:
    """One exact radius-one ring update on an ``n``-bit integer."""
    if n <= 0:
        raise ValueError("ring must be non-empty")
    if x < 0 or x >> n:
        raise ValueError("row has bits outside the ring")
    mask = (1 << n) - 1
    left = ((x << 1) & mask) | (x >> (n - 1))
    right = (x >> 1) | ((x & 1) << (n - 1))
    center = x
    if rule == 110:
        return (((~left) & (center | right)) | (left & (center ^ right))) & mask
    if rule == 54:
        return ((left | right) ^ center) & mask
    if rule == 184:
        return ((left & ~center) | (center & right) | (left & right)) & mask
    if rule == 90:
        return (left ^ right) & mask
    if rule == 30:
        return (left ^ (center | right)) & mask
    if rule == 0:
        return 0
    if rule == 255:
        return mask
    out = 0
    for i in range(n):
        bit = rule_output(
            rule,
            (x >> ((i - 1) % n)) & 1,
            (x >> i) & 1,
            (x >> ((i + 1) % n)) & 1,
        )
        if bit:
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
    if not word:
        raise ValueError("empty word")
    if n is None:
        n = len(word)
    p = len(word)
    x = 0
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
    p = len(word)
    if p == 0:
        raise ValueError("empty word")
    shift %= p
    return "".join(word[(i - shift) % p] for i in range(p))


def reflect_word(word: str) -> str:
    p = len(word)
    if p == 0:
        raise ValueError("empty word")
    return "".join(word[(-i) % p] for i in range(p))


def minimal_spatial_period(word: str) -> int:
    p = len(word)
    for d in range(1, p + 1):
        if p % d == 0 and all(word[i] == word[i % d] for i in range(p)):
            return d
    return p


def reflected_rule(rule: int) -> int:
    out = 0
    for left in (0, 1):
        for center in (0, 1):
            for right in (0, 1):
                if rule_output(rule, right, center, left):
                    out |= 1 << (4 * left + 2 * center + right)
    return out


def is_reflection_symmetric(rule: int) -> bool:
    return reflected_rule(rule) == rule


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def canonical_json(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def sha256_json(obj) -> str:
    return sha256_text(canonical_json(obj))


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


def normalize_support(offsets: Sequence[int]) -> Tuple[int, ...]:
    vals = sorted(set(int(o) for o in offsets))
    if not vals:
        raise ValueError("empty support")
    base = vals[0]
    return tuple(o - base for o in vals)


# ---------------------------------------------------------------------------
# Background orbit canonicalization (cached, exact)
# ---------------------------------------------------------------------------


def orbit_words_from_pure_shift(word: str, shift_s: int) -> List[str]:
    if not word:
        raise ValueError("empty background word")
    p = len(word)
    s = shift_s % p
    L = p // gcd(p, s) if s != 0 else 1
    return [shift_word(word, (s * t) % p) for t in range(L)]


def background_orbit_payload(bg: Dict) -> Dict:
    return {
        "rule": bg["rule"],
        "p": bg["p"],
        "L": bg["L"],
        "canonical_words": list(bg["canonical_words"]),
        "pure_shift": bool(bg["pure_shift"]),
        "shift_s": bg["shift_s"],
    }


_BG_CANON_CACHE: Dict[Tuple[int, Tuple[str, ...]], Dict] = {}


def canonicalize_background_orbit(rule: int, words: Sequence[str]) -> Dict:
    words_t = tuple(str(w) for w in words)
    key = (int(rule), words_t)
    cached = _BG_CANON_CACHE.get(key)
    if cached is not None:
        return cached
    if not words_t:
        raise ValueError("background orbit needs at least one word")
    p = len(words_t[0])
    if p == 0 or any(len(w) != p for w in words_t):
        raise ValueError("background words must share a positive length")
    if any(ch not in "01" for w in words_t for ch in w):
        raise ValueError("background words must be binary")

    L = len(words_t)
    for d in range(1, L + 1):
        if L % d == 0 and all(words_t[i] == words_t[i % d] for i in range(L)):
            words_t = words_t[:d]
            L = d
            break

    for i in range(L):
        cur = word_to_int(words_t[i], p)
        nxt = step_ring(cur, rule, p)
        if nxt != word_to_int(words_t[(i + 1) % L], p):
            raise ValueError("background word does not evolve to the next cycle phase")
    if any(minimal_spatial_period(w) != p for w in words_t):
        raise ValueError("background words must have minimal spatial period p")

    best: Optional[Tuple[str, ...]] = None
    for h in range(L):
        for u in range(p):
            cand = tuple(shift_word(words_t[(i + h) % L], u) for i in range(L))
            if best is None or cand < best:
                best = cand
    assert best is not None
    canonical_words = list(best)

    for d in range(1, L):
        if L % d == 0 and all(
            canonical_words[i] == canonical_words[i % d] for i in range(L)
        ):
            raise ValueError("background temporal period is not minimal")

    pure_shift = False
    shift_s: Optional[int] = None
    w0 = canonical_words[0]
    for s in range(p):
        if shift_word(w0, s) != int_to_word(
            step_ring(word_to_int(w0, p), rule, p), p
        ):
            continue
        if all(
            shift_word(w, s)
            == int_to_word(step_ring(word_to_int(w, p), rule, p), p)
            for w in canonical_words
        ):
            pure_shift = True
            shift_s = s
            break
    if pure_shift and shift_s is not None:
        expected_L = p // gcd(p, shift_s) if shift_s != 0 else 1
        if L != expected_L:
            raise ValueError("pure-shift temporal period mismatch")

    bg = {
        "rule": int(rule),
        "p": p,
        "L": L,
        "canonical_words": canonical_words,
        "pure_shift": pure_shift,
        "shift_s": shift_s,
    }
    bg["canonical_sha256"] = sha256_json(background_orbit_payload(bg))
    _BG_CANON_CACHE[key] = bg
    return bg


def canonicalize_background_from_pure_shift(rule: int, word: str, shift_s: int) -> Dict:
    return canonicalize_background_orbit(rule, orbit_words_from_pure_shift(word, shift_s))


def _extract_background_words(background) -> List[str]:
    if isinstance(background, dict):
        if "canonical_words" in background:
            return list(background["canonical_words"])
        if "words" in background:
            return list(background["words"])
        if "word" in background:
            s = background.get("shift_s", background.get("s"))
            if s is None:
                raise ValueError("background with word needs shift_s/s")
            return orbit_words_from_pure_shift(background["word"], int(s))
    if isinstance(background, (list, tuple)):
        return [str(w) for w in background]
    raise ValueError("unrecognized background representation")


def canonical_background_dict(bg: Dict) -> Dict:
    return {
        "rule": int(bg["rule"]),
        "p": int(bg["p"]),
        "L": int(bg["L"]),
        "canonical_words": list(bg["canonical_words"]),
        "pure_shift": bool(bg["pure_shift"]),
        "shift_s": bg.get("shift_s"),
        "canonical_sha256": bg["canonical_sha256"],
    }


_BG_ROW_CACHE: Dict[Tuple[str, int, int], List[int]] = {}


def background_rows(background: Dict, n: int, horizon: int) -> List[int]:
    """Exact background rows ``B_0..B_horizon`` on an ``n``-ring (cached)."""
    bg = canonical_background_dict(background)
    p = bg["p"]
    L = bg["L"]
    if n % p != 0:
        raise ValueError("ring size must be a multiple of background spatial period")
    key = (bg["canonical_sha256"], int(n), int(horizon))
    cached = _BG_ROW_CACHE.get(key)
    if cached is not None:
        return cached
    if bg["pure_shift"]:
        base = word_to_int(bg["canonical_words"][0], n)
        s = int(bg["shift_s"] or 0)
        rows = [shift_int(base, (s * t) % p, n) for t in range(horizon + 1)]
    else:
        word_ints = [word_to_int(w, n) for w in bg["canonical_words"]]
        rows = [word_ints[t % L] for t in range(horizon + 1)]
    _BG_ROW_CACHE[key] = rows
    return rows


# ---------------------------------------------------------------------------
# Species canonicalization (identical payload and IDs to lane A1)
# ---------------------------------------------------------------------------


def shape_span(shape: Sequence[int]) -> int:
    if not shape:
        return 0
    return int(shape[-1]) - int(shape[0]) + 1


def periodic_min_window_width(shapes: Sequence[Sequence[int]]) -> int:
    if not shapes:
        raise ValueError("empty shape cycle")
    for shape in shapes:
        if not shape or int(shape[0]) != 0:
            raise ValueError("shape cycle must contain normalized supports")
    return max(shape_span(shape) for shape in shapes)


def balanced_schedules(q: int, d: int) -> List[Tuple[int, ...]]:
    fl = d // q
    rem = d - fl * q
    return [
        tuple(fl + (1 if i in idxs else 0) for i in range(q))
        for idxs in combinations(range(q), rem)
    ]


def width_for_schedule(
    shapes: Sequence[Sequence[int]], increments: Sequence[int]
) -> int:
    q = len(shapes)
    if len(increments) != q:
        raise ValueError("schedule period must equal q")
    c = 0
    lo: Optional[int] = None
    hi: Optional[int] = None
    for r in range(q):
        shape = shapes[r]
        mn, mx = int(shape[0]) - c, int(shape[-1]) - c
        lo = mn if lo is None else min(lo, mn)
        hi = mx if hi is None else max(hi, mx)
        c += increments[r]
    assert lo is not None and hi is not None
    return hi - lo + 1


def balanced_min_window_width(shapes: Sequence[Sequence[int]], q: int, d: int) -> Dict:
    best: Optional[int] = None
    best_inc: Optional[Tuple[int, ...]] = None
    for inc in balanced_schedules(q, d):
        width = width_for_schedule(shapes, inc)
        if best is None or width < best or (
            width == best and (best_inc is None or inc < best_inc)
        ):
            best = width
            best_inc = inc
    assert best is not None and best_inc is not None
    return {"width": best, "schedule": list(best_inc)}


def reduce_temporal_period(
    shapes: Sequence[Tuple[int, ...]], steps: Sequence[int], d: int
) -> Tuple[List[Tuple[int, ...]], List[int], int]:
    q = len(shapes)
    if q == 0 or len(steps) != q:
        raise ValueError("shape/step cycles must share positive length")
    if sum(steps) != d:
        raise ValueError("anchor steps must sum to displacement d")
    for q0 in range(1, q + 1):
        if q % q0 != 0:
            continue
        if all(shapes[r] == shapes[r % q0] for r in range(q)) and all(
            steps[r] == steps[r % q0] for r in range(q)
        ):
            d0 = sum(steps[:q0])
            if d != (q // q0) * d0:
                raise ValueError("periodic cycle displacement inconsistency")
            return [tuple(sh) for sh in shapes[:q0]], list(steps[:q0]), d0
    raise RuntimeError("unreachable temporal period reduction")


def canonical_cycle_rotation(
    shapes: Sequence[Tuple[int, ...]], steps: Sequence[int]
) -> Tuple[Tuple[Tuple[int, ...], ...], Tuple[int, ...], int]:
    q = len(shapes)
    if q == 0 or len(steps) != q:
        raise ValueError("shape/step cycles must share positive length")
    shape_tuple = tuple(
        tuple(tuple(int(o) for o in sh) for sh in shapes[r:] + shapes[:r])
        for r in range(q)
    )
    step_tuple = tuple(tuple(int(x) for x in steps[r:] + steps[:r]) for r in range(q))
    best = min(range(q), key=lambda r: (shape_tuple[r], step_tuple[r]))
    return shape_tuple[best], step_tuple[best], best


def reflect_cycle(
    shapes: Sequence[Sequence[int]], steps: Sequence[int], d: int
) -> Tuple[List[Tuple[int, ...]], List[int], int]:
    q = len(shapes)
    if q == 0 or len(steps) != q:
        raise ValueError("shape/step cycles must share positive length")
    if sum(steps) != d:
        raise ValueError("anchor steps must sum to displacement d")
    maxes = [int(sh[-1]) for sh in shapes]
    reflected_shapes = [
        tuple(sorted(maxes[r] - int(o) for o in shapes[r])) for r in range(q)
    ]
    reflected_steps = []
    for r in range(q):
        nxt = (r + 1) % q
        reflected_steps.append(-int(steps[r]) - (maxes[nxt] - maxes[r]))
    d_ref = -d
    if sum(reflected_steps) != d_ref:
        raise RuntimeError("reflected anchor steps do not sum to -d")
    return reflected_shapes, reflected_steps, d_ref


def _canonical_species_payload(
    rule: int,
    background: Dict,
    q: int,
    d: int,
    shapes: Sequence[Tuple[int, ...]],
    steps: Sequence[int],
    readout: str,
    window_convention: str,
    allow_reflection: bool,
) -> Dict:
    return {
        "rule": int(rule),
        "background_orbit": background_orbit_payload(background),
        "temporal_period_q": int(q),
        "displacement_d": int(d),
        "reduced_velocity": f"{Fraction(d, q).numerator}/{Fraction(d, q).denominator}",
        "canonical_shape_cycle": [list(sh) for sh in shapes],
        "canonical_anchor_steps": [int(x) for x in steps],
        "minimal_window_width": periodic_min_window_width(shapes),
        "window_width_convention": window_convention,
        "readout": readout,
        "reflection_symmetry_allowed": bool(allow_reflection),
    }


_SPECIES_CANON_CACHE: Dict[str, Dict] = {}


def canonicalize_species(
    rule: int,
    background,
    q: int,
    d: int,
    shapes: Sequence[Sequence[int]],
    steps: Sequence[int],
    readout: str = "defect_support_cycle",
    window_convention: str = "periodic_integer_schedule",
    allow_reflection: Optional[bool] = None,
    id_prefix_len: int = 12,
) -> Dict:
    if q <= 0:
        raise ValueError("q must be positive")
    if len(shapes) != q:
        raise ValueError("number of shapes must equal q")
    if len(steps) != q:
        raise ValueError("number of steps must equal q")
    norm_shapes = [normalize_support(sh) for sh in shapes]
    steps_int = [int(x) for x in steps]
    d_int = int(d)
    norm_shapes, steps_red, d_red = reduce_temporal_period(norm_shapes, steps_int, d_int)
    q_red = len(norm_shapes)
    bg = canonicalize_background_orbit(rule, _extract_background_words(background))
    if allow_reflection is None:
        allow_reflection = False
    allow_reflection = bool(allow_reflection)
    if allow_reflection and not is_reflection_symmetric(rule):
        raise ValueError(
            f"reflection is not a declared symmetry of rule {rule} "
            f"(reflected_rule={reflected_rule(rule)})"
        )
    cache_key = sha256_json(
        {
            "rule": int(rule),
            "bg": bg["canonical_sha256"],
            "q": q_red,
            "d": d_red,
            "shapes": [list(sh) for sh in norm_shapes],
            "steps": steps_red,
            "readout": readout,
            "window_convention": window_convention,
            "allow_reflection": allow_reflection,
            "id_prefix_len": int(id_prefix_len),
        }
    )
    cached = _SPECIES_CANON_CACHE.get(cache_key)
    if cached is not None:
        return cached

    cand_shapes, cand_steps, _ = canonical_cycle_rotation(norm_shapes, steps_red)
    payload = _canonical_species_payload(
        rule,
        bg,
        q_red,
        d_red,
        cand_shapes,
        cand_steps,
        readout,
        window_convention,
        allow_reflection,
    )
    best_payload = payload

    if allow_reflection:
        refl_words = [reflect_word(w) for w in bg["canonical_words"]]
        bg_refl = canonicalize_background_orbit(rule, refl_words)
        r_shapes, r_steps, r_d = reflect_cycle(norm_shapes, steps_red, d_red)
        r_shapes_c, r_steps_c, _ = canonical_cycle_rotation(r_shapes, r_steps)
        refl_payload = _canonical_species_payload(
            rule,
            bg_refl,
            q_red,
            r_d,
            r_shapes_c,
            r_steps_c,
            readout,
            window_convention,
            allow_reflection,
        )
        if canonical_json(refl_payload) < canonical_json(best_payload):
            best_payload = refl_payload
            bg = bg_refl

    sha = sha256_json(best_payload)
    if not isinstance(id_prefix_len, int) or id_prefix_len <= 0 or id_prefix_len > 64:
        raise ValueError("id_prefix_len must be 1..64")
    rep = {
        "rule": best_payload["rule"],
        "background_orbit": bg,
        "temporal_period_q": best_payload["temporal_period_q"],
        "displacement_d": best_payload["displacement_d"],
        "reduced_velocity": best_payload["reduced_velocity"],
        "canonical_shape_cycle": best_payload["canonical_shape_cycle"],
        "canonical_anchor_steps": best_payload["canonical_anchor_steps"],
        "minimal_window_width": best_payload["minimal_window_width"],
        "window_width_convention": best_payload["window_width_convention"],
        "readout": best_payload["readout"],
        "reflection_symmetry_allowed": best_payload["reflection_symmetry_allowed"],
        "canonical_payload_sha256": sha,
        "sha256": sha,
        "id_prefix_len": id_prefix_len,
        "id": f"R{best_payload['rule']}-{sha[:id_prefix_len]}",
    }
    _SPECIES_CANON_CACHE[cache_key] = rep
    return rep


def recanonicalize_species(rep: Dict) -> Dict:
    return canonicalize_species(
        rule=int(rep["rule"]),
        background=rep["background_orbit"],
        q=int(rep["temporal_period_q"]),
        d=int(rep["displacement_d"]),
        shapes=rep["canonical_shape_cycle"],
        steps=rep["canonical_anchor_steps"],
        readout=rep.get("readout", "defect_support_cycle"),
        window_convention=rep.get(
            "window_width_convention", "periodic_integer_schedule"
        ),
        allow_reflection=rep.get("reflection_symmetry_allowed"),
        id_prefix_len=int(rep.get("id_prefix_len", 12)),
    )


def species_canonical_payload(rep: Dict) -> Dict:
    return {
        "rule": int(rep["rule"]),
        "background_orbit": background_orbit_payload(rep["background_orbit"]),
        "temporal_period_q": int(rep["temporal_period_q"]),
        "displacement_d": int(rep["displacement_d"]),
        "reduced_velocity": rep["reduced_velocity"],
        "canonical_shape_cycle": [list(sh) for sh in rep["canonical_shape_cycle"]],
        "canonical_anchor_steps": [int(x) for x in rep["canonical_anchor_steps"]],
        "minimal_window_width": int(rep["minimal_window_width"]),
        "window_width_convention": rep["window_width_convention"],
        "readout": rep["readout"],
        "reflection_symmetry_allowed": bool(rep["reflection_symmetry_allowed"]),
    }


def species_sha256(rep: Dict) -> str:
    return sha256_json(species_canonical_payload(rep))


def assign_id_registry(reps: Iterable[Dict], min_prefix: int = 12) -> Dict:
    if not 1 <= min_prefix <= 64:
        raise ValueError("min_prefix must be 1..64")
    by_sha: Dict[str, int] = {}
    for rep in reps:
        sha = species_sha256(rep)
        rule = int(rep["rule"])
        if sha in by_sha:
            if by_sha[sha] != rule:
                raise ValueError("canonical SHA-256 collision across rules")
            continue
        by_sha[sha] = rule
    shas = sorted(by_sha)
    collisions_at_min: List[List[str]] = []
    prefix_len = min_prefix
    while prefix_len <= 64:
        ids: Dict[str, List[str]] = {}
        for sha in shas:
            short = sha[:prefix_len]
            ids.setdefault(short, []).append(sha)
        colliding = [sorted(v) for _, v in sorted(ids.items()) if len(v) > 1]
        if not colliding:
            break
        if prefix_len == min_prefix:
            collisions_at_min = colliding
        prefix_len += 1
    if prefix_len > 64:
        raise RuntimeError("unable to assign collision-free canonical IDs")
    id_by_sha = {sha: f"R{by_sha[sha]}-{sha[:prefix_len]}" for sha in shas}
    if len(set(id_by_sha.values())) != len(shas):
        raise RuntimeError("assigned canonical IDs are not unique")
    return {
        "min_prefix": min_prefix,
        "prefix_length": prefix_len,
        "species_count": len(shas),
        "collisions_at_min_prefix": collisions_at_min,
        "collisions_resolved": bool(collisions_at_min) or prefix_len > min_prefix,
        "id_by_sha256": id_by_sha,
        "registry_sha256": sha256_json(
            {"prefix_length": prefix_len, "id_by_sha256": id_by_sha}
        ),
    }


def signed_shift(s: int, p: int) -> int:
    """Signed representative of a raw shift ``s in 0..p-1``."""
    s %= p
    return s - p if s > p // 2 else s


def velocity_frames(rep: Dict) -> Dict:
    """Declare lab and ether-frame velocity coordinates of a species rep."""
    q = int(rep["temporal_period_q"])
    d = int(rep["displacement_d"])
    bg = rep["background_orbit"]
    p = int(bg["p"])
    s_raw = bg.get("shift_s")
    out = {
        "lab_velocity": rep["reduced_velocity"],
        "lab_velocity_d_over_q": [d, q],
        "q": q,
        "d": d,
    }
    if s_raw is not None:
        s_raw = int(s_raw)
        residue = (d - s_raw * q) % p
        out.update(
            {
                "ether_shift_s_raw": s_raw,
                "ether_shift_s_signed": signed_shift(s_raw, p),
                "ether_period_p": p,
                "ether_frame_residue_mod_p": residue,
                "ether_frame_raw_d_minus_s_q": d - s_raw * q,
                "ether_frame_reduced_velocity_raw": f"{Fraction(d - s_raw * q, q).numerator}/{Fraction(d - s_raw * q, q).denominator}",
                "ether_frame_residue_signed": signed_shift(residue, p),
            }
        )
    return out
