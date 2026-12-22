"""Round-13 lane A6: intrinsic identifiability exact primitives.

Everything here is exact integer / Boolean arithmetic (no floats, no
randomness, no wall-clock dependence).

Canonical conventions (Round-13 brief / context.md):

- ECA rule ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1``, ``R in 0..255``.
- Ring: cell ``i`` is bit ``i`` of an integer, cell ``0`` leftmost, radius-one
  synchronous update with neighbours ``i-1, i+1 mod N``.
- ``shift_s(w)[i] = w[(i - s) mod p]`` (pattern moves right by ``s > 0``).
- Periodic background orbit: temporal cycle of ``F_R`` on the ``p``-ring whose
  words have minimal spatial period exactly ``p``; ``L`` is the temporal cycle
  length.  A shift orbit has ``F_R(w) = shift_s(w)`` (then
  ``L = p / gcd(p, s)``); a general cycle stores its ordered ``word_cycle``
  and ``shift_s = None``.
- Gauge group ``G_R`` acting on declared observations: spatial translation,
  temporal phase, background phase, and left-right reflection **only when the
  rule is reflection-symmetric** (``f_R(l,c,h) = f_R(h,c,l)`` for all triples).
"""

from __future__ import annotations

import hashlib
import json
import math
from typing import Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# Rule, ring and word primitives
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, centre: int, right: int) -> int:
    """``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1``."""
    if not 0 <= rule <= 255:
        raise ValueError(f"rule must be 0..255, got {rule}")
    if left not in (0, 1) or centre not in (0, 1) or right not in (0, 1):
        raise ValueError("binary CA symbols must be 0 or 1")
    return (rule >> (4 * int(left) + 2 * int(centre) + int(right))) & 1


def ring_step_naive(rule: int, x: int, n: int) -> int:
    """Cell-loop ring update (reference implementation)."""
    if n <= 0:
        raise ValueError("ring must be non-empty")
    if x < 0 or x >> n:
        raise ValueError("row has bits outside the ring")
    out = 0
    for i in range(n):
        left = (x >> ((i - 1) % n)) & 1
        centre = (x >> i) & 1
        right = (x >> ((i + 1) % n)) & 1
        if rule_bit(rule, left, centre, right):
            out |= 1 << i
    return out


def ring_step(rule: int, x: int, n: int) -> int:
    """Exact bitwise radius-one ring update of arbitrary Boolean rule ``rule``."""
    if n <= 0:
        raise ValueError("ring must be non-empty")
    if x < 0 or x >> n:
        raise ValueError("row has bits outside the ring")
    mask = (1 << n) - 1
    left = ((x << 1) & mask) | (x >> (n - 1))
    right = (x >> 1) | ((x & 1) << (n - 1))
    nl = (~left) & mask
    nc = (~x) & mask
    nr = (~right) & mask
    out = 0
    for triple in range(8):
        if (rule >> triple) & 1:
            lb = (triple >> 2) & 1
            cb = (triple >> 1) & 1
            hb = triple & 1
            out |= (
                (left if lb else nl)
                & (x if cb else nc)
                & (right if hb else nr)
            )
    return out


def trajectory(rule: int, x0: int, n: int, horizon: int) -> List[int]:
    """Rows ``X_0 .. X_T`` on the ring."""
    rows = [x0]
    for _ in range(horizon):
        rows.append(ring_step(rule, rows[-1], n))
    return rows


def ring_word(x: int, n: int) -> str:
    """Length-``n`` word with cell 0 leftmost."""
    if x < 0 or x >> n:
        raise ValueError("integer has bits outside requested width")
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def word_to_int(word: str) -> int:
    """Inverse of :func:`ring_word` (cell 0 is bit 0)."""
    x = 0
    for i, ch in enumerate(word):
        if ch == "1":
            x |= 1 << i
        elif ch != "0":
            raise ValueError(f"invalid bit {ch!r}")
    return x


def shift_int(x: int, d: int, n: int) -> int:
    """Translate a row right by ``d`` cells mod ``n`` (``d`` may be negative)."""
    d %= n
    if d == 0:
        return x
    mask = (1 << n) - 1
    return ((x << d) | (x >> (n - d))) & mask


def shift_word(word: str, s: int) -> str:
    """``shift_s(w)[i] = w[(i - s) mod p]``."""
    p = len(word)
    return "".join(word[(i - s) % p] for i in range(p))


