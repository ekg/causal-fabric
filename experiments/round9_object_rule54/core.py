"""Round-9 lane: constructive Rule-54 glider discovery and exact moving-region certificate.

Conventions (compatible with `experiments/round9_object_rule184` and the Round-9 brief):

* ECA rule convention: ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1``.
* Rule 54 is a radius-one Boolean CA on a periodic ring of declared length ``N``; its
  truth table is ``000->0, 001->1, 010->1, 011->0, 100->1, 101->1, 110->0, 111->0``,
  equal on all eight triples to ``(l | h) ^ c``.
* A periodic background is a spatial word of period ``s`` lying on a temporal cycle of
  length ``p`` under the rule (enumerated from the rule alone inside declared caps).
* Observations are bounded spacetime rows ``rows[t][i]`` on the ring (``t = 0..T``).
  The *defect* at time ``t`` relative to a declared background trajectory ``B_t`` is the
  exact set ``D_t = {i in 0..N-1 : rows[t][i] != B_t[i mod s]}``.
* A discovered moving defect is a bounded defect trajectory with an exact minimal
  temporal period ``p`` and displacement ``d`` satisfying ``D_{t+p} = D_t + d (mod N)``
  for all observed ``t``; its exact velocity is the rational ``d/p`` and its comoving
  shape is the set of centered relative offsets per phase.
* A moving region (window) is declared by ``(w, v, a)``: at time ``t`` it covers
  ``W_t = [a + v*t, a + v*t + w - 1]`` modulo ``N``.  The backward cone of ``W_{t+1}``
  at time ``t`` is the union of radius-one cones of its cells; the external input at
  step ``t`` is the row restricted to ``(backward cone) \\ W_t``.  This is the exact
  causal interface of the region.
* Boundary transducer: deterministic Moore machine with state = window word, input =
  external boundary bits, transition induced by ``f_rule``, declared readout = current
  window word (default) or a declared single-bit readout.  Minimization is exact Moore
  partition refinement of the reachable machine.
* All arithmetic is exact integer/rational/bit arithmetic; no floating point or
  numerical tolerance is used.  Bounded scans are not asymptotic claims.
"""
from __future__ import annotations

import hashlib
import itertools
from fractions import Fraction
from typing import Dict, Iterable, List, Sequence, Tuple

RULE_54 = 54


# ---------------------------------------------------------------------------
# Rule and exact finite ring simulation
# ---------------------------------------------------------------------------

def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    """Elementary CA bit lookup ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1``."""
    return (rule >> (4 * left + 2 * center + right)) & 1


def rule_truth_table(rule: int) -> List[Dict[str, int]]:
    """Truth table over all eight ``(l,c,h)`` triples in lexicographic order."""
    out = []
    for left in (0, 1):
        for center in (0, 1):
            for right in (0, 1):
                out.append(
                    {
                        "l": left,
                        "c": center,
                        "h": right,
                        "out": rule_bit(rule, left, center, right),
                    }
                )
    return out


def rule54_formula(left: int, center: int, right: int) -> int:
    """Closed form of Rule 54 under the repo convention: ``(l | h) ^ c``."""
    return (left | right) ^ center


def row_string(row: Sequence[int]) -> str:
    return "".join("1" if int(b) else "0" for b in row)


def step_ring(rule: int, row: Sequence[int]) -> List[int]:
    """One exact synchronous step of ``rule`` on a periodic ring."""
    n = len(row)
    return [
        rule_bit(rule, row[(i - 1) % n], row[i], row[(i + 1) % n])
        for i in range(n)
    ]


def simulate_ring(rule: int, initial_row: Sequence[int], steps: int) -> Dict[str, object]:
    """Exact radius-one evolution on a periodic ring of length ``len(initial_row)``."""
    if steps < 0:
        raise ValueError("steps must be >= 0")
    row = [int(b) for b in initial_row]
    if not row:
        raise ValueError("initial_row must be non-empty")
    rows = [row[:]]
    for _ in range(steps):
        row = step_ring(rule, row)
        rows.append(row[:])
    return {
        "rule": rule,
        "ring_size": len(row),
        "steps": steps,
        "rows": rows,
        "row_strings": [row_string(r) for r in rows],
        "initial_row_string": row_string(rows[0]),
    }


def bit_at_ring(sim: Dict[str, object], t: int, i: int) -> int:
    rows = sim["rows"]
    n = int(sim["ring_size"])  # type: ignore[arg-type]
    return int(rows[t][i % n])  # type: ignore[index]


def window_word_ring(
    rows: Sequence[Sequence[int]], t: int, start: int, w: int
) -> Tuple[int, ...]:
    n = len(rows[0])
    return tuple(int(rows[t][(start + j) % n]) for j in range(w))


def window_word_str_ring(
    rows: Sequence[Sequence[int]], t: int, start: int, w: int
) -> str:
    return row_string(window_word_ring(rows, t, start, w))


def minimal_spatial_period(word: Sequence[int]) -> int:
    """Smallest shift ``d | len(word)`` with ``word[i] == word[(i+d) % len]``."""
    s = len(word)
    for d in range(1, s + 1):
        if s % d == 0 and all(word[i] == word[(i + d) % s] for i in range(s)):
            return d
    return s


def step_periodic_word(rule: int, word: Sequence[int]) -> Tuple[int, ...]:
    """One rule step on a spatially periodic word (period = ``len(word)``)."""
    s = len(word)
    return tuple(
        rule_bit(rule, word[(i - 1) % s], word[i], word[(i + 1) % s])
        for i in range(s)
    )


def minimal_temporal_period(sequence: Sequence[object], max_period: int) -> int | None:
    """Smallest ``p in [1, max_period]`` with ``sequence[t+p] == sequence[t]``."""
    T = len(sequence) - 1
    for p in range(1, max_period + 1):
        if p > T:
            break
        if all(sequence[t] == sequence[t + p] for t in range(T + 1 - p)):
            return p
    return None


def deterministic_random_row(seed: int, n: int) -> List[int]:
    """Deterministic reproducible pseudo-random bit row (sha256 counter stream)."""
    bits: List[int] = []
    counter = 0
    while len(bits) < n:
        digest = hashlib.sha256(f"{seed}:{counter}".encode("utf-8")).digest()
        for byte in digest:
            for shift in range(8):
                bits.append((byte >> shift) & 1)
                if len(bits) >= n:
                    break
            if len(bits) >= n:
                break
        counter += 1
    return bits[:n]


# ---------------------------------------------------------------------------
# Periodic background discovery and bounded defect detection
# ---------------------------------------------------------------------------

