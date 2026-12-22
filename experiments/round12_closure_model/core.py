"""Exact primitives and canonical species equivalence for the Round-12 closure model.

Lane A1 ``round12-closure-model``.  All arithmetic is exact integer /
rational arithmetic; hashes are SHA-256 over deterministic ASCII
serializations.  No floating point, no wall-clock or unordered iteration
dependence.

Conventions (project ``context.md`` / ``ROUND12_BRIEF.md``):

* ECA rule: ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1`` for left, centre
  and right neighbourhood bits ``(l, c, h)``.
* Ring convention: cell ``i`` is bit ``i`` of an integer, cell ``0`` is
  leftmost; synchronous radius-one update ``x'[i] = f(x[i-1], x[i], x[i+1])``
  with indices modulo ``N``.
* Shift convention: ``shift_s(w)[i] = w[(i - s) mod p]``; patterns move right
  for ``s > 0``.  On bit integers the same map is
  ``((x << s) | (x >> (n - s))) & ((1 << n) - 1)``.
* Background orbit: a minimal temporal cycle ``B_0, ..., B_{L-1}`` of spatial
  words of minimal period ``p`` with ``F_R(B_t) = B_{(t+1) mod L}``, canonical
  under uniform spatial rotation and temporal origin rotation.  A pure-shift
  background additionally satisfies ``F_R(B_t) = shift_s(B_t)`` for a single
  ``s``; then ``L = p / gcd(p, s)`` (``L = 1`` when ``s = 0``).
* Defect relative to a background phase: ``D_t = X_t XOR B_t`` on a ring.
  A rigid localized defect cycle has minimal temporal period ``q``, integer
  displacement ``d`` with ``D_{t+q} = shift_d(D_t)``, per-phase normalized
  defect-support shapes ``canonical_shape_cycle`` and exact anchor steps
  ``canonical_anchor_steps`` (sum over one period equals ``d``).
* Species equivalence declared here: equality of ``(rule, canonical background
  orbit, minimal temporal period q, displacement d, canonical (shape cycle,
  anchor-step cycle), minimal window width, declared readout)``.  Spatial
  translation (anchor choice), temporal phase shift and background-orbit phase
  shifts are always quotiented out.  Left-right reflection is quotiented out
  only when it is explicitly declared (``allow_reflection=True``) AND the rule
  is reflection-symmetric (``reflected_rule(R) == R``); declaring reflection on
  a non-symmetric rule is rejected.  For Rule 110,
  ``reflected_rule(110) = 124 != 110`` (Round-11 refutation), so a reflected
  Rule-110 shape cycle is a different species.  By default this lane declares
  no reflection quotient even for reflection-symmetric rules, because that
  would identify opposite-velocity mirror partners (e.g. Rule-54 left/right
  movers) and destroy directional collision kinematics.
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
    """Encode a left-to-right bit string (cell 0 first; repeated if ``n``)."""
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
    """Decode cell ``0..n-1`` of an ``n``-bit integer into a left-to-right word."""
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


def reflect_word(word: str) -> str:
    """Spatial reflection ``w'[i] = w[(-i) mod p]`` (fixed cell 0)."""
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
    """Rule obtained by reflecting left/right neighbours: ``f'(l,c,h)=f(h,c,l)``."""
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
    """Deterministic ASCII JSON for hashing and equality tests."""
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


def shape_from_mask(mask: int) -> Tuple[int, ...]:
    """Normalized support offsets (smallest occupied cell mapped to 0)."""
    if mask <= 0:
        raise ValueError("empty support has no shape")
    offs = offsets_from_int(mask)
    return tuple(o - offs[0] for o in offs)


def normalize_support(offsets: Sequence[int]) -> Tuple[int, ...]:
    """Normalize an arbitrary integer support to sorted offsets starting at 0."""
    vals = sorted(set(int(o) for o in offsets))
    if not vals:
        raise ValueError("empty support")
    base = vals[0]
    return tuple(o - base for o in vals)