def min_spatial_period(word: str) -> int:
    """Minimal spatial period of a word (``len(word)`` if primitive)."""
    p = len(word)
    for d in range(1, p + 1):
        if p % d == 0 and word == word[:d] * (p // d):
            return d
    return p


def canonical_rotation(word: str) -> str:
    """Lexicographically least cyclic rotation."""
    p = len(word)
    return min(word[i:] + word[:i] for i in range(p))


def signed_shift(s: int, p: int) -> int:
    """Signed representative of ``s`` in ``(-p/2, p/2]``."""
    r = s % p
    return r - p if 2 * r > p else r


def temporal_period(p: int, s: int) -> int:
    """``L = p / gcd(p, s)`` for a shift orbit."""
    return p // math.gcd(p, s)


def ceil_log2(v: int) -> int:
    """``ceil(log2(v))`` for integer ``v >= 1``; ``0`` for ``v == 1``."""
    if v < 1:
        raise ValueError("ceil_log2 needs v >= 1")
    return (v - 1).bit_length()


def reflect_word(word: str) -> str:
    """Reverse a word: cell ``i`` maps to cell ``p-1-i``."""
    return word[::-1]


def sha256_json(obj) -> str:
    blob = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(blob).hexdigest()


# ---------------------------------------------------------------------------
# Reflection symmetry of a rule (declared gauge condition)
# ---------------------------------------------------------------------------


def rule_reflection_symmetric(rule: int) -> bool:
    """True iff ``f_R(l, c, h) = f_R(h, c, l)`` for all ``l, c, h in {0,1}``."""
    return all(
        rule_bit(rule, l, c, h) == rule_bit(rule, h, c, l)
        for l in (0, 1)
        for c in (0, 1)
        for h in (0, 1)
    )


def reflected_rule(rule: int) -> int:
    """Rule number of the left-right mirrored local function."""
    out = 0
    for triple in range(8):
        l = (triple >> 2) & 1
        c = (triple >> 1) & 1
        h = triple & 1
        if rule_bit(rule, h, c, l):
            out |= 1 << (4 * l + 2 * c + h)
    return out


# ---------------------------------------------------------------------------
# Rule-derived periodic background orbit library
# ---------------------------------------------------------------------------


def _cycles_of_rule(rule: int, p: int) -> List[List[int]]:
    """Exact functional-graph cycle decomposition of ``F_R`` on the ``p``-ring."""
    done = set()
    cycles: List[List[int]] = []
    for x in range(1 << p):
        if x in done:
            continue
        path: List[int] = []
        index: Dict[int, int] = {}
        cur = x
        while True:
            if cur in index:
                cycles.append(path[index[cur]:])
                break
            if cur in done:
                break
            index[cur] = len(path)
            path.append(cur)
            cur = ring_step(rule, cur, p)
        done.update(path)
    return cycles


def enumerate_background_orbits(
    rule: int, p_max: int, l_max: int
) -> List[Dict]:
    """All periodic orbits with minimal spatial period ``p <= p_max`` and
    temporal cycle length ``L <= l_max``, deduplicated by canonical rotation.

    Returns dicts with ``rule, p, L, shift_s, base_word, word_cycle,
    canonical_key, is_shift_orbit``.
    """
    orbits: Dict[str, Dict] = {}
    for p in range(1, p_max + 1):
        for cycle in _cycles_of_rule(rule, p):
            if len(cycle) > l_max:
                continue
            cycle_words = [ring_word(x, p) for x in cycle]
            if any(min_spatial_period(w) != p for w in cycle_words):
                continue
            key = min(canonical_rotation(w) for w in cycle_words)
            if key in orbits:
                continue
            start = min(
                i
                for i, w in enumerate(cycle_words)
                if canonical_rotation(w) == key
            )
            cycle_words = cycle_words[start:] + cycle_words[:start]
            base = cycle_words[0]
            nxt = ring_word(ring_step(rule, word_to_int(base), p), p)
            shifts = [s for s in range(p) if shift_word(base, s) == nxt]
            shift_s: Optional[int] = shifts[0] if shifts else None
            orbits[key] = {
                "rule": rule,
                "p": p,
                "L": len(cycle),
                "shift_s": shift_s,
                "base_word": base,
                "canonical_key": key,
                "word_cycle": cycle_words,
                "is_shift_orbit": shift_s is not None,
            }
    return sorted(orbits.values(), key=lambda o: (o["p"], o["base_word"]))


def orbit_label(orbit: Dict) -> str:
    """Stable compact label ``p{p}_L{L}_{base}`` (canonical rotation base)."""
    return f"p{orbit['p']}_L{orbit['L']}_{orbit['canonical_key']}"


def orbit_cycle_for_rule(rule: int, p_max: int, l_max: int) -> Dict[str, Dict]:
    """Indexed orbit library keyed by :func:`orbit_label`."""
    return {
        orbit_label(o): o
        for o in enumerate_background_orbits(rule, p_max, l_max)
    }


# ---------------------------------------------------------------------------
# Gauge canonicalization of configurations and trajectories
# ---------------------------------------------------------------------------


def canonical_row_gauge(x: int, n: int, rule: int) -> str:
    """Canonical representative of a ring row under the declared gauge group.

    Spatial translation is always allowed; reflection is allowed only when the
    rule is reflection-symmetric.  Temporal phase is trivial for a single row.
    """
    rotations = [shift_int(x, s, n) for s in range(n)]
    if rule_reflection_symmetric(rule):
        xr = word_to_int(reflect_word(ring_word(x, n)))
        rotations += [shift_int(xr, s, n) for s in range(n)]
    best = min(ring_word(y, n) for y in rotations)
    return best


def canonical_trajectory_gauge(rows: List[int], n: int, rule: int) -> str:
    """Canonical spacetime rectangle under translation (+ reflection if allowed)."""
    if not rows:
        return ""
    T = len(rows) - 1
    cands = []
    for s in range(n):
        cands.append(tuple(shift_int(r, s, n) for r in rows))
    if rule_reflection_symmetric(rule):
        for s in range(n):
            cands.append(
                tuple(
                    shift_int(
                        word_to_int(reflect_word(ring_word(r, n))), s, n
                    )
                    for r in rows
                )
            )
    best = min(cands)
    return sha256_json([f"{r:x}" for r in best])


# ---------------------------------------------------------------------------
# Local rule derivatives (causal influence across a cut)
# ---------------------------------------------------------------------------


def right_neighbour_influence(rule: int, left: int, centre: int) -> int:
    """``f_R(l,c,0) XOR f_R(l,c,1)``: does the right neighbour matter?"""
    return rule_bit(rule, left, centre, 0) ^ rule_bit(rule, left, centre, 1)


def left_neighbour_influence(rule: int, centre: int, right: int) -> int:
    """``f_R(0,c,h) XOR f_R(1,c,h)``: does the left neighbour matter?"""
    return rule_bit(rule, 0, centre, right) ^ rule_bit(rule, 1, centre, right)


def cut_influence(
    rule: int, x: int, n: int, cut: int
) -> Dict[str, int]:
    """Directional dependence of the two cells adjacent to ring cut ``cut``.

    ``cut`` is the index of the left cell; the cut lies between ``cut`` and
    ``cut + 1`` (mod ``n``).  Returns ``left_cell_depends_on_right`` (cell
    ``cut`` output depends on cell ``cut+1``) and
    ``right_cell_depends_on_left`` (cell ``cut+1`` output depends on cell
    ``cut``), both exact Boolean values for the observed local neighbourhood.
    """
    a = (x >> ((cut - 1) % n)) & 1
    b = (x >> (cut % n)) & 1
    c = (x >> ((cut + 1) % n)) & 1
    d = (x >> ((cut + 2) % n)) & 1
    return {
        "left_cell_depends_on_right": right_neighbour_influence(rule, a, b),
        "right_cell_depends_on_left": left_neighbour_influence(rule, b, c),
        "left_cell_depends_on_left": left_neighbour_influence(rule, a, b),
        "right_cell_depends_on_right": right_neighbour_influence(rule, b, c),
    }


def universal_zero_influence_cut_rules() -> List[int]:
    """Rules for which some (indeed every) spatial cut has zero influence for
    all local neighbourhoods.

    Condition: ``f(l,c,0)=f(l,c,1)`` for all ``l,c`` (no dependence on the
    right neighbour of the left cell) AND ``f(0,c,h)=f(1,c,h)`` for all
    ``c,h`` (no dependence on the left neighbour of the right cell).  This
    forces ``f`` to depend on the centre only.
    """
    out = []
    for rule in range(256):
        ok = all(
            rule_bit(rule, l, c, 0) == rule_bit(rule, l, c, 1)
            for l in (0, 1)
            for c in (0, 1)
        ) and all(
            rule_bit(rule, 0, c, h) == rule_bit(rule, 1, c, h)
            for c in (0, 1)
            for h in (0, 1)
        )
        if ok:
            out.append(rule)
    return out


# ---------------------------------------------------------------------------
# Block-time moving-frame boundary transducer (Round-9/11 descriptor)
# ---------------------------------------------------------------------------


def shrink_block(x: int, width: int, rule: int, steps: int) -> int:
    """Apply ``rule`` ``steps`` times on the interior of a finite block.

    ``x`` is a block of ``width`` bits (bit ``j`` = site ``j``); the result is
    the exact causal cone of the surviving ``width - 2*steps`` interior cells.
    """
    w = width
    for _ in range(steps):
        nxt = 0
        for j in range(w - 2):
            left = (x >> j) & 1
            centre = (x >> (j + 1)) & 1
            right = (x >> (j + 2)) & 1
            if rule_bit(rule, left, centre, right):
                nxt |= 1 << j
        x = nxt
        w -= 2
    return x


def state_readout(state: int, width: int, readout: str) -> int:
    """State-only Moore readout symbol of a window word."""
    if readout == "word":
        return state
    if readout == "edge":
        if width == 1:
            return state & 1
        return ((state >> (width - 1)) & 1) << 1 | (state & 1)
    if readout == "leading":
        return (state >> (width - 1)) & 1
    if readout == "trailing":
        return state & 1
    raise ValueError(f"unknown readout {readout!r}")


def readout_bits(width: int, readout: str) -> int:
    if readout == "word":
        return width
    if readout == "edge":
        return 1 if width == 1 else 2
    if readout in ("leading", "trailing"):
        return 1
    raise ValueError(f"unknown readout {readout!r}")


def moore_quotient(outputs: List[int], delta: List[List[int]]) -> Dict:
    """Exact eventual (Moore) quotient of a finite deterministic machine.

    Refinement is iterated until the class count is stable; the result is the
    coarsest partition refining the output partition and compatible with
    ``delta`` (Myhill-Nerode).
    """
    n = len(outputs)
    label: Dict[int, int] = {}
    part = [label.setdefault(o, len(label)) for o in outputs]
    q = len(label)
    while True:
        sigs = [
            (outputs[s], tuple(part[t] for t in delta[s])) for s in range(n)
        ]
        new_label: Dict[Tuple, int] = {}
        new_part = [new_label.setdefault(sig, len(new_label)) for sig in sigs]
        if len(new_label) == q:
            part = new_part
            break
        part = new_part
        q = len(new_label)
    return {
        "q_states": q,
        "class_of_state": part,
        "class_sizes": [part.count(c) for c in range(q)],
    }


def economy_profile(
    q_states: int,
    input_bits: int,
    output_bits: int,
    clock_bits: int = 0,
) -> Dict:
    """Declared exact economy profile (Round-9/11 convention; no scalar total)."""
    state_bits = ceil_log2(q_states)
    entries = q_states * (1 << input_bits)
    return {
        "q_states": q_states,
        "state_bits": state_bits,
        "clock_bits": clock_bits,
        "input_bits_per_step": input_bits,
        "output_bits_per_step": output_bits,
        "transition_entries": entries,
        "program_bits": entries * state_bits + q_states * output_bits,
    }


def frame_external_offsets(width: int, q: int, d: int) -> Dict:
    """Exact causal interface offsets of the moving window ``(w, q, d)``."""
    if abs(d) > q:
        raise ValueError("causal moving frame requires |d| <= q")
    left = list(range(d - q, 0))
    right = list(range(width, width + d + q))
    return {
        "left_offsets": left,
        "right_offsets": right,
        "offsets": left + right,
        "n_input_bits": len(left) + len(right),
    }


def block_frame_transducer(
    rule: int, width: int, q: int, d: int, readout: str = "word"
) -> Dict:
    """Exact block-time moving-frame boundary transducer (Round-9/11)."""
    ext = frame_external_offsets(width, q, d)
    offsets = ext["offsets"]
    n_in = ext["n_input_bits"]
    n_states = 1 << width
    base = d - q
    total_width = width + 2 * q
    delta: List[List[int]] = [[0] * (1 << n_in) for _ in range(n_states)]
    for s in range(n_states):
        for u in range(1 << n_in):
            block = 0
            for j in range(width):
                if (s >> j) & 1:
                    block |= 1 << (j - base)
            for k, off in enumerate(offsets):
                if (u >> k) & 1:
                    block |= 1 << (off - base)
            new_state = shrink_block(block, total_width, rule, q) & (
                (1 << width) - 1
            )
            delta[s][u] = new_state
    outputs = [state_readout(s, width, readout) for s in range(n_states)]
    out_bits = readout_bits(width, readout)
    quot = moore_quotient(outputs, delta)
    profile = economy_profile(
        quot["q_states"], n_in, out_bits, clock_bits=ceil_log2(q)
    )
    return {
        "rule": rule,
        "width": width,
        "q": q,
        "d": d,
        "readout": readout,
        "input_offsets": offsets,
        "profile": profile,
        "class_of_state": quot["class_of_state"],
        "class_sizes": quot["class_sizes"],
    }