def enumerate_periodic_background_cycles(
    rule: int, max_spatial_period: int, max_temporal_period: int
) -> List[Dict[str, object]]:
    """Enumerate all non-preperiodic spatial words up to the declared period caps.

    A cycle is recorded once at its minimal spatial period ``s`` and its exact
    temporal period ``p <= max_temporal_period``; its ``cycle_words`` are the
    consecutive spatially periodic words of one temporal orbit starting from the
    lexicographically smallest word of the cycle.
    """
    cycles: List[Dict[str, object]] = []
    for s in range(1, max_spatial_period + 1):
        words = [
            tuple((mask >> (s - 1 - i)) & 1 for i in range(s))
            for mask in range(1 << s)
        ]
        assigned: set = set()
        for word in words:
            if word in assigned:
                continue
            seen: Dict[Tuple[int, ...], int] = {}
            seq: List[Tuple[int, ...]] = []
            cur = word
            while cur not in seen and len(seq) <= max_temporal_period:
                seen[cur] = len(seq)
                seq.append(cur)
                cur = step_periodic_word(rule, cur)
            if cur != word or len(seq) > max_temporal_period:
                continue
            if minimal_spatial_period(seq[0]) != s:
                for x in seq:
                    assigned.add(x)
                continue
            cycles.append(
                {
                    "cycle_id": f"s{s}_p{len(seq)}_{row_string(seq[0])}",
                    "spatial_period": s,
                    "temporal_period": len(seq),
                    "cycle_words": [row_string(x) for x in seq],
                }
            )
            for x in seq:
                assigned.add(x)
    cycles.sort(key=lambda c: (int(c["spatial_period"]), int(c["temporal_period"]), str(c["cycle_id"])))  # type: ignore[arg-type]
    return cycles


def _cycle_bits(cycle: Dict[str, object]) -> List[Tuple[int, ...]]:
    return [
        tuple(int(ch) for ch in word) for word in cycle["cycle_words"]  # type: ignore[union-attr]
    ]


def detect_background_and_defects(
    rule: int,
    rows: Sequence[Sequence[int]],
    max_spatial_period: int,
    max_temporal_period: int,
    max_defect_cells: int,
) -> Dict[str, object]:
    """Find periodic backgrounds whose exact defect is bounded by ``max_defect_cells``.

    ``rows`` are bounded ring observations (``rows[t][i]``, ``t=0..T``).  Every
    periodic background cycle and every temporal phase of it is tested; a candidate
    is returned for every cycle-phase pair with its exact defect sets and sizes.
    """
    if not rows or not rows[0]:
        raise ValueError("rows must be a non-empty rectangular observation")
    n = len(rows[0])
    if any(len(r) != n for r in rows):
        raise ValueError("rows must all have the same ring size")
    cycles = enumerate_periodic_background_cycles(
        rule, max_spatial_period, max_temporal_period
    )
    candidates: List[Dict[str, object]] = []
    for cycle in cycles:
        s = int(cycle["spatial_period"])  # type: ignore[arg-type]
        p = int(cycle["temporal_period"])  # type: ignore[arg-type]
        cycle_bits = _cycle_bits(cycle)
        for phase in range(p):
            defect_sets: List[List[int]] = []
            defect_sizes: List[int] = []
            for t, row in enumerate(rows):
                bg = cycle_bits[(phase + t) % p]
                defect = [i for i in range(n) if int(row[i]) != int(bg[i % s])]
                defect_sets.append(defect)
                defect_sizes.append(len(defect))
            candidates.append(
                {
                    "cycle_id": cycle["cycle_id"],
                    "spatial_period": s,
                    "temporal_period": p,
                    "cycle_words": cycle["cycle_words"],
                    "phase": phase,
                    "background_t0_word": row_string(cycle_bits[phase]),
                    "max_defect_cells": max(defect_sizes),
                    "total_defect_cells": sum(defect_sizes),
                    "min_defect_cells": min(defect_sizes),
                    "defect_sizes_by_t": defect_sizes,
                    "defect_sets": defect_sets,
                    "_bounded": max(defect_sizes) <= max_defect_cells,
                    "_background_only": sum(defect_sizes) == 0,
                }
            )
    candidates.sort(
        key=lambda c: (
            int(c["max_defect_cells"]),  # type: ignore[arg-type]
            int(c["spatial_period"]),  # type: ignore[arg-type]
            int(c["temporal_period"]),  # type: ignore[arg-type]
            int(c["phase"]),  # type: ignore[arg-type]
            str(c["cycle_id"]),
        )
    )
    accepted = [
        c for c in candidates
        if bool(c["_bounded"]) and not bool(c["_background_only"])
    ]
    background_only = [c for c in candidates if bool(c["_background_only"])]
    return {
        "cycle_count": len(cycles),
        "cycles": cycles,
        "candidate_count": len(candidates),
        "candidates": candidates,
        "accepted_bounded_defect_count": len(accepted),
        "background_only_count": len(background_only),
        "accepted_bounded_defect": accepted,
        "background_only": background_only,
    }


def centered_residue(value: int, modulus: int) -> int:
    """Representative of ``value mod modulus`` in ``[-modulus//2, modulus//2]``."""
    r = value % modulus
    if r > modulus // 2:
        r -= modulus
    return r


def detect_defect_motion(
    defect_sets: Sequence[Sequence[int]],
    ring_size: int,
    max_defect_period: int,
    max_abs_displacement: int,
) -> Dict[str, object] | None:
    """Exact minimal-period translation search for a bounded defect trajectory.

    Finds the smallest ``p in [1, max_defect_period]`` and then the smallest
    ``|d| <= max_abs_displacement`` with ``D_{t+p} == D_t + d (mod ring_size)`` for
    every observed ``t``.  Returns ``None`` if no such pair exists inside the caps.
    """
    T = len(defect_sets) - 1
    found: Tuple[int, int] | None = None
    for p in range(1, max_defect_period + 1):
        if p > T:
            break
        for d in sorted(
            range(-max_abs_displacement, max_abs_displacement + 1),
            key=lambda x: (abs(x), x),
        ):
            ok = True
            for t in range(0, T + 1 - p):
                shifted = sorted((x + d) % ring_size for x in defect_sets[t])
                if shifted != list(defect_sets[t + p]):
                    ok = False
                    break
            if ok:
                found = (p, d)
                break
        if found is not None:
            break
    if found is None:
        return None
    p, d = found
    anchor = min(defect_sets[0]) if defect_sets[0] else 0
    shapes_by_phase: List[List[int]] = []
    shapes_consistent = True
    for r in range(p):
        expected: List[int] | None = None
        for t in range(r, T + 1, p):
            q = (t - r) // p
            relative = sorted(
                centered_residue(x - anchor - q * d, ring_size)
                for x in defect_sets[t]
            )
            if expected is None:
                expected = relative
            elif relative != expected:
                shapes_consistent = False
        shapes_by_phase.append(expected if expected is not None else [])
    velocity = Fraction(d, p)
    return {
        "period": p,
        "displacement": d,
        "velocity_num": velocity.numerator,
        "velocity_den": velocity.denominator,
        "velocity": str(velocity.numerator) if velocity.denominator == 1 else f"{velocity.numerator}/{velocity.denominator}",
        "moving": d != 0,
        "integer_velocity": d % p == 0,
        "anchor_at_t0": anchor,
        "shape_offsets_by_phase": shapes_by_phase,
        "shapes_consistent": shapes_consistent,
        "defect_size_min": min(len(s) for s in defect_sets),
        "defect_size_max": max(len(s) for s in defect_sets),
        "max_defect_period": max_defect_period,
        "max_abs_displacement": max_abs_displacement,
    }


