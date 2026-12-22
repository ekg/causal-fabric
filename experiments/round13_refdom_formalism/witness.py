"""Exact certificate for the Rule-110 ether ring-1120 shifted-domain witness.

User-described witness (Round-13 brief):

* Rule-110 ether ``w = 00010011011111`` (``p=14``, raw ``s=10``, signed
  ``s=-4``, temporal period ``L=7``) on ring ``N = 1120 = 80 p``.
* Replace interval ``[281, 302)`` by the same ether with word lookup offset
  ``+6``: ``X_0[i] = w[(i + 6) mod 14]`` inside the interval, else
  ``w[i mod 14]``.  Under the canonical convention
  ``shift_phi(w)[i] = w[(i - phi) mod p]`` this inside region is phase
  ``phi = -6 = 8 (mod 14)``; its two interfaces have charges ``8`` (left,
  lift ``-6``) and ``6`` (right, lift ``+6``), summing to ``0 (mod 14)``.
* Exact piecewise-background prediction at time ``t``: phase 0 outside and
  phase 8 inside ``[L_t, R_t)`` with

      L_t = floor(281 - t/2)   (velocity -1/2)
      R_t = floor(302 + 2 t/3) (velocity +2/3)

  for ``0 <= t <= 420`` (verified on every cell of every row).

Everything is exact integer/boolean arithmetic plus SHA-256 over canonical
serializations.  The reference-biased defect detector
``D_t = {i : X_t[i] != B_t[i]}`` is also evaluated explicitly to show its
growing microscopic defect complexity.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from . import core
from . import formalism as fm


WITNESS_RULE = 110
WITNESS_RING_SIZE = 1120
WITNESS_HORIZON = 420
WITNESS_INTERVAL = (281, 302)
WITNESS_LOOKUP_SHIFT = 6  # word lookup offset: w[(i + 6) mod p] inside
WITNESS_INSIDE_PHASE = (-WITNESS_LOOKUP_SHIFT) % 14  # canonical phase 8
WITNESS_DECLARED_TIMES = (0, 84, 168, 252, 336, 420)
WITNESS_DECLARED_COUNTS = (11, 67, 123, 179, 235, 291)

# Interface rational kinematics: v = d / q, position floor(c0 + d t / q)
LEFT_INTERFACE = {"v_num": -1, "v_den": 2, "c0": 281}
RIGHT_INTERFACE = {"v_num": 2, "v_den": 3, "c0": 302}


def rule110_ether_orbit() -> core.BackgroundOrbit:
    """Derive the Rule-110 ether orbit from the rule within ``p <= 14``."""
    orbits = core.enumerate_pure_shift_backgrounds(
        WITNESS_RULE, p_max=fm.FORMALISM_CAPS["background_p_max"]
    )
    return core.select_maximal_period_pure_shift(orbits)


def rational_endpoint_position(c0: int, d: int, q: int, t: int) -> int:
    """Exact integer endpoint ``floor(c0 + d*t/q)`` for rational velocity d/q."""
    return (c0 * q + d * t) // q


def endpoint_congruence_failures(c0: int, d: int, q: int, t_max: int) -> int:
    """Count violations of ``e(t+q) = e(t)+d`` over ``0 <= t <= t_max-q``."""
    failures = 0
    for t in range(0, t_max + 1 - q):
        e0 = rational_endpoint_position(c0, d, q, t)
        e1 = rational_endpoint_position(c0, d, q, t + q)
        if e1 != e0 + d:
            failures += 1
    return failures


def interface_positions(t: int) -> Tuple[int, int]:
    """Exact integer domain endpoints ``L_t, R_t`` of the piecewise prediction."""
    l_t = rational_endpoint_position(
        LEFT_INTERFACE["c0"], LEFT_INTERFACE["v_num"], LEFT_INTERFACE["v_den"], t
    )
    r_t = rational_endpoint_position(
        RIGHT_INTERFACE["c0"], RIGHT_INTERFACE["v_num"], RIGHT_INTERFACE["v_den"], t
    )
    return l_t, r_t


def interval_mask(start: int, end: int, n: int) -> int:
    """Bitmask for the half-open cyclic interval ``[start, end)``."""
    if end < start:
        return interval_mask(start, n, n) | interval_mask(0, end, n)
    if end == start:
        return 0
    length = end - start
    return ((1 << length) - 1) << start


def witness_initial_row(orbit: core.BackgroundOrbit) -> int:
    """Construct the exact initial row of the user-described witness."""
    p = orbit.p
    n = WITNESS_RING_SIZE
    lo, hi = WITNESS_INTERVAL
    word = orbit.word
    x = 0
    for i in range(n):
        idx = (i + WITNESS_LOOKUP_SHIFT) % p if lo <= i < hi else i % p
        if word[idx] == "1":
            x |= 1 << i
    return x


def piecewise_prediction_row(
    orbit: core.BackgroundOrbit, n: int, t: int
) -> Tuple[int, int, int]:
    """Exact piecewise-vacuum-phase prediction row and its two endpoints."""
    l_t, r_t = interface_positions(t)
    b0 = orbit.phase_background_row(n, t, 0)
    b_in = orbit.phase_background_row(n, t, WITNESS_INSIDE_PHASE)
    mask = interval_mask(l_t, r_t, n)
    pred = (b0 & ~mask) | (b_in & mask)
    return pred, l_t, r_t


def defect_mask(source: int, background: int) -> int:
    return source ^ background


def component_count(mask: int, n: int) -> int:
    """Number of cyclic contiguous runs of 1 bits in ``mask``."""
    if mask == 0:
        return 0
    full = (1 << n) - 1
    if mask == full:
        return 1
    # rotate so that a zero bit is at position 0
    zero = (~mask) & full
    low_zero = zero & -zero
    shift = low_zero.bit_length() - 1
    rotated = core.shift_row(mask, -shift, n)  # bit 0 becomes mask[shift] == 0
    count = 0
    prev = 0
    for i in range(n):
        bit = (rotated >> i) & 1
        if bit and not prev:
            count += 1
        prev = bit
    return count


def _hash_header(orbit: core.BackgroundOrbit, n: int, t_max: int, tag: str) -> str:
    return (
        f"round13_refdom_formalism;rule={orbit.rule};p={orbit.p};s={orbit.s_raw};"
        f"N={n};T={t_max};w={orbit.word};tag={tag}"
    )


def reference_biased_defect_summary(
    rows: List[int],
    orbit: core.BackgroundOrbit,
    n: int,
    times: Tuple[int, ...],
    span_cap: int = 80,
) -> Dict[str, object]:
    """Summarize the reference-biased defect detector on the witness rows."""
    summaries = []
    for t in times:
        b_t = orbit.phase_background_row(n, t, 0)
        d_t = rows[t] ^ b_t
        offs = [i for i in range(n) if (d_t >> i) & 1]
        span = (offs[-1] - offs[0] + 1) if offs else 0
        summaries.append(
            {
                "t": t,
                "diff_cells": len(offs),
                "span": span,
                "components": component_count(d_t, n),
                "leftmost": offs[0] if offs else None,
                "rightmost": offs[-1] if offs else None,
                "exceeds_span_cap": span > span_cap,
            }
        )
    return {
        "span_cap": span_cap,
        "declared_times": summaries,
        "all_declared_counts_match": [
            s["diff_cells"] for s in summaries
        ]
        == list(WITNESS_DECLARED_COUNTS),
        "span_strictly_grows": all(
            summaries[k + 1]["span"] > summaries[k]["span"]
            for k in range(len(summaries) - 1)
        ),
        "bounded_span_window_fails_at_T": summaries[-1]["span"]
        > span_cap,
    }


def run_witness_certificate(orbit: Optional[core.BackgroundOrbit] = None) -> Dict[str, object]:
    """Build and verify the complete ring-1120 shifted-domain certificate."""
    if orbit is None:
        orbit = rule110_ether_orbit()
    p = orbit.p
    n = WITNESS_RING_SIZE
    t_max = WITNESS_HORIZON
    x0 = witness_initial_row(orbit)
    b0 = orbit.phase_background_row(n, 0, 0)
    rows: List[int] = [x0]
    cur = x0
    for _ in range(t_max):
        cur = core.step_row(cur, n, orbit.rule)
        rows.append(cur)
    # exact piecewise prediction verification over all cells and times
    mismatch_rows = 0
    mismatch_cells = 0
    phase_union_failures = 0
    pred_rows: List[int] = []
    for t in range(t_max + 1):
        pred, l_t, r_t = piecewise_prediction_row(orbit, n, t)
        pred_rows.append(pred)
        if pred != rows[t]:
            mismatch_rows += 1
            mismatch_cells += (pred ^ rows[t]).bit_count()
        b0_t = orbit.phase_background_row(n, t, 0)
        b_in_t = orbit.phase_background_row(n, t, WITNESS_INSIDE_PHASE)
        # every cell must match at least one of the two declared phases
        if ((rows[t] ^ b0_t) & ~(b0_t ^ b_in_t)) != 0:
            phase_union_failures += 1
    # exact background phase formula check
    background_rows = [orbit.phase_background_row(n, t, 0) for t in range(t_max + 1)]
    bg_failures = 0
    cur_b = b0
    for t in range(1, t_max + 1):
        cur_b = core.step_row(cur_b, n, orbit.rule)
        if cur_b != background_rows[t]:
            bg_failures += 1
    # reference-free segmentation at every time
    seg_core_count_failures = 0
    seg_phase_sequence_failures = 0
    seg_interface_failures = 0
    seg_unmatched_min: Optional[int] = None
    seg_unmatched_max: Optional[int] = None
    seg_interface_summaries = []
    for t in range(t_max + 1):
        seg = fm.phase_core_segmentation(orbit, rows[t], n, t)
        cores = seg.cores
        if len(cores) != 2:
            seg_core_count_failures += 1
        else:
            phases = sorted(c.phase for c in cores)
            if phases != [0, WITNESS_INSIDE_PHASE]:
                seg_phase_sequence_failures += 1
        ifaces = seg.interfaces
        if len(ifaces) != 2 or not all(i.kind == "simple" for i in ifaces):
            seg_interface_failures += 1
        if seg_unmatched_min is None or seg.unmatched_cells < seg_unmatched_min:
            seg_unmatched_min = seg.unmatched_cells
        if seg_unmatched_max is None or seg.unmatched_cells > seg_unmatched_max:
            seg_unmatched_max = seg.unmatched_cells
        if t in WITNESS_DECLARED_TIMES:
            seg_interface_summaries.append(
                {
                    "t": t,
                    "interfaces": [
                        {
                            "left_phase": i.left_phase,
                            "right_phase": i.right_phase,
                            "length": i.length,
                            "kind": i.kind,
                            "charge_mod_p": i.charge_mod_p,
                            "charge_lift": i.charge_lift,
                        }
                        for i in ifaces
                    ],
                    "cores": [
                        {
                            "phase": c.phase,
                            "start": c.start,
                            "end": c.end,
                            "length": c.length,
                        }
                        for c in cores
                    ],
                }
            )
    # exact interface kinematics and endpoint congruence checks
    left_q = LEFT_INTERFACE["v_den"]
    left_d = LEFT_INTERFACE["v_num"]
    right_q = RIGHT_INTERFACE["v_den"]
    right_d = RIGHT_INTERFACE["v_num"]
    left_endpoint_failures = endpoint_congruence_failures(
        LEFT_INTERFACE["c0"], left_d, left_q, t_max
    )
    right_endpoint_failures = endpoint_congruence_failures(
        RIGHT_INTERFACE["c0"], right_d, right_q, t_max
    )
    # hashes
    header = _hash_header(orbit, n, t_max, "witness-rows")
    defect_rows = [rows[t] ^ background_rows[t] for t in range(t_max + 1)]
    defect_header = _hash_header(orbit, n, t_max, "witness-defect")
    background_header = _hash_header(orbit, n, t_max, "witness-background")
    initial_row_sha = core.sha256_text(core.word_from_int(x0, n))
    final_row_sha = core.sha256_text(core.word_from_int(rows[-1], n))
    spacetime_sha = core.hash_rows(rows, n, header)
    prediction_sha = core.hash_rows(pred_rows, n, header)
    defect_sha = core.hash_rows(defect_rows, n, defect_header)
    background_sha = core.hash_rows(background_rows, n, background_header)
    # charges of the two interfaces from the declared phase sequence
    left_m = fm.make_morphism(
        "witness_left_interface",
        0,
        WITNESS_INSIDE_PHASE,
        p,
        velocity=fm.Fraction(left_d, left_q),
    )
    right_m = fm.make_morphism(
        "witness_right_interface",
        WITNESS_INSIDE_PHASE,
        0,
        p,
        velocity=fm.Fraction(right_d, right_q),
    )
    composite = fm.compose_morphisms(left_m, right_m)
    charge_summary = {
        "left": {
            "from_phase": left_m.source_phase,
            "to_phase": left_m.target_phase,
            "charge_mod_p": left_m.charge_mod,
            "charge_lift": left_m.charge_lift,
            "velocity": str(left_m.velocity),
        },
        "right": {
            "from_phase": right_m.source_phase,
            "to_phase": right_m.target_phase,
            "charge_mod_p": right_m.charge_mod,
            "charge_lift": right_m.charge_lift,
            "velocity": str(right_m.velocity),
        },
        "charge_sum_mod_p": (left_m.charge_mod + right_m.charge_mod) % p,
        "lift_sum": left_m.charge_lift + right_m.charge_lift,
        "composite_charge_mod_p": composite.charge_mod,
        "endpoint_closure": composite.source_phase == composite.target_phase,
        "charges": sorted([left_m.charge_mod, right_m.charge_mod]),
    }
    defect_summary = reference_biased_defect_summary(
        rows, orbit, n, WITNESS_DECLARED_TIMES
    )
    reference_free_summary = {
        "times_checked": t_max + 1,
        "core_count_failures": seg_core_count_failures,
        "core_phase_sequence_failures": seg_phase_sequence_failures,
        "interface_count_or_kind_failures": seg_interface_failures,
        "unmatched_interface_cell_min": seg_unmatched_min,
        "unmatched_interface_cell_max": seg_unmatched_max,
        "all_times_have_two_cores_and_two_simple_interfaces": (
            seg_core_count_failures == 0
            and seg_phase_sequence_failures == 0
            and seg_interface_failures == 0
        ),
        "declared_time_interface_summaries": seg_interface_summaries,
        "description": (
            "one expanding domain of phase 8 bounded by two simple moving "
            "interfaces (left velocity -1/2, right velocity +2/3); no cell "
            "fails to match phase 0 or phase 8"
        ),
    }
    return {
        "rule": orbit.rule,
        "ether": {
            "word": orbit.word,
            "p": orbit.p,
            "s_raw": orbit.s_raw,
            "s_signed": orbit.s_signed,
            "L": orbit.L,
        },
        "ring_size": n,
        "horizon": t_max,
        "interval": list(WITNESS_INTERVAL),
        "lookup_shift": WITNESS_LOOKUP_SHIFT,
        "inside_phase": WITNESS_INSIDE_PHASE,
        "initial_diff_cells": (x0 ^ b0).bit_count(),
        "phase_union_row_failures": phase_union_failures,
        "background_phase_formula_failures": bg_failures,
        "piecewise_prediction": {
            "mismatch_rows": mismatch_rows,
            "mismatch_cells": mismatch_cells,
            "left_interface": {
                "v_num": left_d,
                "v_den": left_q,
                "velocity": f"{left_d}/{left_q}",
                "endpoint_period": left_q,
                "endpoint_displacement": left_d,
                "endpoint_congruence_failures": left_endpoint_failures,
            },
            "right_interface": {
                "v_num": right_d,
                "v_den": right_q,
                "velocity": f"{right_d}/{right_q}",
                "endpoint_period": right_q,
                "endpoint_displacement": right_d,
                "endpoint_congruence_failures": right_endpoint_failures,
            },
        },
        "charges": charge_summary,
        "defect_detector": defect_summary,
        "reference_free": reference_free_summary,
        "hashes": {
            "initial_row_sha256": initial_row_sha,
            "final_row_sha256": final_row_sha,
            "spacetime_sha256": spacetime_sha,
            "prediction_spacetime_sha256": prediction_sha,
            "prediction_matches_spacetime": spacetime_sha == prediction_sha,
            "defect_spacetime_sha256": defect_sha,
            "background_spacetime_sha256": background_sha,
        },
    }