def normalize_trajectory_cycle(
    raw_supports: Sequence[Sequence[int]], d: int
) -> Tuple[List[Tuple[int, ...]], List[int]]:
    """Normalize absolute per-phase supports to ``(shape cycle, anchor steps)``.

    ``raw_supports[r]`` are occupied cell offsets of phase ``r`` in any common
    spatial frame.  The minimum occupied offset of each phase is the anchor, so
    shapes are anchor-independent and the anchor-step cycle sums to ``d``.
    """
    if not raw_supports:
        raise ValueError("empty trajectory cycle")
    anchors: List[int] = []
    shapes: List[Tuple[int, ...]] = []
    for support in raw_supports:
        vals = sorted(set(int(o) for o in support))
        if not vals:
            raise ValueError("empty support in trajectory")
        anchors.append(vals[0])
        shapes.append(tuple(o - vals[0] for o in vals))
    q = len(shapes)
    steps = [anchors[r + 1] - anchors[r] for r in range(q - 1)]
    steps.append(anchors[0] + d - anchors[q - 1])
    if sum(steps) != d:
        raise ValueError("anchor steps do not sum to displacement d")
    return shapes, steps


# ---------------------------------------------------------------------------
# Background orbit canonicalization
# ---------------------------------------------------------------------------


def orbit_words_from_pure_shift(word: str, shift_s: int) -> List[str]:
    """Orbit ``B_t = shift_{s t}(word)`` with temporal period ``L=p/gcd(p,s)``."""
    if not word:
        raise ValueError("empty background word")
    p = len(word)
    s = shift_s % p
    L = p // gcd(p, s) if s != 0 else 1
    return [shift_word(word, (s * t) % p) for t in range(L)]


def background_orbit_payload(bg: Dict) -> Dict:
    """Canonical identity payload of a background orbit (no derived hashes)."""
    return {
        "rule": bg["rule"],
        "p": bg["p"],
        "L": bg["L"],
        "canonical_words": list(bg["canonical_words"]),
        "pure_shift": bool(bg["pure_shift"]),
        "shift_s": bg["shift_s"],
    }


def canonicalize_background_orbit(rule: int, words: Sequence[str]) -> Dict:
    """Canonicalize a background cycle under spatial and temporal rotation.

    Validates the exact rule evolution, minimal spatial period and minimal
    temporal period.  Returns the canonical word orbit plus its exact SHA-256.
    """
    words = [str(w) for w in words]
    if not words:
        raise ValueError("background orbit needs at least one word")
    p = len(words[0])
    if p == 0 or any(len(w) != p for w in words):
        raise ValueError("background words must share a positive length")
    if any(ch not in "01" for w in words for ch in w):
        raise ValueError("background words must be binary")

    # Reduce a non-minimal temporal list first.
    L = len(words)
    reduced = False
    for d in range(1, L + 1):
        if L % d == 0 and all(words[i] == words[i % d] for i in range(L)):
            if d != L:
                words = words[:d]
                L = d
                reduced = True
            break
    del reduced

    for i in range(L):
        cur = word_to_int(words[i], p)
        nxt = step_ring(cur, rule, p)
        if nxt != word_to_int(words[(i + 1) % L], p):
            raise ValueError(
                f"background word at phase {i} does not evolve to phase {(i + 1) % L}"
            )
    if any(minimal_spatial_period(w) != p for w in words):
        raise ValueError("background words must have minimal spatial period p")

    best: Optional[Tuple[str, ...]] = None
    for h in range(L):
        for u in range(p):
            cand = tuple(shift_word(words[(i + h) % L], u) for i in range(L))
            if best is None or cand < best:
                best = cand
    assert best is not None
    canonical_words = list(best)

    # Minimal temporal period check on the canonical cycle.
    for d in range(1, L):
        if L % d == 0 and all(
            canonical_words[i] == canonical_words[i % d] for i in range(L)
        ):
            raise ValueError("background temporal period is not minimal")

    # Pure-shift detection: a single s with F(w) = shift_s(w) for every phase.
    pure_shift = False
    shift_s: Optional[int] = None
    w0 = canonical_words[0]
    for s in range(p):
        if shift_word(w0, s) != int_to_word(step_ring(word_to_int(w0, p), rule, p), p):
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
        "rule": rule,
        "p": p,
        "L": L,
        "canonical_words": canonical_words,
        "pure_shift": pure_shift,
        "shift_s": shift_s,
    }
    bg["canonical_sha256"] = sha256_json(background_orbit_payload(bg))
    return bg


def canonicalize_background_from_pure_shift(
    rule: int, word: str, shift_s: int
) -> Dict:
    """Build and canonicalize the orbit of a declared pure-shift background."""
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


def background_rows(background: Dict, n: int, horizon: int) -> List[int]:
    """Exact background rows ``B_0..B_horizon`` on an ``n``-ring."""
    p = background["p"]
    words = background["canonical_words"]
    L = background["L"]
    if n % p != 0:
        raise ValueError("ring size must be a multiple of background spatial period")
    return [word_to_int(words[t % L], n) for t in range(horizon + 1)]