def propose_window_from_motion(
    motion: Dict[str, object],
    defect_sets: Sequence[Sequence[int]],
    rows: Sequence[Sequence[int]],
    ring_size: int,
    max_window_period: int,
) -> Dict[str, object]:
    """Derive the minimal comoving contiguous window covering the discovered defect.

    For an integer velocity ``v = d/p`` the window is the smallest ``(w, v, a)`` whose
    cells contain every discovered defect cell at every observed time; the window
    word stream and its exact minimal period are read directly from the observation.
    """
    p = int(motion["period"])  # type: ignore[arg-type]
    d = int(motion["displacement"])  # type: ignore[arg-type]
    if d % p != 0:
        return {
            "integer_speed": False,
            "reason": "discovered rational velocity is not an integer number of cells per step",
            "velocity_num": motion["velocity_num"],
            "velocity_den": motion["velocity_den"],
        }
    v = d // p
    comoving_offsets = []
    for t, defect in enumerate(defect_sets):
        for x in defect:
            comoving_offsets.append(centered_residue(x - v * t, ring_size))
    if not comoving_offsets:
        return {"integer_speed": True, "found": False, "reason": "empty defect"}
    anchor = min(comoving_offsets)
    w = max(comoving_offsets) - anchor + 1
    # Verify containment at every observed t (module ring arithmetic).
    contained = True
    for t, defect in enumerate(defect_sets):
        for x in defect:
            off = centered_residue(x - v * t - anchor, ring_size)
            if off < 0 or off >= w:
                contained = False
    words = [
        window_word_str_ring(rows, t, anchor + v * t, w)
        for t in range(len(rows))
    ]
    input_offsets = window_interface(w, v)["input_offsets"]
    inputs = [
        row_string(
            tuple(
                int(rows[t][(anchor + v * t + off) % ring_size])
                for off in input_offsets
            )
        )
        for t in range(len(rows) - 1)
    ]
    outputs = words[:-1]
    return {
        "integer_speed": True,
        "found": True,
        "w": w,
        "v": v,
        "anchor": anchor,
        "defect_contained_all_times": contained,
        "input_offsets": input_offsets,
        "window_words": words,
        "window_word_set": sorted(set(words)),
        "window_word_period": minimal_temporal_period(words, max_window_period),
        "boundary_input_stream": inputs,
        "boundary_input_stream_set": sorted(set(inputs)),
        "boundary_output_stream": outputs,
        "boundary_output_stream_set": sorted(set(outputs)),
    }


def discover_objects(
    rule: int,
    rows: Sequence[Sequence[int]],
    max_spatial_period: int,
    max_temporal_period: int,
    max_defect_cells: int,
    max_defect_period: int,
    max_abs_displacement: int,
    max_window_period: int,
) -> Dict[str, object]:
    """Constructive background + moving-defect object discovery from observations only.

    The only inputs are the rule, the bounded ring observations, and the declared
    caps; no glider shape or velocity is assumed.  Accepted backgrounds are those
    with a non-empty defect bounded by ``max_defect_cells`` at every observed time.
    """
    detection = detect_background_and_defects(
        rule, rows, max_spatial_period, max_temporal_period, max_defect_cells
    )
    n = len(rows[0])
    objects: List[Dict[str, object]] = []
    accepted_summaries: List[Dict[str, object]] = []
    for candidate in detection["accepted_bounded_defect"]:  # type: ignore[index]
        defect_sets = candidate["defect_sets"]
        motion = detect_defect_motion(
            defect_sets, n, max_defect_period, max_abs_displacement
        )
        proposed = None
        if motion is not None:
            proposed = propose_window_from_motion(
                motion, defect_sets, rows, n, max_window_period
            )
        accepted_summaries.append(
            {
                "cycle_id": candidate["cycle_id"],
                "spatial_period": candidate["spatial_period"],
                "temporal_period": candidate["temporal_period"],
                "phase": candidate["phase"],
                "background_t0_word": candidate["background_t0_word"],
                "max_defect_cells": candidate["max_defect_cells"],
                "total_defect_cells": candidate["total_defect_cells"],
                "min_defect_cells": candidate["min_defect_cells"],
                "defect_sizes_by_t": candidate["defect_sizes_by_t"],
            }
        )
        objects.append(
            {
                "cycle_id": candidate["cycle_id"],
                "spatial_period": candidate["spatial_period"],
                "temporal_period": candidate["temporal_period"],
                "phase": candidate["phase"],
                "background_t0_word": candidate["background_t0_word"],
                "defect_sets": defect_sets,
                "defect_sizes_by_t": candidate["defect_sizes_by_t"],
                "max_defect_cells": candidate["max_defect_cells"],
                "motion": motion,
                "moving": bool(motion["moving"]) if motion is not None else False,
                "proposed_window": proposed,
            }
        )
    candidate_summaries = [
        {
            "cycle_id": c["cycle_id"],
            "spatial_period": c["spatial_period"],
            "temporal_period": c["temporal_period"],
            "phase": c["phase"],
            "background_t0_word": c["background_t0_word"],
            "max_defect_cells": c["max_defect_cells"],
            "total_defect_cells": c["total_defect_cells"],
            "min_defect_cells": c["min_defect_cells"],
            "bounded": c["_bounded"],
            "background_only": c["_background_only"],
        }
        for c in detection["candidates"]  # type: ignore[index]
    ]
    return {
        "rule": rule,
        "ring_size": n,
        "horizon": len(rows) - 1,
        "caps": {
            "max_spatial_period": max_spatial_period,
            "max_temporal_period": max_temporal_period,
            "max_defect_cells": max_defect_cells,
            "max_defect_period": max_defect_period,
            "max_abs_displacement": max_abs_displacement,
            "max_window_period": max_window_period,
        },
        "cycle_count": detection["cycle_count"],
        "candidate_background_count": detection["candidate_count"],
        "accepted_bounded_defect_count": detection["accepted_bounded_defect_count"],
        "background_only_count": detection["background_only_count"],
        "candidate_backgrounds": candidate_summaries,
        "accepted_bounded_defects": accepted_summaries,
        "objects": objects,
        "moving_objects": [o for o in objects if o["moving"]],
        "static_objects": [o for o in objects if not o["moving"]],
    }


# ---------------------------------------------------------------------------
# Window boundary transducer (exact, finite, minimizable)
# ---------------------------------------------------------------------------

def _ceil_log2(n: int) -> int:
    if n <= 1:
        return 0
    return (n - 1).bit_length()


def window_interface(w: int, v: int) -> Dict[str, List[int]]:
    """Exact causal interface of a width-``w`` window moving with integer speed ``v``.

    Relative to the window start at time ``t``:
    * old window covers offsets ``0 .. w-1``;
    * new window at ``t+1`` covers offsets ``v .. v+w-1``;
    * the backward cone of the new window needs offsets ``q-1, q, q+1`` for each new
      offset ``q``; those outside the old window are the external inputs.
    """
    if w < 1:
        raise ValueError("width must be >= 1")
    new_offsets = list(range(v, v + w))
    needed = set()
    for q in new_offsets:
        needed.update((q - 1, q, q + 1))
    old = set(range(w))
    input_offsets = sorted(needed - old)
    return {
        "new_offsets": new_offsets,
        "input_offsets": input_offsets,
        "output_offsets_dropped": sorted(old - set(new_offsets)),
    }


def build_window_transducer(
    rule: int,
    w: int,
    v: int,
    initial_word: Sequence[int],
    output_mode: str = "window_word",
) -> Dict[str, object]:
    """Build and minimize the moving-window Moore boundary transducer.

    State = window word.  Input = bits on the causal external offsets returned by
    ``window_interface``.  Transition = one exact application of ``f_rule`` on each
    cell of the new window.  Declared readout:
      * ``window_word``  -- the full current window word (default);
      * ``leading_bit``  -- the direction-of-motion leading window bit;
      * ``trailing_bit`` -- the direction-of-motion trailing window bit.
    The reachable machine is minimized by exact Moore partition refinement.
    """
    interface = window_interface(w, v)
    new_offsets = interface["new_offsets"]
    input_offsets = interface["input_offsets"]
    initial = tuple(int(b) for b in initial_word)
    if len(initial) != w:
        raise ValueError("initial_word length must equal w")
    alphabet = sorted(itertools.product((0, 1), repeat=len(input_offsets)))

    def next_state(state: Tuple[int, ...], inp: Tuple[int, ...]) -> Tuple[int, ...]:
        pos = {p: state[p] for p in range(w)}
        for idx, off in enumerate(input_offsets):
            pos[off] = inp[idx]
        return tuple(
            rule_bit(rule, pos[q - 1], pos[q], pos[q + 1]) for q in new_offsets
        )

    def out_of(state: Tuple[int, ...]) -> Tuple[int, ...]:
        if output_mode == "window_word":
            return state
        if output_mode == "leading_bit":
            return (state[-1],)
        if output_mode == "trailing_bit":
            return (state[0],)
        raise ValueError(f"unknown output_mode {output_mode!r}")

    seen = {initial}
    queue = [initial]
    while queue:
        s = queue.pop(0)
        for inp in alphabet:
            ns = next_state(s, inp)
            if ns not in seen:
                seen.add(ns)
                queue.append(ns)
    reachable = sorted(seen)
    trans = {s: {inp: next_state(s, inp) for inp in alphabet} for s in reachable}

    part = {s: out_of(s) for s in reachable}
    prev_classes = len(set(part.values()))
    while True:
        sig_to_id: Dict[Tuple[object, ...], int] = {}
        newpart: Dict[Tuple[int, ...], int] = {}
        for s in reachable:
            sig = (
                out_of(s),
                tuple(part[trans[s][inp]] for inp in alphabet),
            )
            if sig not in sig_to_id:
                sig_to_id[sig] = len(sig_to_id)
            newpart[s] = sig_to_id[sig]
        nclasses = len(set(newpart.values()))
        part = newpart
        if nclasses == prev_classes:
            break
        prev_classes = nclasses

    class_ids = sorted(set(part.values()))
    members = {
        cid: sorted(s for s in reachable if part[s] == cid) for cid in class_ids
    }
    reps = {cid: members[cid][0] for cid in class_ids}
    class_trans: Dict[int, Dict[str, int]] = {}
    class_output: Dict[int, Tuple[int, ...]] = {}
    for cid in class_ids:
        rep = reps[cid]
        class_output[cid] = out_of(rep)
        row = {}
        for inp in alphabet:
            tgt_cid = part[trans[rep][inp]]
            for s in members[cid]:
                if part[trans[s][inp]] != tgt_cid:
                    raise AssertionError("partition refinement not stable")
            row[row_string(inp)] = tgt_cid
        class_trans[cid] = row

    output_bits = len(out_of(initial))
    q = len(class_ids)
    input_bits = len(input_offsets)
    entries = q * len(alphabet)
    cost = {
        "q_minimal_states": q,
        "state_bits": _ceil_log2(q),
        "input_bits_per_step": input_bits,
        "output_bits_per_step": output_bits,
        "interface_bits_per_step": input_bits + output_bits,
        "transition_entries": entries,
        "program_bits_table_encoding": entries * (_ceil_log2(q) + output_bits),
        "clock_bits_declared": 0,
        "initial_state_bits": _ceil_log2(q),
        "full_window_retained_bits": w,
    }
    return {
        "rule": rule,
        "w": w,
        "v": v,
        "initial_word": row_string(initial),
        "output_mode": output_mode,
        "input_offsets": input_offsets,
        "input_bits_per_step": input_bits,
        "alphabet": [row_string(inp) for inp in alphabet],
        "reachable_states": [row_string(s) for s in reachable],
        "reachable_state_count": len(reachable),
        "all_window_words": [row_string(bits) for bits in itertools.product((0, 1), repeat=w)],
        "reachable_transition_table": {
            row_string(s): {row_string(inp): row_string(trans[s][inp]) for inp in alphabet}
            for s in reachable
        },
        "minimal_states": q,
        "minimal_class_members": {
            str(cid): [row_string(s) for s in members[cid]] for cid in class_ids
        },
        "minimal_state_representatives": {
            str(cid): row_string(reps[cid]) for cid in class_ids
        },
        "minimal_outputs": {
            str(cid): row_string(class_output[cid]) for cid in class_ids
        },
        "minimal_transition_table": {
            str(cid): class_trans[cid] for cid in class_ids
        },
        "cost": cost,
    }


def sensor_analysis(transducer: Dict[str, object]) -> Dict[str, object]:
    """Exact input-channel (sensor) influence analysis of the reachable transducer."""
    table: Dict[str, Dict[str, str]] = transducer["reachable_transition_table"]  # type: ignore[assignment]
    alphabet: List[str] = transducer["alphabet"]  # type: ignore[assignment]
    input_bits = int(transducer["input_bits_per_step"])  # type: ignore[arg-type]
    per_state: Dict[str, object] = {}
    max_distinct = 0
    for state, row in sorted(table.items()):
        distinct = sorted(set(row.values()))
        max_distinct = max(max_distinct, len(distinct))
        bit_sensitive = []
        witnesses = {}
        for bit_idx in range(input_bits):
            found = None
            for a in alphabet:
                for b in alphabet:
                    if a == b:
                        continue
                    if any(a[k] != b[k] for k in range(input_bits) if k != bit_idx):
                        continue
                    if a[bit_idx] == b[bit_idx]:
                        continue
                    if row[a] != row[b]:
                        found = {
                            "input_a": a,
                            "input_b": b,
                            "next_a": row[a],
                            "next_b": row[b],
                        }
                        break
                if found is not None:
                    break
            bit_sensitive.append(found is not None)
            if found is not None:
                witnesses[f"bit_{bit_idx}"] = found
        per_state[state] = {
            "distinct_next_states": distinct,
            "distinct_next_state_count": len(distinct),
            "min_input_symbols_for_state": len(distinct),
            "min_input_bits_for_state": _ceil_log2(len(distinct)),
            "bit_sensitive": bit_sensitive,
            "witnesses": witnesses,
        }
    min_input_symbols = max_distinct
    min_input_bits = _ceil_log2(max_distinct)
    return {
        "per_state": per_state,
        "max_distinct_next_states": max_distinct,
        "min_input_symbols_needed": min_input_symbols,
        "min_input_bits_needed": min_input_bits,
        "declared_input_offsets": transducer["input_offsets"],
        "declared_input_bits": input_bits,
        "interface_is_minimal": input_bits == min_input_bits,
    }