# ---------------------------------------------------------------------------
# Species cycle canonicalization
# ---------------------------------------------------------------------------


def shape_span(shape: Sequence[int]) -> int:
    if not shape:
        return 0
    return int(shape[-1]) - int(shape[0]) + 1


def periodic_min_window_width(shapes: Sequence[Sequence[int]]) -> int:
    """Exact minimal width over all integer period-q window schedules.

    By the Round-11 periodic-schedule theorem the minimum width equals the
    maximum per-phase support span (phase offsets can be chosen independently
    with wrap displacement ``d``).
    """
    if not shapes:
        raise ValueError("empty shape cycle")
    for shape in shapes:
        if not shape or int(shape[0]) != 0:
            raise ValueError("shape cycle must contain normalized supports")
    return max(shape_span(shape) for shape in shapes)


def balanced_schedules(q: int, d: int) -> List[Tuple[int, ...]]:
    """All period-``q`` schedules with increments in {floor(d/q), ceil(d/q)}."""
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


def balanced_min_window_width(
    shapes: Sequence[Sequence[int]], q: int, d: int
) -> Dict:
    """Minimal width among balanced linear schedules; exact lexicographic tie-break."""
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
    """Reduce to the minimal temporal period of a rigid defect cycle."""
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
    """Lexicographically minimal cyclic rotation of ``(shape cycle, steps)``."""
    q = len(shapes)
    if q == 0 or len(steps) != q:
        raise ValueError("shape/step cycles must share positive length")
    shape_tuple = tuple(tuple(tuple(int(o) for o in sh) for sh in shapes[r:] + shapes[:r]) for r in range(q))
    step_tuple = tuple(tuple(int(x) for x in steps[r:] + steps[:r]) for r in range(q))
    best = min(range(q), key=lambda r: (shape_tuple[r], step_tuple[r]))
    return shape_tuple[best], step_tuple[best], best


def reflect_cycle(
    shapes: Sequence[Sequence[int]], steps: Sequence[int], d: int
) -> Tuple[List[Tuple[int, ...]], List[int], int]:
    """Spatial reflection ``x -> -x`` of a normalized rigid-defect cycle.

    A phase support is ``anchor + shape``; reflecting coordinates maps
    ``anchor -> -anchor - max(shape)`` and normalized shape ``S`` to
    ``sorted(max(S) - o for o in S)``.  The cycle displacement becomes ``-d``
    and anchor steps transform by
    ``step'_r = -step_r - (max_{r+1} - max_r)`` with cyclic max indices.
    """
    q = len(shapes)
    if q == 0 or len(steps) != q:
        raise ValueError("shape/step cycles must share positive length")
    if sum(steps) != d:
        raise ValueError("anchor steps must sum to displacement d")
    maxes = [int(sh[-1]) for sh in shapes]
    reflected_shapes = [tuple(sorted(maxes[r] - int(o) for o in shapes[r])) for r in range(q)]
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
    """Canonical representative and deterministic ID of a rigid species.

    Equivalence quotients spatial translation (anchor choice), temporal phase
    shift and background-orbit phase/spatial rotation.  Reflection is quotiented
    only when ``allow_reflection`` is true and the rule is reflection symmetric;
    default is no reflection quotient.
    """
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
    return {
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


def recanonicalize_species(rep: Dict) -> Dict:
    """Re-run canonicalization on a representative (idempotence helper)."""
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
    """Payload used for exact species equality and hashing."""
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


def assign_id_registry(
    reps: Iterable[Dict], min_prefix: int = 12
) -> Dict:
    """Deterministic collision-free canonical-ID registry for a species set.

    Uses ``min_prefix`` hex characters of the canonical payload SHA-256; if two
    distinct canonical payloads collide at that prefix length, extends the
    common prefix length until all IDs are unique and records the resolution.
    """
    if not 1 <= min_prefix <= 64:
        raise ValueError("min_prefix must be 1..64")
    by_sha: Dict[str, int] = {}
    rules_by_sha: Dict[str, int] = {}
    for rep in reps:
        sha = species_sha256(rep)
        rule = int(rep["rule"])
        if sha in by_sha:
            if rules_by_sha[sha] != rule:
                raise ValueError("canonical SHA-256 collision across rules")
            continue
        by_sha[sha] = rule
        rules_by_sha[sha] = rule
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
    id_by_sha = {
        sha: f"R{rules_by_sha[sha]}-{sha[:prefix_len]}" for sha in shas
    }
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