def actuator_and_memory_analysis(transducer: Dict[str, object]) -> Dict[str, object]:
    """Output (actuator) controllability and residual-memory accounting."""
    table: Dict[str, Dict[str, str]] = transducer["reachable_transition_table"]  # type: ignore[assignment]
    alphabet: List[str] = transducer["alphabet"]  # type: ignore[assignment]
    outputs = transducer["minimal_outputs"]  # type: ignore[assignment]
    members = transducer["minimal_class_members"]  # type: ignore[assignment]
    change_inputs: Dict[str, List[str]] = {}
    for state, row in sorted(table.items()):
        changed = sorted(inp for inp in alphabet if row[inp] != state)
        change_inputs[state] = changed
    return {
        "output_mode": transducer["output_mode"],
        "minimal_state_count": transducer["minimal_states"],
        "minimal_class_members": members,
        "minimal_outputs": outputs,
        "reachable_readout_values": len(outputs),  # type: ignore[arg-type]
        "output_change_inputs_from_state": change_inputs,
        "output_is_state_readout": transducer["output_mode"] == "window_word",
        "output_channel_controlled_by_state": True,
        "residual_memory_bits": transducer["cost"]["state_bits"],  # type: ignore[index]
    }


def on_trajectory_analysis(
    transducer: Dict[str, object],
    window_words: Sequence[str],
    window_word_period: int | None,
) -> Dict[str, object]:
    """Compare the full behavioral quotient with the observed (single-stream) cycle."""
    visited = sorted(set(window_words))
    reachable = list(transducer["reachable_states"])  # type: ignore[arg-type]
    return {
        "observed_window_words": list(window_words),
        "observed_window_word_set": visited,
        "observed_window_word_period": window_word_period,
        "visited_state_count": len(visited),
        "visited_states_are_reachable": all(s in reachable for s in visited),
        "reachable_state_count": len(reachable),
        "visited_state_bits": _ceil_log2(len(visited)),
        "behavioral_state_bits": transducer["cost"]["state_bits"],  # type: ignore[index]
    }


# ---------------------------------------------------------------------------
# Moving-region certificate and velocity refutation
# ---------------------------------------------------------------------------

def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def moving_region_certificate(
    rule: int,
    initial_row: Sequence[int],
    steps: int,
    w: int,
    v: int,
    anchor: int,
    horizon: int,
    max_window_period: int = 4,
) -> Dict[str, object]:
    """Exact certificate for a declared moving region over ``t = 0 .. horizon``."""
    sim = simulate_ring(rule, initial_row, steps)
    if horizon > steps:
        raise ValueError("horizon must be <= simulation steps")
    rows = sim["rows"]
    n = int(sim["ring_size"])  # type: ignore[arg-type]
    interface = window_interface(w, v)
    input_offsets = interface["input_offsets"]
    words = [
        window_word_ring(rows, t, anchor + v * t, w)  # type: ignore[arg-type]
        for t in range(horizon + 1)
    ]
    words_str = [row_string(word) for word in words]
    input_stream = []
    output_stream = []
    for t in range(horizon):
        start = anchor + v * t
        bits = tuple(
            int(rows[t][(start + off) % n])  # type: ignore[index]
            for off in input_offsets
        )
        input_stream.append(row_string(bits))
        output_stream.append(words_str[t])
    lines = [f"rule={rule};N={n};w={w};v={v};anchor={anchor};T={horizon}"]
    for t in range(horizon + 1):
        start = anchor + v * t
        for j in range(w):
            i = start + j
            lines.append(f"{i % n},{t},{int(rows[t][i % n])}")  # type: ignore[index]
    spacetime_text = "\n".join(lines) + "\n"
    word_text = "\n".join(f"{t},{word}" for t, word in enumerate(words_str)) + "\n"
    input_text = "\n".join(f"{t},{s}" for t, s in enumerate(input_stream)) + "\n"
    output_text = "\n".join(f"{t},{s}" for t, s in enumerate(output_stream)) + "\n"
    ring_lines = [f"rule={rule};N={n};T={horizon}"]
    for t in range(horizon + 1):
        ring_lines.append(f"{t},{row_string(rows[t])}")  # type: ignore[index]
    ring_text = "\n".join(ring_lines) + "\n"
    return {
        "rule": rule,
        "ring_size": n,
        "initial_row_string": row_string(initial_row),
        "initial_row_sha256": sha256_text(row_string(initial_row) + "\n"),
        "background": "periodic ether background 0001 (see certificate.object.background)",
        "window": {"w": w, "v": v, "anchor": anchor},
        "horizon": horizon,
        "input_offsets": input_offsets,
        "window_words": words_str,
        "window_word_set": sorted(set(words_str)),
        "window_word_period": minimal_temporal_period(words_str, max_window_period),
        "boundary_input_stream": input_stream,
        "boundary_input_stream_set": sorted(set(input_stream)),
        "boundary_output_stream": output_stream,
        "boundary_output_stream_set": sorted(set(output_stream)),
        "spacetime_sha256": sha256_text(spacetime_text),
        "window_word_sha256": sha256_text(word_text),
        "boundary_input_sha256": sha256_text(input_text),
        "boundary_output_sha256": sha256_text(output_text),
        "ring_spacetime_sha256": sha256_text(ring_text),
        "spacetime_cell_count": (horizon + 1) * w,
    }


def defect_velocity_refutation_table(
    defect_sets: Sequence[Sequence[int]],
    ring_size: int,
    candidate_velocities: Iterable[int],
    true_velocity: int | None = None,
) -> List[Dict[str, object]]:
    """One-step exact defect displacement refutation for integer candidate speeds.

    Compares ``D_1`` with ``D_0`` translated by ``v``.  For the canonical glider
    (defect period 1) this refutes every integer speed other than the true one.
    """
    d0 = list(defect_sets[0])
    d1 = list(defect_sets[1])
    out = []
    for v in sorted(set(int(x) for x in candidate_velocities)):
        shifted = sorted((x + v) % ring_size for x in d0)
        matches = shifted == d1
        rec: Dict[str, object] = {
            "v": v,
            "D0": d0,
            "shifted_D0_by_v": shifted,
            "D1": d1,
            "matches": matches,
        }
        if true_velocity is not None:
            rec["matches_expected_true_speed"] = (v == true_velocity) == matches
        out.append(rec)
    return out


def run_all() -> Dict[str, object]:
    """Full deterministic battery for the Round-9 Rule-54 object lane."""
    rule = RULE_54
    ring_size = 64
    steps = 20
    horizon = 20
    max_spatial_period = 4
    max_temporal_period = 4
    max_defect_cells = 4
    max_defect_period = 4
    max_abs_displacement = 6
    max_window_period = 4
    widths = [1, 2, 3, 4]
    velocities = [-2, -1, 0, 1, 2]
    candidate_velocities = [-2, -1, 0, 1, 2]
    negative_control_random_seeds = [101, 102, 103]

    # 0. Rule semantics and periodic background cycles from the rule alone.
    truth = rule_truth_table(rule)
    formula_checks = [
        {
            "triple": f"{row['l']}{row['c']}{row['h']}",
            "out": row["out"],
            "formula": rule54_formula(row["l"], row["c"], row["h"]),
            "match": row["out"] == rule54_formula(row["l"], row["c"], row["h"]),
        }
        for row in truth
    ]
    cycles = enumerate_periodic_background_cycles(
        rule, max_spatial_period, max_temporal_period
    )
    ether_cycle = next(
        c for c in cycles
        if int(c["spatial_period"]) == 4  # type: ignore[arg-type]
        and int(c["temporal_period"]) == 4  # type: ignore[arg-type]
        and str(c["cycle_id"]).startswith("s4_p4_0001")
    )

    # 1. Canonical periodic-background + single-defect seed (declared explicitly).
    ether_row = [0, 0, 0, 1] * (ring_size // 4)
    defect_seed_sites = [1, 2]
    seed_row = ether_row[:]
    for i in defect_seed_sites:
        seed_row[i] = 1 - seed_row[i]
    seed_sim = simulate_ring(rule, seed_row, steps)
    canonical_discovery = discover_objects(
        rule,
        seed_sim["rows"],  # type: ignore[arg-type]
        max_spatial_period=max_spatial_period,
        max_temporal_period=max_temporal_period,
        max_defect_cells=max_defect_cells,
        max_defect_period=max_defect_period,
        max_abs_displacement=max_abs_displacement,
        max_window_period=max_window_period,
    )
    canonical_objects = canonical_discovery["objects"]  # type: ignore[index]
    canonical_moving = canonical_discovery["moving_objects"]  # type: ignore[index]
    if len(canonical_moving) != 1:
        raise AssertionError(
            f"expected exactly one moving object on canonical seed, got {len(canonical_moving)}"
        )
    object0 = canonical_moving[0]
    motion0 = object0["motion"]
    proposed0 = object0["proposed_window"]
    if proposed0 is None or not proposed0.get("found"):
        raise AssertionError("canonical discovered defect did not propose a window")
    cert_w = int(proposed0["w"])
    cert_v = int(proposed0["v"])
    cert_a = int(proposed0["anchor"])
    certificate_region = moving_region_certificate(
        rule=rule,
        initial_row=seed_row,
        steps=steps,
        w=cert_w,
        v=cert_v,
        anchor=cert_a,
        horizon=horizon,
        max_window_period=max_window_period,
    )
    velocity_refutations = defect_velocity_refutation_table(
        object0["defect_sets"],
        ring_size,
        candidate_velocities,
        true_velocity=int(motion0["velocity_num"]) if int(motion0["velocity_den"]) == 1 else None,
    )
    certificate = {
        "object": {
            "name": "rule54_right_glider",
            "background": {
                "cycle_id": object0["cycle_id"],
                "spatial_period": object0["spatial_period"],
                "temporal_period": object0["temporal_period"],
                "t0_word": object0["background_t0_word"],
                "cycle_words": ether_cycle["cycle_words"],
                "phase": object0["phase"],
            },
            "defect": {
                "defect_cell_count": object0["max_defect_cells"],
                "defect_sizes_by_t": object0["defect_sizes_by_t"],
                "velocity_num": motion0["velocity_num"],
                "velocity_den": motion0["velocity_den"],
                "velocity": motion0["velocity"],
                "period": motion0["period"],
                "displacement": motion0["displacement"],
                "anchor_at_t0": motion0["anchor_at_t0"],
                "shape_offsets_by_phase": motion0["shape_offsets_by_phase"],
                "phase_at_t0": 0,
            },
            "window": {"w": cert_w, "v": cert_v, "anchor": cert_a},
            "window_word_period": certificate_region["window_word_period"],
            "window_word_sequence": certificate_region["window_words"],
            "boundary_input_sequence": certificate_region["boundary_input_stream"],
            "boundary_output_sequence": certificate_region["boundary_output_stream"],
            "selection_criterion": (
                "discovery-derived: minimal contiguous comoving window covering every "
                "discovered defect cell at every observed time (no shape/velocity hardcoded)"
            ),
        },
        "region": certificate_region,
        "velocity_refutation_table": velocity_refutations,
        "long_horizon_word_alternates": (
            len(set(certificate_region["window_words"])) == 2
            and all(
                certificate_region["window_words"][t] != certificate_region["window_words"][t + 1]
                for t in range(horizon)
            )
        ),
        "long_horizon_input_constant": len(set(certificate_region["boundary_input_stream"])) == 1,
    }

    # 2. Boundary transducers and cost vectors for canonical and alternative windows.
    # Initial words are read from the canonical seed row at the declared anchors.
    def initial_word_at(anchor: int, w: int) -> Tuple[int, ...]:
        return tuple(int(seed_row[(anchor + j) % ring_size]) for j in range(w))

    alternatives = [
        ("canonical_w2_v1_11", 2, 1, initial_word_at(cert_a, 2), "window_word"),
        ("canonical_w2_v1_11_leading", 2, 1, initial_word_at(cert_a, 2), "leading_bit"),
        ("canonical_w2_v1_11_trailing", 2, 1, initial_word_at(cert_a, 2), "trailing_bit"),
        ("narrow_w1_v1_1", 1, 1, initial_word_at(cert_a, 1), "window_word"),
        ("wide_w3_v1_011", 3, 1, initial_word_at(0, 3), "window_word"),
        ("wide_w4_v1_0111", 4, 1, initial_word_at(0, 4), "window_word"),
        ("anchor_shift_w2_v1_01_at0", 2, 1, initial_word_at(0, 2), "window_word"),
        ("anchor_shift_w2_v1_10_at3", 2, 1, initial_word_at(3, 2), "window_word"),
        ("static_w2_v0_11", 2, 0, initial_word_at(cert_a, 2), "window_word"),
        ("wrong_speed_w2_v2_11", 2, 2, initial_word_at(cert_a, 2), "window_word"),
        ("wrong_speed_w2_vm1_11", 2, -1, initial_word_at(cert_a, 2), "window_word"),
    ]
    transducers: Dict[str, Dict[str, object]] = {}
    for name, w, v, init_word, mode in alternatives:
        t = build_window_transducer(rule, w, v, init_word, output_mode=mode)
        t["name"] = name
        transducers[name] = t

    canonical_t = transducers["canonical_w2_v1_11"]
    sensors_full = sensor_analysis(canonical_t)
    sensors_leading = sensor_analysis(transducers["canonical_w2_v1_11_leading"])
    actuators_memory = {
        "full_word_readout": actuator_and_memory_analysis(canonical_t),
        "leading_bit_readout": actuator_and_memory_analysis(
            transducers["canonical_w2_v1_11_leading"]
        ),
    }
    on_trajectory = on_trajectory_analysis(
        canonical_t,
        certificate_region["window_words"],
        certificate_region["window_word_period"],
    )

    # 3. Adversarial alternative regions, speeds and frames (exact bounded).
    def window_stream(
        w: int, v: int, anchor: int, horizon: int = horizon  # type: ignore[assignment]
    ) -> Dict[str, object]:
        cert = moving_region_certificate(
            rule=rule,
            initial_row=seed_row,
            steps=steps,
            w=w,
            v=v,
            anchor=anchor,
            horizon=horizon,
            max_window_period=max_window_period,
        )
        # Defect cells relative to the discovered background (0001 cycle) inside W_t.
        defect_sets = object0["defect_sets"]
        inside = []
        for t in range(horizon + 1):
            start = anchor + v * t
            cells = {(start + j) % ring_size for j in range(w)}
            inside.append(len(cells.intersection(defect_sets[t])))
        return {
            "certificate": cert,
            "defect_cells_inside_window_by_t": inside,
            "defect_contained_all_times": all(c == int(object0["max_defect_cells"]) for c in inside),
            "minimal_word_period": cert["window_word_period"],
        }

    static_on_path = window_stream(2, 0, cert_a, horizon=8)
    static_far_ahead = window_stream(2, 0, 40)
    static_behind = window_stream(2, 0, 30)
    wrong_speed_v2 = window_stream(2, 2, cert_a, horizon=8)
    wrong_speed_vm1 = window_stream(2, -1, cert_a, horizon=8)
    anchor_shift_at0_stream = window_stream(2, 1, 0, horizon=8)
    anchor_shift_at3_stream = window_stream(2, 1, 3, horizon=8)
    wide3_stream = window_stream(3, 1, 0, horizon=8)
    wide4_stream = window_stream(4, 1, 0, horizon=8)
    narrow1_stream = window_stream(1, 1, cert_a, horizon=8)

    cost_table = []
    for name, t in transducers.items():
        cost_table.append(
            {
                "name": name,
                "w": t["w"],
                "v": t["v"],
                "initial_word": t["initial_word"],
                "output_mode": t["output_mode"],
                "input_offsets": t["input_offsets"],
                "reachable_state_count": t["reachable_state_count"],
                "minimal_states": t["minimal_states"],
                "cost": t["cost"],
            }
        )

    # 4. Alternative objects discovered by the same algorithm (no hardcoding):
    #    left-moving glider (sign/velocity control) and a static bound defect.
    left_seed_row = ether_row[:]
    left_defect_sites = [24, 25]
    for i in left_defect_sites:
        left_seed_row[i] = 1 - left_seed_row[i]
    left_sim = simulate_ring(rule, left_seed_row, steps)
    left_discovery = discover_objects(
        rule,
        left_sim["rows"],  # type: ignore[arg-type]
        max_spatial_period=max_spatial_period,
        max_temporal_period=max_temporal_period,
        max_defect_cells=max_defect_cells,
        max_defect_period=max_defect_period,
        max_abs_displacement=max_abs_displacement,
        max_window_period=max_window_period,
    )
    left_moving = left_discovery["moving_objects"]  # type: ignore[index]
    left_object = left_moving[0] if left_moving else None
    left_proposed = left_object["proposed_window"] if left_object is not None else None

    static_seed_row = ether_row[:]
    static_seed_row[1] = 1
    static_seed_row[3] = 0
    static_sim = simulate_ring(rule, static_seed_row, steps)
    static_discovery = discover_objects(
        rule,
        static_sim["rows"],  # type: ignore[arg-type]
        max_spatial_period=max_spatial_period,
        max_temporal_period=max_temporal_period,
        max_defect_cells=max_defect_cells,
        max_defect_period=max_defect_period,
        max_abs_displacement=max_abs_displacement,
        max_window_period=max_window_period,
    )
    static_objects = static_discovery["static_objects"]  # type: ignore[index]
    static_object = static_objects[0] if static_objects else None

    # 5. Environment dependencies: boundary-stream control and zero-background contrast.
    orbit_input_symbols = list(canonical_t["alphabet"])
    constant_input_orbits = {}
    start_state = canonical_t["initial_word"]
    table_full = canonical_t["reachable_transition_table"]
    for symbol in orbit_input_symbols:
        seq = []
        state = start_state
        for _ in range(8):
            seq.append(state)
            state = table_full[state][symbol]
        constant_input_orbits[symbol] = {
            "state_sequence": seq,
            "state_set": sorted(set(seq)),
            "period_of_8_step_sequence": minimal_temporal_period(seq, 4),
            "last_state_after_8_steps": seq[-1],
            "tail_constant_last_3": len(set(seq[-3:])) == 1,
        }

    zero_bg_seed = [0] * ring_size
    for i in defect_seed_sites:
        zero_bg_seed[i] = 1
    zero_bg_sim = simulate_ring(rule, zero_bg_seed, steps)
    zero_bg_discovery = discover_objects(
        rule,
        zero_bg_sim["rows"],  # type: ignore[arg-type]
        max_spatial_period=max_spatial_period,
        max_temporal_period=max_temporal_period,
        max_defect_cells=max_defect_cells,
        max_defect_period=max_defect_period,
        max_abs_displacement=max_abs_displacement,
        max_window_period=max_window_period,
    )
    zero_bg_ones_by_t = [sum(r) for r in zero_bg_sim["rows"]]  # type: ignore[union-attr]
    environment = {
        "declared_external_input_offsets": canonical_t["input_offsets"],
        "input_offsets_nonnegative": all(
            off >= 0 for off in canonical_t["input_offsets"]  # type: ignore[union-attr]
        ),
        "actual_boundary_input_stream": certificate_region["boundary_input_stream"],
        "actual_boundary_input_stream_set": certificate_region["boundary_input_stream_set"],
        "constant_input_orbits_from_initial_state": constant_input_orbits,
        "zero_background_same_perturbation": {
            "seed_sites": defect_seed_sites,
            "ones_count_by_t": zero_bg_ones_by_t,
            "best_candidate_max_defect_cells": min(
                c["max_defect_cells"]
                for c in zero_bg_discovery["candidate_backgrounds"]  # type: ignore[index]
            ),
            "accepted_bounded_defect_count": zero_bg_discovery["accepted_bounded_defect_count"],
            "object_count": len(zero_bg_discovery["objects"]),  # type: ignore[arg-type]
            "rejected": zero_bg_discovery["accepted_bounded_defect_count"] == 0,
        },
    }

    # 6. Negative controls: chaotic/random patterns and background-only seeds rejected.
    controls: Dict[str, object] = {}

    def control_record(
        rule_value: int, seed_row_value: Sequence[int], kind: str
    ) -> Dict[str, object]:
        sim = simulate_ring(rule_value, seed_row_value, steps)
        disc = discover_objects(
            rule_value,
            sim["rows"],  # type: ignore[arg-type]
            max_spatial_period=max_spatial_period,
            max_temporal_period=max_temporal_period,
            max_defect_cells=max_defect_cells,
            max_defect_period=max_defect_period,
            max_abs_displacement=max_abs_displacement,
            max_window_period=max_window_period,
        )
        best = min(
            c["max_defect_cells"]
            for c in disc["candidate_backgrounds"]  # type: ignore[index]
        ) if disc["candidate_backgrounds"] else None  # type: ignore[index]
        return {
            "kind": kind,
            "rule": rule_value,
            "ring_size": ring_size,
            "initial_row_string": row_string(seed_row_value),
            "initial_row_sha256": sha256_text(row_string(seed_row_value) + "\n"),
            "candidate_background_count": disc["candidate_background_count"],
            "accepted_bounded_defect_count": disc["accepted_bounded_defect_count"],
            "background_only_count": disc["background_only_count"],
            "object_count": len(disc["objects"]),  # type: ignore[arg-type]
            "moving_object_count": len(disc["moving_objects"]),  # type: ignore[arg-type]
            "best_candidate_max_defect_cells": best,
            "rejected": disc["accepted_bounded_defect_count"] == 0,
            "accepted_backgrounds": disc["accepted_bounded_defects"],  # type: ignore[index]
        }

    controls["rule54_all_zero_ring"] = control_record(rule, [0] * ring_size, "zero background")
    controls["rule54_ether_only"] = control_record(rule, ether_row, "background only")
    controls["rule54_zero_bg_defect_seed"] = control_record(
        rule, zero_bg_seed, "same perturbation without ether background"
    )
    perturbed_0011 = [0, 0, 1, 1] * (ring_size // 4)
    perturbed_0011[0] = 1 - perturbed_0011[0]
    controls["rule54_0011_background_perturbed"] = control_record(
        rule, perturbed_0011, "alternative periodic background with localized perturbation"
    )
    random_controls = []
    for rule_value in (54, 90, 110):
        for seed in negative_control_random_seeds:
            row = deterministic_random_row(seed, ring_size)
            rec = control_record(rule_value, row, "deterministic pseudo-random row")
            rec["seed"] = seed
            random_controls.append(rec)
            controls[f"random_rule{rule_value}_seed{seed}"] = rec

    # 7. Candidate background comparison table on the canonical observation.
    background_candidate_table = [
        {
            "cycle_id": c["cycle_id"],
            "spatial_period": c["spatial_period"],
            "temporal_period": c["temporal_period"],
            "phase": c["phase"],
            "background_t0_word": c["background_t0_word"],
            "max_defect_cells": c["max_defect_cells"],
            "total_defect_cells": c["total_defect_cells"],
            "bounded": c["bounded"],
            "background_only": c["background_only"],
        }
        for c in canonical_discovery["candidate_backgrounds"]  # type: ignore[index]
    ]

    results = {
        "lane": "round9_object_rule54",
        "rule": rule,
        "model": {
            "rule_convention": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "rule54_formula": "(l | h) ^ c",
            "formula_checks": formula_checks,
            "ring": "periodic ring of declared length N; exact integer wraparound",
            "background": "spatially periodic word on a temporal cycle of the rule",
            "defect": "D_t = {i : rows[t][i] != B_t[i mod s]}",
            "window": "W_t = [anchor + v*t, anchor + v*t + w - 1] mod N",
            "boundary_model": (
                "external input at step t = row bits in backward-cone(W_{t+1}) minus W_t; "
                "backward cone radius 1 per ECA convention"
            ),
            "transducer": "deterministic Moore machine: state=window word, input=external bits, output=declared readout",
            "output_conventions": ["window_word", "leading_bit", "trailing_bit"],
            "cost_vector_separate": [
                "q_minimal_states", "state_bits", "input_bits_per_step",
                "output_bits_per_step", "interface_bits_per_step", "transition_entries",
                "program_bits_table_encoding", "clock_bits_declared", "initial_state_bits",
                "full_window_retained_bits",
            ],
        },
        "scope": {
            "exact_arithmetic": "integer/rational/bit; no floating point or numerical tolerance",
            "caps": {
                "ring_size": ring_size,
                "steps": steps,
                "horizon": horizon,
                "max_spatial_period": max_spatial_period,
                "max_temporal_period": max_temporal_period,
                "max_defect_cells": max_defect_cells,
                "max_defect_period": max_defect_period,
                "max_abs_displacement": max_abs_displacement,
                "max_window_period": max_window_period,
                "widths": widths,
                "velocities": velocities,
                "candidate_velocities": candidate_velocities,
                "negative_control_random_seeds": negative_control_random_seeds,
            },
            "not_claimed": [
                "general ECA object taxonomy",
                "asymptotic absence or classification of gliders beyond the bounded horizon and caps",
                "physical energy or protocol cost from the transducer cost vector",
                "agency or functional interpretation beyond the declared interface readout",
                "that every bounded defect is a glider: static bound defects are also reported",
            ],
            "finiteness": (
                "every statement about discovery, motion, localization, controls and "
                "minimization is an exact finite statement inside the declared caps; "
                "the moving-region certificate is for the declared region on the ring of "
                "length 64 over t=0..20 and does not establish an infinite-line theorem"
            ),
        },
        "background_cycles": {
            "count": len(cycles),
            "cycles": cycles,
            "ether_cycle": ether_cycle,
        },
        "canonical_seed": {
            "ring_size": ring_size,
            "ether_row": row_string(ether_row),
            "defect_seed_sites": defect_seed_sites,
            "initial_row_string": row_string(seed_row),
            "row_sha256": sha256_text(row_string(seed_row) + "\n"),
            "positions_by_t": [
                [i for i in range(ring_size) if int(seed_sim["rows"][t][i])]  # type: ignore[index]
                for t in range(horizon + 1)
            ],
        },
        "discovery": {
            "cycle_count": canonical_discovery["cycle_count"],
            "candidate_background_count": canonical_discovery["candidate_background_count"],
            "accepted_bounded_defect_count": canonical_discovery["accepted_bounded_defect_count"],
            "background_only_count": canonical_discovery["background_only_count"],
            "accepted_bounded_defects": canonical_discovery["accepted_bounded_defects"],
            "candidate_backgrounds": background_candidate_table,
            "objects": canonical_discovery["objects"],
            "moving_objects": canonical_discovery["moving_objects"],
            "static_objects": canonical_discovery["static_objects"],
        },
        "certificate": certificate,
        "transducers": transducers,
        "sensors": {
            "full_word_readout": sensors_full,
            "leading_bit_readout": sensors_leading,
        },
        "actuators_memory": actuators_memory,
        "on_trajectory": on_trajectory,
        "environment": environment,
        "adversarial": {
            "static_on_path": static_on_path,
            "static_far_ahead": static_far_ahead,
            "static_behind": static_behind,
            "wrong_speed_v2": wrong_speed_v2,
            "wrong_speed_vm1": wrong_speed_vm1,
            "anchor_shift_w2_v1_at0": anchor_shift_at0_stream,
            "anchor_shift_w2_v1_at3": anchor_shift_at3_stream,
            "wide3_w3_v1_anchor0": wide3_stream,
            "wide4_w4_v1_anchor0": wide4_stream,
            "narrow1_w1_v1_anchor1": narrow1_stream,
            "cost_table": cost_table,
            "alternative_objects": {
                "left_moving_glider": {
                    "seed_row": row_string(left_seed_row),
                    "defect_sites": left_defect_sites,
                    "discovery_moving_count": len(left_moving),  # type: ignore[arg-type]
                    "object": left_object,
                    "proposed_window": left_proposed,
                },
                "static_bound_defect": {
                    "seed_row": row_string(static_seed_row),
                    "discovery_static_count": len(static_objects),  # type: ignore[arg-type]
                    "object": static_object,
                },
            },
        },
        "controls": controls,
        "summary": {
            "accepted_bounded_defect_count": canonical_discovery["accepted_bounded_defect_count"],
            "canonical_moving_object_count": len(canonical_moving),  # type: ignore[arg-type]
            "canonical_static_object_count": len(canonical_objects) - len(canonical_moving),  # type: ignore[arg-type]
            "transducer_count": len(transducers),
            "control_count": len(controls),
            "random_control_count": len(random_controls),
            "all_random_controls_rejected": all(r["rejected"] for r in random_controls),
            "all_controls_rejected_as_objects": all(
                c["accepted_bounded_defect_count"] == 0
                for c in controls.values()  # type: ignore[union-attr]
            ),
        },
    }
    return results


if __name__ == "__main__":
    import json

    print(json.dumps(run_all(), indent=2, sort_keys=True))
